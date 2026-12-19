"""No live commands. The separate opt-in canary covers the real service manager."""

import contextlib
import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def load(name, folder="services/hermes-agents"):
    spec = importlib.util.spec_from_file_location(name, ROOT / folder / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


host = load("proximal_ops", "hosts/proximal/config/hermes-agents")
tasks = load("tasks")
with patch.dict(sys.modules, {"tasks": tasks, "proximal_ops": host}):
    ops = load("operations")


class Operator(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.d = Path(stack.enter_context(TemporaryDirectory())) / "infra"
        self.d.mkdir()
        self.now = datetime.datetime(
            2026, 12, 15, 11, tzinfo=ZoneInfo("America/Los_Angeles")
        )
        self.agent = dict(
            id="infra",
            host="proximal",
            spec=dict(mission="infra-operator", route="local-ops"),
            route=dict(model="local"),
            image="local",
            soul="operator",
        )
        self.key = "user:artifact.service"
        self.offer = {"failure": "12"}
        stack.enter_context(patch.dict(sys.modules, {"operations": ops}))
        self.api = stack.enter_context(
            patch.object(tasks, "api", return_value={"run_id": "live"})
        )
        self.collect = stack.enter_context(
            patch.object(
                host,
                "collect",
                side_effect=lambda: dict(
                    issues={self.key: "failed"},
                    actions={self.key: self.offer},
                    measurements={},
                ),
            )
        )
        self.repair = stack.enter_context(
            patch.object(host, "repair", return_value="verified: active")
        )
        self.alerts = stack.enter_context(patch.object(host, "alerts", return_value=[]))

    def check(self, force=False):
        return ops.check(self.d, self.agent, self.now, force=force)

    def finish(self, selection):
        self.api.return_value = dict(status="completed", output=selection)
        tasks.reconcile(self.d)
        return self.check()

    def test_command_is_bound_to_one_review_and_confirmed_state(self):
        task = self.check()
        self.assertTrue(task.startswith("operate-"))
        self.assertIn(self.key, self.api.call_args.kwargs["body"]["input"])
        pending = ops.read(self.d / "records/pending.json")
        decision = "REPAIR " + self.key
        self.assertIn("verified:", self.finish(decision))
        ops.act(self.d / "records", pending, decision, int(self.now.timestamp()))
        self.repair.assert_called_once_with(self.key, self.offer)
        self.assertFalse(ops.snapshot(self.d)["actions"])
        self.assertIn(
            "verified:", ops.read(self.d / "records/checkpoint.json")["outcome"]
        )

    def test_no_action_for_unoffered_names_or_shell_text(self):
        self.check()
        self.assertIn("Escalate", self.finish("REPAIR " + self.key + "; id"))
        self.assertTrue(self.check(force=True).startswith("unchanged"))
        self.repair.assert_not_called()

    def test_changed_failure_withheld(self):
        self.check()
        self.offer = {"failure": "13"}
        self.assertIn("Withheld", self.finish("REPAIR " + self.key))
        self.repair.assert_not_called()

    def test_pause_withdraws_unsettled_repair(self):
        self.check()
        ops.withdraw(self.d)
        self.assertIn("paused", self.finish("REPAIR " + self.key))
        self.repair.assert_not_called()

    def test_uncertain_effect_cannot_be_replayed(self):
        self.repair.side_effect = TimeoutError
        self.check()
        self.assertIn("uncertain", self.finish("REPAIR " + self.key))
        self.assertFalse(ops.snapshot(self.d)["actions"])
        self.repair.assert_called_once()

    def test_expired_review(self):
        self.check()
        self.now += datetime.timedelta(minutes=11)
        self.assertIn("stale", self.finish("REPAIR " + self.key))
        self.repair.assert_not_called()

    def test_chat_and_failed_run_cannot_act(self):
        tasks.ask(self.d, self.agent, {"timezone": str(self.now.tzinfo)}, "repair this")
        self.api.return_value = dict(status="completed", output="REPAIR " + self.key)
        tasks.reconcile(self.d)
        self.assertFalse((self.d / "records/pending.json").exists())
        self.api.return_value = dict(run_id="new")
        self.check()
        self.api.return_value = dict(status="failed")
        tasks.reconcile(self.d)
        self.check()
        self.now += datetime.timedelta(minutes=5)
        self.assertIn("review deferred", self.check())
        self.repair.assert_not_called()

    def test_daily_review_and_repeat_failure_coalescing(self):
        issue = {"at": "yesterday", "result": "exit-code"}
        self.collect.side_effect = lambda: dict(
            issues={"user:test.service": issue}, actions={}, measurements={}
        )
        self.check()
        self.finish("HOLD")
        issue["at"] = "today"
        self.now += datetime.timedelta(minutes=5)
        self.assertIn("unchanged", self.check())
        self.api.return_value = {"run_id": "next"}
        self.now += datetime.timedelta(days=1)
        self.assertTrue(self.check().startswith("operate-"))
        self.repair.assert_not_called()

    def test_scan_interval_does_not_delay_pending_work_or_manual_check(self):
        self.collect.side_effect = lambda: dict(issues={}, actions={}, measurements={})
        task = self.check()
        self.assertIn(task, self.finish("HOLD"))
        self.now += datetime.timedelta(seconds=299)
        self.assertEqual(self.check(), "scan deferred")
        self.collect.assert_called_once()
        self.now += datetime.timedelta(seconds=1)
        self.assertIn("unchanged", self.check())
        self.assertIn("unchanged", self.check(force=True))
        self.assertEqual(self.collect.call_count, 3)
        self.assertEqual(self.api.call_count, 2)

    def test_alertmanager_change_triggers_review_before_scan_interval(self):
        alerts = []
        self.alerts.side_effect = lambda: list(alerts)
        self.collect.side_effect = lambda: dict(
            issues={"alerts": [a["id"] for a in alerts]} if alerts else {},
            actions={},
            measurements={},
            alerts=list(alerts),
        )
        self.check()
        self.finish("HOLD")
        self.now += datetime.timedelta(seconds=60)
        self.assertEqual(self.check(), "scan deferred")
        alerts.append(
            dict(
                id="warning/TargetDown/proximal",
                fingerprint="abc",
                summary="target down",
                description="up == 0",
                startsAt="2026-12-15T11:00:00Z",
            )
        )
        self.api.return_value = {"run_id": "alert"}
        task = self.check()
        self.assertTrue(task.startswith("operate-"))
        self.assertIn("TargetDown", self.api.call_args.kwargs["body"]["input"])
        self.assertEqual(
            ops.read(self.d / "records/observation.json")["alerts"],
            ["warning/TargetDown/proximal"],
        )

    def test_retry_does_not_look_like_recovery(self):
        key = "system:update-bot-monitor.service"
        failed = {
            key: dict(
                at="yesterday", result="exit-code", signals=["delivery uncertainty"]
            )
        }
        data = dict(issues=failed, actions={}, measurements={})
        self.collect.side_effect = lambda: dict(
            issues=data["issues"].copy(),
            actions={},
            measurements=data["measurements"].copy(),
        )
        self.check()
        self.finish("HOLD")
        data.update(issues={}, measurements={"starting": [key]})
        self.now += datetime.timedelta(minutes=5)
        self.assertIn("unchanged", self.check())
        self.assertTrue(
            ops.read(self.d / "records/observation.json")["issues"][key]["retrying"]
        )
        data.update(issues=failed, measurements={})
        self.now += datetime.timedelta(minutes=5)
        self.assertIn("unchanged", self.check())
        self.assertEqual(self.api.call_count, 2)
        data.update(issues={})
        self.api.return_value = {"run_id": "recovered"}
        self.now += datetime.timedelta(minutes=5)
        self.assertTrue(self.check().startswith("operate-"))

    def test_wrong_mission_rejected(self):
        self.agent["id"] = "chief"
        with self.assertRaises(ValueError):
            self.check()
        self.api.assert_not_called()


class HostPolicy(unittest.TestCase):
    def test_alertmanager_parses_active_alerts_with_annotations(self):
        payload = [
            {
                "labels": {
                    "alertname": "TargetDown",
                    "severity": "warning",
                    "instance": "proximal",
                },
                "annotations": {"summary": "target down", "description": "up == 0"},
                "status": {"state": "active"},
                "fingerprint": "abc123",
                "startsAt": "2026-12-15T11:00:00Z",
            },
            {
                "labels": {"alertname": "Silenced", "severity": "page"},
                "annotations": {},
                "status": {"state": "suppressed"},
                "fingerprint": "def456",
            },
        ]

        class Reply:
            status = 200

            def read(self, limit):
                return json.dumps(payload).encode()

        class Conn:
            def __init__(self, host, port, timeout=None):
                self.path = None

            def request(self, method, path):
                self.path = path

            def getresponse(self):
                return Reply()

            def close(self):
                pass

        with patch.object(host.http.client, "HTTPConnection", Conn):
            rows = list(host.alerts())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], "warning/TargetDown/proximal")
        self.assertEqual(rows[0]["summary"], "target down")
        self.assertEqual(rows[0]["description"], "up == 0")
        self.assertEqual(rows[0]["fingerprint"], "abc123")

    def test_start_requires_settled_enabled_failed_unit_and_refused_endpoint(self):
        props = dict(
            ActiveState="failed",
            LoadState="loaded",
            Job="",
            NeedDaemonReload="no",
            Transient="no",
            UnitFileState="enabled",
            StateChangeTimestampMonotonic="0",
        )
        key = "user:artifact.service"
        with patch.object(host.time, "monotonic", return_value=200):
            self.assertTrue(host.eligible(key, props, "refused"))
            for update in [
                dict(UnitFileState="disabled"),
                dict(ActiveState="inactive"),
                dict(Transient="yes"),
                dict(NeedDaemonReload="yes"),
                dict(Job="123"),
                dict(StateChangeTimestampMonotonic="199000000"),
            ]:
                self.assertIsNone(host.eligible(key, dict(props, **update), "refused"))
            for http in [200, 503, "unavailable"]:
                self.assertIsNone(host.eligible(key, props, http))
            self.assertIsNone(host.eligible("system:docker.service", props, "refused"))

    def test_rotation_needs_absolute_headroom_and_inodes(self):
        from types import SimpleNamespace

        fs = SimpleNamespace(f_bavail=178, f_frsize=2**30, f_favail=5000)
        with (
            patch.object(host.os, "statvfs", return_value=fs),
            patch.object(host, "command", return_value=str(6 * 2**30)),
        ):
            self.assertTrue(host.rotation_space())
            fs.f_bavail = 21
            self.assertIsNone(host.rotation_space())
            fs.f_bavail = 178
            fs.f_favail = 20
            self.assertIsNone(host.rotation_space())

    def test_bad_post_move_check_rolls_back_without_start(self):
        with (
            TemporaryDirectory() as root,
            patch.object(host, "start") as start,
            contextlib.ExitStack() as stack,
        ):
            for name in ("OLD", "CURRENT", "SAVED"):
                stack.enter_context(patch.object(host, name, Path(root) / name))
            host.OLD.write_text("same")
            host.CURRENT.write_text("same")

            def move(*args):
                Path(args[-2]).rename(args[-1])

            stack.enter_context(patch.object(host, "command", side_effect=move))
            stack.enter_context(
                patch.object(host, "logcheck", return_value=(1, ["error"]))
            )
            offer = {"sha256": hashlib.sha256(b"same").hexdigest()}
            stack.enter_context(
                patch.object(
                    host, "collect", return_value={"actions": {host.LOG: offer}}
                )
            )
            stack.enter_context(
                patch.object(host, "duplicate", return_value=offer["sha256"])
            )
            self.assertIn("rolled back", host.repair(host.LOG, offer))
            self.assertEqual(host.OLD.read_text(), "same")
            self.assertFalse(host.SAVED.exists())
            start.assert_not_called()
