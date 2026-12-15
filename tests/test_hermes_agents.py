"""Host-only pilot tests. No calls to running gateways, Docker, Praxis or GPUs."""

import contextlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SERVICE = ROOT / "services/hermes-agents"
HOST = ROOT / "hosts/proximal/config/hermes-agents"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SERVICE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tasks = load("tasks")
inference = load("inference")
with patch.dict(sys.modules, {"tasks": tasks}):
    fleet = load("fleet")


class HermesPilot(unittest.TestCase):
    def setUp(self):
        cache = TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.root = Path(cache.name)
        self.d = self.root / "infra"
        self.d.mkdir()
        self.host = json.loads((HOST / "host.json").read_text())
        self.agent = {
            "route": {"model": "qwen4-35b-a3b"},
            "image": "image1",
            "spec": {"mission": "infra-observer"},
            "host": "proximal",
            "soul": "read-only",
        }
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(fleet, "STATE", self.root))
        self.stack.enter_context(patch.object(fleet, "HOST", self.host))
        self.api = self.stack.enter_context(
            patch.object(tasks, "api", return_value={"run_id": "run1"})
        )

    def ask(self, key="one", prompt="test", session="thread"):
        return tasks.ask(self.d, self.agent, self.host, prompt, key, session, True)

    def complete(self):
        self.api.return_value = {"status": "completed", "output": "ok"}
        tasks.reconcile(self.d)

    def test_idempotency_and_single_admission(self):
        self.assertEqual(self.ask(), "one")
        self.assertEqual(self.ask(), "one")
        with self.assertRaises(ValueError):
            self.ask(prompt="other")
        with self.assertRaises(ValueError):
            self.ask("two")
        self.complete()
        self.assertEqual(self.ask(), "one")
        self.assertEqual(self.api.call_count, 2)
        self.assertEqual((self.d / "results/one").read_text(), "ok")
        self.assertFalse(tasks.busy(self.d))

    def test_unknown_admission_fails_closed(self):
        self.api.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            self.ask()
        tasks.reconcile(self.d)
        self.assertEqual(self.ask(), "one")
        self.assertTrue(tasks.busy(self.d))
        self.api.assert_called_once()
        tasks.resolve_unknown(self.d, "one")
        self.assertFalse(tasks.busy(self.d))
        with self.assertRaisesRegex(ValueError, "fresh session"):
            self.ask("two")

    def test_runtime_model_mismatch(self):
        self.ask()
        self.api.return_value = {
            "status": "completed",
            "runtime": {"model": "other"},
            "output": "discard",
        }
        tasks.reconcile(self.d)
        self.assertEqual(tasks.latest(self.d), "one invalid-result")
        self.assertFalse((self.d / "results/one").exists())

    def test_harness_upgrade_can_resume_but_policy_change_cannot(self):
        self.ask()
        self.complete()
        self.agent["image"] = "image2"
        self.api.return_value = {"run_id": "run2"}
        self.ask("two")
        self.complete()
        self.agent["route"]["model"] = "other"
        with self.assertRaisesRegex(ValueError, "fresh session"):
            self.ask("three")
        with contextlib.closing(tasks.db(self.d)) as conn:
            self.assertEqual(
                conn.execute("select image from builds where task='two'").fetchone()[0],
                "image2",
            )

    def test_offline_role_never_reads_live_data(self):
        with patch.object(tasks, "backup", side_effect=AssertionError):
            self.assertEqual(tasks.evidence({"mission": "local-assistant"}, {}), {})
            self.ask()
            self.assertEqual(
                self.api.call_args.kwargs["body"],
                {"session_id": "thread", "input": "test"},
            )

    def test_private_input_projection(self):
        row = {"label": "today", "is_right_now": True, "next_action": "review"}
        register = {
            "deferred": ["private"],
            "slots": [dict(row, source_ref="private")] * 10,
        }
        self.assertEqual(tasks.projection(register), [row] * 7)

    def test_backup_trigger_is_deduplicated(self):
        status = {
            "ActiveState": "failed",
            "Result": "exit-code",
            "ExecMainExitTimestamp": "today",
        }
        self.agent["spec"]["watch_backup"] = True
        with patch.object(tasks, "backup", return_value=status):
            tasks.schedule(self.d, self.agent, self.host)
            self.complete()
            tasks.schedule(self.d, self.agent, self.host)
            status.update(Result="success")
            tasks.schedule(self.d, self.agent, self.host)
        self.assertEqual(self.api.call_count, 2)

    def test_generation_whitelist(self):
        req = {
            "model": "local",
            "tools": ["bad"],
            "messages": [{"role": "user", "content": "hello", "url": "bad"}],
            "max_tokens": 99999,
            "stream": True,
        }
        result = inference.generation(req, "local")
        self.assertEqual(result["messages"], [{"role": "user", "content": "hello"}])
        self.assertLessEqual(result["max_tokens"], 2048)
        self.assertNotIn("tools", result)
        with self.assertRaises(ValueError):
            inference.generation(req, "remote")
        req["messages"][0]["content"] = [{"image_url": "bad"}]
        with self.assertRaises(ValueError):
            inference.generation(req, "local")

    def test_endpoint_must_match_lease(self):
        with (
            patch.dict(
                "os.environ",
                {
                    "GPU_FLEET_ENDPOINT_URL": "http://other",
                    "GPU_FLEET_SERVED_MODEL": "local",
                },
            ),
            patch.object(inference.http.client, "HTTPConnection") as client,
        ):
            with self.assertRaises(SystemExit):
                inference.leased_child(
                    {"endpoint": "http://localhost:8081/v1", "model": "local"}
                )
            client.assert_not_called()

    def test_inventory_and_scope_separation(self):
        entries = json.loads((HOST / "agents.json").read_text())
        with patch.object(fleet, "ROOT", HOST):
            self.assertEqual(fleet.inventory(), entries)
        with self.assertRaisesRegex(ValueError, "data scopes"):
            fleet.resolve("infra", dict(entries["infra"], route="local-private"))
        with self.assertRaisesRegex(ValueError, "disabled"):
            fleet.resolve("infra", dict(entries["infra"], route="ops-hosted"))
        entries["infra"]["uid"] = entries["chief"]["uid"]
        with patch.object(fleet, "read", return_value=entries):
            with self.assertRaisesRegex(ValueError, "duplicate UID"):
                fleet.inventory()

    def test_native_settings_have_no_tools_or_fallback(self):
        config = fleet.settings(self.agent)
        self.assertEqual(config["platform_toolsets"]["api_server"], [])
        self.assertEqual(config["fallback_providers"], [])
        self.assertEqual(config["model"]["base_url"], "http://127.0.0.1:9040/v1")

    def test_invalid_ids_never_cross_boundary(self):
        for key in ("../secret", "x/y", "a" * 81):
            with self.assertRaises(ValueError):
                self.ask(key)
        self.api.assert_not_called()


specialists = load("specialists")
watch = load("watch")


class SpecialistChecks(unittest.TestCase):
    def setUp(self):
        from datetime import datetime
        from zoneinfo import ZoneInfo

        self.now = datetime(2026, 12, 14, 13, tzinfo=ZoneInfo("America/Los_Angeles"))
        cache = TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.root = Path(cache.name)
        self.d = self.root / "steward"
        self.d.mkdir()
        self.agent = {
            "route": {"model": "local"},
            "image": "test",
            "spec": {"mission": "steward"},
        }
        self.host = {"timezone": "America/Los_Angeles"}
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(
            patch.dict(sys.modules, {"tasks": tasks, "specialists": specialists})
        )
        self.api = self.stack.enter_context(
            patch.object(tasks, "api", return_value={"run_id": "run1"})
        )
        self.source = self.stack.enter_context(
            patch.object(
                specialists, "evidence", return_value={"scope": "pilot", "rev": "v1"}
            )
        )

    def review(self):
        return specialists.check(self.d, self.agent, self.host, self.now, True)

    def finish(self, status="completed"):
        self.api.return_value = {"status": status, "output": "Everything is accepted"}
        tasks.reconcile(self.d)

    def test_retained_board_run_applies_only_to_tested_release(self):
        run = dict(
            revision="abc",
            package="1.0",
            update_sha256="tested",
            source="retained",
            observed="USB identification and three sweeps",
        )
        for field in ("revision", "package"):
            packet = dict(revision="abc", package="1.0")
            packet[field] = "new"
            specialists.attach_board_run(packet, run)
            self.assertNotIn("board_run", packet)

        self.review()
        self.finish()
        self.api.return_value = {"run_id": "run2"}
        packet = self.source.return_value
        packet.update(revision="abc", package="1.0", artifact={"sha256": "tested"})
        specialists.attach_board_run(packet, run)
        packet["board_notes"] = "Legacy board release"
        key = self.review()
        prompt = self.api.call_args.kwargs["body"]["input"]
        self.assertNotIn("Prior next action", prompt)
        self.assertNotIn("Legacy board release", prompt)
        self.finish()
        record = specialists.read(self.d / "records/checkpoint.json")
        self.assertEqual(record["id"], key)
        self.assertIn("touch", record["next_action"])
        self.assertNotIn("USB", record["next_action"])
        result = (self.d / record["checkpoint_ref"]).read_text()
        self.assertIn(run["observed"], result)
        self.assertIn("matches the retained update file", result)
        self.assertIn("RF accuracy remain open", result)
        self.assertIsNone(self.review())

        packet["artifact"] = {"sha256": "other"}
        specialists.attach_board_run(packet, run)
        self.assertIn("unverified", packet["artifact"]["state"])
        self.assertEqual(packet["board_run"], run)

    def test_checkpoint_after_retention_only(self):
        key = self.review()
        path = self.d / "records/checkpoint.json"
        self.assertFalse(path.exists())
        self.finish()
        checkpoint = specialists.read(path)
        self.assertEqual(checkpoint["id"], key)
        self.assertEqual(checkpoint["run_id"], "run1")
        self.assertEqual(checkpoint["work_outcome"], "draft_retained")
        self.assertTrue((self.d / checkpoint["checkpoint_ref"]).is_file())
        self.assertIsNone(self.review())
        self.assertEqual(self.api.call_count, 2)
        self.assertEqual(
            specialists.read(self.d / "records/observation.json")["state"], "quiet"
        )
        self.source.side_effect = OSError("source unavailable")
        with self.assertRaises(OSError):
            self.review()
        self.assertEqual(
            specialists.read(self.d / "records/observation.json")["state"],
            "source_failed",
        )
        self.assertEqual(specialists.read(path), checkpoint)

    def test_interruption_preserves_prior_revision(self):
        self.review()
        self.finish()
        checkpoint = specialists.read(self.d / "records/checkpoint.json")
        self.source.return_value = {"scope": "pilot", "rev": "v2"}
        self.api.return_value = {"run_id": "run2"}
        self.review()
        self.finish("interrupted")
        self.assertIsNone(self.review())
        self.assertEqual(self.api.call_count, 4)
        self.assertEqual(
            specialists.read(self.d / "records/checkpoint.json"), checkpoint
        )
        self.assertEqual(
            specialists.read(self.d / "records/observation.json")["state"],
            "needs_review",
        )

    def test_finite_retry_for_failed_readonly_review(self):
        key = self.review()
        self.finish("failed")
        self.api.return_value = {"run_id": "run2"}
        self.assertEqual(self.review(), key + "-retry1")
        self.finish("failed")
        self.assertIsNone(self.review())
        self.assertEqual(self.api.call_count, 4)

    def test_unknown_blocks_other_work(self):
        self.review()
        self.finish("unknown")
        self.assertTrue(tasks.busy(self.d))
        self.assertIsNone(self.review())
        self.assertFalse((self.d / "records/checkpoint.json").exists())

    def test_wrong_mission_cannot_open_another_scope(self):
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            fleet.resolve("shop", {"mission": "steward", "route": "local-only"})
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            fleet.resolve("extra", {"mission": "shop", "route": "local-only"})

    def test_missing_output_caught_by_independent_detector(self):
        self.review()
        self.finish()
        (self.d / "last-tick").touch()
        (self.d / "results" / tasks.latest(self.d).split()[0]).unlink()
        problems = watch.inspect_output(self.d, {}, self.now)
        self.assertIn("completed output absent", problems)
        self.assertIn("checkpoint failed verification", problems)

    def test_incident_suppression_and_resolution(self):
        inbox = self.root / "watch"
        with patch("builtins.print"):
            for stamp in (1, 2):
                watch.publish(
                    inbox, {"shop": "attention"}, {"shop/output absent": "shop"}, stamp
                )
            self.assertEqual(len(list(inbox.glob("*-opened.json"))), 1)
            status = watch.publish(inbox, {"shop": "paused"}, {}, 3)
            self.assertTrue(status["incidents"]["shop/output absent"]["suspended"])
            watch.publish(inbox, {"shop": "checks passed"}, {}, 4)
            self.assertEqual(len(list(inbox.glob("*-check_restored.json"))), 1)

    def test_owner_note_preserves_stages(self):
        specialists.shop_note(self.d, "box-a", "Carrier delivered package")
        specialists.shop_note(self.d, "box-a", "Carrier delivered package")
        with self.assertRaises(ValueError):
            specialists.shop_note(self.d, "box-a", "Installed")
        record = specialists.read(self.d / "shop-record.json")
        self.assertEqual(len(record["observations"]), 1)
        for field in ("received", "installed", "tested"):
            self.assertNotIn(field, record["observations"][0])

    def test_calendar(self):
        from datetime import timedelta

        previous = {"checked": self.now.timestamp(), "daily": "2026-12-14"}
        for minutes, expected in ((14, False), (15, True)):
            self.assertEqual(
                specialists.due(
                    "steward",
                    self.now + timedelta(minutes=minutes),
                    previous,
                    self.host,
                    self.d,
                ),
                expected,
            )
        self.assertFalse(
            specialists.due(
                "research", self.now + timedelta(days=5), previous, self.host, self.d
            )
        )
        self.assertTrue(
            specialists.due(
                "research", self.now + timedelta(days=1), previous, self.host, self.d
            )
        )
        self.assertFalse(specialists.due("shop", self.now, previous, self.host, self.d))
        self.assertTrue(
            specialists.due(
                "shop", self.now + timedelta(hours=4), previous, self.host, self.d
            )
        )
