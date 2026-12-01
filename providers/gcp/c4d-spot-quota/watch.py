#!/usr/bin/python3
"""Manage incremental CPU and GPU quota requests for Spot workers. Never allocate VMs."""
from datetime import datetime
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
GPU_SHAPE = "g4-standard-96"
GPU_QUOTA = "PREEMPTIBLE-NVIDIA-RTX-PRO-6000-GPUS-per-project-region"
GLOBAL_GPU_QUOTA = "GPUS-ALL-REGIONS-per-project"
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


def plan(limit, pref, last, now, ceiling=CEILING, step=STEP, retry_denials=False):
    target = min(limit + step, ceiling)
    if pref.get("reconciling"):
        return "pending", None
    if limit < 0 or limit >= ceiling:
        return "at ceiling", None
    config = pref.get("quotaConfig", {})
    if int(config.get("grantedValue", 0)) > limit:
        return "awaiting effective quota", None
    if int(config.get("preferredValue", -1)) == target:
        detail = config.get("stateDetail") or "already requested"
        if not retry_denials or "denied" not in detail.lower():
            return detail, None
        updated = datetime.fromisoformat(pref["updateTime"].replace("Z", "+00:00")).timestamp()
        if now - updated < DAY:
            return detail, None
    if now - last.get("time", 0) < DAY:
        return "cooldown", None
    return "request", target


def process(scope, quota, pref, ceiling, attempts, gpu=False):
    limit = int(quota["limit"])
    now = int(time.time())
    action, target = plan(limit, pref, attempts.get(scope, {}), now, ceiling,
                          step=1 if gpu else STEP, retry_denials=gpu)
    row = dict(limit=limit, status=action)
    if "usage" in quota:
        row["used"] = int(quota["usage"])
    if target is not None:
        regional = scope != "global"
        prefix = "g4-spot-gpus" if gpu else "openfoam-spot-cpus"
        name = pref["name"].split("/")[-1] if pref else f"{prefix}-{scope}"
        attempts[scope] = dict(time=now, target=target, preference=name)
        save(STATE / "requests.json", attempts)  # Pace retries even after a lost response.
        quota_id = QUOTA if regional else GLOBAL_QUOTA
        reason = f"Incremental quota for OpenFOAM simulations on 32-vCPU C4D Spot workers: {limit} to {target} vCPUs."
        if gpu:
            quota_id = GPU_QUOTA if regional else GLOBAL_GPU_QUOTA
            reason = (f"Increment from {limit} to {target} GPUs for one g4-standard-96 Spot VM "
                      "with two co-located RTX PRO 6000 GPUs for a ten-hour hull simulation.")
        dimensions = [f"--dimensions=region={scope}"] if regional else []
        pref = gcloud("beta", "quotas", "preferences", "update", name, "--allow-missing",
                      f"--service={SERVICE}", f"--quota-id={quota_id}", *dimensions,
                      f"--preferred-value={target}", f"--email={ACCOUNT}",
                      f"--justification={reason}")
        row["status"] = "submitted"
    if pref:
        cfg = pref["quotaConfig"]
        row.update(preferred=int(cfg["preferredValue"]), detail=cfg.get("stateDetail", ""),
                   pending=bool(pref.get("reconciling")), trace=cfg.get("traceId"))
    return row


def gpu_limits(info):
    limits = {}
    for entry in info["dimensionsInfos"]:
        for region in entry["applicableLocations"]:
            limits[region] = {"limit": int(entry["details"]["value"])}
    # A regional override takes precedence over a shared default.
    for entry in info["dimensionsInfos"]:
        region = entry.get("dimensions", {}).get("region")
        if region:
            limits[region] = {"limit": int(entry["details"]["value"])}
    return limits


def main(gpu=False):
    STATE.mkdir(parents=True, exist_ok=True)
    history = STATE / "requests.json"
    with (STATE / "watch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        attempts = json.loads(history.read_text()) if history.exists() else {}
        shape = GPU_SHAPE if gpu else SHAPE
        machines = gcloud("compute", "machine-types", "list", f"--filter=name={shape}")
        regions = sorted({m["zone"].split("/")[-1].rsplit("-", 1)[0]
                          for m in machines if m["name"] == shape})
        if not regions:
            raise RuntimeError(f"no regions discovered for {shape}")
        project = gcloud("compute", "project-info", "describe")
        if gpu:
            info = gcloud("beta", "quotas", "info", "describe", GPU_QUOTA, f"--service={SERVICE}")
            limits = gpu_limits(info)
            effective = {r: limits[r] for r in regions}
            global_metric = "GPUS_ALL_REGIONS"
            global_id, region_id = GLOBAL_GPU_QUOTA, GPU_QUOTA
        else:
            quotas = {r["name"]: {v["metric"]: v for v in r["quotas"]}
                      for r in gcloud("compute", "regions", "list")}
            effective = {r: quotas[r]["PREEMPTIBLE_CPUS"] for r in regions}
            global_metric = "CPUS_ALL_REGIONS"
            global_id, region_id = GLOBAL_QUOTA, QUOTA
        global_limit = next((q for q in project["quotas"] if q["metric"] == global_metric), None)
        prefs = {}
        for p in gcloud("beta", "quotas", "preferences", "list"):
            if p.get("service") != SERVICE or p["quotaId"] not in (global_id, region_id):
                continue
            scope = "global" if p["quotaId"] == global_id else p["dimensions"]["region"]
            if scope in prefs:
                raise RuntimeError(f"ambiguous quota preferences for {scope}")
            prefs[scope] = p
        ceilings = dict.fromkeys(regions, 2 if gpu else CEILING)
        if global_limit:
            ceilings["global"] = 2 if gpu else sum(min(CEILING, int(q["limit"])) if int(q["limit"]) >= 0
                                     else CEILING for q in effective.values())
            effective["global"] = global_limit
        status = {}
        errors = []
        for scope, quota in effective.items():
            try:
                status[scope] = process(scope, quota, prefs.get(scope, {}), ceilings[scope], attempts, gpu=gpu)
            except (RuntimeError, subprocess.TimeoutExpired, KeyError, ValueError) as exc:
                status[scope] = {"error": str(exc)}
                errors.append(scope)
            print(scope, json.dumps(status[scope]), flush=True)
        snapshot = dict(checked=int(time.time()), project=PROJECT, regions=status)
        snapshot["global_gpu" if gpu else "global_cpu"] = status.pop("global", None)
        save(STATE / "status.json", snapshot)
        if errors:
            sys.exit("Quota check failed for: " + ", ".join(errors))


if __name__ == "__main__":
    if sys.argv[1:] == ["--gpu"]:
        STATE = STATE.with_name("g4-spot-quota")
        main(gpu=True)
    elif not sys.argv[1:]:
        main()
    else:
        sys.exit("usage: quota-watch [--gpu]")
