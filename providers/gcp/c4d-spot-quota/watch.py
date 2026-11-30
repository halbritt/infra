#!/usr/bin/python3
"""Manage regional Spot CPU quota for the OpenFOAM pool. Never allocate VMs."""
import fcntl
import json
import subprocess
import sys
import time
from pathlib import Path

PROJECT = "heath-stuff"
ACCOUNT = "halbritt@gmail.com"
SHAPE = "c4d-highcpu-32"
QUOTA = "PREEMPTIBLE-CPUS-per-project-region"
GLOBAL_QUOTA = "CPUS-ALL-REGIONS-per-project"
SERVICE = "compute.googleapis.com"
STEP = 32
CEILING = 512
DAY = 86400
STATE = Path.home() / ".local/state/c4d-spot-quota"


def gcloud(*args):
    command = ["/usr/bin/gcloud", *args, f"--project={PROJECT}", f"--account={ACCOUNT}",
               "--format=json", "--quiet"]
    result = subprocess.run(command, capture_output=True, text=True, timeout=360)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"gcloud exit {result.returncode}")
    return json.loads(result.stdout)


def save(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
    tmp.replace(path)


def plan(limit, pref, last, now, ceiling=CEILING):
    target = min(limit + STEP, ceiling)
    if pref.get("reconciling"):
        return "pending", None
    if limit < 0 or limit >= ceiling:
        return "at ceiling", None
    config = pref.get("quotaConfig", {})
    if int(config.get("grantedValue", 0)) > limit:
        return "awaiting effective quota", None
    if int(config.get("preferredValue", -1)) == target:
        return config.get("stateDetail") or "already requested", None
    if now - last.get("time", 0) < DAY:
        return "cooldown", None
    return "request", target


def process(scope, quota, pref, ceiling, attempts):
    limit = int(quota["limit"])
    now = int(time.time())
    action, target = plan(limit, pref, attempts.get(scope, {}), now, ceiling)
    row = dict(limit=limit, used=int(quota["usage"]), status=action)
    if target is not None:
        regional = scope != "global"
        name = pref["name"].split("/")[-1] if pref else f"openfoam-spot-cpus-{scope}"
        attempts[scope] = dict(time=now, target=target, preference=name)
        save(STATE / "requests.json", attempts)  # Pace retries even after a lost response.
        quota_id = QUOTA if regional else GLOBAL_QUOTA
        dimensions = [f"--dimensions=region={scope}"] if regional else []
        pref = gcloud("beta", "quotas", "preferences", "update", name, "--allow-missing",
                      f"--service={SERVICE}", f"--quota-id={quota_id}", *dimensions,
                      f"--preferred-value={target}", f"--email={ACCOUNT}",
                      "--justification=Incremental CPU quota for independent OpenFOAM hull "
                      f"simulations on 32-vCPU C4D Spot workers. Current {scope} limit is "
                      f"{limit}; requesting {target} vCPUs.")
        row["status"] = "submitted"
    if pref:
        cfg = pref["quotaConfig"]
        row.update(preferred=int(cfg["preferredValue"]), detail=cfg.get("stateDetail", ""),
                   pending=bool(pref.get("reconciling")), trace=cfg.get("traceId"))
    return row


def main():
    STATE.mkdir(parents=True, exist_ok=True)
    history = STATE / "requests.json"
    with (STATE / "watch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        attempts = json.loads(history.read_text()) if history.exists() else {}
        machines = gcloud("compute", "machine-types", "list", f"--filter=name={SHAPE}")
        regions = sorted({m["zone"].split("/")[-1].rsplit("-", 1)[0]
                          for m in machines if m["name"] == SHAPE})
        if not regions:
            raise RuntimeError(f"no regions discovered for {SHAPE}")
        quotas = {r["name"]: {v["metric"]: v for v in r["quotas"]}
                  for r in gcloud("compute", "regions", "list")}
        effective = {r: quotas[r]["PREEMPTIBLE_CPUS"] for r in regions}
        project = gcloud("compute", "project-info", "describe")
        global_cpu = next((q for q in project["quotas"] if q["metric"] == "CPUS_ALL_REGIONS"), None)
        prefs = {}
        for p in gcloud("beta", "quotas", "preferences", "list"):
            if p.get("service") != SERVICE or p["quotaId"] not in (GLOBAL_QUOTA, QUOTA):
                continue
            scope = "global" if p["quotaId"] == GLOBAL_QUOTA else p["dimensions"]["region"]
            if scope in prefs:
                raise RuntimeError(f"ambiguous quota preferences for {scope}")
            prefs[scope] = p
        ceilings = dict.fromkeys(regions, CEILING)
        if global_cpu:
            ceilings["global"] = sum(min(CEILING, int(q["limit"])) if int(q["limit"]) >= 0
                                     else CEILING for q in effective.values())
            effective["global"] = global_cpu
        status = {}
        errors = []
        for scope, quota in effective.items():
            try:
                status[scope] = process(scope, quota, prefs.get(scope, {}), ceilings[scope], attempts)
            except (RuntimeError, subprocess.TimeoutExpired, KeyError, ValueError) as exc:
                status[scope] = {"error": str(exc)}
                errors.append(scope)
            print(scope, json.dumps(status[scope]), flush=True)
        snapshot = dict(checked=int(time.time()), project=PROJECT, global_cpu=status.pop("global", None),
                        regions=status)
        save(STATE / "status.json", snapshot)
        if errors:
            sys.exit("Quota check failed for: " + ", ".join(errors))


if __name__ == "__main__":
    main()
