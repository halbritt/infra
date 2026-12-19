"""Proximal's operator runbooks. All command arguments come from host policy."""

import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import time

# These are independently recoverable services. A failed unit must also be
# enabled, settled, out of jobs and have a failing endpoint before a start.
ENDPOINTS = {
    "user:agent-board.service": ("127.0.0.1", 8787, "/"),
    "user:artifact.service": ("127.0.0.1", 8879, "/"),
    "user:tailscale-index.service": ("127.0.0.1", 3912, "/"),
    "user:md-serve.service": ("127.0.0.1", 8080, "/"),
    "user:agent-usage.service": ("127.0.0.1", 8796, "/"),
    "system:prometheus-node-exporter.service": ("100.85.100.81", 9100, "/metrics"),
    "system:prometheus-postgres-exporter.service": ("100.85.100.81", 9187, "/metrics"),
    "system:prometheus-postgres-exporter-gpufleet.service": (
        "100.85.100.81",
        9188,
        "/metrics",
    ),
    "system:nvidia_gpu_exporter.service": ("100.85.100.81", 9835, "/metrics"),
}
TIMERS = {
    "user:hermes-watch.timer",
    "system:restic-backup.timer",
    "system:logrotate.timer",
}
CRITICAL = {
    "system:docker.service",
    "system:postgresql@19-main.service",
    "system:ssh.service",
    "system:tailscaled.service",
    "system:llama-server.service",
    "system:cloudflared.service",
    "system:victoriametrics.service",
    "system:vmalert.service",
    "user:cairn-api.service",
    "user:gpu-fleet-heartbeat.service",
    "user:hermes-tasks.timer",
}
LOG = "system:logrotate.service"
BACKUP = "system:restic-backup.service"
OLD = Path("/etc/logrotate.d/cloud-init")
CURRENT = Path("/etc/logrotate.d/cloud-init-base")
SAVED = Path("/var/backups/hermes-logrotate-cloud-init.obsolete")
PROPS = (
    "Id,LoadState,ActiveState,UnitFileState,Transient,Job,NeedDaemonReload,"
    "StateChangeTimestampMonotonic,ExecMainExitTimestampMonotonic,ExecMainExitTimestamp,"
    "Result,ExecMainStatus,InvocationID"
)
ERRORS = (OSError, ValueError, subprocess.SubprocessError, http.client.HTTPException)


def command(*args, timeout=5):
    return subprocess.check_output(
        args,
        timeout=timeout,
        text=True,
        errors="replace",
        stderr=subprocess.DEVNULL,
        env=dict(os.environ, LC_ALL="C"),
    )


def system(scope, *args):
    return command(
        "systemctl", *(["--user"] if scope == "user" else []), "--no-pager", *args
    )


def units(scope):
    unsettled = system(
        scope,
        "list-units",
        "--state=failed,activating",
        "--type=service,timer",
        "--plain",
        "--no-legend",
    )
    names = {
        k.split(":")[1]
        for k in set(ENDPOINTS) | TIMERS | CRITICAL | {LOG, BACKUP}
        if k.startswith(scope + ":")
    }
    names.update(
        line.split()[0]
        for line in unsettled.splitlines()
        if line.strip()
        and re.fullmatch(
            r"[a-zA-Z0-9_@.][a-zA-Z0-9_@.-]*\.(?:service|timer)", line.split()[0]
        )
    )
    raw = system(scope, "show", "--property=" + PROPS, "--", *sorted(names))
    for block in raw.strip().split("\n\n"):
        props = dict(line.split("=", 1) for line in block.splitlines() if "=" in line)
        if props.get("Transient") == "no" and props.get("Id") in names:
            yield scope + ":" + props["Id"], props


def probe(endpoint):
    host, port, path = endpoint
    conn = http.client.HTTPConnection(host, port, timeout=1.5)
    try:
        conn.request("GET", path)
        response = conn.getresponse()
        return response.status
    except ConnectionRefusedError:
        return "refused"
    except ERRORS:
        return "unavailable"
    finally:
        conn.close()


ALERTMANAGER = ("100.85.100.81", 9093)


def alerts():
    """Active Prometheus alerts as notified by Alertmanager, with annotations."""
    conn = http.client.HTTPConnection(*ALERTMANAGER, timeout=2)
    try:
        conn.request(
            "GET",
            "/api/v2/alerts?active=true&silenced=false&inhibited=false&unprocessed=false",
        )
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError("alert source unavailable")
        body = json.loads(response.read(1024 * 1024))
        if not isinstance(body, list):
            raise ValueError("alert source error")
        for alert in body:
            labels = alert.get("labels") or {}
            annotations = alert.get("annotations") or {}
            if (alert.get("status") or {}).get("state") != "active":
                continue
            yield {
                "id": "/".join(
                    re.sub(r"[^A-Za-z0-9_.:-]", "_", labels.get(k, "unknown"))[:80]
                    for k in ("severity", "alertname", "instance")
                ),
                "fingerprint": re.sub(
                    r"[^A-Za-z0-9_.:-]", "_", str(alert.get("fingerprint", ""))
                )[:80],
                "summary": str(annotations.get("summary", ""))[:300],
                "description": str(annotations.get("description", ""))[:600],
                "startsAt": str(alert.get("startsAt", ""))[:40],
            }
    finally:
        conn.close()


def diagnosis(scope, props):
    # Inspect the current failed invocation only. No raw logs enter the model.
    invocation = props.get("InvocationID", "")
    if not re.fullmatch("[0-9a-f]{32}", invocation):
        return []
    try:
        text = command(
            "journalctl",
            *(["--user"] if scope == "user" else []),
            "--no-pager",
            "-o",
            "cat",
            "-n",
            "35",
            "_SYSTEMD_INVOCATION_ID=" + invocation,
        ).lower()
    except ERRORS:
        return ["journal unavailable"]
    return [
        signal
        for signal in (
            "permission denied",
            "no space left",
            "timed out",
            "timeout",
            "connection refused",
            "no such file",
            "duplicate log entry",
            "address already in use",
            "out of memory",
            "authentication failed",
            "traceback",
            "assertionerror",
            "test failed",
            "rate limit",
            "failed to connect",
            "lock held",
            "unreachable",
            "invalid configuration",
            "publication validation failed",
            "delivery uncertainty",
        )
        if signal in text
    ]


def logcheck():
    check = subprocess.run(
        [
            "/usr/bin/sudo",
            "-n",
            "/usr/sbin/logrotate",
            "--debug",
            "/etc/logrotate.conf",
        ],
        capture_output=True,
        text=True,
        timeout=8,
        env=dict(os.environ, LC_ALL="C"),
    )
    return check.returncode, [
        line for line in check.stderr.splitlines() if line.startswith("error:")
    ]


def duplicate():
    if os.path.lexists(SAVED) or any(
        p.is_symlink() or not p.is_file() or p.stat().st_uid or p.stat().st_mode & 0o022
        for p in (OLD, CURRENT)
    ):
        return None
    data = OLD.read_bytes()
    if not data or data != CURRENT.read_bytes():
        return None
    checksum = hashlib.md5(data, usedforsecurity=False).hexdigest()
    for package, path, suffix in (
        ("cloud-init", OLD, " obsolete"),
        ("cloud-init-base", CURRENT, ""),
    ):
        entries = command(
            "dpkg-query", "-W", "-f=${Status}\n${Conffiles}\n", package
        ).splitlines()
        if (
            entries[0] != "install ok installed"
            or f" {path} {checksum}{suffix}" not in entries
        ):
            return None
    rc, errors = logcheck()
    if (
        rc == 1
        and len(errors) == 2
        and errors[0].startswith(
            "error: cloud-init-base:1 duplicate log entry for /var/log/cloud-init"
        )
        and errors[1] == "error: found error in file cloud-init-base, skipping"
    ):
        return hashlib.sha256(data).hexdigest()


def rotation_space():
    fs = os.statvfs("/var/log")
    available = fs.f_bavail * fs.f_frsize
    size = int(
        command(
            "/usr/bin/sudo",
            "-n",
            "/usr/bin/du",
            "-sx",
            "-B1",
            "--apparent-size",
            "/var/log",
        ).split()[0]
    )
    if available < 2 * size + 10 * 2**30 or fs.f_favail < 1024:
        return None
    return "space check passed, free space exceeds twice /var/log plus 10 GiB"


def eligible(key, p, http):
    if (
        p["ActiveState"] != "failed"
        or p["LoadState"] != "loaded"
        or p["Job"]
        or p["NeedDaemonReload"] != "no"
        or p["Transient"] != "no"
        or time.monotonic() - int(p["StateChangeTimestampMonotonic"]) / 1e6 < 90
    ):
        return None
    if key == LOG:
        sha = duplicate()
        space = rotation_space() if sha else None
        if space:
            return (
                "quarantine obsolete identical cloud-init rule, validate and run normal logrotate, "
                + space,
                sha,
            )
    elif p["UnitFileState"] == "enabled":
        if key in TIMERS or (key in ENDPOINTS and http == "refused"):
            return "start failed unit and verify health", None
    return None


def collect():
    from concurrent.futures import ThreadPoolExecutor

    problems = {}
    offers = {}
    facts = {}
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    with ThreadPoolExecutor(max_workers=6) as pool:
        http = dict(zip(ENDPOINTS, pool.map(probe, ENDPOINTS.values())))
    for scope in ("system", "user"):
        try:
            inventory = dict(units(scope))
        except ERRORS:
            problems[scope] = "systemd inspection failed"
            continue
        for key in set(ENDPOINTS) | CRITICAL | TIMERS | {BACKUP}:
            if key.startswith(scope + ":") and key not in inventory:
                problems[key] = "missing unit"
        for key, p in inventory.items():
            state = p["ActiveState"]
            if state == "activating":
                facts.setdefault("starting", []).append(key)
            if key == BACKUP:
                facts["restic"] = [state, p["Result"], p["ExecMainExitTimestamp"]]
                age = time.monotonic() - int(p["ExecMainExitTimestampMonotonic"]) / 1e6
                if state == "inactive" and (
                    p["Result"] != "success"
                    or age > 30 * 3600
                    or not p["ExecMainExitTimestamp"]
                ):
                    problems[key] = (
                        "last backup failed or no successful completion in 30h"
                    )
            if key in set(ENDPOINTS) | TIMERS | CRITICAL and state != "active":
                problems[key] = state
            if key in http and http[key] != 200:
                problems[key] = f"{state}, HTTP {http[key]}"
            if state != "failed":
                continue
            problems[key] = dict(
                result=p["Result"],
                exit=p.get("ExecMainStatus"),
                at=p.get("ExecMainExitTimestamp"),
                signals=diagnosis(scope, p),
            )
            try:
                action = eligible(key, p, http.get(key))
            except ERRORS:
                problems[key]["preflight"] = "unavailable"
                continue
            if action:
                offers[key] = dict(
                    action=action[0],
                    sha256=action[1],
                    boot=boot,
                    failure=p["StateChangeTimestampMonotonic"],
                )
    try:
        firing = sorted(alerts(), key=lambda alert: alert["id"])
    except (*ERRORS, KeyError, TypeError, AttributeError):
        firing = None
        problems["alerts"] = "inspection failed"
    else:
        if firing:
            problems["alerts"] = [alert["id"] for alert in firing]
    for path in ("/", "/srv/ssd1", "/srv/ssd2", "/srv/ssd3", "/nvr"):
        if not os.path.ismount(path):
            problems[path] = "mount absent"
            continue
        fs = os.statvfs(path)
        free = fs.f_bavail * fs.f_frsize // 2**30
        facts[path + " free GiB"] = free
        percent = round(100 * fs.f_bavail / fs.f_blocks, 1)
        facts[path + " available percent"] = percent
        if free < 10:
            problems[path] = "low absolute headroom (under 10 GiB free)"
        elif percent < 15:
            problems[path] = (
                "capacity warning (under 15% free), review growth before any cleanup"
            )
        if fs.f_files and fs.f_favail < fs.f_files * 0.05:
            problems[path + " inodes"] = "low"
    facts["load_1m"] = round(os.getloadavg()[0], 2)
    facts["http"] = http
    return dict(issues=problems, actions=offers, measurements=facts, alerts=firing or [])


def start(key):
    scope, name = key.split(":")
    args = (
        ["systemctl", "--user"]
        if scope == "user"
        else ["/usr/bin/sudo", "-n", "/usr/bin/systemctl"]
    )
    command(*args, "start", "--", name, timeout=18)


def repair(key, offer):
    # Called under the infra lock only after a durable one-attempt receipt.
    if (
        key not in set(ENDPOINTS) | TIMERS | {LOG}
        or collect()["actions"].get(key) != offer
    ):
        return "withheld: fault or preconditions changed"
    scope = key.split(":")[0]
    if key == LOG:
        if duplicate() != offer["sha256"]:
            return "withheld: logrotate inputs changed"
        command("/usr/bin/sudo", "-n", "/usr/bin/mv", "-nT", "--", str(OLD), str(SAVED))
        if (
            os.path.lexists(OLD)
            or hashlib.sha256(SAVED.read_bytes()).hexdigest() != offer["sha256"]
        ):
            return "escalate: quarantine uncertain"
        try:
            valid = logcheck() == (0, []) and CURRENT.read_bytes() == SAVED.read_bytes()
        except ERRORS:
            valid = False
        if not valid:
            command(
                "/usr/bin/sudo", "-n", "/usr/bin/mv", "-nT", "--", str(SAVED), str(OLD)
            )
            if not os.path.lexists(SAVED) and OLD.read_bytes() == CURRENT.read_bytes():
                return "rolled back: logrotate validation failed"
            return "escalate: rollback uncertain"
        start(key)
        p = dict(units(scope))[key]
        if (
            p["Result"] == "success"
            and p["ActiveState"] == "inactive"
            and int(p["ExecMainExitTimestampMonotonic"]) > int(offer["failure"])
            and logcheck() == (0, [])
        ):
            return f"verified: obsolete rule saved at {SAVED}, config valid, normal logrotate succeeded"
        return "escalate: check logrotate after quarantine"
    start(key)
    for _ in range(6):
        time.sleep(1)
        p = dict(units(scope))[key]
        if p["ActiveState"] == "active" and (
            key in TIMERS or probe(ENDPOINTS[key]) == 200
        ):
            return "verified: active" + (", HTTP 200" if key in ENDPOINTS else "")
    return "escalate: start did not restore health"
