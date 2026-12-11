# proximal/observability — VictoriaMetrics + Grafana + exporters

System-wide monitoring for host **proximal**. VictoriaMetrics scrapes the existing node,
PostgreSQL, gpu-fleet, llama.cpp, and GPU exporters; Grafana queries its Prometheus-compatible API.
`vmalert` evaluates the existing Prometheus-format rules and sends notifications to the existing
Alertmanager. Prometheus 2.45.3 was replaced on 2026-08-31. Its package, configuration, and
`/var/lib/prometheus/metrics2` remain on the box as the rollback path.

A second, isolated VictoriaMetrics instance stores the allowlisted Home
Assistant numeric telemetry for two years. It is not part of the host-monitoring
retention domain: its backend is loopback-only and `vmauth-homeassistant`
provides separate write-only and query-only credentials on the tailnet.

The GPU job covers proximal, **peecee**, and **enceladus** over the tailnet. The peecee exporter
desired state lives under [`hosts/peecee/`](../../../peecee/). Enceladus is still a live scrape
source, but its referenced host-owned exporter directory is absent from this checkout; retain that
provenance gap until its desired state is recovered. This directory holds the canonical copies;
install them at the paths below after editing. No credentials are committed.

```
exporters ──scrape──> VictoriaMetrics ──Prometheus API──> Grafana
                          ▲     │
                          │     └──query──> vmalert ──notify──> Alertmanager ──> Slack
                          └────────remote write alert state

Home Assistant ──Influx write──> vmauth ──> VictoriaMetrics (2y) ──> Grafana
                                      └──────────────query────────> plant bridge
```

## Topology & ports

Everything binds the **tailnet IP `100.85.100.81`** (reachable from tailnet peers, e.g.
`homeassistant`; not LAN — there is no host firewall, so binding the specific tailnet IP is
what keeps it off `192.168.1.92`). Default ports collided, so:

| service           | unit                            | bind                  | why this port |
|-------------------|---------------------------------|-----------------------|---------------|
| postgres_exporter   | `prometheus-postgres-exporter`  | `100.85.100.81:9187`  | 9187 free |
| postgres_exporter (gpu-fleet) | `prometheus-postgres-exporter-gpufleet` | `100.85.100.81:9188` | second instance, DSN → db `gpu_fleet` (custom queries can't be scoped per-DB); emits only `pg_gpu_fleet_*` (PROXIMAL-5) |
| node_exporter       | `prometheus-node-exporter`      | `100.85.100.81:9100`  | Debian exporter package; rebound off `*` |
| nvidia_gpu_exporter | `nvidia_gpu_exporter`           | `100.85.100.81:9835`  | 9835 free (project default) |
| nvidia_gpu_exporter (peecee) | `nvidia_gpu_exporter` (WinSW, on **peecee**) | `100.113.63.58:9835` | RTX 3090 Ti; Windows host, scraped over tailnet |
| nvidia_gpu_exporter (enceladus) | `nvidia_gpu_exporter` (WinSW, on **enceladus**) | `100.123.179.99:9835` | RTX 3060 12 GiB; Windows host, scraped over tailnet |
| VictoriaMetrics     | `victoriametrics`               | `100.85.100.81:9091`  | preserves the former Prometheus API port; 9090 is `cockpit.socket` |
| VictoriaMetrics (Home Assistant) | `victoriametrics-homeassistant` | `127.0.0.1:8428` | isolated two-year store; no direct network ingress |
| vmauth (Home Assistant) | `vmauth-homeassistant` | `100.85.100.81:8427` | authenticated tailnet ingress for HA writes and queries |
| vmalert             | `vmalert`                       | `127.0.0.1:8880`      | loopback origin; Tailscale Serve exposes HTTPS `:9480` |
| Grafana             | `grafana-server`                | `100.85.100.81:3003`  | 3000/3001/3002 taken (open-webui, token-dashboard) |
| Alertmanager        | `prometheus-alertmanager`       | `100.85.100.81:9093`  | 9093 free; HA cluster listener (:9094) disabled (single node) |
| llama-server /metrics | `llama-server` (llama.cpp `--metrics`) | **`127.0.0.1:8081`** (scrape) | multiplexed on the API port; server binds 0.0.0.0 but is scraped via loopback — see [`../llama/`](../llama/) |

VictoriaMetrics and the tailnet-bound exporters start after `tailscaled.service` and
`network-online.target`, then retry after five seconds if the address is not ready. `vmalert`
starts after VictoriaMetrics and Alertmanager. The two off-box exporters are Windows services,
not systemd units. VictoriaMetrics cache memory is capped at 2 GiB instead of using its default
60% of this 125 GiB shared host; the pre-cutover Prometheus TSDB was only 683 MiB. Repeated scrape
errors from one target are logged at most every five minutes; the current error remains visible on
the targets page and in the `TargetDown` alert.

## Tailnet index (tailscale.harm.org)

The four user-facing surfaces are linked from the tailnet landing page
**`tailscale.harm.org`**, which is its own subsystem as of 2026-07-29:
[`../tailscale-index/`](../tailscale-index/). Edit the cards there — the page is
now versioned and served straight from that checkout. The HSTS finding below is
kept here because it is the reason these three cards changed shape.

| card | serve URL | terminates to |
|---|---|---|
| Grafana — proximal dashboards | `https://proximal.tail0ecc2e.ts.net:8853/` | `:3003` |
| VictoriaMetrics — proximal | `https://proximal.tail0ecc2e.ts.net:9491/` | `:9091` |
| vmalert — proximal | `https://proximal.tail0ecc2e.ts.net:9480/` | `127.0.0.1:8880` |
| Alertmanager — proximal | `https://proximal.tail0ecc2e.ts.net:9493/` | `:9093` |

**Serving these over the tailnet.** `*.ts.net` is HSTS-preloaded, so a browser forces
HTTPS on the tailnet hostname; a service that binds the tailnet IP directly and speaks
plain HTTP (Grafana `:3003`, VictoriaMetrics `:9091`, Alertmanager `:9093`) is then
unreachable from a browser — the TLS handshake to a plain-HTTP port fails, which is
exactly how these cards read as "broken" (2026-07-22). `curl http://…:PORT` still works,
masking it. Fix: front each with `tailscale serve`, which terminates TLS with the tailnet
cert (all four persist across reboot):

```bash
sudo tailscale serve --bg --https=8853 http://100.85.100.81:3003   # grafana
sudo tailscale serve --bg --https=9491 http://100.85.100.81:9091   # VictoriaMetrics
sudo tailscale serve --bg --https=9480 http://127.0.0.1:8880        # vmalert
sudo tailscale serve --bg --https=9493 http://100.85.100.81:9093   # alertmanager
```

Grafana, vmalert, and Alertmanager advertise their Serve URLs so generated links remain usable.
VictoriaMetrics needs no external-URL flag for the root proxy used here.

The added cards are recorded in [`tailscale-index-card.patch`](tailscale-index-card.patch)
(the index dir is not a git repo, so it's a provenance record of the applied edit, mirroring
[`../caplab-dashboard/tailscale-index-card.patch`](../caplab-dashboard/tailscale-index-card.patch)).
The server serves `site/` statically with `Cache-Control: no-cache`, so edits are live on save.

## Files → install locations

| repo file | install path |
|---|---|
| `exporter/prometheus-postgres-exporter.default.template` | `/etc/default/prometheus-postgres-exporter` (0600 root, **add real DSN**) |
| `exporter/queries.yaml` | `/etc/prometheus-postgres-exporter/queries.yaml` |
| `exporter/10-tailnet-bind.conf` | `/etc/systemd/system/prometheus-postgres-exporter.service.d/` |
| `exporter/prometheus-postgres-exporter-gpufleet.service` | `/etc/systemd/system/` (our own unit — tailnet-bind self-heal inlined) |
| `exporter/prometheus-postgres-exporter-gpufleet.default.template` | `/etc/default/prometheus-postgres-exporter-gpufleet` (0600 root, **add real DSN** — same role/password, db `gpu_fleet`) |
| `exporter/queries-gpu-fleet.yaml` | `/etc/prometheus-postgres-exporter/queries-gpu-fleet.yaml` |
| `node-exporter/prometheus-node-exporter.default` | `/etc/default/prometheus-node-exporter` |
| `node-exporter/10-tailnet-bind.conf` | `/etc/systemd/system/prometheus-node-exporter.service.d/` |
| `nvidia-gpu-exporter/10-tailnet-bind.conf` | `/etc/systemd/system/nvidia_gpu_exporter.service.d/` (binary+unit from the `.deb`) |
| [`hosts/peecee/config/nvidia-gpu-exporter/nvidia_gpu_exporter-svc.xml`](../../../peecee/config/nvidia-gpu-exporter/nvidia_gpu_exporter-svc.xml) | `C:\Program Files\nvidia_gpu_exporter\` on **peecee** (WinSW service config) |
| `victoriametrics/promscrape.yml` | `/etc/victoria-metrics/promscrape.yml` |
| `victoriametrics/victoriametrics.default` | `/etc/default/victoriametrics` |
| `victoriametrics/victoriametrics.service` | `/etc/systemd/system/victoriametrics.service` |
| `victoriametrics/vmalert.default` | `/etc/default/vmalert` |
| `victoriametrics/vmalert.service` | `/etc/systemd/system/vmalert.service` |
| `victoriametrics-homeassistant/*` | paths listed in [`victoriametrics-homeassistant/README.md`](victoriametrics-homeassistant/README.md) |
| `prometheus/rules/*.yml` | `/etc/victoria-metrics/rules/` (active vmalert); keep `/etc/prometheus/rules/` synchronized for the disabled rollback service |
| `prometheus/prometheus.yml` | `/etc/prometheus/prometheus.yml` (disabled rollback service) |
| `prometheus/prometheus.default` | `/etc/default/prometheus` (disabled rollback service) |
| `prometheus/10-tailnet-bind.conf` | `/etc/systemd/system/prometheus.service.d/` (disabled rollback service) |
| `alertmanager/alertmanager.yml` | `/etc/prometheus/alertmanager.yml` |
| `alertmanager/prometheus-alertmanager.default` | `/etc/default/prometheus-alertmanager` |
| `alertmanager/10-tailnet-bind.conf` | `/etc/systemd/system/prometheus-alertmanager.service.d/` |
| `alertmanager/slack_webhook_url.template` | `/etc/alertmanager/slack_webhook_url` (0640 root:prometheus, **add real webhook URL**) |
| `alertmanager/proximal-alerts.slack-manifest.json` | (not installed — used once to create the Slack app via the manifest API) |
| `grafana/grafana-server.env.overrides` | appended to `/etc/default/grafana-server` |
| `grafana/10-proximal.conf` | `/etc/systemd/system/grafana-server.service.d/` |
| `grafana/provisioning-datasources-proximal.yaml` | `/etc/grafana/provisioning/datasources/proximal.yaml` |
| `grafana/provisioning-dashboards-proximal.yaml` | `/etc/grafana/provisioning/dashboards/proximal.yaml` |
| `grafana/dashboards/pg-proximal-health.json` | `/var/lib/grafana/dashboards/` (provisioned, folder "proximal") |
| `grafana/dashboards/node-exporter-full-proximal.json` | `/var/lib/grafana/dashboards/` (provisioned, folder "proximal") |
| `grafana/dashboards/nvidia-gpu-proximal.json` | `/var/lib/grafana/dashboards/` (provisioned, folder "proximal") |
| `grafana/dashboards/striatum-proximal.json` | Historical only; removed from Grafana on 2026-10-28 |
| `grafana/dashboards/gpu-fleet-proximal.json` | `/var/lib/grafana/dashboards/` (provisioned, folder "proximal") |
| `grafana/dashboards/plant-moisture.json` | `/var/lib/grafana/dashboards-homeassistant/` (provisioned, folder "Home Assistant" — appliance data, not proximal metrics); built by `build_plant_moisture_dashboard.py` |
| `grafana/dashboards/indoor-environment.json` | `/var/lib/grafana/dashboards-homeassistant/` (folder "Home Assistant"); built by `build_indoor_environment_dashboard.py` — ambient temp/humidity/pressure/light |
| `grafana/dashboards/*-victoriametrics.json` | `/var/lib/grafana/dashboards-homeassistant/` (parallel two-year Home Assistant dashboards) |
| `grafana/ha-influx.env.template` | `/etc/grafana/ha-influx.env` (0600 root, **add real read-only Influx creds**) |
| `grafana/ha-victoriametrics.env.template` | `/etc/grafana/ha-victoriametrics.env` (0600 root, **add query-only vmauth creds**) |
| `role.sql` | run once via `sudo -u postgres psql` |
| `tailscale-index-card.patch` | **superseded 2026-07-29** — historical record of the Grafana/Prometheus/Alertmanager cards, from when the index dir was not a git repo. The page is now versioned at [`../tailscale-index/`](../tailscale-index/); make index changes there as ordinary commits. |

The historical port-pin that made `striatumd` scrapeable lives in the **striatum** subsystem, not here:
`Environment=STRIATUM_DAEMON_MCP_HTTP_ADDR=127.0.0.1:9464` in
[`../striatum/striatumd.service`](../striatum/striatumd.service).

## Install from scratch

```bash
# 1. distribution packages (Prometheus itself is not required)
sudo apt-get install -y prometheus-alertmanager prometheus-postgres-exporter \
  prometheus-node-exporter
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://apt.grafana.com/gpg.key | sudo gpg --dearmor -o /etc/apt/keyrings/grafana.gpg
echo 'deb [signed-by=/etc/apt/keyrings/grafana.gpg] https://apt.grafana.com stable main' \
  | sudo tee /etc/apt/sources.list.d/grafana.list
sudo apt-get update && sudo apt-get install -y grafana                   # grafana-oss 13.x

# 2. exporter role + secret (see role.sql; password only in the 0600 EnvironmentFile)
PW=$(openssl rand -hex 24); # create role with PW, then write the DSN into
#   /etc/default/prometheus-postgres-exporter (template here), chmod 0600.

# 3. nvidia_gpu_exporter (RTX 3090) — not in apt; install the upstream .deb
#    (utkuozdemir/nvidia_gpu_exporter, nvidia-smi based → works on consumer GeForce).
V=1.4.1
curl -fsSL -o /tmp/nvidia-gpu-exporter.deb \
  "https://github.com/utkuozdemir/nvidia_gpu_exporter/releases/download/v${V}/nvidia-gpu-exporter_${V}_linux_amd64.deb"
sudo dpkg -i /tmp/nvidia-gpu-exporter.deb   # creates the nvidia_gpu_exporter user + unit, binds :9835 on *

# 4. VictoriaMetrics v1.150.0 binaries, pinned to the verified upstream release checksums
VM_STAGE=$(mktemp -d /tmp/victoriametrics-install.XXXXXX)
curl -fL -o "$VM_STAGE/victoria-metrics.tar.gz" \
  https://github.com/VictoriaMetrics/VictoriaMetrics/releases/download/v1.150.0/victoria-metrics-linux-amd64-v1.150.0.tar.gz
curl -fL -o "$VM_STAGE/vmutils.tar.gz" \
  https://github.com/VictoriaMetrics/VictoriaMetrics/releases/download/v1.150.0/vmutils-linux-amd64-v1.150.0.tar.gz
printf '%s  %s\n' 22bfe77be3de1ad03f214a005129312536d77ed4e293b66c186df417ee40a61d \
  "$VM_STAGE/victoria-metrics.tar.gz" | sha256sum -c -
printf '%s  %s\n' dbfb3a747d40de62142bcd6ec615377b27c346cced03763eba3cf6a8ba946bb7 \
  "$VM_STAGE/vmutils.tar.gz" | sha256sum -c -
tar -xzf "$VM_STAGE/victoria-metrics.tar.gz" -C "$VM_STAGE"
tar -xzf "$VM_STAGE/vmutils.tar.gz" -C "$VM_STAGE"
sudo install -m 0755 "$VM_STAGE/victoria-metrics-prod" /usr/local/bin/
sudo install -m 0755 "$VM_STAGE/vmalert-prod" /usr/local/bin/
sudo install -m 0755 "$VM_STAGE/vmauth-prod" /usr/local/bin/
sudo install -m 0755 "$VM_STAGE/vmctl-prod" /usr/local/bin/
rm -r -- "$VM_STAGE"

# 5. create the service account, install the files from the table above, then enable the units
sudo useradd --system --user-group --home-dir /var/lib/victoria-metrics \
  --shell /usr/sbin/nologin victoriametrics
sudo systemctl daemon-reload
sudo systemctl enable --now prometheus-postgres-exporter prometheus-node-exporter \
  nvidia_gpu_exporter prometheus-alertmanager victoriametrics vmalert grafana-server
```

`victoria-metrics-prod` and `vmalert-prod` must have the binary SHA-256 values
`8aaafea8ea32ed04eea3064386110c6978d5db66e462406e6c9eb3b89c496d20` and
`f00e5b78f414d58310ac194c885005811ee3787a913bc7578f44c907014c9b6b` respectively.
The `vmauth-prod` and `vmctl-prod` binaries from that archive have SHA-256
`d224fffa798ebf0ab7a2865a3665a37b61267bb58c72f39b67c130c7cb770486`
and `3b29c8a5d29e71d098e100d7b17e00e38d63aa2fb1ac2362680397ea96d2910f`.

## Prometheus data migration and rollback

The 2026-08-31 cutover imported Prometheus's immutable snapshot blocks with upstream `vmctl`
before enabling `vmalert`. Importing first matters: an empty replacement can make counter
functions such as `increase(node_vmstat_oom_kill[15m])` treat the first observed counter value as
an increase. Historical samples provide the preceding value and avoid that cold-start alert.

Prometheus remains installed but disabled. Its 15-day TSDB stays at
`/var/lib/prometheus/metrics2`; VictoriaMetrics stores its imported and new data under
`/var/lib/victoria-metrics/data`. Roll back the metrics endpoint without deleting either store:

```bash
sudo systemctl disable --now vmalert victoriametrics
sudo tailscale serve --https=9480 off
sudo systemctl enable --now prometheus
curl -fsS http://100.85.100.81:9091/-/healthy
```

The Grafana datasource keeps UID `prometheus-proximal`, so dashboards continue to resolve if the
endpoint returns to Prometheus. Do not purge Prometheus or delete either data directory until the
VictoriaMetrics retention window has passed and the owner accepts removal.

## Verify

```bash
curl -s http://100.85.100.81:9187/metrics | grep '^pg_up'                     # pg_up 1
curl -s http://100.85.100.81:9187/metrics | grep '^pg_scrape_collector_success' # all 1
curl -s http://100.85.100.81:9835/metrics | grep '^nvidia_smi_gpu_info'        # RTX 3090 line, value 1
curl -s http://100.113.63.58:9835/metrics | grep '^nvidia_smi_gpu_info'        # peecee RTX 3090 Ti, value 1
curl -s http://127.0.0.1:8081/metrics | grep -c '^llamacpp:'                   # 11 llama-server series
curl -s http://100.85.100.81:9091/api/v1/targets | jq '[.data.activeTargets[]|{job:.labels.job,instance:.labels.instance,health}]'
curl -s http://127.0.0.1:8880/api/v1/rules | jq '[.data.groups[].rules[]|select(.health!="ok")]|length' # 0 rule errors
curl -s http://127.0.0.1:8880/metrics | grep '^vmalert_remotewrite_errors_total 0$'
curl -s http://100.85.100.81:3003/api/health                                  # database ok
```

## What it monitors (beyond stock collectors)

**PG17 fixes** — postgres_exporter 0.15.0 ships two collectors that break on PG17, so they're
disabled (`--no-collector.stat_bgwriter`, and `stat_statements` is left off) and replaced by
custom queries in `queries.yaml`:
- `stat_bgwriter`: checkpoint columns moved to the new `pg_stat_checkpointer` view in PG17.
- `stat_statements`: `blk_read_time` was split (`shared_blk_read_time`, …) in pg_stat_statements 1.11.

**`queries.yaml` custom metrics**

The primary exporter connects to `postgres` as of 2026-10-28. The owner authorized
deletion of the deprecated `striatum_daemon` database. Its supervisor-table
metrics and dashboard panels were removed before deletion; all remaining
collectors pass on PG18. The separate gpu-fleet exporter is unchanged.

- `pg_checkpointer_*` — `num_requested` should stay ~0 (validates `max_wal_size=16GB`).
- `pg_bgwriter_*`, `pg_stat_statements_top_*` (top 25 by total exec time).

Plus enabled built-ins: `long_running_transactions` (the 57014 / `transaction_timeout=120s`
family), `stat_activity_autovacuum`, `database_wraparound` (XID age — `…_seconds` is XID age,
not seconds; ÷2^31 ≈ 1.4% baseline), `statio_user_indexes`, `process_idle`.

**Dashboard** — `pg-proximal-health.json` (Grafana folder "proximal"): pg_up, backends vs
`max_connections`, cache-hit ratio, transactions/deadlocks/temp per db, checkpoints (forced vs
timed), bgwriter buffers, XID wraparound %, top-15
statements by mean time, and a host row (CPU/mem/disk from node_exporter). Regenerate with
`python3 dashboards/build_dashboard.py > dashboards/pg-proximal-health.json`. It's set as the
Grafana **home** dashboard (org pref `homeDashboardUID` + `GF_DASHBOARDS_DEFAULT_HOME_DASHBOARD_PATH`).

**Host dashboard** — `node-exporter-full-proximal.json`: the canonical "Node Exporter Full"
(Grafana ID **1860**), fetched + pinned to our datasource (uid `prometheus-proximal`) and dropped
into the same "proximal" folder. Re-fetch/refresh with `python3 dashboards/fetch_node_dashboard.py`
(downloads 1860, rewrites every datasource ref to ours, strips `__inputs`). Unlike the Postgres
case, importing a community dashboard here is fine — node_exporter metric names are stable across
versions, and its panel queries verified live against our `job="node",instance="proximal"` series.

> The Postgres-side community dashboard (Grafana ID 9628) was intentionally **not** imported:
> those target pre-PG17 / older-exporter metric names and would render half-broken here. The
> custom `pg-proximal-health` dashboard uses only metrics verified present against this exporter+PG17.

**GPU dashboard** — `nvidia-gpu-proximal.json`: the exporter author's own dashboard (Grafana ID
**14574**), fetched + pinned to our datasource and `job="gpu"`, dropped into the "proximal" folder.
Re-fetch with `python3 dashboards/fetch_gpu_dashboard.py`. Safe to import — its panels query the
exact `nvidia_smi_*` metric names this exporter emits (23 panels: utilization, VRAM, temp, power,
fan, clocks/throttle reasons). On the 3090, expect VRAM pinned ~23 GiB by the local LLM server.
The exporter logs a few `level=ERROR … unexpected characters` lines for exotic `nvidia-smi` fields
(`power_smoothing.*`) — best-effort parse warnings, harmless; metrics still serve.

## gpu-fleet exporter (second postgres_exporter instance, PROXIMAL-5)

The gpu-fleet registry (`~/git/gpu-fleet`) is live routing truth in Postgres — slots heartbeat
into `gpu_slots`, graduate `unverified → probationary → routable` (migration 009), evaporate
from the `live_slots`/`routable_slots` views past the 45s heartbeat TTL, and are claimed via
exclusive self-renewing leases (migration 007/RFC 0001). Wired into this stack 2026-07-20.

It lives in database **`gpu_fleet`**, not `striatum_daemon`, and postgres_exporter custom
queries **cannot be scoped per-database** — a shared `queries.yaml` would error every scrape in
one DB or the other. So a **second instance** of the same Debian binary runs as our own unit
`prometheus-postgres-exporter-gpufleet.service` (`100.85.100.81:9188`, job `gpu-fleet`): same
`postgres_exporter` role (plus explicit `SELECT` grants on the fleet tables — `role.sql`; the DB
is halbritt-owned, so run those as halbritt, not postgres), DSN pointed at `gpu_fleet`,
`--disable-default-metrics --disable-settings-metrics` **and** all nine default-enabled
new-style collectors switched off — it emits only the `pg_gpu_fleet_*` namespaces from
`exporter/queries-gpu-fleet.yaml`:

- `pg_gpu_fleet_summary_*` — always-one-row fleet totals: `slots_total`, `live_slots`,
  `routable_slots` (the alert-safe real-zero), `active_leases`, `routable_vram_free_mib`
  (derived free VRAM over routable slots).
- `pg_gpu_fleet_status_slots{status=…}` — slots per lifecycle status, zero-filled over the
  full CHECK enum so an empty status emits 0 instead of going absent.
- `pg_gpu_fleet_slot_*{node,endpoint_url,slot_id,…}` — per-slot heartbeat age, alive (decode
  probe, not HTTP 200), VRAM total/free, util, probe ms/streak.
- `pg_gpu_fleet_lease_*{holder,…}` — held exclusive leases: `held` 1 + `ttl_remaining_seconds`.
  The schema stores **no claim timestamp** and leases self-renew, so "lease age" is not
  derivable; a wedged holder shows as remaining TTL sliding to expiry un-topped-up.

**Dashboard** — `gpu-fleet-proximal.json` (folder "proximal", uid `gpu-fleet-proximal`):
overview stats (routable/live/registered/leases/free VRAM), status + heartbeat-age timeseries,
slot registry table, lease TTL + per-slot VRAM. Regenerate with
`python3 dashboards/build_gpu_fleet_dashboard.py > dashboards/gpu-fleet-proximal.json`.

**Alerts** — `gpu_fleet_alerts` group in `infra-alerting.rules.yml`:
`GpuFleetZeroRoutableSlots` (`…summary_routable_slots == 0` for 3m, `page` — every consumer
pick fails) and `GpuFleetHeartbeatStale` (`…slot_heartbeat_age_seconds > 90` for 1m, `warning`
— 2× the live TTL, i.e. a dead/wedged heartbeat writer or a decommissioned row needing DELETE).
Exporter-down blindness is covered by the generic `TargetDown`.

## Retired striatumd exporter (RFC 0137, historical)

The material in this section records the former integration. `striatumd` was retired and its
scrape job and rule files were removed on 2026-07-21; none of the commands below describe current
desired state. The `striatumd` workflow daemon exported its lifecycle/liveness internals as 15 Prometheus
families (RFC 0137, implemented D247). Wired into this stack 2026-06-20. Unlike the other
exporters this one is **loopback-only**: `/metrics` is multiplexed onto the daemon's MCP/HTTP
listener (loopback + tokenless by RFC 0137 §4), so Prometheus — running on this same host —
scrapes `127.0.0.1:9464` directly with no TLS/bearer.

**The scrape target had to be pinned.** The MCP/HTTP listener binds a **random port per boot**
(published to `/run/striatum/mcp-http-endpoint`), giving Prometheus no stable target. Fixed by
setting `Environment=STRIATUM_DAEMON_MCP_HTTP_ADDR=127.0.0.1:9464` in the striatum subsystem's
unit ([`../striatum/striatumd.service`](../striatum/striatumd.service)) — that env var is the
default for the daemon's `-mcp-http-addr` flag, so it pins the addr without touching `ExecStart`.
The daemon still writes the dynamic endpoint file; scraping ignores it and uses the pinned addr.

**Scrape job** — `striatumd` → `127.0.0.1:9464` (in `prometheus/prometheus.yml`). Verify it is
`up` at `100.85.100.81:9091/targets`.

**Rules** — `prometheus/rules/striatum-{recording,alerting}.rules.yml`, **vendored verbatim** from
the striatum repo (`go/pkg/metrics/rules/{recording,alerting}_rules.yml`) with only a provenance
header prepended; install to `/etc/prometheus/rules/` and reference them from `rule_files:`. They
pre-aggregate the counters/histograms (5 recording rules) and map each striatumd failure class to a
signal (9 alerts: `NecrosisRate`, `DoctorRed`, `WedgeAgeTail`, `LivenessMarginCollapse`,
`SupervisorOriginFlood`, plus the staleness/tick/conservation/cardinality closers). A guardrail
test in the striatum repo (`TestPrometheusRulesReferenceRegisteredMetrics`) asserts every series
they reference is one the exporter actually emits, so keep the bodies byte-identical to the source.
**Refresh** when the striatum copies change:
```bash
SRC=~/git/striatum/go/pkg/metrics/rules; DST=~/git/infra/hosts/proximal/config/observability/prometheus/rules
# (re-run the header+cat from the repo, then) sudo cp $DST/*.rules.yml /etc/prometheus/rules/
promtool check rules /etc/prometheus/rules/striatum-*.rules.yml && sudo systemctl reload prometheus
```
The alerts **evaluate** but are **not routed** — there is no Alertmanager on this box yet
(`alerting.alertmanagers: []`). Firing alerts are visible at `:9091/alerts`. (`LivenessMarginCollapse`
may sit `pending`/`firing` whenever lanes carry elapsed liveness deadlines — a real signal, not a
wiring fault.)

**Dashboard** — `grafana/dashboards/striatum-proximal.json` (uid `striatum-proximal`, folder
"proximal"), generated by `build_striatum_dashboard.py`. Panels map 1:1 to the RFC 0137 §3 taxonomy:
the necrosis/apoptosis lifecycle spine, wedge-age p99 + liveness-margin p05 forewarning, the #417
supervisor-flood signal, runs-by-state, lease transitions, non-terminal liveness events (F-A6), and
an exporter-health/data-quality row (snapshot age, tick status, cardinality clips, lifecycle
balance, doctor). It copies two load-bearing PromQL conventions from the rule files: the wedge-age
and liveness-margin **gauge histograms** are read by `histogram_quantile` directly (never through
`rate()`), and `cardinality_clipped_total` is a per-tick snapshot read with `max_over_time` (never
`increase()`). Regenerate with
`python3 dashboards/build_striatum_dashboard.py > dashboards/striatum-proximal.json`.

> **Restart hazard (learned wiring this in).** Pinning the port requires a `striatumd` restart,
> which re-exec's the on-disk binary `~/.local/bin/striatumd`. That binary is **committee-managed
> and drifts**; if it has drifted to one that supports an *older* DB schema than the live DB it
> crash-loops (`daemon PostgreSQL schema version N is newer than supported M`) and takes `/metrics`
> down with it. Recovery is to rebuild from a **clean worktree off `origin/main`** (which tracks the
> current schema) and install just the daemon binary — **never** `make install` (it runs the
> forbidden `striatum daemon install`, #509). Full detail in
> [`../striatum/README.md`](../striatum/README.md) (#503 / binary-drift).

**Verify striatumd end-to-end:**
```bash
curl -s http://127.0.0.1:9464/metrics | grep -c '^# HELP striatum_'                      # 15
curl -s http://100.85.100.81:9091/api/v1/targets | jq -r '.data.activeTargets[]|select(.labels.job=="striatumd")|.health'  # up
curl -s http://100.85.100.81:9091/api/v1/rules | jq '.data.groups|map(.rules|length)|add' # 14 (5+9)
# Grafana: dashboard "Striatum daemon — proximal (RFC 0137)" in folder proximal, panels live.
```

## Alerting rules (what fires)

The current `node/gpu/postgres/infra-alerting.rules.yml` files are authored here, installed under
`/etc/victoria-metrics/rules/`, and evaluated by `vmalert`. They use the house `page`/`warning`
severities and route through Alertmanager to `#proximal-alerts`.

| file | alerts | notable design choices |
|---|---|---|
| `node-alerting` | filesystem low/critical space, low inodes, read-only fs, memory low, OOM kills, high load | pseudo-fs excluded; read-only fs excluded from space alerts (it's its own alert); load normalized by core count via `group_left` |
| `gpu-alerting` | high/critical temp, HW thermal throttling | **no VRAM alert** — the LLM pins ~22.8 GiB by design, so VRAM-full would fire forever; temp + the driver's thermal-slowdown flag are the real hardware-risk signals. Fires per-GPU (proximal 3090, peecee 3090 Ti, and enceladus 3060) |
| `postgres-alerting` | pg down, connections >80/90%, deadlocks, long-running txn, XID wraparound warn/crit | wraparound metric is **XID age** (not seconds) → thresholds 1.5e9/1.9e9 of the 2³¹ limit; exporter 0.19 long-txn "oldest" is an **age in seconds** despite its timestamp suffix → compare directly with 600, guarded by `count>0` |
| `infra-alerting` | `TargetDown` (any `up==0` for 10m); `LlamaServerDown` (`up{job="llama"}==0` for 1m, `page`); `LlamaSlotSaturated` (`llamacpp:requests_deferred>0` for 5m) | `TargetDown` covers every job uniformly; the off-box peecee GPU target can flap when that host sleeps — silence there, don't loosen the rule. llama gets its own fast down-alert (1m — primary inference endpoint; a normal restart stays pending) and a queue-pressure alert: **no KV-cache-usage series exists** in this llama.cpp build (upstream removed `kv_cache_usage_ratio`), so deferred requests behind the single `-np 1` slot are the pressure signal. Down-alert fire-tested 2026-07-20 (90s deliberate stop, fired at 75s, reached Alertmanager). Also hosts `gpu_fleet_alerts`: `GpuFleetZeroRoutableSlots` (`==0` for 3m, `page`) + `GpuFleetHeartbeatStale` (`>90s` for 1m) — see "gpu-fleet exporter" above |
| `cairn-delivery` | `CairnInboxStarved`, `CairnDeliveryHoldStalled`, `CairnDeliveryAlertScanStale`, `CairnDeliveryAlertScanIncomplete` | Cairn's `delivery-alerts` timer publishes node_exporter textfile metrics; Prometheus owns firing and resolution. Plane is not notified. Tests are in `prometheus/tests/cairn-delivery.test.yml` |

Refresh/verify after editing with the installed `vmalert-prod` binary, then reload `vmalert`:

```bash
vmalert-prod -rule='prometheus/rules/*.yml' -dryRun \
  -datasource.url=http://100.85.100.81:9091
sudo install -o root -g victoriametrics -m 0640 \
  prometheus/rules/*.yml /etc/victoria-metrics/rules/
sudo systemctl reload vmalert
curl -s http://127.0.0.1:8880/api/v1/rules \
  | jq '[.data.groups[].rules[]|select(.health!="ok")]|length'
```

## Per-user inotify headroom (PROXIMAL-16)

Every minute `proximal-inotify.timer` publishes a node_exporter textfile.
The BPF iterator discovers host UIDs from active tasks with open files and from
inotify groups, then reads the kernel's per-UID instance counter. Descriptors
shared by fork, dup, or transfer have one charge. Nested user namespace charges
roll up to the host UID. UIDs with neither an observed task nor an open inotify
file have no series. The limit comes from `fs.inotify.max_user_instances`.
This collector uses the host kernel's BTF and the installed bpftrace 0.25.

In VictoriaMetrics, query the fraction of each UID's limit in use:

```promql
proximal_inotify_instances / on(job, instance) group_left proximal_inotify_instance_limit
```

The host sends a warning at 80%. A second rule detects a missing or stale sample.
The collector replaces its textfile only after a successful run. Inspect the last
valid sample with `cat /var/lib/prometheus/node-exporter/inotify.prom`.

Install from this directory, then install and reload the node alerting rules as above:

```sh
sudo install -m 0644 node-exporter/inotify-instances.bt /usr/local/libexec/
sudo install -m 0755 node-exporter/collect-inotify-instances /usr/local/libexec/
sudo install -m 0644 node-exporter/proximal-inotify.{service,timer} /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now proximal-inotify.timer
sudo systemctl start proximal-inotify.service
```

## Cairn delivery starvation metrics

`cairn-delivery-alerts.timer` runs `cairn delivery-alerts` every ten minutes. Until the
coordinated Cairn migration 109–114 rollout, its unit runs the dedicated
`~/.local/libexec/cairn/cairn-delivery-alerts` build (installed revision `4f2f2a8b` plus the
Prometheus exporter change from Cairn `a4aba9b7`), because the trunk binary cannot scan the
pre-migration schema. After that rollout, restore `ExecStart` to `%h/.local/bin/cairn`.
It atomically replaces `/var/lib/prometheus/node-exporter/cairn/cairn-delivery.prom` with one series per
observed starvation condition, plus `cairn_delivery_alert_scan_complete` and a scan timestamp.
Node exporter is configured with both its host textfile root and that Cairn subdirectory.
Prometheus resolves a firing alert when the next complete scan drops the condition. When the
scan is partial, the exporter preserves the previous complete condition set and marks the scan
incomplete, so a partial result cannot falsely resolve an existing alert. To turn this off, run
`systemctl --user disable --now cairn-delivery-alerts.timer` and complete one healthy scan so
the metrics clear.

## Alertmanager — alert routing

Until 2026-06-20 the alerting rules **evaluated but went nowhere** (`alerting.alertmanagers: []`);
firing alerts were only visible at `:9091/alerts`. Now `prometheus-alertmanager` (apt, 0.26.0)
routes them to **Slack `#proximal-alerts`** via a **dedicated** Slack app `proximal-alerts`
(workspace `gearheads`), deliberately isolated from the `praxis` app so alert traffic and Praxis
traffic never mix tokens.

**Topology.** `prometheus-alertmanager.service` binds the tailnet IP `100.85.100.81:9093` (ARGS in
`/etc/default/prometheus-alertmanager`; the HA gossip listener `:9094` is **disabled** —
`--cluster.listen-address=` empty — because this is a single Alertmanager, not a cluster). The
`10-tailnet-bind.conf` drop-in orders it `After=tailscaled` + `network-online.target` /
`Restart=on-failure`, like every other unit. `vmalert` sends notifications to it through
`-notifier.url=http://100.85.100.81:9093`.

**Routing (`alertmanager/alertmanager.yml`).** One receiver, one channel. The two severity tiers
share `#proximal-alerts` but get different urgency:

| severity | alerts | group_wait | repeat_interval |
|---|---|---|---|
| `page` | current rules labeled `severity=page` | 10s | 1h |
| `warning` | current rules labeled `severity=warning` | 30s | 4h |

An **inhibit rule** suppresses a `warning` when a `page` for the same `alertname`+`instance` is
already firing (no double-notify). Grouping is by `alertname`/`severity`/`instance`.

**The Slack app + the one secret.** Live app: **`proximal-alerts`** (`app_id A0BBJQQPGQ7`) in
workspace **`gearheads`** — an account-level fact, not a secret. Created from
`alertmanager/proximal-alerts.slack-manifest.json` via the manifest API (`apps.manifest.create`
with `--data-urlencode manifest@…` — Slack wants the manifest as a form field, not `-F …=@file`;
needs an `xoxe.xoxp-` config token minted at api.slack.com/apps, ~12h TTL), then an **Incoming
Webhook** is added to `#proximal-alerts` (browser, one click — see below). That
webhook URL is the **only** credential and is **never in git** — Alertmanager reads it from
`/etc/alertmanager/slack_webhook_url` (0640 `root:prometheus`) via `slack_configs.api_url_file`. The
repo carries `slack_webhook_url.template` (provisioning steps) + the manifest only.

**Provision the webhook (final step):**
```bash
# 1. create the app (config token from api.slack.com/apps -> "Your App Configuration Tokens"):
curl -s -F token="$XOXE_CONFIG_TOKEN" \
  -F manifest=@observability/alertmanager/proximal-alerts.slack-manifest.json \
  https://slack.com/api/apps.manifest.create | jq '{ok,app_id,error}'
# 2. install the app to gearheads + add an Incoming Webhook to #proximal-alerts (browser:
#    api.slack.com/apps -> proximal-alerts -> Incoming Webhooks -> Add New Webhook to Workspace).
# 3. drop the URL in (replaces the placeholder) and reload:
printf '%s' 'https://hooks.slack.com/services/T.../B.../XXXX' | sudo tee /etc/alertmanager/slack_webhook_url >/dev/null
sudo chown root:prometheus /etc/alertmanager/slack_webhook_url && sudo chmod 0640 /etc/alertmanager/slack_webhook_url
sudo systemctl reload prometheus-alertmanager
```

**Verify routing end-to-end:**
```bash
amtool check-config /etc/prometheus/alertmanager.yml                                   # SUCCESS
curl -s http://100.85.100.81:9093/-/healthy                                            # OK
curl -s http://127.0.0.1:8880/metrics | grep '^vmalert_alerts_sent_total'
curl -s http://100.85.100.81:9093/api/v2/alerts | jq -r '.[].labels.alertname'          # the firing alerts
# fire a synthetic alert through to Slack, then resolve it:
amtool alert add --alertmanager.url=http://100.85.100.81:9093 \
  test_route severity=warning --annotation=summary="routing smoke test"
journalctl -u prometheus-alertmanager -n 20 | grep -i slack                            # no "Notify ... failed"
```

## Secrets (never in git)

- **Slack incoming-webhook URL** — the `proximal-alerts` app's webhook, only in
  `/etc/alertmanager/slack_webhook_url` (0640 `root:prometheus`, read by Alertmanager via
  `api_url_file`). The repo has `alertmanager/slack_webhook_url.template`. See "Alertmanager" above.
- **Exporter DB password** — only in `/etc/default/prometheus-postgres-exporter` (0600 root).
  The repo has a redacted `.template`. `role.sql` documents the role without the password.
- **Grafana admin password** — generated at install, stored only in `/etc/grafana/admin.env`
  (0600 root), loaded via the `10-proximal.conf` drop-in. Retrieve with
  `sudo cat /etc/grafana/admin.env`. User `admin`.
- **HA InfluxDB read creds** — a dedicated read-only Influx user for the `HA-InfluxDB`
  datasource, only in `/etc/grafana/ha-influx.env` (0600 root). The repo has
  `grafana/ha-influx.env.template`. Create the user in the appliance's InfluxDB add-on
  (Chronograf UI), grant READ on `homeassistant` only, never reuse the HA write user.
  Wire it in by adding `EnvironmentFile=-/etc/grafana/ha-influx.env` to the
  `10-proximal.conf` drop-in.
- **Home Assistant VictoriaMetrics creds** — independent writer and reader
  values in `/etc/vmauth-homeassistant/credentials.env` (0600 root), rendered
  into `/etc/vmauth-homeassistant/auth.yml` (0640 root:vmauth-homeassistant).
  Grafana receives only the reader in `/etc/grafana/ha-victoriametrics.env`;
  Home Assistant's config entry receives only the writer. The plant bridge
  uses the reader and retains its old Influx credential for rollback.


## Transaction alert correction — 2026-10-28

The Ubuntu upgrade installed postgres_exporter 0.19.0. Its
`pg_long_running_transactions_oldest_timestamp_seconds` metric is a duration,
confirmed by the live HELP text and
[versioned collector SQL](https://github.com/prometheus-community/postgres_exporter/blob/v0.19.0/collector/pg_long_running_transactions.go).
The previous `time() - metric` rule interpreted millisecond transactions as
roughly 20,755 days old. Live `pg_stat_activity` had no long-running transaction.
The corrected rule compares the duration directly with 600 seconds and keeps
the five-minute persistence and nonzero-count guard. Scrape labels now identify
`18/main` in both active VictoriaMetrics and rollback Prometheus configuration.

Native rule regression coverage checks a short transaction, a genuine long
transaction, the exact ten-minute boundary, a stale age with zero transactions,
and the five-minute firing delay:

```sh
promtool test rules hosts/proximal/config/observability/prometheus/tests/postgres-alerting.test.yml
```

The test failed against the old expression (false positive and missed long
transaction), then passed with the corrected expression. Install the rule in
`/etc/victoria-metrics/rules/` and the scrape config at
`/etc/victoria-metrics/promscrape.yml`; reload `vmalert` and `victoriametrics`.

Live verification at 18:04 PDT: the corrected rule is healthy and inactive,
Alertmanager has no remaining `PostgresLongRunningTransaction` alert, and both
PostgreSQL scrape targets are up with `cluster="18/main"`. No database sessions
were cancelled or terminated. All 43 repository tests and validation pass.


Follow-up on 2026-10-29 at 20:06 PDT: a quoted notification still showed
`cluster=17/main` and a 20,755-day age. The bogus duration corresponds to
2026-10-28 17:37:14 PDT; retained `ALERTS` history has its last firing sample
at 18:03 that day. The current rule remained healthy/inactive, Alertmanager
had no matching alert, both targets used `18/main`, and PostgreSQL had no
open application transactions. This is evidence of the earlier alarm, not a
reverted live rule; the notification's delivery time was not independently checked.

The disabled Prometheus rollback service still had the old expression under
`/etc/prometheus/rules/`. Installed the same corrected canonical rule there
and verified byte equality and native rule checks. Keep both installed rule
directories synchronized when changing rules, so rollback cannot restore this
bug. Prometheus remains disabled; no production database sessions were changed.

## Cairn storage monitoring — 2026-11-01

The owner requested table-level attribution and growth alerts after Cairn reached
192 GiB. [Cairn storage — proximal](https://proximal.tail0ecc2e.ts.net:8853/d/cairn-storage-proximal)
shows database/table sizes, index bytes, estimated live/dead rows, insert/delete
rates and growth trends. Existing database-size history covers 15 days; table
history starts with this deployment. Rates require at least two scrapes; a full
six-hour trend needs six hours of observations.

A dedicated `prometheus-postgres-exporter-cairn.service` listens on loopback
`:9189`, scraped as `cairn-postgresql` every 60 seconds. It uses the existing
read-only `postgres_exporter` role plus CONNECT on Cairn. There are no application
table SELECT grants. Eight allowlisted tables are measured through PostgreSQL
catalogs, with a five-second SQL timeout and ten-second scrape timeout. No table
counts or data scans run during scraping. Row counts are estimates; insert/delete
rates use PostgreSQL counters and handle statistics resets. Data bytes include
TOAST; total bytes additionally include the main table's indexes.

Canonical files and installation:

- `exporter/queries-cairn.yaml` → `/etc/prometheus-postgres-exporter/queries-cairn.yaml`.
- `exporter/prometheus-postgres-exporter-cairn.service` → `/etc/systemd/system/`.
- `exporter/prometheus-postgres-exporter-cairn.default.template` → root-only
  `/etc/default/prometheus-postgres-exporter-cairn`, populated with the existing
  exporter credential outside Git. The template contains no usable credential.
- The job is in both VictoriaMetrics and rollback Prometheus scrape configs.
- `prometheus/rules/cairn-storage.rules.yml` → active `/etc/victoria-metrics/rules/`
  and rollback `/etc/prometheus/rules/`.
- `grafana/dashboards/cairn-storage.json` → `/var/lib/grafana/dashboards/`.

Warnings use the existing Alertmanager route: database size above 150 GiB for
30 minutes; a six-hour database-size trend above 2 GiB/day for 30 minutes; missing
candidate metrics or exporter query failure for five minutes. The size threshold
is intentionally below the observed 192 GiB so this incident remains visible.
Growth is a trend, not a disk-exhaustion forecast. Both thresholds are review
triggers, not permission to delete data. Host disk alerts remain independent.

Validation: native VictoriaMetrics config and vmalert rule checks, promtool
boundary/sustained-growth/shrinkage/missing-metric cases, exporter output, live
scrape/rule health, Grafana provisioning, and repository checks. Reloading scrape
and rule configuration does not restart PostgreSQL or Cairn.

Rollback: remove the Cairn job from both scrape configurations and its rule file
from both rule directories, reload VictoriaMetrics/vmalert, stop and disable the
new exporter, and remove its unit, private environment, query and dashboard files.
Revoke its database-specific CONNECT grant if no other monitoring uses it. The
main PostgreSQL exporter and its database-size history remain unchanged.

The retention investigation and its limits are recorded in
[cairn-storage-20261101.md](cairn-storage-20261101.md). Retention itself is now
deployed; see [candidate-retention.md](../cairn/candidate-retention.md). The
`CairnCandidateRetentionStalled` warning fires when rows were inserted for four days
with none deleted, sustained for a day, and stays quiet on a store with no searches.
Its promtool cases are in `prometheus/tests/cairn-storage.test.yml`. A table rewrite
temporarily raises the database size, so `CairnDatabaseGrowingFast` can fire during
one and clears afterward.
