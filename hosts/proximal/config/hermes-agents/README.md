# Hermes missions on proximal

See [operator commands](../../../../services/hermes-agents/README.md).
These user services are independent of the existing hermes-gateway service.
Leave its home, launcher, Slack binding, cron jobs and updater untouched.

## Files and ownership

| Source | Installed location |
|---|---|
| Service fleet.py, inference.py, tasks.py, specialists.py, watch.py, missions, routes and releases | ~/.local/lib/hermes-agents/ |
| agents.json and host.json | ~/.local/lib/hermes-agents/ |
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
