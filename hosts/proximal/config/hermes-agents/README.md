# Hermes missions on proximal

See [operator commands](../../../../services/hermes-agents/README.md).
These user services are independent of the existing hermes-gateway service.
Leave its home, launcher, Slack binding, cron jobs and updater untouched.

## Files and ownership

| Source | Installed location |
|---|---|
| Service fleet.py, inference.py, tasks.py, operations.py, specialists.py, watch.py, missions, routes and releases | ~/.local/lib/hermes-agents/ |
| proximal_ops.py, agents.json and host.json | ~/.local/lib/hermes-agents/ |
| install | Creates ~/.local/bin/hermes-fleet link and installs units under ~/.config/systemd/user/ |
| hermes-mission@.service | Supervises a networkless Docker container by immutable image ID |
| hermes-inference@.service | One host broker per mission, tied to that mission's lifecycle |
| hermes-tasks.service and timer | Poll gateway receipts and evaluate due work each minute |
| Service bridge.py | Baked into the image at /opt/bridge.py |
| hermes-watch.service and timer | Independent host detector and private incident delivery |
| setup-backup | Private age tools and public recipient in the installed library, recovery identity under /etc/hermes-agents/ mode 0600 |
| verify-snapshot | Run from this directory against an encrypted snapshot |

Host-only task state, snapshots, rendered inputs, private results and broker
sockets live under `~/.local/share/hermes-agents/<id>/` with a 0700 parent.
Each container sees only its own read-only route directory and managed files.
Its named Docker volume `hermes-mission-<id>` holds the writable home at
`/opt/data`. The broker socket is writable across the UID boundary inside that
private directory. Containers have no Docker socket, host credentials, host
network or shared writable mounts. Never mount the owner's home or pass the
operator's environment. Treat Docker access as host administration.

## Build and install

Run on proximal as the owner. Requires Docker, systemd user lingering, jq,
uv, Python 3.14, a C compiler, SQLite CLI, an active gpu-fleet heartbeat and
the local gpu-fleet checkout. Confirm the cache and SSD3 device match.
The release uses the exact upstream and local integration commit in
`services/hermes-agents/releases/pilot.json`. The carried commit is local.
A verified incremental Git bundle is at
`~/.local/share/hermes-agents/releases/2cdb8c93.bundle`. If the candidate
checkout is retired, fetch the bundle's HEAD into a local Hermes clone that
contains upstream 7bd5e4f2. Use that clone as the build argument.

```sh
cd ~/git/infra
findmnt -T "$HOME/.cache"
findmnt -T /srv/ssd3
services/hermes-agents/build /var/lib/update-bot/staging/hermes-candidate-7bd5e4f2
cd hosts/proximal/config/hermes-agents
./setup-backup
./install
hermes-fleet plan
hermes-fleet start chief
hermes-fleet start infra
hermes-fleet start steward
hermes-fleet check steward
# Inspect the steward result before activating the remaining roles.
hermes-fleet start ops
hermes-fleet start shop
hermes-fleet start research
hermes-fleet check shop
hermes-fleet check research
systemctl --user enable --now hermes-watch.timer hermes-tasks.timer
hermes-fleet status
hermes-fleet report
```

The build takes a Git archive and frozen uv lock. It uses a digest-pinned
Python image and verifies the SQLite tarball hash. Build scratch stays on
SSD3. Docker manages the final layers. The backup setup extracts age
1.2.1-1build1 from the configured Ubuntu repository without changing system
packages. Keep the recovery identity separately protected. The local encrypted
snapshots alone cannot recover from loss of this host and its key.

## Monitor and upgrade

```sh
systemctl --user list-timers hermes-tasks.timer
systemctl --user status hermes-mission@infra hermes-inference@infra
journalctl --user -u hermes-inference@infra -n 15
hermes-fleet jobs infra
hermes-fleet model infra ops-hosted --next-task --dry-run
```

Check the timer's last result, tick age, queue delay and lease exit. Verify
the actual answering model through the lease receipt. Hermes can return
an empty runtime field on this build. For a release, add a versioned release
JSON, run the build with that name as its second argument and change the
release of one mission. Install applies host code and unit definitions but
never restarts gateways. Applied images stay pinned across reboot. Use
`plan`, `pause`, `start`, then a synthetic `ask --fixture` on one agent.
Check the sibling container ID remains unchanged. Use a new immutable name
for a new build. Keep prior images and snapshots for rollback. Broker or
shared unit changes require restarting the affected instances individually.

## Snapshot and rollback

Pause first. Run `hermes-fleet snapshot infra` and then
`./verify-snapshot /path/printed/by/snapshot`. Verification uses the protected
recovery identity and restores only the two SQLite database families to a
private temporary directory on SSD3. Before a changed start, the CLI also
takes an encrypted snapshot. A complete directory has home and operator
archives plus a completion marker containing the matching image ID.

For rollback, keep the mission stopped and its boot unit disabled. Preserve
the current home and operator data separately. Decrypt both archives into
isolated staging, restore the named home with its assigned UID, restore the
operator files with owner-only permissions and recreate the private route
directory with mode 0711. Check the volume label, image ID and latest receipts
before resuming. Reconcile newer tasks individually and never replay unknown
effects. Use `resume` to launch the saved image. A cross-host move also needs
the previous instance fenced, the image and key available at the destination,
new placement and route review, and a verified restore before scheduling.
No second host was activated in this pilot.


## Infra operator

On 2026-12-15 the owner directed the infra mission to investigate and fix
routine reversible faults. Keep its existing volume, UID, task history and
local route. The transition between `infra-observer` and `infra-operator` is
allowed only for this identity. Pause it before changing the assignment.
Use `./install`, `hermes-fleet plan infra`, then `hermes-fleet start infra`.
To suspend repairs run `hermes-fleet pause infra`. This withdraws any pending
decision and leaves other missions running. The existing user scheduler runs
the host code. The container receives neither system credentials nor a shell
on proximal.

The shared scheduler polls pending work each minute. Routine host scans run
every five minutes. Explicit checks, chat and repair verification can request
fresh evidence sooner. An activating job retains its last failure until
a subsequent scan can check the outcome.

[proximal_ops.py](proximal_ops.py) is the local policy. The host looks at
failed persistent system and user services and timers, selected critical
units, the last Restic result and its age, five filesystems, nine HTTP
endpoints and the active Prometheus alerts Alertmanager notifies (labels and
annotations; silenced and inhibited alerts are excluded). A changed alert set
triggers a review at the next minute tick, outside the five-minute scan
spacing. Journal input is reduced to known diagnostic terms from the failed
invocation. No raw logs go to the model.

* For the five web services and four exporters in ENDPOINTS, start a failed,
  enabled unit only when its endpoint refuses connections. Verify active
  state and HTTP 200. For a failed enabled watch, logrotate or backup timer,
  start the timer and verify active state. Never force a backup. A persistent
  timer may catch up a missed occurrence. Respect stopped or disabled units,
  pending jobs, configuration drift and the first 90 seconds of recovery.
* For a failed logrotate run, check both package records and exact rule
  contents, duplicate diagnostic, available space and rollback destination.
  Move only the untouched obsolete cloud-init rule to
  `/var/backups/hermes-logrotate-cloud-init.obsolete`. Revalidate and restore
  the old file if validation fails. Run the normal service once and check
  the fresh exit timestamp, success and configuration. There is no forced
  rotation. For manual rollback pause infra, preserve both copies and
  move the saved file back only if the duplicate conflict has been resolved.
* All other faults, including active but unhealthy endpoints, database
  maintenance, storage cleanup and uncertain deliveries, stay visible in
  `hermes-fleet report` for operator review. Never resend a delivery to test it.

The model picks at most one offered key per review. The runner checks the
same boot and failure timestamp and expires decisions after ten minutes.
It persists intent before invoking the runbook. A prior attempt blocks the
same failure, and new failures on that unit have a one-hour cooldown.
An uncertain outcome blocks further attempts on the target. Check the
actual unit, endpoint and action history before reconciling an uncertain
record. Preserve history. When resolved, pause infra, archive the matching
per-target guard outside `records/actions/` and resume. The host uses its
existing noninteractive sudo for specific system commands only. No new
sudoers rule, provider, messaging route or remote login is involved.

Run focused tests from the repository root. The second command creates a
unique temporary user service and waits for its 90-second recovery window.

```sh
mise run host:exec -- python3 -m unittest discover -s tests -p 'test_hermes*.py'
mise run host:exec --timeout 3m -- python3 tests/hermes_operator_canary.py
```

## Specialist bindings

The [specialist runbook](../../../../services/hermes-agents/SPECIALISTS.md)
covers responsibilities, source checks, output contracts and incident handling.
Use Poppler pdftotext for the cabinet layout. The host record binds the board
repository, artifact cache and one selected Dropbox PDF. Research uses the
public crates.io registry. No repository, Dropbox directory, private API
identity or unrestricted network is mounted into a container.

An update to these host scripts requires running ./install and verifying
both timers. For changed mission definitions review plan, pause and start
only the changed instance. To park specialists individually, use pause.
The monitor treats disabled missions as intentionally parked. For removal,
stop the independent timer before removing its unit, preserve receipts and
encrypted snapshots and restore the previous inventory. Do not stop the
shared tasks timer while chief or infra uses it.
