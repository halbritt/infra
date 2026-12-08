# Host changelog

## 2026-12-08 — Retire the codex-3 subscription

Removed the mirrored third Codex login and its active home. Its session history
is under `~/.local/state/retired-profiles/codex-3/`. Verified the default and
Harm credential files remained present. Updated the installed host monitor and
fast-forwarded the skill installer to `bebb723` to prevent profile recreation.

## 2026-12-01 — Restore LAN SSH access from Proximal

Archon's Wi-Fi lease moved from `192.168.1.179` to `192.168.1.222`.
Changed Proximal's `archon-lan` alias to resolve `archon.local` and verified
an SSH connection to the new address with the existing Archon host key.

## 2026-11-30 — Shared mechanical CAD tools

Installed and verified build123d 0.13.0, CadQuery 2.8.0 and SolidCraft 0.52.0. The user timer checks SolidCraft stable releases daily.

## 2026-11-27 — install Dropbox sync

At the owner's request, installed the official Linux x86-64 client 280.4.5053
and Dropbox CLI under `halbritt`. Verified the archive's Dropbox signature
and enabled the [Dropbox user service](../../roles/dropbox/README.md).
The running client returned a device-link prompt on first start.

## 2026-11-24 — Codex launcher: Go `cairn-codex-launch` replaces the Python shim (CAIRN-805)

- Coordinator agent-2481, 21:21 PST, on the owner's instruction to port the shim. Built from cairn c5b752d2 (`vcs.modified=false`), sha256 ef3ffdfa…, installed at `~/.local/share/cairn/executables/ef3ffdfaec9652b5dbdcbe9078bf46f0c492d75fc2caf8c1216c40a8b947f0a9/cairn-codex-launch` (mode 0500).
- `~/.local/bin/codex` is now `exec …/cairn-codex-launch --codex ~/.local/share/cairn/codex-native -- "$@"`. Same behaviour as the shim: an interactive start runs a private `codex app-server --listen unix://$XDG_RUNTIME_DIR/queue-PID.sock` and the TUI as `codex --remote …`; other subcommands exec codex unchanged. No python3 in the launch path. Codex is still 0.163.0.
- Verified with a fresh `codex --yolo` in tmux (no Herdr): registered as agent-2673; a request sent while it was idle woke it with no terminal input, and finish-reply committed completion and reply. Closing the terminal stopped the app-server and removed the socket.
- Inverse: `cp -p ~/.local/bin/codex.cairn-shim-20261124 ~/.local/bin/codex` restores the Python shim (its launcher file is still on disk).

## 2026-11-24 — Codex launcher: Python shim restored (w27 reverted)

- Coordinator agent-2481, about 20:11 PST. The native-exec wrapper from the entry below was kept for 13 minutes and then reverted, because it removed idle wake: the codex-archon watcher wakes an idle Codex only through the queue endpoint that the shim's private app-server provides.
- `~/.local/bin/codex` is again the original shim (sha256 da375a4a…), restored from `~/.local/bin/codex.cairn-shim-20261124`. The native wrapper is kept as `~/.local/bin/codex.native-exec-20261124`. `codex --version` is codex-cli 0.163.0.
- Consequence: archon Codex starts still run `launch-codex-coordination.py` under python3. Removing it needs a Go queue-route launcher or a Herdr idle-wake route for Codex in the watcher first (CAIRN-805).

## 2026-11-24 — Codex launcher: Python shim replaced by a native exec (w27)

- CAIRN-301 w27-archon-shim (operator agent-2485, coordinator agent-2481), following cairn f19edc9f (the installer no longer writes the shim), with deploy steps from Cairn record 96d5260c v1.
- Census: no running session had been launched through the shim (`pgrep launch-codex-coordination`, no `queue-*.sock`).
- `~/.local/bin/codex` was backed up to `~/.local/bin/codex.cairn-shim-20261124` (sha256 da375a4a…). At 19:58:33 PST it was replaced atomically with `#!/bin/sh` / `exec /home/halbritt/.local/share/cairn/codex-native "$@"` (mode 0700). `codex --version` is still codex-cli 0.163.0. `coordination/launch-codex-coordination.py` stays on disk.
- Fresh interactive Codex (`codex --yolo`, started in a Herdr pane):
  - The process is the mise codex, with no python3 launcher and no `--remote unix://…/queue-*.sock`.
  - It registered as agent-2603 on archon in `cairn agents list`.
  - A request sent while it was idle (20:00:47) was **not** woken: presence logged "no automatic wake … no native Codex queue endpoint (explicit Unix listener) for this process". The codex-archon watcher still wakes Codex only through the queue route the shim provided.
  - The request arrived at the next turn boundary, and the session committed finish-reply (completion and reply).
  - `codex exec` still runs, with all hooks Completed.
- Net effect: new archon Codex sessions get Cairn work at turn boundaries only. Idle wake without terminal input is gone until the watcher gains a Herdr idle-wake route for Codex here.
- Herdr was not running on archon. For the test I started it as a transient unit (`w27-herdr`), which restored a saved workspace and resumed an old idle Codex conversation (`codex resume 01a0e3da…`, "Clone skillpack and push skills"). I closed that pane within about a minute. The test pane and the server were stopped afterwards, so no Codex or Herdr process is left running.
- Reverse: `mv ~/.local/bin/codex.cairn-shim-20261124 ~/.local/bin/codex` (restores the exact shim; new sessions take the queue route again). This resets the archon Codex lane's R-08 window.

## 2026-11-24 — Cairn removals: R-07 staging, old rollouts, Python presence (w25)

- CAIRN-301 w25-removals (operator agent-2485). Manifest before the first delete: proximal `~/.local/share/agent-evidence/w25/manifest-archon.tsv`; each path rescanned by `refscan` immediately before deletion by exact path.
- Deleted (1076.4 MB), 18:37:45–18:38:08 PST: `~/.local/share/cairn/r07-stage1-*` (five directories by exact name, 723.5 MB), `go-rollout-f7bec707` (211.1 MB), `go-rollout-d809e8f3` (140.3 MB), `deployments/cairn-423-29594e5a` and `cairn-424-a6dfabb3` (Python presence, 1.4 MB). `deployments/multi-machine-b46a0e1`, `releases/` and `executables/d43ca49b…` are unchanged (not in scope).
- `cairn-presence.service.d/90-cairn423-runtime.conf` removed first, then `daemon-reload` (18:37:54); effective ExecStart, Environment and MainPID 2136061 unchanged, no restart. Copy and inverse: `go-rollout-ae498426/backups/w25/`.
- `go-rollout-ae498426/revert.sh` (the /1 inverse back to f7bec707) now exits with a RETIRED message; original kept as `revert.sh.pre-w25`.
- Health after: cairn-presence and cairn-relay active; a fresh `codex exec` (`~/.codex`, ae498426 codex-archon launchers): SessionStart, UserPromptSubmit, PostToolUse, Stop Completed and a request round trip handled. The Python `codex` wrapper is unchanged. Last archon change 18:38:08 PST.

## 2026-11-24 — Codex `~/.codex-harm` MCP facade pin to `08f04281` (w24)

- CAIRN-301 w24 (operator agent-2485). w23 missed this second Codex home. `~/.codex-harm/config.toml` `[mcp_servers.cairn].command` moved from `executables/d43ca49b…` to `executables/68c1c5ba…` at 16:36:12 PST; arguments and `enabled_tools` unchanged. Backup `go-rollout-ae498426/backups/w23/codex-harm-archon-config.toml`; reverse `go-rollout-ae498426/revert-w24.sh`. A fresh `CODEX_HOME=~/.codex-harm codex exec` listed the 8 allowed tools, search READY (discovery ready), pull ae99e5c7 v6; `codex mcp list` shows 68c1c5ba. d43ca49b is now named only by the w23/w24 inverses.
- Still on be9e35d6: `~/.local/bin/cairn` and `cairn-relay` (w21 deployed the CLI to proximal only).

## 2026-11-24 — Cairn MCP facade (`cairn mcp`) to `08f04281`

- CAIRN-301 w23 (operator agent-2485). Codex `~/.codex/config.toml` `[mcp_servers.cairn].command` moved from `executables/d43ca49b…` (`a3da80e9`) to `executables/68c1c5ba…` (`08f04281`, copied from proximal; sha256 checked). Arguments and `enabled_tools` unchanged; d43ca49b kept. No Claude, Hermes or project-layer registration on archon.
- Tool list with archon's arguments (no `--messaging`): 10 tools both, none added, removed or changed.
- Verified: fresh `codex exec` ran the facade from 68c1c5ba; `cairn_search` READY, `cairn_pull` ae99e5c7 v6. `cairn_client_info` is not in this host's existing allowlist. No running session remains on d43ca49b. Changed 13:35:56 PST.
- Reverse: `go-rollout-ae498426/revert-w23.sh`.

## 2026-11-24 — Cairn compact inbox enabled on codex-archon (`/3`)

- Owner decision 2026-11-23 22:15 PST, CAIRN-301 w20 (operator agent-2485). Restaged codex-archon from `/2` with only `compact_inbox_version: 1` added to its coordination config: generation `ac15151a`, 2 coordination commands replaced in `~/.codex/hooks.json` (recovery record `.cairn-native-7c14c92e…`), Codex trust repeated (6/6).
- `cairn-presence.service` drop-in now uses `go-rollout-ae498426/watcher-bindings-v3`; restarted 2026-11-24 02:02:07 PST on `cairn-lifecycle` `881ab664…`. cairn-relay unchanged.
- Verified: fresh `codex exec` received a self-addressed notice in compact form (handle `9683c94c…`) and ran `inbox compact read` and `settle … handled` (`ok`, `attempts 1`). Evidence: `go-rollout-ae498426/backups/w20-codex-archon.log`.
- Reverse: `go-rollout-ae498426/revert-v3.sh`.

## 2026-11-23 — Cairn Codex hooks restaged as Go-only `/2` (`ae498426`)

- Owner-approved (2026-11-23) second step of the redeploy, CAIRN-301 w15 (operator agent-2485, coordinator agent-2481): restage as Go-only `/2` (`receipt_schema cairn.lifecycle-compatibility/2`: no snapshot, no `.py` member, empty retained launchers) from the same build (`ae498426`; `cairn-lifecycle` `881ab664…`, `cairn-stage-lifecycle` `8577155c…`), in the same root `~/.local/share/cairn/go-rollout-ae498426/` (helpers `plans/*2.py`). The `ae498426` /1 generations stay as the rollback; `revert-v2.sh` reverses the /2 publications from their recovery records.
- /2 generation codex-archon `24c0d7e1` (no `.py` member); 6 Go rows published to `~/.codex/hooks.json` (recovery record `.cairn-native-3ad3047c…`); Codex trust repeated (6/6).
- `cairn-presence.service` drop-in now uses `go-rollout-ae498426/watcher-bindings-v2` (unbound, same bytes as before), restarted 09:28:17; journal clean over two watch passes.
- Verified: fresh `codex exec` completed all hooks; a self-addressed notice produced a context whose `acknowledgement[0]` is the `/2` launcher `88daffcb…` (exec `bin/881ab664…`), handled. No process held a snapshot directory open.
- Reverse: `go-rollout-ae498426/revert-v2.sh`, repeat Codex trust, restore `backups/zz-c301-go-presence.conf.v1`.

## 2026-11-23 — Cairn client and Codex hooks to `ae498426`

- Owner-approved redeploy (CAIRN-301 w9, operator proximal agent-2485). Rollout root `~/.local/share/cairn/go-rollout-ae498426/` with `dist/` copied from proximal: `cairn` `be9e35d6a1b50f9b…`, `cairn-lifecycle` `881ab664548ad4c1…`, `cairn-stage-lifecycle` `8577155c0fd6e679…`, installed in `~/.local/bin`.
- Staged /1 `codex-archon` generation `b373629a`; hook selection with 6 Go coordination rows published to `~/.codex/hooks.json` with `publish-settings` (recovery record `.cairn-native-70daa73d…`); other rows unchanged. Codex trust repeated (6/6).
- `cairn-presence.service` drop-in now uses `go-rollout-ae498426/watcher-bindings`; presence and `cairn-relay.service` restarted 08:53:33 PST, both active on the new binaries.
- Codex login works again (`Logged in using ChatGPT`). A fresh `codex exec` completed SessionStart, UserPromptSubmit, PostToolUse and Stop; a self-addressed notice produced a context whose `acknowledgement[0]` is the Go launcher `launch/32c94628…` in the new root.
- Reverse: `go-rollout-ae498426/revert.sh`, then repeat Codex trust. Keep `go-rollout-f7bec707/` and `go-rollout-d809e8f3/`.

## 2026-11-22 — Windows peecee SSH shell access

The owner approved normal shell access for the existing Windows peecee key (Ed25519 fingerprint `SHA256:qfaOrUQoQNDerf26zlAYKPou0E9EQq7NkBhmQAijo2c`). Replaced its tunnel-only forced command with `restrict,port-forwarding,pty` for `halbritt`. Verified interactive terminal allocation and account identity over public-key SSH from peecee. For rollback, restore `restrict,port-forwarding,command="/usr/bin/false"` on this key.

## 2026-11-21 — Cairn client and Codex hooks to `f7bec707`

- Owner asked (proximal agent-2440) to finish the hook republication on every host. Proximal's API has been `f7bec707` (schema 094) since 2026-11-20.
- New rollout root `~/.local/share/cairn/go-rollout-f7bec707/` (`dist/` copied from proximal, `repo/` = `git archive f7bec707 integrations scripts`, `rollout_host.py` = the `d809e8f3` driver plus backups of both lifecycle binaries and the presence drop-in).
- Installed `~/.local/bin/cairn` (sha256 `7956c3b34cba3b33...`), `cairn-lifecycle` (`eb594babd9ac9987...`) and `cairn-stage-lifecycle` (`53a815e166679958...`).
- `~/.codex/hooks.json`: Cairn rows now point at the `codex-archon` cohort under the new root (hook selection `099ed09f-8eec-4752-a379-3246cbf31e9a`); other rows unchanged. The six new definitions were trusted through `codex app-server` (`codex_trust.py`); `config.toml` before the change is `backups/codex-config.toml`.
- `cairn-presence.service` drop-in now uses `go-rollout-f7bec707/watcher-bindings`; presence and `cairn-relay.service` restarted 11:38 PST, both active.
- Not tested live: `codex exec` over SSH fails before any turn with an expired Codex login (`Invalid 'refresh_token': empty string`), which predates this change.
- Reverse: `~/.local/share/cairn/go-rollout-f7bec707/revert.sh`; Codex trust must then be repeated. Keep `go-rollout-d809e8f3/`.

## 2026-11-18 — deploy Cairn Go runtime, presence watcher, and Codex hooks

- Fast-forwarded `~/git/cairn` to `d809e8f3c0f8c31dfd33259427cfbd74f1ab0599` (CAIRN-301) and installed VCS-stamped `~/.local/bin/cairn` (`83f63c06…`), `cairn-lifecycle` (`ca7766bb…`), and `cairn-stage-lifecycle` (`6737cf70…`).
- Switched `cairn-presence.service` via `zz-c301-go-presence.conf` to `~/.local/bin/cairn-lifecycle coordination watch --config-dir ~/.local/share/cairn/go-rollout-d809e8f3/watcher-bindings`, restarted `cairn-relay.service` onto the `d809e8f3` binary, and switched `codex-archon` Cairn hook rows in `~/.codex/hooks.json` (preserving `herdr-agent-state.sh`) to staged Go `/3` launchers. Removed leftover `.incoming-876774b1-*` staging files.
- Verified `cairn agent version` (`client` and `server` both `d809e8f3`) and both user services `active (running)` with `NRestarts=0`. One-command rollback: `~/.local/share/cairn/go-rollout-d809e8f3/revert.sh`.

## 2026-11-17 — deploy shared development skills and tools

Owner requested the completed skillpack design on Archon. Fast-forwarded clean
skillpack to `4cc79a212cfcb2a8f87c47c0a3c568f82c3617ea` and infra to
`d72cbb702019e9aae4ac6a7f1f005030f6474bcd`; cloned canonical Cairn at
`9127ee7dca3e12f19de1a6817d0c0cb86d1e26bf`. Preserved the existing `git-land`
and `git-wt` wrappers and archived their old standalone helper before installing
the matching canonical bytes at `~/.local/lib/git-trunk-tools/git_trunk_tools.py`.

Installed all 71 skills and the evidence/checkpoint commands. Nine deployment
checks passed, including 426 skill symlinks and 213 byte-matching copies. All
three installed Python command sources match the canonical bytes. Missing
optional vendoring source checkouts produce validation warnings; installed skills
validate with zero failures. Selected results and the old helper are retained at
`~/.cache/skillpack-development-1916/remote-archon/`; selected manifests and logs
are also on proximal. Seven installed runtime controls pass: evidence
inspection/current/stale, checkpoint current/stale, and actual local Git landing
with current/stale advisory evidence. Disposable repositories were removed; all
source checkouts were clean. Native Cairn history was not exercised. No desktop,
service or authentication changes. Maintenance and installed paths:
[development-tools](config/development-tools/README.md).

## 2026-11-16 — display wedged after monitor input switches; desktop session restarted

The owner switched the LG 32U990A's inputs away from archon and back (01:03, 08:34,
08:44). After that, Hyprland 0.56.2 could not light either output. Every atomic
modeset failed with `Invalid argument`: DP-1 (the 32U990A, over Thunderbolt, 6144x3456)
at every mode down to 640x480, and HDMI-A-1 at 3840x2160. The kernel logged no
i915 error. Input still reached Hyprland, but no frame was drawn and the cursor
was invisible. These did not help: DPMS on, a config reload, runtime monitor rules,
`force_renderer_reload`, unplugging and replugging Thunderbolt, and forcing the DP-1
connector off (`/sys/class/drm/card1-DP-1/status`; restored with `detect`).

With the owner's approval, the idle Claude session `4fac0902` was stopped (SIGTERM),
and Hyprland was exited. SDDM did not autologin again (no `Relogin`). The owner
logged in on tty2. The new session drives DP-1 at 6144x3456 and HDMI-A-1 at
3840x2160. No reboot was needed.
imessage-vm kept running through all of this (up since 2026-10-20, 0 restarts).
missive's last successful poll was at 09:13. Docker has no containers.

## 2026-11-09 — retire imessage-mcp

Owner approved retiring imessage-mcp: missive on proximal replaced it, and since
the morning restart every message tool failed with `UNSUPPORTED_SCHEMA`. Removed in
the guest: the LaunchAgent, `/opt/imessage-mcp` (Node.js and the app), its token
and log, the tunnel key line in `authorized_keys`, and node's Full Disk Access entry
(through the console; BlueBubbles keeps its own). Removed on archon:
`imessage-vm-mcp-tunnel.service`, Tailscale Serve `:8765`, the Claude Code `imessage`
registration and helper scripts, the token copies (also on proximal), and the
shredded `identity/imessage-mcp-token` and `identity/tunnel_ed25519`. The guest
bootstrap and `install.sh` now remove the leftovers instead of installing them.
Verified afterwards: `:8765` closed, the BlueBubbles gateway healthy, Messages and
BlueBubbles running, missive polling. Rollback: the runbook's
[Retired: imessage-mcp](config/imessage-vm/README.md#retired-imessage-mcp).

## 2026-11-09 — read-only BlueBubbles gateway for missive

Owner requested a read-only path so proximal never holds the send-capable
BlueBubbles password. Added `imessage-vm-bb-readonly.service` (DynamicUser,
LoadCredential) running `bin/bb-readonly-proxy` on `127.0.0.1:18766`, published
tailnet-only as `https://archon.tail0ecc2e.ts.net:8766` with `tailscale serve`.
It accepts only fixed read operations (messages by ROWID/edit/retraction
cursor, chats, contacts, attachment metadata and download, server info and totals)
behind its own token `identity/bb-readonly-token`. It builds every upstream query
itself, so clients cannot send raw `where` SQL. Verified: 401 without a token, 404 for
`/api/v1/message/text`, 405 for other methods, and a rejected body no longer
corrupts the next keep-alive request. Also restarted imessage-mcp after it
reported `DATABASE_CHANGED`; it then refused every message call with
`UNSUPPORTED_SCHEMA` (a message in several chats without `chat_lookup`), which is
still open. Rollback: `sudo tailscale serve --https=8766 off; sudo systemctl
disable --now imessage-vm-bb-readonly; sudo rm
/etc/systemd/system/imessage-vm-bb-readonly.service
/var/lib/imessage-vm/identity/bb-readonly-token`.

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

Owner-requested CLI installation: `sudo pacman -S --needed ugrep` installed
Arch's `7.8.5-1` package from extra. Verified `/usr/bin/ugrep`, its version, and
an exact-line stdin search with line numbers.

## 2026-10-24 — agent-ee material removed (owner: "you clean up archon")

The owner replaced the agent-ee campaign with a single agent; archon is no longer an
agent-ee host. Only the owner's own `claude` session was running, and it was left alone.
Nothing was restarted; Hyprland and the session were untouched.
- **Archive first:** everything went to proximal
  `~/.local/share/infra/archon-agent-ee-archive-20261024/` (2.2 GB; 297 files verified by
  checksum on both ends, plus `burndown-archon-only.tgz`). It holds git bundles of
  `agent-ee`, `fome-mc`, `kicad-route` and `kicad-happy`, with every branch and worktree
  HEAD. That includes 98 agent-ee, 30 kicad-route, 2 fome-mc and 4 kicad-happy commits
  that existed only locally. It also holds the patches and untracked files of 73 dirty
  worktrees, 61,839 burndown files not on proximal, and the small `/tmp/agent-ee-*` dirs.
- **Removed:**
  - `~/git/agent-ee` and all agent worktrees (about 44 GB)
  - the agent branches in `fome-mc`, `kicad-route` and `kicad-happy`, whose main
    checkouts are kept, clean (kicad-happy stays detached at v2.3.1)
  - `/tmp/agent-ee-*` (19 GB) and `~/.cache/ae-ci-exec`
  - `native-admit`, `ae-ci-exec` and `~/.config/native-admission`
  - every `agent-ee*` Docker image and the build cache (about 45 GB)
- **Kept:** `agent-board`, `skillpack`, and `ubuntu:24.04`.

## 2026-10-22 — kicad-route worker lanes

Owner request (via the coordinator): run kicad-route lanes here as well as agent-ee lanes. Details: [shared/kicad-route](../../shared/kicad-route/README.md).

- `~/git/kicad-route`: public clone of halbritt/kicad-route with `receive.denyCurrentBranch updateInstead`. proximal's checkout has the remote `archon`.
- pip 26.2.1 was bootstrapped into the user site from the interpreter's bundled wheel. The user site also has numpy 2.5.4, scipy 1.18.1, pillow 13.0.0 and proximal's pins: pytest 9.1.0, shapely 2.2.0 and jsonschema 4.26.0. pacman was not changed.
- `/usr/local/bin/uv` is a symlink to mise's `uv/latest` binary. The mise shim fails under kicad-route's contained `HOME`. `~/.bashrc` now sources `~/.cargo/env` for non-interactive shells too.
- `kicad-route update` built router generation `42ddddaf…` (`owned-3c91fe5c0120`). There is no Java, so the Freerouting backend is unavailable.
- Check at kicad-route 409d06ab: 93 focused pcbnew/router tests passed. pytest then segfaulted at teardown (exit 139), a known Python 3.14 + pcbnew issue.

## 2026-10-21 — agent-ee tests run in the CI image (`ae-ci-exec`); uv 0.13.4, claude 2.1.307

Owner-requested. Natively (Python 3.14.8, poppler 26.08, ngspice 47), main fails
test_fab_package DeclaredFabCampaignTests, test_fab_stage and the Python 3.14
recursion subcases of test_electrical_locality. All three pass in the image
(Python 3.12.3, poppler 24.02, ngspice 42).

- Installed `~/.local/bin/ae-ci-exec` (sha256
  `a824b664ec9907fbb5abef7ee17e3d4a93b6cac6d96488b6a2c9c5c300a877b5`, identical on
  proximal, peecee-wsl and archon). Canonical source and documentation:
  [`shared/agent-ee/`](../../shared/agent-ee/README.md). It runs agent-ee
  commands in the pinned CI image built from the worktree's own Dockerfile, with
  the release gate's sandbox options, fome-mc and J1 inputs, and kicad-route pin.
  agent-ee tests on every host should go through it rather than through the
  distro toolchain.
- Image `agent-ee:exec-2657c88d90d4f0a9` (agent-ee main de12cca).
  State lives in `~/.cache/ae-ci-exec/`: the fome-mc clone at 1289f314, the J1
  drawing, a caller-owned kicad-route copy, build logs and parity results.
- Parity on a clean `git archive de12cca`, run with `strict_suite.py --jobs 3`:
  all 10 modules pass with 295 tests and 0 skips, the same result as on the
  other two hosts. The modules are the 7 peecee-wsl drift modules, test_fab_package,
  test_fab_stage and test_electrical_locality. Doctor output is byte-identical
  across hosts.
- Image build: 262 s cold (pulled the pinned ubuntu:24.04 and rust:1.99.1 bases).
  Batch A 133 s, batch B 103 s. AppArmor is disabled, so the profile is `unconfined`.
  halbritt was already in `docker`, so no sudo was used.
- Host tools: `mise upgrade uv claude`: uv 0.12.19 → 0.13.4, claude 2.1.306 → 2.1.307.
  codex is 0.163.0 (mise). git-wt/git-land launch `~/.local/lib/git-trunk-tools/git_trunk_tools.py`
  (no cairn checkout here). That file has the same sha256 (7d6accc6…) as cairn's
  `scripts/git_trunk_tools.py` on proximal and peecee-wsl. Only the launcher path
  differs, so the copy must be refreshed by hand when cairn changes it.

## 2026-10-21 — KiCad 10.0.7 with the stock 3D model library

KiCad was installed at 01:00 PDT with `pacman -S --needed kicad kicad-library
kicad-library-3d ngspice` (pacman.log). This entry records it after the fact.
Packages: `kicad 10.0.7-2`, `kicad-library 10.0.7-1`, `kicad-library-3d 10.0.7-1`
(Arch extra, explicitly installed). The 3D library is the same upstream release
(10.0.7) as proximal's and peecee-wsl's `kicad-packages3d`.

- Path `/usr/share/kicad/3dmodels`: 7252 `.step`, 3.14 GiB. `pacman -Qkk`
  reports 0 altered files.
- Verified 2026-10-21 for agent-ee's placement renders. With an empty
  `KICAD_CONFIG_HOME`, `kicad-cli pcb render` of the pod candidate shows
  component bodies (J3 microSD on the bottom). All 27 unique stock files that the
  pod board's 281 `${KICAD10_3DMODEL_DIR}` references cite are present. No
  install was needed. See the [proximal entry](../proximal/CHANGELOG.md).

## 2026-10-21 — Claude and Codex logins are mirrors of proximal

`~/.claude*/.credentials.json` and `~/.codex*/auth.json` here are now written by
proximal's `claude-oauth-refresh` and `codex-auth-mirror` timers every 15
minutes. They hold access tokens only (Claude refresh fields removed, Codex
`refresh_token` blanked), so this host can never rotate, or invalidate, the
owner's logins. Do not run `claude auth login` or `codex login` here: the next
push overwrites it. `~/.gemini/oauth_creds.json` remains a plain copy, which is
safe because Google refresh tokens do not rotate. See
[proximal codex-auth-mirror](../proximal/config/codex-auth-mirror/README.md).

## imessage-vm and TPM root unlock — 2026-10-19

Owner-requested always-on iMessage host. Installed QEMU 11.1.1 (exact
archived versions, no system upgrade), a dedicated `imsgvm` user and btrfs
subvolume `/var/lib/imessage-vm`, and the enabled units `imessage-vm.service`
and `imessage-vm-mcp-tunnel.service`. Guest: macOS 15.8.1 with OpenCore 1.0.8,
VMHide, BlueBubbles 1.9.9 and imessage-mcp 3.2.0. Tailscale Serve (tailnet
only): `:8443` → BlueBubbles, `:8765` → MCP. The runtime kvm `ignore_msrs=1`
is set by the unit. Added peecee's forwarding-only key to `authorized_keys`
(backup `.bak-20261019`). The owner signed in to the Apple Account; native
iMessage, the BlueBubbles Windows client and the read-only MCP were verified,
including after controlled VM restarts. See
[imessage-vm](config/imessage-vm/README.md).

Incident: VNC key tracing while debugging console input logged the owner's
typed Apple credentials to the system journal. The journal file covering
Oct 17 19:30 to Oct 19 14:55 was deleted, and the owner was advised to change
the Apple Account password. Never enable input tracing.

TPM2 unlock prepared and enrolled (PCR 7, passphrase kept); first reboot
pending with the owner present. See [tpm-unlock](config/tpm-unlock/README.md).

## Herdr 0.9.3 and daily maintenance coverage — 2026-09-30

Added owner-authorized Herdr-only maintenance from proximal through a fixed
root-owned helper. Native stable update replaced the existing 0.9.0 binary with
0.9.3; its SHA-256 matches proximal's verified binary. Existing server and client
process start times and executable inodes were preserved. The live server remains
0.9.0 with compatible endpoint/private protocol; no handoff or desktop restart.

Pacman still records the original 0.8.2-1 installation; this mismatch existed
before the update and is now documented. Daily checks use binary and server
versions, not that stale package version. Root-only before/after receipts,
updater log, lock and old binary are under `/var/lib/update-bot-herdr/`.
See [update procedure](config/updates/README.md) for deployment and rollback.

## Agent accounts and shared skills — 2026-09-29

Replicated the owner's default and harm Codex/Claude accounts, added named harm
launchers, configured OpenCode with the existing Z.ai/OpenRouter accounts, and
set Hermes to DeepSeek 4.1 Flash via OpenRouter. Updated skillpack and verified
all 52 curated skills across the requested harnesses, including Hermes through
its external directory support. All six live inference probes passed. Jevgrep
also has verified direct TypeSafe access. Credentials and rollback snapshots
remain outside Git. See [agent configuration](config/agents/README.md).

## Herdr board publisher disabled — 2026-09-27

The agent board showed "herdr@archon not reporting since 04:25". Herdr
publishing had been retired on 2026-09-25, but the user unit
`herdr-publish.service`, which runs
`~/git/agent-board/publisher/herdr_publish.py --url http://proximal.attlocal.net:8787`,
was still enabled. Its reports began failing at 04:25 because
`proximal.attlocal.net` stopped resolving (`Name or service not known`). The
unit was disabled and stopped. At the owner's request, the leftovers were
then removed: the unit file and archon's copy of the board write token
(`~/.config/agent-board/token`, whose SHA-256 matched proximal's copy, so
nothing was lost). The publisher script was already absent from archon's
agent-board checkout at `8483060`. Afterwards, nothing on archon referenced
`proximal.attlocal.net`, and no publisher process ran. The `herdr` app itself
is untouched.

## Terminal font size 9 → 11 — 2026-09-26

The owner requested a font 2 points larger. Changed `font=` in
`~/.config/foot/foot.ini` from `size=9` to `size=11`. Backup:
`foot.ini.bak-20260926`. `foot --check-config` passed. See
[config/terminal](config/terminal/README.md).

## System update — 2026-09-26

The owner requested an update. Omarchy went from `4.0.3-1` to `4.0.4-1`. The
update covered all 5 repo packages (including aether, mise-bin, and voxtype-bin)
and three mise tools (claude, codex, gh). A migration installed the
`linux-omarchy` kernel `7.2.5-3` and rebuilt the UKIs. The update left `checkupdates` and `yay -Qua`
empty. **Reboot pending** (`~/.local/state/omarchy/reboot-required`); still
running `7.2.3-arch1-3`. See [config/updates](config/updates/README.md).

## Initial record — 2026-09-26

Added host partition from a live SSH probe.
