#!/usr/bin/python3
"""Host-side owner commands. No command socket or Docker access inside Hermes."""

import argparse
import difflib
import fcntl
import json
import os
import re
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import tasks

SPECIALISTS = ("steward", "research", "shop", "ops")

ROOT = Path(__file__).resolve().parent
STATE = Path.home() / ".local/share/hermes-agents"
HOST = (
    json.loads((ROOT / "host.json").read_text())
    if (ROOT / "host.json").exists()
    else {}
)
NAME = re.compile("[a-z][a-z0-9-]{0,29}")


def check(value, message):
    if not value:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text())


def write(path, data, mode=0o600):
    tmp = path.with_suffix(path.suffix + ".new")
    tmp.write_text(data)
    tmp.chmod(mode)
    tmp.replace(path)


def pretty(data):
    return json.dumps(data, sort_keys=True, indent=2) + "\n"


@contextmanager
def locked(directory, *, skip_busy=False):
    directory.mkdir(mode=0o700, exist_ok=True, parents=True)
    with (directory / ".lock").open("a") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | (fcntl.LOCK_NB if skip_busy else 0))
        except BlockingIOError:
            yield False
            return
        yield True


def inventory():
    entries = read(ROOT / "agents.json")
    for draft in STATE.glob("*/draft.json"):
        check(
            draft.parent.name not in entries,
            "remove duplicate local draft after promotion",
        )
        entries[draft.parent.name] = read(draft)
    uids = set()
    for name, spec in entries.items():
        check(NAME.fullmatch(name), "invalid agent name")
        for field in ("mission", "route", "release"):
            check(NAME.fullmatch(spec[field]), "invalid reference")
        uid = spec["uid"]
        check(61000 <= uid <= 61999 and uid not in uids, "invalid or duplicate UID")
        uids.add(uid)
        if "brief" in spec:
            check(
                spec["mission"] == "personal-brief"
                and re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", spec["brief"]),
                "invalid brief",
            )
        if spec.get("watch_backup"):
            check(spec["mission"] == "infra-observer", "invalid backup watch")
    return entries


def resolve(name, spec):
    if name in SPECIALISTS or spec["mission"] in SPECIALISTS:
        check(
            spec["mission"] == name
            and spec["route"] == "local-only"
            and not spec.get("instructions"),
            "specialist identity mismatch",
        )
    if spec["mission"] == "infra-operator":
        check(
            name == "infra" and not spec.get("instructions"),
            "operator requires infra identity",
        )
    route = read(ROOT / "routes" / (spec["route"] + ".json"))
    if not route.get("enabled", True):
        raise ValueError("route disabled, no hosted access or budget")
    check(
        route["scope"]
        == {
            "personal-brief": "private",
            "infra-observer": "operations",
            "infra-operator": "operations",
            "local-assistant": "none",
            **dict.fromkeys(SPECIALISTS, "none"),
        }[spec["mission"]],
        "mission and route have different data scopes",
    )
    route.update(HOST["models"][route["model"]])
    check(
        re.fullmatch(r"http://localhost:[0-9]{1,5}/v1", route["endpoint"])
        and route["node"] == HOST["host"],
        "pilot requires a leased on-host model",
    )
    release = read(ROOT / "releases" / (spec["release"] + ".json"))
    image = json.loads(
        subprocess.check_output(
            ["docker", "image", "inspect", "local/hermes-agents:" + spec["release"]]
        )
    )[0]
    check(
        image["Config"]["Labels"]["org.opencontainers.image.revision"]
        == release["source"],
        "image revision does not match release",
    )
    soul = (ROOT / "missions" / (spec["mission"] + ".md")).read_text()
    if name in SPECIALISTS:
        soul = (ROOT / "missions/specialist.md").read_text() + "\n" + soul
    if spec.get("instructions"):
        check(len(spec["instructions"]) <= 8000, "mission too long")
        soul += "\n" + spec["instructions"].strip() + "\n"
    result = dict(
        id=name,
        host=HOST["host"],
        spec=spec,
        route=route,
        image=image["Id"],
        release=release,
        soul=f"Agent ID: {name}\n" + soul,
    )
    result["settings"] = settings(result)
    if name in SPECIALISTS:
        result["settings"].update(
            timezone=HOST["timezone"],
            cron={"max_parallel_jobs": 1, "require_restart_safe_scope": True},
        )
        result["settings"]["agent"].update(run_budget_seconds=600)
    return result


def settings(applied):
    api = {"enabled": True, "port": 8642, "host": "127.0.0.1"}
    return {
        "model": {
            "default": applied["route"]["model"],
            "provider": "custom",
            "base_url": "http://127.0.0.1:9040/v1",
            "context_length": 65536,
        },
        "agent": {"max_turns": 4, "api_max_retries": 1, "auto_recovery_cycles": 0},
        "gateway": {"multiplex_profiles": False, "platforms": {"api_server": api}},
        "platform_toolsets": {"api_server": [], "cron": []},
        "security": {"allow_lazy_installs": False},
        "auxiliary": {"title_generation": {"enabled": False}},
        "terminal": {"cwd": "/opt/data"},
        "fallback_providers": [],
    }


def container(name):
    return "hermes-mission-" + name


def unit(name):
    return "hermes-mission@" + name + ".service"


def ctl(*args, check=True):
    return (
        subprocess.run(
            ["systemctl", "--user", *args], check=check, stdout=subprocess.DEVNULL
        ).returncode
        == 0
    )


def live(name):
    return ctl("is-active", unit(name), check=False)


def verify_home(name, applied):
    d = STATE / name
    check(
        name == applied["id"] and HOST["host"] == applied["host"],
        "wrong mission placement",
    )
    check(
        (d / "config.yaml").read_text() == pretty(applied["settings"])
        and (d / "SOUL.md").read_text() == applied["soul"],
        "managed files drifted",
    )
    volume = json.loads(
        subprocess.check_output(["docker", "volume", "inspect", container(name)])
    )[0]
    check(
        (volume.get("Labels") or {}).get("hermes.id") == name, "wrong volume identity"
    )


def run(name, applied):
    d = STATE / name
    verify_home(name, applied)
    uid = str(applied["spec"]["uid"])
    args = [
        "docker",
        "run",
        "--rm",
        "--init",
        "--name",
        container(name),
        "--read-only",
        "--network=none",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user",
        uid + ":" + uid,
        "--memory=2g",
        "--cpus=2",
        "--pids-limit=192",
        "--tmpfs",
        "/tmp:rw,nosuid,nodev,size=128m",
        "--log-driver=none",
        "--env",
        "OPENAI_API_KEY=loopback-only",
        "--env",
        "OPENAI_BASE_URL=http://127.0.0.1:9040/v1",
        "--mount",
        f"type=volume,src={container(name)},dst=/opt/data,volume-nocopy",
    ]
    for file, target in [
        ("route", "/run/route"),
        ("config.yaml", "/opt/data/config.yaml"),
        ("SOUL.md", "/opt/data/SOUL.md"),
    ]:
        args.extend(["--mount", f"type=bind,src={d / file},dst={target},readonly"])
    os.execvp("docker", [*args, applied["image"]])


def wait_ready(name):
    for _ in range(45):
        if live(name) and (STATE / name / "route/model.sock").is_socket():
            try:
                result = tasks.api(name, "/v1/models")
                if result.get("data"):
                    print(name, "ready")
                    return
            except (OSError, subprocess.SubprocessError):
                pass
        time.sleep(1)
    raise ValueError(
        f"{name} failed readiness, check journalctl --user -u {unit(name)}"
    )


def apply(name, desired, previous):
    d = STATE / name
    if previous:
        verify_home(name, previous)
        if desired == previous:
            ctl("enable", "--now", unit(name))
            return wait_ready(name)
        check(
            (
                previous["spec"]["mission"] == desired["spec"]["mission"]
                or (
                    name == "infra"
                    and {previous["spec"]["mission"], desired["spec"]["mission"]}
                    == {"infra-operator", "infra-observer"}
                )
            )
            and previous["spec"]["uid"] == desired["spec"]["uid"],
            "a change of identity requires a new home",
        )
        check(
            not live(name) and not tasks.busy(d), "pause the mission before changing it"
        )
        tasks.snapshot(d, previous)
    else:
        check(not live(name), "unexpected running unit")
        volume = container(name)
        if (
            subprocess.run(
                ["docker", "volume", "inspect", volume], capture_output=True
            ).returncode
            == 0
        ):
            raise ValueError("unexpected existing volume, restore explicitly")
        subprocess.run(
            ["docker", "volume", "create", "--label", "hermes.id=" + name, volume],
            check=True,
        )
        subprocess.run(
            [
                "docker",
                "run",
                "--rm",
                "--network=none",
                "--read-only",
                "--cap-drop=ALL",
                "--cap-add=CHOWN",
                "--user=0:0",
                "--mount",
                "type=volume,src=" + volume + ",dst=/opt/data,volume-nocopy",
                "--entrypoint=chown",
                desired["image"],
                "{uid}:{uid}".format(**desired["spec"]),
                "/opt/data",
            ],
            check=True,
        )
    (d / "route").mkdir(exist_ok=True)
    (d / "route").chmod(0o711)
    write(d / "config.yaml", pretty(desired["settings"]), 0o444)
    write(d / "SOUL.md", desired["soul"], 0o444)
    write(d / "applied.json", pretty(desired))
    ctl("enable", "--now", unit(name))
    try:
        wait_ready(name)
    except Exception:
        ctl("disable", "--now", unit(name))
        raise


def dispatch(args, name, spec):
    d = STATE / name
    cmd = args.command
    applied = read(d / "applied.json") if (d / "applied.json").exists() else None
    if cmd == "plan":
        desired = resolve(name, spec)
        print(
            "".join(
                difflib.unified_diff(
                    pretty(applied).splitlines(True),
                    pretty(desired).splitlines(True),
                    name + "/installed",
                    name + "/desired",
                )
            )
            or name + " unchanged"
        )
        return
    if cmd == "note":
        import specialists

        check(name == "shop" and applied, "notes belong to shop")
        specialists.shop_note(d, args.id, args.text)
        print("Recorded", args.id)
        return
    if (
        cmd in ("check", "_tick")
        and applied
        and applied["spec"]["mission"] == "infra-operator"
    ):
        import datetime
        from zoneinfo import ZoneInfo
        import operations

        if not live(name):
            check(cmd == "_tick", "mission paused")
            return
        if tasks.busy(d):
            tasks.reconcile(d)
        verify_home(name, applied)
        check(spec == applied["spec"], "apply operator revision first")
        result = operations.check(
            d,
            applied,
            datetime.datetime.now(ZoneInfo(HOST["timezone"])),
            cmd == "check",
        )
        write(d / "last-tick", str(int(time.time())))
        if cmd == "check":
            print(result)
        return
    if cmd == "check":
        import datetime
        from zoneinfo import ZoneInfo

        import specialists

        check(
            name in SPECIALISTS and applied and live(name),
            "expected an active specialist",
        )
        tasks.reconcile(d)
        check(not tasks.busy(d), "mission busy or uncertain")
        print(
            specialists.check(
                d,
                applied,
                HOST,
                datetime.datetime.now(ZoneInfo(HOST["timezone"])),
                True,
            )
            or "see records/observation.json"
        )
        return
    if cmd == "start":
        return apply(name, resolve(name, spec), applied)
    if cmd == "model":
        check(NAME.fullmatch(args.route), "invalid route")
        if args.route == "ops-hosted":
            print(pretty(read(ROOT / "routes/ops-hosted.json")))
            check(args.dry_run, "hosted access disabled")
            return
        wanted = resolve(name, dict(spec, route=args.route))
        print(pretty(wanted["route"]))
        if not args.dry_run:
            check(
                spec["route"] == args.route,
                "approve the route in agents.json and reinstall first",
            )
            apply(name, wanted, applied)
        return
    if not applied:
        check(cmd in ("status", "_tick"), "run start first")
        if cmd == "status":
            print(name, "unprovisioned")
        return
    if cmd == "resolve":
        check(not live(name), "stop the mission and verify the outcome first")
        return tasks.resolve_unknown(d, args.task)
    if cmd == "resume":
        verify_home(name, applied)
        ctl("enable", "--now", unit(name))
        return wait_ready(name)
    if cmd in ("pause", "stop"):
        if applied["spec"]["mission"] == "infra-operator":
            import operations

            operations.withdraw(d)
        if cmd == "pause":
            deadline = time.monotonic() + 240
            while tasks.busy(d):
                tasks.reconcile(d)
                check(time.monotonic() < deadline, "drain incomplete")
                time.sleep(1)
        ctl("disable", "--now", unit(name))
        return
    if cmd == "snapshot":
        verify_home(name, applied)
        check(not live(name) and not tasks.busy(d), "pause first")
        return tasks.snapshot(d, applied)
    if cmd in ("status", "jobs", "result", "_tick"):
        if live(name) and tasks.busy(d):
            tasks.reconcile(d)
        if cmd == "_tick":
            if live(name):
                check(
                    ctl("is-active", f"hermes-inference@{name}.service", check=False),
                    "broker down",
                )
                if not tasks.busy(d):
                    if name in SPECIALISTS:
                        import datetime
                        from zoneinfo import ZoneInfo

                        import specialists

                        specialists.check(
                            d,
                            applied,
                            HOST,
                            datetime.datetime.now(ZoneInfo(HOST["timezone"])),
                        )
                    else:
                        tasks.schedule(d, applied, HOST)
                write(d / "last-tick", str(int(time.time())))
        elif cmd == "status":
            print(
                name,
                "active" if live(name) else "paused",
                applied["host"],
                applied["spec"]["route"],
                applied["route"]["model"],
                applied["image"][:19],
                "last:",
                tasks.latest(d),
                "tick age:",
                str(int(time.time() - (d / "last-tick").stat().st_mtime)) + "s"
                if (d / "last-tick").exists()
                else "none",
                "schedule:",
                applied["spec"].get(
                    "brief",
                    "60s host checks + daily review"
                    if applied["spec"]["mission"] == "infra-operator"
                    else "backup watch"
                    if applied["spec"].get("watch_backup")
                    else {
                        "ops": "60s monitoring",
                        "shop": "08:00/17:00 or 30m",
                        "research": "09:00 weekdays",
                        "steward": "15m + 08:00",
                    }.get(name, "on demand"),
                ),
            )
        else:
            tasks.show(d, getattr(args, "task", None), listing=cmd == "jobs")
        return
    if cmd == "ask":
        check(live(name), "mission paused")
        check(
            not (args.request_id or "").startswith(
                ("review-", "backup-", "brief-", "operate-")
            ),
            "reserved routine ID",
        )
        if tasks.busy(d):
            tasks.reconcile(d)
        text = sys.stdin.read(32001) if args.prompt == "-" else args.prompt
        check(0 < len(text) <= 32000, "empty or oversized input")
        print(
            tasks.ask(
                d, applied, HOST, text, args.request_id, args.session, args.fixture
            )
        )


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(prog="hermes-fleet")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("report", help="local specialist results and independent incidents")
    for cmd in (
        "create",
        "check",
        "note",
        "start",
        "plan",
        "status",
        "ask",
        "jobs",
        "result",
        "pause",
        "stop",
        "resume",
        "snapshot",
        "resolve",
        "model",
        "_run",
        "_tick",
    ):
        p = sub.add_parser(cmd)
        if cmd != "_tick":
            p.add_argument("name", nargs="?" if cmd in ("plan", "status") else None)
        if cmd == "note":
            p.add_argument("--id", required=True)
            p.add_argument("text")
        if cmd == "ask":
            p.add_argument("prompt", help="use - to read private input from stdin")
            p.add_argument("--request-id", default=None)
            p.add_argument("--session", default=None)
            p.add_argument("--fixture", action="store_true", help="skip live inputs")
        elif cmd in ("result", "resolve"):
            p.add_argument("task", nargs="?" if cmd == "result" else None)
            if cmd == "resolve":
                p.add_argument("--reviewed", required=True, action="store_true")
        elif cmd == "create":
            p.add_argument("--from", dest="mission", required=True)
            p.add_argument("--host", required=True)
            p.add_argument(
                "--instructions",
                type=Path,
                help="additional mission in a plain text file",
            )
            p.add_argument("--route", required=True)
        elif cmd == "model":
            p.add_argument("route", type=str)
            p.add_argument("--dry-run", action="store_true")
            p.add_argument("--next-task", action="store_true", required=True)
    args = parser.parse_args()
    check(socket.gethostname().split(".")[0] == HOST["host"], "wrong host")
    if args.command == "report":
        import datetime
        from zoneinfo import ZoneInfo

        import watch

        status = read(STATE / "watch/status.json")
        now = datetime.datetime.now(ZoneInfo(HOST["timezone"]))
        print(
            "Last independent check",
            datetime.datetime.fromtimestamp(status["checked"], now.tzinfo),
        )
        if now.timestamp() - status["checked"] > 180:
            print("WARNING: independent monitor stale")
        summary = watch.summary(STATE, now, status)
        for field, heading in (
            ("reports", "Today's prepared reports"),
            ("waiting", "Needs attention"),
        ):
            if summary[field]:
                print(heading)
                for line in summary[field]:
                    print("  " + line)
        return
    name = getattr(args, "name", None)
    check(name is None or NAME.fullmatch(name), "invalid agent ID")
    if args.command == "_run":
        return run(name, read(STATE / name / "applied.json"))
    if args.command == "create":
        with locked(STATE):
            entries = inventory()
            check(
                args.host == HOST["host"]
                and name not in entries
                and not (STATE / name).exists(),
                "wrong host or duplicate agent",
            )
            check(
                NAME.fullmatch(args.route) and NAME.fullmatch(args.mission),
                "bad reference",
            )
            uid = next(
                n
                for n in range(61003, 62000)
                if n not in [e["uid"] for e in entries.values()]
            )
            draft = dict(
                mission=args.mission, route=args.route, release="pilot", uid=uid
            )
            if args.instructions:
                draft["instructions"] = args.instructions.read_text()
            resolve(name, draft)
            (STATE / name).mkdir()
            write(STATE / name / "draft.json", pretty(draft))
            print(name, "created disabled local draft")
        return
    entries = inventory()
    failed = []
    for agent in [name] if name else entries:
        check(agent in entries, "unknown mission")
        try:
            with locked(STATE / agent, skip_busy=args.command == "_tick") as admitted:
                if admitted:
                    dispatch(args, agent, entries[agent])
        except Exception as error:
            if args.command != "_tick":
                raise
            failed.append(agent + " " + type(error).__name__)
    if failed:
        raise ValueError("tick failed for " + ", ".join(failed))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
