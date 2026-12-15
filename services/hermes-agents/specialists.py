"""Scoped, host-owned evidence and checkpoints for the four specialist homes."""

import datetime
import hashlib
import http.client
import json
import re
import subprocess
import time
from pathlib import Path

import tomllib

ROLES = ("steward", "research", "shop", "ops")
BOARD = "rust/boards/nanovna-f-v2"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args],
        text=True,
        timeout=10,
        stderr=subprocess.DEVNULL,
    ).strip()


def board(host):
    repo = Path(host["specialists"]["repo"]).expanduser()
    if repo.name != "NanoVNA-DipStick-Rust":
        raise ValueError("wrong repository")
    head = git(repo, "log", "-1", "--format=%H", "HEAD", "--", BOARD)
    if not re.fullmatch("[0-9a-f]{40}", head):
        raise ValueError("board revision unavailable")

    def source(file):
        return git(repo, "show", f"{head}:{BOARD}/{file}")

    return head, source


def project(host):
    head, source = board(host)
    readme = source("README.md")
    manifest = tomllib.loads(source("Cargo.toml"))
    if (
        manifest["package"]["name"] != "nanovna-f-v2"
        or "## Hardware check" not in readme
    ):
        raise ValueError("unexpected project evidence")
    return {
        "scope": "NanoVNA-DipStick-Rust / NanoVNA-F V2 Rev.D",
        "revision": head,
        "package": manifest["package"]["version"],
        "source": f"https://github.com/halbritt/NanoVNA-DipStick-Rust/blob/{head}/{BOARD}/README.md",
        "goal": "Reconcile the current version with board evidence. No changes to code or hardware.",
        "criteria": [
            "matching build identification",
            "physical panel response",
            "RF accuracy against standards",
        ],
        "owner": "existing NanoVNA project maintainer",
        "status": "open pending matching acceptance evidence",
        "board_notes": readme.split("## Board design")[0][:6500],
    }


def candidate(host, version):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("unexpected board release")
    file = (
        Path(host["specialists"]["build"]).expanduser()
        / f"NanoVNA-FV2-RevD-Rust-{version}.bin"
    )
    if not file.is_file() or file.is_symlink():
        return {"state": "no matching local file"}
    with file.open("rb") as reader:
        data = reader.read(1024 * 1024)
    if len(data) >= 1024 * 1024:
        raise ValueError("unexpected artifact size")
    return {
        "filename": file.name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "state": "cached artifact only, source commit and hardware validation not established",
    }


def release(name, pin):
    # Fixed public origin and two fixed names. No user queries or project data leave the host.
    url = "https://crates.io/api/v1/crates/" + name
    client = http.client.HTTPSConnection("crates.io", timeout=8)
    try:
        client.request(
            "GET",
            "/api/v1/crates/" + name,
            headers={
                "User-Agent": "hermes-research/1.0 (https://github.com/halbritt/infra)"
            },
        )
        reply = client.getresponse()
        if reply.status != 200:
            raise ValueError("registry unavailable")
        record = json.loads(reply.read(2_000_000))
    finally:
        client.close()
    latest = record["crate"]["max_stable_version"]
    versions = {v["num"]: v for v in record["versions"]}
    if record["crate"]["name"] != name or not latest:
        raise ValueError("registry response mismatch")
    return {
        "source": url,
        "exact_pin": pin,
        "yanked": versions[pin]["yanked"],
        "latest_stable": latest,
        "published": versions[latest]["created_at"],
    }


def research(host):
    head, source = board(host)
    pins = tomllib.loads(source("Cargo.toml"))["target"]['cfg(target_os = "none")'][
        "dependencies"
    ]
    lock = tomllib.loads(source("Cargo.lock"))["package"]
    findings = {}
    for name in ("embassy-executor", "embassy-time"):
        pin = pins[name]["version"].removeprefix("=")
        if not any(p["name"] == name and p["version"] == pin for p in lock):
            raise ValueError("lockfile and manifest disagree")
        findings[name] = release(name, pin)
    return {
        "scope": "Rev.D Embassy dependency watch",
        "revision": head,
        "source": BOARD + "/Cargo.lock",
        "question": "Has either direct pin been yanked or fallen behind the latest stable release?",
        "decision": "Decide whether to schedule a separate compatibility review. No automatic upgrade.",
        "findings": findings,
        "threshold": "stable version or yank state changed",
        "expiry": "Reconsider weekly and when this board port retires.",
    }


def shop(host, directory):
    file = Path(host["specialists"]["layout"]).expanduser()
    data = file.read_bytes()
    if len(data) > 4_000_000 or not data.startswith(b"%PDF"):
        raise ValueError("unexpected layout")
    text = subprocess.run(
        ["pdftotext", "-layout", "-", "-"],
        input=data,
        capture_output=True,
        check=True,
        timeout=10,
    ).stdout.decode()
    if "Proposed drawer layout" not in text or "Tool cabinet" not in text:
        raise ValueError("unrecognized layout")
    # Extract numbered sections column by column. PDF reading order interleaves
    # labels from the diagram, the left bank and the main drawer key.
    lines = text.split("Start with the socket drawer")[0].splitlines()
    right = next(
        (line.index("1   Worktop") for line in lines if "1   Worktop" in line), 0
    )
    if right < 30:
        raise ValueError("layout key moved")
    sections = {}
    for column, first, last in (
        ([line[right:] for line in lines], 1, 8),
        ([line[:right] for line in lines], 9, 11),
    ):
        current = None
        for line in column:
            match = re.match(r"^\s*(\d+)\s{2,}([A-Za-z].+)", line)
            if match and first <= int(match[1]) <= last:
                current = match[1]
                sections[current] = match[2].strip()
            elif current and line.strip() and "Start with" not in line:
                sections[current] += " " + line.strip()
    if (
        len(sections) != 11
        or "deep-socket rail" not in sections["7"]
        or "level" not in sections["4"]
    ):
        raise ValueError("unverified drawer mapping")
    if (
        "if it exceeds drawer 3 clearance" not in sections["7"]
        or "back of 8" not in sections["4"]
    ):
        raise ValueError("layout conditions changed, review physical job")
    facts = directory / "shop-record.json"
    record = json.loads(facts.read_text()) if facts.exists() else {}
    if set(record) - {"jobs", "orders", "parts", "observations", "time_sensitive"}:
        raise ValueError("invalid shop record fields")
    if len(json.dumps(record)) > 12000:
        raise ValueError("shop record too large")
    for field in ("orders", "parts", "jobs", "observations"):
        for item in record.get(field, []):
            if not item.get("id") or not item.get("source"):
                raise ValueError("shop record requires an id and source")
    return {
        "scope": "Tool cabinet / drawer layout",
        "asset": "Tool cabinet",
        "source": file.name,
        "revision": hashlib.sha256(data).hexdigest(),
        "proposed_locations_by_number": sections,
        "proposed_conditions": {
            "black deep-socket rail": "Check drawer 3 FIRST. Drawer 7 is the fallback ONLY if the rail exceeds drawer 3 clearance.",
            "level": "Check drawer 4 FIRST. Otherwise use the back of 8.",
        },
        "record": record,
        "physical_status": "unknown unless specifically recorded",
        "job": "Prepare a workshop visit and identify fit checks before moving tools.",
    }


def shop_note(directory, key, text):
    if (
        not re.fullmatch("[a-z0-9][a-z0-9-]{0,59}", key)
        or not 0 < len(text.strip()) <= 1500
    ):
        raise ValueError("expected a short observation and lowercase id")
    path = directory / "shop-record.json"
    record = read(path)
    for item in record.setdefault("observations", []):
        if item["id"] == key:
            if item.get("text") != text:
                raise ValueError("observation ID conflict")
            return
    record["observations"].append(
        {"id": key, "text": text, "source": "owner CLI", "at": int(time.time())}
    )
    if len(json.dumps(record)) > 12000:
        raise ValueError("compact the private shop record first")
    save(path, record)


def attach_board_run(packet, run):
    # A reviewed observation is independent of the mutable build cache.
    if not run or (run["revision"], run["package"]) != (
        packet["revision"],
        packet["package"],
    ):
        return
    packet["board_run"] = run
    packet["coverage"] = (
        "Only the selected records were reviewed. Other evidence may exist."
    )
    artifact = packet["artifact"]
    if "sha256" in artifact:
        artifact["state"] = (
            "matches the retained update file"
            if artifact["sha256"] == run["update_sha256"]
            else "different from the tested update file, unverified"
        )
    packet["status"] = (
        "Boot and USB sweeps observed. Physical touch and RF accuracy remain open."
    )


def evidence(role, host, directory):
    if role == "steward":
        packet = project(host)
        packet["artifact"] = candidate(host, packet["package"])
        attach_board_run(packet, host["specialists"].get("board_run"))
        packet["limits"] = (
            "Never transfer the earlier file size or sweep result to the current image. No hardware writes. Request records before suggesting new tests."
        )
        return packet
    if role == "research":
        return research(host)
    if role == "shop":
        return shop(host, directory)
    if role != "ops":
        raise ValueError("unknown role")
    state = json.loads((directory.parent / "watch/status.json").read_text())
    if time.time() - state["checked"] > 180:
        raise ValueError("monitor stale")
    return {
        "scope": "Hermes mission health",
        "source": "watch/status.json",
        "checked_utc": datetime.datetime.fromtimestamp(
            state["checked"], datetime.timezone.utc
        ).isoformat(),
        "receipt_times": state.get("receipt_times", {}),
        "services": state["services"],
        "incidents": state["incidents"],
        "recovery": "systemd owns bounded process restart. No manual effect replay.",
    }


def revision(role, data):
    if role == "ops":
        return digest({k: v["id"] for k, v in data["incidents"].items()})
    if role == "research":
        return digest(data["findings"])
    return digest(data)


def save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True, mode=0o700)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text()) if path.exists() else {}


def prepare(d, key, applied, data, scheduled, now):
    role = d.name
    directory = d / "records"
    path = directory / "runs" / (key + ".json")
    packet = {
        "id": key,
        "role": role,
        "scope_ref": data["scope"],
        "work_ref": role + "/" + revision(role, data),
        "trigger_ref": "routine" if scheduled else "operator",
        "source_revision": revision(role, data),
        "evidence": data,
        "started_at": now,
        "execution_outcome": "submitting",
        "work_outcome": "running",
        "message_handling": "local",
        "provider": "custom / leased local only",
        "model": applied["route"]["model"],
        "authority": "read and prepare local records only",
        "image": applied["image"],
    }
    save(path, packet)
    return packet


def settle(d, row, state, runtime):
    directory = d / "records"
    path = directory / "runs" / (row["id"] + ".json")
    if not path.exists():
        return
    packet = read(path)
    packet.update(
        run_id=row["run"],
        execution_outcome=state,
        settled_at=int(time.time()),
        runtime=runtime,
        work_outcome="unknown" if state == "unknown" else "failed",
    )
    if state == "completed":
        file = d / "results" / row["id"]
        prefix = ""
        run = packet["evidence"].get("board_run")
        if run and packet["trigger_ref"] == "routine":
            artifact = packet["evidence"]["artifact"]
            prefix = (
                f"F V2 Rev.D Rust {run['package']} at {run['revision']}\n"
                f"Retained run {run['source']}\n{run['observed']}\n"
                f"Update SHA-256 {run['update_sha256']}\n"
                f"Local cache — {artifact['state']}\n"
                f"{packet['evidence']['status']}\n\nDraft follow-up\n"
            )
        elif d.name == "shop" and packet["trigger_ref"] == "routine":
            conditions = packet["evidence"]["proposed_conditions"]
            prefix = (
                "Proposed layout (fit unverified)\n"
                + "\n".join(conditions.values())
                + "\n\nDraft checks\n"
            )
        if prefix:
            text = file.read_text()
            if not text.startswith(prefix):
                tmp = file.with_suffix(".new")
                tmp.write_text(prefix + text)
                tmp.replace(file)
        packet.update(
            checkpoint_ref=str(file.relative_to(d)),
            result_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
            work_outcome="draft_retained",
            message_handling="local_result_saved",
            next_owner=packet["evidence"].get("owner", d.name),
            next_action=(
                "Request existing physical touch/menu response and RF accuracy records against known standards. Keep acceptance open."
                if run
                else ACTIONS[d.name]
            ),
        )
    save(path, packet)
    if packet["trigger_ref"] != "routine":
        return
    if state == "completed":
        # Commit the processed revision only after retaining a real result and receipt.
        save(directory / "checkpoint.json", packet)
    else:
        save(directory / "failed.json", packet)


ACTIONS = {
    "steward": "Request revision-matched USB, panel and RF evidence from the existing maintainer. Keep acceptance open.",
    "research": "Review changed pins separately before proposing a compatibility test.",
    "shop": "Batch outstanding physical checks before marking fit or completion.",
    "ops": "Verify meaningful recovery through fresh receipts. Never replay an uncertain action.",
}
PROMPTS = {
    "steward": "Prepare an acceptance gap report. Identify the current and hardware-tested revisions. Separate the cached artifact from the earlier build. Give a bounded evidence request. Do not suggest flashing.",
    "research": "Compare the two direct dependencies with dated primary sources. Give the decision and uncertainty, with source URLs.",
    "shop": "Prepare a short sequence for the next workshop visit. The host already lists the layout conditions. Only give the physical checks to make for the vise, level and black deep-socket rail, and one batched question. Do not give new locations. Supersede earlier drafts. No fit is verified.",
    "ops": "Assess the independent service record. Identify missing or failed outcomes, recovery evidence and the next bounded check. No intervention if healthy.",
}


def check(d, applied, host, now, force=False):
    import tasks

    role = d.name
    directory = d / "records"
    previous = read(directory / "observation.json")
    last = read(directory / "checkpoint.json")
    stamp = int(now.timestamp())
    if not force and not due(role, now, previous, host, d):
        return
    if tasks.busy(d):
        return
    try:
        data = evidence(role, host, d)
        if data.get("board_run"):
            # Keep the historical README for direct questions. A routine request
            # must cover only the tested build, never the README's older release.
            data.pop("board_notes", None)
            data["limits"] = (
                "Only this exact revision qualifies. Request existing records only."
            )
        rev = revision(role, data)
    except Exception as error:
        receipt = {
            "checked": stamp,
            "state": "source_failed",
            "reason": type(error).__name__,
            "failures": previous.get("failures", 0) + 1,
        }
        observe(directory, receipt)
        raise
    receipt = {
        "checked": stamp,
        "state": "quiet",
        "revision": rev,
        "scope": data["scope"],
    }
    if role == "research" and previous.get("week") != now.strftime("%G-%V"):
        save(
            directory / "review.json",
            {
                "week": now.strftime("%G-%V"),
                "checked": stamp,
                "still_applicable": True,
                "reason": "Both topics are still directly pinned and locked.",
                "retire_when": data["expiry"],
            },
        )
    receipt["week"] = now.strftime("%G-%V")
    if role == "steward" and now.hour >= 8:
        receipt["daily"] = now.date().isoformat()
    if last.get("source_revision") == rev:
        receipt["checkpoint_ref"] = last["id"]
        observe(directory, receipt)
        return
    # A different revision returning after an intervening change gets its own identity.
    key = "review-" + digest([role, rev, last.get("id")])[:32]
    failed = read(directory / "failed.json")
    if failed.get("id") in (key, key + "-retry1"):
        # Only retry a settled read-only review. Never replay a delivery or an uncertain attempt.
        if (
            failed["id"] == key
            and failed["execution_outcome"] == "failed"
            and (force or stamp - failed["settled_at"] >= 300)
        ):
            key += "-retry1"
        else:
            observe(directory, dict(receipt, state="needs_review", task=failed["id"]))
            return
    prompt = PROMPTS[role]
    if data.get("board_run"):
        prompt = (
            "The host already lists the retained board run and cache comparison. "
            "Write exactly one question of at most 45 words asking the existing maintainer "
            "for any existing physical touch/menu response and RF accuracy records against "
            "known standards for this revision. No other text. Do not infer that missing "
            "records never existed. No new tests or hardware actions."
        )
    elif last and not last.get("evidence", {}).get("board_run"):
        prompt += (
            "\nPrior checkpoint: "
            + last["id"]
            + ". Prior next action: "
            + last["next_action"]
        )
        if role == "research":
            prompt += "\nPrior findings: " + json.dumps(last["evidence"]["findings"])
    if (
        not force
        and sum(
            tasks.busy(d.parent / name)
            for name in ROLES
            if (d.parent / name / "tasks.db").exists()
        )
        >= 2
    ):
        return
    tasks.ask(d, applied, host, prompt, key, packet=data)
    observe(directory, dict(receipt, state="admitted", task=key))
    return key


def observe(directory, receipt):
    save(directory / "observation.json", receipt)
    with (directory / "history.jsonl").open("a") as out:
        print(json.dumps(receipt), file=out)


def due(role, now, previous, host, d):
    age = now.timestamp() - previous.get("checked", 0)
    if previous.get("state") == "admitted" and (
        read(d / "records/failed.json").get("id") == previous.get("task")
    ):
        return age >= 360
    if previous.get("state") == "source_failed":
        return age >= min(3600, 60 * 2 ** min(6, previous["failures"]))
    today = now.date().isoformat()
    if role == "ops":
        return True
    if role == "steward":
        return age >= 900 or (now.hour >= 8 and previous.get("daily") != today)
    if role == "shop":
        facts = d / "shop-record.json"
        if facts.exists():
            if facts.stat().st_mtime_ns // 1_000_000_000 >= previous.get("checked", 0):
                return True
            if read(facts).get("time_sensitive") is True:
                return age >= 1800
    if role == "research" and now.weekday() >= 5:
        return False
    last = datetime.datetime.fromtimestamp(previous.get("checked", 0), now.tzinfo)
    hours = (8, 17) if role == "shop" else (9,)
    return any(
        last < now.replace(hour=hour, minute=0, second=0, microsecond=0) <= now
        for hour in hours
    )
