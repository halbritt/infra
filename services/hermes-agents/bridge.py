"""Private loopback shim and operator client inside a networkless gateway."""

import asyncio
import json
import os
import secrets
import sys
import urllib.error
import urllib.request
from pathlib import Path


async def relay(reader, writer):
    upstream = None
    try:
        peer, upstream = await asyncio.open_unix_connection("/run/route/model.sock")

        async def copy(src, dst):
            while data := await src.read(65536):
                dst.write(data)
                await dst.drain()

        pumps = [
            asyncio.create_task(copy(reader, upstream)),
            asyncio.create_task(copy(peer, writer)),
        ]
        await asyncio.wait(pumps, return_when=asyncio.FIRST_COMPLETED)
        for task in pumps:
            task.cancel()
        await asyncio.gather(*pumps, return_exceptions=True)
    finally:
        writer.close()
        if upstream:
            upstream.close()


async def gateway():
    # Binding the shim before starting Hermes prevents startup races.
    server = await asyncio.start_server(relay, "127.0.0.1", 9040)
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-m", "hermes_cli.main", "gateway", "run"
    )
    import signal

    loop = asyncio.get_running_loop()
    stopping = False

    def shutdown(sig):
        nonlocal stopping
        stopping = True
        if proc.returncode is None:
            proc.send_signal(sig)

    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, shutdown, sig)
    async with server:
        code = await proc.wait()
        return 0 if stopping and code in (1, -signal.SIGTERM) else code


def client(key):
    msg = json.load(sys.stdin)
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
    if msg.get("key"):
        headers["Idempotency-Key"] = msg["key"]
    body = json.dumps(msg["body"]).encode() if "body" in msg else None
    req = urllib.request.Request("http://127.0.0.1:8642" + msg["path"], body, headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as reply:
            print(json.dumps(json.load(reply)))
    except urllib.error.HTTPError as error:
        print(json.dumps({"http_error": error.code}))
    except OSError:
        sys.exit(75)


if __name__ == "__main__":
    os.umask(0o077)
    keyfile = Path("/opt/data/.gateway-key")
    if sys.argv[1:] == ["client"]:
        client(keyfile.read_text())
    else:
        if not keyfile.exists():
            keyfile.write_text(secrets.token_urlsafe(40))
        os.environ["API_SERVER_KEY"] = keyfile.read_text()
        sys.exit(asyncio.run(gateway()))
