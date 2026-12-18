import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1] / "hosts/proximal/config/cairn-retrieval-watch"


class RetrievalWatchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = self.root = Path(temp.name)
        for file in ("questions.jsonl", "qrels.jsonl", "judges.json", "embeddings.json"):
            (root / file).write_text("{}\n")
        self.env = dict(os.environ, CAIRN_EVAL_DIR=str(root),
                        CAIRN_EVAL_BIN=str(root / "evaluate"),
                        CAIRN_WATCH_DIR=str(root / "watch"),
                        CAIRN_WATCH_DSN="fake-database",
                        CAIRN_WATCH_SETTINGS=str(root / "embeddings.json"),
                        CAIRN_WATCH_NOTIFY=str(SOURCE / "notify"),
                        CAIRN_WATCH_COLLECTION="fixture",
                        CAIRN_WATCH_FRESH="10", CAIRN_WATCH_MAX_CALLS="12",
                        XDG_STATE_HOME=str(root / "state"),
                        PATH=f"{root}:/usr/bin:/bin", DISPLAY=":fixture")
        self.script("evaluate", """
test "$CAIRN_DATABASE_URL" = fake-database
test "$*" = "assess --data $CAIRN_WATCH_DIR --live-settings $CAIRN_WATCH_SETTINGS --collection fixture --reference $CAIRN_WATCH_DIR/reference.json --fresh 10 --max-calls 12"
dir="$CAIRN_WATCH_DIR/assess/run"
mkdir -p "$dir"
printf '{"verdict":"%s","reason":"%s","untrusted":"never-copy","setup_comparison":"Different setups."}' "$VERDICT" "$REASON" > "$dir/report.json"
echo "Report: $dir/report.md"
""")
        for tool in ("logger", "notify-send"):
            self.script(tool, 'echo "$*" >> "$CAIRN_EVAL_DIR/alerts"')

    def script(self, name, body):
        script = self.root / name
        script.write_text("#!/bin/sh\nset -eu\n" + body + "\n")
        script.chmod(0o700)

    def watch(self, verdict, code, reason="", **extra):
        result = subprocess.run([SOURCE / "cairn-retrieval-watch.sh"], text=True,
                                env={**self.env, "VERDICT": verdict, "REASON": reason, **extra},
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn("fake-database", result.stderr + result.stdout)
        if code in (0, 2):
            self.assertIn("Different setups.", result.stdout)

    def test_reference_and_nonregression_are_quiet(self):
        self.watch("no verdict", 0, "reference recorded: first run")
        labels = self.root / "watch/qrels.jsonl"
        labels.write_text("new labels")
        for verdict in ("better", "no meaningful difference", "not enough evidence"):
            self.watch(verdict, 0)
        self.assertEqual(labels.read_text(), "new labels")
        self.assertFalse((self.root / "alerts").exists())

    def test_regression_persists_and_notifies_without_an_external_service(self):
        self.watch("worse", 2)
        report = self.root / "state/cairn-retrieval-watch/last-regression.json"
        self.assertEqual(json.loads(report.read_text())["verdict"], "worse")
        self.assertEqual(json.loads(report.read_text())["setup_comparison"], "Different setups.")
        self.assertEqual(report.stat().st_mode & 0o777, 0o600)
        alerts = (self.root / "alerts").read_text()
        self.assertEqual(len(alerts.splitlines()), 2)
        self.assertNotIn("never-copy", alerts + report.read_text())

    def test_incomplete_watch_and_missing_prerequisites_fail(self):
        self.watch("no verdict", 1, "grading stopped")
        self.watch("worse", 1, CAIRN_WATCH_MAX_CALLS="0")
        self.watch("worse", 1, CAIRN_WATCH_MAX_CALLS="13")
        self.watch("worse", 1, CAIRN_WATCH_NOTIFY=str(self.root / "missing"))
        self.assertFalse((self.root / "alerts").exists())
