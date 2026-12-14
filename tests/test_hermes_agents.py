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
        self.assertEqual(
            tasks.db(self.d)
            .execute("select image from builds where task='two'")
            .fetchone()[0],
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
