#!/usr/bin/python3
"""Acquire one full RTX PRO 6000 Spot worker for an explicitly armed search."""
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
import uuid

PROJECT = "heath-stuff"
VM = "hull-g4-48"
SHAPE = "g4-standard-48"
CAP = 1.74
ROOT = Path(__file__).resolve().parent
STATE = Path.home() / ".local/state/g4-spot-launcher"
STATUS = STATE / "status.json"
CATALOG = Path.home() / "git/skillpack/skills/gcloud"
REARMABLE = {"ready", "expired", "preempted"}


def gcloud(*args, check=True):
    p = subprocess.run(["/usr/bin/gcloud", "compute", *args, "--project=" + PROJECT,
                        "--quiet", "--format=json"], text=True, capture_output=True, timeout=300)
    if not check:
        return p
    if p.returncode:
        raise RuntimeError(p.stderr.strip())
    return json.loads(p.stdout)


def save(state, **update):
    state.update(update)
    tmp = STATUS.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n")
    tmp.replace(STATUS)


def timestamp():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def candidates():
    db = Path(os.environ.get("XDG_DATA_HOME") or Path.home()/".local/share") / "gcloud-catalog/prices.sqlite3"
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as conn:
        rates = dict(conn.execute("SELECT region,usd FROM rates WHERE source='spot' AND item=? AND usd<=?", (SHAPE, CAP)))
        fetched = conn.execute("SELECT fetched_utc FROM sources WHERE source='spot'").fetchone()[0]
    if time.time() - dt.datetime.fromisoformat(fetched).timestamp() > 36*3600:
        raise RuntimeError("Regional price snapshot needs a refresh")
    zones = [m["zone"].split("/")[-1] for m in gcloud("machine-types", "list", "--filter=name="+SHAPE)
             if m["name"] == SHAPE]
    return sorted((rates[r], z) for z in zones if (r := z.rsplit("-", 1)[0]) in rates)


def unavailable(message):
    return any(word in message.lower() for word in
               ("stockout", "zone_resource_pool_exhausted", "does not have enough resources",
                "resource_availability", "quota_exceeded", "quotaexceeded")) or (
                    "quota" in message.lower() and "exceeded" in message.lower())


def recover(state):
    # A client can lose the reply after Compute Engine accepted the insert.
    # Keep the same zone until the original operation has a definitive result.
    since = dt.datetime.fromtimestamp(state["attempt_time"], dt.timezone.utc).isoformat()
    ops = gcloud("operations", "list", f"--filter=operationType=insert AND targetLink~{VM}$ AND insertTime>={since}")
    ops = [o for o in ops if o.get("targetLink", "").endswith("/instances/"+VM)
           and o.get("zone", "").endswith("/"+state["zone"])
           and dt.datetime.fromisoformat(o["insertTime"]).timestamp() >= state["attempt_time"]]
    if len(ops) != 1:
        save(state, phase="needs-review", detail="Could not uniquely reconcile the last create; acquisition halted.")
        return
    op = ops[0]
    if op["status"] != "DONE":
        raise RuntimeError("Insert operation still pending: "+op["name"])
    if "error" not in op:
        save(state, phase="allocated", instance_id=str(op["targetId"]))
    elif unavailable(json.dumps(op["error"])):
        save(state, phase="searching", detail="Last insert returned a capacity/quota refusal.")
    else:
        save(state, phase="needs-review", detail=json.dumps(op["error"]))


def configure(state):
    vms = gcloud("instances", "list", "--filter=name="+VM)
    vm = next((v for v in vms if v["id"] == state["instance_id"]
               and v.get("labels", {}).get("search") == state["search"]), None)
    if vm is None:
        save(state, phase="preempted", detail="Allocated VM is gone; search is spent.")
        return
    zone = state["zone"]
    expiry = (vm.get("resourceStatus", {}).get("scheduling", {}).get("terminationTimestamp")
              or vm["scheduling"].get("terminationTime"))
    save(state, expires=expiry, ssh=f"gcloud compute ssh halbritt@{VM} --zone={zone} --project={PROJECT}")
    # The worker keeps its native expiry even if SSH or package installation fails.
    with (ROOT / "gpu-setup.sh").open() as script:
        subprocess.run(["/usr/bin/gcloud", "compute", "ssh", f"halbritt@{VM}", "--zone="+zone,
                        "--project="+PROJECT, "--quiet", "--command=bash -se"],
                       stdin=script, check=True, timeout=1200)
    save(state, phase="verified", verified=timestamp())
    print(state["ssh"], flush=True)


def run(state):
    if state["phase"] == "creating":
        recover(state)
    while state["phase"] == "searching":
        if time.time() >= state["search_until"]:
            save(state, phase="expired")
            return
        zones = candidates()
        if not zones:
            raise RuntimeError("No eligible zones in the live machine listing and current price catalog")
        for rate, zone in zones:
            if time.time() >= state["search_until"]:
                save(state, phase="expired")
                return
            save(state, phase="creating", zone=zone, compute_usd_per_hour=rate,
                 attempts=state.get("attempts", 0) + 1, attempt_time=int(time.time()))
            print(f"{timestamp()} trying {zone} at ${rate:.5f}/h", flush=True)
            p = gcloud("instances", "create", VM, "--zone="+zone, "--machine-type="+SHAPE,
                       "--provisioning-model=SPOT", "--max-run-duration=10h",
                       "--instance-termination-action=DELETE", "--maintenance-policy=TERMINATE",
                       "--no-restart-on-failure", "--image-family=ubuntu-2604-lts-amd64",
                       "--image-project=ubuntu-os-cloud", "--boot-disk-type=hyperdisk-balanced",
                       "--boot-disk-size=80GB", "--boot-disk-auto-delete", "--no-service-account",
                       "--no-scopes", "--metadata=block-project-ssh-keys=true",
                       "--metadata-from-file=ssh-keys="+str(STATE/"ssh-keys"),
                       "--labels=purpose=hull,search="+state["search"], check=False)
            if p.returncode == 0:
                vm, = json.loads(p.stdout)
                save(state, phase="allocated", instance_id=str(vm["id"]), allocated=timestamp())
                break
            if not unavailable(p.stderr):
                raise RuntimeError(p.stderr.strip())  # Reconcile the recorded attempt before any further insert.
            save(state, phase="searching", detail=f"{zone}: capacity or quota unavailable")
        if state["phase"] == "allocated":
            break
        save(state, last_pass=timestamp(), zones_checked=len(zones))
        print(f"Pass complete: {len(zones)} zones, no allocation", flush=True)
        time.sleep(max(0, min(300, state["search_until"] - time.time())))
    if state["phase"] == "allocated":
        configure(state)
    if state["phase"] == "verified":
        subprocess.run([str(CATALOG / "scripts/catalog.py"), "sync", PROJECT], timeout=120, check=True)
        save(state, phase="ready")


def main():
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (STATE/"lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if sys.argv[1:] == ["arm"]:
            if STATUS.exists() and json.loads(STATUS.read_text())["phase"] not in REARMABLE:
                sys.exit("The previous search is active or needs review")
            if gcloud("instances", "list", "--filter=name="+VM):
                sys.exit("An instance with this name already exists")
            keys = [(Path.home()/".ssh"/k).read_text().strip() for k in ("id_ed25519.pub", "google_compute_engine.pub")]
            (STATE/"ssh-keys").write_text("".join("halbritt:"+k+"\n" for k in keys))
            save({}, phase="searching", search=uuid.uuid4().hex, armed=timestamp(), search_until=int(time.time())+4*3600)
        elif not sys.argv[1:] and STATUS.exists():
            run(json.loads(STATUS.read_text()))
        else:
            sys.exit("Arm an authorized acquisition with launch.py arm")


if __name__ == "__main__":
    main()
