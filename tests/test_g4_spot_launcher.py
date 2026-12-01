import importlib.util
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "providers/gcp/g4-spot-launcher/launch.py"
spec = importlib.util.spec_from_file_location("g4_spot_launcher", path)
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


class SpotLauncherTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(launcher, "STATUS", Path(tmp) / "status.json"))
        self.cloud = self.enterContext(patch.object(launcher, "gcloud"))

    def test_expired_window_does_not_create(self):
        state = {"phase": "searching", "search_until": 0}
        launcher.run(state)
        self.assertEqual(state["phase"], "expired")
        self.cloud.assert_not_called()

    def test_uncertain_insert_never_tries_another_zone(self):
        state = {"phase": "creating", "zone": "us-east1-b", "attempt_time": 0}
        self.cloud.return_value = []
        launcher.run(state)
        self.assertEqual(state["phase"], "needs-review")
        self.assertEqual(self.cloud.call_count, 1)

    def test_preempted_allocation_is_spent(self):
        state = {"phase": "allocated", "instance_id": "42", "search": "tag"}
        self.cloud.return_value = []
        launcher.run(state)
        launcher.run(state)
        self.assertEqual(state["phase"], "preempted")
        self.assertEqual(self.cloud.call_count, 1)

    def test_first_success_ends_multi_zone_search(self):
        state = {"phase": "searching", "search": "tag", "search_until": time.time() + 300}
        self.cloud.side_effect = [
            subprocess.CompletedProcess([], 1, "", "ZONE_RESOURCE_POOL_EXHAUSTED"),
            subprocess.CompletedProcess([], 0, '[{"id":"42"}]', "")]
        with patch.object(launcher, "candidates", return_value=[(1.2, "a"), (1.3, "b"), (1.4, "c")]), \
             patch.object(launcher, "configure") as setup:
            launcher.run(state)
        self.assertEqual((state["zone"], state["instance_id"], state["attempts"]), ("b", "42", 2))
        self.assertEqual(self.cloud.call_count, 2)
        for call in self.cloud.call_args_list:
            for flag in ("--provisioning-model=SPOT", "--max-run-duration=10h",
                         "--instance-termination-action=DELETE", "--boot-disk-auto-delete"):
                self.assertIn(flag, call.args)
        setup.assert_called_once_with(state)
