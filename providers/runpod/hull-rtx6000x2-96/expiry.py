from datetime import datetime, timezone
from pathlib import Path
import sys, tomllib, requests
pod_id = "mo97pb5nw2bc4u"
deadline = datetime.fromisoformat("2026-12-02T07:50:44+00:00")
key = tomllib.loads((Path.home()/".runpod/config.toml").read_text())["apikey"]
endpoint = "https://api.runpod.io/v2/pods/" + pod_id
session = requests.Session()
session.headers["Authorization"] = "Bearer " + key
check = session.get(endpoint, timeout=20)
if check.status_code == 404:
    sys.exit(0)
check.raise_for_status()
pod = check.json()
assert pod["id"] == pod_id and pod["name"] == "hull-rtx6000x2-96"
if sys.argv[1:] == ["--check"]:
    print("Verified lease target", pod_id, "expiry", deadline.isoformat())
    sys.exit(0)
if datetime.now(timezone.utc) < deadline:
    sys.exit("Lease deadline has not arrived")
result = session.delete(endpoint, timeout=30)
if result.status_code != 404:
    result.raise_for_status()
