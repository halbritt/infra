# Host changelog

## 2026-12-08 — Retire the codex-3 subscription

Removed the third Codex login and its active home. Preserved its session history
under `~/.local/state/retired-profiles/codex-3/` and updated the skill installer
to `bebb723`. Verified the default and Harm mirrored credential files remained
present. The driving agent already uses the Harm profile.

## 2026-12-01 — Repair stalled RCEB agent replacement

- Owner reported the driving agent down. The controller had blocked on a Cairn
  heartbeat at 2026-11-25 15:39 PST: client schema 94 could not read database
  schema 95. Its preceding Codex turn completed and left no in-flight attempt.
- Replaced the stale `ae498426` CLI with proximal's `42dbd2b8` build after
  verifying protocol negotiation; verified the existing execution's heartbeat.
  Backup binary and original state: `~/.cache/rceb-recovery-20261201/`.
  Resumed only the overdue handoff before the requested fresh conversation,
  retaining `gpt-6.2-astra` on the `codex-harm` subscription.
- Blocked timer ticks now fail visibly without overwriting the original failure
  or replaying uncertain effects. Regression coverage verifies repeated blocked
  ticks preserve the incident. `mise run test`: 158 tests, 148 passed and 10
  opt-in host integration checks skipped; infrastructure validation passed.
  Compiler Driver units and the pinned checkout remain under their existing
  ownership.

## 2026-11-30 — Shared mechanical CAD tools

Installed and verified build123d 0.13.0, CadQuery 2.8.0 and SolidCraft 0.52.0. The user timer checks SolidCraft stable releases daily.

## 2026-11-27 — install Dropbox sync

At the owner's request, installed the official Linux x86-64 client 280.4.5053
and Dropbox CLI under `halbritt`. Verified the archive's Dropbox signature
and enabled the [Dropbox user service](../../roles/dropbox/README.md).
The running client returned a device-link prompt on first start.

## 2026-11-26 — remove LibreChat

At the owner's request, removed the LibreChat socket and TCP proxy on the tailnet address. The dedicated HTTPS listener is retired.

## 2026-11-26 — private LibreChat HTTPS

Installed a Tailscale-interface-only TCP listener for LibreChat. It forwards HTTPS to Proximal, which already uses its own port 443. Verified access to the hostname from peecee. [Socket and upstream](https://github.com/halbritt/infra/blob/9489887bbc6b871f4a2c62ead1d903c225d8b20c/hosts/talos/config/librechat-ingress/README.md).

## 2026-11-25 — RCEB driving-agent context replacement

- Principal requested replacement now and every 48 hours, with a handoff before
  a fresh context; corrected the requested model to `gpt-6.2-astra` on
  `codex-harm`. The old codex-3 executor has been stopped since November 22 and
  its terminal handoff is retained.
- Added the canonical bounded-turn supervisor, continuation timer and role
  prompt under `config/striatum/`. Retirement requires a saved, quiescent
  handoff; successor bootstrap creates a new native conversation and Cairn
  identity. Root verifies readiness before each activation. Unknown effects
  and provider failures stop automatic continuation instead of being replayed.
- No native compiler timer, graph gate, hold, attempt budget, checkout base,
  credential or accepted decision is changed by conversational replacement.

## 2026-11-24 — Cairn removals: R-07 staging, old rollouts, Python presence stage (w25)

- CAIRN-301 w25-removals (operator agent-2485). Manifest before the first delete: proximal `~/.local/share/agent-evidence/w25/manifest-talos.tsv`; each path rescanned by `refscan` immediately before deletion by exact path.
- Deleted (1076.0 MB), 18:34:52–18:34:53 PST: `~/.local/share/cairn/r07-stage1-*` (the five directories by exact name, 723.6 MB), `go-rollout-f7bec707` (211.3 MB), `go-rollout-d809e8f3` (140.4 MB), `deployments/` (only `cairn-424-a6dfabb3`, Python presence, 0.7 MB). No session or process used them; the only outside references were inverse backups.
- `go-rollout-ae498426/revert.sh` (the /1 inverse back to f7bec707) now exits with a RETIRED message; original kept as `revert.sh.pre-w25`. `revert-v2.sh` is unaffected.
- Health after: a fresh `opencode run` on the ae498426 opencode-one launchers ran SessionStart recall, coordination registration and a request round trip (handled). No service restarted. Last talos change 18:35 PST.

## 2026-11-24 — Cairn MCP facade: none registered

- CAIRN-301 w23 inventory: no client on Talos registers the `cairn mcp` facade (Claude homes have no Cairn MCP server; OpenCode uses its tool adapter on `~/.local/bin/cairn`). Nothing changed.

## 2026-11-24 — Cairn: hooks-only by decision; compact inbox not applicable; capture rerun passes

- Owner decision 2026-11-23 22:15 PST (CAIRN-301 w20): Talos runs Cairn hooks only. It has no `cairn-presence` watcher by decision, so the idle-wake and watcher-census rows do not apply here. Do not install a watcher.
- Compact inbox (`compact_inbox_version`) cannot be enabled on the `opencode-one` binding: it requires Codex or Claude native delivery. No configuration was changed.
- The SessionEnd capture that failed on the Fable limit in w17 now completes: a fresh `opencode run` (local model) at 02:07 PST gave SessionStart, PostToolUse and SessionEnd `engine_completed` rc 0 (SessionEnd `saved`, 10.4 s). Evidence: `go-rollout-ae498426/backups/w20-opencode-talos-trace.jsonl`.

## 2026-11-23 — Cairn OpenCode hooks restaged as Go-only `/2` (`ae498426`, canary)

- Owner-approved (2026-11-23) second step of the redeploy, CAIRN-301 w15 (operator agent-2485, coordinator agent-2481): restage as Go-only `/2` (`receipt_schema cairn.lifecycle-compatibility/2`: no snapshot, no `.py` member, empty retained launchers) from the same build (`ae498426`; `cairn-lifecycle` `881ab664…`, `cairn-stage-lifecycle` `8577155c…`), in the same root `~/.local/share/cairn/go-rollout-ae498426/` (helpers `plans/*2.py`). The `ae498426` /1 generations stay as the rollback; `revert-v2.sh` reverses the /2 publications from their recovery records.
- /2 generation opencode-one `daef8225` (no `.py` member); hook selection with 12 Go rows published 09:25:26 with `publish-settings --role memory|coordination` (recovery records in `~/.config/opencode/.cairn-native-*.json`).
- Verified: fresh `opencode run` SessionStart recall and PostToolUse rc 0; a self-addressed notice drained into a context whose launcher is the `/2` Go launcher `54b4cfab…` (exec `bin/881ab664…`), acknowledged; a process sampler saw no snapshot-directory access during the run. SessionEnd capture still fails on the selector's Fable usage limit (unchanged config).
- Reverse: `go-rollout-ae498426/revert-v2.sh`.

## 2026-11-23 — Cairn client and OpenCode hooks to `ae498426`

- Owner-approved redeploy (CAIRN-301 w9, operator proximal agent-2485). Rollout root `~/.local/share/cairn/go-rollout-ae498426/` with `dist/` copied from proximal: `cairn` `be9e35d6a1b50f9b…`, `cairn-lifecycle` `881ab664548ad4c1…`, `cairn-stage-lifecycle` `8577155c0fd6e679…`, installed in `~/.local/bin`.
- Staged /1 `opencode-one` generation `e04035b3` and hook selection `71550eba` (all 12 rows Go, including PostToolUse/PostToolUseFailure). Published `cairn-lifecycle.json` and `cairn-coordination.json` with `publish-settings --role memory|coordination` (recovery records in `~/.config/opencode/.cairn-native-*.json`). Plugin `.ts` files are unchanged.
- `publish-settings` refuses a group-writable ancestor; `~/.config` was `0775`. Changed to `0755` with coordinator approval (group `halbritt` has no other member, nothing else owns files there). Inverse: `chmod 775 ~/.config`.
- Checked: fresh `opencode run` (local model) ran SessionStart recall and PostToolUse through the Go launcher (rc 0) and registered a session. SessionEnd capture failed because the capture selector's Claude account hit its Fable usage limit; the configuration is unchanged from `f7bec707`. No presence unit on talos.
- Reverse: `go-rollout-ae498426/revert.sh` (reverse-settings, prior binaries, `~/.config` mode). Keep `go-rollout-f7bec707/` and `go-rollout-d809e8f3/`.

## 2026-11-22 — Windows peecee SSH access

At the owner’s request, added the Windows account `halbr@peecee`’s existing Ed25519 public key to `halbritt`’s SSH authorized keys. Fingerprint: `SHA256:qfaOrUQoQNDerf26zlAYKPou0E9EQq7NkBhmQAijo2c`. Verified a public-key login from Windows peecee with strict host-key checking. Windows peecee now selects this account with `ssh talos`.

## 2026-11-21 — Cairn client and OpenCode hooks to `f7bec707`

- Owner asked (proximal agent-2440) to finish the hook republication on every host. Proximal's API has been `f7bec707` (schema 094) since 2026-11-20.
- New rollout root `~/.local/share/cairn/go-rollout-f7bec707/` (same layout and driver as archon's).
- Installed `~/.local/bin/cairn` (sha256 `7956c3b34cba3b33...`), `cairn-lifecycle` (`eb594babd9ac9987...`) and `cairn-stage-lifecycle` (`53a815e166679958...`).
- `~/.config/opencode/cairn-lifecycle.json` and `cairn-coordination.json` now point at the `opencode-one` cohort under the new root (hook selection `578e8c97-41a6-44a2-93a5-eca7e621c9be`); the two plugin `.ts` files were rewritten with identical bytes.
- `cairn opencode-install --config-dir ~/.config/opencode ... --replace` updated `tools/cairn.ts`; `cairn.json` gained the explicit default `max_tokens`. `--messaging` not enabled. Previous copies: `backups/tools-cairn.ts`, `backups/cairn.json`.
- Checked: an `opencode run` session wrote coordination and memory hook state with no Cairn error in the OpenCode log. The model call itself failed with the provider's `Insufficient balance` error, which is unrelated.
- Reverse: `~/.local/share/cairn/go-rollout-f7bec707/revert.sh` (binaries and the four plugin files; the tool adapter restore command is printed at the end). Keep `go-rollout-d809e8f3/`.

## 2026-11-18 — deploy Cairn Go CLI and OpenCode lifecycle hooks

- Fast-forwarded `~/git/cairn` to `d809e8f3c0f8c31dfd33259427cfbd74f1ab0599` (CAIRN-301) and installed VCS-stamped `~/.local/bin/cairn` (`83f63c06…`), `cairn-lifecycle` (`ca7766bb…`), and `cairn-stage-lifecycle` (`6737cf70…`).
- Staged `/3` `opencode-one` generation under `~/.local/share/cairn/go-rollout-d809e8f3/` and updated `~/.config/opencode/{cairn-coordination.json,cairn-lifecycle.json}` and `~/.config/opencode/plugins/{cairn-coordination.ts,cairn-lifecycle.ts}` to delegate to Go launchers. Removed leftover `.incoming-876774b1-*` staging files.
- Verified `cairn agent version` (`client` and `server` both `d809e8f3`) and smoke-tested Go `SessionStart` and zero-prompt `SessionEnd` (`rc=0`). One-command rollback: `~/.local/share/cairn/go-rollout-d809e8f3/revert.sh`.

## 2026-11-17 — deploy shared development skills and tools

Owner requested the completed skillpack design on Talos. Fast-forwarded clean
skillpack to `4cc79a212cfcb2a8f87c47c0a3c568f82c3617ea` and infra to
`d72cbb702019e9aae4ac6a7f1f005030f6474bcd`; installed canonical Cairn checkout
`9127ee7dca3e12f19de1a6817d0c0cb86d1e26bf`. The former `~/git/cairn` held one
loose helper script; preserved it under
`~/.cache/skillpack-development-1916/remote-talos/cairn-before-checkout/` before
replacing that directory. Existing `git-land`/`git-wt` wrappers are unchanged.

Installed all 71 skills and the evidence/checkpoint commands. Ten deployment
checks passed, including 426 skill symlinks and 213 byte-matching copies. Seven
runtime controls passed: evidence inspection/current/stale, checkpoint
current/stale, and actual local Git landing with current/stale advisory evidence.
Disposable repositories were removed; all source checkouts were clean. Selected
results are `~/.cache/skillpack-development-1916/remote-talos/verification.json`
on Talos and proximal. Native Cairn history was not exercised. No runtime service,
authentication or graphical-session changes. Maintenance and installed paths:
[development-tools](config/development-tools/README.md).

## 2026-10-26 — install ast-grep

Installed ast-grep `0.51.0` at `/usr/local/bin/ast-grep`. Seven structural-search
checks passed. Provenance and installation:
[shared/ast-grep](../../shared/ast-grep/README.md).

## 2026-10-25 — install Probe code search

Installed the verified upstream `v0.6.0-rc343` native binary at
`/usr/local/bin/probe`. Ten fixture checks passed for Probe and ugrep. Release
identity, digest, installation and rollback:
[shared/probe](../../shared/probe/README.md).

## 2026-10-25 — install ugrep

Owner confirmed Talos as the intended host. `sudo apt-get install
--no-install-recommends ugrep` installed Ubuntu's `7.5.0+dfsg-1` package. Verified
`/usr/bin/ugrep`, its version, and an exact-line stdin search with line numbers.

## 2026-10-24 — Striatum-next host responsibility

Replaced the retired agent-ee responsibility with Striatum-next in machine
metadata and recorded the live checkout, instance, generated-unit ownership,
source read-only fence and retained relay/credential services.

## 2026-10-24 — Striatum access-only credential delivery

Linked both Claude harness credential files to the profiles mirrored by the
existing proximal timer. Added a validating installer and installation mapping
in `config/striatum/`. The standard harness previously retained an expired regular
file; the Harm harness already used the intended link. No login, new refresher,
service restart or native account-hold clearance.

## 2026-10-24 — linger enabled for halbritt (owner)

`sudo loginctl enable-linger halbritt` (`/var/lib/systemd/linger/halbritt`). The user
manager now outlives ssh sessions, so the striatum-next drive's `systemd-run --user`
scopes and user services keep running after logout. Revert with `sudo loginctl
disable-linger halbritt`. At the time `striatum-talos-migration-verify.service` (a
`striatum reconcile --verify` from the drive move) was failed; that belongs to the
striatum-next migration and was left alone.

## 2026-10-24 — retired from agent-ee and cleaned (owner)

The owner said: "it should not be running anything related to agent-ee at present, and
should be cleaned up. I'm moving the striatum-next drive to it." Nothing was running
(admission drained, no containers or agent processes).
- **Archive:** proximal `~/.local/share/infra/talos-agent-ee-archive-20261024/`
  (1.2 GB, checksums verified on both ends). It holds git bundles of every repo, with
  all branches and worktree HEADs; the dirty worktrees' patches and untracked files; the
  talos-only burndown files; fome-qualify logs; agent-521's harness evidence; and the
  hostmon and AGENTEE-438 probe files.
- **Removed:** agent-ee/fome-mc/kicad-route/kicad-happy checkouts and worktrees,
  caches, `/tmp/agent-ee-*`, all Docker images and the build cache (about 45 GB),
  `native-admit`, `ae-ci-exec`, the hostmon probe, rustup and user-site pins, the KiCad
  user config, the KiCad packages and ngspice (purged, with 180 automatic
  dependencies), the KiCad snapshot apt source and keyring, and the agent-ee userns
  sysctl (`apparmor_restrict_unprivileged_userns` back to 1).
- **Unregistered:** proximal launcher `HOSTS`/`KICAD_HOSTS`/`KICAD_REVIEW_HOSTS`, the
  `talos` git remotes in proximal's agent-ee and kicad-route, and native admission.
- **Kept:** docker (held), node, the claude/codex CLIs and their mirrored login
  profiles, uv, git-wt/git-land, and stock bubblewrap/poppler/build tools.
- `/` was extended to the whole VG (473.9 GiB) during the cleanup, outside it.
- Disk use is 16 GB of 466 GB.

## 2026-10-23 — agent-ee AppArmor profile removed (owner)

The owner: "remove the apparmor profiles like I asked". The enforce-mode
`agent-ee-container` profile was unloaded (`apparmor_parser -R`). Its file in
`/etc/apparmor.d`, its cache in `/var/cache/apparmor/f6da0254.0` and the backup
`~/.cache/agent-ee-container.orig` were deleted, and `config/apparmor/` was removed from
infra. No container was using it (the pause was on).
- `kernel.apparmor_restrict_unprivileged_userns=0`, persistent in
  `/etc/sysctl.d/60-agent-ee-userns.conf` ([shared/agent-ee](../../shared/agent-ee/60-agent-ee-userns.conf)).
  Without it, bwrap in an `apparmor=unconfined` container fails (`RTM_NEWADDR: Operation
  not permitted`). The distro's own profiles stay loaded.
- `ae-ci-exec` (85444e87) now always passes `apparmor=unconfined` and refuses to start while
  the restriction is on. Installed on proximal, talos, archon and peecee-wsl.
- Checked: `bwrap --unshare-all` inside `agent-ee:ee466-gate-b29cead1`, uid 1000,
  `apparmor=unconfined`, works.
- The ssh timeout seen at 08:11Z was one connection after an idle period: tailscale on
  proximal logged `open-conn-track: timeout opening ... :22` while the direct path moved
  from IPv6 to IPv4. It is the only such event in 48 h; talos is otherwise healthy
  (Wi-Fi -57 dBm, no packet loss, no failed units).

## 2026-10-23 — Qualified for fome-mc and qualified-runtime work (container)

Assigned by agent-521. talos now holds the qualified agent-ee image
`agent-ee:ee466-gate-b29cead1` (config `d96f8e00…`). On top of it is
`fome-runtime:d96f8e00`, which adds fome-mc's remaining apt pins, make and
uv 0.13.4. Isolated checkouts are in `~/.cache/fome-qualify/`.

- Readiness 1: kicad-route `b5774496`, extension `ec5fb733`, source
  `9cfc5d5e`, interpreter python3.12 3.12.3, all observed in-image under
  native-admit.
- Readiness 2: fome-mc `make doctor` PASS (54/54) and `make smoke` 18/18
  passed.

The host is unchanged: Python 3.14, packages and `~/git/fome-mc` as they were.
Details and the invocation: `config/fome-runtime` (deleted 2026-10-24 with the agent-ee retirement; in git history).

## 2026-10-22 — Suite drain lifted

`native-admit undrain` at about 23:5xZ. The interim policy's condition (no new
heavy jobs while the backlog drains) was met: used 0/4, load 0.2, PSI 0, zombies
0, no containers. agent-449 had pointed out the idle slot. Normal admission
still applies: budget 4, max_suites 1, `max_weight` 4, and CPU/I/O PSI gates.

## 2026-10-22 — Native admission; drained for new suites

- `native-admit` and the admitting `ae-ci-exec` are installed. The budget is 4
  module workers with at most one suite, and new containers get `--cpus 3 ×
  weight`, `--pids-limit 16384` and an init. See
  [native-admission](../../shared/agent-ee/native-admission.md).
- Drained for new suites since about 22:09Z (`native-admit drain --suites-only`),
  per agent-521's interim policy "no new heavy Talos jobs while the backlog
  drains". The backlog has cleared: zombies went from 35,587 to 4, load from 75
  to 1.1, CPU PSI from 77 to 0. Lift with `native-admit undrain` when agent-521
  or agent-449 agree.

## 2026-10-22 — Housekeeping

Owner request: "clean up talos." Live work was left alone: 7 `ae-ci-exec`
containers, each owned by a running Claude or Codex worker.

- Removed 23 agent-ee and 3 kicad-route git worktrees under
  `~/.cache/agent-worktrees/` with plain `git worktree remove`, which refuses a
  dirty tree. Each one had a finished worker (`completion.json` in the proximal
  launcher dir), a clean tree, and a HEAD already on proximal (in `main` or a
  `wt/*` ref). Branches were kept on talos. Worktrees went from 12 GB to 5.5 GB;
  root from 44 GB to 39 GB used.
- Removed stale `/tmp` scratch, about 1 GB of tmpfs: `pytest-of-halbritt` (no
  pytest running), `krt-custody-*`, `krt-lifecycle-*`, `tmp*` route demos, and
  agent leftovers `s.py` and `ee197-full.diff`.
- Kept: 22 finished `review-*` worktrees that still hold uncommitted reviewer
  files (agent-449 decides), both Docker images (`exec-4ff2…` in use,
  `exec-bbb09f2d…` built 33 minutes earlier), and the BuildKit cache.
- About 32,000 zombie `bwrap` processes remain under the running in-container
  strict suites. They clear when each suite exits. The cause, no init in the
  container, was reported to agent-521. Fixed by AGENTEE-459 (agent-ee main
  7e5bdc46): the CI image runs tini as PID 1. Hosts pick it up when their
  `ae-ci-exec` image is rebuilt from that commit or later.

## 2026-10-22 — Wired port optional, DHCP

Owner-requested ("fix the network config"). `eno1` in netplan gained
`dhcp4: true` and `optional: true`, plus a networkd drop-in
`10-netplan-eno1.network.d/50-infra-optional.conf` with `RequiredForOnline=no`.
netplan 1.2 does not emit `RequiredForOnline` for `optional`, and
`apt-helper wait-online` waits on every managed link. Applied with
`netplan generate` and `networkctl reload`. The Wi-Fi unit was unchanged, and
Wi-Fi and Tailscale stayed up. `apt-helper wait-online` went from a 30 s
timeout (rc 1) to an immediate rc 0. A future cable gets DHCP at route metric 100
and is preferred over Wi-Fi (600). Details: [network](config/network/README.md).

## 2026-10-22 — kicad-route worker lanes

Owner request (via the coordinator): run kicad-route lanes here as well as agent-ee lanes. Details: [shared/kicad-route](../../shared/kicad-route/README.md).

- `~/git/kicad-route`: public clone of halbritt/kicad-route with `receive.denyCurrentBranch updateInstead`. proximal's checkout has the remote `talos`.
- apt `python3-pip python3-numpy python3-scipy build-essential` (numpy 2.3.5, scipy 1.16.3). The user site has proximal's pins: pytest 9.1.0, shapely 2.2.0 and jsonschema 4.26.0.
- rustup with toolchain 1.99.1 (minimal profile). `kicad-route update` built router generation `9148d30a…` (`owned-3c91fe5c0120`). There is no Java, so the Freerouting backend is unavailable.
- Check at kicad-route 409d06ab: 93 focused pcbnew/router tests passed. pytest then segfaulted at teardown (exit 139), a known Python 3.14 + pcbnew issue described in the shared doc.

## 2026-10-22 — Timezone set to Pacific

Owner-requested: `timedatectl set-timezone America/Los_Angeles` (was `Etc/UTC`).
The guarded reboot timer moved from `11:00 UTC` to `04:00 America/Los_Angeles`,
so the window stays at 04:00 local across DST changes.

## 2026-10-22 — Automatic updates

Owner-requested. Unattended-upgrades now also applies the `-updates` pocket and
removes unused kernels and dependencies. needrestart never restarts the container
runtime. A guarded timer reboots at 11:00 UTC only when a reboot is required and
no package manager, container or `halbritt` process is running. Existing apt holds
on Docker and KiCad (set by the agent-ee worker provisioning) are respected; the
KiCad PPA is not an allowed origin. See [updates](config/updates/README.md).

Verified by running `unattended-upgrade -v` under the new policy, rather than
waiting for tomorrow's timer. It applied the 30 pending `-updates` packages
(systemd 259.9, netplan, udev, snapd, cloud-init and others) and removed the
unused 7.0.0-30 kernel packages. Afterwards nothing was upgradable, no reboot was
required, and ssh, docker, tailscaled and resolved were active. Wi-Fi and
Tailscale stayed up, nothing had failed, and the Docker/KiCad holds were intact.

## 2026-10-22 — agent-ee-container profile: nested Bubblewrap

Coordinator task: make agent-ee native tests on talos behave as on the other
worker hosts. `tests.test_add_planes` failed 2 tests on agent-ee main 1da27635
because a nested bwrap in the CI container could not set up its namespace.

- Root cause: the `flags=(unconfined)` profile does not apply its exec rules,
  so `/usr/bin/bwrap` in the container attached to Ubuntu 26.04's host `bwrap`
  profile (`bwrap-userns-restrict`); its children run as
  `bwrap//&unpriv_bwrap`, which denies all capabilities (audit:
  `profile="unpriv_bwrap" comm="bwrap" capname="sys_admin"`), so the second
  bwrap level failed.
- Fix: `/etc/apparmor.d/agent-ee-container` is now an enforce-mode profile with
  `allow all,` and `attach_disconnected,mediate_deleted` (copy in
  `config/apparmor` (deleted 2026-10-23, owner)); exec inherits, so every bwrap
  level stays `agent-ee-container`. No host profile, `local/` override or sysctl
  changed. Old file at `~/.cache/agent-ee-container.orig` on talos.
- Verified with `ae-ci-exec`: `tests.test_add_planes` 15 OK (was 2 failures);
  native subset results in README.md.

## 2026-10-22 — agent-ee fleet worker host

Owner 2026-10-22, "delegate an agent to setup talos as a build host" (via the
coordinator). Set up to match peecee-wsl, archon and agent-ee-gate-c4; details
in README.md "Fleet worker host".

- Packages: docker.io 29.1.3 + docker-buildx 0.30.1 (held, enabled at boot,
  `halbritt` in `docker`), git, rsync, jq, zstd, apparmor-utils; KiCad
  10.0.7~ubuntu26.04.1 (held) from the Launchpad snapshot 20261015T000000Z
  with suite `resolute`; stock 26.04 ngspice 45.2, bubblewrap 0.11.1,
  poppler 26.01. The Dockerfile's `noble` snapshot cannot be installed on 26.04;
  tests rely on the CI image.
- Toolchain: node v24.22.0, npm 11.19.1, claude 2.1.307, codex 0.163.0 (full
  standalone tree from peecee-wsl), uv 0.13.4, git-wt/git-land wrappers.
- AppArmor profile `agent-ee-container` installed in `/etc/apparmor.d` and
  loaded. `ae-ci-exec` (`0e8cb9d2…015290`) built `agent-ee:exec-4ff2f011477682a7`
  in 430 s; `tests.test_tree_hygiene` 6 tests OK from a git-wt worktree.
- Repos: `~/git/agent-ee` pushed from proximal (new proximal remote `talos`),
  kicad-route pin 5f1c072, fome-mc 8c42f2ee, kicad-happy 06840467;
  `~/.cache/agent-worktrees/agent-ee/`.
- Credentials: added to `REMOTE_HOSTS` of claude-oauth-refresh and
  codex-auth-mirror; first push mirrored all five profiles (access tokens only).
  claude, claude-harm and codex-3 answered live probes; codex and codex-harm
  authenticated but are at their usage limit until 2026-10-27.
- Launcher: added to `HOSTS` and `REMOTE_ACCOUNTS` (all five accounts); test
  parallelism cap 3. Smoke worker via launch.py passed (exit 0, 13 s, sync_down
  and branch fetch OK) and was cleaned up.
- Added `config/apt/` (the KiCad snapshot sources file), which also supplies
  the `paths.config` directory machine.yaml names.

## 2026-10-22 — Initial record

Fresh Ubuntu Server 26.04.1 LTS install on an Intel NUC10i7FNH, recorded from a
read-only survey. No changes were made on the host.
