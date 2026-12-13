# World Monitor on proximal

The owner requested a public instance on 2026-12-12. The existing wildcard
DNS and [Cloudflare tunnel](../cloudflared/) send only
[worldmonitor.harm.org](https://worldmonitor.harm.org/) to
`127.0.0.1:8883`. The tunnel runs on the host. Only the bridge gateway
`172.28.93.1/32` is trusted to forward client addresses for rate limits.

[Upstream 2.11.11](https://github.com/koala73/worldmonitor/tree/116ed1155c70941b653c7d5a8ecdc29635b58117)
provides the dashboard, API, relay and REST adapter for Redis. The app and
REST image labels both identified this revision. See [the upstream guide](https://github.com/koala73/worldmonitor/blob/116ed1155c70941b653c7d5a8ecdc29635b58117/SELF_HOSTING.md).
The four containers share a dedicated bridge. Only the app publishes a port.
Redis uses the named `worldmonitor_redis-data` volume. The relay refreshes
news, markets, weather and other public sources. The 15-minute system timer
runs [seed.sh](seed.sh) in an ephemeral container for additional public feeds.
The job refreshes earthquakes and fast market and news inputs each run.
Prediction markets refresh twice an hour, travel advisories hourly, natural
events and slower market feeds every six hours, GPS and CO₂ daily, and
climate normals monthly. All slots use UTC.
A single provider failure is logged without interrupting the other feeds.

No paid keys, model service, cloud fallback or visitor desktop-key forwarding
are configured. Some panels require credentials. Feed coverage changes with
provider availability. The aggregate data-health endpoint compares against
the hosted fleet and can report incomplete data even when the app is healthy.

## Local packaging

- Pulling the published relay failed with `max depth exceeded` on overlay2.
  [Dockerfile.relay](Dockerfile.relay) consolidates the per-file layers
  and includes the upstream scripts for scheduled refreshes.
- The first browser run showed HTTP 503s during news ingestion. The six
  outbound fetch slots were also serving Redis requests with a one-second
  deadline. [Dockerfile.app](Dockerfile.app) keeps requests to the internal
  Redis REST origin off that queue. It checks the upstream file hash before
  applying the change. The dashboard links to the [source archive](https://worldmonitor.harm.org/worldmonitor-source.tar.gz)
  containing the pinned source, license and local build recipes in `src/harm-build`.
- [build.sh](build.sh) builds the two local images from a fresh Git archive.
  Build files remain here. The app and relay run from Docker images.
  Update the pins and local tags together when upgrading.

## Install from this directory

Check that port 8883 and `172.28.93.0/28` are available on first install.
Use the existing root-only environment file on redeployment. Never print
an expanded Compose configuration.

```sh
./build.sh
sudo install -d -m 0700 /etc/worldmonitor
# First install only. Noclobber prevents overwriting existing credentials.
sudo bash -eu -c 'umask 077; set -C; for key in REDIS_TOKEN REDIS_PASSWORD RELAY_SHARED_SECRET WM_SESSION_SECRET WORLDMONITOR_RELAY_KEY; do printf "%s=%s\n" "$key" "$(openssl rand -hex 32)"; done > /etc/worldmonitor/.env'
sudo install -m 0644 compose.yaml seed.sh /etc/worldmonitor/
sudo install -m 0644 worldmonitor*.service worldmonitor-seed.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo sh -c 'cd /etc/worldmonitor && docker compose config --quiet && docker compose pull redis redis-rest'
sudo systemctl enable --now worldmonitor.service
# First install or empty Redis only. This includes the monthly climate baseline.
sudo sh -c 'cd /etc/worldmonitor && docker compose run --rm --no-deps -T seed sh /seed.sh initial'
sudo systemctl enable --now worldmonitor-seed.timer
```

For an update with the unit already active, apply the changed images with
`sudo sh -c 'cd /etc/worldmonitor && docker compose up -d --pull never --wait'`.
Validate and install both tunnel configs per the tunnel README.

## Verify and roll back

```sh
systemctl is-active worldmonitor.service worldmonitor-seed.timer cloudflared.service
sudo journalctl -u worldmonitor-seed.service -n 14 -o cat
docker ps --filter name=worldmonitor --format '{{.Names}} {{.Status}} {{.Ports}}'
curl -fsS http://127.0.0.1:8883/api/sidecar-health
curl -fsS https://worldmonitor.harm.org/api/sidecar-health
curl -s -o /dev/null -w '%{http_code}\n' https://worldmonitor.harm.org/api/local-status
```

Expect healthy app and relay, Docker mode, and 403 for local administration.
Use a fresh browser to check anonymous session creation, headlines, map
markers and quotes. Direct API requests without a browser session can return 401.

To unpublish, remove just the World Monitor rule from both tunnel configs,
validate, install and restart cloudflared. Confirm public 404, then disable
and stop `worldmonitor-seed.timer` and `worldmonitor.service` after any active
seed run finishes. Preserve the Redis volume and root-only environment file.
