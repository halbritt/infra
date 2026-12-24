# Cairn on managed PostgreSQL

Desired state: Cairn uses database `cairn`, owned by existing role `halbritt`,
on Proximal's managed PostgreSQL `17/main` cluster at `/var/run/postgresql:5432`.
Peer authentication is used; no new password or database superuser role is needed.
All application identities, tokens, API sockets, relay settings, and agent session
identities remain under the existing Cairn home.

## Installed configuration

- `managed-database.conf` is installed as `50-managed-database.conf` beneath the
  user unit drop-in directories for `cairn-api`, `cairn-scheduler`,
  `cairn-presence`, and each of the ten `cairn-wake-worker-NN` services.
- `cairn-api.service` and `cairn-scheduler.service` are installed as the user
  unit base files, without a dependency on the retired private store. Existing
  unrelated drop-ins are retained. Dependency removal requires replacing the base
  unit: empty dependency assignments in drop-ins did not remove those edges.
  User services cannot order against a system-manager unit;
  their existing retry policy handles the system cluster being unavailable.
- The database URL is scoped to these services, not exported globally into
  unrelated processes or disposable tests. Operator CLI commands can explicitly set
  `CAIRN_DATABASE_URL='host=/var/run/postgresql port=5432 dbname=cairn user=halbritt sslmode=disable'`.
- The legacy `~/.local/share/cairn/socket` directory is replaced by a symlink to
  `/var/run/postgresql`. This preserves existing CLI processes' default connection
  path; it leads to the same managed database, not a second server.
- `cairn-store.service` is masked. Its original unit is retained with migration
  evidence. The old `data` directory is archived and a regular-file marker at
  that path prevents the old local bootstrap script from initializing another
  private cluster accidentally. Do not run `scripts/local-store.sh start/backup`.

The relocation itself left the API and scheduling services on their existing
binaries and native behavior.
No source rebuild, migration-version change, token provisioning, or session
re-registration is part of this relocation.

## Runtime, semantic worker, and lifecycle hooks

- The installed CLI, API, `cairn-lifecycle`, and `cairn-stage-lifecycle` run Cairn `6eb3c05b` on schema 114 (since 2026-12-11). The prior `4f2f2a8b` binaries are retained beside them with the suffix `.before-schema114-20261211`; they are rollback artifacts only and must not be started against schema 114. Two wake slots were added on 2026-12-10: `cairn-wake-worker-08` (Agy `gemini-4-neon-high`) and `cairn-wake-worker-09` (Muse `muse-wonder-full-1.0` via `muse exec --yolo`), each with its own event profile under `~/.local/share/cairn/event-profiles/` and binding under `~/.local/share/cairn/wake/`. The API was restarted once so it would load the new profiles. Later the same day `cairn-wake-worker-10` (Muse `claude-opus-5-5`) joined the pool for the `minimax-plans` campaign, with the same profile and drop-in pattern and one more API restart. Stop a slot with `systemctl --user disable --now cairn-wake-worker-NN.service`. The host changelog records the [Capacity reader configuration and rollback](../../CHANGELOG.md#2026-12-02--live-quota-and-token-usage-on-capacity) and the [Shift schema cutover and landing producer](../../CHANGELOG.md#2026-12-02--shift-history-for-ledger-changes-and-trunk-landings).
- `cairn-api.service` uses drop-in `zz-c301-api-rust.conf` to run `~/.local/bin/cairn serve --semantic-rust-config ~/.local/share/cairn/semantic-rust/configs/d6b1b845e456d4e9…/semantic-rust-embed.json ...` with Rust `cairn-semantic-embed` query/document workers from `semantic-rust/payloads/834eda5e…`. The config is a byte-identical, content-addressed copy (since 2026-11-24, w24) of the former `go-rollout-d809e8f3/semantic-rust-embed.json`, so the API no longer depends on any rollout directory.
- `cairn-presence.service` uses `zz-c301-go-presence.conf` to run `~/.local/bin/cairn-lifecycle coordination watch`. As of 2026-12-18 the watcher uses `~/.local/share/cairn/go-rollout-f13e1825/watcher-bindings`. It holds one binding file per account; codex-3 is `codex-ffa458.json` (added 2026-12-24). Its Codex launcher pin must agree with the wrapper repair service.
- Rollout and recovery for CAIRN-906 are recorded in the [host changelog](../../CHANGELOG.md#2026-11-30--retire-finished-agy-helpers-cairn-906). The API starts first because the watcher uses the guarded `agent-leave` request.

### Codex terminal launcher

[CAIRN-1155](https://github.com/halbritt/cairn/commit/8ca85858f477e6b8cfbed3f4d66f77f0c13d67fe)
keeps the private app-server off the terminal. New launches through
`~/.local/bin/codex` use the same launcher across Codex homes. Existing
processes keep their original file descriptors until exit. On server
failure, treat the private diagnostic file as sensitive. It can contain
the last 16 KiB of server stderr, including command arguments.

Place the verified build at
`~/.local/share/cairn/executables/SHA256/cairn-codex-launch` with mode
0500. From this directory, run the first command below to activate the
installed build. The second command rolls back to the prior image.

```sh
./select-codex-launcher 640dc83f8ecb25f4354753aebf1b5725743915a2ef9cf4980561a2f8205f28f4
# Rollback only
./select-codex-launcher e0faf0b7b385c7b4dbe012a3284b9e5b44cd1652c648deaf5cb9082301896195
```

[The selector](select-codex-launcher) verifies the image and changes just
`--codex-launcher` in the presence drop-in. It also switches
`~/.local/bin/cairn-codex-launch` and runs the existing wrapper repair
service. It restarts the presence watcher and leaves the API, bindings
and hook settings in place.

Earlier hook rollout from 2026-11-23 (source `ae498426`; see the host changelog for that date).
- Claude (`~/.claude`, `~/.claude-harm`), Codex (`~/.codex`, `~/.codex-harm`), Agy (`~/.gemini/config`) and OpenCode (`~/.config/opencode/cairn-lifecycle.json`, `cairn-coordination.json`) hook rows delegate to staged Go launchers of the Go-only generations under `~/.local/share/cairn/go-rollout-ae498426/cohorts/`: `/3` (with `compact_inbox_version: 1`) for claude-one `6f2a5cfd`, claude-two `f131b449` and codex-shared `da06c663` (codex-one, codex-two); `/2` for agy-one and opencode-one, which cannot take compact inbox. The `/2` and `ae498426` /1 generations stay as rollbacks. Hermes stays on the `f7bec707` cohorts. Sessions started before a rollout keep their older launchers, so the `f7bec707`, `d809e8f3` and `3f574e89` rollout directories must stay.
- The Python semantic worker (`~/.local/share/cairn/semantic`, `semantic-python-retained`), its `semantic.conf` drop-in, the old `cairn267-distinct-api-4884f6a` unit and the Python presence stages (`deployments/cairn-423-*`, `cairn-424-*`, drop-in `90-cairn423-runtime.conf`) were removed on 2026-11-24 (w25). There is no Python rollback for the API or presence any more; `go-rollout-d809e8f3/revert.sh` no longer touches cairn-api.
- Reverse of the compact `/3` step: `~/.local/share/cairn/go-rollout-ae498426/revert-v3.sh`.
- Reverse of the `/2` step: `~/.local/share/cairn/go-rollout-ae498426/revert-v2.sh`. Reverse of the whole `ae498426` rollout: `~/.local/share/cairn/go-rollout-ae498426/revert.sh` (add `--api` to also return the API binary; get the coordinator's go first).

## Swarm view

`cairn-swarm.service` (user unit) runs `cairn swarm serve`: one live page per
campaign over stored coordination state (cairn `docs/swarm-view.md`,
CAIRN-826). Activated on 2026-11-27; the tailnet address was added on
2026-11-28 by the owner's decision ("Put it on a URL that I can click on",
CAIRN-886). The public address was added on 2026-12-02 by the owner's
decision ("make a publicly reachable url that I can use for that"; sign-in by
page token, chosen over Cloudflare Access because Zero Trust is not enabled on
the account), cairn `9544a2e8`.

| What | Where |
| --- | --- |
| Page, tailnet | `https://proximal.tail0ecc2e.ts.net:8087/` (tailnet only; opens signed in for the owner's tailnet login from the listed devices; no token) |
| Page, public | `https://swarm.harm.org/` through the Cloudflare tunnel (see [`../cloudflared`](../cloudflared/)) to the Unix socket `/run/user/1000/cairn-swarm/public.sock`. Sign-in only with the token in `~/.local/share/cairn/swarm-public.token` (mode 0600, separate from the loopback token); `cairn swarm url --public-origin https://swarm.harm.org` prints the link. Revoke every device: delete that file, `systemctl --user restart cairn-swarm`, make a new link. Cloudflare Web Analytics injects a beacon script that the page's CSP blocks; harmless. |
| Page, loopback | `http://127.0.0.1:8087/` (sign-in token in `~/.local/share/cairn/swarm-view.token`, mode 0600; `cairn swarm url` prints the link) |
| Base unit | `~/.config/systemd/user/cairn-swarm.service`: cairn `integrations/systemd/cairn-swarm.service` without the two `cairn-store.service` dependency lines |
| Database drop-in | `cairn-swarm.service.d/50-managed-database.conf`: [`managed-database.conf`](managed-database.conf), as for the other Cairn units |
| Flags drop-in | `cairn-swarm.service.d/flags.conf`: [`cairn-swarm-flags.conf`](cairn-swarm-flags.conf) |
| Capacity subscriptions | [swarm-subscriptions.json](swarm-subscriptions.json) maps each known Cairn binding to the quota account used by its harness. Install it as `~/.config/cairn/swarm-subscriptions.json`. |
| Capacity readers | The flags drop-in selects agent-usage at `http://127.0.0.1:8796/api/machine/quotas/v1` and the token dashboard at `http://127.0.0.1:3002/api/daily-burn`. Each service reports on its own schedule. |
| Device list | `~/.config/cairn/swarm-tailnet-clients`: [`swarm-tailnet-clients`](swarm-tailnet-clients) |
| Host files it reads | Read-only, numbers and model names only, while a page is open: Claude transcripts, Codex rollouts and, since cairn `3dc918fe` (2026-11-29, CAIRN-863), the Antigravity conversation stores `~/.gemini/antigravity-cli/conversations/SESSION.db` with their `-wal`. No lock is taken and no file is created beside them. Since cairn `262cb954` (2026-11-29, CAIRN-892 and CAIRN-905) it also takes one line of text for each live session, shown on the page and not kept: the first line of the newest typed prompt from each client's own `history.jsonl` (`~/.claude*`, `~/.codex*`, `~/.gemini/antigravity-cli`), or the first line of the agent message that started an Antigravity conversation; `--prompt-lines=false` turns that off. It also asks Herdr for the panes. |
| Tailscale Serve | `https` port 8087 proxies to the Unix socket `/run/user/1000/cairn-swarm/tailnet.sock` (made by `RuntimeDirectory=cairn-swarm`; a lock file beside it allows one server) |

Why a socket and not the loopback port: the page has operator actions, so its
tailnet door must not be a bearer link. tailscaled writes the caller's tailnet
login in `Tailscale-User-Login` on each proxied request and replaces a value
that the client sent (measured here on Tailscale 1.104.7). That header can be
trusted only on a listener that nothing else can reach. The socket has mode
0600 in a 0700 runtime directory, so only `halbritt` and root (tailscaled)
connect to it. The server admits there only the tailnet address, the page's
own origin, the one login in `flags.conf` and a device in the device list. The
loopback listener ignores those headers and still needs the token. Other
tailnet logins and devices with no user are refused.

Why a device list: the login is the same for every device of the owner, and
that includes proximal itself. A request to the tailnet address from any local
user or container on proximal (24 containers and about 20 service accounts on
2026-11-28) arrives with the owner's login. tailscaled also states the tailnet
address of the calling device (`X-Forwarded-For`, replaced like the login
header), so the server admits only the listed addresses: the owner's Windows
PCs (Enceladus, peecee, truck-pc), the Mac (liminal) and the two phones. Not
listed on purpose: proximal, archon, talos, home-assistant-fernside,
tailscale-exit-node and agent-ee-gate-c4. To add a device, add both of its
tailnet addresses (`tailscale status` shows them) to the list, install it and
restart the unit. Never add proximal's own addresses: the server refuses to
start with a list that names an address of its own host.

Shift requires schema 98 in the managed Cairn database. Migration 097 records ledger status changes from cutover. Migration 098 stores notices of successful trunk landings. On this host `~/.local/bin/git-land` uses the script in `~/git/cairn/scripts`. The API authenticates it with the dedicated `git-land` profile. For a fresh installation, run the following from a verified Cairn checkout after installing its binary.

```sh
CAIRN_DATABASE_URL='host=/var/run/postgresql port=5432 dbname=cairn user=halbritt sslmode=disable' cairn migrate
python3 scripts/provision-event-profiles.py --repo "$HOME/git/cairn" git-land
systemctl --user restart cairn-api.service
```

To suspend new landing notices, move `~/.local/share/cairn/event-profiles/git-land.token` to a private backup. Move it back to resume. Past notices stay visible.

Install or change:

```sh
install -d -m 0755 ~/.config/cairn
install -m 0644 hosts/proximal/config/cairn/swarm-subscriptions.json ~/.config/cairn/swarm-subscriptions.json
install -m 0644 hosts/proximal/config/cairn/swarm-tailnet-clients ~/.config/cairn/swarm-tailnet-clients
install -m 0644 hosts/proximal/config/cairn/cairn-swarm-flags.conf \
  ~/.config/systemd/user/cairn-swarm.service.d/flags.conf
systemctl --user daemon-reload && systemctl --user restart cairn-swarm.service
sudo tailscale serve --bg --https=8087 unix:/run/user/1000/cairn-swarm/tailnet.sock
```

Check:

```sh
systemctl --user is-active cairn-swarm.service
tailscale serve status | grep -A1 ':8087 '
curl -s -o /dev/null -w '%{http_code}\n' https://proximal.tail0ecc2e.ts.net:8087/   # 403 from proximal itself, by design; 200 from a listed device
```

Turn the tailnet address off (the loopback page stays):

```sh
sudo tailscale serve --https=8087 off
```

Then remove the four `--tailnet-*` flags and the two `RuntimeDirectory` lines
from `flags.conf`, and restart the unit. Turn the whole view off with
`systemctl --user disable --now cairn-swarm.service`.

## Candidate detail retention

Search diagnostics expire after 14 days, by a daily timer. See
[candidate-retention.md](candidate-retention.md) for the decision, operation and
recovery.

## Delivery starvation alerting

`cairn-delivery-alerts.timer` runs the global `cairn delivery-alerts` every ten minutes.
It publishes
starved inbox and held-delivery conditions as node_exporter textfile metrics at
`/var/lib/prometheus/node-exporter/cairn/cairn-delivery.prom`; vmalert owns the alerts and
Prometheus state owns resolution. No Plane work item is created. See
[the observability README](../observability/README.md#cairn-delivery-starvation-metrics).
Turn alerting off with `systemctl --user disable --now cairn-delivery-alerts.timer` after a
healthy scan, so the current condition series clear rather than lingering.

## Native coordination hooks

`coordination-entrypoint.py` is installed as the regular executable file
`~/.local/share/cairn/coordination/coordination.py`. It selects the complete
verified bundle at
`~/.local/share/cairn/deployments/codex-interrupt-agent1333-20261108/lifecycle/`.
The native hook commands keep their existing paths and account configurations.
Runtime implementation remains canonical in the Cairn repository; this launcher
records the host's selected deployment.

The selected bundle preserves the previously installed implementation with only
the Codex interruption repair from Cairn commit `86a78e6f`. Interruption updates
presence and returns `{}`, preserving pending inbox work. All three Codex profiles
use this entrypoint. The presence service and pinned inbox memory/bridge bundles
keep their separate deployment paths.

The adjacent old helper files and manifest are retained installation material;
the launcher loads the selected deployment's own manifest and helpers. Do not
replace individual members of a live pinned bundle. See the
[deployment record](codex-interrupt-20261108.md) for verification and rollback.

## Frank / ChatGPT messaging

Frank reaches Cairn through a dedicated private OpenAI tunnel and a supervised
connector inbox. See [configuration, identity and operations](frank-tunnel.md).

## Backup and recovery

The managed cluster's pgBackRest backup/WAL schedule now covers the Cairn database.
Cairn audit checkpoints complement physical backups; they are not substitutes for
full data backups. Run artifacts outside PostgreSQL retain their existing locations
and are not covered by PostgreSQL backups.

The retired data is a retained cutover recovery source, not a live fallback.
After new writes are accepted by the managed database, pointing clients back at
the old copy would lose those writes. Recovery must preserve the latest managed
state or use Cairn's explicit restore/admission workflow for a historical restore.
See `MIGRATION-2026-09-29.md` for execution evidence and retained artifact paths.
