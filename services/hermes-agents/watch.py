"""Independent local detector. No Hermes, model, broker or messaging client imports."""

import datetime
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
STATE = Path.home() / ".local/share/hermes-agents"
LAG = {
    "infra": 600,
    "steward": 1200,
    "shop": 17 * 3600,
    "research": 81 * 3600,
    "ops": 300,
}


def read(path):
    return json.loads(path.read_text()) if path.exists() else {}


def store(path, data):
    tmp = path.with_suffix(".new")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    tmp.replace(path)


def system(*args):
    return subprocess.run(
        ["systemctl", "--user", *args], capture_output=True, text=True, timeout=5
    ).stdout.strip()


def inspect_output(d, spec, now):
    problems = []
    stamp = int(now.timestamp())
    if (
        not (d / "last-tick").exists()
        or stamp - (d / "last-tick").stat().st_mtime > 210
    ):
        problems.append("missing scheduler tick")
    if not (d / "tasks.db").exists():
        return problems + ["task ledger absent"]
    # Only our application-owned receipts. Do not open any Hermes database.
    con = sqlite3.connect((d / "tasks.db").as_uri() + "?mode=ro", uri=True, timeout=1)
    try:
        if spec.get("brief") and now.strftime("%H:%M") > spec["brief"]:
            key = "brief-" + now.date().isoformat()
            due = datetime.datetime.combine(
                now.date(), datetime.time.fromisoformat(spec["brief"]), now.tzinfo
            )
            if (
                now.timestamp() - due.timestamp() > 1200
                and not (d / "results" / key).is_file()
            ):
                problems.append("daily brief missing")
        latest = con.execute(
            "SELECT id,state,created FROM tasks ORDER BY rowid DESC LIMIT 1"
        ).fetchone()
        if latest:
            key, state, created = latest
            if state == "completed":
                if (
                    not (d / "results" / key).exists()
                    or not (d / "results" / key).stat().st_size
                ):
                    problems.append("completed output absent")
            elif state in (
                "failed",
                "interrupted",
                "unknown",
                "rejected",
                "invalid-result",
                "cancelled",
            ):
                problems.append("last execution " + state)
            elif state != "reviewed-unknown" and stamp - created > 1000:
                problems.append("unsettled execution")
    finally:
        con.close()
    if d.name in LAG and (d.name != "infra" or spec.get("mission") == "infra-operator"):
        observation = read(d / "records/observation.json")
        gap = LAG[d.name]
        if (
            d.name == "shop"
            and read(d / "shop-record.json").get("time_sensitive") is True
        ):
            gap = 2100
        if d.name == "research" and now.weekday() < 5 and now.hour >= 10:
            gap = min(
                gap,
                stamp
                - int(
                    now.replace(hour=9, minute=0, second=0, microsecond=0).timestamp()
                ),
            )
        if stamp - observation.get("checked", 0) > gap:
            problems.append("missing scheduled observation")
        if observation.get("state") in ("source_failed", "needs_review"):
            problems.append(observation["state"])
        checkpoint = read(d / "records/checkpoint.json")
        if (
            observation.get("state") == "admitted"
            and observation.get("task") != checkpoint.get("id")
            and stamp - observation["checked"] > 1000
        ):
            problems.append("missing scheduled completion")
        if checkpoint:
            result = d / checkpoint["checkpoint_ref"]
            if (
                not result.is_file()
                or hashlib.sha256(result.read_bytes()).hexdigest()
                != checkpoint["result_sha256"]
            ):
                problems.append("checkpoint failed verification")
        elif observation.get("state") == "quiet":
            problems.append("unverified observation")
    return problems


def collect(state, agents, now):
    services = {}
    failures = {}
    for role, spec in agents.items():
        d = state / role
        unit = f"hermes-mission@{role}.service"
        mode = system("is-enabled", unit)
        if mode == "disabled" and (d / "applied.json").exists():
            services[role] = "paused"
            continue
        try:
            issues = inspect_output(d, spec, now)
            if mode != "enabled" or system("is-active", unit) != "active":
                issues.append("gateway unavailable")
            if system("is-active", f"hermes-inference@{role}.service") != "active":
                issues.append("broker unavailable")
        except Exception as error:
            issues = ["observation failed " + type(error).__name__]
        services[role] = "attention" if issues else "checks passed"
        for reason in issues:
            failures[role + "/" + reason] = role
    if (
        system("is-active", "hermes-tasks.timer") != "active"
        or system("show", "hermes-tasks.service", "-p", "Result", "--value")
        != "success"
    ):
        failures["scheduler/inactive or last tick failed"] = "scheduler"
    return services, failures


def publish(root, services, failures, stamp, times=None):
    root.mkdir(mode=0o700, exist_ok=True)
    previous = read(root / "status.json").get("incidents", {})
    active = {}
    events = []
    for reason, owner in failures.items():
        incident = previous.get(reason)
        if not incident:
            incident = {
                "id": hashlib.sha256(f"{reason}/{stamp}".encode()).hexdigest()[:16],
                "first": stamp,
                "owner": owner,
                "reason": reason,
                "severity": "attention",
                "policy": "inspect current status and require a fresh passing output check",
            }
            events.append(dict(incident, event="opened"))
        active[reason] = dict(incident, last=stamp, suspended=False)
    for reason, incident in previous.items():
        if reason not in failures:
            if services.get(incident["owner"]) == "paused":
                # Suspend rather than claim a stopped mission has recovered.
                active[reason] = dict(incident, suspended=True)
            elif services.get(incident["owner"]) == "attention":
                active[reason] = incident
            else:
                events.append(dict(incident, event="check_restored", last=stamp))
    for event in events:
        # Stable per-incident paths also make duplicate delivery harmless.
        store(root / (event["id"] + "-" + event["event"] + ".json"), event)
        print(event["event"], event["id"], event["reason"], flush=True)
    status = {
        "checked": stamp,
        "services": services,
        "incidents": active,
        "receipt_times": times or {},
    }
    store(root / "status.json", status)
    return status


def summary(state, now, status):
    lines = []
    for role in LAG:
        record = read(state / role / "records/checkpoint.json")
        if (
            record
            and datetime.datetime.fromtimestamp(record["settled_at"], now.tzinfo).date()
            == now.date()
        ):
            lines.append(
                f"{role}: {record['scope_ref']} — hermes-fleet result {role} {record['id']}"
            )
    waiting = [
        entry["reason"]
        for entry in status["incidents"].values()
        if not entry.get("suspended")
    ]
    infra = state / "infra/records"
    receipt = read(infra / "last-action.json")
    if receipt:
        dest = lines if receipt["outcome"].startswith("verified:") else waiting
        dest.append(
            "infra last action — "
            + receipt["key"]
            + " "
            + receipt["outcome"]
            + " — hermes-fleet result infra "
            + receipt["id"]
        )
    observation = read(infra / "observation.json")
    current = observation.get("issues")
    if current is None:
        current = read(infra / "checkpoint.json").get("evidence", {}).get("issues", {})
    if current:
        for source, issue in sorted(current.items()):
            if isinstance(issue, dict):
                details = [issue.get("result", "unknown"), *issue.get("signals", [])]
                if issue.get("retrying"):
                    details.append("retry in progress")
                issue = ", ".join(details)
            elif isinstance(issue, list):
                issue = ", ".join(sorted(set(issue)))
            waiting.append(f"infra — {source} — {issue}")
    return {"reports": lines, "waiting": waiting}


def main():
    os.umask(0o077)
    now = datetime.datetime.now(ZoneInfo(read(ROOT / "host.json")["timezone"]))
    if sys.argv[1:] == ["--canary"]:
        directory = STATE / "watch-canary"
        with tempfile.TemporaryDirectory(dir=directory.parent) as scratch:
            d = Path(scratch)
            (d / "last-tick").touch()
            with closing(sqlite3.connect(d / "tasks.db", isolation_level=None)) as con:
                con.execute("CREATE TABLE tasks(id,state,created)")
                con.execute(
                    "INSERT INTO tasks VALUES('canary','completed',?)",
                    (int(time.time()),),
                )
            for _ in range(2):
                issues = inspect_output(d, {}, now)
                assert issues == ["completed output absent"]
                publish(
                    directory,
                    {"test": "attention"},
                    {"test/" + issues[0]: "test"},
                    int(time.time()),
                )
            (d / "results").mkdir()
            (d / "results/canary").write_text("canary")
            assert not inspect_output(d, {}, now)
            publish(directory, {"test": "checks passed"}, {}, int(time.time()))
        return
    services, failures = collect(STATE, read(ROOT / "agents.json"), now)
    times = {}
    for role in services:
        paths = {
            "tick": STATE / role / "last-tick",
            "check": STATE / role / "records/observation.json",
            "saved": STATE / role / "records/checkpoint.json",
        }
        times[role] = {
            key: datetime.datetime.fromtimestamp(
                path.stat().st_mtime, now.tzinfo
            ).isoformat(timespec="seconds")
            for key, path in paths.items()
            if path.is_file()
        }
    status = publish(STATE / "watch", services, failures, int(now.timestamp()), times)
    if now.hour >= 17:
        dest = STATE / "watch" / f"summary-{now.date()}.json"
        if not dest.exists():
            record = summary(STATE, now, status)
            if any(record.values()):
                store(dest, record)


if __name__ == "__main__":
    main()
