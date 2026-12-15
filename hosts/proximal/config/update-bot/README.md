# Daily software and OS maintenance — proximal

The owner clarified on 2026-09-27 that this job must **perform updates**, including
Hermes, llama.cpp, coding harnesses and the underlying OS (wigolo was retired on
2026-11-11). The installed
`maintenance-v2` policy supersedes the initial discovery-only deployment. Routine
updates in that scope are standing-authorized; specific unsafe transitions are
held without stopping unrelated updates.

## Scope and ownership

| Target | Approved behavior |
| --- | --- |
| Hermes | Preserve carried commits and native integrations; use supported updates, preserving active sessions. Maintenance runs from an independent frozen runtime. |
| SolidCraft | Check upstream stable releases, run the shared user-level updater when a new release appears and verify the selected bundle offline. |
| llama.cpp | Invoke the existing canonical updater under its native lock when warranted; its existing timer stays authoritative. Install binaries without restarting inference. |
| Codex, Claude Code, OpenCode, Agy | Update existing installations on their current stable channels, with native methods. Preserve wrappers, configuration and live session resources. Gemini CLI is covered only if installed. |
| Herdr (proximal and Archon) | Maintain stable binaries, inspect installed and running versions separately, retain live sessions. Archon uses a fixed remote helper; no broad SSH access for the agent. |
| OS packages | Install routine Ubuntu and the reviewed vendor channels in `os_update.py`, including all PGDG PostgreSQL packages. Preserve config files; no removals, release upgrade or reboot. |

The OS helper also checks simulated dependencies. On 2026-11-03 the owner
authorized clearing the 18-package vendor backlog and its blanket origin
restriction. Reviewed vendor rules are in `os_update.py`; PGDG PostgreSQL
packages have no limit (2026-11-15); other database engines, Kubernetes, Docker engine/containerd and
NVIDIA/CUDA transitions remain separately reviewed. It temporarily installs a policy-rc.d restart hold (only when no
policy already exists), uses needrestart list mode, checks dpkg and observed
package versions afterward, and reports deferred packages, service activation requirements and reboot requirements.
Existing apt timers/native locks remain in force. It never changes apt sources.

A busy process is not automatically a blocker for a supported versioned/atomic
install. If an update would replace lazy-loaded runtime files or interrupt work,
defer that target. Dirty/diverged source is preserved; no stash/reset of owner work.
The bot cannot expand this scope, change its schedule, or approve its own proposals.

## Runtime and execution boundary

Daily at **06:30 America/Los_Angeles**, with up to ten minutes jitter and persistent
catch-up. Hermes/OpenRouter `deepseek/deepseek-v4.1-flash`, no model fallback.
The launcher and non-model Slack sender use a root-owned snapshot of Hermes source
and its venv under `/opt/update-bot/`, with editable import paths relocated and
verified. Updating the user installation does not update the active maintenance
runtime. Refresh that snapshot only through an authorized installation, with the
maintenance unit idle. `/etc/update-bot/runtime.json` records the frozen revision.

The host is read-only except the approved user installation/source/cache paths and
private run state. No sudo, arbitrary root shell, user-manager socket or Docker
socket. One polkit rule permits only **starting update-bot-os.service**, whose root
entrypoint accepts no caller commands. Configuration, permissions and the frozen
runtime are root-owned and read-only to the agent. This remains the trusted-host
model: the policy controls semantic scope within writable prefixes and network
APIs; it is not hostile-agent isolation.

All mutations use `operation.py` with native argv, before-state, recovery limits
and verification argv. It durably records intent in Cairn before execution, runs
native commands in an independent process group, and records completion and checks.
The agent still chooses the work and native tools; there is no package-adapter
framework. Actual receipts must support every reported verified change.

The **15-minute deadline closes admission** to new operations. The model ends at
that deadline, but admitted native transactions drain while the launcher retains
the host lock. Systemd does not impose a destructive package-manager timeout.
A 30-minute overrun is independently reported; investigate a hung transaction
rather than kill it blindly. The controller also observes the root OS unit, so
losing its client does not release the maintenance lock prematurely. Memory is
bounded at 12 GiB and CPU at two cores. Thirty turns are guidance because this
Hermes one-shot version does not enforce its max_turns setting. Costs are estimates.

## Continuity, Git and Slack

Run state/evidence: `/var/lib/update-bot/` (0700, halbritt). OS receipts:
`/var/lib/update-bot-os/` (root-owned). Cairn remains the only inventory/history
memory; local JSON is execution evidence, not a competing inventory database.
Interrupted intents must be inspected and reconciled before new mutations. Failed
recording retries the same request identity; notification retries never rerun updates.

The independent monitor runs every 15 minutes and on failure. It publishes
meaningful operation outcomes into this subsystem's `CHANGELOG.md` using a detached
worktree, repository checks, a normal commit and a non-force push to master. Dirty
owner checkouts are preserved. Pending publication is separately reported and
retried; a pushed run marker prevents duplicate commits after uncertain receipt
writes. No-op runs do not create empty commits.

The existing Hermes Slack bot delivers changes/failures/decisions to the operator
DM, independently of the interactive gateway. Delivery is deduplicated; ambiguous
sends stay explicitly uncertain until reconciled. Host/systemd/Slack outages still
need external host monitoring. Policy and cadence are already approved: no repeated
permission requests for routine work.

Each meaningful run produces one Slack report: a plain-language outcome, short
bullets about updates and failures, and the next step (including who needs to act).
The agent writes this brief in `notification`; the controller adds the actual run
status, failed/rolled-back targets and counts of deferred or incomplete checks.
The brief groups multi-step updates by tool and distinguishes installed software
from running software. It should normally fit in 600–1200 characters, without
commit hashes, PIDs, commands or receipt paths. Empty briefs fall back to the
structured report so older runs and incomplete reporting remain visible.

The footer links to the published changelog, or gives the local evidence directory
when publication is pending. Full run IDs, policy details and operation evidence
remain in the run records. The complete message is capped at 4000 characters;
there is no second near-duplicate “finding” message. Uneventful no-op runs remain
quiet. Delivery uncertainty, deduplication and reminder intervals are unchanged.

A nonzero monitor exit can indicate Git publication failure even when every
notification has a sent receipt. Only a retained `sending-uncertain` entry
warrants the prior delivery warning. Check the last scheduled attempt without
starting another run or exposing the receipts.

```sh
systemctl list-timers update-bot-monitor.timer
journalctl -u update-bot-monitor.service -n 12 --no-pager
jq 'to_entries | group_by(.value.status) | map({state: .[0].value.status, count: length})' /var/lib/update-bot/delivery.json
```

For a reporting-only deployment with the runner and monitor idle, atomically
install `update_bot.py` to `/usr/local/lib/update-bot/update_bot.py` (root:root,
0755) and `role.md` to `/etc/update-bot/role.md` (root:root, 0644), holding the host
and monitor locks. No runtime refresh or unit restart is required; each scheduled
invocation reads the installed files. Preserve the prior copies for rollback.

## Installation and operations

Run `bash install.sh` here. It installs canonical scripts below
`/usr/local/lib/update-bot/`, policy/role/settings/profile below `/etc/update-bot/`,
all `*.service`/`*.timer` under `/etc/systemd/system/`, and `91-update-bot.rules`
under `/etc/polkit-1/rules.d/`. It freezes Hermes and copies the existing provider
and Slack tokens from `~/.hermes/.env` to root-only `/etc/update-bot/*.key`.
Systemd LoadCredential supplies each only to its consumer. Credentials are never
committed; rerun installation after credential rotation.

```sh
sudo systemctl start update-bot.service
systemctl status update-bot.service update-bot.timer update-bot-monitor.timer
cat /var/lib/update-bot/latest.json
journalctl -u update-bot -u update-bot-os -u update-bot-monitor --since today
sudo systemctl disable --now update-bot.timer update-bot-monitor.timer
```

Read-only report repair: `python3 /usr/local/lib/update-bot/update_bot.py reconcile RUN_UUID`.
It validates a saved completed model response and preserves its prior failure
receipt without rerunning host actions. Publication/delivery receipts are separate.
Do not erase an ambiguous delivery marker without checking the Slack DM.

Rollback the automation by disabling its timers and allowing admitted transactions
to drain; remove the installed units/polkit rule and scripts only after idle. Keep
runtime/OS/Cairn evidence. Reverting the automation does **not** downgrade updated
software. Original design and first-stage evidence remain in `ARCHITECTURE.md`,
`INITIAL-SCOPE.md`, and `VERIFICATION.md` as historical provenance.


## Carried patches and discovery

The owner's 2026-09-28 correction requires carrying patches forward instead of
indefinitely deferring patched targets. [PATCHED-UPDATES.md](PATCHED-UPDATES.md)
records the installed Hermes/OpenCode generations, preserved consumers, patch
artifacts, checks and rollback. The role also requires dated broader inventory
at least weekly, including Python interpreters, tools and environment libraries;
project-pinned libraries remain report-only. The first bounded inventory receipt
is `/var/lib/update-bot/inventory-2026-09-28.json` and is summarized in Cairn.


After installation and checks, the agent can activate Hermes through the fixed
`update-bot-hermes-activate.service`. This helper runs as halbritt using the frozen
native drain API and records `/var/lib/update-bot/hermes-activation-latest.json`.
It requires a fresh zero chat/cron/API work count before one graceful reload,
verifies new runtime identity and Slack connection, and releases only its own
marker. It accepts no command/unit arguments and has no force-stop or blind-retry
path. The model retains no direct user-service-manager or profile-write access.

## Herdr coverage — added 2026-09-30

Targets `herdr` and `herdr-archon` are included in daily priority coverage, not
only the weekly inventory. Proximal uses the native updater in its ordinary
operation envelope; its existing `~/.local/bin` write permission is sufficient.
Archon uses the fixed `update-bot-herdr-archon.service` and `herdr_archon.py`,
installed to `/etc/systemd/system/` and `/usr/local/lib/update-bot/` respectively.
The polkit rule allows only starting this named unit. The model's SSH directory
remains inaccessible. The service uses the owner's existing SSH alias/host key,
and calls only `sudo -n /usr/local/lib/update-bot/herdr_update.py` on Archon.
Install that root-owned, no-argument remote helper from
`hosts/archon/config/updates/herdr_update.py` before enabling this action; see its
subsystem README for remote receipt and rollback paths. No remote credentials
are copied into Git or exposed to the model.

The controller retains `herdr-archon-latest.json` and a private error log under
`/var/lib/update-bot`. An interrupted/uncertain call blocks automatic retries;
inspect Archon's root-owned receipt and processes before explicitly reconciling.
The remote service participates in operation draining even if its initiating
client exits. A normal no-change receipt must not produce a maintenance commit.
Native self-update is binary installation, not permission to restart sessions.

## Source-package sibling upgrades — 2026-11-15

From 2026-11-13 every OS run failed with `APT dependency crosses the approved OS
scope: postgresql`, so nothing installed: PostgreSQL 18.6 -> 18.7, postgresql-common
293 -> 295, the 18 extensions, libpq5, GEOS, tailscale 1.104.7 and an Ubuntu GTK fix.
The helper never selected the `postgresql` metapackage. APT 3 (3.2.1 here) defaults
`APT::Get::Upgrade-By-Source-Package` to true, which upgrades every installed binary
built from the same source as a requested package. The metapackage is built from
`postgresql-common`, so the plan added it and the dependency check rejected the whole
batch. The helper now passes `-o APT::Get::Upgrade-By-Source-Package=false` for every
APT call. A simulation with the 16 selected packages then plans exactly those 16 and
their real dependencies, and keeps the metapackage at `18+293`. That version depends
only on `postgresql-18`.

The owner then removed every PostgreSQL limit (2026-11-15). Any package from
PGDG `resolute-pgdg` is approved, including the metapackages and new majors, and
`postgresql`/`pgbackrest` are no longer protected names. When the metapackage moves
to a new major, the run installs that server, and Debian creates its default
cluster with the start held by policy-rc.d. `activation_required` lists
`postgresql@N-main` for each server package. Upgrading data between clusters is
still a database migration and stays outside the bot's scope.

## Vendor update scope correction — 2026-11-03

The 18 packages were not apt-held or phased. Every candidate failed the old
Ubuntu-only origin predicate; Compose and HypoPG additionally matched protected
prefixes. GEOS also required adding `libgeos3.15.0`, which plain `apt-get upgrade`
would not do. The helper now accepts the reviewed source/package pairs for all
18 and their scoped dependencies. PostgreSQL then stayed at major 18, including
HypoPG. (Unversioned metapackages were excluded until 2026-11-15; see above.)
Vendor permissions do not enable arbitrary packages from every configured source.

Install canonical `os_update.py` to `/usr/local/lib/update-bot/os_update.py`
(root:root, 0755) and `policy.md`/`role.md` to `/etc/update-bot/` (0644) while
the maintenance runner and root helper are idle and holding the host lock.
The fixed service reads these on its next invocation; no daemon reload is needed.
The helper still suppresses automatic restarts, records `activation_required`,
and refuses dependency expansion beyond the reviewed channels. PostgreSQL
extensions can also require catalog updates and new database sessions; a package
version alone does not prove activation.
