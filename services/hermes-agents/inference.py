"""One private Unix socket per mission. Only the leased child contacts a model."""

import fcntl
import http.client
import http.server
import json
import os
import select
import socketserver
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

LIMIT = 256 * 1024


def generation(request, model):
    if request.get("model") != model:
        raise ValueError("model outside route")
    messages = request["messages"]
    if not isinstance(messages, list) or not messages:
        raise ValueError("missing messages")
    safe = []
    for msg in messages:
        if msg["role"] not in ("system", "developer", "user", "assistant"):
            raise ValueError("tools disabled")
        if not isinstance(msg["content"], str):
            raise ValueError("text only")
        safe.append({"role": msg["role"], "content": msg["content"]})
    # No caller-controlled URLs, file references, tools or server extensions.
    return {
        "model": model,
        "messages": safe,
        "stream": request.get("stream") is True,
        "max_tokens": 2048,
        "chat_template_kwargs": {"enable_thinking": False},
    }


def leased_child(route):
    endpoint = os.environ["GPU_FLEET_ENDPOINT_URL"]
    if (
        os.environ["GPU_FLEET_SERVED_MODEL"] != route["model"]
        or endpoint != route["endpoint"]
        or os.environ["GPU_FLEET_NODE"] != route["node"]
        or not os.environ["GPU_FLEET_LEASE_ID"]
    ):
        sys.exit(75)
    url = urlsplit(endpoint)
    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=120)
    conn.request(
        "POST",
        url.path + "/chat/completions",
        sys.stdin.buffer.read(),
        {"Content-Type": "application/json"},
    )
    reply = conn.getresponse()
    if reply.status != 200:
        sys.exit(69)
    while chunk := reply.read1(65536):
        sys.stdout.buffer.write(chunk)
        sys.stdout.buffer.flush()


class Handler(http.server.BaseHTTPRequestHandler):
    timeout = 30

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path != "/v1/models":
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(
            json.dumps(
                {
                    "object": "list",
                    "data": [{"id": self.server.route["model"], "object": "model"}],
                }
            ).encode()
        )

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            return self.send_error(404)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= LIMIT or "Transfer-Encoding" in self.headers:
                return self.send_error(413)
            data = generation(
                json.loads(self.rfile.read(size)), self.server.route["model"]
            )
        except (KeyError, TypeError, ValueError, AttributeError, RecursionError):
            return self.send_error(400)
        with self.server.lock_path.open("a") as lock:
            start = time.monotonic()
            while True:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() - start > 150:
                        return self.send_error(503)
                    if select.select([self.connection], [], [], 0.2)[0]:
                        return
            print(f"queue_seconds={time.monotonic() - start:.2f}", flush=True)
            self.forward(data)

    def forward(self, data):
        route = self.server.route
        cmd = [
            str(Path.home() / "git/gpu-fleet/bin/gpu-fleet-run"),
            "--model",
            route["model"],
            "--max-context",
            "65536",
            "--job",
            "hermes-" + self.server.agent,
            "--timeout",
            "150",
            "--",
            sys.executable,
            __file__,
            "child",
            json.dumps(route),
        ]
        sent = False
        with subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE
        ) as proc:
            try:
                proc.stdin.write(json.dumps(data).encode())
                proc.stdin.close()
                while True:
                    ready = select.select([self.connection, proc.stdout], [], [], 160)[
                        0
                    ]
                    if not ready or self.connection in ready:
                        return
                    chunk = os.read(proc.stdout.fileno(), 65536)
                    if not chunk:
                        break
                    if not sent:
                        self.send_response(200)
                        media = (
                            "text/event-stream"
                            if data["stream"]
                            else "application/json"
                        )
                        self.send_header("Content-Type", media)
                        self.send_header("Connection", "close")
                        self.end_headers()
                        sent = True
                    self.wfile.write(chunk)
            except (ConnectionError, TimeoutError):
                return
            finally:
                # SSE clients often disconnect immediately after [DONE].
                # Let the lease holder finish its fenced release normally.
                try:
                    proc.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                print(f"lease_exit={proc.wait()}", flush=True)
            if not sent:
                self.send_error(503, "Local inference unavailable")


def serve(directory):
    route = json.loads((directory / "applied.json").read_text())["route"]
    path = directory / "route/model.sock"
    path.unlink(missing_ok=True)
    with socketserver.UnixStreamServer(str(path), Handler) as server:
        # Parent dir 0700 on host. Only this container sees route/ read-only.
        path.chmod(0o666)
        server.route = route
        server.lock_path = directory.parent / "generation.lock"
        server.agent = directory.name
        server.serve_forever()


if __name__ == "__main__":
    if sys.argv[1] == "child":
        leased_child(json.loads(sys.argv[2]))
    else:
        serve(Path(sys.argv[1]))
