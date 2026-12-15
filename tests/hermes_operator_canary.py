"""Opt-in live check, with only a disposable loopback service eligible."""

from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import uuid

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "hosts/proximal/config/hermes-agents")
)
import proximal_ops as host  # noqa: E402


def main():
    name = "hermes-operator-test-" + uuid.uuid4().hex + ".service"
    target = "user:" + name
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as cache:
        unit = Path.home() / ".config/systemd/user" / name
        unit.write_text(f"""[Unit]
Description=Disposable Hermes repair check
[Service]
WorkingDirectory={cache}
ExecStartPre=/usr/bin/test -e {cache}/ready
ExecStart=/usr/bin/python3 -m http.server {port} --bind 127.0.0.1
RuntimeMaxSec=180
[Install]
WantedBy=default.target
""")
        try:
            # Narrow this process to one harmless fixture. Never offer a real repair.
            host.ENDPOINTS = {target: ("127.0.0.1", port, "/")}
            host.TIMERS = set()
            host.LOG = "absent"
            host.system("user", "enable", name)
            try:
                host.system("user", "start", name)
            except subprocess.CalledProcessError:
                pass
            assert dict(host.units("user"))[target]["ActiveState"] == "failed"
            assert target not in host.collect()["actions"]
            Path(cache, "ready").touch()
            time.sleep(91)
            offer = host.collect()["actions"][target]
            assert host.repair(target, offer) == "verified: active, HTTP 200"
            assert host.repair(target, offer).startswith("withheld")
            print(
                "Verified failed service recovery, HTTP 200, and stale action refusal"
            )
        finally:
            subprocess.run(
                ["systemctl", "--user", "disable", "--now", name], check=True
            )
            subprocess.run(
                ["systemctl", "--user", "reset-failed", name], capture_output=True
            )
            unit.unlink()
            host.system("user", "daemon-reload")


if __name__ == "__main__":
    main()
