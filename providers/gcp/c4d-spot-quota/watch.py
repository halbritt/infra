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


def submit_preference(command, attempts, key, target, name):
    # All three jobs share the project's daily Cloud Quotas write allowance.
    gate = STATE.parent / "gce-quota-submissions"
    gate.mkdir(exist_ok=True)
    with (gate / "write.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        now = int(time.time())
        backoff = gate / "retry.json"
        if backoff.exists() and json.loads(backoff.read_text())["after"] > now:
            return None
        previous = attempts.get(key)
        attempts[key] = dict(time=now, target=target, preference=name)
        save(STATE / "requests.json", attempts)
        try:
            return gcloud(*command)
        except RuntimeError as exc:
            if "Quota Increase Requests per day" not in str(exc) or "429" not in str(exc):
                raise
            save(backoff, {"after": now + 3600, "reason": "daily quota-request limit"})
            # A definite rejection did not submit a preference.
            if previous is None:
                attempts.pop(key)
            else:
                attempts[key] = previous
            save(STATE / "requests.json", attempts)
            return None


def process(scope, quota, pref, ceiling, attempts, gpu=False, policy=None):
    regional = scope != "global"
    quota_id = QUOTA if regional else GLOBAL_QUOTA
    step, prefix, dimensions = STEP, "openfoam-spot-cpus", {}
    if regional:
        dimensions["region"] = scope
    if gpu:
        quota_id = GPU_QUOTA if regional else GLOBAL_GPU_QUOTA
        step, prefix = 1, "g4-spot-gpus"
    if policy:
        quota_id, step, prefix, extra = policy
        dimensions.update(extra)
    key = f"{prefix}/{scope}" if policy else scope
    limit = int(quota["limit"])
    now = int(time.time())
    action, target = plan(limit, pref, attempts.get(key, {}), now, ceiling,
                          step=step, retry_denials=True)
    row = dict(limit=limit, status=action)
    if "usage" in quota:
        row["used"] = int(quota["usage"])
    if target is not None:
        name = pref["name"].split("/")[-1] if pref else f"{prefix}-{scope}"
        reason = (f"Incremental {quota_id} request from {limit} to {target} for "
                  "CPU and GPU build, hull simulation and benchmarking workers.")
        dimension_args = ["--dimensions=" + ",".join(f"{k}={v}" for k, v in dimensions.items())] if dimensions else []
        command = ["beta", "quotas", "preferences", "update", name, "--allow-missing",
                      f"--service={SERVICE}", f"--quota-id={quota_id}", *dimension_args,
                      f"--preferred-value={target}", f"--email={ACCOUNT}",
                      f"--justification={reason}"]
        updated = submit_preference(command, attempts, key, target, name)
        row["status"] = "submitted" if updated else "deferred: project daily request limit"
        pref = updated or pref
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
        if not gpu:
            quotas = {r["name"]: {v["metric"]: v for v in r["quotas"]}
                      for r in gcloud("compute", "regions", "list")}
            regions = sorted(r for r in quotas if "PREEMPTIBLE_CPUS" in quotas[r])
        else:
            machines = gcloud("compute", "machine-types", "list", f"--filter=name={GPU_SHAPE}")
            regions = sorted({m["zone"].split("/")[-1].rsplit("-", 1)[0]
                              for m in machines if m["name"] == GPU_SHAPE})
        if not regions:
            raise RuntimeError("no applicable regions discovered")
        project = gcloud("compute", "project-info", "describe")
        if gpu:
            info = gcloud("beta", "quotas", "info", "describe", GPU_QUOTA, f"--service={SERVICE}")
            limits = gpu_limits(info)
            effective = {r: limits[r] for r in regions}
            global_metric = "GPUS_ALL_REGIONS"
            global_id, region_id = GLOBAL_GPU_QUOTA, GPU_QUOTA
        else:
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
        for scope in sorted(effective, key=lambda s: attempts.get(s, {}).get("time", 0)):
            quota = effective[scope]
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


# shape, family dimensions, increment, target, preference-name prefix
WORKER_QUOTAS = (
    ("INSTANCES-per-project-region", None, {}, 1, 32, "worker-vms"),
    ("CPUS-per-project-region", None, {}, STEP, CEILING, "worker-cpus"),
    ("CPUS-PER-VM-FAMILY-per-project-region", "c4d-highcpu-32", {"vm_family": "C4D"}, STEP, CEILING, "worker-c4d"),
    ("CPUS-PER-VM-FAMILY-per-project-region", "n4a-highcpu-64", {"vm_family": "N4A"}, STEP, CEILING, "worker-n4a"),
    ("NVIDIA-L4-GPUS-per-project-region", "g2-standard-32", {}, 1, 2, "worker-l4"),
    ("PREEMPTIBLE-NVIDIA-L4-GPUS-per-project-region", "g2-standard-32", {}, 1, 2, "worker-spot-l4"),
    ("GPUS-PER-GPU-FAMILY-per-project-region", GPU_SHAPE, {"gpu_family": "NVIDIA_RTX_PRO_6000"}, 1, 2, "worker-rtx"),
)


def family_limits(info, extra):
    # Cloud Quotas encodes zero in scalar protobuf fields by omitting value.
    limits = {}
    for entry in sorted(info["dimensionsInfos"], key=lambda e: len(e.get("dimensions", {}))):
        dims = entry.get("dimensions", {})
        if any(extra.get(k) != v for k, v in dims.items() if k != "region"):
            continue
        for region in entry["applicableLocations"]:
            limits[region] = int(entry["details"].get("value", 0))
    return limits


def workers():
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "watch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        path = STATE / "requests.json"
        attempts = json.loads(path.read_text()) if path.exists() else {}
        infos = {i["quotaId"]: i for i in gcloud("beta", "quotas", "info", "list", f"--service={SERVICE}")}
        prefs = {(p["quotaId"], tuple(sorted(p.get("dimensions", {}).items()))): p
                 for p in gcloud("beta", "quotas", "preferences", "list") if p.get("service") == SERVICE}
        shapes = {shape for _, shape, *_ in WORKER_QUOTAS if shape}
        available = {s: set() for s in shapes}
        for m in gcloud("compute", "machine-types", "list", "--filter=name=(" + " ".join(sorted(shapes)) + ")"):
            if m["name"] in available:
                available[m["name"]].add(m["zone"].split("/")[-1].rsplit("-", 1)[0])
        if not all(available.values()):
            raise RuntimeError("Incomplete machine-type discovery: " + str({s for s in shapes if not available[s]}))
        tasks = []
        for qid, shape, extra, step, ceiling, prefix in WORKER_QUOTAS:
            limits = family_limits(infos[qid], extra)
            for region in sorted(available[shape] if shape else limits):
                dimensions = dict(extra, region=region)
                pref = prefs.get((qid, tuple(sorted(dimensions.items()))), {})
                tasks.append((region, limits[region], pref, ceiling, (qid, step, prefix, extra)))

        def submit(task):
            region, limit, pref, ceiling, policy = task
            try:
                row = process(region, {"limit": limit}, pref, ceiling, attempts, policy=policy)
            except (RuntimeError, subprocess.TimeoutExpired, KeyError, ValueError) as exc:
                row = {"error": str(exc)}
            key = f"{policy[2]}/{region}"
            print(key, json.dumps(row), flush=True)
            return key, row

        tasks.sort(key=lambda t: attempts.get(f"{t[4][2]}/{t[0]}", {}).get("time", 0))
        result = dict(map(submit, tasks))
        save(STATE / "status.json", dict(checked=int(time.time()), project=PROJECT, quotas=result))
        errors = [k for k, row in result.items() if "error" in row]
        if errors:
            sys.exit("Quota check failed for: " + ", ".join(errors))


if __name__ == "__main__":
    if sys.argv[1:] == ["--gpu"]:
        STATE = STATE.with_name("g4-spot-quota")
        main(gpu=True)
    elif sys.argv[1:] == ["--workers"]:
        STATE = STATE.with_name("compute-worker-quota")
        workers()
    elif not sys.argv[1:]:
        main()
    else:
        sys.exit("usage: quota-watch [--gpu|--workers]")
