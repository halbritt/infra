# Changelog — proximal (system)

## 2026-12-24 — Register codex-3 sessions in Cairn

Sessions on the codex-3 subscription had no Cairn identity: messaging calls
answered `IDENTITY_UNKNOWN`. The profile was seeded with a bare Cairn MCP entry,
and the plugin installer treated that as tools only, leaving recall, inbox and
capture off. No hook registered a session.

Turned the three roles on for the existing installation `codex-ffa458` with the
corrected installer (cairn "Register sessions for plugin installs over a bare
messaging entry"). Its hook approvals and `config.toml` did not change. Added
`codex-ffa458.json` to the presence watcher's `watcher-bindings`. codex-3 uses
the same hosted profile as the other subscriptions; its binding identifies it. A
new `codex exec` session registered as agent-4090 and could name itself.

Sessions opened before the change need a restart. The prior record, settings and
watcher bindings are in `~/.local/share/cairn/backups/codex-3-roles-20261224/`.

## 2026-12-23 — Add a codex-3 profile again

The owner asked for a third Codex subscription, superseding the 2026-12-08
retirement on Proximal. Created a fresh `~/.codex-3` (mode 0700) with settings,
instructions and skill links based on `~/.codex-harm`, and added the `codex-3`
alias in `~/.bash_aliases`. Installed the Cairn plugin as `codex-ffa458` using
the existing hosted profile.

The owner signed in and approved the hooks the same day, and the Cairn plugin
was switched on. The profile was then added to login renewal (local only: its
credentials are never delivered to another host), the skill installer, the
output-bounds policy, shared test instructions, the host monitor map, the quota
and token dashboards, and the swarm subscription list. The old history stays in
`~/.local/state/retired-profiles/codex-3/`; the token dashboard adds live
sessions to it.

## 2026-12-22 — Publish the reviewed Baja 2026 photographic journal

The owner explicitly approved public visibility. Removed the login challenge
and credential delivery from [the gallery origin](config/baja-2026/), then
restarted only its dedicated unit. Both installed tunnel configurations, DNS
and the running connector stayed unchanged. The same reviewed content from
[application commit e177a85](https://github.com/halbritt/baja-2026/commit/e177a85cc39f862841cca810657a736181d28ea7)
remains under the atomic link. All 358 files matched their reviewed SHA-256
hashes anonymously at the origin and over public HTTPS. Both film sizes
returned valid 206 byte ranges. Private paths returned 404. The site continues
to request no indexing. The original review files are root-only and unused.

## 2026-12-22 — Protect the Baja 2026 photo journal for owner review

At the owner's request, installed [the review site](config/baja-2026/) on IPv4
loopback port 8885 and added only `baja-2026.harm.org` to both tunnel files.
The existing wildcard DNS reached the tunnel. No DNS, tunnel credentials,
billing or unrelated ingress changed. A temporary connector kept the tunnel
available during the restart and was stopped after the regular service had
four ready connections. The system and user configs match the repository.

The dedicated Caddy account cannot read the source library, the inventory or
the plaintext login. A root-only verifier reaches the unit as a systemd
credential. The service reads a checked, immutable derivative tree via an
atomic link, with a login on every path. Public visibility is pending separate
owner approval.

Compared all 358 files of release `af567e6328120259` by SHA-256 at the origin
and over HTTPS, with an anonymous 401 after each authenticated fetch. HTTP
redirected to HTTPS. Both film ranges returned 206. Private-file and directory
checks returned 404 after login. Chromium exercised all 22 items on desktop,
tablet and phone. Plane, Artifact, Guillotine, MTC180, Usage and the apex
returned their pre-change statuses.

## 2026-12-22 — Restore systemd-tmpfiles-clean.timer after reboot

`systemd-tmpfiles-clean.timer` had been stuck in `active (elapsed)` with
`Trigger: n/a` since boot on November 9, letting `/tmp` (a 61 GiB `tmpfs` on
Ubuntu 26.04) grow to 33 GiB (19,722 top-level entries) and saturate all 16 GiB
of swap. Cause: the `OnUnitActiveSec=` reset line in
[systemd-tmpfiles-clean.timer.override.conf](config/tmp-groom/systemd-tmpfiles-clean.timer.override.conf)
cleared all monotonic timers from the base unit, including `OnBootSec=15min`,
leaving `OnUnitActiveSec=6h` with no initial trigger after boot.

Restored `OnBootSec=15min` alongside `OnUnitActiveSec=6h` in the canonical
drop-in and [tmp-groom README](config/tmp-groom/README.md), installed it to
`/etc/systemd/system/systemd-tmpfiles-clean.timer.d/override.conf`, reloaded
systemd, restarted the timer, and ran `systemd-tmpfiles-clean.service` (exit 0,
13 s). Verified `systemd-tmpfiles-clean.timer` is `active (waiting)` with both
`OnBootUSec=15min` and `OnUnitActiveUSec=6h` and its next trigger scheduled 6h
out. `/tmp` dropped from 33 GiB (54%) to 666 MiB (2%, 181 entries); available
RAM rose from 38 GiB to 53 GiB and swap usage fell from 15 GiB to 3.1 GiB.

## 2026-12-22 — Reclaim 405 GiB on the root filesystem

Root reached 93% used (129 GiB free) and fired `NodeFilesystemLowSpace`.
Reclaimed 405 GiB net, bringing root to 534 GiB free (70% used) and clearing
the alert:

- Pruned aged Docker build cache (keeping 10 GB reserve) and dangling images
  while preserving tagged images and volumes, cleaned APT/npm/update-bot caches,
  vacuumed systemd journals to 14d / 1 GiB, removed disabled snap revisions,
  emptied `~/.local/share/Trash`, and removed the unused 8.0 GiB `/swap.img`
  (commented out in `/etc/fstab`, superseded by `/swapfile`).
- Removed 76 unreferenced superseded `hermes-candidate-*` and `opencode-*`
  directories under `/var/lib/update-bot/staging` (111 GiB to 15 GiB), keeping
  all 18 live, launcher-referenced, rollback, and helper directories.
- Archived `agentee-621-agent1263` (63 GiB; 1.9 GiB on ZFS) and
  `greenfield-independent-audit-20261120` (210 GiB; 87 GiB on ZFS) from
  `~/.local/share/agent-ee/` to `/nvr/archive/agent-ee/` via `rsync -aHAX`,
  verified zero diffs with whole-file checksums (`rsync -aHAXnc --delete`) and
  zero open handles, installed symlinks at the original paths, and verified
  read/write access before removing the originals. See
  [cleanup details and archive paths](config/archive/README.md#root-disk-cleanup--2026-12-22).
- Verified ZFS healthy, PostgreSQL accepting connections, Docker (34 containers),
  `llama-server`, `victoriametrics`, `vmalert` (`NodeFilesystemLowSpace`
  cleared), `garage`, `cairn-api`, `hermes-gateway`, and `agent-usage` active.

## 2026-12-22 — Selected iCloud shared albums

Owner sign-in succeeded and the initial primary library transfer started.
The requested shared album appeared as its own SharedCollection. Verified
the exact title, copied both listed assets to the separate read-only folder
and checked their sizes and formats. A second scan via the installed
[wrapper](config/icloud-photos/README.md) found no additional files.
Added a private selection file for future runs of the same timer. No restart
of the active primary transfer was needed. The first scheduled run with the
selection was pending at deployment.

## 2026-12-22 — Local iCloud Photos access for agents

Installed [icloudpd 1.36.2](config/icloud-photos/README.md) with a dedicated
service user, terminal enrollment, an hourly copy timer and two monitored
failure conditions. SSD1 had 1.7 TiB free while root was 93% used. A separate
subvolume provides `/srv/icloud-photos` with read-only group access and a
200 GiB free-space stop. Verified the release checksum, mount, private state,
reader and unrelated-user permissions, missing-session failure, unconfigured
skip and alert rules. Owner sign-in and first library download remained
pending at installation.

## 2026-12-19 — Faster Missive message and conversation search

Deployed [Missive](config/missive/README.md) through `a329fe8` from `da7e482`.
Migration `004_segment_search.sql` added indexed transcript, topic and literal
lookups. The 55,403 messages, 55,465 message versions and 4,707 conversation
segments were intact afterward. The query service now uses a read-only
PostgreSQL pool and can fail over to the local embedding replica. Ingestion
and enrichment keep their existing models and schedules.

On 1,200 paired loopback MCP searches, median latency fell from 935 to 71 ms
and p95 from 1,224 to 160 ms. The source ranked first in 875 calls, up from
786. Queries were generated locally. These measurements exclude the hosted
client and tunnel. Sync, worker and MCP are active, all ten MCP tools remain
read-only, and tunnel readiness and control-plane polling passed.

Deployed Missive `139cb10` after adding short reply previews and correcting
literal searches that filled the result limit with repeated lines from a few
conversations. Replaying the same 1,200 searches against this build gave a
68 ms median and 146 ms p95, with 875 first-place hits and 1,058 top-ten hits.
All 45 literal searches at limits of 1, 10 and 50 matched an exhaustive lookup
in order. Only the MCP service needed a restart for these changes. The hosted
connector answered status and both searches afterward.

Linked the installed CLI into `~/.local/bin` because the documented command
was unavailable outside the project environment. CLI `62b89d5` keeps the
service settings unchanged. In 32 synthetic searches including startup, the
median went from 1,340 ms on `da7e482` to 136 ms against the resident service.
The new CLI's direct and resident searches agreed on all 32 result orders.

## 2026-12-18 — Subscribe the infra agent to Prometheus alerts

The Hermes `infra` mission now reads active Prometheus alerts from
Alertmanager (`/api/v2/alerts`, with annotations and the same active,
unsilenced, uninhibited set that notifies Slack) instead of the raw vmalert
rule state. Its findings appear under `alerts`; the alert set is stored in
`observation.json` and a changed set triggers a review on the next minute
tick rather than waiting for the five-minute scan spacing. Alertmanager
unavailable stays an `inspection failed` finding. Focused host-policy and
operator tests pass; `./install` is required before the scheduler picks it up.

## 2026-12-18 — Keep server diagnostics off the Codex terminal

Two screenshots showed long app-server errors overwriting the input prompt.
[CAIRN-1155](https://github.com/halbritt/cairn/commit/8ca85858f477e6b8cfbed3f4d66f77f0c13d67fe)
isolates the server terminal streams. [Launcher selection and rollback](config/cairn/README.md#codex-terminal-launcher)
cover the user wrapper and presence watcher. Only new Codex launches and
resumes pick up the change. No plugin, hook, agent binding or API changes.

Reproduced both old launcher builds injecting server stderr on a disposable
PTY. The fixed build kept the prompt clean. Codex 0.177.3 accepted the
WebSocket upgrade with the server streams detached. A bad configuration
returned a nonzero status and a private diagnostic file with mode 0600.

## 2026-12-18 — Watch the configured Cairn server index

CAIRN-1145 moved live retrieval to the external servers. The original
timer would have measured the Rust fallback. [The weekly check](config/cairn-retrieval-watch/README.md)
now uses a read-only snapshot of the active server vectors, the configured
question embedder and the same rerank depth as the API. It keeps local
regression alerts even on a headless workstation. Verification before
activation uses disposable fixtures and stub notification commands.

## 2026-12-17 — Add a CUDA embedding replica alongside Qwen4 and reranking

The owner requested a second [Qwen3 embedding server](config/llama/README.md#qwen3-embeddings-on-the-lan)
(GPUFLE-20). Only 1571 MiB were free. Moving Nomic to zero GPU layers
still cost 256 MiB, so Ollama now runs with CUDA hidden. The original
Nomic model returned 768 dimensions on CPU, with 2096 MiB free on CUDA.
Engram and Hippo indexes remain intact. Engram needs a separate full
re-embedding run before switching models.

Verified the service after restart from peecee over the LAN. The embedder
used 1598 MiB at startup and 1618 MiB after inference. Concurrent leases on
proximal slots 0, 1 and 2 completed a 3152-token chat prompt, a 50-document
ranking, a 4096-token embedding and a 64-input batch. Minimum sampled free
VRAM was 473 MiB. Qwen4 and the reranker retained their PIDs. Four inputs
compared between peecee and proximal had cosine similarity above 0.9995.

## 2026-12-17 — AI Newsroom uses the LAN rerankers

The owner requested reranking in AI Newsroom. Commit
[879cf8e](https://github.com/halbritt/ai-newsroom/commit/879cf8eb38c2adf18512e8fa767e15e14522ad7a)
uses [Qwen3 on peecee with proximal as fallback](../../services/embeddings/README.md#optional-reranking).
The existing timer loads the code on its next run. The feedback database
and the GPU services required no changes.

Replayed 72 shuffled published stories through the Edge ML brief with
gathering and curation stubbed. Ranking the first 64 took 0.98 s on peecee
and 1.59 s on proximal with a simulated primary refusal. On both runs the
first nine were previous Edge ML picks, and all 72 reached the editor stub.
Simulating both endpoints refusing connections preserved the input order.
This checks topic separation and failover. No edition was generated or sent.

## 2026-12-17 — Missive: reranker failover and summaries for single messages

Missive commit `04e1ac6` summarizes single-message conversations as well.
1,465 segments (31%) had no summary because enrichment required two messages.
The enrichment timer finished them the same evening with no errors. On 300
generated queries for those segments, reranked hit@1 was 0.32 for messages and
0.35 for conversations (0.24 and 0.29 before the summaries, with other queries).

Missive commit `3e88a68` uses the proximal reranker first and peecee as
failover. The owner then made peecee the primary, with proximal as failover
(commit `be71e09`). With the first address refused, a search still came back reranked in
1.0 s. With it unreachable, it took 2.0 s. Restarted `missive-mcp`.

## 2026-12-17 — Add a second LAN reranker and switch Newsroom embeddings

The owner requested a second Qwen3-Reranker-0.6B on proximal (GPUFLE-19).
Installed [the CUDA service](config/llama/README.md#qwen3-reranker-on-the-lan)
and verified LAN health from peecee after restart. NVIDIA measured 1598 MiB
at startup and 1620 MiB after inference. Separate leases on slots 0 and 1
ran Qwen4 chat alongside a 50-document ranking and a 4168-token pair.
The lowest sampled free memory was 1571 MiB. Qwen4 kept its original PID.

The owner also requested Qwen3 embeddings for AI Newsroom. Commit
[fbb2e60](https://github.com/halbritt/ai-newsroom/commit/fbb2e60ddcb37e76196462d009cf4a9605c6e119)
uses peecee port 18086. Backed up the SQLite feedback database to
`~/.local/share/ai-newsroom/feedback.pre-qwen-20261217-3762.db`. Rebuilt
756 vectors and compared the 756 original stories, 91 reactions and 678
Nomic vectors against that backup. All matched. Verified topic feedback,
novelty and clustering without publishing a digest.

## 2026-12-17 — Rerank Missive searches with Qwen3 on peecee

Missive commit `bffcb41` reranks the first 80 messages or 40 conversations of
each default search with `Qwen3-Reranker-0.6B` on peecee. On 400
generated queries for summarized conversations, hit@1 rose from 0.44 to 0.71 for
messages and from 0.65 to 0.76 for conversations. On 300 queries for conversations
too short to have a summary (about 31%), it did not change clearly (messages 0.23
to 0.24, conversations 0.26 to 0.29). Median search time is 0.9 s for messages and
0.7 s for conversations, and 0.9 to 1.8 s while another job uses the reranker. They keep the first-pass order with a warning when it is down.
Restarted `missive-mcp`.
## 2026-12-17 — Release an orphaned Kayak GPU allocation

At the owner's request, terminated only PID 49712 from the November 30
Kayak finalists run. Its parent had exited, the worktree was gone, and
the process held both ends of the pipe it was waiting on. Confirmed the
process identity again before signaling through a PID file descriptor.

The 546 MiB allocation disappeared. The RTX 3090 reported 3196 MiB free
afterward. Qwen4 stayed healthy on port 8081. The remaining 520 MiB
Ollama runner serves [Nomic](../../services/embeddings/README.md).
No service changes or interruption of other workers.
## 2026-12-17 — Prepare a weekly Cairn retrieval check (not installed)

Added [cairn-retrieval-watch](config/cairn-retrieval-watch/README.md), a user
service, timer and script that would run `cairn-retrieval-eval assess` weekly
against a recorded reference of the live Cairn search and report only when
it got worse (CAIRN-1138). It is not installed; the owner decides. The script
was run twice by hand on a private copy of the evaluation data: the first run
recorded the reference, the second found no meaningful difference. A fake
binary exercised the `worse` path (exit 2, notify hook called).

## 2026-12-17 — Restore Missive embeddings and move them to Qwen3 on peecee

Missive embeddings failed from 2026-12-14 11:10. A one-off request had loaded
Ollama `qwen3:14b`, which `OLLAMA_KEEP_ALIVE=-1` kept resident at about 3.1 GiB,
so the Nomic runner could not start on the full GPU. Ran `ollama stop qwen3:14b`.
The backlog cleared. The caller was not identified.

Missive commit `0acafcf` then moved embeddings to `Qwen3-Embedding-0.6B` on peecee.
Migration 003 added the 1024-d tables. 52,038 messages (44,011 long enough to embed)
and 4,689 segments were processed. On 400 known-item queries each, hit@10 rose from 0.532
to 0.645 for summary to message, and from 0.570 to 0.968 for topics to conversation.
Search falls back to keywords when peecee is unreachable. Installed the updated
`missive-worker.service`, which no longer orders after `ollama.service`.

## 2026-12-17 — Restore Gemini and Muse on usage.harm.org

The public and loopback dashboards both showed Gemini unavailable and
Muse stale. Antigravity 1.5.32 returned four windows via `agy usage --json`
while the old interactive probe failed. Muse Code 1.4.28 returned a null
allowance with `server_sent_no_usage`. Treating that reply as a failure
kept an expired window on screen and delayed checks for up to an hour.

Deployed `agent-usage` commit `36911fd` from `~/git/agent-usage`. Both
collectors use their CLI's `usage --json` command without a model turn.
An explicit empty Muse reply clears both windows and explains the gap
until the provider reports an allowance. Both collectors poll every five
minutes after success. Stopped the user service `agent-usage.service`,
cleared only the two matching failure deadlines under the collector lock
and started it again.

Verified `/api/usage` and `/api/machine/quotas/v1` on loopback port 8796
and at [usage.harm.org](https://usage.harm.org/). Chromium showed six
live accounts, four Gemini readings and the empty Muse state. The dashboard
suite passed 61 tests, including recovery when Muse supplies figures again.

## 2026-12-15 — Broaden llmfit results for the local account

The saved Perfect filter hid models rated Good or Marginal on the RTX 3090.
At the owner's request, used `f` in llmfit 1.1.24 to select Runnable and
`q` to save it in `~/.config/llmfit/filters.json`. Kept newest first.
The filter includes Good and Marginal and excludes Too Tight.

The embedded catalog ended on December 1. Ran
`llmfit update --trending 500 --downloads 100` to supplement it with
Hugging Face metadata in `~/.local/share/llmfit/hf_models_cache.json`.
Use `llmfit update --status` to check the cache and `llmfit list --json`
to inspect the combined catalog. The refresh is manual.

## 2026-12-15 — Separate update-bot publication and Slack status

A failed changelog validation caused the monitor to print a warning about
uncertain delivery despite 128 sent receipts and zero uncertain entries.
Only warn about prior uncertainty when the ledger actually contains it.
Either failure still yields a nonzero exit. The notification path, timers,
validation and publisher are unchanged.

Reproduced the failure with the monitor's read-only home and private temp
directory. The historical layout test in tests/test_agent_ee_native_inputs.py
tried to create an alias directory in ~/.cache (EROFS). The standalone infra
validator passed. An isolated trial using a unique, uncreated destination
under ~/.cache passed the suite with the same restrictions. Left the fixture
unchanged in trunk because restoring publication would also release the
backlog of 35 changed runs without publication receipts. The last published
maintenance entry was November 8. See the [monitor checks](config/update-bot/README.md).

## 2026-12-15 — Reduce Hermes infra polling and repeated reviews

After the owner flagged the one-minute cadence, moved routine host scans to
five minutes. Pending decisions and other missions retain the shared timer.
At 09:42, 09:57 and 11:05 Pacific, scans during update-bot monitor and AI
Newsroom retries saw a failed job disappear and then return. This generated
six model reviews without a repair. Track activating units and carry the last
failure through retries. A completed recovery still triggers a review.

## 2026-12-15 — Promote Hermes infra to operator and repair logrotate

The owner requested proactive investigation, reversible repair, verification
and escalation. Changed only the infra mission. Preserved its UID, volume,
task history and leased local model. Verified both pre-change snapshot
databases and unchanged sibling gateway PIDs. See the
[operator runbooks](config/hermes-agents/README.md#infra-operator).
A disposable failed service recovered with HTTP 200 and rejected a stale
repeat. The independent monitor checks the operator's saved results.

The first live review held the repair over a percentage-based space warning.
Added a space preflight. The host had 178 GiB free and about 6.2 GB of logs.
Review `operate-0576f873fc5b478275709ba7b1e94a55` selected the repair.
dpkg marked /etc/logrotate.d/cloud-init obsolete. Its bytes were identical
to cloud-init-base and matched both package checksums. Preserved the obsolete
file under /var/backups/hermes-logrotate-cloud-init.obsolete. The debug check
passed, the ordinary logrotate service exited 0 at 07:44:50 Pacific and its
timer remained active. Verified the retained copy independently. The next
scheduled review saw the repair and no longer reported a logrotate failure.
Root space and unrelated failed jobs remain visible for review.

## 2026-12-14 — Reconcile the steward's F V2 evidence

The 13:11 report predated the 15:52 Rust 0.1.0 antenna run. Verified the
local manifest and four files against Archon's retained copy under
`dipstick.ClxScWFY/rust-9ac4aba9/antenna155-1797292332370940647`.
The adjacent commit, binary and `attempt.Evql2i21/readback.sha256`
identify the update file. USB metadata identifies the booted version.
Each of three passes had 101 finite samples on the 150–160 MHz grid.
Added the reviewed summary and digests to the host configuration.
No hardware interaction or additional access was required.

An intermediate draft requested records for the old README build too.
Limited routine follow-up to the matched revision. Verified retained
report `review-80405cc2116bcf44309a3b8e8f44cb06` and its checksum.
Touch response and accuracy against standards remain open. A repeat
check was quiet.

## 2026-12-14 — Enroll four Hermes specialists

Implemented the local phase of the owner's Dropbox specialist setup v0.1
(SHA-256 17773f6c1ee46628557cbde617748b8aec3833d1b2891b1f3c75b1627b87ea4d).
See [specialist operations](../../services/hermes-agents/SPECIALISTS.md).
The migration preview for Hermes 2cdb8c93 found only the default legacy
profile. Kept its 11 schedules and the two existing isolated gateways in
place. Added steward, research, shop and ops as independent instances on
image 8bf6ff736fb1. All four use qwen4-35b-a3b on the proximal slot via
gpu-fleet 7a199e57. No additional provider, messaging or write authority.

The steward's initial draft inferred an artifact size from a prior build.
Added direct artifact measurement and confirmed the superseding report
distinguished the current cache file from older verification. The shop
PDF's interleaved columns also produced incorrect drawer suggestions.
Extracted the numbered key by column and included the verified conditional
placements in the packet. Physical fit remains unknown. Research checked
the two pinned Embassy packages against crates.io. The first GPU lease
was unavailable. The monitor recorded the failure and the correlated
read-only retry succeeded. Ops retained the diagnosis and recovery check.

Verified all four source checks returned quiet on unchanged evidence, with
no extra task. A synthetic missing output produced one incident and one
restoration despite two observations. A disposable gateway crash recovered
under systemd. Its original request retained one task across duplicate
submission and eventually settled cancelled after a controlled stop. Removed
the disposable home. Frank routing, authenticated role claims, external
notifications and privileged recovery are still unbound.

## 2026-12-14 — Start two private Hermes missions

Owner requested implementation of [ADR 0002](../../docs/adr/0002-persistent-hermes-agents.md).
Installed [Hermes mission services](config/hermes-agents/README.md) for chief
and infra with user lingering. The separate existing gateway retained PID
2339696 during deployment. Chief reads only selected active Praxis fields
and produces a private 08:00 Pacific brief. Infra watches restic failures.
The first catch-up brief and live observer report completed. Nothing was sent.

Pinned upstream 7bd5e4f2 with integration 2cdb8c93 and uv 0.13.4. Docker
initially copied root-owned seed directories. Empty volumes now use
volume-nocopy at creation and startup. The base SQLite 3.46.1 triggered a
Hermes WAL warning. Rebuilt with upstream's verified 3.53.4. Promoted image
59892b0820b3 to 8bf6ff736fb1 one agent at a time. Both run with 2 GiB limits,
about 370 MiB each after the first turns. gpu-fleet 7a199e57 supplied the only
routable model, qwen4-35b-a3b on proximal slot 0. Confirmed lease exit 0 without
fallback. No OpenRouter, hosted keys, Slack or system-write grants were added.

Live checks covered clean provisioning and retirement of a third synthetic
mission, separate UIDs and volumes, loopback-only interfaces, read-only
settings, unauthorized API refusal, wrong-model rejection, duplicate task IDs,
session isolation with the same conversation ID, and session recall after
restart and image replacement. Decrypted both agents' pre-upgrade snapshots
to scratch and verified each state and task database with SQLite quick_check.
A full disaster restore, second host and real model replacement remain untested.

## 2026-12-13 — Installed llmfit for the local account

At the owner's request, cloned [AlexsJones/llmfit](https://github.com/AlexsJones/llmfit)
to `~/git/llmfit` and installed the release executable in `~/.local/bin/llmfit`.
Built tag `v1.1.24` (`bfb9fc49940a4a86ae4a548e89a707dfaf1514fd`) from
a Git archive under `~/.cache/llmfit/bfb9fc49` on SSD3. With Node 24.24.0
and npm 11.17.0, ran `npm ci --prefix llmfit-web` then
`npm run build --prefix llmfit-web` to embed the dashboard. Used Rust 1.99.1
and `CARGO_TARGET_DIR="$HOME/.cache/llmfit/target" cargo build --locked --release -p llmfit`.
Install the resulting `release/llmfit` from that target directory with mode 0755.

Verified `llmfit system --json` detected CUDA and the 24 GiB RTX 3090,
`llmfit recommend --json -n 3` returned three models, and the loopback
dashboard served the exact HTML, CSS and JavaScript from the Vite build.

Agent Board already uses port 8787. For the optional local dashboard run
`llmfit serve --host 127.0.0.1 --port 18887`. No persistent service was added.

## 2026-12-12 — Public World Monitor dashboard

At the owner's request, deployed [World Monitor](config/worldmonitor/) 2.11.11
at [worldmonitor.harm.org](https://worldmonitor.harm.org/). Added the exact
hostname to both cloudflared configs using existing wildcard DNS. Only the
dashboard publishes a loopback port (8883). Its relay, Redis REST proxy and
Redis stay inside Compose. No model endpoint or paid feed credentials were
connected. The system service and public data refresh timer are enabled.

The published relay exceeded overlay2's layer limit. Built it from the same
revision as the published dashboard, grouping file copies. An initial browser
check found cache timeouts while RSS downloads held the external request
slots. Separated internal Redis requests from that queue and published the
source archive with the local changes. The first tunnel probes returned 502
during connector turnover. After reconnection, the public dashboard and API
liveness returned 200, native administration returned 403, Plane instances
and unauthenticated user checks returned 200 and 401 respectively, and the
Artifact and 3D Viewer checks passed. A fresh Chromium session rendered the
map, earthquake markers, markets and news across 18 categories. Individual
feeds remain subject to credentials, source limits and timeouts.

## 2026-12-11 — Muse subscription added to usage.harm.org

At the owner's request, the quota dashboard gained a Muse card. `agent-usage`
commit `ce90f79` adds a collector that runs the local CLI's
`muse usage --json` (no model turn) every poll tick, maps its short and
weekly allowance windows, and fingerprints `~/.config/muse/auth.json` for
credential-change invalidation like the other accounts. Watching the first
live reset showed the short window is five hours anchored at first use, and
the server reports no allowance before that first use; a follow-up commit
labels it `5-hour` and keeps the prior snapshot through that gap. Restarted
`agent-usage.service`. Proof: the local and
public `/api/usage` and `/api/machine/quotas/v1` report six live accounts
including `muse`, and a browser at `https://usage.harm.org/` showed 6/6 with
the Muse card reading live values. The requested codex-3 removal needed no
new change: it left the collector on 2026-12-08 (`0fa9c49`, `aea2161`), and
both public quota APIs and the page were verified to carry no `codex-3`
account. Its historical token lane on tokens.harm.org stays, as recorded in
the 2026-12-08 retirement entry.

## 2026-12-11 — Cairn global binaries upgraded to 6eb3c05b and schema 114

At the owner's request, proximal's global `cairn`, `cairn-lifecycle`, and
`cairn-stage-lifecycle` binaries moved from `4f2f2a8b` to `6eb3c05b`, and the
managed Cairn database migrated from schema 108 to 114. A fresh pgBackRest
differential backup (`20261206-010010F_20261211-085015D`) completed first.
The API, scheduler, swarm view, presence watcher, ten wake workers, and both
Cairn oneshot timers were stopped in one window; migration checks confirmed
versions 109–114 and the new schema objects. Services restarted on the new
binaries, and `cairn-delivery-alerts` now uses the global binary instead of
the temporary compatibility build described in the next entry. Proof: the
API reports client and server revision `6eb3c05b`, candidate retention
dry-ran successfully, and delivery metrics continued into VictoriaMetrics
and Alertmanager. Existing agent sessions keep their already-running MCP
facades until they restart. The old binaries remain as
`*.before-schema114-20261211` rollback artifacts; do not start them against
schema 114.

## 2026-12-11 — Cairn delivery starvation alerts move from Plane to Prometheus

Cairn `a4aba9b7` replaced the `delivery-alerts` Plane notifier with a
node_exporter textfile publisher. Proximal now has vmalert rules for starved
inboxes, stalled delivery holds, stale scans, and incomplete scans, and node
exporter reads both `/var/lib/prometheus/node-exporter` and its `cairn`
subdirectory. The global Cairn binary and database were not upgraded: until
the coordinated migration 109–114 rollout, the timer runs a dedicated
compatibility build of installed revision `4f2f2a8b` plus that exporter
change (SHA-256 begins `648c252c`). Proof: the two live
`pending_starved` sessions appeared in VictoriaMetrics and fired as
`CairnInboxStarved` in Alertmanager. Plane contained 636 generated delivery
alerts; 634 were already Done, and the only open two (CAIRN-1019 and
CAIRN-1066) were Cancelled as superseded, with comments stating that closure
does not mean their inbox conditions cleared. No other live Cairn alert path
to Plane was found. Turn this off with
`systemctl --user disable --now cairn-delivery-alerts.timer` after a healthy
scan so the condition series clear.

## 2026-12-10 — Cairn wake slot worker-10 (Claude Opus)

At the owner's request, a tenth fresh-worker slot joined the `coding`
pool: `cairn-wake-worker-10` (`agent/worker-10`, Muse
`claude-opus-5-5`, binding `~/.local/share/cairn/wake/worker-10.json`,
standard `50-managed-database.conf` drop-in). `cairn-api` was restarted
once so it would load the new event profile. Proof: campaign
`minimax-plans` ran ten read-only implementation-planning assignments
across the neon, opus, wonder, and astra lanes; all ten completed and
their plans are comments on CAIRN-1055 through CAIRN-1064. Turn the slot
off with `systemctl --user disable --now cairn-wake-worker-10.service`.

## 2026-12-10 — Cairn wake slots worker-08 (Gemini Neon) and worker-09 (Muse Wonder)

At the owner's request, two fresh-worker slots joined the `coding` pool.
`cairn profile create` made principals `agent/worker-08` and
`agent/worker-09` with tokens under `~/.local/share/cairn/event-profiles/`.
Bindings live at `~/.local/share/cairn/wake/worker-08.json` (Agy
`gemini-4-neon-high`) and `worker-09.json` (Muse `muse-wonder-full-1.0`
through `muse exec --yolo`). Both units carry the standard
`50-managed-database.conf` drop-in. `cairn-api` was restarted once so it
would load the new profiles; no other service changed.

Proof: campaign `minimax-mining` ran four read-only research assignments
(neon on worker-08, astra on worker-01 and worker-02, wonder on worker-09),
and all four completed with results linked in the campaign ledger. Turn a
slot off with `systemctl --user disable --now
cairn-wake-worker-NN.service`.

## 2026-12-10 — Restore Qwen4-35B-A3B MoE and rename the inference unit

At the owner's request, proximal now loads the GSQ-RCO IQ3_S weights with their
BF16 n-gram shard, embedded MTP and one 262144-token slot. The canonical
system unit is `llama-server.service`. The legacy name resolves to the same PID
for existing restart hooks. Previous unit files are in
`/var/backups/llama-service-20261210-agent3662/`.

Gpu-fleet migration 019 restores the served and probe model on proximal slot 0.
Missive leases `qwen4-35b-a3b`, and OpenCode defaults to `llamacpp/qwen4-35b-a3b`.
After the heartbeat made the slot routable, an exact-model lease confirmed the
model ID, IQ3_S shard path and slot size through the API and returned `42` for
six times seven. Systemd reports the new unit enabled with zero restarts.

## 2026-12-08 — ReSpeaker board: the assistant's meeting repair installed, service left stopped (respeaker fe5d22e)

- Cause: at about 14:11 PST the board's assistant woke on meeting speech and
  answered the meeting for 4 min 41 s (RESPEAKER-76). The lead stopped
  `rsp-assistant` on the board at 14:16 PST. The repair landed on respeaker
  main as RESPEAKER-77 (stop at once), 78 (a wake is confirmed by the model),
  79 (limits), 80 (requests that leave the house need the name) and 85
  (leftovers); main `fe5d22e`, whole suite 864 passed on the workstation.
- 19:47 PST (RESPEAKER-82), with the service stopped: the board's
  `/usr/local/bin/rsp-assistant` replaced from respeaker `fe5d22e` (SHA-256
  begins `8799204d`; the earlier file, `2f8640b`, SHA-256 begins `010e3e40`,
  is kept beside it as `rsp-assistant.2f8640b`).
- `/etc/default/rsp-assistant` on the board: eight lines appended
  (`ASSIST_TURN_MAX_S=30`, `ASSIST_WAKE_CONFIRM_S=8`,
  `ASSIST_TALKED_OVER_MAX=2`, `ASSIST_NAME_MAX_S=180`,
  `ASSIST_MAX_SESSION=600`, `ASSIST_STOP_WORDS` with the repo's list,
  `ASSIST_TOOLS_NAME=always`, `ASSIST_TOOL_NAME_WAIT_S=2`); all equal the
  defaults in the code. The earlier file is kept as
  `/etc/default/rsp-assistant.2f8640b`.
- Check: `rsp-assistant --list-models` run as a transient unit with the
  service's user and both settings files listed the ten models and exited 0.
  `rsp-assistant` is still inactive and still enabled: it was not started,
  and a board power-cycle starts it. `rsp-stt`, the hub, the bridge and Home
  Assistant are unchanged.
- The service starts only on the owner's word, after which his five-minute
  trial on RESPEAKER-82 follows.
- To undo, on the board with the service stopped:
  `sudo install -m 755 /usr/local/bin/rsp-assistant.2f8640b /usr/local/bin/rsp-assistant`
  and `sudo cp -p /etc/default/rsp-assistant.2f8640b /etc/default/rsp-assistant`.

## 2026-12-08 — llama-27b serves the dealignai Qwen4 uncensored Q4_K_M; opencode default

- Cause: the owner asked to load `dealignai/Qwen4-35B-A3B-UNCENSORED-GGUF`,
  chose the Q4_K_M at a reduced context, and asked for opencode to use it.
- Downloaded `Qwen4-35B-A3B-Q4_K_M.gguf` and `mtp-Qwen4-35B-A3B-Q4_K_M.gguf`
  to `~/models/qwen4-35b-a3b-uncensored/` (repo commit `0f8c356`, SHA-256
  verified).
- `/etc/systemd/system/llama-27b.service.d/override.conf`: that model,
  `-lzm on`, `-c 98304`, no MTP flags, `--alias qwen4-35b-a3b-uncensored`;
  previous file kept as `override.pre-uncensored-20261208`. An intermediate
  32768-context configuration with MTP ran for about 40 minutes and was
  replaced because opencode's first request did not fit.
- The service was stopped twice for fit tests (about 10 and 20 minutes), with
  the llama alerts silenced and under a gpu-fleet lease.
- gpu-fleet migrations 017 and 018 applied; `missive-enrich.service`
  reinstalled with `--model qwen4-35b-a3b-uncensored`.
- `~/.config/opencode/opencode.json`: new `llamacpp` models and default
  `model`; previous file `opencode.json.pre-qwen4-uncensored-20261208`.
- Checked: `/v1/models`, `n_ctx` 98304, 23.9 GiB VRAM used, an opencode run
  with a tool call, `NRestarts=0`. Details: `config/llama/README.md`.

## 2026-12-08 — Coach UI published on the tailnet; ReSpeaker board gets the array tap

- Cause: the owner asked for the earshot coach UI wired to the ReSpeaker board
  while the voice assistant keeps running (tickets RESPEAKER-73, 74, 75 and
  EARSHOT-8, 9), and asked for the UI on the tailnet because this host is
  headless.
- 14:05 PST: transient user unit `coach-ui` (`systemd-run --user`, `uv run
  --frozen coach serve` from `~/git/earshot`, loopback port 8790, brief and
  database under `~/.local/share/earshot/`). It is not a unit file and does not
  survive a reboot. Port 8765, the coach's default, belongs to
  `engram-operator`.
- 14:12 PST: `tailscale serve --bg --https=8790 http://127.0.0.1:8790`, tailnet
  only; the unit was restarted with `--ui-allow-origin` for that address. The UI
  is token-gated and the token changes at each start. Revert: `tailscale serve
  --https=8790 off` and `systemctl --user stop coach-ui`.
- 15:06 PST: the board's `rsp-stt` replaced from respeaker `ebca3c7` and
  `STT_ARRAY_TAP=127.0.0.1:8913` added to its settings (all eight channels after
  the canceller, board loopback only, read over SSH). Rollback copies carry the
  suffix `2f8640b` beside both files. `rsp-stt` restarted; both taps on.
- The earshot release binary under `~/.cache/earshot-target/` was built from
  earshot `e836aed` (`--mute-playback`, shared capture).
- Live check (RESPEAKER-75): a second coach instance read the tap for 607 s at
  31,976 B/s without a drop and without stopping `rsp-stt`.
- 14:16 PST: `rsp-assistant` on the board stopped at the owner's complaint that
  it answered a meeting (ticket RESPEAKER-76). It stays stopped until the repair
  (RESPEAKER-77 to 80) is deployed and the owner says to start it.

## 2026-12-08 — Retire the codex-3 subscription

Removed the retired Codex login from Proximal, Archon, Talos and Peecee WSL.
On each host, the former profile's session history is under
`~/.local/state/retired-profiles/codex-3/` with a private parent directory.
Removed the profile's `auth.json` from each host. Proximal's profile daemon and
updater stopped. The active Cairn watcher and Swarm subscription map, shell
alias, host monitor and installers no longer select that account.

The public quota collector had kept serving the retired profile's last
observation after its login started returning 401. `agent-usage` commits
`0fa9c49` and `aea2161` removed the collector and fixed the loading count.
A browser at `https://usage.harm.org/` displayed 5/5. Both public quota APIs
reported Claude, Claude Harm, Codex, Codex Harm and Gemini healthy.
`token-dashboard` commit `d347b60` reads historical usage from the archive.
The first completed post-move ingest preserved the previous total of
26,835,805,460 tokens for that account. The fleet skill installer fix is
`skillpack` commit `bebb723`.

Iris, VNA, Peecee Windows and Enceladus had no profile in the checked user
homes. The former GCP gate and its disk were deleted in October. Liminal and
Truck PC could not be reached for a live check. Neither appears among the
recorded mirror destinations.

## 2026-12-08 — Symposium 0.7.0 installed with global agent hooks

- Cause: the owner asked to install Symposium from
  <https://symposium.dev/install.html> and chose global hook registration.
- `cargo install symposium --locked` (crates.io 0.7.0, build tree under
  `~/.cache`, removed afterwards) put `symposium`, `cargo-agents` and
  `symposium-pm-cargo` in `~/.cargo/bin`. Added the link
  `~/.local/bin/symposium` so the hook rows resolve under the systemd user
  manager PATH.
- `symposium init --hook-scope global` ran once for each profile set. It wrote
  `~/.symposium/config.toml` (agents antigravity, claude, codex, opencode; all
  defaults, `auto-update = "on"`) and added hook rows to
  `~/.claude/settings.json`, `~/.claude-harm/settings.json`,
  `~/.codex/hooks.json`, `~/.codex-harm/hooks.json` and
  `~/.gemini/config/hooks.json`. OpenCode gets skills only.
- Checked: each file parses, keeps mode 600 and every earlier hook command;
  the five hook events exit 0 in a non-Rust and a Rust project; the removal
  procedure gives back the pre-install files. Pre-install copies are in
  `~/.local/state/symposium/pre-install-20261208/`.
- Open: Codex skips the new rows until the owner trusts them in `/hooks`.
- Found later the same day: when a session's working directory is inside a
  crate, Symposium runs `cargo metadata` without `--locked`, and cargo rewrites
  a `Cargo.lock` that is not in its generated form. In cairn that is
  `rust/semantic-backend/Cargo.lock` and `rust/semantic-text/Cargo.lock`. The
  live cairn tree was not changed (checked on a copy).
- Record: [`config/symposium/README.md`](config/symposium/README.md).

## 2026-12-08 — llama-27b: 262144 context, model reported as qwen4-35b-a3b

- Cause: the owner asked to raise the Qwen4 trial's context to 262144 and to
  fix the reported model name (it was still `qwen3.8-27b`).
- `/etc/systemd/system/llama-27b.service.d/override.conf`: `-c 262144`,
  `--alias qwen4-35b-a3b`. Restarted under a gpu-fleet lease.
- gpu-fleet migration `016_proximal_qwen4_moe.sql` applied (declared
  `served_model`/`probe_model`). `/etc/systemd/system/missive-enrich.service`
  reinstalled from `~/git/missive` with `--model qwen4-35b-a3b`.
- Checked: `/v1/models` id `qwen4-35b-a3b`, `n_ctx` 262144, 22.05 GiB VRAM
  used, slot routable as `qwen4-35b-a3b` at epoch 13, a leased request sent
  with the old model name answers correctly.

## 2026-12-07 — llama-27b serves Qwen4-35B-A3B IQ3_S (trial); Magnitude removed

- Cause: the owner asked to run the Qwen4 MoE model "for a bit" in place of the
  27B after the same-day benchmark, and to remove Magnitude and its model.
- `/etc/systemd/system/llama-27b.service.d/override.conf`: model
  `Qwen4-35B-A3B-GSQ-RCO-IQ3_S`, `--temp 1.0`, `--alias
  qwen4-35b-a3b,qwen3.8-27b`; previous file kept as
  `override.pre-qwen4-20261207`. Restarted under a gpu-fleet lease.
- Checked: `/health` ok, 19.3 GiB VRAM used, `enable_thinking:false` and
  `reasoning_effort:"off"` give zero reasoning tokens, a tool call parses,
  the gpu-fleet slot is routable (still named `qwen3.8-27b`).
- Removed `~/.magnitude` (44 GB, including the NVFP4 model) and the Magnitude
  PATH blocks in `~/.bashrc` and `~/.profile` (copies of both files from before
  the edit: `~/.cache/bashrc.pre-magnitude-removal`,
  `~/.cache/profile.pre-magnitude-removal`).
- Details and revert: `config/llama/README.md`, "Serving trial".

## 2026-12-07 — RF toolchain for the antenna repo; NanoVNA serial port access

- Cause: the owner asked for antenna design tooling in `~/git/antenna`
  (`halbritt/antenna`) and named the NanoVNA-H4 as the instrument.
- apt: `nec2c`, `gmsh`, `splat`, `voacapl`, `atlc`, and openEMS build
  dependencies (`build-essential cmake libhdf5-dev libboost-all-dev
  libtinyxml-dev zlib1g-dev libcgal-dev libfparser-dev python3-venv
  python3-dev`). `libvtk9-dev` was tried and could not be installed (unmet
  dependencies); nothing was removed.
- openEMS built from openEMS-Project master (openEMS `39529db`, CSXCAD
  `73188ec`) into `~/opt/openEMS`, Python modules in `~/.venvs/openems`,
  source in `~/.cache/build/openEMS-Project`. `makeitshfbc` created
  `~/itshfbc` for voacapl.
- udev: `/etc/udev/rules.d/70-nanovna.rules` added (group `plugdev`, symlink
  `/dev/nanovna`); see `config/nanovna/README.md`. Checked: `/dev/nanovna`
  is readable and writable by `halbritt` without `sudo`.
- One apt run blocked on a needrestart "Pending kernel upgrade" dialog; the
  dialog process was killed after the packages had installed, and
  `dpkg --audit` was clean afterwards.
- Tool list and checks: `~/git/antenna/AGENTS.md`, `scripts/check_tools.py`.

## 2026-12-06 — rsp-hub: Frank may start a conversation on the board (owner's word)

- Cause: the owner said "switch on frank starts" to the campaign lead at about
  17:20 PST (ticket RESPEAKER-58; built and deployed since 2026-12-04, off
  until he said so).
- 17:21 PST: five lines added to `~/.config/rsp-hub/env` (copy of the file
  before the change: `env.before-frank-start`): `HUB_FRANK_START=1`,
  `HUB_FRANK_START_QUIET=22:00-07:00`, `HUB_FRANK_START_AT_HOME=1`,
  `HUB_FRANK_START_GAP_S=600`, `HUB_FRANK_START_PER_DAY=6`. These are the
  limits he chose on 2026-12-04 (none in the night hours, only when he is at
  home, at least 10 minutes apart, at most 6 a day). rsp-hub restarted with no
  session open (the last one closed at 17:20:34).
- Checked in the hub journal: the start line now ends `Frank starts on`, then
  `Frank starts: attending the bridge`; the bridge subscription is active; the
  Home Assistant integration and the board reconnected. No start was sent as a
  test.
- To undo: `cp -p ~/.config/rsp-hub/env.before-frank-start ~/.config/rsp-hub/env`
  (or set `HUB_FRANK_START=0`) and restart rsp-hub with no session open.

## 2026-12-06 — rsp-hub updated to respeaker 74281d1 (named HomeControl size limits; the integration client's connect and disconnect are logged)

- Cause: ticket RESPEAKER-72, a follow-up to the RESPEAKER-71 repair. The hub's
  resolver held its size limits as bare numbers, and the hub did not log when
  the Home Assistant integration's client connected or disconnected. Landed as
  respeaker `74281d1` through the reviewer (763 passed). Hub only; the board's
  assistant is unchanged at `2f8640b`.
- 17:10 PST: `~/.local/bin/rsp-hub` replaced from respeaker `74281d1` (SHA-256
  begins `8bef7de1`; the earlier file, `2f8640b`, is kept as
  `rsp-hub.2f8640b`), rsp-hub restarted with no session open (the last one
  closed at 17:05). Same start line (`home on; ha_bridge on; Dot off; wake
  unwatched; Frank bridge on, Cairn fallback off; Frank starts off`); the
  bridge subscription is still active.
- Checked in the hub journal: `client ha-rsp-voice connected` one second after
  the start (the new log line; the integration came back by itself) and
  `client rsp-assistant connected, takes starts` one second later. Nothing was
  changed on the board or on the appliance.
- To undo: `install -m 755 ~/.local/bin/rsp-hub.2f8640b ~/.local/bin/rsp-hub`
  and restart rsp-hub.

## 2026-12-06 — clear the root filesystem low-space alert

The root filesystem fell below the 15% available-space warning threshold on
December 3 at 18:58 PST. On December 6, pruning unused Docker build cache and
cleaning downloaded APT packages increased available space on the root LV from
268.2 GiB to 309.6 GiB (14.65% to 16.92%). vmalert reported the rule inactive
at 16:49 PST. Docker still had 24 running containers.

The July Striatum NVR builder also reported 28.57 GB of pruned build cache.
Its BuildKit volume is a ZFS bind mount, so that figure is separate from the
root filesystem recovery. Check the mount behind each BuildKit volume before
using its reclaimable total to estimate space on root.

## 2026-12-06 — rsp-hub and the board's assistant updated to respeaker 2f8640b (home questions find devices outside the board's room)

- Cause: in the owner's trial at 12:17 PST the voice said there were no climate
  devices and could not check a lock he named (hub log: `query climate/- (0):
  not_found`, `query lock/- (0): not_found`). Both were defects in the hub's
  resolver, not in Home Assistant. Ticket RESPEAKER-71; repair landed as
  respeaker `2f8640b` through the reviewer (761 passed).
- 13:10 PST: `~/.local/bin/rsp-hub` replaced from respeaker `2f8640b` (SHA-256
  begins `768fe571`; the earlier file, `3a26562`, is kept as
  `rsp-hub.3a26562`), rsp-hub restarted with no session open. Same start line
  (`home on; ha_bridge on; Dot off; wake unwatched; Frank bridge on, Cairn
  fallback off; Frank starts off`); the bridge subscription is still active.
- 13:12 PST: the board's `/usr/local/bin/rsp-assistant` replaced from respeaker
  `2f8640b` (SHA-256 begins `010e3e40`; the earlier file, `8231c6d`, is kept on
  the board as `rsp-assistant.8231c6d`), `rsp-assistant` restarted with no
  session open; no board reboot. It waits for the wake name again, no warnings,
  and the hub logs `client rsp-assistant connected, takes starts`.
- Checked through the hub with read-only requests: climate with no room named
  now lists the home's three climate devices with their rooms and temperatures;
  a lock question with a name that matches nothing says so and gives the state
  of the home's one lock; fan and humidifier questions answer. The Home
  Assistant integration came back by itself after the hub restart (board shown
  online, state idle). Nothing was changed on the appliance.
- To undo: `install -m 755 ~/.local/bin/rsp-hub.3a26562 ~/.local/bin/rsp-hub`
  and restart rsp-hub; on the board `sudo install -m 755
  /usr/local/bin/rsp-assistant.8231c6d /usr/local/bin/rsp-assistant` and
  restart rsp-assistant.

## 2026-12-06 — install dfu-util for NanoVNA-H firmware backup and flashing

Installed Ubuntu's `dfu-util` package (`0.11-3build1`, `amd64`) via `sudo -n apt-get update && sudo -n apt-get install -y dfu-util` to support full-flash STM32F072xB readback and DFU firmware flashing for the NanoVNA-H (`/dev/ttyACM0`, `0483:5740` / DFU `0483:df11`). Verified `dfu-util --version` (`dfu-util 0.11`). No udev rule was added; DFU and serial access use `sudo -n`.

## 2026-12-05 — rsp-hub: the bridge for the Home Assistant integration turned on (wave B, hub side)

- 10:05 PST: a new sign-in token for the Home Assistant integration was made in
  `~/.config/rsp-hub/ha-client-token` (mode 600, random, not the board's
  token), and `HUB_HA_CLIENT_TOKEN_FILE` now names it in `~/.config/rsp-hub/env`
  (copy before the change: `env.before-ha-bridge`). rsp-hub restarted with no
  session open (binary unchanged, respeaker `3a26562`). Start line: `home on;
  ha_bridge on; Dot off; wake unwatched; Frank bridge on, Cairn fallback off;
  Frank starts off`. The hub now accepts a second kind of client,
  `ha-rsp-voice`, on its existing LAN listener, only with that token. Room
  sensors stay off (`HUB_HA_ROOM_SENSORS` not set); starts from Home Assistant
  are refused 22:00 to 07:00 (default).
- Not done yet: the integration itself (`ha/custom_components/rsp_voice`) is
  not on the Home Assistant appliance. Home Assistant gives agents no way to
  write into `custom_components/`, so the owner copies the files; the backup,
  the restart of Home Assistant and the setup follow. Until then nothing
  connects with the new token.
- Checked before: the integration at `3a26562` was loaded in a real Home
  Assistant core 2026.11.3 (the appliance's version) in a scratch environment
  against a throwaway hub and a stand-in board: setup form, wrong token
  refused, 9 entities, mute, chime, model and volume controls, and a clean
  board disconnect all worked.

## 2026-12-04 — Hub and board updated for Home Assistant control by voice (wave A, on)

Respeaker commit `8231c6d` (RESPEAKER-61, 62, 64, 65 and 66) was deployed to the
hub and then the board while both journals showed no open session (the last one
closed at 21:51 PST). The bridge is unchanged.

- 23:53 PST: `~/.local/bin/rsp-hub` replaced (SHA-256 begins `be031a84`; the
  earlier file is kept beside it as `rsp-hub.57fb985`). Two lines were added to
  `~/.config/rsp-hub/env` (copy before the change: `env.before-home`):
  `HUB_HOME=1` and `HUB_HOME_AREA` set to the board's room. rsp-hub restarted.
  Start line: `home on; ha_bridge off; Dot off; wake unwatched; Frank bridge on,
  Cairn fallback off; Frank starts off`. The Home Assistant bridge for the
  custom integration stays off: `HUB_HA_CLIENT_TOKEN_FILE` is not set.
- 23:55 PST: the board's `/usr/local/bin/rsp-assistant` replaced (SHA-256 begins
  `69b9d0e1`; the earlier file is kept beside it as `rsp-assistant.57fb985`),
  `rsp-assistant` restarted with 0 warnings. The hub logged `client
  rsp-assistant connected, takes starts`.

Checked through the hub with a read-only client: the lock status was read;
an unlock and an automation change were refused by the hub's gate before any
call to Home Assistant. Found: the first Home Assistant call after the hub's
connection was idle for more than about 5 s fails once (`RemoteDisconnected`),
then the next succeeds. It also makes the first agent fail at each hourly
gather. Ticket RESPEAKER-69; the hub is redeployed when the fix lands. Not
checked: spoken commands (the owner's trials, RESPEAKER-66). Home Assistant
itself was not changed or restarted.

- 2026-12-05 00:22 PST: `~/.local/bin/rsp-hub` replaced from respeaker commit
  `3a26562` (RESPEAKER-69, the fix for the failure above; SHA-256 begins
  `ec70fbf8`; the earlier file is kept as `rsp-hub.8231c6d`), rsp-hub restarted
  with no session open. Same start line. Checked through the hub with read-only
  requests at once, after 9 s, after 25 s and after 3 s: all answered (25 to
  74 ms), no `RemoteDisconnected` in the log.

## 2026-12-04 — Bridge, hub and board updated for a conversation that Frank starts (still off)

Respeaker commit `57fb985` (RESPEAKER-54, 55 and 56) was deployed in the order
bridge, hub, board, each while the hub and board journals showed no open
session (the last one closed at 20:24 PST).

- 21:49 PST: `~/.local/bin/rsp-frank-bridge` replaced (SHA-256 `22ff68a8…f64992`,
  before `a8e5c777…`), `rsp-frank-bridge-tunnel.service` restarted. It logged
  `waiting for ChatGPT and the hub; 1 active subscription`, until 2026-12-05
  15:38 PST, and the tunnel health check passed with a control-plane poll. The
  bridge now offers Frank a second tool, `speak`. No setting changed.
- 21:49 PST: `~/.local/bin/rsp-hub` replaced (SHA-256 begins `0796d1f6`, before
  `50f6d8da`), rsp-hub restarted. Start line: `Dot off; wake unwatched; Frank
  bridge on, Cairn fallback off; Frank starts off`. `~/.config/rsp-hub/env` was
  not changed: `HUB_FRANK_START` is not set, so no start reaches the board and
  every `speak` gets "the speaker cannot be reached right now".
- 21:50 PST: the board's `/usr/local/bin/rsp-assistant` replaced (SHA-256 begins
  `fb451d26`; the earlier file is kept beside it as `rsp-assistant.0f2be28`),
  `rsp-assistant` restarted with 0 warnings. The hub logged `client
  rsp-assistant connected, takes starts`.

- 22:25 PST: the bridge replaced once more from respeaker commit `ff2d717`
  (RESPEAKER-57 adds one sentence on `speak` and `re` to its initialize
  instructions; SHA-256 begins `886d4cac`), service restarted with no request in
  flight. Same start line, subscription kept, health check passed. Hub and
  board are unchanged between `57fb985` and `ff2d717`.

Checked after the first deploy: one built-in general question through
`rsp-frank-trial` was answered in 11.2 s (bridge accepted it in 0.4 s). Not
checked: `speak` itself, which needs `HUB_FRANK_START=1` and the owner's steps
in ChatGPT (RESPEAKER-58). To undo: install the files from respeaker commit
`0f2be28` (bridge and hub are unchanged between `8b98e1a` and `0f2be28`) and
restart the same units; on the board, install `rsp-assistant.0f2be28`.

## 2026-12-04 — Turn off the hub's background requests to Frank through Cairn

The owner confirmed that the background requests should go too ("yes, turn off
the background requests through cairn too"). At 17:55 PST `HUB_DOT=1` became
`HUB_DOT=0` in `~/.config/rsp-hub/env` (previous file kept beside it as
`env.pre-dot-off-20261204`) and rsp-hub was restarted with no session open. It
logged `Dot off; wake unwatched; Frank bridge on, Cairn fallback off`, the
bridge subscription as active until 2026-12-05 15:38 PST, and the board's
client connected again 2 s later. The hub now uses Cairn for nothing: Frank is
reached through rsp-frank-bridge only, and the hub no longer watches the Cairn
wake subscription. To undo: restore the kept file and restart rsp-hub.

## 2026-12-04 — Turn off the Cairn fallback for voice requests to Frank

The owner does not want Cairn used for voice requests to Frank ("I simply don't
want to use cairn for this purpose"). At 16:05 PST `HUB_FRANK_FALLBACK=0` was
added to `~/.config/rsp-hub/env` and rsp-hub was restarted with no session
open. It logged `Frank bridge on, Cairn fallback off`. A request the bridge
cannot take now fails with the hub's fixed sentence and is not sent through
Cairn. The hub's passive Dot requests during a session (`HUB_DOT=1`) still use
Cairn; the owner has been asked whether to turn those off too.

## 2026-12-04 — Switch rsp-hub to Frank's voice bridge

Frank subscribed to `voice.requested` at 15:38 PST (the owner connected the
ChatGPT plugin), and the bridge logged the subscription as active for 24 h. At
15:42 PST `HUB_FRANK_BRIDGE=$XDG_RUNTIME_DIR/rsp-frank-bridge/hub.sock` was
added to `~/.config/rsp-hub/env` (previous file kept beside it as
`env.pre-bridge-20261204`) and rsp-hub was restarted while no session was open.
It logged `Frank bridge on, Cairn fallback on` and the active subscription.
Live trials from Plane ticket RESPEAKER-44, five requests each: with 20 s
between requests the bridge median was 32.3 s (5 of 5 answered) and the Cairn
path 16.6 s (0 of 5 answered); with 60 s between requests the bridge median was
8.0 s (5 of 5 answered) and the Cairn path 12.6 s (0 of 5 answered). The bridge
accepted every request in 0.3 to 0.4 s; the slow answers at 20 s spacing came
on both paths. With the tunnel service stopped the hub logged the fallback and
asked through Cairn. Each bridge request had one answer, and the bridge's log
and state directory held none of the words. The tunnel service was stopped
twice for the fallback trials and is active again with the subscription
reloaded. To undo: restore the kept file and restart rsp-hub.

## 2026-12-04 — Install Frank's voice bridge tunnel

The owner asked for a direct connection from the ReSpeaker voice assistant to
Frank and created a second OpenAI tunnel for it. At 13:31 PST
`rsp-frank-bridge-tunnel.service` (user unit) started the tunnel client with
`rsp-frank-bridge` from respeaker commit `5b5d5f3` as its stdio child. The
service was active with no restarts, the health check passed after the first
30 s long poll, and the bridge logged `waiting for ChatGPT and the hub; no
active subscription`. It opens no network port. rsp-hub was restarted at 13:27
PST from the same commit with `HUB_FRANK_BRIDGE` unset, so voice requests still
take the Cairn path. Pending on the owner's side: the ChatGPT plugin and Frank's
subscription. The [bridge record](config/rsp-frank-bridge/README.md) has the
installed files, operation and how to turn it off.

## 2026-12-04 — Deploy OpenUI report viewer

The requested OpenUI trial serves tailnet reports on port 8788. Its first report uses the kayak v18 promotion record. The [deployment notes](config/openui/README.md) record the renderer pin, verification, and withdrawal command.

## 2026-12-04 — Enable MCP Events on Frank's private Cairn tunnel

Two ReSpeaker voice requests expired without a claim, including one with a
five-minute window. At 08:08 PST the dedicated messaging child moved to Cairn
`93da2e77` with a private subscription directory. Only
`cairn-frank-tunnel.service` was restarted. The resident agent directory showed
Frank online with its original inbox and a new execution. The running child
matched the pinned executable, both health endpoints returned 200, and the
client reported a successful OpenAI control-plane poll.

The installed tunnel client passed event and tool discovery using the new
binary on a disposable Unix socket. Cairn passed `make test`, `make check`
and the focused MCP Events race tests. Infra passed `mise run test` (162 run,
10 skipped) and its repository validator. At deployment, the owner-side
subscription and publish-to-completion timing were pending. The
[Frank runbook](config/cairn/frank-tunnel.md) records subscription and rollback.

## 2026-12-03 — Restore Striatum supervision wake notices

The four-hour check timer was enabled but every publication since November 25
16:00 failed with Cairn INVALID_REQUEST (missing notice action). Added the
required action, summary and supersession topic; recorded the existing script
and units in `config/striatum-next/`. The root had missed two engineering
rulings while Talos repeatedly observed the same blocked graph. Timer liveness
was incorrectly treated as evidence of supervision.

Validation: `mise run test` passed (152 passed, 10 opt-in host checks skipped),
and infrastructure validation passed. The installed service then succeeded and
published event `727fb65c-493c-4235-a3eb-69524a28e847` to root2771 with
the required fields; handling and productive progress are separate checks.


## 2026-12-02 — Swarm view on a public address: swarm.harm.org

- The owner asked for a publicly reachable address of the swarm view. cairn `9544a2e8` adds a public door; installed as `~/.local/bin/cairn` by rename at 17:23 PST (from `2046de3a`; only that commit between them). Previous binary: `/nvr/archive/cairn/backups/swarm-9544a2e8/cairn.previous` (SHA-256 prefix `10c4ab3f3111`).
- `cairn-swarm.service` flags: `--public-socket %t/cairn-swarm/public.sock --public-origin https://swarm.harm.org`. Sign-in there only with the token in `~/.local/share/cairn/swarm-public.token` (separate from the loopback token); a wrong token answers after one second. The loopback and tailnet doors are unchanged (loopback 200, tailnet 403 from this host as designed).
- Cloudflare tunnel ingress: `swarm.harm.org` to that socket, in both configs; `cloudflared.service` restarted at 17:23:57. Checked from outside: page 200, API without a session 401, wrong token 401, foreign origin 403; signed in with the link at 1280 and 390 px, live stream. Other hostnames still answer.
- Cloudflare Access was the first choice but Zero Trust is not enabled on the account; the code supports adding it later (`--access-team`, `--access-aud`, `--access-email`).
- Back: remove the two `--public-*` flags from the drop-in and the `swarm.harm.org` ingress rule, reinstall both, restart both units.

## 2026-12-02 — Live quota and token usage on Capacity

At 02:38 PST proximal installed Cairn `0b739e57` (SHA-256 prefix `c8d4c046830d`), installed the six-account subscription map and restarted `cairn-swarm.service`. The API process continued at `f09e8171` on schema 98. Capacity reads the local quota and daily token services independently. It lists agents whose subscription could not be identified. Plant shows the quota window with the least remaining allowance.

At 1280 × 800, the live Plant and Capacity pages measured 1459 and 2545 px tall. At 390 × 844 they measured 2226 and 3312 px. Both fit the viewport width and displayed the quota on the first phone screen. Capacity showed six subscriptions and 626,905,430 tokens since midnight UTC at the first read. Shift showed two real landings and zero completed assignments or settled decisions in each of the 8-, 24- and 168-hour windows, matching a direct database count.

To restore the prior flags and binary, run the following as the service user. The prior flags do not reference the subscription map.

```sh
backup=/nvr/archive/cairn/backups/swarm-0b739e57
install -m 0644 "$backup/flags.previous" ~/.config/systemd/user/cairn-swarm.service.d/flags.conf &&
  install -m 0755 "$backup/cairn.previous" ~/.local/bin/cairn.rollback &&
  mv -f ~/.local/bin/cairn.rollback ~/.local/bin/cairn &&
  systemctl --user daemon-reload &&
  systemctl --user restart cairn-swarm.service
```

## 2026-12-02 — Shift history for ledger changes and trunk landings

At 02:19 PST proximal installed Cairn `f09e8171` (SHA-256 prefix `d7864619a9d4`) and restarted the API and Swarm view. The managed database advanced from schema 96 to 98. Migration 097 records ledger status changes. Migration 098 accepts successful trunk landings from the dedicated `git-land` profile. The API and the Swarm process both reported the installed revision. The hosted profile reconnected to the API.

The previous API, CLI and Swarm flags are in `/nvr/archive/cairn/backups/swarm-capacity-shift-20261202/`. To roll back the application, run the following as the service user. The API previously ran a different binary from the installed CLI and Swarm view.

```sh
backup=/nvr/archive/cairn/backups/swarm-capacity-shift-20261202
mv ~/.local/share/cairn/event-profiles/git-land.token "$backup/git-land.token.disabled"
install -m 0755 "$backup/api.previous" ~/.local/bin/cairn.rollback &&
  mv -f ~/.local/bin/cairn.rollback ~/.local/bin/cairn &&
  systemctl --user restart cairn-api.service
go version -m "/proc/$(systemctl --user show -p MainPID --value cairn-api.service)/exe" | grep 'vcs.revision=ed747c8e'
install -m 0755 "$backup/cairn.previous" ~/.local/bin/cairn.rollback &&
  mv -f ~/.local/bin/cairn.rollback ~/.local/bin/cairn &&
  systemctl --user restart cairn-swarm.service
```

The rollback retains recorded history. To pause the ledger journal as well, run `ALTER TABLE cairn.campaign_ledger_item DISABLE TRIGGER campaign_ledger_transition` in the managed database. Use `ENABLE TRIGGER campaign_ledger_transition` on the same table to resume recording. Move the saved token back to its original path when reenabling landing notices.

## 2026-12-02 — Swarm inbox, browser tabs and agent attribution

At 01:29 PST proximal installed Cairn `b71a734e` (SHA-256 prefix `b318e44de897`) and restarted `cairn-swarm.service`. CAIRN-936 through CAIRN-940 are active. The code landed in `ae127350`. The release uses the existing database schema.

At 1280 and 390 px, a signed-in browser opened all seven screens at once. The seventh showed a snapshot and acquired a live connection after other tabs closed. Plant showed five requests from online senders and retained all 169 in its total. The stopped station for agent-2445 offered two message reads. Shift linked 17 stop records over seven days, and the directory identified two agents sharing a Herdr pane. No live message body was opened. The disposable browser fixture verified opening and clearing the body. The full integration suite and `make check` passed. The service answered on loopback, and the tailnet endpoint refused this host as configured.

To roll back the binary and restart the view, run:

```sh
install -m 0755 /nvr/archive/cairn/backups/swarm-b71a734e/cairn.previous ~/.local/bin/cairn.new &&
  mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn &&
  systemctl --user restart cairn-swarm.service
```

## 2026-12-01 — Swarm view: the owner can cancel one pending request, also to a stopped agent

- cairn binary `39a53e6f` installed as `~/.local/bin/cairn` by rename at 16:50 PST (from `d2e364be`; swarm view code, tests and documents only, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic. A read-only look at nine screens at 1280 and 390 px found status 200, no page error and no overflow; no action was used on the live page.
- The owner's requirement of 2026-12-01 ("In the future I should be able to cancel a request"): "Cancel this request" is in the detail of a "Stopped" row of Needs you and on the inbox of the recipient, also on the record of a stopped session. It cancels exactly one delivery of kind request with the existing operator cancellation (code `operator_cancelled`), after a preview; a notice and every other delivery of that inbox stay as they are. It does not use `stopped-inbox-expire`.
- Previous binary: `/nvr/archive/cairn/backups/swarm-39a53e6f/cairn.previous` (SHA-256 prefix `7b24f42018e2`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-39a53e6f/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-12-01 — Swarm view: the owner's Station actions for agents in no campaign, and Reply (CAIRN-919)

- cairn binary `d2e364be` installed as `~/.local/bin/cairn` by rename at 15:55 PST (from `1b12a8fe`; swarm view code, tests and documents only, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic. A read-only look at nine screens at 1280 and 390 px found status 200, no page error and no overflow; no action was used on the live page.
- Under the owner's decision 3 of 2026-11-30, Station now lets the owner write to an agent in no campaign, replace the owner's own pending notice to it, cancel one delivery after a preview and cancel a registered wait. The owner can reply to a request addressed to the owner from Station and from Needs you; the reply names the request as its cause and does not acknowledge it. An open ledger decision that the owner owns reads "waiting on decision from owner". These are the first writes of the page for agents outside a campaign; each is checked by the server at the time of the action.
- Previous binary: `/nvr/archive/cairn/backups/swarm-d2e364be/cairn.previous` (SHA-256 prefix `efd71c8787d9`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-d2e364be/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-12-01 — Swarm view: agent directory, linked agent IDs, record of a stopped agent (CAIRN-935)

- cairn binary `1b12a8fe` installed as `~/.local/bin/cairn` by rename at 14:29 PST (from `42dbd2b8`; between the two, trunk changed swarm view code, tests, documents, the Makefile and `mise.toml` test tasks only; read-only store reads, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic. A read-only look at nine screens at 1280 and 390 px found status 200, no page error and no overflow.
- The page has a new screen `/agents`, "Agents": every online agent with line, model, harness, host and Herdr pane, a search, and links to its Station, inbox and message control. Every agent ID on any screen is a link to that agent's Station. The Station of a stopped or offline session shows its record: last reported identity and a read-only inbox (held, queued, the newest 20 ended deliveries, with how each ended). Capacity names the agents of each context group. The phone navigation has five destinations on one line.
- Previous binary: `/nvr/archive/cairn/backups/swarm-1b12a8fe/cairn.previous` (SHA-256 prefix `4d804107cffb`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-1b12a8fe/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: the earlier page is retired, `/classic` redirects (CAIRN-916 part B)

- cairn binary `42dbd2b8` installed as `~/.local/bin/cairn` by rename at 17:52 PST (from `15327e5f`; swarm view code, tests and its document only, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- The earlier page is deleted with its assets and routes (`/api/swarm/landing`, `campaign`, `panes`, `action/*`, `event`, the campaign stream): they answer 404 to a signed-in reader. `/classic` redirects to Plant and `/classic?campaign=NAME` to that campaign's Line; the token link still signs in. The coordinator-lineage history, former-member details and inactive campaign snapshots that only the earlier page showed are retired with it (the owner's decision). The six screens are Plant `/`, Needs you, Line, Station, Capacity and Shift activity. The browser now receives the context window source only when it changes.
- Previous binary: `/nvr/archive/cairn/backups/swarm-42dbd2b8/cairn.previous` (SHA-256 prefix `959648dee68a`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-42dbd2b8/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: message bodies with a Git commit ID are shown (CAIRN-916)

- cairn binary `15327e5f` installed as `~/.local/bin/cairn` by rename at 16:10 PST (from `6a043dc4`; swarm view code and tests only, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- Line, Station and Needs you withheld a whole message body when it held a full Git commit ID (14 of the newest 30 messages of one campaign Line); the earlier page at `/classic` showed them. Now a full object ID that local Git confirms as a commit of the configured repository passes the generic long-token check (one `git cat-file --batch-check` per opened message, 1 s limit, any failure withholds). Every other forbidden value still withholds the whole field.
- Previous binary: `/nvr/archive/cairn/backups/swarm-15327e5f/cairn.previous` (SHA-256 prefix `8f369152daf0`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-15327e5f/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: message read on Line, write to the lead, held work on Station (CAIRN-916 part A)

- cairn binary `6a043dc4` installed as `~/.local/bin/cairn` by rename at 15:53 PST (from `60bed817`; swarm view code and tests only, read-only store reads, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- Before the page that was there before is removed, the new screens gained what only it had and the design names: a message of a Line can be opened, a campaign Line can write to the campaign's lead role, and a Station lists every ledger item the agent holds and its open outgoing deliveries. The earlier page is still at `/classic`.
- Previous binary: `/nvr/archive/cairn/backups/swarm-6a043dc4/cairn.previous` (SHA-256 prefix `6dada576969b`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-6a043dc4/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: Shift activity page live (CAIRN-914)

- cairn binary `60bed817` installed as `~/.local/bin/cairn` by rename at 15:17 PST (from `d763548f`; swarm view code and tests only, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- The page now has `/shift`, "Shift activity": replies, starts, handoffs, the owner's writes, and the stops and compactions that hooks reported, for 8 hours, 24 hours or 7 days. The context window scan now runs once a minute while only Plant or Needs you is open and every 15 s for the detailed pages (about 200 ms of CPU per scan with 21 sessions).
- Previous binary: `/nvr/archive/cairn/backups/swarm-60bed817/cairn.previous` (SHA-256 prefix `6c0f232f6887`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-60bed817/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: Capacity page live (CAIRN-913)

- cairn binary `d763548f` installed as `~/.local/bin/cairn` by rename at 14:52 PST (from `1c6a036b`; swarm view code and tests only, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- The page now has `/capacity`, "Capacity": who is low on context room by name, and how the rest stands by band; Plant shows its figure. Quota reads "not available". While any page of the view is open, the context window scan of the transcripts runs every 15 s (before: only for the present page, Line and Station).
- Previous binary: `/nvr/archive/cairn/backups/swarm-d763548f/cairn.previous` (SHA-256 prefix `b46bde4092dd`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-d763548f/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: Station page live (CAIRN-912)

- cairn binary `1c6a036b` installed as `~/.local/bin/cairn` by rename at 14:17 PST (from `ad25a726`; swarm view code and tests, the nested commit gate in `core/commit_gate.go`, optional pane names in `internal/lifecycle/wake`; no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- The page now has `/agent/agent-N`, "Station": one screen for one agent, with what it works on, its deliveries, requests, waits, messages, context room and pane. For a campaign member it offers the present page's actions (write, replace my notice, cancel a delivery, cancel a wait); for other agents the controls say why they are not available. While a Station is open the pane reader makes two more Herdr list calls per scan.
- Previous binary: `/nvr/archive/cairn/backups/swarm-1c6a036b/cairn.previous` (SHA-256 prefix `1440ca7de976`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-1c6a036b/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: Line page live (CAIRN-911)

- cairn binary `ad25a726` installed as `~/.local/bin/cairn` by rename at 13:29 PST (from `ece8ca66`; swarm view code, its tests and `docs/swarm-view.md`, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- The page now has `/line/ID`, "Line": one screen for a campaign, a project or the agents with no project, with who works on what, open requests and context room. `/?campaign=NAME` opens that campaign's Line; the page that was there before stays at `/classic` and `/classic?campaign=NAME`.
- Previous binary: `/nvr/archive/cairn/backups/swarm-ad25a726/cairn.previous` (SHA-256 prefix `c049befc8a55`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-ad25a726/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: Needs you page live (CAIRN-910)

- cairn binary `3be680df` installed as `~/.local/bin/cairn` by rename at 12:44 PST (from `cd1d0303`; swarm view code, its tests and `docs/swarm-view.md`, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- The page now has `/needs`, "Needs you": one list of what waits for the owner, gates first, with the detail of a row and the acknowledgement of a message to the owner. Plant at `/` links to it and shows its count. The page that was there before stays at `/classic`.
- Two page fixes followed the same way, `e865b774` at 12:53 PST and `ece8ca66` at 13:00 PST: Plant and Needs you say "Waiting for the first read" in the first seconds after a load, where they said "Not readable: store" although the store was readable. Their previous binaries: `/nvr/archive/cairn/backups/swarm-e865b774/cairn.previous` (`4172576e8bed`, the `3be680df` build) and `/nvr/archive/cairn/backups/swarm-ece8ca66/cairn.previous` (`93488ad65ea9`, the `e865b774` build).
- Previous binary: `/nvr/archive/cairn/backups/swarm-3be680df/cairn.previous` (SHA-256 prefix `89708dc1586c`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-3be680df/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Swarm view: Plant page live (CAIRN-909)

- cairn binary `cd1d0303` installed as `~/.local/bin/cairn` by rename at 11:39 PST (from `ed747c8e`; swarm view code and one test, no schema change). Only `cairn-swarm.service` was restarted. Loopback answered 200, the tailnet address answered 403 from this host as designed, and the journal showed no panic.
- The page at `/` is now Plant, the first screen of the factory control room: every agent counted once, by line and by state. The page that was there before is at `/classic`, linked from Plant as "Present page".
- Previous binary: `/nvr/archive/cairn/backups/swarm-cd1d0303/cairn.previous` (SHA-256 prefix `502840eddc41`). Back: `install -m 0755 /nvr/archive/cairn/backups/swarm-cd1d0303/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-30 — Watch regional C4D Spot quota

The owner requested a worldwide incremental quota watcher for OpenFOAM.
Proximal runs the [GCP quota watcher](../../providers/gcp/c4d-spot-quota/README.md)
hourly under the user manager. It requests quota only.

## 2026-11-30 — Shared mechanical CAD tools

Installed and verified build123d 0.13.0, CadQuery 2.8.0 and SolidCraft 0.52.0. SolidCraft joins daily update-bot maintenance. The llama.cpp CUDA 13.4 toolchain also gained the matching NVML development package.

## 2026-11-30 — Install build123d for mechanical CAD

Installed build123d 0.13.0 in `~/.venvs/build123d` at the owner's request.
The [environment record](config/build123d/README.md) includes the interpreter and dependency pins.

## 2026-11-30 — Retire finished Agy helpers (CAIRN-906)

- Installed Cairn `ed747c8e` into the stable executable paths. Restarted
  `cairn-api.service` at 02:44:10 PST and verified its authenticated build
  identity before restarting `cairn-presence.service` at 02:44:48. Both running
  executables have the clean landed revision. This rollout required no schema
  migration.
- Read-only comparison after two watcher cycles found 29 → 3 online Agy
  registrations. All 26 KILLED helpers retired with `agy_subagent_finished`.
  The three remaining conversations started with explicit user input.
  Claude stayed at 9 and Codex at 8, with fresh heartbeats for all 17. All seven
  deliveries that were pending or leased at baseline retained their state and
  attempt counts through the comparison.
- The API logged zero panic lines. Wake workers 04 and 07 received
  `API_CONNECTION_FAILED` during API shutdown. Systemd restarted each once at
  02:44:15, and both were active during the host check. The scheduler, swarm
  server and other wake workers retained their PIDs.
- The four previous executable copies are under
  `/nvr/archive/cairn/backups/cairn-906-ed747c8ef096/`. The watcher used
  `75517cc5` before the install. The earlier running API was `44eff6ba` and the
  earlier installed CLI was `262cb954`. Restore the watcher first from
  `cairn-lifecycle.running`, then start the API with `cairn.running`. After
  confirming the API executable, restore `cairn.installed` at the stable path
  to recover the pre-rollout disk state as well.

## 2026-11-30 — Monitor per-user inotify headroom (PROXIMAL-16)

The headless Studio launcher and cleanup landed in `3d-printing` commit
`608d472`. A live check found no remaining Studio or Xvfb processes.
Proximal now samples kernel inotify instance counts every minute and warns at
80% of the per-user limit. See the [collector and alert setup](config/observability/README.md#per-user-inotify-headroom-proximal-16).

## 2026-11-29 — Cairn swarm view shows what each session was asked (first line of a prompt)

- **What changed.** `~/.local/bin/cairn` is cairn `262cb954` since 18:14 PST
  (before: `3dc918fe`, kept as
  `/nvr/archive/cairn/backups/swarm-262cb954/cairn.previous`). Only
  `cairn-swarm.service` was restarted. The unit and its flags are unchanged.
- **Why.** The owner allowed the page to show the first line of a prompt
  ("recording my prompt is okay", 2026-11-29, CAIRN-892). Before, 47 of 56
  agent rows said "nothing reported" under "Working on"; now 1 does.
- **New file access of the service.** While a page is open it reads, read-only
  and with no lock, the last 4 MiB of each client's own prompt history:
  `~/.claude/history.jsonl`, `~/.claude-harm/history.jsonl`,
  `~/.codex/history.jsonl`, `~/.codex-harm/history.jsonl` (and any other
  client directory that a Cairn binding names) and
  `~/.gemini/antigravity-cli/history.jsonl`. From the Antigravity
  conversation stores it now also takes the first line of the agent message
  that started a conversation (CAIRN-905).
- **What it keeps.** The first line only, at most 240 characters, with text
  that looks like a credential replaced by `[hidden]`. The lines are in the
  server's memory while a page is open and are dropped when the last page has
  gone. Nothing is written to the store, a log or a file.
- **Measured.** At 18:15 PST the live service gave 62 lines for 63 sessions
  (25 typed, 37 agent message); all 62 equal an independent reading of the
  same files. The tailnet door passed its 12 checks after the restart, and the
  service log has no panic line.
- **Turn it off.** Add `--prompt-lines=false` to `ExecStart` in the unit's
  drop-in and restart the unit. Way back for the binary:
  `install -m 0755 /nvr/archive/cairn/backups/swarm-262cb954/cairn.previous ~/.local/bin/cairn`
  and restart `cairn-swarm.service`.

## 2026-11-29 — Cairn swarm view: every online session has a row, and the context fill of Antigravity sessions is read

- agent-3302, on the owner's verdict and instruction of 2026-11-28 about the page ("wow, that swarm view is shit."; then "fix it", in answer to a note that the page's detail needed a recorded campaign while 98 online sessions were in none). cairn CAIRN-890, CAIRN-902, CAIRN-863.
- cairn binary in `~/.local/bin/cairn`, each time with a restart of `cairn-swarm.service` only and no schema change:
  - 2026-11-28 12:37 PST `9f5caee3`, 12:43 PST `a8c25821`: the landing page leads with what is live; a campaign page has a bounded length (CAIRN-890). Binary before: `98bb7778`, in `/nvr/archive/cairn/backups/swarm-9f5caee3/`.
  - 2026-11-29 01:23 PST `fd004543`: every online session outside a campaign has a member's detail on the landing page (CAIRN-902). Binary before: `/nvr/archive/cairn/backups/swarm-fd004543/` (`a8c25821`).
  - 2026-11-29 02:44 PST `3dc918fe`: the context fill of Antigravity sessions (CAIRN-863). Binary before: `/nvr/archive/cairn/backups/swarm-3dc918fe/` (`fd004543`).
- New read access of the service since `3dc918fe`: for each live Agy session it opens `~/.gemini/antigravity-cli/conversations/SESSION.db` and its `-wal`, read-only, with a reader of its own (no SQLite library, no lock, no file created). It takes token counts, the client's compaction limit, the model name and times. It reads at most 4 MiB for one reading and only while a page is open. Measured with strace on the live stores: 162 opens, all `O_RDONLY|O_NONBLOCK|O_NOFOLLOW|O_CLOEXEC`, and no create, write, rename, unlink or lock call. Details in [config/cairn](config/cairn/README.md#swarm-view).
- Measured: with no page open the live service uses 0.0 CPU-seconds in 20 s. With one landing page open the server process uses about 10% of one core (4.2 CPU-seconds in 42 s on the live service before the reader; 5.3 in 47 s on a private second instance with the reader), plus the database time of the landing read (cairn CAIRN-874).
- Verified 02:45 PST: the live page measures the fill for 94 of 98 online sessions (13 before); three sessions are at or above 90% of their window. The tailnet address passed its 12 sign-in checks after each of the two restarts of 2026-11-29.
- Seen while testing, not changed: the Antigravity client's own processes (`agy` and its `language_server`) open every conversation store in sweeps a few minutes apart. In a passive watch of 170 minutes, 72,476 empty `-wal` files appeared and went beside the 1,322 stores; no store changed.
- Kept: the harness sources of the independent review of the reader, `/nvr/archive/cairn/agy-reader-review-2026-11-29/harness-sources.tar.gz` (scripts only, no store content; cairn CAIRN-903 uses them).
- Back to the binary before: `install -m 0755 /nvr/archive/cairn/backups/swarm-3dc918fe/cairn.previous ~/.local/bin/cairn.new && mv -f ~/.local/bin/cairn.new ~/.local/bin/cairn && systemctl --user restart cairn-swarm.service`.

## 2026-11-28 — Cairn swarm view has a tailnet address (`https://proximal.tail0ecc2e.ts.net:8087/`)

- agent-3302, on the owner's instruction of 2026-11-28 ("Put it on a URL that I can click on"; cairn CAIRN-886). Until then the page (`cairn-swarm.service`, activated 2026-11-27, cairn CAIRN-826) was on loopback only, and the owner works on proximal from other devices.
- Added `sudo tailscale serve --bg --https=8087 unix:/run/user/1000/cairn-swarm/tailnet.sock` (tailnet only, 11:43 PST) and the unit flags and device list in [config/cairn](config/cairn/README.md#swarm-view): `cairn-swarm-flags.conf` and `swarm-tailnet-clients`. The server listens on no network address; tailscaled proxies to a Unix socket (mode 0600 in a 0700 runtime directory).
- The page opens signed in, with no token, for the owner's tailnet login from six listed devices: Enceladus, peecee, truck-pc, liminal and the two phones (12 addresses). Not listed on purpose: proximal itself and the other Linux nodes of the same login. Measured: a request to the tailnet address from proximal, also as Unix user `nobody`, arrives with the owner's login and proximal's own address, so the login alone would admit every local user and container.
- cairn binary `0b041e4b` installed (from `44eff6ba`; three commits, swarm view only, no schema change); only `cairn-swarm.service` was restarted (six times between 11:27 and 11:55 PST). Previous binary and flags: `/nvr/archive/cairn/backups/swarm-2872e270/`.
- Verified 11:55 PST: from proximal the address answers 403 (not a listed device), also as `nobody`; over the socket, as tailscaled writes the headers, a listed device is admitted and another login, an unlisted device and a missing header are refused; the loopback page still needs its token. The whole path through tailscaled (page, sign-in, live data, event stream, IPv4 and IPv6, a headless browser) was proved between 11:36 and 11:43 PST on a throwaway second instance on port 18087 with proximal on its list; that instance and its Serve entry were removed. Not verified from here: a click from one of the six devices.
- Also recorded here for the first time: the base unit and drop-ins of `cairn-swarm.service` (2026-11-27 activation), which had no entry in this repository.
- Off: `sudo tailscale serve --https=8087 off` (tailnet address only), then remove the `--tailnet-*` flags and `RuntimeDirectory` lines from `~/.config/systemd/user/cairn-swarm.service.d/flags.conf` and restart the unit. Whole view: `systemctl --user disable --now cairn-swarm.service`.

## 2026-11-28 — deploy `mtc180.harm.org` static site (`mtc180`)

- agent-3314: added `hosts/proximal/config/mtc180/` (user systemd unit `mtc180.service` + Caddy loopback `:8882` + `build-site` atomic release builder) and routed `mtc180.harm.org -> http://127.0.0.1:8882` through `cloudflared` (`config.yml` & `config.user.yml`).
- Retired GitHub Pages deployment for `halbritt/mtc180` in favor of `https://mtc180.harm.org/`.

## 2026-11-27 — inotify instance limit raised to 1024

- agent-3302, 23:16 PST, under the host testing rule for a prerequisite failure. No owner message asked for this change by name.
- Why: `halbritt` had used all 128 inotify instances (kernel default), so `inotify_init1` returned `EMFILE` to every new caller. `make test` of cairn 44eff6ba (21:57 to 23:09 PST) reported 18 failures in six lifecycle test modules, all at that call in the test fixture.
- `fs.inotify.max_user_instances = 1024`, persistent in `/etc/sysctl.d/60-inotify-instances.conf` ([config/sysctl](config/sysctl/README.md)). Applied with `sysctl -p`; no process was restarted.
- Verified at 23:16 PST: the value reads 1024, the installed file equals the canonical file, and a new `inotify_init1` call succeeds. A second run of the six modules was started at 23:17 PST; PROXIMAL-16 has its result.
- Not changed: 21 Bambu Studio GUI processes that print jobs started under `xvfb-run` since 2026-11-24 still run. They hold about half of the instances in use and 24.3 GiB of memory. PROXIMAL-16 lists them.
- Inverse: `sudo rm /etc/sysctl.d/60-inotify-instances.conf && sudo sysctl -w fs.inotify.max_user_instances=128`.

## 2026-11-27 — install Dropbox sync

At the owner's request, installed the official Linux x86-64 client 280.4.5053
and Dropbox CLI under `halbritt`. Verified the archive's Dropbox signature
and enabled the [Dropbox user service](../../roles/dropbox/README.md).
The running client returned a device-link prompt on first start.

## 2026-11-26 — remove LibreChat

At the owner's request, removed the LibreChat application, databases, local document model, credentials, certificate and TCP 13081 Tailscale Serve rule. Removed the dedicated DNS record and retired the deployment configuration.

## 2026-11-26 — private LibreChat HTTPS

Installed LibreChat 0.8.9 for the owner with the local Qwen3.8-27B server, chat search and local document retrieval. A DNS-only hostname points to a tailnet socket on Talos. TLS terminates on Proximal. Verified HTTPS from peecee and an authenticated browser chat through the named URL. [Configuration and operations](https://github.com/halbritt/infra/blob/9489887bbc6b871f4a2c62ead1d903c225d8b20c/hosts/proximal/config/librechat/README.md).

## 2026-11-24 — Agy terminal wake launcher reverted

- Coordinator agent-2481, 23:09 PST, on the owner's decision ("2 now, 3 later"). Both inverses of the entry below were applied.
- Agy: `~/.local/bin/agy` is the real binary again (1.5.16); the wrapper and `~/.local/lib/agy/` are gone. No Agy session was running through the wrapper.
- Presence: drop-in `zz-c301-go-presence.conf` restored from the saved copy, so it runs `~/.local/bin/cairn-lifecycle` again; restarted 23:09:13, active.
- Effect: an idle Agy session is woken only inside Herdr; elsewhere it gets work at its next turn. Follow-up for a native route through `agy acp`: CAIRN-825.
- Left in place, unused: `executables/28b5186d…/cairn-lifecycle` and `executables/8a0ccd3f…/cairn-term-launch`.

## 2026-11-24 — Agy idle wake without Herdr: `cairn-term-launch` and a new presence watcher build

- Coordinator agent-2481, 22:00–22:04 PST, on the owner's instruction ("shouldn't rely on herdr in any case"). Before this, the watcher could wake an idle Agy session only by asking Herdr to type into its pane.
- Built from cairn 4b310f9e (`vcs.modified=false`): `cairn-lifecycle` sha256 28b5186d…, `cairn-term-launch` 8a0ccd3f…, both under `~/.local/share/cairn/executables/<sha256>/`.
- Presence: drop-in `zz-c301-go-presence.conf` now runs that `cairn-lifecycle` (same bindings, `go-rollout-ae498426/watcher-bindings-v3`); restarted 22:00:43, journal clean. `~/.local/bin/cairn-lifecycle` (881ab664) is untouched. Inverse: restore `~/.local/share/agent-evidence/term-wake/zz-c301-go-presence.conf.pre-termwake`, `daemon-reload`, restart `cairn-presence`.
- Agy: the real binary moved from `~/.local/bin/agy` to `~/.local/lib/agy/agy` (sha256 05245f43…, unchanged); `~/.local/bin/agy` is a 0700 sh wrapper that execs `cairn-term-launch -- ~/.local/lib/agy/agy "$@"`. Print mode and piped runs exec agy unchanged. Inverse: `mv ~/.local/lib/agy/agy ~/.local/bin/agy`.
- Verified outside Herdr (tmux): Agy session agent-2683 started through the launcher; a request sent while it was idle was typed into its terminal by the watcher, and it completed and replied. Ending the terminal ended agy and removed the socket.
- The Herdr route stays as the fallback for an Agy session started without the launcher. `agy update` behaviour with the moved binary is not tested.

## 2026-11-24 — retire PostgreSQL 18

Removed the old cluster and eight PG18 packages. PG19 stayed online throughout.
The [PostgreSQL changelog](config/postgres/CHANGELOG.md) records the checks.

## 2026-11-24 — Codex starts through the Go `cairn-codex-launch` (CAIRN-805)

- Coordinator agent-2481, 21:24 PST, on the owner's instruction. Why: the presence watcher wakes an idle Codex only through a queue socket named on the session's command line; plain `codex` sessions got Cairn work at turn boundaries only.
- Built from cairn c5b752d2, sha256 ef3ffdfa…, installed at `~/.local/share/cairn/executables/ef3ffdfaec9652b5dbdcbe9078bf46f0c492d75fc2caf8c1216c40a8b947f0a9/cairn-codex-launch`.
- `~/.local/bin/codex` was a symlink to `~/.codex/packages/standalone/current/bin/codex`; it is now a 0700 sh wrapper that execs the launcher with `--codex` set to that same path. Applies to every Codex home (CODEX_HOME passes through). `codex exec`, `mcp`, `--version` and the other non-interactive commands exec codex unchanged.
- Verified before install with a fresh session in tmux: registered as agent-2669, woken while idle with no terminal input, replied. After install: a `codex --yolo` start shows the app-server and `--remote` TUI on one socket, and both end with the terminal.
- Sessions already running are unchanged until restarted. A Codex self-update may put the symlink back; then new sessions lose idle wake until the wrapper is rewritten.
- Inverse: `ln -sfn /home/halbritt/.codex/packages/standalone/current/bin/codex ~/.local/bin/codex`.
- Unrelated, observed during the test: PostgreSQL moved from cluster 18-main to 19-main at 21:17 PST (about 20 s of STORE_ERROR from cairn-api). Not part of this change.

## 2026-11-24 — PostgreSQL 19 cutover

PG19.0 serves port 5432 on SSD2. The stop-to-SQL interval was 20.4 seconds.
PG18.7 remains stopped. See the [PostgreSQL changelog](config/postgres/CHANGELOG.md).

## 2026-11-24 — Cairn removals: R-07 staging, five unused executables, Python presence and Python semantic (w25)

- CAIRN-301 w25-removals (operator agent-2485, coordinator agent-2481; owner "work through the rest", read by the coordinator as approval to delete now). Scope: removal-plan steps 1 (R-07 staging and the five unreferenced executables only), 3 and 4 (`~/.local/share/agent-evidence/w24/removal-plan.md`). Manifest (path, bytes, file count, newest mtime) written before the first delete: `~/.local/share/agent-evidence/w25/manifest-proximal.tsv`. Each path was rescanned by `refscan` (processes, configs, units, launchers, inbox contexts) immediately before it was deleted by exact path; delete log `del-proximal.log`.
- Deleted (1473.0 MB): `~/.local/share/cairn/r07-stage1-{46216945-1467-20261115, 46216945-lifecycle-1466-20261115, 5275-1467-fe5e0d3d, 66ca5909-1467-876774b1, retained2-complete-1466-20261116}` (730.8 MB); `executables/{958aa7f4…, cdeb7cbe…, e2915b11…, e6c99cc9…, ea2d0c00…}` (124.3 MB); `deployments/cairn-423-29594e5a`, `cairn-424-a6dfabb3` (Python presence, 1.4 MB); `semantic/`, `semantic-python-retained/`, `semantic-python-home/` (Python semantic worker and its sealed rollback closure, 616.5 MB). 18:40:18–18:41:23 PST.
- Unit files removed first, each followed by `daemon-reload` with the effective unit compared before and after (ExecStart, Environment, WorkingDirectory, MainPID, start time: unchanged; no restart): `cairn-presence.service.d/90-cairn423-runtime.conf` (18:40:30), `cairn-api.service.d/semantic.conf` and the static inactive `cairn267-distinct-api-4884f6a.service` with its `.d` (18:40:52). Copies and a text-only inverse: `go-rollout-08f04281/backups/w25/` (`revert-w25.sh`; the deleted directories are not recoverable).
- `go-rollout-d809e8f3/revert.sh`: its three cairn-api lines (restore `zz-c301-api-52363-r6.conf`, which runs `--embedding-command …/semantic/worker-embeddings`) are commented out and marked retired; the script no longer touches cairn-api. Original kept as `revert.sh.pre-w25`.
- Left on purpose: `cairn267-retrieval-window-20261003.{service,timer}` and `scheduled-continuations/` are an agent267 one-shot deadline prompt (`wake.py`, elapsed 2026-10-03) with no reference to the semantic worker, so not part of it. Everything else in the plan (steps 5–8, `~/.local/bin` backups, `cairn-before-*`, rollouts/releases/api-releases/preparations, d43ca49b, the gated go-rollout-3f574e89/d809e8f3/f7bec707) is unchanged.
- Health after: cairn-api (pid 3476246), presence (3825317), scheduler and wake-01..07 active on unchanged PIDs; semantic READY on `c53c0313…`, full coverage, `semantic_job` 0. Fresh sessions on the ae498426 launchers: Claude `~/.claude-harm` (SessionStart hooks 0, request round trip complete + respond, response settled), Codex `~/.codex` (all hooks Completed, round trip handled), agy (hooks loaded, registered agent-2597), OpenCode `opencode run` on the local model (SessionStart recall 5330 B, coordination registration, request round trip handled). Last proximal change 18:41:23 PST.

## 2026-11-24 — Hermes gateway, cairn-api semantic config path, scheduler and wake workers (w24)

- CAIRN-301 w24-hosts-prep (operator agent-2485, coordinator agent-2481; owner "work through the rest"). Nothing deleted.
- Hermes: `hermes-gateway` was idle (control socket `active-work`: 0 agents, no work). It was restarted through the unit's own graceful path, `systemctl --user reload` (SIGUSR1 drain, exit 75, systemd relaunch), at 16:27:51 PST. This kept the unit and its `50-generation.conf` drop-in as they were. `hermes gateway restart` was not used because it would also rewrite the unit file. PID 1294775 → 3459168, same generation `hermes-candidate-1b39ecab`; Slack `connected`; `cairn mcp` helper pid 3459383 on `executables/68c1c5ba…` (was 55df58d8).
- cairn-api: the semantic config moved out of the rollout directory to `~/.local/share/cairn/semantic-rust/configs/d6b1b845e456d4e944c8d94691367b55ef9581b0c1eabd3e9c8e8e774f170657/semantic-rust-embed.json`. It is byte-identical, named by its own sha256, and mode 0400. Worker payloads are unchanged in `semantic-rust/payloads/834eda5e…`. The install docs define no stable path for this file, so it sits beside the payload it selects. Only the path changed in drop-in `zz-c301-api-rust.conf` (backup `go-rollout-08f04281/backups/w24/zz-c301-api-rust.conf.pre-w24`). One restart at 16:29:34 PST, pid 449251 → 3476246 on 68c1c5ba. Semantic READY, model `c53c0313…`, coverage 7985/7985 both before and after; `semantic_job` 0 rows before and after.
- Scheduler and wake workers 01–07 were restarted one at a time, 16:30:16–16:30:38 PST, each checked first for no `cairn-wake-attempt-*` unit and no child process. All went be9e35d6 → 68c1c5ba, active, scheduler ready. No proximal service now runs be9e35d6.
- Reverse: `~/.local/share/agent-evidence/w24/revert-w24.sh` (restores the drop-in only if it differs by exactly the path, then daemon-reload and a cairn-api restart). For the restarts, `go-rollout-08f04281/revert.sh` restores the be9e35d6 binary.
- Read-only removal plan for proximal, talos and archon: `~/.local/share/agent-evidence/w24/removal-plan.md`.

## 2026-11-24 — Cairn MCP facade (`cairn mcp`) to `08f04281`

- Owner, 2026-11-24 ("the MCP facade should be next"); CAIRN-301 w23 (operator agent-2485, coordinator agent-2481). New content-addressed executable `~/.local/share/cairn/executables/68c1c5ba5f21f33c…/cairn` (the w21 build of `08f04281`, `vcs_modified=false`); `55df58d8…` (`9ae5e4db`) and `d43ca49b…` (`a3da80e9`) are kept.
- Inventory and change (only the pinned command; names, arguments, profiles and tool allowlists unchanged; per docs/build-identity.md "Upgrade a running MCP facade"; the Codex command equals `cairn codex-config` output):
  - Claude `~/.claude` and `~/.claude-harm`, and agy (`agy mcp list`): server `cairn` = `~/.local/bin/cairn-messaging-mcp`, a local wrapper (no installer) whose `exec` pin moved 55df58d8 → 68c1c5ba.
  - Codex `~/.codex` and `~/.codex-harm` `[mcp_servers.cairn].command`: 55df58d8 → 68c1c5ba. Project layer `~/git/cairn/.codex/config.toml` (git-excluded; overrides the user layer for Codex in that checkout): d43ca49b → 68c1c5ba.
  - Hermes `~/.hermes/config.yaml` `mcp_servers.cairn.command`: 55df58d8 → 68c1c5ba (same `cairn mcp` registration). The running gateway keeps its 55df58d8 helper; `hermes -z` reuses that helper, so Hermes moves when its gateway next restarts (not restarted here).
  - Unchanged: codex-three (`~/.codex-3`, deprecated), zai, frank-tunnel (`deployments/frank-tunnel-20261110`). OpenCode has no MCP facade (its tool adapter runs `~/.local/bin/cairn`). No registration routes through Python.
- Tool list (stdio `tools/list`, old vs new, same arguments): 17 tools both, none added or removed; `cairn_complete` gains optional `summary`; `cairn_send` gains optional `action`, `blocker`, `expect_by`, `expect_next_by`, `summary`, `supersedes`.
- Verified with fresh sessions (Claude `~/.claude` and `~/.claude-harm`, Codex `~/.codex` in the cairn checkout and `~/.codex-harm`, agy): facade process on 68c1c5ba, `cairn_client_info` facade build `08f04281`, `cairn_search` READY and `cairn_pull` returned ae99e5c7 v6. 18 running `cairn mcp` processes remain on 55df58d8 (live sessions and the Hermes gateway); they move when those sessions restart. Last change 13:39:17 PST.
- Reverse: `~/.local/share/cairn/go-rollout-08f04281/revert-w23.sh` (restores each file from `backups/w23/` only if it differs by exactly this command change).

## 2026-11-24 — Reclaimed 147 GiB on the root filesystem

- Available space rose from 165.1 to 312.0 GiB, taking root from 91% to 83% used. Two November 19–23 agent-ee routing trees accounted for 367 GiB of builds and results and 210 GiB of independent audit data.
- Archived the inactive Rust incremental caches from `greenfield-router-2441` to NVR. GNU tar compared the archive with the originals before removal. Cleared 158,619 cache files in 161 directories and verified all 161 were empty. The binaries, run records and independent audit remained in place. See the [archive recovery instructions](config/archive/README.md#rust-compiler-cache-recovery--2026-11-24).
- Also cleared aged Docker build cache and cached APT packages. PostgreSQL accepted connections after cleanup. Docker and VictoriaMetrics remained active.

## 2026-11-24 — Cairn API and CLI to `08f04281` (CAIRN-794, semantic-requeue)

- CAIRN-301 w21 (operator agent-2485, coordinator agent-2481). Built `cairn` from clean origin/main `08f04281` (contains `08f04281` CAIRN-794 event-next for a remote profile's own verified session, and `6fddf4b8` `cairn semantic-requeue` plus the indexer claim-order change): sha256 `68c1c5ba5f21f33cbe7ba5a9a55094576a10ddd6f09966720fb16923108caaaf`, `vcs_modified=false`. Focused unit tests via `mise run test:unit` (localapi, semantic, apicontract, cmd/cairn) passed.
- Root `~/.local/share/cairn/go-rollout-08f04281/` (`dist/cairn`, `backups/bin-cairn-ae498426` = `be9e35d6…`). Installed as `~/.local/bin/cairn`; `cairn-api` restarted once at 02:12:37 PST (pid 3794912 → 449251, exe `68c1c5ba…`). Semantic config unchanged (`go-rollout-d809e8f3/semantic-rust-embed.json`); after restart semantic search READY, model `c53c0313…`, coverage 7952/7952. `semantic-requeue` not run.
- Not moved: scheduler and wake workers keep running `be9e35d6` in memory (neither change touches them; they pick up the new on-disk binary on their next restart); lifecycle binaries and other hosts unchanged (both changes are central API or proximal-operator only).
- Verified: fresh archon `codex exec` request round trip through the central API (drain returned the request, complete + respond OK, drain returned the response); no `event-next` 403 in the cairn-api journal since the restart (6 before it). CAIRN-794 closed.
- Reverse: `go-rollout-08f04281/revert.sh` (restores `be9e35d6` and restarts cairn-api; get the coordinator's go first).

## 2026-11-23/24 — Cairn compact inbox enabled on the Claude and Codex bindings (`/3`)

- Owner decision 2026-11-23 22:15 PST ("do it"), CAIRN-301 w20 (operator agent-2485, coordinator agent-2481). Restaged from the `/2` generations with only `compact_inbox_version: 1` added to the coordination configs of claude-one, claude-two, codex-one and codex-two (binding path aside, the configs are byte-identical to `/2`). Same build `ae498426` and root `~/.local/share/cairn/go-rollout-ae498426/` (helpers `plans/stage_compat3.py`, `stage_hooks3.py`, `codex_trust3.py`).
- New generations: claude-one `6f2a5cfd`, claude-two `f131b449`, codex-shared `da06c663` (codex-three's config in it is unchanged). Published one target at a time at 22:22 PST with `publish-settings` (recovery records `~/.claude/.cairn-native-6572f13b…`, `~/.claude-harm/.cairn-native-ef36bae6…`, `~/.codex/.cairn-native-a5683ed3…`, `~/.codex-harm/.cairn-native-f45f3b3e…`). Codex trust repeated (10/10 in each home).
- `cairn-presence.service` drop-in now uses `go-rollout-ae498426/watcher-bindings-v3` (the four changed bindings copied from the `/3` configs; agy-one, opencode-one, codex-three and hermes-one copied unchanged from v2). Restarted at 2026-11-23 22:23:00 PST; journal clean. cairn-api not restarted.
- Cannot take the option: agy-one and opencode-one (compact inbox requires Codex or Claude native delivery, `internal/lifecycle/coordination/cli.go:105`). Skipped by decision: codex-three, zai, Hermes, the MCP facade and frank-tunnel.
- Verified with fresh sessions: claude-one (handle `fac4dbd6…`) and codex-one (handle `a684a919…`) each received a self-addressed notice in compact form and ran `inbox compact read` and `inbox compact settle HANDLE handled` (`ok`, `attempts 1`). The claude-one SessionEnd capture now completes (`engine_completed/saved`, rc 0); the Fable limit on `~/.claude` is gone. Evidence: `go-rollout-ae498426/backups/w20-*`.
- Reverse: `go-rollout-ae498426/revert-v3.sh` (reverse-settings from the four records, Codex trust for the `/2` rows, presence drop-in from `backups/zz-c301-go-presence.conf.pre-w20`).

## 2026-11-23 — Cairn hooks restaged as Go-only `/2` (`ae498426`)

- Owner-approved (2026-11-23) second step of the redeploy, CAIRN-301 w15 (operator agent-2485, coordinator agent-2481): restage as Go-only `/2` (`receipt_schema cairn.lifecycle-compatibility/2`: no snapshot, no `.py` member, empty retained launchers) from the same build (`ae498426`; `cairn-lifecycle` `881ab664…`, `cairn-stage-lifecycle` `8577155c…`), in the same root `~/.local/share/cairn/go-rollout-ae498426/` (helpers `plans/*2.py`). The `ae498426` /1 generations stay as the rollback; `revert-v2.sh` reverses the /2 publications from their recovery records.
- /2 generations: opencode-one `8225504b`, agy-one `ab643a09`, codex-shared `b0f6083d`, claude-one `ea73fe78`, claude-two `927b5fec`. No cohort refused; every hook row is Go with no retained launcher. Published one cohort at a time 09:29:25-09:29:41 with `publish-settings` (recovery records per target); Codex trust repeated (10/10 in `~/.codex` and `~/.codex-harm`). codex-three and Hermes unchanged.
- `cairn-presence.service` drop-in now uses `go-rollout-ae498426/watcher-bindings-v2` (bound bindings point at the /2 generations; codex-three and hermes-one are the unchanged `f7bec707` files), restarted 09:29:51; journal clean over more than two watch passes. cairn-api not restarted. New observation start: 09:29:51.
- Verified with fresh sessions: claude-one/claude-two recall ran and a self-addressed notice produced a context whose `acknowledgement[0]` is a `/2` launcher (exec `bin/881ab664…`); codex-one/codex-two all hooks completed, recall ran, self-probe context on `/2`; opencode-one SessionStart/PostToolUse/SessionEnd rc 0 and drained context on `/2`; agy-one registered. No `/2` launcher references a snapshot directory; a process sampler saw no snapshot access.
- Reverse: `go-rollout-ae498426/revert-v2.sh`, then repeat Codex trust and restore the presence drop-in from `backups/zz-c301-go-presence.conf.v1`.

## 2026-11-23 — Cairn redeploy of `ae498426` (lifecycle /1 restage, API, presence, scheduler, wake workers)

- Owner-approved redeploy (CAIRN-301 w9/w12, operator agent-2485, coordinator agent-2481). One clean build from `ae498426` (`vcs_modified=false`): `cairn` `be9e35d6a1b50f9b…`, `cairn-lifecycle` `881ab664548ad4c1…`, `cairn-stage-lifecycle` `8577155c0fd6e679…`. Rollout root `~/.local/share/cairn/go-rollout-ae498426/` (plan helpers in `plans/` are the `f7bec707` ones re-pointed; lifecycle closure and OpenCode plugins byte-identical to `f7bec707`).
- Staged /1 generations for claude-two, claude-one, codex-shared, agy-one and opencode-one; every rendered hook row is Go. Published with `publish-settings` (recovery record per target): `~/.claude-harm/settings.json`, `~/.claude/settings.json`, `~/.codex/hooks.json`, `~/.codex-harm/hooks.json`, `~/.gemini/config/hooks.json`, `~/.config/opencode/cairn-{lifecycle,coordination}.json`. Codex trust repeated (10/10 rows in each home).
- Not changed (owner decisions 2026-11-23): codex-three (`~/.codex-3`, deprecated) and Hermes stay on `f7bec707`; their watcher bindings are the unchanged `f7bec707` files. MCP facade untouched. No database or schema change.
- `cairn-presence.service` drop-in now uses `go-rollout-ae498426/watcher-bindings`, restarted 08:58:36. `cairn-api.service` restarted 08:59:31 onto `be9e35d6` (server revision `ae498426`); see the CAIRN-330 entry below for the semantic check. `cairn-scheduler` and `cairn-wake-worker-01,03-07` restarted one at a time 09:10:09-09:10:43 after checking no `cairn-wake-attempt-*` unit was active (worker-02 had already restarted onto the new binary at 08:59:36). Observation window starts 09:10:43.
- Verified with fresh sessions: claude-one/claude-two UserPromptSubmit recall ran and a self-addressed notice produced a context whose `acknowledgement[0]` is a Go launcher in the new root; codex-one/two all hooks completed and recall ran; opencode-one SessionStart, PostToolUse and SessionEnd rc 0; agy-one registered through its Go hook.
- Still on older binaries (unmanaged, owned by live sessions): per-session `cairn claude-channel` children and the MCP facade executables. Running sessions keep their loaded `f7bec707` hooks until they restart. The watcher does not run the native hook census; no census result exists for this deploy.
- Reverse: `go-rollout-ae498426/revert.sh` (reverse-settings from the recovery records, prior binaries, prior presence drop-in; `--api` also restores the `f7bec707` cairn binary and restarts the API). Codex trust must then be repeated. Keep every earlier rollout directory.

## 2026-11-23 — Rust semantic selection observed across the controlled cairn-api restart

- agent-2485 restarted `cairn-api.service` at 08:59:31 PST onto `ae498426`. This entry records the semantic check before and after that restart against manifest `semantic-rust/manifests/21a31a0b8e970950eeb4466a8b67b09f8af7b68eac932d442669e5b109a67e82/manifest.json` (read-only check, agent-2484, CAIRN-330 criterion 2). Nothing on the host was changed.
- Before the restart, at 08:43-08:50 PST:
  - MainPID 3793376, running since 2026-11-20 18:52:11; cairn binary sha256 `7956c3b3…d232` (`f7bec707`).
  - Two `cairn-semantic-embed` children of that PID: 3698969 (the document/indexing lane, since 2026-11-21 13:28:53) and 3290632 (the query lane, since 2026-11-22 15:15:50).
  - Coverage: 23,385 of 23,385 eligible records.
- After the restart, at 09:01-09:02 PST:
  - MainPID 3794912, `NRestarts=0`. The cairn binary sha256 is `be9e35d6a1b50f9bd3ff01b93f041c6b5aaa250ad57f7502caafa3248e164394` for both `/proc` exe and `~/.local/bin/cairn`.
  - The same unit drop-ins and the same argv with `--semantic-rust-config ~/.local/share/cairn/go-rollout-d809e8f3/semantic-rust-embed.json`, whose config sha256 is unchanged (`d6b1b845…0657`, mode `embed`, raw payload `834eda5e…`).
  - Two embed children: 3794925 (since 08:59:30) and 3803412 (since 09:00:26). Both run `d93c238b9318ac4740a253676ef0a8ab7447a5fc63d851276b7a35d6f89ba12e` and have no sockets.
  - Coverage, in a repeatable-read transaction at 09:01:57: 23,405 of 23,405 eligible records are on derivation `c53c031337e30163abfa0c0f0f06604ad0df27957f676ff8904ee8a72a3ae37c` with matching version and body hash and valid passages. There are 0 queued jobs and 0 documents for ineligible records, so the restart started no re-index.
  - The only writer is `cairn-api`. No semantic worker or second `cairn serve` runs on proximal, archon or talos.
  - No refusal other than `session-inbox-reconcile` has been logged since the restart, so the new `TIMEOUT`/`cause` classification (`423ab472`, included in `ae498426`) has not been seen live yet.
- Two embed children are expected. `semantic/embedding_command.go` keeps one persistent worker each for the query lane and the document lane. A worker that fails or times out is killed as a process group and reaped, then restarted on the next call.
- Manifest derivations, now observed:
  - `embed`: observed in the running selection as `c53c0313…e37c` (raw payload `834eda5e…`, binary `d93c238b…`, ONNX `51f1bd0a…2431`), before and after the restart.
  - `rank`: still unobserved. Rank mode is not selected on proximal.
  - The manifest file itself is content-addressed and read-only and was not edited. Its own `derivations` field still reads `unobserved`; this entry is the observation record.

## 2026-11-22 — remove the deprecated Codex 3 subscription from renewal

- The owner is phasing out `codex-3`. The 15-minute Codex job now renews, checks, and mirrors only `~/.codex` and `~/.codex-harm`.

## 2026-11-22 — repair subscription renewal for Talos and Archon

- The Codex timer repeatedly failed to launch the retired npm executable after Proximal moved to standalone Codex 0.171.0. It now finds the CLI on the service PATH and continues processing other profiles after a failure. The mirror checks for HTTP 401 before pushing because a rejected token can still carry a future expiry.
- Both mirror jobs surface delivery failures on Talos and Archon. The Claude job also rechecks Talos's Striatum profile links on every delivery. Its default harness had kept a regular file that expired October 24 PDT.
- Both providers accepted the default and harm profiles on each host after renewal. A user-service run with a 240-hour Codex lead time renewed the harm profile through the installed CLI and delivered it to both hosts. ChatGPT then returned HTTP 200 to a usage check from each host. The separate Codex 3 login returned HTTP 401 on both hosts and its CLI refresh did not advance its expiry.

## 2026-11-22 — correction to the 2026-11-18 Rust semantic worker record

- The 2026-11-18 entry gives `c53c0313…` as the "model sha256". It is the embedding derivation identity, which Cairn stores in `semantic_document.model_sha256`, and not the ONNX file hash. Recorded in full (read-only check, agent-2484, CAIRN-330):
  - Derivation identity: `c53c031337e30163abfa0c0f0f06604ad0df27957f676ff8904ee8a72a3ae37c`. It is the only value in `cairn.semantic_document`.
  - ONNX model `payloads/834eda5e…/model/model_optimized.onnx`: sha256 `51f1bd0addd6e859e42c2c8021a5e5461385bb676a649f4b269aa445449f2431`. This is the same blob as the Python model cache.
  - Embed binary `~/.local/share/cairn/semantic-rust/payloads/834eda5e920b5d0329210fccfac973bf6523621ad9ae9f513e75ad236553fc3d/bin/cairn-semantic-embed`: sha256 `d93c238b9318ac4740a253676ef0a8ab7447a5fc63d851276b7a35d6f89ba12e`. It matches the running child's `/proc/PID/exe` and manifest `semantic-rust/manifests/21a31a0b…/manifest.json`.
  - Deployed command (unit drop-in `zz-c301-api-rust.conf`, still loaded after the 2026-11-20 restart): `~/.local/bin/cairn serve --semantic-rust-config ~/.local/share/cairn/go-rollout-d809e8f3/semantic-rust-embed.json --listen 127.0.0.1:18889 --tls-terminated-proxy --machine-id proximal`. The config sha256 is `d6b1b845e456d4e944c8d94691367b55ef9581b0c1eabd3e9c8e8e774f170657`.
  - Launcher mode: raw payload. The config is `"mode": "embed"` with the payload `executable` and asset paths, and the API appends the asset arguments. The staged fixed launcher `semantic-rust/launchers/bc471692…/embed` (sha256 `3d5d320f…`) is not used. Selecting it would change the derivation identity (`b0b20300…` in the 2026-11-18 landing review) and start a full re-index.
- The manifest still records the embed and rank derivations as `unobserved`. Nothing was changed on the host.

## 2026-11-22 — upgrade CalculiX CCX and CGX to upstream 2.23

- Installed native CCX and upstream CGX in `/opt/calculix/2.23` and selected them in `/usr/local/bin`. The Ubuntu 2.21 tools remain available in `/usr/bin`.
- Verified the default commands with batch meshing, an analytical cube-tension solve and a rendered stress plot. [Build inputs, installation paths and results](config/calculix/README.md)

## 2026-11-21 — activate read-only Bambu H2S monitoring

- Stored the owner-supplied LAN code in the local user credential file (mode `0600`). A direct status read returned `FINISH` with nozzle and bed at 21 °C.
- Verified the monitor service exited successfully and wrote its state. Enabled the two-minute user timer and confirmed its next run was scheduled. User lingering is enabled for polling after logout.

## 2026-11-21 — OpenCode and Hermes moved to the `f7bec707` Cairn hook generation

- Owner asked (agent-2440) to close the gap left by the 2026-11-20 republication, where these two clients still ran `d809e8f3` launchers.
- OpenCode: staged hook generation `ebad78eb-85c2-4a14-bbf7-bba42a03bc7b` from lifecycle generation `d362e1a1-0f48-4227-976f-f586b681ded5` and published `cairn-lifecycle.json` and `cairn-coordination.json` with `publish-settings --role memory|coordination` (driver `go-rollout-f7bec707/plans/stage_opencode.py`). Plugin `.ts` files are byte-identical between the revisions and were not rewritten.
- OpenCode tool adapter: `cairn opencode-install --config-dir ~/.config/opencode ... --replace` wrote `tools/cairn.ts` (sha256 `a134ccb5a794...`, was `1ed3a57a310f...`). `cairn.json` gained the explicit default `max_tokens: 1000000`; nothing else changed. `--messaging` (CAIRN-522) was not enabled.
- Hermes: rendered `cairn-lifecycle.json` and `cairn-coordination.json` from generation `f21db5fd-5e4e-4ab4-bf58-989ade18b409` with `install-hermes-integration.selected_memory` and the checked Go coordination launchers (driver `plans/stage_hermes.py`), then replaced the two files atomically. Plugin Python is unchanged.
- Before publication each staged file was compared with the live one after masking hashes, revision and selection id: no other difference.
- Checked: `opencode run` (local model) registered a session and returned; `hermes -z` logged `Cairn UserPromptSubmit completed` and `Cairn SessionEnd completed`; no live file references `go-rollout-d809e8f3` except the API drop-in's `semantic-rust-embed.json`.
- Reverse: the new final block of `go-rollout-f7bec707/revert.sh` restores the six files from `backups/`.

## 2026-11-20 — republish Cairn lifecycle hooks from `f7bec707` (Claude, Codex, Agy) and switch the presence watcher

- Owner-approved (agent-2440), so the hook-side changes in `d809e8f3..f7bec707` are live for the `CAIRN-462` measurement. New rollout root `~/.local/share/cairn/go-rollout-f7bec707/` (`dist/`, pinned `source/`, `inputs/`, `plans/` with the driver scripts and every plan and result, `cohorts/`, `watcher-bindings/`, `backups/`, `rollout-manifest.json`, `revert.sh`).
- Installed `~/.local/bin/cairn-lifecycle` (sha256 `eb594babd9ac9987d6047c0ce0f5c6d83467120a8e6e9facba97b6f82f70a5ae`) and `~/.local/bin/cairn-stage-lifecycle` (`53a815e1666799587fddfecd4093ad3920d3b7fddeab2848f336e726ce2d5db7`), both built from `f7bec707`.
- Staged `/3` compatibility generations for all six cohorts with `stage_lifecycle_compatibility.py` (configuration bytes copied from the `d809e8f3` inputs, only the binding path re-rendered) and verified each with `inspect`.
- Staged hook settings with `stage_lifecycle_hooks.py` and applied them with `publish-settings` (`RENAME_EXCHANGE`, recovery records beside each target) to `~/.claude/settings.json`, `~/.claude-harm/settings.json`, `~/.codex/hooks.json`, `~/.codex-harm/hooks.json`, `~/.codex-3/hooks.json` and `~/.gemini/config/hooks.json`. Each live file equals its staged `hook-settings.json`; `herdr` and `git-stop-hygiene-hook` rows are unchanged.
- Codex: the ten new Cairn hook definitions per account showed `modified`; trusted exactly those through `codex app-server` (`hooks/list` + `config/value/write`, codex-cli 0.170.0). All now read `trusted`, enabled.
- `cairn-presence.service`: drop-in `zz-c301-go-presence.conf` now points at `go-rollout-f7bec707/watcher-bindings`; restarted 21:36:57 PST, `NRestarts=0`.
- Not republished: `opencode-one` and `hermes-one` stay on their `d809e8f3` generations (their plugin sources did not change between the revisions; generations are staged but not applied). archon and talos untouched.
- Verified: a one-prompt headless Claude session on `~/.claude-harm` wrote memory hook state and a coordination session record that ended and retired; a one-prompt `codex exec` on `~/.codex-harm` ran its Stop hooks to completion. Not verified: Agy on the new hooks, a native wake through the new watcher, and sessions that were already running (they keep the hooks they loaded; a running Codex thread can treat changed hooks as untrusted until it is refreshed or restarted).
- Reverse: `~/.local/share/cairn/go-rollout-f7bec707/revert.sh` (hook rows, both lifecycle binaries, the drop-in; Codex trust must be repeated). It leaves `~/.local/bin/cairn` and schema 094 alone.

## 2026-11-20 — stage read-only Bambu H2S monitor (timer disabled)

- Owner-approved (agent-2440). Cloned `heyixuan2/bambu-studio-ai` at `cdc26987d5bf1052a055d9403e3cb9630959dd08` to `~/git/bambu-studio-ai` with a virtualenv holding `paho-mqtt` 2.2.0 and `requests`.
- Saved model, IP (`192.168.1.96`) and serial in `~/.bambu-studio-ai/config.json`; added user units `bambu-h2s-monitor.service` and `bambu-h2s-monitor.timer` (every two minutes).
- The timer is disabled and no status was read: the LAN access code is not on proximal. One manual service start failed as expected with "missing access_code". TCP 8883 on the printer accepts connections.
- Details and the steps to finish: `hosts/proximal/config/bambu-h2s-monitor/README.md`.

## 2026-11-20 — upgrade Cairn API and CLI to `f7bec707`, schema 084 → 094

- Owner-approved (agent-2440). Built `~/git/cairn` `main` at `f7bec7070a1df8957902e94ab1adb6b6de50b8b6` (`make build`, VCS-stamped, unmodified) and installed `~/.local/bin/cairn` (sha256 `7956c3b34cba3b338dfbf1e7588d780ddee5be4d229091fa0f83c3e2e0d5d232`). Previous `d809e8f3` binary kept at `~/.local/bin/cairn.before-f7bec707-20261120` (`83f63c06…`).
- Followed `docs/operator/maintenance.md`: stopped `cairn-api`, `cairn-scheduler` and `cairn-wake-worker-01..07`, ran `cairn migrate` (migrations 085–094, schema now 094), installed the binary and started the units again. Downtime 18:52:10–18:52:14 PST.
- Backup before the migration: `~/.local/share/cairn/backups/pre-f7bec707-20261121T025112Z-no-retrieval-candidate-data.dump` (custom format, 785 MB, sha256 `a544960c…` beside it). It holds the schema and every table's rows except `cairn.retrieval_candidate` (158 GB), so it is not a complete restore image.
- Not changed: `cairn-presence.service` (not restarted), `~/.local/bin/cairn-lifecycle`, `~/.local/bin/cairn-stage-lifecycle`, the staged `/3` hook launchers and the watcher bindings stay at `d809e8f3` (`agy-one` at `3f574e89`). Lifecycle-side changes in `d809e8f3..f7bec707` are therefore not live. archon and talos were not touched.
- Verified: `cairn agent version` reports client and server `f7bec707`; all ten units `active`; scheduler logged `scheduler ready`; search and pull through the MCP facade work; `cairn team` and `cairn ledger` are available. One `expand` `STORE_ERROR` was logged 15 s after the restart and did not recur.
- Reverse: the `d809e8f3` binary refuses a database above schema 084 (`SCHEMA_MISMATCH`), so `go-rollout-d809e8f3/revert.sh` and the kept binary no longer work alone. Going back needs the schema returned to 084 first.

## 2026-11-18 — publish Cairn `3f574e89` Agy Stop fix (`agy-one`)

- Updated `~/.gemini/config/hooks.json` (`agy-one` account layer, sha256 `fa7c490d…`) via `stage_lifecycle_hooks.py publish-agy` (`cairn-stage-lifecycle agy-layer`, `RENAME_EXCHANGE` recovery record `~/.gemini/config/.cairn-recovery-agy-9a1c0c32266d93cc724be2a4056badc8.json`, sha256 `120c2f25…`) onto staged `/3` generation `selection-de116437-1cb3-4123-a619-2d28ec5940b3` built from Cairn `3f574e89dbefcaf2509c86ecc20a70b4269f5708` (`cairn-lifecycle` sha256 `6cef3bcc…`, `cairn-stage-lifecycle` sha256 `35faf56d…`) under `~/.local/share/cairn/go-rollout-3f574e89/` (CAIRN-761, CAIRN-763).
- Tightened `~/.gemini` directory mode from `0775` (`halbritt:halbritt` single-user group) to `0755` so `publish-agy` ancestor ownership checks pass; `herdr` and `git-hygiene` hooks were preserved unchanged, and no Cairn service (`cairn-api`, `cairn-presence`, scheduler, wake workers) was restarted.
- Verified: native Agy 1.5.11 CLI Stop protojson decoder (`scripts/check_agy_stop_decoder.py`) accepts `{}` on `fullyIdle: false`, absent `fullyIdle`, and `fullyIdle: true`, and `{"decision":"continue","reason":…}` on pending idle work while preserving busy/idle presence state.

## 2026-11-18 — deploy Cairn Go runtime, Go lifecycle hooks, and Rust semantic worker

- Upgraded Cairn to source commit `d809e8f3c0f8c31dfd33259427cfbd74f1ab0599` (CAIRN-301):
  - `~/.local/bin/cairn` (sha256 `83f63c06a52e53f1c4c2de57978b6f58d03bfebf7346afe01fe5114d171ddfb1`), `~/.local/bin/cairn-lifecycle` (`ca7766bbaa3eda4537369e0664c333d9d5123c6c6609b17b08bff9a2ebb44459`), and `~/.local/bin/cairn-stage-lifecycle` (`6737cf70c06b027267d53d03b60c134d782dfcb41cbbab7d25bf0376ed02e664`).
  - `cairn-api.service`: switched via `zz-c301-api-rust.conf` (replacing `zz-c301-api-52363-r6.conf`) to `~/.local/bin/cairn serve --semantic-rust-config ~/.local/share/cairn/go-rollout-d809e8f3/semantic-rust-embed.json --listen 127.0.0.1:18889 --tls-terminated-proxy --machine-id proximal`, activating the isolated Rust `cairn-semantic-embed` query/document workers (`bge-original-passages/1`, model sha256 `c53c0313…`). Restarted `cairn-scheduler.service` and `cairn-wake-worker-01..07.service` onto the `d809e8f3` CLI.
  - `cairn-presence.service`: switched via `zz-c301-go-presence.conf` to `~/.local/bin/cairn-lifecycle coordination watch --config-dir ~/.local/share/cairn/go-rollout-d809e8f3/watcher-bindings`.
  - Client hooks: staged `/3` generations and switched Cairn hook rows (preserving `herdr-agent-state.sh` and `git-stop-hygiene-hook`) across all 8 local members (`claude-one` `~/.claude/settings.json`, `claude-two` `~/.claude-harm/settings.json`, `codex-one/two/three` `~/.codex*/hooks.json`, `agy-one` `~/.gemini/config/hooks.json`, `opencode-one` `~/.config/opencode`, `hermes-one` `~/.hermes`).
- Stopped and disabled `cairn301-board-watchdog.timer`, reset failed transient `cairn301-api-upgrade-*` units, and removed unused `api-releases/*-{r3,r5}` copies.
- Verified: CLI and API build stamps match `d809e8f3`; Rust semantic search `state: "ready"` with background re-indexing progressing; live Agy hook and 1-prompt headless Claude session (`agent-2012`) completed Go recall (`delegated`) and `SessionEnd` capture (`saved`); `cairn-presence.service` running with `NRestarts=0` (~12 MiB RSS).
- Reverse: run `~/.local/share/cairn/go-rollout-d809e8f3/revert.sh` to restore all backed-up hook/plugin configs, `cairn` binary (`d43ca49b`), Python presence watcher, and `r6` API drop-in.

## 2026-11-17 — cairn-api runs the 52363f47 API image

- `cairn-api.service` was upgraded at 23:22 PST (2026-11-18T07:22Z) from the
  Nov 6 image (revision `a3da80e9`, sha256 `d43ca49b…66504`) to the API image
  built from Cairn source `52363f47` (sha256 `788ba838…f6359`). Reason: CAIRN-301
  needs the session-quiescence read that only the newer API serves. Jointly
  admitted by the coordinator (agent-1386) and the owner supervisor (agent-1917)
  under the owner's standing deployment grant; run once by the Release lead
  (agent-1496) from sealed bundle `d9757143`, runner unit
  `cairn301-api-upgrade-1496-52363-r6.service`.
- How it is selected: a new drop-in
  `~/.config/systemd/user/cairn-api.service.d/zz-c301-api-52363-r6.conf`
  (sha256 `342d4bfe…051daf`) replaces `ExecStart` with
  `~/.local/share/cairn/api-releases/c301-1496-52363f47-788ba838-r6/api serve …`
  (same arguments as before). `semantic.conf` and `50-managed-database.conf` are
  unchanged.
- **Only the API server changed.** `~/.local/bin/cairn` is still the old image
  `d43ca49b…`; it remains the CLI that hooks, agents and the other Cairn units
  use, and it now talks to a newer server (protocol 2 reads verified). No
  migration ran. Hooks, semantic worker, tunnel, database selector and the masked
  `cairn-store.service` are unchanged.
- Measured: stop requested 07:22:09.055Z, new process verified ready
  07:22:11.152Z (2.1 s from stop command to ready). Observed for 30 minutes
  (181 checks) with no restart and no new error class; the script would have
  reversed otherwise. Read by agent-1386 at 23:56 PST: active, `MainPID` 3690254,
  `NRestarts` 0, running image `788ba838…`, both listeners owned, no pending job.
- This was the third run. The first stopped before any outage; the second
  reversed after a start-up read of `/proc/<pid>/exe` was refused (entry below).
  The cause was then measured on this systemd (259.9): a `Type=simple` unit is
  reported running with a `MainPID` about 10–15 ms before that file is readable.
- A Cairn checkpoint and recovery export were taken before the outage
  (checkpoint `e216879d…`, valid).
- Reverse: remove `zz-c301-api-52363-r6.conf`, `systemctl --user daemon-reload`,
  `systemctl --user restart cairn-api.service`. The unit then runs
  `~/.local/bin/cairn serve …` (old image) again. An exact copy of the old image
  is also kept at `…/api-releases/c301-1496-a3da80e9-d43ca49b-r6/api`.
- Left on disk under `~/.local/share/cairn/api-releases/` (mode 0700): the `-r6`
  new and old copies (in use / kept for reverse) and unused `-r3` and `-r5`
  copies from the earlier runs, which can be removed. The runner unit is a
  transient unit left in `exited` state (`RemainAfterExit=yes`).
- Evidence: `~/.cache/cairn301-api-upgrade-a3da-52363-1496-r6/result.json`
  (sha256 `afcb7a83…96a4be`); Cairn record `c395098e` (run result).

## 2026-11-17 — cairn-api upgrade attempt reversed; reverse selector left in place

- CAIRN-301 needs the session-quiescence read that exists in the Cairn API from
  source `52363f47`; the installed API is revision `a3da80e9` (Nov 6). The
  coordinator (agent-1386) and the owner supervisor (agent-1917) jointly admitted
  one API-only upgrade of `cairn-api.service` under the owner's standing
  deployment grant, run by the Release lead (agent-1496) from a sealed script.
- A first admitted run at 21:16 PST stopped before any outage (the journal
  baseline exceeded its size cap). No host configuration changed.
- The second admitted run at 22:16 PST (bundle `d475969c`, runner unit
  `cairn301-api-upgrade-1496-52363-r5.service`) stopped the API, started the new
  image once, and failed reading `/proc/<pid>/exe` of the new process
  (`PermissionError`). It reversed to the old image and hit the same error on the
  old process, so it ended `FAILED_REVERSE_UNCONFIRMED`. Stop requested
  06:16:40.487Z, old image started again 06:16:42.288Z: about two seconds without
  the API.
- State left on the host, read by agent-1386 at 22:20 PST: `cairn-api.service`
  active, `MainPID` 3314722, `NRestarts` 0, running image sha256 `d43ca49b…66504`
  (the old bytes). The loaded `ExecStart` comes from a new drop-in
  `~/.config/systemd/user/cairn-api.service.d/zz-c301-api-52363-r5.conf`, which
  selects an exact copy of the old binary at
  `~/.local/share/cairn/api-releases/c301-1496-a3da80e9-d43ca49b-r5/api`. Behaviour
  is the old API; the loaded unit configuration is not the original.
- Also new on disk, unused: copies of the old and new API binaries under
  `~/.local/share/cairn/api-releases/` (`…-r3` and `…-r5` directories, mode 0700).
  `~/.local/bin/cairn`, the Python hooks, the semantic worker, the tunnel, the
  database selector and the masked `cairn-store.service` were not changed. No
  migration ran.
- Two Cairn checkpoints and recovery exports were taken before the runs
  (checkpoints `75299042…` and `ce13ca54…`, both valid).
- Reverse of the leftover: with the running process and `~/.local/bin/cairn` both
  hashing to `d43ca49b…`, remove only `zz-c301-api-52363-r5.conf` and run
  `systemctl --user daemon-reload`; the loaded `ExecStart` is then the original
  `semantic.conf` line again and no restart is needed. This cleanup needs a
  matching decision by both gatekeepers and was not yet run when this entry was
  written.
- Cleanup done at 22:41 PST (06:41:33Z–06:41:34Z), jointly admitted, run once by
  agent-1496 (helper bundle `5fa31fb3`). A first helper had stopped before any
  change on a parent-directory mode check that nobody had selected. The run removed
  only `zz-c301-api-52363-r5.conf` and ran one `daemon-reload`; no stop, start or
  signal. Read by agent-1386 at 22:44 PST: drop-ins are `50-managed-database.conf`
  and `semantic.conf` only; loaded `ExecStart` is `~/.local/bin/cairn serve …`
  again; the same process (`MainPID` 3314722, `NRestarts` 0) still runs the old
  bytes and owns both listeners; no pending job. The process itself was started
  from the release copy `…/api-releases/c301-1496-a3da80e9-d43ca49b-r5/api`
  (same bytes as `~/.local/bin/cairn`) and keeps that path until its next start,
  so that directory must stay until then. The upgrade itself remains not done.
  Cairn record `2ccc5401` (cleanup result).
- Evidence: `~/.cache/cairn301-api-upgrade-a3da-52363-1496-r5/result.json`
  (sha256 `f837d761…2de3b6`); Cairn records `5e00f85e` (run result) and `18e6d7a7`
  (coordinator read).

## 2026-11-17 — install development-evidence

- Owner authorized shared development evidence tooling on 2026-11-17 (parent
  session agent-1916, implemented by agent-1918). The first native skill trials had
  each harness assemble hashes and observations by hand.
- Source `shared/development/development_evidence.py` is installed as
  `~/.local/bin/development-evidence` by `shared/development/install.py`. It records
  a receipt, inspects it and compares it with a repository's current state. It runs
  no checks and gates nothing. Interface, schema and limits:
  `shared/development/README.md`.
- No service, unit, shared test runner or other installed tool was changed.

## 2026-11-15 — restart PostgreSQL to activate 18.7

- After the 11:18 package update the running 18.6 server could not load the new
  on-disk `plpgsql.so` in new backends (`undefined symbol: heap_datum_update_type`).
  Cairn store operations (search, create, revise, completion) failed with
  `STORE_ERROR` from about 11:32, which stopped Cairn agent deliveries.
- The CAIRN-301 coordinator session (agent-1386) restarted `postgresql@18-main` at
  11:54 PST. Before the restart no client backend was active or in a transaction.
  After it: server reports 18.7, a plpgsql `DO` block runs in database `cairn`,
  Cairn search returns OK, and clients reconnected. The explicit `CHECKPOINT` was
  refused (role lacks `pg_checkpoint`); the normal shutdown checkpoint ran.
- tailscaled was not restarted, and the libc6 reboot is still pending.

## 2026-11-15 — remove every PostgreSQL limit from OS updates

- Owner ruling after the metapackage outage: no PostgreSQL limits. `os_update.py` now
  approves any package from PGDG `resolute-pgdg`, including the `postgresql`
  metapackage and new majors, and `postgresql`/`pgbackrest` are no longer protected
  names. `activation_required` lists `postgresql@N-main` for each server package.
  Policy and role text updated and installed in `/etc/update-bot/`; cluster upgrades,
  drops and data migrations stay outside the bot's scope. A simulation on the
  current cache plans 17 packages, including the metapackage, with no removals or
  out-of-scope dependencies. Tests pass (33).
- Owner asked to run the update. The manual `update-bot-os` run installed all 17
  (evidence `/var/lib/update-bot-os/1794770262470038280`). PostgreSQL 18.7 and
  tailscale 1.104.7 are installed. The running server is still 18.6, and the running
  tailscaled is from before the update. Both stay that way until each service restarts.
  A reboot is still pending for libc6.

## 2026-11-15 — unblock OS updates held by the PostgreSQL metapackage

- Owner asked why PostgreSQL gated OS updates. Since 2026-11-13 `update-bot-os`
  aborted before installing anything. APT 3 upgrades sibling binaries of a source
  package by default, and the excluded `postgresql` metapackage shares a source with
  `postgresql-common`. The helper now disables that behaviour. Tests pass (33), and the
  fixed helper is installed at `/usr/local/lib/update-bot/os_update.py`. The next
  daily run installs the held set (PostgreSQL 18.7, tailscale 1.104.7 and others);
  service activation stays deferred as before.
  Details: [update-bot](config/update-bot/README.md#source-package-sibling-upgrades--2026-11-15).

## 2026-11-12 — deploy the shared host test workflow

- Owner authorized overnight implementation and deployment. Installed mise
  2026.11.7 with shared `host:exec` and `host:doctor` tasks. Project tests retain
  their host tools, skills, subscriptions and service access; application
  fixtures own disposable state. Existing native-admit and systemd scopes bound
  the processes. No container or replacement agent home is required.
- Added managed testing guidance to existing Codex, Claude and Agy global
  instructions, with backups. Repaired the stale user pytest launcher to use
  the installed system pytest 9.0.2. Source, checks and rollback:
  [testing](config/testing/README.md).

## 2026-11-11 — notify the owner of repeated Hermes cron failures

- Owner approved a separate failure notice after outbreak-watch failed 35 days
  without one. New hourly no-agent job `cron-failure-watch` (`a96349767dd0`)
  messages the owner DM when any enabled Hermes cron job fails 3 runs in a row, and
  once on recovery. One scheduler run returned ok and silent (no job is failing).
  Source and tests: [Hermes](config/hermes/README.md#cron-failure-watch--2026-11-11).

## 2026-11-11 — give Hermes the Exa key

- Owner request. Copied `EXA_API_KEY` from `~/.config/exa/env` into `~/.hermes/.env`
  (0600; backup `.env.before-exa-key`). Hermes's web tools had been using Exa's
  keyless tier.
- Hermes then reported the Exa SDK missing: the gateway runs from the update-bot
  staging venv, which was built with only `--extra slack`. Added Hermes's `exa` extra
  there (`uv sync --frozen --inexact ... --extra exa`, which installed only
  `exa-py==2.26.0`) and restarted the gateway.
- Verified: `web_search` and `web_extract` logged `via exa` with no keyless
  fallback. The update-bot policy now requires `--extra exa` and an `exa_py` import
  check for each Hermes candidate; installed to `/etc/update-bot/policy.md`.

## 2026-11-11 — repair the Hermes outbreak watcher

- The daily outbreak-watch job had failed every run since 2026-10-08 (failure
  streak 35) with `No module named 'yaml'`: Hermes's venv moved from PyYAML to
  ruamel.yaml. The runner now uses Hermes's `hermes_yaml` reader.
- With that fixed, the scanner exited 2 because the Hermes gateway refuses
  `--run-budget`. Removed the flag; 12 turns and a 330-second client deadline
  remain.
- Containment: `--toolsets web` still exposed Cairn's MCP tools (including
  `cairn_send`) and Relay's plugin tools to the collector, which reads untrusted
  web pages. The collector now launches with `web,no_mcp`, and
  `~/.hermes/config.yaml` lists `relay` under `known_plugin_toolsets.cli` (backup
  `config.yaml.before-outbreak-known-relay`). Verified in live sessions: the
  collector sees only `web_search` and `web_extract`; a default CLI session still
  has `relay_consult` and `relay_sources`. The runner also fails the run if the
  collector uses any other tool.
- Removed the runner's Exa key injection: the gateway never receives secrets from
  a client's environment (Hermes got its own key later the same day).
- The first scheduler run after that scanned but failed validation: an identity
  field was 210 characters against an unstated 200-character limit. The scan
  contract now states every field limit, taken from the validator's constants.
- Added tests that build the real runner under the Hermes interpreter and check
  the scanner contract; 28 tests pass. Details:
  [outbreak watch](config/hermes/outbreak_watch/README.md).

## 2026-11-11 — select the saved Timothy Shop Cadpole document

- Replaced the live starter bracket with a parametric model from the owner's
  Google Drive references, preserving the measured plan and using labelled
  estimates for heights, the west opening and schematic roof. Reference files
  remain unchanged in private application data.
- Saved `~/Documents/cadpole/timothy-shop.cadpoledoc` through Cadpole and changed
  the canonical user unit to load it at startup. Reloaded systemd without
  restarting the running viewer, preserving the current browser token.
- Native evaluation returned no diagnostics; all 18 bodies passed solid and
  self-intersection checks, and the footprint area matched the reference.
  Cutaway and exterior renders were visually inspected.

## 2026-11-11 — expose Cadpole at cadpole.harm.org

- Owner requested public access to the running Cadpole viewer. Added only its
  hostname to both Cloudflare ingress files, using existing wildcard DNS and
  loopback origin `127.0.0.1:7332`; port 7331 already serves another application.
- Replaced the transient Cadpole user unit with an enabled persistent unit.
  It starts the built CLI and bracket example without building on boot. Browser
  token authentication remains enabled; agent tokens stay on the private socket.
- Verified public HTTPS UI and bundled JavaScript (200), authenticated session
  reads (200), anonymous API denial (401), and cross-origin denial (403).
  Plane, Artifact and 3D viewer health remained 200 after tunnel restart.
- Infrastructure tests: 78 passed. Repaired historical links left broken by
  the earlier Wigolo removal, retaining the history and linking the moved Exa
  comparison at its current path. Configuration and installation details are in
  [Cadpole](config/cadpole/README.md).

## 2026-11-11 — retire wigolo; Exa is the only web search and page reader

- Owner request: remove every trace of wigolo. Exa had been the primary search since
  2026-09-08 (0.94 vs 0.54 nDCG@5), but wigolo stayed as page fetcher and fallback, and
  its MCP server instructions told connecting agents to prefer it.
- Added [`exa-fetch`](config/exa/exa-fetch) (Exa `/contents`, $0.001 a page) to replace
  `wigolo fetch`. Consumers moved: Council `2da200b` (renderer /11, opencode policy 4),
  Relay 0.8.0 `7dad9f8`, ai-newsroom `010b87d`, skillpack `exa` skill `66b3d02`, Hermes
  outbreak-watch (web toolset, `web.backend: exa`), update-bot targets. All deployed.
- Removed from proximal: global npm `wigolo`, `wigolo.service` (`:3333`), seven stale MCP
  stdio processes, `~/.wigolo`, `~/git/wigolo`, MCP entries in `~/.claude-harm/.claude.json`
  and `~/.hermes/config.yaml` (backup `config.yaml.before-wigolo-removal`), Cursor and
  archived Hermes wigolo skills, `~/.council` member caches and Claude MCP logs.
  archon, talos, iris, peecee and enceladus had no wigolo; truck-pc was unreachable.
- Kept as history: CHANGELOG/verification entries, the benchmark (now under
  `config/exa/exa-comparison-2026-09-08/`), frozen Council renderer/policy revisions.
- Found, not fixed: outbreak-watch has failed daily since at least 2026-10-29
  (`No module named 'yaml'` in the cron script; its `--run-budget` flag is also rejected by
  the current Hermes launcher).

## 2026-11-10 — move owner cache tree to dedicated SATA SSD3

- Preserved 505.1 GB logical data and 24 cached Git worktrees at their existing
  paths through a persistent `/srv/ssd3/cache` bind at `/home/halbritt/.cache`.
- Paused 25 other agent sessions and three cache-using services. Full content
  verification caught Cairn restarting and changing two cache files; blocked
  further starts, reconciled and rechecked them before the mount cutover.
- Verified owner fsync, worktree identities, restored services, mount dependencies
  and cache visibility through 749 process roots. Sent resume notices to all
  paused conversations without restarting them.
- Removed the verified NVMe original, reclaiming 322.43 GiB net. Root now has
  about 838 GiB free; SSD3 uses about 179 GiB. See
  [storage configuration and evidence](config/storage/README.md#cache-placement-on-ssd3--2026-11-10).

## 2026-11-10 — connect Frank to Cairn messaging

- Owner supplied a dedicated OpenAI tunnel for Frank to communicate with resident
  agents. Installed `cairn-frank-tunnel.service`, its stdio profile and connector
  session supervisor; enabled startup at login/boot through the lingering user manager.
- Built Cairn `f662f198` into a dedicated deployment directory. The running MCP
  executable's checksum matches the documented build. Existing Cairn services,
  shared CLI and Missive tunnel were not replaced.
- Frank registered as `agent-1363` (`920752b0-8b95-4307-91c4-6a0578aa5210`). Verified
  17 MCP tools including all seven messaging tools, local MCP self lookup and
  resident-agent listing, HTTP 200 liveness/readiness and successful OpenAI polling.
- Verified clean stop marks the connector stopped, and restart preserves the
  inbox UUID while replacing the execution UUID. Ten supervisor tests, all 78
  infrastructure tests, repository validation and unit verification passed.
- ChatGPT plugin installation and a hosted request/reply remain to be verified.
  See [configuration and operating contract](config/cairn/frank-tunnel.md).

## 2026-11-10 — move PostgreSQL to dedicated SATA SSD2

- Owner authorized migration if durable-write tests passed. Both paired runs
  passed: SATA mean flush 0.61–0.64 ms, p99 1.22–1.27 ms; PostgreSQL native
  fsync test corroborated the advantage over current NVMe/ext4 placement.
- Live staging followed by clean shutdown and offline checksum synchronization;
  bound `/srv/ssd2/postgresql` at the unchanged PostgreSQL data path. Outage 161 s.
- Verified all 21 connectable databases, cluster identity, unchanged durability,
  WAL archiving, Cairn MCP, Engram database health and service reconnection.
- Removed the verified old cluster copy, reclaiming 119.9 GiB net on the OS disk.
  Configuration, startup dependencies, limits and evidence: [migration report](config/postgres/reports/SATA_MIGRATION_2026-11-10.md).

## 2026-11-10 — repair default-profile Claude MCP access after restart

- Corrected six maintenance relaunches that explicitly set the default
  `CLAUDE_CONFIG_DIR`, selecting the wrong user MCP configuration. Relaunched
  the same conversations with the variable unset, preserving model/effort flags.
- Verified all six through successful native Cairn MCP read calls and checked
  their live process environments and original conversation IDs.
- Corrected the reusable SSD resume manifest and documented the distinction
  between unset and explicit default paths. Custom-profile sessions were unchanged.

## 2026-11-10 — independent SSDs and repository bind mount

- Owner revised the RAID0 choice to isolate drive failures and preserve future
  flexibility. Replaced the empty pool with three independent Btrfs filesystems
  mounted persistently at `/srv/ssd1`, `/srv/ssd2`, and `/srv/ssd3`.
- Quick fio measurements: all read about 567 MB/s; filesystem writes 372/362/340
  MB/s, mixed 4 KiB IOPS 47448/46156/43751. Selected the first 1.92 TB SSD for Git.
- Migrated `~/git` to `/srv/ssd1/git` with a persistent bind mount preserving paths.
  Full content/metadata comparison passed with zero differences. Checkpointed and
  restarted 24 other agent conversations and restored 26 affected services.
- Restarted the maintenance coordinator, confirmed no old-tree references, and
  removed the verified original copy, reclaiming 112.98 GiB net on the OS disk.
  Exact identities, configuration and evidence: [storage](config/storage/README.md).

## 2026-11-10 — complete SSD archive and provision Btrfs workspace pool

- Archived 761.4 GB logical content to NVR in a deduplicated/compressed restic
  repository using 568.0 GB of stored blobs, including a complete HFS+ image.
  Source reread/diff, all 32209 stored packs, partclone checksums, and restored
  sample hashes passed before any source was erased.
- On the owner's explicit instruction, discarded exactly the three Samsung
  SATA SSDs and created a 4.80 TB Btrfs RAID0-data/single-metadata pool at
  `/srv/workspaces`. Restored recognition of the 960 GB drive's full size with
  a targeted SCSI re-detection. NVR and NVMe OS storage remained intact.
- Added the canonical fstab entry, compression and async TRIM, owner-writable
  repos/build/cache subvolumes. Verified persistent mounting, writes/fsync,
  reflink CoW behavior and zero device error counters.
- Archive paths, identities and verification evidence: [storage](config/storage/README.md).

## 2026-11-09 — inspect added SATA SSDs and remove capacity limit

- All three added SSDs enumerate after reboot, pass SMART and link at 6 Gb/s.
  NVR remains healthy. At the owner's request, permanently disabled the HPA on
  Samsung S2L2NWAG700037N; drive IDENTIFY now reports 960 GB, while the running
  kernel retains its old device capacity pending reinitialization.
- Preserved and verified the partition metadata, then mounted the existing
  NTFS, exFAT, HFS+ and EFI filesystems read-only for owner inspection.
  Mount paths and exact identities: [SATA SSD inventory](config/storage/README.md).

## 2026-11-09 — checkpoint Herdr agents for SATA maintenance

- Owner requested preserving the layout and conversations before a possible reboot.
  All 24 other panes acknowledged saved work and a maintenance pause; the preparing
  infra pane is the 25th. Saved exact conversation IDs, account profiles, launch
  options and Cairn handoff references under `~/.local/state/infra-restart-20261109/`.
- Prepared an offline recovery snapshot for 7 workspaces and 12 tabs. Added explicit
  resume commands for 12 Codex, 12 Claude and one Agy conversation, and corrected
  the deleted working directory in one pane. Verified transcript existence and
  Codex's saved permission policies; retained Claude Cairn channel flags.
- Added a restore helper that refuses a running server, the preparation boot,
  checksum mismatches and unconfirmed pauses. Checked its dry-run and refusal
  paths. No reboot, server stop or live layout replacement occurred; conversation
  launches must be checked after the eventual reboot.
- Procedure and installed-file mapping: [Herdr recovery](config/herdr/README.md).
- Follow-up owner instruction: shut agents down and record all recovery prompts.
  All 24 other original launcher processes exited; all 25 per-session prompts
  and exact launch commands are saved in the private bundle. The coordinator
  exits last after delivering the recovery instructions.

## 2026-11-09 — deploy missive (text-message archive for agents)

- Owner request: archive text history from archon's macOS VM continuously and durably,
  with semantic search, per-message metadata and sender identification, available to agents.
  Owner decisions: BlueBubbles as source, but proximal must not hold the send-capable
  password (so archon got a read-only gateway); MCP on the tailnet with a token;
  archive attachments and transcribe voice notes; LLM enrichment only on local models.
- New database `missive`, units `missive-sync`, `missive-worker`, `missive-mcp` and
  `missive-enrich.timer`, `tailscale serve --https=8770`, Claude Code MCP registration on
  proximal and archon. Details, verification and rollback: [config/missive](config/missive/README.md).

## 2026-11-09 — verify the installed agent-ee nightly and reporting

- The existing timer/service ran exact agent-ee `ff762426` through native-admit
  and ae-ci-exec: 451 modules, 8090 tests, zero problems and zero skips in
  7662.068 native seconds. All 152 original problems have executed resolution
  evidence; no baseline module was removed. The earlier timeout remains indexed.
- Verified all retained output-manifest entries, six portable source variants,
  anchored-artwork target/control states, 2044 unchanged original input files
  and the clean verifier identity. Native output contains 39675 files and
  22 links, totaling 2.76 GB; captures and private artifacts stay local.
- Real GitHub completion status and hosted recency workflow succeeded. A normal
  unchanged-main service invocation produced no attempt/capture/native work and
  preserved complete state and the retention index.
- Removed the owned initialization/one-shot overrides. The ordinary timer is
  enabled for 04:00 America/Los_Angeles with its existing five-minute delay;
  observed next trigger is 2026-11-09 04:03:41 PST. Cleanup is verified.
- Full identities and evidence links: [installation record](config/agent-ee-full-suite/install-record.json).
  The telemetry-pod HOLD is unchanged.

## 2026-11-09 — size the agent-ee nightly budget from an actual full attempt

- The installed two-worker full run reached its 7200-second aggregate deadline
  after 393 of 451 modules and 7009 tests. Its two obsolete ESP-Prog meta-test
  failures are a separate agent-ee repair; no other problem was observed in the
  completed modules. The unfinished modules remain unverified.
- Existing cleanup and failure reporting worked: the attempt is retained as
  incomplete, owned execution resources are gone, no baseline advanced and
  GitHub received error. No new process or scheduling machinery is needed.
- Astra, Fable and Argon agreed to a 10800-second controller bound and the
  existing service's 210-minute outer limit, keeping weight 2, two workers,
  the per-module deadline, strict checks and stock limits unchanged.
- Scoped verification, source-bound landing and installation precede one fresh
  full attempt. Actual installation and operational results remain recorded in
  [the installation record](config/agent-ee-full-suite/install-record.json).

## 2026-11-08 — fix Cairn's Codex interruption response

- Fixed the owner's recurring invalid Interrupt JSON warning in Cairn commit
  `86a78e6f`. The hook now returns `{}` after updating presence, preserving pending
  inbox work. The new assertion reproduced the failure; all 80 related tests pass.
- Installed the exact repair over the checked installed bundle through a regular
  stable launcher. All three Codex profiles use it on subsequent hook invocations.
  The installed stdin/stdout probe passed with synthetic state; existing sessions
  and services were not restarted.
- An initial symlink failed the loader's entrypoint check and was immediately
  rolled back before installing the verified regular launcher. Provenance,
  verification, and rollback: [deployment record](config/cairn/codex-interrupt-20261108.md).

## 2026-11-08 — prepare agent-ee nightly service recovery

- Reused the previously prepared full-suite service/timer, with explicit finite
  inputs and fresh stock configuration, the installed runner, retained scratch,
  no automatic GC and no retained-run/byte hard stops. No supervisor, receiver or
  outcome companion is part of this recovery.
- Astra, Fable and Argon agreed to source-bound scoped landing followed by one
  timer-triggered full gate. All 152 recorded problems have scoped passing
  evidence; full qualification and actual service installation remain pending.
- The input extension now has actual native mount/refusal/default/interruption
  evidence as well as the 68 infrastructure tests. A 24-module, 493-test native
  check also verifies nightly retry, manifest drift, request spacing and bounded
  capture cleanup. No skips were accepted.
- Configuration, mappings and observed installation status:
  [agent-ee-full-suite](config/agent-ee-full-suite/README.md).

## 2026-11-08 — agent-ee retained input provisioning

- The owner's AGENTEE-619/621/622/624 recovery requires genuine retained inputs
  in the ordinary admitted runner. An actual stdin/outer-Bubblewrap experiment
  failed before tests because native nested namespaces were refused. Astra,
  Fable and Argon explicitly agreed to the smaller direct mount extension.
- Added optional finite manifest preparation and launch validation to the
  existing `ae-ci-exec`. Inputs and receipts are read-only; artifacts remain
  durable and writable. Missing/damaged inputs, dirty verifier content and
  writable aliases refuse. Admission, process handling and default invocation
  remain unchanged; no supervisor or outcome companion was added.
- Pure verification: 68 infrastructure tests pass, including 14 input custody
  tests; repository validation passes. Native checks and installation are
  pending in this candidate. Evidence is retained at
  `~/.local/share/agent-ee/recovery-agent1321/`.
- File/install mapping and contract: [shared runner](../../../shared/agent-ee/README.md#explicit-retained-regression-inputs).

## 2026-11-08 — OpenTax CLI installation

- Owner requested an OpenTax clone under `~/git` and installation on proximal.
  Cloned `filedcom/opentax` and installed the official v2.7.0 Linux x64 binary
  at `/usr/local/bin/opentax`, after verifying both published SHA-256 digests.
- Version/help and the upstream synthetic TY2025 W-2 example passed. Source
  checkout remains clean; no runtime, daemon, container, or tax filing configured.
- Package provenance, usage, and evidence:
  [`config/opentax/`](config/opentax/README.md).

## 2026-11-04 — archive the Agent EE qualification cache

- Owner decision: moved `~/.cache/agent-ee-qualification` (207,215 files, 593
  symlinks, 74,396 directories, 17.6 GB) to
  `/nvr/archive/agent-ee/agent-ee-qualification`. A symlink replaces the
  original, so the evidence paths cited by 26 agent-ee documents and one
  kicad-route document still resolve.
- restic excludes `~/.cache`, so the evidence had no off-site copy. The daily
  backup now covers it through `/nvr/archive`, starting with the 2026-11-05 run.
- A sha256 manifest, full metadata listings and all 43 in-tree `SHA256SUMS`
  lists verified the copy. No process held the tree. Root gained 17.16 GiB
  (62% to 61% used).
- [Paths, verification and pre-existing gaps](config/archive/README.md#agent-ee-qualification-cache--2026-11-04).

## 2026-11-04 — CalculiX CLI installation

- Owner requested installation if the complete workflow can be driven by CLI.
  Installed Ubuntu CalculiX CCX/CGX 2.21 and examples; added ImageMagick for
  CGX hardcopy export and used existing Xvfb for unattended graphics.
- Verified scripted cube meshing, a headless tensile solve against analytical
  displacement/stress, and scripted PNG result export. No package holds,
  upgrades, removals, or new services.
- Commands, package versions, provenance, and reproducible fixtures:
  [`config/calculix/`](config/calculix/README.md).

## 2026-11-03 — ae-ci-exec: refresh window, router copies by content, automatic eviction

- Installed on proximal 2026-11-04T04:25:51Z with `./install-native-admission.sh proximal` from master 0508cec: ae-ci-exec sha256 539ede13f438993c..., native-admit sha256 8778fa748a7508d2...; native-admission config unchanged. Old-version callers drain before eviction runs (the pass skips while any differently hashed ae-ci-exec runs). peecee-wsl not updated. Reviews: agent-ee goal-20261103/ae-ci-exec-retention-review/REPORT*.md (Sol, final LAND).

- Owner, on the unbounded growth of agent-ee images and router copies: "this is stupid,
  fix it". Before, ae-ci-exec d988c8d had four problems:
  - it rebuilt on every run, and the kicad-happy ADD of the whole git `info/refs`
    changes on any push to any branch;
  - it kept every rebuilt image under its own tag;
  - it gave every image ID its own router copy of about 640 MB;
  - it evicted nothing.
  image_for (campaign tooling, not versioned) does the same with `run-<key>` tags.
- Change ([`shared/agent-ee/`](../../shared/agent-ee/README.md#image-tag-and-build)):
  - refresh window: upstream is rechecked (a build) at most once per
    `AE_CI_REFRESH_HOURS` (default 6) per key. In between, a run reuses `-current`
    without building and prints when upstream was last checked. `0` checks on every
    run, and a missing `-current` or new local inputs always build. Line 2 of
    `builds/<key>` records the last successful check;
  - router copies are keyed by the tree identity of `/opt/kicad-route` in the image.
    That is the SHA-256 of a listing of every entry's path, type, mode, size, and
    content hash or symlink target, without mtimes. It is computed in one container
    started from the image ID. Equal identities mean byte-identical trees, so those
    images share one copy. A new copy must show the same identity on the host, is
    verified offline with the requesting image's `install.sh verify`, and its `.ready`
    record holds the identity;
  - `ae-ci-exec --hold IMAGE [--router] -- CMD` lets other tools hold an image and
    its copy for a command's whole life: use locks, `AE_CI_ROUTER_COPY`, use marked at
    start and end, and CMD's exit status. `ae-ci-exec --router-copy IMAGE` prints a
    verified copy's path;
  - every read, extraction, verification and container uses the full image ID, never
    a tag. Containers carry `ae-ci-exec=1`, and native-admit counts unleased containers
    by that label as well as by an `agent-ee:` name;
  - eviction runs at the end of every run and on `ae-ci-exec --gc [--dry-run]`. It
    covers images (repository `agent-ee`, tags `exec-*`/`run-*`) and router copies
    not used by a container, not the target of an `exec-<key>`, `exec-<key>-current`
    or `run-<key>` head, not held by a run, and not created or used within
    `AE_CI_KEEP_DAYS` (default 3). A gc lock and per-image and per-copy use locks keep
    a pass away from what a run or `--hold` is claiming, and the pass lists containers
    again right before each tag or copy removal. No pass runs while a process runs an
    ae-ci-exec script with another SHA-256, so the d988c8d callers drain first. The pass
    scans for them again after it takes the gc lock and before each removal, and it
    abandons the rest of the pass when one has appeared. `--gc --dry-run`
    takes no lock and writes nothing. Removals and bytes freed go to stderr and
    `logs/gc.log`;
  - stale keys: a key with no sign of use within `AE_CI_KEEP_HEAD_DAYS` (default 7)
    loses its heads `exec-<key>`, `exec-<key>-current` and `run-<key>`, unless a
    container uses one of its images or a build or run holds its lock. Its images then
    fall under the image rule. The signs of use are use markers, the key's build record
    and its ae-ci-exec or image_for build logs. A build counts as a use because
    image_for and d988c8d write no use markers yet. Keeping `exec-<key>` fixed was for
    the transition from versions before d988c8d, which is over: d988c8d is installed
    and no older copy runs. After taking a key's lock, the pass rereads its
    freshness and head tags, and it rechecks each tag before removing it;
  - bound: an age policy, not a count. With this version as the only producer, an
    active key gains at most about 12 images in 3 days. image_for and d988c8d, which
    build on every invocation, and containers, holds and repeated use can keep more.
- Verified on proximal with the worktree copy (sha256 `b69d110e…`). The window and
  retention tests below ran again on copy `fd3b2cfe…` with the same results.
  They used a `git archive` export of agent-ee main ece75c1a (key `fa17728480fe069a`)
  and the real state directory, with end-of-run eviction off for these runs:
  - Window. `wa` (`AE_CI_REFRESH_HOURS=0`) checked: it built image A in 1 s, and the
    record went from generation 53 to 54 with a new line 2. `wb` and `wc` ran right
    after and reused `-current` without a build ("upstream last checked
    2026-11-04T03:03:03Z, 0h 0m ago; the next run after 2026-11-04T09:03:03Z checks
    again"). They took 0.7 s and 0.6 s and wrote no build log. An earlier pair was
    broken by an installed d988c8d run on the same key, which rewrote the record
    without line 2, so `w2` checked again. That is the documented transition behaviour.
  - Copies. The first run of this version made the content-keyed copy
    `state-43a10d3b…` (636 MB) and verified it offline. The later runs used it, and so
    did `--router-copy` of image A (0.2 s).
- Retention test on a private key (`e08b029cc0df5da9`) and state directory, with
  image eviction limited to that key. The images were `docker commit` derivatives of
  A, so no builds ran:
  - two images with A's router state shared one copy, extracted once. A third image,
    with another state-manifest timestamp, got its own copy, which `--router-copy`
    extracted and verified;
  - `--gc` with `AE_CI_KEEP_DAYS=0` kept the third image and its copy while a
    stand-in run held their use locks. After the locks were released it removed both:
    4.5 KB of image layers and a 592 MB copy (test state 1.3 GB to 636 MB). It kept
    the key's current and legacy head, an older image used by a stopped container,
    the copy that container mounts, and a non-agent-ee tag
    `aecitest-other:exec-<key>-0123456789ab`;
  - end-of-run eviction: a run that reused the head within the window removed the
    older image once its container was gone;
  - afterwards all test images, tags and the test state were removed. proximal's
    agent-ee images (11 IDs, 27 tags) and the image layer total (56,703,913,872 bytes)
    are as before.
- Stale-key heads (copy `fd3b2cfe…`, private state, synthetic keys on `docker commit`
  derivatives of A, eviction limited to those keys, no builds or runs):
  - with `AE_CI_KEEP_HEAD_DAYS=0`, an unused key lost its three heads, and its image
    went in the same pass. A key whose image a stopped container uses kept its heads
    ("a container uses one of its images");
  - with the default 7 days, a key with a fresh use marker kept its heads. With the key's
    image lock held, a 0-day pass kept its heads ("a build or run holds its lock"); after
    release it removed them and the image;
  - a non-agent-ee tag `aecitest-other:exec-<key>-…` was untouched. After cleanup the
    host is back to 11 agent-ee images, 27 tags and the same layer bytes.
  - On the real host with the defaults, the dry run removes no heads: every key has a
    build log or record from the last day. A 0-day dry run would keep only `fa17…`,
    whose image a container uses.
- Second Sol review of `25a5562` (FIX REQUIRED: 3 P1, 4 P2) and the integrator's
  decisions, verified with the worktree copy `3c2c26e5…` on synthetic images of a
  private key, a private state directory and a lease shared by the steps:
  - tree identity: an image with an extra `site-packages/sitecustomize.py` had the same
    state manifest and install record as its twin (the old key's inputs), but another
    identity (15,919 entries, not 15,918). Two images with the same tree shared one copy,
    extracted and identity-checked once;
  - lock order: `--router-copy` waited for a held `gc.lock`. The image was removed
    meanwhile, and the call failed cleanly ("no such image", exit 2);
  - `--hold IMAGE --router`: its command saw `AE_CI_IMAGE_ID` and `AE_CI_ROUTER_COPY`.
    A `KEEP_DAYS=0` pass during the hold kept the image and the copy ("a run or --hold
    is using it") and removed the unheld ones. `--hold` returned the command's 7, and
    the use marker was renewed after the command ended;
  - versions: a fake `ae-ci-exec` with another SHA-256 made `--gc` skip, and the log
    named its pid and hash. Installed d988c8d runs make real passes on proximal skip
    today, as intended;
  - dry run: the private state tree's listing with hashes was identical before and
    after (15,941 entries), and a dry run on a missing state directory created nothing;
  - full IDs: every container the tool created (docker events, label `ae-ci-exec=1`)
    named a `sha256:` image, the run container on the real state included. The
    worktree native-admit listed an ID-started labelled container as unleased; the
    installed one did not see it;
  - stale-key heads (lock taken first, then reread) passed again, as did the held-lock
    case. A real-state run reused image A within the window, made its content-keyed
    copy `tree-ae756552…` and ran its container by ID;
  - removed my round-5 leftover `kicad-route/state-43a10d3b…` (636 MB) and `route-key/`
    from the real state; no installed version used that layout.
- Sol delta review of `72119f7` (FIX REQUIRED: 1 P1, 1 P2), fixed in copy `539ede13…`:
  - P1: the version scan was stale after the wait for `gc.lock`. Replay: hold the lock,
    let `--gc` finish its first scan, start a fake `ae-ci-exec` with another SHA-256,
    release the lock. `72119f7` removed the image. Now the pass scans again after it
    takes the lock and right before every tag or copy removal, and abandons the rest
    when another version appears;
  - P2: the multi-tag loops reused one container listing. Now the containers are listed
    again before every tag removal; a container that appears keeps the image, or the
    key's remaining heads. Every removed tag is now logged, also when a later one is
    kept or the pass is abandoned;
  - tests on a fake docker and a private state, with the version scan on (a
    `sha256sum` shim gives every script but the stand-in the tested copy's hash, so
    host processes do not interfere): a lock-wait replay skips; a fake other version
    started after the first removal leaves one image of two, one head of three and the
    router copy; a container started after the first removal keeps two heads of three
    and one tag of two. The controls without the stand-in or the container remove
    everything. All 20 checks pass; `72119f7` fails the 15 scenario checks and passes
    the 5 control checks. The real-docker stale-key heads test passed again with the
    version scan on (installed d988c8d mapped to this copy).
- Dry run on the real state with the defaults: it would remove the three router copies
  of pre-2026-11-03 versions (`2657c88d…`, `4ff2f011…`, `5823d899…`). They hold 1.0 GB,
  were last made ready on 2026-10-22, and their images no longer exist. It would remove
  no image, because all 11 agent-ee images are heads. Real-state eviction is left to
  the first run after installation. With copy `3c2c26e5…` the dry run also reports that
  a real pass would be skipped now, because installed d988c8d processes are running.
- Not installed: proximal still runs `2e1a6567…` (d988c8d). The integrator installs this
  version and switches image_for.py and the benchmark harness to `--router-copy` and
  `--gc`.

## 2026-11-03 — deploy Online3DViewer and publishing CLI

- Added owner-requested `3dviewer.harm.org` through the existing Cloudflare tunnel
  to a loopback Caddy user service. Static upstream 0.19.0 at `d025663d`;
  complete site releases and rollback symlinks, no additional container.
- Installed `3dviewer publish` for immutable Artifact-backed model snapshots,
  viewer/embed links and downloads. Same-origin model reads retain textures and
  buffers; the viewer origin rejects writes and non-model publication paths.
- Added and deployed the shared `3dviewer` skill (skillpack `c1ee8d5`).
- Verified public STL and nested-texture OBJ publishing, STEP browser loading,
  orbit, six desktop/phone UIPass cases and their screenshots. Fixed upstream
  contrast, document language, home-link label and mobile zoom in the build.
  Patched upstream fflate 0.8.2 to 0.8.3 for its malformed-ZIP loop advisory;
  deployed runtime audit reports zero vulnerabilities.
  All 54 infrastructure tests and validation pass; existing Plane/Artifact routes
  remain healthy. [Deployment, usage and recovery](config/3dviewer/README.md).

## 2026-11-03 — repair CUDA builds and vendor update scope

- Installed CUDA 13.4.92 alongside 12.8 to restore GCC 15.2/glibc 2.43 builds;
  retained the existing NVIDIA driver and legacy runtime for rollback.
- Repaired llama.cpp publication to install complete isolated library bundles.
  Activated source `149f5641b` with the existing model and serving flags;
  health, library mapping, native updater execution and six inference samples pass.
  Generation medians changed from 70.00 to 75.01 tok/s (short) and 77.23 to 77.31
  (long); [full measurements and recovery](config/llama/README.md).
- Upgraded the 18 investigated vendor packages, including Grafana 13.3.0,
  Tailscale 1.104.5 and HypoPG 1.4.5. Verified service health and activated HypoPG
  in three databases. PostgreSQL remains major 18; its server was not restarted.
- Corrected update-bot's Ubuntu-only selection to allow the reviewed vendor
  channels and PostgreSQL 18 updates, while validating resolved dependencies.
  The native helper applied eight additional Ubuntu updates successfully.
  Three newly available Docker engine packages remain deferred: live restore
  is disabled and an engine restart would interrupt containers.
- Preserved root-only rollback material under
  `/var/backups/infra-maintenance-20261103-agent1012/` and local operational evidence
  under `~/.local/state/infra-maintenance/20261103-agent1012/`.
  [Package scope and verification](config/update-bot/CHANGELOG.md).
- Repository tests (46) and infrastructure validation pass.

## 2026-11-03 — ae-ci-exec builds on every run, so upstream releases reach local tests

- Defect: `ae-ci-exec` skipped the image build whenever `agent-ee:exec-<key>` existed,
  and the key hashes only local build inputs. agent-ee's Dockerfile follows KiCad 10.0
  (the PPA `InRelease`) and kicad-happy (its git refs) through remote ADDs, and BuildKit
  rechecks those only during a build. A new KiCad or kicad-happy release therefore never
  reached local test runs while the local inputs stayed the same. The owner's direction
  (2026-11-03): "nothing should be "pinned". Versions should be fixed and recorded ...
  kept up to date."
- Change ([`shared/agent-ee/`](../../shared/agent-ee/README.md#image-tag-and-build)),
  following image_for, which already builds every time:
  - every run builds under the existing `image-<key>` flock, or shares the build of a
    run it waited for. A successful build moves the new alias
    `agent-ee:exec-<key>-current`;
  - each run resolves one image ID, prints it on stderr, and uses only that image's
    never-moved tag `agent-ee:exec-<key>-<12 hex>`;
  - `agent-ee:exec-<key>`, the tag of earlier versions and image_for, is created when
    missing and never moved. A Sol cross-review (FIX REQUIRED, finding 2) showed why:
    moving it would put callers of the earlier version on a new image while they still
    mount their old input-keyed kicad-route copy. When `-current` is missing, a run
    seeds it once from `exec-<key>`, under the lock, if the full input labels match.
    The first run of this version then has a fallback image;
  - a tag counts as missing only when Docker answers `No such image` for exactly that
    tag. Any other failure of `docker image inspect` aborts the run with exit 2 before
    the tag write it guards. The second Sol review (finding 1) found that the previous
    code read every inspect error as "missing", so it could retag `exec-<key>` after
    a successful build;
  - when the build fails and `-current` names an image for the same inputs, the run
    falls back to it with a loud warning. The warning says the image was not
    refreshed, and gives the build log, the image ID and its creation time. In that
    case the default is 2 attempts with one 30 s backoff. Otherwise it is 6 attempts
    with 15.5 minutes of backoff. Without such an image the run exits 2, as before;
  - kicad-route copies are keyed by image ID;
  - nothing is pruned. Storage is unbounded, and GC is manual (README). Copies keyed
    by input hash are deleted only after callers of the old version have drained.
- Verified on proximal after the review fixes. The tests used the worktree copy (sha256
  `3d90925d…`, not the installed one) on a `git archive` export of agent-ee main
  ece75c1a (key `fa17728480fe069a`):
  - Two sequential runs of `strict_suite.py --jobs 1 test_tree_hygiene` passed (6
    tests each). Each build took about 1 s: all 45 Dockerfile steps were CACHED, and
    only the two remote ADD checks fetched. Both runs printed the same image,
    `sha256:aec53e7865102c2948d8905bcacb4d2c59106a9b522af877a759895f67c80cc7`, which
    holds KiCad 10.0.8 and kicad-happy v2.3.2. The first run created `-current` with a
    default of 6 attempts. The second run's default was 2. Wall times were 4.0 s and 3.7 s.
  - Mixed versions: this version built image B and moved `-current` to it, while
    `exec-<key>` stayed on A. A test shim added a label so that B's ID changed, as an
    upstream release would. The old version then ran (8098091, the bytes of the
    installed copy), and `docker inspect` showed its container on A. `docker ps`
    showed the image as `agent-ee:exec-fa17728480fe069a`. B and its kicad-route copy
    were removed after the test.
  - Sharing: a caller started 1 s after another run's build took the lock, and a test
    shim held that build for 30 s. The caller waited 30 s and reused the image without
    building.
  - Fallback, with a shim that fails each build: with `-current` present there were 2
    attempts and one 30 s backoff. Then came the warning, which names the build log.
    A run that waited for that build printed its last lines and the same warning.
    `BUILD_ATTEMPTS=1` overrode the default. For a key with no image there were 6
    attempts, with backoffs of 30 to 480 s (logged by a sleep shim), then exit 2.
  - A real Launchpad 503 on the PPA check failed one build attempt, and the retry
    30 s later succeeded.
  - Seed, with copy `bcee9f39…`: only `exec-<key>` was present, and every build
    failed. The run seeded `-current` from `exec-<key>` (image A) and used the
    2-attempt default. It then fell back to A with the usual warning and ran the
    command, and `exec-<key>` stayed on A. Rechecks with the same copy: a key with
    neither tag still used 6 attempts and exited 2, and a normal run built A in 1 s.
  - Lookup errors, with copy `c3fe87df…`. A shim failed
    `docker image inspect` of one exact tag with a connection reset, and recorded
    every `docker tag` call. It covered three cases. In the `-current` check that
    guards the seed and the per-image tag check in pin, the run stopped before any
    build. In the `exec-<key>` check after a successful build, the shim made the build
    produce a new image B, so writing on the failed answer would have moved `exec-<key>`
    to B. Each run exited 2 and named the Docker error. No `docker tag` ran, and
    `exec-<key>` stayed on A. B was removed afterwards. The seed and no-image tests
    passed again with this copy, using Docker's real `No such image` answers.
  - Final classifier (sha256 `2e1a6567…`), after a third Sol review. A lookup now
    counts as absent only when its whole stderr, trailing newline aside, is
    `Error response from daemon: No such image: <requested ref>`. An offline check ran
    the old and new function against a fake docker. The old function took two replies
    for absence: a not-found reply naming `<ref>-current`, and the exact not-found line
    followed by a connection reset. The new function aborts on both. Live, with the
    shim: the `-current` and per-image checks failed with a connection reset, and the
    `exec-<key>` check after building a new image failed with a reset, the suffix
    reply and the mixed reply. Every run exited 2, no `docker tag` ran, and
    `exec-<key>` stayed on A. The seed and no-image tests, which rely on Docker's real
    replies, passed again with this copy.
- Installed on proximal at 2026-11-03T23:54:08Z by atomic rename: `~/.local/bin/ae-ci-exec`
  changed from sha256 `85444e87de4adab93ca87ccc69d22035e3e3fe4d5ce1ca51729e6e1842b37090` to
  `2e1a656702d8643c2cbfb8cf2b34f8ddbe784b7bf1a8ba80f75e9edd8fc70c73` (master d988c8d). One
  previous-version run was in flight; it keeps its open inode and the legacy tag, which the
  new version never moves. peecee-wsl was not updated or checked (not used by the current
  single-agent campaign). Reviews: agent-ee goal-20261103/ae-ci-exec-review/REPORT*.md.

## 2026-11-02 — retire codeaf

- Removed the codeaf executable and clean source checkout at the owner's request:
  its human-facing workflow overlaps with Herdr and adds no needed harness role.
- No runtime directory, running codeaf process or systemd unit was present.
- Preserved [installation and retirement evidence](config/codeaf/README.md).

## 2026-11-02 — install codeaf

- Cloned `Agent-Field/CodeAF` into `~/git/codeaf` at the owner's request.
- Installed stable `v0.8.2` at `~/.local/bin/codeaf` using the upstream installer
  with release checksum verification. Source compilation was blocked by the
  local Go version and disabled toolchain downloads.
- Version, help, doctor and fresh-login PATH checks passed. No model requests
  were made; provider configuration and the host Go setup were left unchanged.
- [Installation paths, checksum and routing policy](config/codeaf/README.md).

## 2026-11-01 — bound Cairn candidate storage

- Deployed Cairn `0f2917a` with migration 074 and a daily
  `cairn-candidate-retention.timer` at a 14-day window, chosen by the owner.
- Rewrote `retrieval_candidate` online: `cairn` 193 GB to 89 GB, root filesystem free
  from 101 to 293 GiB at the drop, about 92 GiB net of where it started. The swap held
  ordinary work for 73 ms. The copy slowed some searches for about 44 minutes.
- Added the `CairnCandidateRetentionStalled` warning.
- Archived all 267M candidate rows to `/nvr/archive/cairn/` (14.7 GB, local only) and
  proved a full restore of the same backup chain on PG18 first.
- [Decision, operation and recovery](config/cairn/candidate-retention.md).

## 2026-11-01 — monitor Cairn storage growth

- Added a loopback PostgreSQL exporter for eight Cairn table sizes, estimated
  row counts and insert/delete counters; scrape every minute with bounded
  catalog queries. Reused the read-only monitoring role and granted CONNECT.
- Installed the Cairn storage Grafana dashboard and warnings for size above
  150 GiB, growth above 2 GiB/day over six hours, and missing/erroring metrics.
  Existing Alertmanager routing and 15-day retention apply.
- Traced 189 GiB of candidate audit data to persistence of all evaluated
  candidates. Historical explanation/recompilation consume this data; no
  automatic pruning path was found. No application data was deleted.
- Live metric ingestion, exporter health and Grafana provisioning pass. Native
  config/rule checks, alert regression cases, 43 repo tests and validation pass.
- [Deployment and retention findings](config/observability/cairn-storage-20261101.md).

## 2026-11-01 — reclaim root-disk space

- Increased free root space from about 204 to 259 GiB (89% to 86% used).
  Removed unused Docker build cache and APT/update-bot package downloads.
- Archived the inactive 30 GiB October 26 Agent EE campaign on ZFS. Transfer
  checksums and a complete post-copy comparison passed; its original path
  remains writable through a symlink and the archive has existing backup coverage.
- Preserved the growing 340 GiB Agent EE run, engineering evidence, source
  worktrees, databases, models, installed update candidates and Docker volumes.
- ZFS, PostgreSQL, Docker, Cairn and inference checks passed without restarts.
  All 43 repository tests and infrastructure validation passed.
- [Cleanup details and archive path](config/archive/README.md#root-disk-cleanup--2026-11-01).

## 2026-10-31 — install and verify MinerU

- On the owner's follow-up request, installed MinerU 4.1.3 in its own Python 3.12
  uv tool environment. Downloaded and verified Basic/Standard assets: ONNX small
  models and the 1.2B GGUF VLM (about 2 GiB total).
- Added canonical CPU/local model configuration and repeatable installation to
  the document-conversion subsystem. Persistently disabled telemetry through the
  native CLI; the temporary library service was stopped after setup.
- Basic and Standard converted a generated scanned PDF and recovered all three
  expected text lines. Both used CPU; the resident LLM stayed active and GPU
  memory use was unchanged. Updated skillpack guidance to the installed route.

## 2026-10-31 — verify MinerU availability and consolidate conversion guidance

- Checked PATH, 35 Python package locations, expected project/tool directories,
  Docker containers/images and system/user service units. Found no local
  MinerU or legacy magic-pdf installation; the Marker competitor benchmark
  script is not a runtime.
- Recorded the inventory and routed skill guidance to skillpack's combined
  `document-convert` skill, covering Marker, Surya, Docling and conditional
  MinerU setup/usage. No MinerU package, weights or service was installed.

## 2026-10-31 — update local document conversion

- Rebuilt the broken Python environment and installed Marker 2.1.0 with Surya
  0.23.0. Provisioned Surya OCR 2.5 GGUF weights and a `marker-local` launcher
  using CPU llama.cpp with the vision projector also on CPU.
- Installed Docling 2.145.0 as an isolated uv tool with CPU Torch and RapidOCR.
  Kept its dependencies separate from Marker.
- Verified direct Surya OCR, Marker balanced-mode PDF OCR, the skillpack
  helper's fast-mode JSON output, and Docling PDF OCR to Markdown/JSON using a
  locally generated scanned page. Expected text was present in every output.
- Recorded reproducible package pins, installation mapping and shared-model
  lifecycle in [document conversion](config/document-conversion/README.md).
  The existing LLM stayed active. All 43 tests and repository validation pass.

## 2026-10-31 — reclaim root-disk space

- Increased free space from about 168 to 356 GiB; root usage fell from 91% to
  80%. Pruned unused Docker build cache, package caches and archived journals.
- Moved the retired 89 GiB Striatum store and two inactive Agent EE run series
  to the existing ZFS archive, preserving data, permissions and original paths
  through writable symlinks. Native transfer checksums and post-copy comparisons
  passed after resolving one copy residue and refreshed SQLite shared-memory files.
- Preserved the active 214 GiB Agent EE run, source checkouts, databases,
  model files, Docker volumes and shared authentication. Live health checks,
  all 43 repository tests and infrastructure validation pass.
- [Paths, verification and backup coverage](config/archive/README.md#root-disk-cleanup--2026-10-31).

## 2026-10-29 — verify transaction alert resolution and synchronize rollback rule

- Rechecked a notification carrying the old `17/main` label and epoch-sized
  duration. Retained firing history ends October 28 at 18:03 PDT; the current
  rule is healthy/inactive and Alertmanager has no transaction alert.
- Updated the disabled Prometheus rollback rule copy to match the corrected
  canonical and active vmalert rule. Native rule checks and regression tests pass.
- PostgreSQL has no open application transactions; both scrape targets are
  healthy with `18/main` labels. No database sessions were changed.

## 2026-10-28 — correct false long-transaction alerts after upgrade

- postgres_exporter 0.19 reports transaction age as a duration despite the
  `oldest_timestamp_seconds` name. The old timestamp subtraction turned a
  millisecond transaction into a 20,755-day alarm. No long transaction was
  present in live `pg_stat_activity`.
- Compare the metric directly with 600 seconds, retaining the five-minute
  persistence and nonzero-count guard. Correct scrape labels to `18/main`.
- Installed and reloaded the canonical rule and scrape configuration. The
  rule is healthy and inactive; native regression tests cover short/long
  transactions, the threshold boundary, count guard and firing delay.
- All 43 repository tests and infrastructure validation pass.

## 2026-10-28 — verify boot and remove retired PostgreSQL/Striatum resources

- Verified new kernel, NVIDIA driver, ZFS, PG18, archiving and application
  endpoints. Fixed the boot check's false failure for socket-activated SSH.
- At the owner's request, removed PG16/PG17 clusters and packages, the 25 GiB
  deprecated Striatum database and its two roles, old daemon wiring/state,
  and the lane account/home. Root free space increased from 170 to 464 GiB.
- Repointed PostgreSQL monitoring to `postgres`; removed retired metrics/panels.
  Preserved Talos relays, shared authentication and historical source records.
- All 20 connectable databases pass index, extension and collation checks;
  both exporters and the full boot check pass. All 43 repo tests and validation pass.
- [Execution and recovery evidence](ubuntu-26.04-upgrade.md#postboot-verification-and-owner-authorized-cleanup--2026-10-28).

## 2026-10-28 — Ubuntu 26.04 and PostgreSQL 18

- Installed Ubuntu 26.04.1 and migrated PostgreSQL 17.11 to 18.6 in copy mode;
  PG17 remains stopped for rollback. Kernel 7.0.0-42 and NVIDIA 615.71.10 are
  installed; boot activation is tracked separately in the execution report.
- Retained NVIDIA's vendor packaging and GPU-unlock boot order. A narrow DKMS
  CXL capability-guard patch resolved the observed kernel build failure.
- Removed arbitrary APT holds and the temporary database version preferences,
  restored vendor sources for resolute, and updated the routine OS helper's
  distribution allowlist. APT has no pending upgrades; dpkg audit is clean.
- Corrected a missed preflight instruction after the owner challenged the role
  buildup: removed 21,557 verified orphan Striatum test roles after migration,
  leaving 41 roles and 33 memberships. Retained-role checks passed.
- Updated extensions, rebuilt indexes in all 20 databases affected by glibc
  collation changes, refreshed collation metadata afterwards, and refreshed
  statistics. Restored original database access rules; application checks pass.
- [Execution, recovery and postboot verification](ubuntu-26.04-upgrade.md).

## 2026-10-26 — public Artifact service and CLI

- Owner explicitly requested `artifact.harm.org`, anonymous uploads/reads, short
  random paths with original filenames, and local/GitHub software repositories.
  Deployed `halbritt/artifact` revision `0100361` from `~/git/artifact` as an enabled
  user systemd service on loopback port 8879; installed CLI and daemon binaries.
- Files and folders publish as immutable six-character-ID snapshots with HTML/JS,
  relative assets, individual downloads, ZIP and checksum manifests. Data lives
  outside Git under `~/.local/share/artifact`; publications do not expire.
- Added a hostname-specific route to both Cloudflare tunnel configs using existing
  wildcard DNS, and a verified Artifact card on the Tailscale index.
- Verified anonymous public CLI publication, interactive browser behavior, exact
  CSV/ZIP bytes, restart persistence, and desktop/phone UI checks. All 18 index
  links reachable. Software race tests/vet and 43 infra tests/validation passed.
  [Deployment and verification](config/artifact/README.md).

## 2026-10-26 — remove Hangar test setup

- Owner requested removal after the production cutover. Removed the port-10001
  Tailscale mapping, disabled/deleted hangar-test.service, and removed only the
  hangar-test Compose containers, networks and volumes.
- Removed test runtime credentials/files, its copied snapshot and browser
  artifacts, including the sandbox-only Test Epic and baking tasks. Retained
  evaluation provenance in Git and the retired subsystem README.
- Production Hangar on port 10000, public Plane, shared images/source checkout,
  and production migration backups/rollback volumes are retained.

## 2026-10-26 — migrate internal production Plane to Hangar

- Owner authorized freezing writes and migrating the actively used internal
  tracker. Reopened the same port-10000 URL and localhost:8090 on Hangar
  v0.1.0-rc.64 after an 11m37s maintenance interval.
- Restored a fresh frozen database into independent production storage; verified
  preservation of 1,511 work items, 3,253 comments, 209 relationships, 50 projects,
  existing identities, both API tokens and passwords. Copied and byte-verified
  all 33 S3 objects. Serialized schema migration; no duplicate migration records.
- Verified CLI reads/writes/comments/epic children/state changes and an attachment
  round trip. Fixed CLI state/parent writable-field compatibility in plane-cli
  fc7f557; tests and vet passed and the installed binary was updated.
- Published maintenance/resume notices to 18 agent inboxes. Retired the old
  Plane service and removed its containers without deleting rollback volumes.
  Public Plane and the test sandbox remain separate.
  [Production deployment, evidence and rollback](config/hangar-prod/README.md).

## 2026-10-26 — isolated Hangar evaluation

- Owner requested a test of epics and work-item relationships. Deployed Hangar
  v0.1.0-rc.64 alongside Plane at tailnet HTTPS port 10001, with an independent
  database, object storage, secrets and systemd lifecycle.
- Restored a snapshot of 50 projects, 1,511 work items and 33 uploaded objects;
  removed copied access tokens, sessions and integration configuration before
  startup. Backend outbound networking is isolated.
- Supplied the missing frontend runtime configuration and corrected Caddy's
  empty ACME setting; used the available MinIO digest after upstream Quay access
  failed. Verified migrations, browser rendering, epic children and bidirectional
  dependency/related-item reads in a four-item sample project.
- Owner explicitly prefers one local password account. Kept password login and
  disabled signup, magic links and external identity providers. Production Plane
  remains authoritative. [Deployment and test details](config/hangar-test/README.md).

## 2026-10-26 — upgrade both Plane CE instances to v1.4.2

- Owner requested the application upgrade and a summarized changelog. Upgraded
  internal and public Plane from v1.3.1 to v1.4.2 after reviewing upstream changes.
- Backed up configuration, both databases and object storage outside Git;
  restored both database dumps into temporary databases and verified counts.
- Applied both new migrations, recreated the application containers, and checked
  authenticated API access, public/local routes, container health and data counts.
- Replaced the private instance's published-default application/live secrets;
  preserved public secrets and each instance's existing storage and network setup.
  [Upgrade report and rollback requirements](config/plane/upgrade-20261026.md).

## 2026-10-26 — install ast-grep

Installed ast-grep `0.51.0` at `/usr/local/bin/ast-grep` for the owner's
code-search workflow and extended the skillpack skill. Seven structural-search
checks passed. Preserved the existing `sg` command. Provenance and installation:
[shared/ast-grep](../../shared/ast-grep/README.md).

## 2026-10-25 — install Probe code search

Installed the verified upstream `v0.6.0-rc343` native binary at
`/usr/local/bin/probe` for the owner's code-search workflow. Ten fixture checks
passed for Probe and ugrep. Release identity, digest, installation and rollback:
[shared/probe](../../shared/probe/README.md). The accompanying skill is managed
in skillpack as `code-search`.

## 2026-10-25 — remove Striatum read-only bind mount

- Owner explicitly rejected keeping the retained Striatum directory mounted
  read-only after the Talos migration. Disabled and stopped
  `home-halbritt-.local-share-striatum.mount`, removed its unit from
  `/etc/systemd/system/`, and reloaded systemd.
- `~/.local/share/striatum` now resolves to the existing writable root filesystem.
  A temporary-file write/read/delete check passed as `halbritt`. The retained
  data remains in place; source scheduling remains retired.
- This supersedes the migration instruction to preserve the read-only mount.

## 2026-10-25 — install ugrep

Owner-requested CLI installation: `sudo apt-get install --no-install-recommends
ugrep` installed Ubuntu's `5.0.0+dfsg-1` package. Verified `/usr/bin/ugrep`, its
version, and an exact-line stdin search with line numbers.

## 2026-10-25 — unattended GRUB boot and direct BF16 measurement

- Owner reported GRUB waiting for input with the keyboard disconnected. Installed
  [boot/99-unattended.cfg](config/boot/99-unattended.cfg) with zero normal and
  record-failure timeouts, regenerated GRUB and verified its syntax and every
  generated timeout. Physical keyboard-free boot remains to be checked at the
  next reboot; the observed wait's exact cause was not established.
- Ran dense BF16 GEMM with FP32 accumulation/output under a GPU fleet lease:
  median 126.86 TFLOPS at the existing 350 W limit, 0.07984 TFLOPS/MHz. This is
  within 1% of a published unlocked 3090's per-clock rate. CPU spot-checks matched
  exactly; the llama service remained healthy. No local locked BF16 baseline.
- Added the repeatable [benchmark and results](config/gpu-unlock/README.md).

## 2026-10-25 — GPU unlock active; Qwen after-benchmark complete

- Current boot confirms GPU unlock on the RTX 3090. The automatic comparison
  stopped because kernel 147 differed from baseline kernel 146. At the owner's
  explicit direction, ran the unchanged benchmark on the current kernel.
- All 15 samples completed with matching request/output hashes. Median prompt
  throughput improved 1.90–2.87%; generation improved 0.62–1.74%. Other recorded
  environment identities match. The kernel difference remains in the raw data.
- Saved [after-results](config/gpu-unlock/results/after.json) and the
  [comparison](config/gpu-unlock/README.md); disabled the one-time boot job.


## 2026-10-25 — install GPU unlock and capture Qwen baseline

- At the owner's request, cloned Zagitta/gpu-unlock to `~/git/gpu-unlock` at
  `af28cbbfd3d922a659227ecfb7369adfd924cf03` and installed its 1.0.0 DKMS and
  firmware packages. Both installed kernels have the module; the initramfs and
  GRUB opt-in target the local RTX 3090. Activation awaits a reboot.
- Captured five uncached Qwen3.8-27B measurements per prompt size after aligning
  the running llama.cpp build with the on-disk executable. Prompt throughput
  medians: 1192.69 / 1413.10 / 1370.76 tokens/s at 512 / 4096 / 16384 tokens.
- Prepared a one-time post-boot benchmark with environment identity checks and
  selected the current kernel for the next boot to avoid a kernel confounder.
  Installation, raw baseline, pending verification and rollback are in
  [gpu-unlock](config/gpu-unlock/README.md).

## 2026-10-24 — retire local Striatum OAuth mirrors after Talos migration

- The existing refresher failed with `EROFS` while writing Proximal's retained,
  read-only Striatum harness store. It never reached the later profile or its
  remote publication step. Talos jobs consequently reported revoked or expired
  access tokens.
- Removed those retired local targets from `MIRRORS`. The source profiles keep
  their separate refresh lineages; the existing remote writer still sends only
  access fields to the same four hosts. The read-only fence remains installed.
- An isolated regression invokes the real entry point with fake profile files
  and mocked network boundaries, requires both source-profile calls and remote
  publication, and refuses any retired local write. Repository tests and the
  infrastructure validator are the deployment checks. The existing timer
  supplies the subsequent live refresh and mirror evidence.

## 2026-10-24 — ZFS ARC capped at 16 GiB; swap flushed (owner)

- The ARC was at its default half-of-RAM ceiling (61 of 62.9 GiB) caching the backup and
  archive pool `nvr`. Swap was full (16 GiB), including about 5.8 GiB of postgres
  `shared_buffers`.
- Capped live and persistently: `zfs_arc_max=17179869184`, in `/etc/modprobe.d/zfs.conf`
  ([config/zfs](config/zfs/README.md)).
- Then `swapoff -a && swapon -a`. Result: swap 0 B, about 61 GiB available, memory PSI 0.
- The two journaled OOMs (10-14 and 10-20) were striatum drive processes exhausting RAM
  (46 and 24 GiB anon), not the ARC.

## 2026-10-23 — agent-ee AppArmor profile removed (owner)

The owner: "remove the apparmor profiles like I asked". The runtime-only
`agent-ee-container` (unconfined-mode) profile was removed from the kernel
(`/sys/kernel/security/apparmor/.remove`); there was no file in `/etc/apparmor.d`. No
container was using it.
- `kernel.apparmor_restrict_unprivileged_userns=0`, persistent in
  `/etc/sysctl.d/60-agent-ee-userns.conf` ([shared/agent-ee](../../shared/agent-ee/60-agent-ee-userns.conf)).
  Without it, bwrap in an `apparmor=unconfined` container fails (`RTM_NEWADDR: Operation
  not permitted`). The distro's own profiles stay loaded.
- `ae-ci-exec` (85444e87) now always passes `apparmor=unconfined` and refuses to start while
  the restriction is on. Installed on proximal, talos, archon and peecee-wsl.
- Checked: `bwrap --unshare-all` inside `agent-ee:ee466-gate-b29cead1`, uid 1000,
  `apparmor=unconfined`, works.
- Do not run agent-ee's `scripts/container_apparmor.sh`: it loads the profile again.

## 2026-10-23 — agent-ee render job: pin advanced to the ROUTE-4 board with 9 added 3D models (b1bb009b)

- Coverage note (agent-529 correction): 292 of 309 footprints have a loadable model. That leaves 17 unresolved: 15 intended-none (H1–H4, JP1–5, TP1–6) and L1/L2 still missing (owner fetch, AGENTEE-481). U3 is visualization-only. The board is NOT models-complete.
- The pin now names `b1bb009b…` as "Diagnostic 11". It is the ROUTE-4 historical board `5690da57` plus 9 KiCad stock 3D model declarations from AGENTEE-477 (coverage 283 → 292 of 309). Copper and placement are unchanged.
- It is labelled INCOMPLETE / NOT RELEASED / placement grouping unverified. The board comes from fome-mc main `fa41e4b9` agentee-477-3d-models/candidate.
- Bundle `b1bb009b4e4c-6319f68a586a` was published under native-admit at 09:06Z, with a status record of not adopted and not qualified. The four-hour cadence continues.

## 2026-10-23 — agent-ee render job: pin advanced to the ROUTE-4 retained attempt

- The pin now names the ROUTE-4 retained attempt `5690da57…` as "Diagnostic 10", stage diagnostic. The board comes from fome-mc main `fd9b3c40` route-4/candidate.
- It is labelled 75 open / 58 dangling vs R5 / INCOMPLETE / NOT RELEASED. It is preserved evidence, not adopted by coordinator agent-529; the working candidate is still ROUTE-3 `08066170`.
- Bundle `5690da57e291-216cf677a645` was published under native-admit at 08:37Z. The four-hour cadence continues on this pin.

## 2026-10-23 — agent-ee render job: pin advanced to the ROUTE-3 working candidate

- The pin now names ROUTE-3 attempt 2 `08066170…` as "Diagnostic 9", stage diagnostic. The board comes from fome-mc main `46c7c730` route-3/candidate.
- It is labelled 77 open / 60 dangling vs R5 / INCOMPLETE / NOT RELEASED. Bundle `0806617082c3-f0aa17fbffd7` was published under native-admit at 07:56Z.
- The four-hour cadence continues on this pin.

## 2026-10-23 — agent-ee render job: pin advanced to the ROUTE-1 candidate (incomplete)

- The pin now names the ROUTE-1 routed candidate `19ed7954…` as "Diagnostic 8", stage diagnostic. The board comes from fome-mc main `0fc9b543` route-1/candidate.
- That candidate is INCOMPLETE: 78 unconnected on 48 nets, and validation failed on 61 dangling via/track warnings. It is not released. The job records routing completeness as unverified and makes no acceptance claim.
- Bundle `19ed7954ab30-395dc29f7f68` was published under native-admit.

## 2026-10-23 — agent-ee render job: re-enabled, pinned to the R5 complete placement

- `agent-ee-render-job.timer` is enabled again (about every 4 hours), per agent-521 brief b9e0f217. It had been stopped during the owner's 2026-10-23 stop and resume.
- The pin now names the R5 complete placement: board `8f3bc234…`, label "Candidate 5", stage placement, unrouted and not qualified. The board and project come from fome-mc main `0fc9b543`.
- One run under native-admit published gallery bundle `8f3bc2343055-c429d9d298cd` with its status record.

## 2026-10-22 — restic off-site backup: cache restored, retention runs again

- Retention is now 30 daily, 12 weekly and 12 monthly (was 7/4/6). Prune now
  runs with `--max-unused unlimited`, so it never repacks: repacking would mean
  Nearline retrieval and egress charges. Owner-approved. Tonight's run keeps
  39 and removes 34 snapshots.

- Result: the first cached run finished in 1 h 38 min (snapshot `dd5e23ec`,
  exit 0), against 76–117 h before.
- Retention was blocked by a stale exclusive repo lock from 2026-09-11
  (PID 1067185). `restic unlock` removed it and 7 other stale locks.
- Retention will remove 60 of 73 snapshots, keeping 13, at the next nightly
  run. See [config/restic](config/restic/README.md).

- Every scheduled backup ran with no cache. systemd sets no `HOME` for the
  root service, so restic logged `unable to open cache` and fetched every tree
  blob of the parent snapshot from the Nearline bucket, one request at a time.
  Runs took 117 h and 76 h, and the run started on 10-19 was still going after
  3.7 days, nearly idle. The fix is drop-in `30-cache.conf`
  (`CacheDirectory=restic`, `RESTIC_CACHE_DIR=/var/cache/restic`) on
  `restic-backup` and `restic-prune`, seeded from the old July cache.
- `forget` had never run since `/nvr/archive` was added. Every backup exited 3
  (live sqlite files vanished mid-run), and `set -e` stopped the script before
  retention. It now runs on exit 0 or 3, and the script still exits with the
  backup's status.
- The stalled run was stopped with SIGTERM. After `daemon-reload`, a fresh run
  started at 19:46:56 PDT with the cache.
- The scripts, units, drop-ins and excludes are now tracked in
  [config/restic](config/restic/README.md); secrets stay on the host. Owner
  request: "restic backups do need to work".

## 2026-10-23 — owner: no AppArmor work, ever

The owner's ruling, verbatim: "no fucking apparmor, ever". Following the
03:05–03:58Z regression:
- No agent loads, replaces, tests or proposes AppArmor profiles on any host.
- The explicit-class candidate and `apparmor-probe.sh` are withdrawn and
  deleted from `shared/agent-ee/`.
- The AGENTEE-438 enforce-profile work is stopped on the infra side.
- The profiles that were already deployed are unchanged: proximal
  `agent-ee-container` (unconfined, main's) and talos's installed profile.
  Changing either needs the owner's explicit say.

## 2026-10-23 — AGENTEE-438 AppArmor profile checked on AppArmor 4 (H1); not adopted

agent-449 asked whether proximal could stand in for c4 as the AppArmor 4 host
for AGENTEE-438 (Cairn request 51b1fe36). Answer: proximal can; peecee-wsl
cannot, because the WSL kernel has AppArmor disabled.

- **438 profile fails on AppArmor 4.** At 02:57:5xZ agent-ee 15128b6c's
  `profile agent-ee-container flags=(attach_disconnected,mediate_deleted) { allow all, }`
  was loaded at runtime with `apparmor_parser -r`. Under AppArmor 4.0.1 it
  denied bwrap's mount: `apparmor="DENIED" operation="mount" info="failed flags match"
  flags="rw, silent, rslave"`, and bwrap printed "Failed to make / slave".
- **Rolled back.** The main profile (`flags=(unconfined) { userns, }`) was
  reloaded at 02:58:01Z. Admission was idle, and only the two probe containers
  ran while the 438 profile was live.
- **A candidate works on both versions.** `allow all,` plus explicit `mount,`
  `umount,` `pivot_root,` `userns,` gives `(enforce)` at all three bwrap levels
  on proximal (AppArmor 4.0.1) and on talos (AppArmor 5.0.2), with 0 denials.
  It was loaded under the separate name `agent-ee-container-438probe`, which
  has since been removed from both hosts.
- Evidence is in `proximal:~/.local/share/infra/apparmor-438-20261023/`.
- **Fixed profile loaded and kept.** At 03:05:26Z agent-ee c821ce65's
  profile (the candidate, byte for byte) was loaded as `agent-ee-container`.
  The probe shows `(enforce)` at all three levels, with 0 denials.
- It stays loaded while agent-449 runs the 438 affected gate. It is
  runtime-only, so a reboot drops it.
- Rollback: `sudo apparmor_parser -r ~/.cache/apparmor-438/agent-ee-container.pre-438`.
- **Regression from that load, rolled back at 03:58:40Z.** On AppArmor 4.0.1,
  `allow all,` does not grant unix socket creation either. From 03:15:22Z to
  03:58Z the kernel logged 106 denials in every agent-ee container on proximal
  (`operation="create" class="net" family="unix" sock_type="stream"
  info="failed type and protocol match"`). The affected processes were the
  j6b2 campaign's Codex reviewer (tokio signal socketpair, exit 101 in
  0.011 s), kicad-cli, python3 and bash.
  - The bwrap/mount probe used to accept c821ce65 never exercised unix
    sockets.
  - main's profile was reloaded at 03:58:40Z, with no denials since.
  - Diagnosis requested by agent-521 (Cairn d51e8718).
- **Corrected candidate.** `allow all,` plus every rule class listed
  explicitly: `file, capability, network, unix, signal, ptrace, dbus, mqueue,
  io_uring, mount, umount, pivot_root, userns, change_profile`. It passes on
  AppArmor 4.0.1 (proximal) and 5.0.2 (talos): unix socketpair works at the
  top level and inside bwrap, `(enforce)` at all three levels, 0 denials. It
  was tested under a separate name, since removed. talos's installed
  `allow all`-only profile logged 0 denials in 3 h, so AppArmor 5 is
  unaffected.
- Evidence: `apparmor-438-20261023/{candidate2-explicit-classes,proximal-unix-denials-0315-0358.txt}`.
- **Scoped proof, requested by agent-521 (37ae1dcd).** The candidate was
  loaded under the separate name `agent-ee-container-438probe` and run through
  `shared/agent-ee/apparmor-probe.sh` (deleted in 4ef18e9, owner ruling).
  The probe checks:
  - the confinement label;
  - unix socketpair and AF_UNIX create;
  - native `kicad-cli pcb drc` and `export svg`;
  - all of the above inside bwrap, and nested bwrap two levels deep.

  Results:
  - proximal (AppArmor 4.0.1) and talos (AppArmor 5.0.2): every step passes
    under `(enforce)`, with 0 denials in the window.
  - Negative control (c821ce65's body under the same separate name, on
    proximal): the three socket steps fail with 3 denials. kicad-cli still
    exits 0, so the probe has to check the socket steps and the denial window
    as well.
  - The production profile was never touched (proximal still `unconfined`,
    sha256 `bc2348ca…f924`).
- Full kernel AppArmor log for 02:50–04:05Z: `proximal-kernel-apparmor-0250-0405.txt`
  (115 lines).

## 2026-10-23 — hostmon: versioned source, resume fix, monitor-health and capacity alerts

- Committed the read-only host monitor source (`probe.py`, `hostmon.py`, `brief.txt`) to [config/hostmon](config/hostmon/README.md); previously it existed only in the fleet tooling under `/tmp` and the deployed `~/.local/share/hostmon/`.
- Fixed luna resume (`codex exec resume` rejects `--sandbox`; now `-c sandbox_mode="read-only"`). Failed model turns raise a deduplicated `monitor-model-failed` notice and a `monitor-model-recovered` clearance. The forwarder writes `~/.local/state/hostmon/capacity.json` and raises `monitor-stale-HOST` and `idle-host-queued-work`. Requested by agent-521 (Cairn 9e692914); owner agent-449.

## 2026-10-22 — agent-ee telemetry-pod render job (user timer)

- Added `agent-ee-render-job.timer` and `.service` (systemd user units, `OnCalendar=*-*-* 00/4:17:00`, `Persistent=true`). The job renders top, bottom and isometric views of the telemetry-pod board and publishes them to the existing private render gallery. It binds the board/model hashes, the scope counts, the change state, "unrouted" and "not qualified" to each bundle. It is serialized with `flock`, bounded to 20 min, runs at nice 10 with idle I/O priority and keeps runs for 7 days. Owner instruction relayed through agent-521's campaign process; job owner agent-449. See [config/render-job](config/render-job/README.md).
- **Correction (agent-521 HOLD, Cairn 14664d84):** the first version rendered fome-mc `origin/main` `telemetry-pod.kicad_pcb`, which is the old 112-footprint v9 pilot, as bundle `2938ee1ee2ca-2d84c7eebd46`. That bundle is kept and marked HISTORICAL / INCORRECT SELECTION by status `2d84c7eebd46-044a6cc4d22a`. The job now renders only an explicit immutable pin (`pin.json`, `pinned/<sha>/`), checks every hash on each run and refuses on a mismatch or on the pilot. The current pin is Iter8t, board `56313982e687…`, 305 + 4 footprints, unrouted, not qualified. Bundle `56313982e687-1f6b371a7792` (`Iteration 8`) is now Latest.
- Pin policy (agent-521): the pin advances to each newer consistent campaign snapshot, even when it is unrouted or unqualified, and qualification does not gate progress renders. Added `render-job-pin.sh`, which pins a snapshot immutably, checks the scope counts, replaces `pin.json` atomically under the job lock and refuses a board identical to the current pin or the pilot. The job publishes no interactive viewer and refuses a manifest that claims one.

## 2026-10-22 — kicad-route: remotes for remote worker hosts

- `~/git/kicad-route` has the remotes `peecee-wsl`, `archon`, `talos` and `agent-ee-gate-c4` (`ssh://H/home/halbritt/git/kicad-route`), like `~/git/agent-ee`. `launch.py --repo /home/halbritt/git/kicad-route --host H` pushes base refs to them. Before this, the push exited 128. See [shared/kicad-route](../../shared/kicad-route/README.md).

## 2026-10-22 — Garage: private `agent-ee-evidence` bucket (AGENTEE-20)

- Owner-approved destination for retained agent-ee evidence. Created bucket
  `agent-ee-evidence`, read-only key `agent-ee-evidence-ro` and upload key
  `agent-ee-evidence-rw`, both scoped to that bucket only. Credentials:
  `~/.config/agent-ee/evidence-s3.env` (read) and `evidence-s3-upload.env`
  (upload), mode `0600`, outside every repo. No Garage config or listener change.
- Uploaded all 20 manifest groups (4,857 objects, 325,214,213 bytes). A full
  hash-verified round trip over loopback and over the tailnet forward matched the
  manifest. Details:
  [`config/garage/README.md`](config/garage/README.md#agent-ee-evidence-bucket).

## 2026-10-22 — Garage S3 API reachable on the tailnet (`tailscale serve --tcp 3900`)

Owner request 2026-10-22 (via the coordinator): reach Garage S3 from tailnet hosts
such as `agent-ee-gate-c4`, which joined the tailnet the same day.

- Added a tailnet-only TCP forward: `sudo tailscale serve --bg --tcp 3900
  tcp://127.0.0.1:3900`. No funnel. Garage's binds and `garage.toml` are
  unchanged; nothing was restarted.
- Listeners: `100.85.100.81%tailscale0:3900` and
  `[fd7a:115c:a1e0::4234:6451]%tailscale0:3900` (tailscaled), plus the existing
  `127.0.0.1:3900` (garage). Ports 3901-3904 stay loopback only. Nothing listens
  on the LAN or the public IPv6 address.
- Verified from agent-ee-gate-c4, archon and peecee-wsl: an unsigned request gets
  403 `AccessDenied`. LAN, public IPv6 and :3901-3904 refuse the connection. The
  Plane API container's `head_bucket` and `list_objects_v2` returned 200 before
  and after. No tailnet ACL change.
- Revert: `sudo tailscale serve --tcp=3900 off`. Details:
  [`config/garage/README.md`](config/garage/README.md#tailnet-s3-endpoint).

## 2026-10-21 — ae-ci-exec: git works in agent worktrees

- `ae-ci-exec` no longer hides `.git`. For a linked worktree, it mounts the common
  gitdir read-only and the worktree's gitdir read-write at their host paths
  (details: [`shared/agent-ee/`](../../shared/agent-ee/README.md)). The old
  tmpfs and `/dev/null` cover left a broken `.git`, so `scripts/check_origins.py`
  and `tests.test_tree_hygiene` failed in agent worktrees (AGENTEE-417 review).
- Verified here on main cc6b124: in a linked worktree under
  `~/.cache/agent-worktrees/agent-ee/`, check_origins reports `errors: []` and
  test_tree_hygiene passes 6 tests. A plain `--shared` clone and a `.git`-less
  archive also pass.
- Reinstalled byte-identical on proximal, peecee-wsl and archon: sha256
  `0e8cb9d2cd030755859932a52bcbbe3d1207039f195385aa5e20cf2d61015290`. Same image
  tag `agent-ee:exec-2657c88d90d4f0a9`; no rebuild.

## 2026-10-21 — agent-ee tests run in the CI image (`ae-ci-exec`); uv 0.13.4

Owner-requested, so that agent-ee test results agree across build hosts. Native
toolchains: Python 3.12.3, poppler 24.02, ngspice 42 (Ubuntu 24.04).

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
- Image build: 267 s cold (`docker buildx build --builder default`; the selected
  buildx builder here is a striatum docker-container builder, so the wrapper names
  `default`). Batch A 141 s, batch B 156 s. AppArmor is enabled: runs use the
  already-loaded `agent-ee-container` profile. No sudo was used.
- Host tools: uv 0.11.25 → 0.13.4 (`pipx install --force uv==0.13.4`). codex 0.163.0,
  claude 2.1.307 (`~/.local/bin/claude`), git-wt/git-land (wrappers of
  `~/git/cairn/scripts/git_trunk_tools.py`, sha256 7d6accc6…) are unchanged.
- Known leftover: a stale root-owned npm install `/usr/local/bin/claude` (1.0.60).
  Interactive shells shadow it, but non-interactive `ssh proximal claude` lacks
  `~/.local/bin` in PATH and gets 1.0.60. Removing it needs sudo, so it is not done.

## 2026-10-21 — KiCad stock 3D model library (kicad-packages3d 10.0.7)

Owner-requested, so that agent-ee's placement-candidate renders show component
bodies. On the pod board all 281 `${KICAD10_3DMODEL_DIR}` references rendered as
bare pads.

- Installed `kicad-packages3d 10.0.7~ubuntu24.04.1` (source
  `kicad-library-packages3d`, upstream tag `10.0.7` =
  `8d4070daa0fa3f7a7f3c176f4ca7bffc4df392be`). It comes from the same
  `ppa:kicad/kicad-10.0-releases` as the installed `kicad 10.0.7~ubuntu24.04.1`.
  It was the only package changed, with no dependencies.
- How: the main PPA host returned intermittent 503s, so `apt-get install` timed
  out. The `.deb` was downloaded with resume from
  `snapshot.ppa.launchpadcontent.net` (same pool path). Its SHA-256
  `935fec1427cc41126ae224596ae43146f54e1c822f1467e0679a16f77fc768da` matches the
  signed PPA index (`apt-cache show`). It was then installed with
  `sudo dpkg -i` and is dpkg-tracked: remove with `sudo apt remove kicad-packages3d`.
- Path `/usr/share/kicad/3dmodels`: 105 `*.3dshapes` dirs, 7252 `.step`, 0
  `.wrl`, 3.2 GiB (3,368,023,638 bytes).
- Why a system path: kicad-cli with an empty `KICAD_CONFIG_HOME` resolves
  `${KICAD10_3DMODEL_DIR}` to `/usr/share/kicad/3dmodels` (strace). The empty
  `~/.local/share/kicad/10.0/3dmodels` is never searched. agent-ee's imaging
  sandbox uses `--clearenv`, a throwaway `KICAD_CONFIG_HOME` and a read-only host
  `/usr`. A user-path library or a `kicad_common.json` variable would therefore
  never reach it.
- Verified on a scratch copy of the pod candidate (iter8n): kicad-cli opened all
  27 unique stock files that the 281 references cite, with 0 ENOENT, and the
  renders now show bodies (J3 microSD cage, ESP32-S3 module, SMA, ICs, passives).
  J1's project-local AMPSEAL model (`${KIPRJMOD}/inputs/models/…`) is still
  missing. agent-ee's own `model_coverage` inventory still reports 281
  `unresolved`, because it expands only variables present in the process
  environment and does not know KiCad's built-in default. With
  `KICAD10_3DMODEL_DIR=/usr/share/kicad/3dmodels` set, it reports 281 resolved.
  `tests.test_candidate_visuals` and `tests.test_render3d` pass both before and
  after the install (25 OK).
- Also: [peecee-wsl](../peecee/CHANGELOG.md) got the matching
  `10.0.7~ubuntu26.04.1` package the same way and verified the same way.
  [archon](../archon/CHANGELOG.md) already had Arch `kicad-library-3d 10.0.7-1`.
  The agent-ee CI image (`~/git/agent-ee/Dockerfile`) installs `kicad`,
  `-symbols`, `-footprints` and `-templates` but not `kicad-packages3d`, so CI
  renders still have no bodies.

## 2026-10-21 — Remote worker hosts get access tokens, never refresh tokens

Owner-requested: agent workers on `peecee-wsl` and `archon` use the owner's
Claude and Codex subscription logins without the hosts signing each other out.
Earlier on 2026-10-21 full credential files (refresh tokens included) were
copied from proximal to both hosts. Claude and Codex both rotate refresh tokens
on renewal, and Codex reports reuse as `refresh_token_reused`. Three holders of
one lineage mean the first host to renew signs out the other two.

- [`claude-oauth-refresh`](config/claude-oauth-refresh/README.md#remote-worker-hosts-2026-10-21):
  each run now also pushes the access-token-only copy of `~/.claude` and
  `~/.claude-harm` (plus `oauthAccount`) to both hosts over ssh. First run
  11:41 PDT. Both hosts and both profiles: no `refresh*` key left, `claude auth
  status` reports `loggedIn: true`.
- New [`codex-auth-mirror`](config/codex-auth-mirror/README.md) user timer
  (`*:0/15`): the CLI renews each Codex home 72 h before its 10-day expiry
  (`app-server` `account/read` `refreshToken: true`), and `auth.json` is pushed
  with `tokens.refresh_token = ""`. All six host × profile pairs report `Logged
  in using ChatGPT`. A forced renewal of `~/.codex` confirmed the rotation.
- Gemini `oauth_creds.json` copies are left as they are. Google refresh tokens
  do not rotate, and gemini-cli always keeps the original one (evidence in the
  codex-auth-mirror README).

## 2026-10-21 — Add third Codex account to both dashboards

Owner requested that `tokens.harm.org` and `usage.harm.org` include the new
`~/.codex-3` profile. Its authenticated account is distinct from both existing
Codex profiles; credentials remain in the CLI home and outside Git.

- `~/git/agent-usage` commit `e855530`: register `codex-3` with the existing
  read-only Codex quota collector and update the account count. Restarted
  `agent-usage.service`; the public `/api/usage` reports `codex-3` as live with
  a provider quota window.
- `~/git/token-dashboard` commit `c1bc13f`: collect the third profile's sessions
  and optional archives into `codex_3`, displayed as `codex-3` in filters,
  charts and tables. Preserve existing request deduplication, privacy projection
  and unknown-model pricing. Restarted `token-dashboard.service` (which builds
  and scans its production assets), `token-dashboard-ingest.service` and
  `token-dashboard-api.service`. The API also projects through its imported
  account list, so it must restart when that list changes. The first accepted
  public snapshot (`2026-10-21T14:54:50.956Z`) includes 137 `codex_3` events and
  9,956,133 tokens. Its 51 dead letters match the pre-change count.
- Validation: 55 quota-dashboard tests, Ruff, 159 token-dashboard tests and the
  production build/privacy scan pass. Synthetic UIPass desktop/phone screenshots
  show the new account on both pages, with no overflow or script errors. Its
  existing heatmap-label contrast findings remain outside this account addition.
  Review bundle: `~/.cache/codex3-dashboard-review/run2/`.

The source repositories remain canonical and are served directly by their
existing user units; no Cloudflare routing or credential changes were needed.

## 2026-10-21 — Third Codex account `codex-3`

Owner-requested third Codex profile, for codex-3@harm.org (login left to the
owner). `CODEX_HOME=~/.codex-3`, launched with the `codex-3` alias in
`~/.bash_aliases` (same coordinated launcher and `--yolo` as `codex-harm`).

- `config.toml` and `AGENTS.md` copied from `~/.codex-harm`, minus other homes'
  hook-trust entries and `/tmp` project trusts. It has its own copy of the
  code-mode model catalog
  (`~/.local/share/cairn/deployments/codex-tool-search-route-agent470-20261020/codex-3.models-code-mode-only.json`).
- Skills: skillpack `install.sh` now targets `~/.codex-3/skills`. The
  agent-ee and kicad-route `krt-*` symlinks were copied from `codex-harm`.
- Cairn: coordination binding `codex-three`, installed with
  `install-agent-coordination.py --native-delivery --idle-wakeup`. The memory
  lifecycle and `git-stop-hygiene-hook` hooks copy `codex-harm`'s live commands
  (rollout engine `05f7aae-agent489`, byte-identical to the checkout's
  `integrations/lifecycle/memory.py` at the time). `install-codex-hooks.py` was
  deliberately not run, for two reasons. First, it rebuilds the shared
  `codex-hooks/config.json` without `context_bytes` and `inbox_recall_binding`,
  which breaks the inbox-recall manifest's SHA pin and validation for every
  Codex account. Second, it adds a second set of memory hooks
  (`codex-hooks/lifecycle.py`) alongside the rollout-engine ones. All 11 hooks
  were trusted through Codex's app-server. `codex-three` was appended to the
  Codex inbox-recall manifest (`inbox-recall-codex-4b0757a-20260930/binding.json`,
  backup `.before-codex-3`), and codex-one, codex-two and codex-three all
  pass `validate_binding`.
- The installer rewrote the shared launcher shim and `cairn-presence.service`
  byte-identically. All the engine files it copies matched the live ones.
- Rollback: remove the alias, `~/.codex-3`, the `codex-three` binding and its
  state, and restore the manifest from `.before-codex-3`. Then restart
  `cairn-presence.service`.

## 2026-10-20 — User-level Rust toolchain

Owner-approved rustup install for `halbritt` only: stable 1.99.1, minimal
profile, under `~/.rustup` and `~/.cargo`; nothing system-wide, no sudo.
rustup appended `. "$HOME/.cargo/env"` to `~/.profile` and `~/.bashrc`.
Reason: agent-ee's kicad-route now pins the owner's fork
`halbritt/KiCadRoutingTools` (KICADROUTE-65). The fork has no release assets,
so the `grid_router` Rust core must be built from source. Verified: the
fork's `rust_router` at 295f9ee1 (v0.23.1) built with `cargo build --release`
in 39 s. Remove with `rustup self uninstall`.

## 2026-10-17 — Disk cleanup, /tmp age-out, ZFS archive

`/` was at 98% (38G free). `/tmp` (root LV, not tmpfs) held 377G under Ubuntu's
30-day tmpfiles rule. `/etc/tmpfiles.d/tmp.conf` now ages `/tmp` out at
`amM:2d`: files neither read nor written for 2 days, ctime ignored. A timer
override runs the cleaner every 6h. See `config/tmp-groom/README.md`.

Cold data (no writes in 3+ days) moved to a new `nvr/archive` ZFS dataset (zstd),
with a symlink left at each old path: surveyor `runs/`, striatum-tuner outputs,
council-artifacts, cairn backups, runpod-jobrunner state, and one dead Claude
scratchpad. Locally built Docker images were saved to a tar there before
pruning unused images older than 14 days (48G). Go, npm and apt caches were
cleared. The restic backup script now includes `/nvr/archive`, so off-site
coverage stays the same. See `config/archive/README.md`. Postgres (177G) and
the live striatum data were not touched.

## 2026-10-13 — Tailscale expiry recovery and warnings

Owner reauthentication restored proximal after the daemon reported an expired
node key; original tailnet address retained, no WezTerm mux restart. Verified
SSH from peecee to proximal and back. The new hourly user timer
`tailscale-expiry-alert` checks the current key expiry and sends SMS at 14 days,
7 days, and daily in the last 3 days. Its first live run succeeded with the new
April 11, 2027 expiry outside the warning window. Seven focused boundary/failure
checks, 42 repository tests, unit verification, and repository validation passed.
A setup confirmation was submitted by the local modem (gateway journal ID
`e8b5e8db9e0245a6b3e8e0a560533648`); handset receipt is not asserted.
See `config/tailscale/README.md` for installation and uncertain-send handling.

Added the explicit `proximal-local` mDNS backup to the canonical WezTerm client
profile and peecee's installed profile; existing Windows Ctrl-click bindings
were preserved. SSH to that alias read the original mux panes 0 and 1. No
automatic failover or user GUI reconnect is claimed.

System-level and cross-subsystem changes to host **proximal**, newest first. Each
subsystem's `README.md` is its current-state reference; dense PostgreSQL cluster-config
history lives in [`config/postgres/CHANGELOG.md`](config/postgres/CHANGELOG.md). See `git log` for granular
history. **Values and config, never credentials.**

## 2026-10-08 — Retire the unused Kubernetes installation

The owner confirmed that `proximal` should not have Kubernetes. `kubelet` was
masked and inactive; no Kubernetes tasks or control-plane processes were running.
Purged `kubeadm`, `kubectl`, `kubelet`, `kubernetes-cni`, and `cri-tools`, removed
their apt holds and the Kubernetes apt source/key, and cleared the inactive
`k8s.io` containerd namespace. Moved old kubeadm, etcd, CNI, kubelet, and user
Kubeconfig state to root-only `/var/backups/kubernetes-retired-2026-10-08/`,
with a root-only tar archive for rollback. The Docker `moby` namespace,
`containerd.io`, and running Docker containers stayed active. Verified the
packages, binaries, unit, apt source, and Kubernetes state files are absent
from active paths. Containerd recreated an empty `/etc/cni/net.d/` directory.

Later the same day, the owner requested removal of the unnecessary rollback.
Deleted `/var/backups/kubernetes-retired-2026-10-08/`, including the archive and
displaced cluster state; verified the directory is absent.

## 2026-10-08 — Renew Home OAuth for HA event-driven familiar faces

Google Cloud audience is now In production after adding real app-information
pages under harm.org/home-assistant. Renewed the Home grant and rotated its
client secret; revoked obsolete secrets after diagnostic exposure. The probe
stays read-only. Runtime subscription and targeted lookup live inside HA;
see the [HA runbook](../../devices/home-assistant-fernside/config/home-assistant-core/google-home-faces.md).

## 2026-10-08

### Verify a physical doorbell recognition through Google Home

After the owner charged and rang the doorbell, the read-only API probe retrieved
a single event containing the ring and a familiar-face track named Heath. The
query completed 54.790 seconds after the ring; the original capture window had
already ended, so exact arrival latency remains unmeasured. No lock actions or
automation migration. [Evidence](config/google-home-mcp/README.md#physical-recognition-test--2026-10-08).

## 2026-10-07

### Connect a read-only Google Home familiar-face probe

At the owner's request, enabled the Home API in `heath-stuff`, created a separate
Web OAuth client through the owner's signed-in browser, authorized Fernside and
verified token refresh. Live resource discovery identified the Nest doorbell;
history returned named Heath and Adam tracks. Installed a read-only CLI and an
on-demand, owner-only Tailscale OAuth callback; credentials and camera responses
remain outside Git. At 23:49 PDT the owner completed account re-verification and
familiar-face consent completed. The fresh doorbell test is deferred until its
critically low battery is charged. Removed the temporary browser task and tunnel.
Existing Myra/Adam HA unlocking still uses
the Moto notification bridge. See [probe runbook](config/google-home-mcp/README.md).

### Enforce outbreak-watch evidence, review and one-time alerts

Replaced the prompt-only alert gate with an installed cron script after independent
review and the owner's implementation request. Source passages are fetched and
matched before the Relay panel reviews them. All members and synthesis must affirm
evidence and novelty; unresolved or partial results remain silent. SQLite owns
persistent fact identity and claims alerts before delivery. Pending reviews can
complete, and source-supported closure is silent and terminal. Preserved historical
observations/suppressions, the daily schedule and Slack destination. See
[the watch's runbook](config/hermes/outbreak_watch/README.md).

## 2026-10-06

### Keep Hermes Slack replies focused on the answer

Owner reported internal diagnostics preceding Slack answers. Disabled the extra
long-running notification and busy-detail surfaces for Slack, and installed
Slack-specific answer guidance through the per-turn system-prompt overlay.
Required approvals and relevant failures remain visible. Verified installed
resolver values, prompt loading and cache invalidation against the running
generation; preserved unrelated config and saved a backup. No restart or Slack
test message. The prompt is guidance rather than guaranteed output redaction.
See [Slack reply policy](config/hermes/README.md#suppress-diagnostic-preambles--2026-10-06).

## 2026-10-03

### Reclaim disk space and restore Striatum-next exchange cleanup

Owner requested disk cleanup, pointing to Striatum-next exhaust. Root initially
reported 95% use with about 90 GiB available. The exchange GC service had repeatedly
failed with `Result=oom-kill` under its 16 GiB cgroup cap. Added
`GOMEMLIMIT=12GiB` to the canonical and installed host override, retaining the
standing six-hour retention window. A dry run and the installed service both
completed at 13.6 GiB peak. The service removed 2,982 closed-run transport entries,
reporting 15.0 GiB freed, while protecting the open dispatch. The daily timer
remains enabled; graph objects and provenance were preserved.

Removed 945 temporary Go build directories (78.18 GiB) and 7,368 Go test/build-cache
directories (32.98 GiB), all under `/tmp`, owned by the user, with no descendant
modified in the preceding seven days and no references found in process command
lines, mappings, working directories, executables, or open descriptors. Retained
recent or active directories and source/research artifacts. Local deletion
manifests are `~/.local/state/infra-disk-cleanup-20261003.json` and
`~/.local/state/infra-disk-cleanup-tests-20261003.json`.

Final root usage: 88%, with 216 GiB available, a net gain of about 126 GiB.

Verification: installed override matches canonical bytes; service exit 0 and
`Result=success`; 42 repository tests and infrastructure validation passed.
See [Striatum retention](config/striatum/README.md#live-striatum-next-exchange-retention)
for the installation mapping and operational checks.

### Hermes gateway update and shutdown helper repair

Owner requested repair after an outage and an update if needed. Activated upstream
`d795726f` plus preserved Cairn carry `fbfcb659` using the native zero-work drain.
Repaired stop-marker and cgroup-cleanup commands to use the tested venv instead of
unusable PM shims. Verified running source, Slack connection, session store and
installed hashes; 497 Hermes and 43 Cairn tests passed (four Hermes skips), plus
fixture gateway turns and copied database compatibility. The earlier outage was
part of a user-manager shutdown, not an established Hermes crash. Prior generation
and online database backups retained. [Report](config/hermes/reports/HERMES_2026-10-03.md).

## 2026-10-02

### Hermes: hide tool activity in Slack

The owner reported tool calls appearing in Slack and authorized quiet replies.
Set the Slack-only display overrides to `tool_progress: "off"`,
`interim_assistant_messages: false`, and `live_status: "off"` in canonical and
installed configuration, preserving unrelated live settings. The running
gateway resolves these settings on each turn, so no restart was required.
Verified all three values through its installed display resolver and retained
the existing gateway PID. No Slack test message was sent.

## 2026-09-30

### Herdr maintained on proximal and Archon

The owner asked whether Herdr had been updated and added it to routine coverage
on both machines. Observed proximal binary 0.9.1 (file timestamp September 28)
and Archon binary 0.9.0, although Archon's package database still recorded 0.8.2-1.
Neither was an approved named bot target. Added `herdr` and `herdr-archon` to the
installed policy, role and target allowlist. The broader discovery requirement
remains in force; named examples are not the inventory boundary.

Updated both binaries with native stable updaters to 0.9.3. Proximal used a
one-shot owner-run system unit outside Herdr; Archon used the new fixed
`update-bot-herdr-archon.service`, invoked by the ordinary user through its narrow
polkit grant. The agent sandbox still cannot read SSH credentials or perform
arbitrary remote administration. Canonical remote helper is under
`hosts/archon/config/updates/`; native result and process identity evidence are
retained on both hosts. Matching installed SHA-256 on both:
`18a8dc65f1c2fa485884344356dea1cfd911c6f06cf46fa78e193f4087f4dba7`.

Existing servers (proximal default/named session and Archon default) remain 0.9.0;
endpoint/private protocol compatibility checks pass. All four observed proximal
and two Archon Herdr processes retain their start times and executable inodes.
No server handoff, stop, desktop restart or reboot was performed. Proximal's
updater noted newer Claude/OpenCode integration assets; those config changes were
not bundled into this binary update and should be reviewed separately.

Receipts/backups: proximal `/var/lib/update-bot/manual-herdr-agent224/` and
`herdr-archon-latest.json`; Archon `/var/lib/update-bot-herdr/`. Deployment rollback
copies are in `/var/lib/update-bot/herdr-deployment-backup-agent224/`. Installed
controller/role/policy/settings/helper/unit/polkit files match canonical source.
Forty-two repository tests and infrastructure validation pass, including native
zero-exit/no-install rejection, process continuity, remote uncertainty blocking,
fixed-command admission and service draining. Unit validation reported only a
pre-existing unrelated `systemd-resolved` override-section warning. The daily
model loop has not yet run with these targets; the Archon action was tested live.
The finalized helper also passed a live staged native no-op with `changed: false`;
initial update receipts were preserved before that check.

## 2026-09-30

### Update-bot: one readable Slack report per run

At the owner's request, replace the technical receipt dump plus duplicate finding
with one human-facing brief: outcome, updates/failures, practical impact and next
steps with an owner. The role now requests ordinary language and groups multi-step
tool updates, keeping hashes, PIDs, commands and detailed evidence in the full
report. The controller adds run status, failed/rolled-back targets and coverage
limits independently; older reports without a brief retain a structured fallback.
Successful changes now use the same run notification path; uneventful no-ops stay
quiet. Delivery uncertainty and reminder policy remain unchanged.

The Slack footer now contains a full-report link and short run reference; pending
publication falls back to the local evidence path. Full messages fit 4000 chars.
Offline rendering of saved run `a452705d` produced an 885-character message.
Validation: 38 repository tests and infrastructure validation passed. Installed
controller and role verified byte-for-byte against canonical files, with the host
and monitor locks held; no maintenance run or gateway restart was needed. Prior
files are retained under `/var/lib/update-bot/reporting-backups/agent224/`.
The new writing instructions take effect on the next maintenance run; the saved
report preview verifies rendering, not a new model-generated report or Slack send.

## 2026-09-29

### Jevgrep with direct TypeSafe access

Installed Jevgrep 0.7.0 using existing TypeSafe credits and deployed an owned
skillpack skill across the standard harnesses and Hermes. Synthetic API access
and a live source-retrieval query passed. Credentials remain outside Git. See
[installation and verification](config/jevgrep/README.md).

### Cairn consolidated into managed PostgreSQL

Moved Cairn into database `cairn` on managed `17/main`, preserving all 77 tables,
seven sequences and existing session identities. Private instance retired;
native/remote API and managed backup checks passed. See
[the migration report](config/cairn/MIGRATION-2026-09-29.md).

### Hermes upstream refresh with Cairn compatibility preserved

Ported the reconciled carry onto upstream `16c59d0e` as `aa50456d` in its own
source/venv. Selected and activated through the fixed drain helper; gateway
PID/source/Slack checks passed and the legacy CLI stayed alive. Preserved old
generations and private SQLite/config/plugin snapshots for recovery. The
[port report](config/hermes/reports/HERMES_2026-09-29.md) records passing gates,
identical installed-adapter baseline failures and the untested live round trip.

## 2026-09-29

### Main PostgreSQL cluster upgraded to 17.11

Activated the owner-requested minor update after a fresh backup. The controlled
restart completed in 4.43 seconds; database and reconnect checks passed. See
[the PostgreSQL report](config/postgres/reports/PG17_11_UPGRADE_2026-09-29.md).

## 2026-09-29

### Update-bot: run reports rendered from the report's structured fields

The daily maintenance report arrived as one ~1500-character paragraph written by
the model (one wall of text, plus a second near-duplicate "finding" message), which
is unreadable in Slack. The controller now renders the run notification itself from
the report's `changes` / `deferred` / `unchecked` / `checked` fields: a one-line
header with counts, then `Changes` (before → after plus activation), `Deferred`
(reason plus next action), `Unchecked`, and `Checked, no action`, each field clipped
to a single line and the body held under a 3800-character budget. The model's
`summary` stays the plain record in `latest.json` and the Cairn checkpoint, and
receipts plus the published changelog keep the untruncated text. `role.md` now
constrains the optional `notification` field to short Slack mrkdwn that does not
restate the change list. Rendered from run `57743817`: 3626 characters, 34 lines,
all sections present. Covered by two new tests in `tests/test_update_bot.py`.

## 2026-09-28

### pgvector updated to 0.8.6

Updated the PG17 package and five approved database extensions after a fresh
backup, with no server restart. See the
[PostgreSQL report](config/postgres/reports/PGVECTOR_UPGRADE_2026-09-28.md).

## 2026-09-27

### Update-bot: owner-authorized software and OS updates

The owner clarified that discovery alone was insufficient: the job should update
Hermes, wigolo, llama.cpp, coding harnesses and the OS. Enabled maintenance-v2
authority for those targets, preserving active sessions, local patches and native
update channels. An independent root-owned Hermes source/venv snapshot protects
the maintenance agent and Slack sender from self-updates. A generic operation
envelope records intents/results in Cairn and drains admitted native transactions
after the 15-minute admission deadline. The publisher records meaningful outcomes
through isolated worktrees and normal commits/pushes.

Added a narrowly authorized root OS unit: routine Ubuntu packages and kernels only,
with dependency-origin/removal guards, deferred database/cluster/container/GPU
transitions, package-script restart suppression and no automatic reboot. Reboots,
OS release upgrades, database migrations and disruptive inference activation remain
outside routine scope. See config/update-bot for the installed policy and evidence.

### Daily maintenance discovery agent and independent completion monitor

Deployed the owner's approved first stage of the update-bot architecture: an
isolated Hermes profile using OpenRouter/DeepSeek v4.1 Flash, launched daily at
06:30 America/Los_Angeles (up to ten minutes jitter) by systemd. Its installed
policy authorizes inspection and proposals only. Existing updaters retain their
ownership; no software upgrade, service restart, reboot or development-checkout
change was performed by the discovery job.

The execution boundary enforces a read-only host filesystem, no privilege
escalation, one host-local lock, 15-minute agent/18-minute service deadlines and
cgroup descendant cleanup. An independent non-model monitor checks every 15
minutes and on failure, delivering through the existing Hermes Slack bot. Cairn
holds checkpoints; private run receipts distinguish execution, recording and
delivery. The first completed report's Slack message was read back successfully.

Live probes confirmed denied host/policy writes, denied sudo and user-bus access,
duplicate-lock refusal, and cleanup of a detached child. Commissioning exposed
and fixed filtered MCP environment propagation and overly strict report formatting;
failed/interrupted receipts remain preserved. Record-only finalization stored the
first survey without rerunning its observations. Provider failure and checkpoint
outage/retry paths are covered by fault-injection tests.

Rationale: the llama.cpp updater incident below demonstrated the need for both
adaptive inspection and independent failure visibility. The survey confirmed
installed llama.cpp build 11222 versus live build 10210. Activation and the
separately discovered OS maintenance remain held for explicit scope decisions.
Canonical files, trust-model limitations, first proposals and verification are in
[`config/update-bot/`](config/update-bot/README.md).

### llama: the daily llama.cpp auto-updater had never once succeeded

`llama-cpp-update.service` (user unit, daily timer) had failed on **all 20 runs** since it was
installed on 2026-07-31, always at CMake configure: `No CMAKE_CUDA_COMPILER could be found`.
`llama.cpp` had therefore been frozen at `000547513` while upstream moved on.

Root cause was environment, not code: CMake finds `nvcc` through `PATH`/`CUDACXX`, `nvcc` lives in
`/usr/local/cuda/bin`, and that directory is added to `PATH` only by `~/.profile` (login shells).
The unit is a *user* unit and the systemd user manager does not inherit `~/.profile`, so configure
could never locate the CUDA compiler. The `llama-27b.service` unit already set
`Environment=PATH=/usr/local/cuda/bin:...` for this exact reason; the updater unit was written
without it.

Fixed by adding `Environment=PATH=…` and `Environment=CUDACXX=/usr/local/cuda/bin/nvcc` to the unit
(repo copy now canonical at `config/llama/llama-cpp-update.service`, alongside the previously
unversioned `llama-cpp-update` script and `.timer`). Reproduced with a minimal
`project(t LANGUAGES CXX CUDA)`: fails under the systemd-manager `PATH`, succeeds with
`/usr/local/cuda/bin` prepended. The candidate worktree's stale
`CMAKE_CUDA_COMPILER-NOTFOUND` cache entry self-healed on the corrected configure — no wipe needed.

Verified end-to-end: `Result=success`, `master` fast-forwarded `000547513` → `a97cce86a`
(build 10210 → 11222), `llama-server --version` reports the new build, `--check` returns
`status=current`, and `llama-27b` stayed active with `:8081/health` ok throughout (the updater
never restarts live processes). Details and the still-open observability gap (20 silent failures,
no watchdog) are in `config/llama/README.md`.

## 2026-09-26

### Morning: household routine web app

Added the owner-requested `morning.harm.org` route to loopback port 8878 and
recorded the `morning.service` user unit. Sign-in codes speak on the kid’s bedroom
Mini; routines, adaptive reminders, and voices are managed behind authentication.
Scheduled reminders start disabled. Existing Announce/HA queue policy is retained.
Both tunnel configurations also preserve the already-live `usage.harm.org` route,
which was absent from the repository copies. No tunnel credentials were changed.

## 2026-09-17

### plant-praxis-bridge: watch the Areca Palm; record the Ficus top-probe fix

Two gaps closed in the watering-alert path.

**The Areca Palm was the last plant with a live sensor and no watcher.** Its
ThirdReality probe (`areca_palm_soil_moisture`, paired 2026-08-27) reported
healthily to HA and into VictoriaMetrics, but it appeared in neither the bridge's
`PLANTS` nor the HA automation's `numeric_state` triggers — so no THIRSTY alert
and, worse, no DARK alert: a dead sensor on it would have been invisible, which
is exactly the failure the DARK check exists to prevent. Added to `PLANTS` at a
provisional 30% (mirrors Palm, same habit). It had never been watered in the
recorded history (30-day range 32.8–50.2%, falling ~0.4–0.9 %/d), so it has no
drying curve yet; retune from its own curve after one dry-down.

**Ficus Audrey's top probe is reporting plausibly again.** It was dropped from
the bridge 2026-08-20 for reading a stuck ~23% while the deep probe showed the
plant fine at 37%. It had drifted up to ~34–38% through September, then jumped to
~83% at 18:56 PDT on 2026-09-17 as a real wet-after-watering reading and settled
~70% — no longer the old flat line. It stays out of the bridge (the deep Ecowitt
probe remains the trusted root-zone signal) until a post-fix dry-down gives it
its own rewater point, but the "false alerts from the stuck probe" caveat is
retired. ⚠️ The HA automation's trigger still watches this probe `below: 40`,
which is the pre-fix value and should be re-derived from the fixed probe's curve.

Verified: the bridge dry-run reads all seven plants (Areca Palm 33% against its
30% threshold, no alert); the four bridge unit tests and the six repository tests
pass. Repository validation still reports the same two pre-existing broken links
in `services/debug-escalation/README.md` noted on 2026-09-10 and 2026-09-15.

### Synced the HA automation to the bridge (same seven plants, same thresholds)

At the owner's direction, `automation.plant_drying_rate_has_slowed` was brought
into line with `PLANTS`, closing both cross-channel gaps left by the change
above:

- **Ficus Audrey trigger moved off the top probe.** It watched
  `sensor.ficus_audrey_top_soil_moisture` `below: 40` — a pre-fix value from when
  that probe read a stuck ~23%. It now watches the deep Ecowitt probe
  `sensor.gw1200b_soil_moisture_1` `below: 30`, the trusted root-zone signal the
  bridge uses. The fixed top probe still has no post-fix drying curve, so no
  threshold could be derived for it; a value set today would be a guess.
- **Areca Palm added** (`sensor.areca_palm_soil_moisture` `below: 30`), so the HA
  push channel now covers it too.

⚠️ **Trade-off accepted: Ficus sensor diversity across channels is gone.** Both
channels now read the same deep probe, so a failure of that probe leaves no
second opinion for Ficus on the HA side — the bridge's DARK check is its
detector. The redundancy the 2026-08-12 re-enable was for is therefore narrower
than it was; re-add a top-probe trigger once it has its own curve.

Applied through the gated `ha_config_set_automation` (strict best-practices mode
requires a rotating `BestPracticeKey` from `ha_get_skill_guide`). Verified by
read-back, not by the write's return value: the automation now returns all seven
triggers with the entities and thresholds above, config hash `2c6e662918732ae9`
→ `e5fe2f8b2a1db3b1`, entity `on` with a fresh `last_changed`. The automation's
`mode: parallel` / `max: 10` / `initial_state: true` and its single
`notify.notify` action are unchanged.

## 2026-09-15

### Added Copy buttons to the Windows SSH guide

The owner reported that the published command boxes lacked Copy buttons. All four
now copy their command text and announce success or clipboard failure. Verified
against the public page in Chromium: exact clipboard contents for each box,
keyboard activation, mobile layout, and denied-copy feedback.

### Published a short Windows SSH setup guide

At the owner's request, published the conversation's Windows OpenSSH instructions
at `https://tailscale.harm.org/windows-ssh/`. The public guide lives in
[`config/tailscale-index/site/windows-ssh/index.html`](config/tailscale-index/site/windows-ssh/index.html)
and is served directly from this checkout by the existing service. Commands were
checked against Microsoft's documentation; no Windows host was changed.

Verified local and public HTTP 200 with identical file bytes, the existing response
headers, and all 17 service links. The six validator tests passed; repository
validation reports the same two pre-existing broken links in
`services/debug-escalation/README.md` noted on 2026-09-10.

## 2026-09-14

### Removed the deprecated `gemini-cli` harness (Gemini models are unaffected)

`npm uninstall -g @google/gemini-cli` (was 0.44.1) plus the `~/.local/bin/gemini`
symlink. The package was deprecated upstream and nothing on this box invoked it:
no striatum-next backend adapter, no Council driver, no systemd unit, no MCP
server entry, no cron.

⚠️ **Harness, not model.** Gemini *models* are served through a different
harness, `agy` (Google Antigravity CLI, `~/.local/bin/agy`, a standalone 213 MB
ELF with no npm dependency) — 17 `agy-gemini-*` backends in striatum-next and the
`agy` Council member. Those are untouched and verified working after the removal
(`agy --version` 1.2.2; a live `--model "Gemini 3.8 Flash (Medium)"` run returns
PROBE-OK). Agents have repeatedly confused the two, so the harness list in
`AGENTS.md` now reads `agy` rather than `gemini`.

`~/.gemini/` was deliberately **left in place**: despite the name it is
Antigravity's config directory (3.0 GiB of `~/.gemini/antigravity-cli/`, plus the
shared `~/.gemini/config/`), it is live agy state, and deleting it would break the
Gemini backends. Unrelated too is wigolo's `GEMINI_API_KEY`, which reaches the
Gemini API directly and never went through the CLI.


### striatum harness Claude profiles get their tokens from the refresh timer

`claude-oauth-refresh` now mirrors each source profile's **access** token into
the striatum harness home that consumes it —
`harness-config/claude-code` from `~/.claude` (halbritt@gmail.com) and
`harness-config/claude-harm` from `~/.claude-harm` (halbritt@harm.org) — along
with the source's `oauthAccount` block, so each mirror reports the account its
token actually belongs to. Both harness profiles held empty credentials before
this: `claude-harm` was created empty at 05:42, and `claude-code` was zeroed at
08:02 when the 08:00 renewal rotated the refresh token an agent had copied into
it verbatim. Refresh tokens are deliberately **not** mirrored — two holders of
one refresh token cannot both survive a rotation — so a mirror can authenticate
but never rotate. Verified: both profiles return `loggedIn: true` on their own
account and PROBE-OK from a live `claude -p` run. Detail and rationale in
[`config/claude-oauth-refresh/`](config/claude-oauth-refresh/README.md).

### Claude Code OAuth tokens renewed by timer between sessions

New [`config/claude-oauth-refresh/`](config/claude-oauth-refresh/README.md):
`claude-oauth-refresh.timer` runs every 15 minutes and renews any local Claude
Code profile (`~/.claude`, `~/.claude-harm`) whose 8-hour access token expires
within 45 minutes, using the CLI's own token endpoint and client id. Motivation:
the CLI only refreshes lazily inside a running session, five minutes before
expiry, so between sessions the token lapsed and the agent-usage dashboard
reported `claude-harm` as expired for ~35 minutes on the night of 2026-09-13
while the CLI itself was fine. The dashboard (`halbritt/agent-usage`, now
pushed to GitHub as a private repo) was also fixed to re-check immediately when
a credential file changes instead of waiting out its 401 backoff. Verified
end to end with a forced renewal of `~/.claude`.

## 2026-09-10

### Private report linked from the tailnet index

Added a verified Genome Report card and `/genome/` redirect at
`tailscale.harm.org`. Report content remains outside Git and the public origin;
Tailscale Serve provides HTTPS on port 8786 from a dedicated local directory.
The index subsystem README records persistence, restoration, and withdrawal.

## 2026-09-08

### Exa wired in as Council's primary web search (`exa-search` CLI)

New [`config/exa/`](config/exa/README.md): a stdlib `exa-search` CLI over the Exa
search API, symlinked to `~/.local/bin/exa-search` and reading its key from
`~/.config/exa/env` (never a member's environment). Council
(`halbritt/council` e1c8b71, deployed as council-runtime release
`exa-search-20260908-e1c8b71`, unit repointed and restarted 21:39Z) now tells
web-granted members to search with `exa-search`, read pages with `wigolo fetch`
(bigger output budget for papers), and fall back to `wigolo search`; isolated
Claude members get `Bash(exa-search:*)`, opencode policy revision 3 opens bash
to `exa-search *`. Verified end to end with an isolated opencode member (glm)
returning live Exa results; the two smoke topics were archived. Pre-existing,
unrelated: the `fable` Claude member's session fails with
`provider_authentication_failed` (seen since 2026-08-30).

### wigolo vs Exa search comparison; Exa account opened

Signed up for [Exa](https://exa.ai) (free tier, no card; key in `~/.config/exa/env`,
never in git) and ran a 40-query blind comparison against the on-box
`wigolo` daemon, judged by local Qwen3.8-27B, plus a 15-URL
fetch leg. Exa `auto` won decisively on technical and research queries
(nDCG@5 0.94 vs 0.54 overall) and on latency; parity on news and Council-style
queries. Root cause on the wigolo side is DuckDuckGo challenging proximal's IP
mid-run (wigolo reports it as `ok:0`), leaving Bing's HTML endpoint alone.
Fetch is near parity once wigolo's ~14k-token default output budget is raised.
Write-up + harness + raw results in
[`config/exa/exa-comparison-2026-09-08/`](config/exa/exa-comparison-2026-09-08/README.md).
Recommendation recorded: Exa as primary search for Council / grounding, wigolo
as keyless fallback and fetch. Total Exa spend: $0.37 of free credit.

### wigolo updated to unreleased upstream main (c6ad4479)

Rebuilt `wigolo` from `~/git/wigolo` at upstream `main` `c6ad4479`
(2026-08-19) and installed the tarball over the global npm `0.2.1`, ahead of a
planned wigolo-vs-Exa search comparison. npm has had no release since `0.2.1`
(2026-07-19); `main` carries 132 commits, mostly fetch fixes and an opt-in
anti-bot ladder whose knobs all default off. Build clean; test suite 8371/8401
with the 12 failures confined to REPL readline tests that fail under a
non-TTY runner (`--help` paths exit 0 in a real shell). `wigolo doctor` OK
after the `wigolo.service` restart; the Claude Code MCP entry uses the same
global binary. Not fully re-audited — dependency/egress delta scanned only,
see the README. `SOURCE_COMMIT` now records `c6ad4479`.

### AI Newsroom public publication

Added `newsroom.harm.org` through the existing Cloudflare Tunnel to the new
loopback static origin on `127.0.0.1:3913`. The user explicitly requested a news
page, Local Inference coverage, and weekly synthesis. Application code and
canonical web/editorial units live in `/home/halbritt/git/ai-newsroom`; this repo
owns public ingress and the host record (`config/ai-newsroom/README.md`).

The site has a front page, topic pages, 30 historical editions (184 links), RSS,
and a source-linked editorial. Private SQLite archives and draft files stay
outside the served root. Daily selections are saved independently of Slack
acknowledgments. The Sunday 10:00 Pacific timer drafts editorials but does not
automatically publish them. Initial model drafts failed factual review and stayed
private; the first published piece was authored by Codex and passed a separate
local-model critic.

Before installing, a diff exposed an existing live `pastebin.harm.org` ingress
rule absent from the repo. Preserved it and reconciled both canonical copies;
the installed change only added the newsroom hostname. Both configs validate
and have matching ingress. Restarted cloudflared, then verified newsroom root,
topic, CSS, RSS and editorial over public HTTPS. Database/draft paths return 404.
Existing tailscale, tokens, dram, Plane and Pastebin routes still return 200.
Desktop/mobile browser checks passed without overflow or script errors.

## 2026-09-06

- striatum-next wake units: shared drop-in `striatum-wake-.service.d/gomemlimit.conf` (`Environment=GOMEMLIMIT=24GiB`) after a global OOM kill of a 46 GiB drive at 19:47Z; installed on the box (`daemon-reload` done), mirrored here. Courtesy drives (instance scratchpad `cdrive-pnnp.sh`) export the same. Durable fix: the generator (`striatum-next` follow-up 15).

## 2026-08-31

### striatum-train landed the governance transaction (attempt 2)

Attempt 1 (22:09) failed closed at `make deploy` on latent defects in the Principal-signed branches; three striatum-next fixes later, attempt 2 (23:07) merged both branches, regenerated D0010/D0016, passed the full check, deployed `e1d8124`, pushed, and wrote the observed closes. Timer disabled after the done-marker; units retained.


### striatum-train: executed now under a Principal timing amendment

The Principal amended the train's timing ruling ("do it now", striatum-next ledger RQ-345848) after the guard condition proved unsatisfiable without a separately-authorized materialization act. The script gained two env-gated modes — a forced-ruling mode that logs the ledger record and skips the condition, and a detached-worktree mode that runs the transaction from a clean worktree at origin/main and pushes `HEAD:main` (the shared checkout's uncommitted files are never touched) — and was run immediately.


### wezterm: SSH mux PATH fixed with `/usr/local/bin` mirror links, pinned build bumped to 20260901

A remote client (Windows `halbr@peecee`) could not attach to the `proximal`
WezTerm mux: the version handshake failed with `EOF while reading leb128`, even
after client and server were both on `20260901-002820-4fbd6b8e`. Root cause was
**PATH, not version skew**: `ssh_domains` with `multiplexing = 'WezTerm'` spawns
`wezterm-mux-server` over the non-login SSH exec PATH
(`/usr/local/{sbin,bin}:/usr/{sbin,bin}:…`), which never includes `~/.local/bin`
— that path is only added by login shells via `~/.profile`. The spawn emitted
nothing and the client misread it as an incompatible server.

Fix (both layers): (1) the canonical client profile already sets
`remote_wezterm_path = '/home/halbritt/.local/bin/wezterm'` to bypass PATH; (2)
the installer now mirrors `wezterm` and `wezterm-mux-server` into root-owned
`/usr/local/bin` (on the SSH PATH) as symlinks to the `~/.local/bin` links, so
even a client that omits `remote_wezterm_path` connects. The pinned build was
bumped `20260715-174104-3658b656` → `20260901-002820-4fbd6b8e`
(`WEZTERM_VERSION`/`WEZTERM_SHA256` updated together in `install-user.sh`), and
the live mux was restarted onto the new build. `wezterm-mux-server --version`
now resolves to the pinned build from the SSH exec channel.

### striatum-train: condition read could never fire on the guards

The 04:30 train's guard condition read the check registry by a key that does not exist (`id` vs `check_id`) and treated an absent `delivery_status` — which is what a delivered check looks like — as undelivered, so it reported 0/3 unconditionally and only the 2026-09-07 fallback would have landed the governance transaction. Fixed before the first fire: delivered == present and not red. Live 0/3 confirmed (the guards are genuinely red); synthetic 2-delivered/1-missing reads 2.


### Added a two-year Home Assistant VictoriaMetrics store

Deployed a second VictoriaMetrics v1.150.0 instance dedicated to 34 allowlisted
Home Assistant numeric sensors. The backend binds only `127.0.0.1:8428`, keeps
two years, stops ingestion below 20 GB free, and caps cache memory at 512 MiB.
`vmauth-homeassistant` exposes tailnet port `8427` with independent write-only
Home Assistant and query-only Grafana/plant-bridge users. Anonymous access,
reader writes, and writer queries were rejected in live tests.

`vmctl` imported the selected InfluxDB history: 34 source series and 1,063,433
numeric source samples were processed, while ingestion relabeling retained the
732,391 `value` samples used by the dashboards and discarded unrelated numeric
attributes. The retained series begin at `2026-02-07T06:50:20.035Z`. A final
cutover delta processed 74 more source samples with no retries. The normalized
schema is `homeassistant_state_value` with `db`, `domain`, `entity_id`, and
`unit` labels.
Exact-timestamp deduplication is set to 1 ms, matching VictoriaMetrics storage
precision, so an inclusive delta-import boundary cannot produce duplicate
query results while distinct sensor timestamps remain intact.

Grafana now provisions authenticated datasource UID `victoriametrics-ha` and
parallel VictoriaMetrics variants of the Plant Moisture and Indoor Environment
dashboards. Datasource health passed and a 24-hour Grafana query returned 134
points. The original `influx-ha` datasource and dashboard UIDs remain for
rollback.

`plant-praxis-bridge` now queries VictoriaMetrics with the real stored sample
timestamp (`tlast_over_time`) so DARK detection preserves its semantics. Four
unit tests cover timestamp age, missing series, backend dispatch, and a missing
backend configuration. Live
InfluxDB and VictoriaMetrics dry-runs produced the same six plant decisions;
the hourly timer retained a future `NEXT`. Its environment file keeps the old
read-only Influx credential for `METRICS_BACKEND=influxdb` rollback.

### Prometheus replaced by VictoriaMetrics without changing scrape sources

Prometheus 2.45.3 was replaced by VictoriaMetrics v1.150.0 at the existing tailnet-only
`100.85.100.81:9091` API endpoint. The eight target definitions, 15-second scrape interval,
15-day retention, job and instance labels, Grafana datasource UID, 22 alert expressions, and
existing Alertmanager delivery remain in place. `vmalert` now evaluates the four rule files and
persists alert state back to VictoriaMetrics. Seven targets were healthy at cutover; the existing
enceladus exporter outage remained the sole failed scrape.

The migration used a Prometheus admin snapshot while Prometheus was still serving. `vmctl` read
817,888,782 samples from 26 blocks in 4,036 requests with no retries. VictoriaMetrics rejected
44,968,397 samples whose timestamps were older than the preserved 15-day retention window.
Pre-cutover checks found equal label sets for all 22 rule expressions. The post-cutover range check
returned 350 consecutive hourly node `up=1` points from 2026-08-16 02:00 PDT through
2026-08-31 01:00 PDT. Prometheus is disabled, not removed, and its original
`/var/lib/prometheus/metrics2` store remains the rollback source.

VictoriaMetrics cache memory is capped at 2 GiB because its 60%-of-host default is inappropriate
on this shared 125 GiB workstation and the source TSDB was only 683 MiB. Repeated scrape failures
are log-suppressed for five minutes without hiding target health or the `TargetDown` rule.

Grafana continues to provision the datasource as `Prometheus` with UID `prometheus-proximal`; the
Prometheus plugin queries VictoriaMetrics's compatible API. Attempting to rename that provisioned
UID to `VictoriaMetrics` caused Grafana's duplicate-UID startup failure and was reverted. This is a
consumer-identity constraint, not evidence that Prometheus still serves the endpoint.

## 2026-08-21

### Postmortem: OOM — runaway `rg` store-greps from agent harnesses

Four OOM kills in ~24h, every victim a single `rg` ballooning to ~84 GB anon-RSS.
Root-caused to two independent full-store greps: (a) striatum-next lanes re-grepping
the content-addressed store despite correct input materialization (no hash→blob
affordance; empty `cas/`), and (b) CAPLAB's codex eval, whose `REVIEW_PROMPT_V1_CHANGESET`
passes the change-set `base` as only a bare hash, obliging the model to grep for it.
Full analysis: [`postmortems/2026-08-21-oom-rg-store-grep.md`](postmortems/2026-08-21-oom-rg-store-grep.md).
Plane tracking: `PROXIMAL-7`.

Mitigation applied (2026-08-21): `rg` `--max-filesize=100M` via `RIPGREP_CONFIG_PATH`
(`~/conf/ripgreprc`, exported in `~/.bashrc` + `~/.profile`). **Partial only** — claude-code
uses a built-in ripgrep that ignores custom config, and codex ships a bundled `rg` with a
clean env (no `RIPGREP_CONFIG_PATH`), so neither OOMing backend reads the cap. Kept for
interactive/system `rg` hygiene; does not replace the two durable fixes (CAPLAB-86, STRNEX-55).

### llama: MTP draft-depth sweep — depth 2 confirmed

`--spec-draft-n-max` 1/2/3 on the live XL config: depth 3 helps only predictable output
(code 81 tok/s) and costs ~10% on prose (acceptance 0.43); depth 1 is safe but slower on
code. Depth 2 kept. Acceptance is content-dependent (0.43–0.94). Table in
[`config/llama/`](config/llama/).

### llama: UD-Q4_K_M → UD-Q4_K_XL, long-context throughput benchmarked

Same 131072 context, richer dynamic quant (~16.4 GiB). A/B through the live server:
prompt processing 1167 vs 1145 tok/s @ 27.3k tokens, generation 57.6 vs 58.1 tok/s,
MTP acceptance 0.57 both — a wash; the XL buys quant quality for ~1.1 GiB of headroom
(22.6 GiB used, 1.46 GiB free after inference). Closes the 2026-08-20 unbenchmarked
caveat. Details in [`config/llama/`](config/llama/).

## 2026-08-20

### llama: Q5_K_M → UD-Q4_K_M, context 65536 → 131072

The Council `qwen-chair` turn on the long `quartermaster` topic renders ~85k tokens of input
and failed every dispatch against the 65536 slot. The [`llama-27b`](config/llama/) override now
serves `Qwen3.8-27B-UD-Q4_K_M.gguf` (~15.3 GiB) at 131072 context — the smaller quant pays for
the doubled q8_0 KV within the fail-closed `--fit off` residency policy (~21.6 GiB of 24 GiB
resident, MTP draft retained). Validated by a successful ~90k-token chair turn the same day;
long-context throughput not yet re-benchmarked. Prior config saved on-box as
`override.pre-q4km-ctx-20260820`.

## 2026-08-18

### Qwen3.8 serving now fails closed instead of spilling onto CPU

The Council chair workload exposed a severe throughput failure in the primary
[`llama-27b`](config/llama/) endpoint. With 196608 context and llama.cpp's default automatic
fitting, generation measured 8. 317 tokens/s (about 7.6 tokens/s over a later long run), prompt
processing measured 13.870 tokens/s, and the process combined about 21.1 GiB of GPU residency
with another 6.57 GiB mapped on the host and about 4.9 GiB swapped.

After unloading the competing whisper.cpp and Ollama GPU residents and reducing context to
65536, generation reached 63.957 tokens/s. A confirming launch with the exact intended flags,
`-c 65536 -ngl all -ngld all --fit off`, reached 64.181 generation tokens/s and 137.200 prompt
tokens/s, accepted 35/42 MTP draft tokens, and used 22.676 GiB of GPU memory.

The canonical Qwen3.8 drop-in now records that exact configuration. Both the main-model and MTP
draft layers are pinned to the RTX 3090, and automatic fitting is disabled. GPU contention will
therefore surface as a load failure instead of silently degrading into CPU offload. The service
remains single-slot (`-np 1`); callers needing more than 65536 context must choose a smaller
model/KV representation or explicitly benchmark another configuration.

## 2026-08-12

### plant-praxis-bridge timer went silent at the 2026-08-07 reboot — moved to OnCalendar

Watering alerts stopped for 5 days. The
[`plant-praxis-bridge`](config/plant-praxis-bridge/) timer last triggered
`2026-08-07 18:05:02`, ~48min before the `18:52:50` reboot, and never fired
again — while still reporting `enabled` and `active`, which is why nothing
looked wrong.

Cause: the unit had only monotonic triggers, `OnBootSec=10min` +
`OnUnitActiveSec=1h`. After the reboot both evaluated as already-past
(`next_elapse=0`), so the timer went straight to `SubState=elapsed`, and
`OnUnitActiveSec=` had no in-session service activation to count forward from —
leaving `NextElapseUSecMonotonic=infinity`, i.e. enabled, active, and never
going to run again. `Persistent=true` was already set but is a no-op here: it
only applies to `OnCalendar=` triggers.

Fix: `OnCalendar=hourly` (keeping `RandomizedDelaySec=5min` and
`Persistent=true`). Wall-clock re-arming is reboot-proof, and `Persistent=` now
actually catches up a run missed during downtime. Verified: timer re-armed to a
real `NEXT`, and the catch-up run filed the alert that had been stuck behind the
outage — `PRAXIS-17`, Ficus Audrey soil sensor dark 134h (silent since
`2026-08-07 02:14Z`, a separate battery/sensor fault to chase).

Not a Grafana fault: the `plant-moisture` dashboard has no alert rules and never
did — it is visualization only, and its "red <30%" panel title is a gauge
display threshold, not an alert.

### HA watering automation re-enabled as a redundant channel

Reversed the 2026-07-23 "Praxis is the sole watering channel" decision: a
channel that can go silent for 5 days without anyone noticing has not earned
sole custody. `automation.plant_drying_rate_has_slowed` on the appliance is back
on, with the previously-missing Dracaena Michiko trigger added and
`initial_state` corrected to `true`. Duplicate alerts are deliberate; retire the
HA side again only once the bridge has demonstrably survived a reboot. Details
in the [appliance CHANGELOG](../../devices/home-assistant-fernside/CHANGELOG.md);
the two-channel threshold-sync contract is documented in
[`config/plant-praxis-bridge/`](config/plant-praxis-bridge/).

Note the coverage asymmetry: the HA side sees THIRSTY only. Staleness (DARK)
detection exists solely in the bridge, because a dead sensor never crosses a
numeric threshold.

### plant-praxis-bridge: an already-alerted dry plant logged nothing

Found while diagnosing the above. `file_item()` returns early once the dedup
flag is set, and the THIRSTY branch had no log call of its own — so a plant that
was dry *and* already alerted produced no output at all. Dracaena Lisa sat at
~2% for 9 days and was absent from every single run's logs; the driest plant on
the box was the least visible one. The THIRSTY branch now logs its state every
run, including how long it has been dry and the value it re-arms above.

## 2026-08-06

### wigolo synthesis switched to native gemini-3.6-flash (free tier)

Acting on the re-benchmark below: rewired the `wigolo` MCP
registration from GLM 5.2/OpenRouter to the native `gemini` provider with
`gemini-3.6-flash` — the round's best reports at both depths, leak-free, and
free-tier cost. The blocking caveat dissolved on inspection: ai-newsroom no
longer calls Gemini (its "gemini" grep hits are topic keywords and subreddit
names in `newsroom/sources/`), so the `GEMINI_API_KEY` in
`~/.config/ai-newsroom/env` is a leftover and wigolo is now effectively its
only consumer. Deliberately staying on the free tier — wigolo is low-volume;
watch billing to confirm it never charges. Canonical block updated in
`config/wigolo/mcp-config.json`; GLM 5.2
rollback block preserved in git history (`d3167f0`).

### wigolo synthesis re-benchmark: GLM 5.2 holds; DeepSeek V4 Flash unfit; Gemini leak gone

Re-ran the `wigolo` synthesis-model benchmark (8 headless
`research --json` runs, standard + comprehensive) against two challengers:
`deepseek/deepseek-v4-flash-0731` (~1/10 GLM 5.2's OpenRouter price) and
`gemini-3.6-flash` (both via OpenRouter and via the native gemini provider on
the ai-newsroom `GEMINI_API_KEY`).

Findings: DeepSeek is disqualified structurally — at the default `standard`
depth its reasoning starves wigolo's `reportChars/3` output cap to
`empty content in response` (template fallback), and at `comprehensive` its
51.7s synthesis rides within 14% of the hardcoded 60s timeout. Native
gemini-3.6-flash produced the best reports of the round and the July
thinking-leak did **not** reproduce, making it a viable challenger at
free-tier cost, but it would couple wigolo to the ai-newsroom key's rate
limits. Gemini via OpenRouter is 3× GLM's cost and wrote the weakest reports.
GLM 5.2 stayed solid at `standard` but truncated mid-sentence at
`comprehensive` this round. **Wiring unchanged: GLM 5.2 via OpenRouter.**
Full table in `config/wigolo/README.md`.

### Removed the idle local Qwen sentiment fallback

Traced the resident Ollama `qwen3:14b` runner to the
`memory-price-tracker-ingest.service` fallback chain. It had no active caller
and no generation request after the August 2 fallback run, but
`OLLAMA_KEEP_ALIVE=-1` retained it at about 2,990 MiB of GPU memory.

The canonical production chain is now peecee `qwen3.6:27b`, then proximal's
already-resident llama.cpp server, then the tracker's deterministic degraded
mode. The optional local Ollama fallback remains supported by application code
but is no longer configured in production. OpenRouter was not added: the
tracker has no current integration, and this change requires no credential.

Installed the versioned production drop-in, restarted only the ingest watcher,
and confirmed its effective environment no longer contains
`OLLAMA_FALLBACK_HOST` or `OLLAMA_FALLBACK_MODEL`. After `ollama stop
qwen3:14b`, Ollama reported only `nomic-embed-text:latest` resident and GPU free
memory increased from 1,463 MiB to 4,458 MiB. The ingest watcher returned to
active/running state with its 86,400-second schedule.

## 2026-08-05

### Host state moved into the fleet layout

The repository changed from a single-host root to a fleet structure. All 27
`proximal` subsystem directories moved intact to `hosts/proximal/config/`; this
host changelog, agent instructions, and Plane guide moved to
`hosts/proximal/`. Git moves preserve the existing content and commit graph.

Added a machine manifest, host notes, reusable `developer` / `linux` / `server`
roles, a shared configuration layer, SOPS/age migration policy, a documented
history-preserving import process, and lightweight manifest/reference
validation. The generic WezTerm mux server profile moved to
`shared/editor/wezterm/server.lua`; its pinned binary, client profile, and host
installer remain under `proximal`.

The pre-existing Windows `nvidia_gpu_exporter` configuration for `peecee` was
the one machine-owned exception nested inside `proximal` observability. It now
lives under `hosts/peecee/config/nvidia-gpu-exporter/`; `proximal` retains the
Prometheus scrape job, alert rules, and dashboards that consume it. The Windows
host was not changed or reverified during this repository-only reassignment.

Three installed units execute code directly from this checkout. Their canonical
and installed paths were updated together: `quectel-sms-gateway.service`,
`tailscale-index.service`, and `plant-praxis-bridge.service`. The SMS gateway and
tailnet index restarted active; the plant bridge timer remained active. The
tailnet index loopback origin returned successfully after the move. No secret
value or service configuration value changed.

Verification after the move: fleet validation passed for two hosts, four roles,
and the shared WezTerm reference; all 272 baseline tracked paths had an explicit
destination; 46 CAPLAB unit tests passed with the existing opt-in PostgreSQL
integration test skipped; Python, JSON, TOML, YAML, XML, shell, Prometheus,
Alertmanager, Cloudflared, and affected systemd syntax checks passed. The public
tailnet index sweep returned only expected 200/302 responses.

## 2026-08-04

### Root-FS pressure relieved; unused models archived to `/nvr/models-archive/` → `llama/`
A filesystem-full alert fired on root (`/` at 89%, 1.6T/1.8T). Cleaned up ~220G of
re-downloadable caches (`~/.cache/huggingface`, `uv`, `go-build`, pypoetry, pip, playwright),
and moved **all unused model quants + the raw bf16 build source (~305G)** from `~/models/` to
the spinning disk at **`/nvr/models-archive/`** (8.8T free). Root dropped to ~60% (712G free).

Only the two files actually in service remain in `~/models/`: the served `APEX-I-Compact.gguf`
and the `Striatum-FT/` symlink → the loaded LoRA adapter. Archive location and the restore path
documented in [`llama/README.md`](config/llama/README.md). Service verified: `llama-27b` active, `/health`
ok. (See `git log` for the move itself; the `~/.cache` clear was ephemeral cache, not versioned.)

### Hermes connects to Slack as its own Agent-mode bot → `hermes/`
Hermes joined Slack for the first time, as a dedicated **"hermes" app** in the
`gearheads` workspace (truckchat.slack.com, member `U0BMCL982NP`, bot
`B0BND7XHWFJ`) — separate from the `openclaw` app, so no Socket Mode conflict.
The Hermes messaging gateway was installed as a user systemd service
(`hermes gateway install`, linger on, `GATEWAY_ALLOW_ALL_USERS=true` + open
DM/group policy mirroring OpenClaw).

Running with DEBUG logs surfaced **two independent root causes** that both had
to be fixed before a DM round-tripped:
1. **The Slack app must carry the full manifest scopes + event subscriptions,
   in Agent mode.** The app was initially installed with only
   `chat:write`+`channels:history`, so DMs silently never reached the box
   (Socket Mode connected fine via the xapp token, but no `message.im` events).
   Fixed by reapplying `hermes slack manifest --name "Hermes"` (Agent mode by
   default) at Features → App Manifest and reinstalling.
2. **The gateway needs `OPENROUTER_API_KEY` in `~/.hermes/.env`, not just
   `~/.profile`.** systemd never sources a shell profile, so the LLM call failed
   with "OpenRouter credential pool has no usable entries" and the bot replied
   "Sorry, I encountered an unexpected error." Fixed by adding the key to
   `~/.hermes/.env` and restarting the gateway.

Verified round-trip: DM → `assistant_thread` event → Slack-origin session
(`platform=slack`) → `run_agent` via openrouter/deepseek-v4-flash-0731 →
reply posted to the Slack thread. DEBUG `-vv` reverted to default logging.
Full runbook + both root causes: `hermes/SLACK_ONBOARDING.md`.

## 2026-07-31

### Praxis systemd recovery no longer latches or rolls back transient failures → `praxis/`
The canonical and installed user units now disable the finite start-rate window
for the always-on daemon. A watchdog or dependency crash remains under
`Restart=always` instead of leaving Praxis failed after the default five-start
budget. The desired-state set now also includes `praxis-rollback.service`.
Its application-repo handler classifies the failed unit before acting: only the
guarded boot contract (`Result=exit-code`, `ExecMainStatus=78`) can move the
checkout; watchdog and ordinary runtime failures preserve the release. Status
78 is excluded from ordinary restart so the rollback handler is its sole
recovery owner and a loop-guard refusal cannot restart-spin.

## 2026-07-29

### Praxis SMS moved to the Quectel EC25; Android gateway deprecated → `cellular/`
The EC25 line (510-520-4061) is now **Praxis's exclusive SMS carrier**. New
`quectel-sms-gateway.service` (system unit, `User=halbritt` + dialout, loopback
`:8852`): owns the single-consumer AT port, re-speaks the capcom6 local-mode HTTP
contract (so praxis's carrier changed by env swap only — `PRAXIS_ANDROID_SMS_URL` →
`127.0.0.1:8852`), sends SMS-SUBMIT PDUs in UCS2 with concat UDH (emoji + long praxis
copy survive; verified 3-segment loopback with astral emoji), sweeps inbound in PDU
mode (GSM7+UCS2 decode, concat reassembly), and POSTs the `sms:received` webhook to
praxis's listener on `127.0.0.1:8850` — deleting from modem storage only after a
successful idempotent dock. SMS bytes now leave the box only over the radio itself.
Deprecated: the Moto G capcom6 gateway (unreachable/asleep at cutover; its webhook
target — the tailscale-serve `:8851` front — is removed, so the stale registration is
inert; unregister or uninstall when the phone wakes). Migration announced to the owner
by SMS from the new line. Praxis-side docs updated (praxis `12ba7a3`, docs-only).

### Praxis: register-full black-hole + watchdog starvation fixed → `praxis/`
Same-day follow-up to the entry below — both bugs it filed are now fixed and live
(praxisd on `0e167b4`, 06:48Z). **PRAXIS-24:** a due ⏰ now pages the owner even at
register cap — with an honest "stays parked" note — and the commitment takes a slot
silently when one frees; at-most-once rides the delivery ledger's existing attempt rows
(no new event kind — a new kind would crash a rolled-back release at boot).
**PRAXIS-25:** the Android SMS gateway gets a 3 s transport timeout
(`PRAXIS_ANDROID_SMS_TIMEOUT_SECONDS`) and the night-shift follow-through loop a 10 s
shared egress budget (`PRAXIS_FOLLOWTHROUGH_EGRESS_BUDGET_SECONDS`) — worst-case
blocking egress per tick is now well under the 30 s watchdog. Deploy lesson recorded:
the `praxis-release-prev` rollback tag had leaked to origin, so the cutover's
`git fetch --tags` failed with "would clobber existing tag" once the local tag moved —
the remote copy is deleted; that tag is local operational state and must never be pushed.

### Praxis: SMS is now the default ⏰ reminder outlet → `praxis/`
Owner directive: fired reminders now page the owner's SMS (the Android gateway carrier,
RFC 0019 v2) regardless of which connector the directive arrived on; acks and proposals
stay origin-routed. Praxis PRAXIS-23, deployed as `de9352b` via the release pipeline —
which took three attempts, all environmental: the preflight canary ran the *old* tree's
script pre-cutover (its `:8848` EADDRINUSE fix had to be hand-bootstrapped into the live
tree — a standing gotcha for any deploy-pipeline fix), and the live-smoke ⏰ fire gate
cannot pass while the owner's active register is at cap (7/7 today), now degraded loudly
instead of auto-rolling-back. Two praxis product bugs filed en route: **PRAXIS-24** (due
reminders black-hole silently when the register is full — they will not fire until a slot
frees) and **PRAXIS-25** (the 03:00Z watchdog double-SIGABRT + spurious auto-rollback of
master: sequential 10 s carrier POSTs to the sleeping phone gateway starve the 30 s
watchdog inside one tick). Also of note: praxisd had been silently running the rolled-back
prior ref since 03:00Z; this deploy returned it to master.

### Quectel EC25-AF + RedPocket AT&T line brought up → `cellular/`
A Quectel EC25-AF (USB `2c7c:0125`) with a freshly activated RedPocket AT&T-network SIM
(line **510-520-4061**, IMEI `865493045248656`) was brought from "registration denied" to
**working data + two-way SMS** over 2026-07-28/29. The root cause of the ~1.5 h attach
failure was the **LTE attach APN**: the AT&T MBN profile defaults PDP context 1 to
`broadband` (postpaid), which AT&T rejects for MVNO subscriptions —
`AT+CGDCONT=1,"IPV4V6","RESELLER"` registered the modem within 20 s. Secondary fixes:
cleared pre-activation FPLMN blacklist entries off the SIM (313-100, 312-680), enabled MBN
AutoSel, force-enabled IMS. Data verified end-to-end from the modem's own stack (QPING 4/4,
DNS); SMS verified both directions, with the documented caveat that inbound rides SMSC
retries and can lag minutes.

Two expensive red herrings are recorded in the subsystem README so they aren't re-chased:
the Moto G used for a SIM test kept its **RCS registration** after the SIM came out, so
inbound tests "showed delivered" while going to the phone over Wi-Fi; and RedPocket's
"plan expires tomorrow, make a payment" texts turned out to be mid-activation automation
noise (plan is annual, renews 2027-07-28). **Still open: voice.** IMS registration never
completes (bearer + P-CSCF granted, SIP registration stalls) and AT&T has no CSFB, so
calls fail instantly; prime suspect is the 2021-era `EC25AFFDR07A10M4G` firmware, with the
discriminating phone-voice-test and the Quectel-forum firmware request as the two next
moves. New subsystem dir [`cellular/`](config/cellular/) holds identifiers, desired NV state,
bring-up gotchas (including the `/dev/ttyUSB2` re-enumeration race that can wedge the AT
port), and a quick-reference for AT/QMI access.

### Tailnet landing page folded in → `tailscale-index/`, BinKeeper cards repaired
`tailscale.harm.org` had been serving from `~/git/tailscale-index`, a directory that was
**not a git repo** — no owner, no history, no link check. Consequence: all three BinKeeper
cards pointed at `https://…:8765/bin-photo/…` and returned 404. BinKeeper had left Engram's
port for its own service (`binkeeper.service`, `127.0.0.1:8766`) during the `BINK-11` /
`BINK-13` authority cutover, and mounts its authoring app at **root**, not `/bin-photo/`.
Repointed to `:8766/` (photograph + label), `:8766/register`, `:8766/bins/` — all `200` over
tailnet HTTPS. The move was weeks old; it surfaced only when someone tried to photograph a bin.

Fixed the class, not the instance. The page, `server.py`, the user unit, and a new
`bin/check-links.sh` now live in [`tailscale-index/`](config/tailscale-index/). Deliberate deviation
from **canonical-in-repo / installed-on-box**: `tailscale-index.service` was repointed
(`WorkingDirectory` + `TAILSCALE_INDEX_SITE_DIR` + `ExecStart`) at the checkout, so the file
the browser gets *is* the file in git — **one copy, no drift**. That split exists to give
root-owned `/etc/…` files a versioned source; it buys nothing for halbritt-owned files under
`~/git`, and a second copy is exactly the failure being fixed. `server.py` serves
`Cache-Control: no-cache`, so an edit is live on the next request. Verified after cutover:
unit active/enabled from the new path, origin on `127.0.0.1:3912`, `https://tailscale.harm.org/`
`200` and byte-identical to `site/index.html`.

The link sweep found **two more dead cards**, both serve-mapping-outlives-origin: Striatum Web
UI `:9443` and Harm Site Mirror `:8890` (502 — `striatumd` retired 7/21, `harm-enterprises`
stopped 7/25). Both **removed on the owner's call** later the same day, and recorded in the
subsystem README's "Removed cards" table so either is restorable if its subsystem is rolled
back. **The two serve mappings were then torn down** on the owner's call
(`sudo tailscale serve --https=<port> off`), so the ports no longer answer at all rather than
completing TLS and 502ing — `serve status` 22 → 20 mappings, both verified refusing
connections. The exact restore commands were captured from the live config first and written
into each subsystem's rollback path (`striatum/`, `harm-enterprises/`), since recreating a
serve mapping is part of reviving those services.

Also added a **BinKeeper: Sort a Stash** card (`:8766/stash`) — a live surface that had never
been listed despite getting its own operator tab in BinKeeper `6ee3001`. The page is now 14
cards with `check-links.sh` exiting `0`, the first time it has been all-green.

Supersedes `observability/tailscale-index-card.patch`, the workaround that recorded index
edits as an unapplied `.patch` because there was nowhere to version the real page. Kept for
history; the old `~/git/tailscale-index` is kept on disk with a MOVED banner and a rollback
path. Nothing deleted.

## 2026-07-28

### Hermes Agent installed as a third local agent harness → `hermes/`
[`NousResearch/hermes-agent`](https://github.com/NousResearch/hermes-agent) `0.19.0`
(upstream `30526baa`), installed via the official `install.sh` after reading it rather than
piping it blind. It lands in `~/.hermes/` (~2.0 GB) with a **uv-managed private Python 3.11
venv** — the one agent tool here that doesn't follow the box's global-npm convention,
because upstream ships it as a Python package with a bundled node/TUI side-car. Not under
systemd: interactive CLI, nothing resident, nothing listening, and `~/.local/bin` was already
on `PATH` so no shell rc was touched. Only system-level change was **ffmpeg** via apt
(the installer's one `sudo` need; `uv`, node 24, and ripgrep were already present and reused).

It was installed to make a real comparison possible: it had been floated as a candidate for a
**pre-dispatch triage agent** that must run local, against `claw` and roll-our-own. What it
brings that `opencode`/`openclaw` don't is the closed learning loop — autonomous skill
creation, self-improving skills, FTS5 cross-session recall.

**Wired to GLM 5.2 via OpenRouter** (`z-ai/glm-5.2`, 1M ctx, $0.769/M in / $2.42/M out),
reusing the `OPENROUTER_API_KEY` already exported from `~/.profile` — the key is deliberately
*not* copied into `~/.hermes/.env`, so rotation stays single-source. This re-applies a
conclusion already benchmarked for `wigolo/` on 2026-07-21: OpenRouter
returns GLM's reasoning in a *separate* field, so `content` is always clean prose, whereas a
local reasoning model's thinking tokens compete with the answer inside a fixed budget — which
matters for a harness running up to 500 turns with compression at 50% of context.
**The local path was verified working first and is documented as a first-class alternate**
(`provider: custom` + `base_url http://localhost:8081/v1` + `qwen3.6-35b-a3b`), so a
nothing-leaves-the-box configuration is proven rather than assumed.

Verified: `hermes -z` → `hermes-ok` on the local endpoint; tool-call test on local
(`uname -r` → `6.8.0-124-generic`) and on GLM 5.2 (`hostname` → `glm-ok proximal`);
`hermes doctor` clean on provider + `✓ OpenRouter API`, 16 toolsets, 70 bundled skills.

⚠️⚠️ **Data-egress trap found while documenting the local-alternate path:** `--provider custom`
with `model.base_url` unset does **not** error — it silently resolves through to **OpenRouter**
(`explicit → $CUSTOM_BASE_URL → config → $OPENROUTER_BASE_URL → OPENROUTER_BASE_URL`) and bills
for it, while reading to the operator as on-box and free. Caught by checking
`journalctl -u llama-27b` instead of trusting the reply: the answer came back fine and the local
server had served **zero** requests. Per-invocation local runs must set
`CUSTOM_BASE_URL=http://localhost:8081/v1`; anything that genuinely must not leave the box
should set `model.base_url` in config rather than rely on the flag.

⚠️ **Two further upstream gotchas recorded as known-bad.** (1) `provider: "llamacpp"` is **rejected**
even though `config.yaml`'s own template comment claims `ollama`/`vllm`/`llamacpp` alias to
`custom` — doc/code drift; use `custom`. (2) `hermes config set` **reserializes the config
from resolved values**, collapsing the shipped 1622-line / 85 KB annotated reference into a
158-line / 5 KB bare dump: values survive, all inline option documentation does not. The
pristine template is kept on-box at `~/.hermes/config.yaml.orig`.

Deliberately **not** enabled: the messaging **gateway** (would put an externally-reachable
message path in front of an agent with `--yolo`-capable shell access, and Praxis already
provides a reviewed Slack path), **Nous Portal** (second inference subscription, redundant
with OpenRouter), and Hermes's **own Whisper** (`stt.local.model: base` would load a second
STT model onto a 3090 already shared by `llama-27b` and `whisper-stt` — point it at the
existing `:8910`/`:8082` path instead).

## 2026-07-25

### harm.org migrated off this host to Cloudflare Pages
The site is now an Astro build with Sveltia CMS, hosted on Cloudflare Pages from
[`halbritt/harm-org`](https://github.com/halbritt/harm-org) — a private repo whose
`main` branch auto-deploys, so publishing in the CMS *is* the deploy. `proximal` no
longer serves it. What changed here: the `harm.org` / `www.harm.org` ingress rules were
removed from **both** cloudflared configs (parity rule below), and
`harm-enterprises-site.service` was stopped and **disabled**. Nothing was deleted —
content root, unit, and `serve.py` remain on disk, and
[`harm-enterprises/README.md`](config/harm-enterprises/README.md) carries the rollback.

⚠️ **DNS gotcha worth remembering:** `*.harm.org` used to CNAME to the apex, and
`plane.harm.org` has **no explicit DNS record** — it resolved purely through that
wildcard. Pointing `harm.org` at Pages would therefore have dragged Plane onto Pages
and broken it. The wildcard was repointed at the tunnel *first*, then the apex moved.
Leave `*.harm.org` on the tunnel.

Verified after cutover: `harm_org=200` / `www_harm_org=200` served by Pages (Astro
generator tag present, the old origin's `X-Robots-Tag: noindex` gone);
`plane_public=200`, `plane_unauth=401`, `tokens`/`dram`/`tailscale` all `200`; zero
listeners on `127.0.0.1:18888`. Also on the account: Worker `harm-org-cms-auth` on
`auth.harm.org` (GitHub OAuth proxy for the CMS) and Pages project `harm-org`.
Cloudflare API token + account id live in `~/.config/cloudflare/harm-org.env` (0600).

### cloudflared: stale user-scope config resynced, parity rule recorded
A `harm.org` hosting walkthrough surfaced a latent footgun: `~/.cloudflared/config.yml`
— left over from the original `cloudflared tunnel login` — still carried only the
`tokens` and `dram` rules from June, missing `harm.org`, `www.harm.org`,
`plane.harm.org`, and `tailscale.harm.org`. Live traffic was never at risk (the unit's
`ExecStart` passes `--config /etc/cloudflared/config.yml` explicitly), but an ad-hoc
`cloudflared tunnel run` as `halbritt` would have silently dropped the site and Plane to
the catch-all `404`. Resynced the user-scope ingress to match `/etc` verbatim — only
`credentials-file` differs, and must, since the `/etc` credential is `root:root 0400`
while a user-scope run needs the `halbritt`-readable copy. Vendored it as
[`cloudflared/config.user.yml`](config/cloudflared/config.user.yml) so the drift is now visible to
the repo, and added a parity `diff` to the subsystem's Verify block. No restart — the
running tunnel does not read this file, and was left untouched (up since 2026-07-24).
Verified: both configs `validate OK`, parity diff empty, `harm.org`/`www.harm.org`/
`plane` public `200`, `plane` unauth `401`.

## 2026-07-21

### striatum-next wake fleet: fragilities fixed, drop-ins consolidated
Three fixes, verified live (all 7 wake services now show `KillMode=process` + the
openrouter `EnvironmentFile`, zero `/tmp` ExecStarts):
1. **hippo `/tmp` binary** — one drive fired from `~/git/striatum-next/bin/striatum`
   self-projected the current-generation unit with the durable path (ExecStart is
   self-referential: `wakeCommand` → `os.Executable()`, so unit-file edits are futile —
   the running binary's path is what persists); stale legacy short pair removed,
   scratchpad binary preserved as `~/.local/bin/striatum.bak-hippo-scratchpad-jul12`.
2. **Dead drop-ins** — the `striatum-wake-<repoid8>.service.d/` dirs never applied to
   long-named units (mid-token truncation ≠ dash-boundary prefix), so 4/7 graphs ran
   without KillMode/env. Replaced with one shared truncated-prefix
   `striatum-wake-.service.d/` covering the whole fleet; per-repoid8 dirs and 4 orphaned
   `timer.d` dirs deleted. `systemd-user/README.md` corrected.
3. Still open (recorded): 019f22ef/019f274c exec `~/.local/bin/striatum` vs the rest
   `~/git/striatum-next/bin/striatum` — two durable build channels, converge later.

### New subsystem: `striatum-next/` — wake-fleet unit specs captured
Vendored the live user-scope specs verbatim (33 files): 7 `striatum-wake-*` liveness-floor
service+timer pairs (striatum-next, praxis, engram, fleet-knowledge, vitae, gpu-fleet,
hippo) with their `KillMode`/openrouter drop-ins, plus `striatum-warmtier-autoingest` and
its corpus-bridge drop-in. Prompted by today's incident — nothing recorded that these
belong to a live system distinct from the retired striatumd. Capture surfaced real
fragilities (recorded in [`striatum-next/README.md`](config/striatum-next/README.md)): the hippo
wake unit execs a binary from a **Claude session scratchpad in /tmp** (dies on reboot),
two units lack the `KillMode=process` override, mixed build channels across the fleet.

### Striatum retired — daemon and all support units shut down
On the Principal's instruction, stopped + disabled `striatumd.service` and its system-scope
support timers: `striatum-lane-cred-resync.timer`, `striatum-worktree-gc.timer`,
`pg-repack-bloated.timer`. Port `:39201` closed, zero `striatumd_rw` backends.
**Correction (same day):** the user-scope `striatum-wake-*.timer` (×7) and
`striatum-warmtier-autoingest.timer` were swept up by the `striatum*` name match but belong
to **striatum-next** (separate, live) — restored enabled+active within the hour; each repo's
liveness floor fires at most one interval late.
Removed the `striatumd` Prometheus scrape job and the two striatum rule files from
`observability/prometheus/` (repo + `/etc/prometheus`, promtool-validated, reloaded — 7/7
remaining targets up) so the dead target can't page. **Not** destroyed: unit files, binary,
secrets, the 29 GB `striatum_daemon` DB, and the still-running `token-dashboard*` services.
Full retirement record + DB-reclaim path: [`striatum/README.md`](config/striatum/README.md).

### Linked observability surfaces on the tailnet index
Verified the [`observability`](config/observability/) recording still matches live (all 8 Prometheus
targets `up` — gpu×2/gpu-fleet/node/postgresql/prometheus/striatumd/llama — 0 rule errors,
`pg_up 1`) and added **Grafana / Prometheus / Alertmanager** cards to the tailnet landing page
`tailscale.harm.org` (`~/git/tailscale-index/site/index.html`). These three bind the tailnet IP
directly (not `tailscale serve`), so their links are plain `http://proximal.tail0ecc2e.ts.net:{3003,9091,9093}/`.
The index dir is not a git repo, so the added cards are recorded as
`observability/tailscale-index-card.patch` (mirroring the caplab-dashboard convention) and
documented in the observability README's new "Tailnet index" section.

### wigolo synthesis switched to GLM 5.2 (OpenRouter)
Benchmarked research-synthesis quality across models and rewired `wigolo` from
the local 35B MoE to **GLM 5.2** (`z-ai/glm-5.2`) via OpenRouter, using the OpenAI-compatible
path (`WIGOLO_LLM_PROVIDER=openai` + `OPENAI_BASE_URL=https://openrouter.ai/api/v1`; key =
`OPENROUTER_API_KEY` from `~/.config/striatum/openrouter.env`). Root-cause finding: wigolo
caps synthesis at `reportChars/3` tokens with no headroom for model "thinking", so every
reasoning model is starved — the local 35B collapses to wigolo's heuristic template on large
source sets, and Gemini 3.x flash leaks its thinking scratchpad into the report (Gemini 2.5
is also gated for our key). GLM 5.2 wins because OpenRouter returns reasoning in a separate
field, so wigolo only ever sees clean final content: full, well-cited reports at
`depth:"comprehensive"`, terse-but-correct at `standard`, ~1–2¢/call. The 35B stays the
box's default `:8081` model (chosen for throughput); this change affects wigolo only. Qwen
27B (peecee) benchmark still pending. Key currently rides the MCP env block (plaintext in
user-local `~/.claude-harm/.claude.json`, uncommitted) — wigolo's encrypted keystore is
interactive-only. Also noted: `wigolo research` CLI can hang on process exit — wrap headless
calls in `timeout`.

## 2026-07-20

### Added wigolo web-research subsystem (Tavily replacement)
Adopted `wigolo` `0.2.1` — a keyless, local-first web-intelligence MCP
server (search/fetch/crawl/extract/research/agent) — as the box's web-research layer
for local agent work, replacing reliance on Tavily/generic hosted research services.
Cloned and security-audited before adoption (static review of the public repo, source
commit `180ac3d`): clean — no install-time code execution, no prompt injection in its
own instructions, no phone-home, single-registry deps, sound credential handling, real
SSRF guards. Full write-up gisted (linked from the subsystem README). Installed globally
(`~/.npm-global/bin/wigolo`, no postinstall); `wigolo warmup` pulled the chromium engine +
core search bootstrap into `~/.wigolo/`. Synthesis (`research`/`agent`) wired to the local
llama.cpp server (`:8081`, model `qwen3.6-35b-a3b`) via `WIGOLO_LLM_PROVIDER` — base URL
without `/v1` (wigolo appends it) — so the whole path is local + $0/query; smoke-tested
keyless search and local-LLM cited synthesis both green. Registered as a Claude Code MCP
server at user scope; canonical block for other clients in `wigolo/mcp-config.json`.
Guardrail recorded: stay on the default `core` backend — `WIGOLO_SEARCH=searxng` pulls an
unpinned tarball + `pip install` (the audit's only real supply-chain weakness).

## 2026-07-15

### Added WezTerm thumbwheel scrollback bindings
Mapped horizontal mouse-wheel events in the canonical WezTerm client profile to
three-line vertical scrollback movement. This makes a mouse side wheel useful in
terminal panes while preserving the normal vertical-wheel bindings. Raised the
scrollbar thumb's contrast and minimum height so the enabled scrollbar is visible
against the default dark terminal background. Restored Claude Code's classic TUI
renderer on the host so interactive Claude output populates WezTerm's native
scrollback instead of an alternate screen buffer with application-owned history.

### Added pinned WezTerm SSH-mux desired state
Added [`wezterm/`](config/wezterm/) for the headless WezTerm multiplexer used to carry
persistent native tabs between macOS and Windows clients. Pinned the host's
user-local Ubuntu 24.04 x86_64 install to
`20260715-174104-3658b656`, recorded the mutable nightly asset's SHA-256, added
an idempotent no-root installer, and captured both the server config and matching
cross-platform client profile. Automatic client updates are disabled so a client
cannot silently outrun the server's mux protocol.

The live Mac/client and `proximal` server were installed at the same version.
Verification terminated and relaunched the Mac GUI while the remote mux PID and
PTY remained unchanged, then reimported the pane successfully. This establishes
session persistence across GUI loss; the original external-display wake rendering
incident still needs repeated sleep/wake observation in WezTerm before it can be
called resolved.

### Added the standalone CAPLAB P4 host desired state

Added [`caplab-runtime/`](config/caplab-runtime/) for the bounded, model-free CAPLAB
P4 synthetic round trip: a fail-closed host CLI, non-secret runtime config,
standalone-source pin, and a one-shot systemd expiry backstop. The tool keeps
PostgreSQL peer roles disabled until three campaign-scoped Garage credentials
are contained in role-owned files, records an irreversible pre-write boundary,
captures fixed store inventories around the idempotency conflict, and permits
bootstrap removal only after independent zero-state checks. The runtime is
pinned to reviewed standalone commit
`405efb136b221d1270578417c64b3f7878383f32`; regular-file blobs are read from
that Git tree into a hash-named virtual environment and verified against a
commit-bound host manifest.

The initial desired-state commit made no live change. The later authorized P4
execution installed the surface, completed one synthetic register, replay,
conflict refusal, retrieval, reconciliation, and cleanup-plan round trip, then
disabled all campaign access. It intentionally preserves the synthetic object,
independent copy, append-only metadata, cleanup plan, and lifecycle evidence;
it does not claim recovery fitness, purge correctness, or CAPLAB acceptance.

## 2026-07-07

### Captured the striatum garden token-refresh units
Vendored the systemd user units behind striatum-next's Vertex Model Garden
backends into [`striatum/`](config/striatum/): `striatum-garden-cred-refresh.{service,timer}`
(30-min rewrite of `~/.config/striatum/garden.env` with a short-lived Vertex
OAuth token, minted by impersonating the `striatum-garden` service account — no
key files) and the `garden-env.conf` drop-in installed on every
`striatum-wake-*.service` so autonomous drives see the credential. The refresh
script and the cloud-side rationale live in the new
[halbritt/gcp](https://github.com/halbritt/gcp) repo (the GCP-account
provenance repo, registered as a striatum-next fleet subject the same day).
Secrets file itself (`garden.env`) is never vendored.

### Added a shared Plane agent guide
Added [`PLANE_AGENT_GUIDE.md`](PLANE_AGENT_GUIDE.md) as an instance-neutral guide
for agents working with Plane from this host. It summarizes Plane's workspace,
project, work item, state, label, cycle, module, view, page, intake, MCP, and REST
model; records the local/private `plane` versus public-intended `plane-harm`
boundary; and documents safe import, verification, and destructive-operation
rules. Linked the guide from both Plane subsystem READMEs. The guide cites
official Plane docs and records only pointer paths and non-secret endpoint shapes.

## 2026-07-04

### Applied host package updates
Ran host software maintenance on Ubuntu 24.04.4: refreshed apt metadata, applied
the available non-held apt upgrades, reloaded systemd after package unit-file
changes, and refreshed snaps. Apt upgraded `iproute2`, `docker-compose-plugin`,
`gh`, `google-cloud-cli`, and `google-cloud-cli-anthoscli`; snap refreshed
`mesa-2404` to `25.0.7-snap211`.

Left the standing Kubernetes/PostgreSQL apt holds in place, and did not override
Ubuntu's phased `fwupd` rollout. `apt-get check` passed, all snaps reported up to
date, `striatumd`, `llama-27b`, Docker, and PostgreSQL were active, and
`localhost:8081/health` returned `{"status":"ok"}`. `nvidia-smi` remained healthy
on the RTX 3090 with driver `610.43.02`. The host still has a reboot-required
flag for `linux-image-6.8.0-134-generic` and `linux-base`, which was already
present before this maintenance run.

## 2026-07-02

### Reconciled local `halbritt/*` checkout `AGENTS.md` Plane routing
Swept local GitHub-origin checkouts under `/home/halbritt/git` whose `origin`
points at `github.com/halbritt/*` and reconciled their `AGENTS.md` files to the
local/private Plane workspace. Created missing minimal `AGENTS.md` files where a
local checkout had none, refreshed older marked Plane tracking blocks, and fixed
active Striatum/Genome-Core agent instructions that still named GitHub Issues as
the tracker. This was a local checkout reconciliation only; several repositories
were intentionally left unsynced or uncommitted because they already had unrelated
behind/ahead or dirty state.

Verification:

- every matching local checkout has an `AGENTS.md` with `Issue tracker: Plane`
- no matching local `AGENTS.md` still contains active `GitHub is the issue
  tracker`, `open GitHub issues`, or `file or update a GitHub issue` guidance
- `git diff --check -- AGENTS.md` passes for every matching local checkout

## 2026-06-30

### Captured the `harm.org` static site origin
Added a `harm-enterprises/` subsystem for the static site served at
`https://harm.org` and `https://www.harm.org`. Captured the root-owned systemd
unit, the loopback-only Python static server, install paths, Cloudflare ingress
relationship, and the Tailscale Serve mirror at
`https://proximal.tail0ecc2e.ts.net:8890/`. The origin remains
`127.0.0.1:18888`; Cloudflare routing stays in `cloudflared/`, and site content
continues to live under `/home/halbritt/sites/harm-enterprises/public`.

### Reconciled local Ollama residency with the primary MoE server
Confirmed proximal's system Ollama service is still needed as the local
`nomic-embed-text:latest` embedding endpoint for Hippo / striatum-warmtier ingest
on `127.0.0.1:11434`; it is not the primary chat/agent model path. Unloaded the
stale `qwen3:14b` Ollama runner that had been pulled in by sentiment work, then
warmed and verified `nomic-embed-text:latest` with a 768-dimension `/api/embed`
probe. Verified the intended coexistence state after cleanup:

- `llama-server` on `:8081` serves `qwen3.6-35b-a3b` at 262144 context, reported
  by `/v1/models` as 34,660,610,688 parameters, using ~20,190 MiB VRAM.
- Ollama `/api/ps` reports only `nomic-embed-text:latest` resident; `nvidia-smi`
  shows the Ollama process using ~490 MiB VRAM.
- `whisper-server` remains resident at ~1,004 MiB VRAM.
- `memory-price-tracker-ingest.service` is running with the peecee sentiment
  drop-in (`OLLAMA_HOST=http://peecee:11434`, `OLLAMA_MODEL=qwen3.6:27b`), so
  future sentiment ingest should not reload proximal `qwen3:14b`.

## 2026-06-29

### Upgraded system packages and installed sqlite3 CLI
Ran system package updates (`apt-get update` and `apt-get upgrade`) and installed
the `sqlite3` CLI tool on the host. Verified `sqlite3 --version` outputs 3.45.1.

### Wired local MCP/Praxis access for `plane.harm.org`
Documented the `plane.harm.org` local-agent access pattern: keep the public URL
as `https://plane.harm.org`, but send local MCP and Praxis runtime API calls to
`http://127.0.0.1:8190` through `PLANE_INTERNAL_BASE_URL` /
`PRAXIS_PLANE_INTERNAL_BASE_URL`. Created the `Praxis` project (`PRAXIS`) in the
`harm` workspace and recorded its non-secret project id
`978fcda1-c9c1-4437-b83a-5c3d6de0178e`. Token values remain only in mode-`0600`
files under `~/.config/plane/`.

### Enabled public Cloudflare Tunnel ingress for `plane.harm.org`
Added a `cloudflared/` subsystem for the existing `token-dashboard` Cloudflare
Tunnel and routed `plane.harm.org` to the second Plane instance on
`http://localhost:8190`. The Plane container proxy remains loopback-only on
`proximal`; public TLS and DNS terminate at Cloudflare Tunnel. Verified public
Plane API checks over `https://plane.harm.org`. Tunnel credentials remain only in
`/etc/cloudflared`, not in git.

### Added public-intended Plane stack for `plane.harm.org`
Added a separate `plane-public/` subsystem for a second Plane CE `v1.3.1`
instance intended for `plane.harm.org`, without reusing the local/private
`plane/` pilot's state. The new stack uses system PostgreSQL 17, host Redis, and
Garage S3 instead of bundled Compose Postgres/Redis/MinIO, while retaining bundled
RabbitMQ. Installed host `redis-server`; PostgreSQL, Redis, and Garage remain
loopback-only, and containers reach them through per-service Docker-bridge
`socat` units bound on `172.17.0.1`. Verified the local proxy/API checks on
`127.0.0.1:8190`. Secrets stay in the generated `plane.env` on the box, not in
git.

### Marked GitHub Issues deprecated in repo `AGENTS.md`
Updated the marked Plane tracking block so repo agents keep the GitHub repository
link but treat GitHub Issues as deprecated. New issue tracking, claims, reviews,
and issue-state changes should go through Plane work items. Reran the scaffold
against the 31 current `halbritt/*` repos with Plane projects: 30 remote
`AGENTS.md` files updated and `proximal` updated locally for this commit.
Verification fetched the 30 remote files through the GitHub API and confirmed
`GitHub Issues: deprecated` in each. Evidence:
`/tmp/plane-agents-github-issues-deprecated-rollout-2026-06-29.json` and
`/tmp/plane-agents-github-issues-deprecated-verify-2026-06-29.tsv`.

### Marked Plane as the issue tracker in repo `AGENTS.md`
Updated the marked Plane tracking block so every repo-backed Plane project says
plainly that its issue tracker is Plane in the local/private `Proximal` workspace.
Reran the scaffold against the 31 current `halbritt/*` repos with Plane projects:
29 remote `AGENTS.md` files updated, `memory-price-tracker` got a new `AGENTS.md`,
and `proximal` was updated locally for this commit. Verification fetched the 30
remote `AGENTS.md` files back through the GitHub API and confirmed the
`Issue tracker: Plane` line in each. Evidence:
`/tmp/plane-agents-issue-tracker-line-rollout-2026-06-29.json` and
`/tmp/plane-agents-issue-tracker-line-verify-2026-06-29.tsv`.

### Migrated open Striatum GitHub issues into Plane
Imported the 24 open `halbritt/striatum` GitHub issues into the local/private Plane
`Striatum` project (`STRIATUM`) as work items with stable `external_source=github`
and `external_id=halbritt/striatum#<number>` values. Mirrored the seven GitHub labels
currently present on open issues (`bug`, `enhancement`, `needs-triage`,
`ready-for-agent`, `ready-for-human`, `rfc-0091`, `security`) and preserved issue
bodies plus the 31 open-issue comments as description snapshots. GitHub was not
mutated or closed.

State mapping for the import: `ready-for-agent` -> `Ready`, `ready-for-human` ->
`Blocked` plus `authority-required`, everything else -> `Backlog`. Live result:
5 `Ready`, 6 `Blocked`, 13 `Backlog`. The idempotence check re-ran the importer and
reported 24 unchanged items. Evidence:
`/tmp/plane-striatum-gh-issue-migration-2026-06-29.json`,
`/tmp/plane-striatum-gh-issue-migration-idempotence-2026-06-29.json`, and
`/tmp/plane-striatum-work-items-after-migration-2026-06-29.json`.

## 2026-06-28

### Scaffolded Plane tracking for `halbritt/*` repos
Bulk scaffolded the local/private Plane workspace for all 66 GitHub repositories under
`halbritt/*`: one Plane project per repo, common agent workflow states/labels, and a
marked Plane tracking block in repo `AGENTS.md` where the repo had a default branch.
`proximal` and `praxis` were handled through local checkouts; `memory-price-tracker`
and `saltitall` had no default branch for remote `AGENTS.md` writes at rollout time.

Created the separate `Praxis Plane Connector Lab` project (`PXLAB`) for local Praxis
Plane connector development and wrote a dedicated token to the uncommitted pointer
`/home/halbritt/.config/plane/repos/praxis-pxlab.env` (`0600`). The token value was not
printed or committed. Praxis `AGENTS.md` now points at that file. Raised the local
Plane pilot's `API_KEY_RATE_LIMIT` to `600/minute` because the default `60/minute`
rate limit throttled the bulk local scaffold; this is local/private automation
posture, not public-service posture.

After owner review, deleted 35 stale/fork GitHub remotes from `halbritt/*` and deleted
their matching Plane projects by `external_id`; `export-chatgpt` was explicitly kept.
Plane now has 32 projects: the 31 remaining GitHub repositories plus `PXLAB`. Deletion
evidence is in `/tmp/halbritt-delete-results-2026-06-28T21-43-24Z.tsv` and
`/tmp/plane-project-delete-results-2026-06-28T22-15-37Z.tsv`; both contain only names,
project IDs, status, and HTTP result codes.

### Captured the local/private Plane CE pilot (`plane/`)
New subsystem for the local Plane Community Edition pilot on `proximal`, intended for
Striatum/meta-operator issue-tracker experiments and explicitly separate from any future
public `plane.harm.org` deployment. Live state verified before capture: Plane CE `v1.3.1`
running from `/home/halbritt/services/plane-selfhost`, proxy ports bound only to
`127.0.0.1:8090` and `127.0.0.1:8091`, Tailscale Serve `:10000` proxying to the loopback
HTTP port, and bundled Compose Postgres/Valkey/RabbitMQ/MinIO in use.

Captured only non-secret desired state: public URL/port values, the loopback proxy patch,
the stdio MCP wrapper, verification commands, and stop conditions. The real Plane env file
and MCP API token stay outside git (`plane.env` and
`~/.config/plane/proximal-mcp.env`, respectively). Added `plane-selfhost.service` as the
host lifecycle wrapper so the pilot is managed by systemd like other long-running local
infra while still running the official generated Docker Compose stack.

## 2026-06-24

### Captured the striatum worktree-GC timer (`striatum/`)
New root oneshot + 6h timer (`striatum-worktree-gc.{sh,service,timer}`) that periodically
reclaims terminal-run git worktrees and keeps `git gc` working on the `~/git/striatum`
checkout. Lanes run as `striatum-lane` and leave lane-owned files in each worktree and its
reflog; the operator-side daemon/`git` (both `halbritt`) then can't remove them, so worktrees
accumulated to 240 and `git gc --auto` was silently failing on `HEAD.lock` permission errors.
The timer runs the daemon-blessed `striatum worktree gc` (over the socket, refreshing the CLI
capability-token cache from the live runtime token so it survives boot-epoch rotation), then —
**only when zero runs are active** — `chown`s the worktree trees back to the operator and
re-sweeps, then `git gc --auto`. First run: 240 → 74 worktrees, clean `git gc`. Operational
backstop for [striatum#612](https://github.com/halbritt/striatum/issues/612) (retire when the
daemon-side ACL/staging fix lands). Canonical copies + file→install-path mapping in
[`striatum/README.md`](config/striatum/README.md).

## 2026-06-23

### Captured the intero sense-organ surfacing timers (`intero/`)
New subsystem dir for the two `--user` systemd timers that run the `showerthoughts`
coordination/intero blind-spot ledger: `intero-ledger.{service,timer}` (daily, 09:00 —
the existing surface) and `intero-drift.{service,timer}` (weekly, Mon 09:15 — new this
day, reads each repo's `.intero.json` `history` ring for actual-vs-declared cadence).
Both `Type=oneshot`, `Persistent=true`, output to the journal + a digest under
`~/.local/state/intero/`. Canonical copies + file→install-path mapping in
[`intero/README.md`](config/intero/README.md). Stateless, zero-GPU, no daemon; not a cloud
routine. Capturing them keeps the sense organ's own liveness auditable and
reimage-survivable.

## 2026-06-21

### Authored alerting rules for node / gpu / postgres / infra
Phase 2 of the alerting work (Phase 1 was the routing path, 2026-06-20). The exporters had
dashboards but no alerts; now they do — 18 proximal-authored rules under
`observability/prometheus/rules/{node,gpu,postgres,infra}-alerting.rules.yml`, routing to Slack
`#proximal-alerts` through the same Alertmanager pipe.
- **node** (7): filesystem low (<15%) / critical (<5%) space, low inodes, read-only fs, memory
  <10%, OOM kills, load >2.5×cores. Pseudo-filesystems excluded; read-only mounts excluded from
  the space alerts; load normalized by core count via `group_left`.
- **gpu** (3): high (>84°C) / critical (>90°C) temp, HW thermal throttling — fires per-GPU
  (proximal 3090 + peecee 3090 Ti). **No VRAM alert on purpose**: the local LLM pins ~22.8 GiB, so
  a VRAM-full rule would fire permanently; temperature + the driver thermal-slowdown flag are the
  honest hardware-risk signals.
- **postgres** (7): pg down, connections >80/90% of max_connections, deadlocks, long-running txn
  (>10m), XID wraparound warn/crit. Caught two metric quirks: wraparound is **XID age** not
  seconds (thresholds vs the 2³¹ limit), and the long-txn "oldest" series is a Unix **timestamp**
  so age = `time() - it`, guarded by `count>0` to avoid a stale-timestamp false fire.
- **infra** (1): `TargetDown` for any `up==0` (10m) across all jobs.
- **Verified**, not just installed: all 32 rule groups evaluate `health=ok`, nothing false-fires
  (thresholds sit clear of live readings), and every label-matching expr (`group_left`/`and`/
  `scalar`) was checked to return non-empty so no rule can silently never-fire. Both severity tiers
  already proven live end-to-end — `DoctorRed` (page) and `LivenessMarginCollapse` (warning) are
  routing to `#proximal-alerts` right now via the identical path.

## 2026-06-20

### Stood up Alertmanager → Slack alert routing
Closed the gap where alerting rules evaluated but went nowhere (`alerting.alertmanagers: []`).
Routing decided with the operator: every alert → one Slack channel `#proximal-alerts` via a
**dedicated** Slack app `proximal-alerts` (workspace gearheads), isolated from the praxis app.
- **Alertmanager** installed from apt (`prometheus-alertmanager 0.26.0`), same house pattern as
  the rest: ARGS in `/etc/default/prometheus-alertmanager` bind the tailnet IP
  `100.85.100.81:9093` (HA cluster listener disabled — single node, nothing on `:9094`), a
  `10-tailnet-bind.conf` drop-in orders it `After=tailscaled` + `network-online.target` with
  `Restart=on-failure`. Config `observability/alertmanager/alertmanager.yml` → `/etc/prometheus/`.
- **Routing:** one receiver, channel `#proximal-alerts`. The two striatumd severity tiers share
  the channel but differ in urgency — `page` (NecrosisRate/DoctorRed/SupervisorOriginFlood) waits
  10s and re-alerts hourly; `warning` batches 30s and re-alerts every 4h. An inhibit rule
  suppresses a `warning` when a `page` for the same alertname+instance is already firing.
- **Prometheus** wired: `alerting.alertmanagers` → `100.85.100.81:9093`; verified at
  `:9091/api/v1/alertmanagers` (active). Live `LivenessMarginCollapse` + `WedgeAgeTail` now reach
  AM (`:9093/api/v2/alerts`); AM attempts Slack delivery — proven end-to-end.
- **Secret:** the Slack incoming-webhook URL is the one credential — never in git. AM reads it from
  `/etc/alertmanager/slack_webhook_url` (0640 root:prometheus) via `slack_configs.api_url_file`;
  repo has `slack_webhook_url.template` + the app manifest (`proximal-alerts.slack-manifest.json`).
- **Live + verified.** Created the `proximal-alerts` app (`app_id A0BBJQQPGQ7`, workspace gearheads)
  via `apps.manifest.create` (`--data-urlencode manifest@…`), added an Incoming Webhook to
  `#proximal-alerts`, stored the URL in the file above. End-to-end verified 2026-06-20: a synthetic
  page alert plus the two live striatumd alerts delivered to the channel
  (`alertmanager_notifications_total{slack}` rising, `failed_total` flat), and both a silence
  (active → suppressed → expired → active) and a resolve round-trip succeeded.

### Wired the `striatumd` RFC 0137 exporter into Prometheus + Grafana
The local workflow daemon's lifecycle/liveness exporter (15 families, RFC 0137) is now scraped,
ruled, and dashboarded. Cross-subsystem (`observability/` + `striatum/`).
- **Pinned the scrape target.** `/metrics` rides the daemon's MCP/HTTP listener, which binds a
  **random port per boot** — no stable target. Fixed with
  `Environment=STRIATUM_DAEMON_MCP_HTTP_ADDR=127.0.0.1:9464` in `striatum/striatumd.service` (the
  default for the daemon's `-mcp-http-addr` flag). Loopback-only + tokenless (RFC 0137 §4):
  Prometheus runs on this host and scrapes `127.0.0.1:9464` directly, no TLS/bearer; **not**
  exposed to the tailnet.
- **Scrape job** `striatumd` → `127.0.0.1:9464` in `prometheus/prometheus.yml`; target `up`
  (now 5 targets: gpu×2/node/postgresql/prometheus/striatumd).
- **Rules** vendored verbatim from the striatum repo (`go/pkg/metrics/rules/`) into
  `prometheus/rules/striatum-{recording,alerting}.rules.yml` and installed to
  `/etc/prometheus/rules/`: 5 recording + 9 alerting rules, all `health=ok` via `promtool`. They
  **evaluate but are not routed** — no Alertmanager on this box yet (`alertmanagers: []`); firing
  alerts show at `:9091/alerts`.
- **Dashboard** `grafana/dashboards/striatum-proximal.json` (uid `striatum-proximal`, folder
  "proximal"), generated by `build_striatum_dashboard.py`; 27 panels mapping 1:1 to the §3
  taxonomy (necrosis/apoptosis spine, wedge/liveness forewarning, #417 supervisor flood, leases,
  exporter health). Verified live through Grafana's datasource proxy.
- **Incident (recovered):** the port-pin restart re-exec'd the committee-drifted on-disk
  `striatumd` (`202c1cc5`, `LatestDaemonDBVersion = 40`), which crash-looped against the
  migration-42 DB (`schema version 42 is newer than supported 40`) — the prior "any migration-40
  build runs clean" claim was wrong; that only held for the still-resident 42-capable process.
  Rebuilt from a clean worktree off `origin/main` (ceiling 42) and installed just the daemon
  binary (never `make install`, #509). See `striatum/README.md` (#503 / binary-drift).

### Captured the `praxis/` subsystem
New top-level subsystem for **Praxis** (the local-first executive-function daemon at
`~/git/praxis`). Captures the host integration — two systemd **user** units and the
secret handling — not the codebase.
- **Units:** `praxisd.service` (the daemon; Type=notify, 30s watchdog, `Restart=always`,
  peer-auth `praxis` DB) and the new `praxis-slack.service` (Type=simple Socket Mode
  listener — an outbound WebSocket to Slack, *no public ingress*; `Restart=on-failure`
  because a missing token is a deliberate fail-closed exit 78). Both `enabled`, lingering.
- **Connector went live:** RFC 0020 two-way Slack dialog, verified end-to-end on the box
  — inbound (@mention, DM, **and plain private-channel message**) → `inbox` dock →
  `praxisd` drain → capture (`actor=[]`, `locality=cloud`, **0 attestations** → stays
  behind the said/inferred wall, I1/I3) → egress-gated (I4) ack posted back to
  `#praxis-chat`. Slack app `praxis` (`U0BC0EN59DF`, `A0BBS89SPGB`), team `gearheads`.
- **Slack scopes (via App Manifest API + config token):** added `channels:history` /
  `message.channels` then `groups:history` / `message.groups` — `#praxis-chat` is a
  *private* channel, so `groups:*` is the load-bearing pair (cost two reinstalls; a scope
  change forces an OAuth re-consent, event changes apply live). See `praxis/README.md`.
- **Secrets:** by name only. Values live in `~/.config/praxis/praxisd.env` (`0600`,
  user-owned, outside git), loaded via `EnvironmentFile=-`. Load-bearing cred is the
  `xapp-` app-level token (`connections:write` + Socket Mode toggled on). The Postgres
  DSN is peer-auth (no password) → config, not credential.

## 2026-06-19

### Added NVIDIA GPU exporter to the observability stack
GPU monitoring for the **RTX 3090** (shared by the `llama.cpp` server `:8081` and `whisper-stt`).
- **Exporter:** `utkuozdemir/nvidia_gpu_exporter` **v1.4.1**, installed from the upstream `.deb`
  (not in apt). Chosen over NVIDIA's official **DCGM exporter** because it shells out to
  `nvidia-smi` and works on consumer GeForce cards — DCGM targets datacenter GPUs (many fields
  unsupported on GeForce) and runs a heavier `nv-hostengine` daemon. Driver `610.43.02`.
- **Bind:** the `.deb` unit listens on all interfaces `:9835`; a `10-tailnet-bind.conf` drop-in
  clears its `ExecStart` and re-points it at `100.85.100.81:9835` (tailnet only, no host firewall),
  ordered `After=tailscaled` + `network-online.target`, `Restart=on-failure` — matching the other
  exporters. Runs as the unprivileged `nvidia_gpu_exporter` user (querying `nvidia-smi` needs no root).
- **Prometheus:** new `gpu` scrape job → `100.85.100.81:9835`, target `up`, 93 `nvidia_smi_*`
  series (VRAM, util, temp, power, fan, clocks). VRAM read ~22.8/25.8 GiB (the LLM, as expected).
- **Grafana:** vendored dashboard **ID 14574** (the exporter author's own), pinned to datasource
  `prometheus-proximal` + `job=gpu`, provisioned as "NVIDIA GPU — proximal" (folder proximal).
  Regenerate with `observability/grafana/dashboards/fetch_gpu_dashboard.py`.
- Exporter logs a few `level=ERROR … unexpected characters` lines for exotic `power_smoothing.*`
  `nvidia-smi` fields — best-effort parse warnings, harmless; metrics still serve.

### Captured the `ollama/` subsystem
New top-level subsystem documenting the **secondary** local inference service (primary is the
`llama.cpp` server). Ollama `0.9.5`, loopback `:11434`, models `qwen3:14b` + `nomic-embed-text`
(~8.9 GiB on disk). Captured the stock `ollama.service` + the tuning drop-in (q8_0 KV cache,
context 32768, flash-attention, `KEEP_ALIVE=-1`); exposure left loopback-only, unchanged.

### Reorganized into one-system-one-repo: `proximal-pg` → `proximal`
The repo became the per-host provenance for the **whole** system: PostgreSQL demoted to a
`postgres/` subsystem, observability promoted from `maintenance/observability/` to a top-level
`observability/` sibling, new whole-system `README.md` + `AGENTS.md`. GitHub repo renamed
(old name redirects). Full detail in [`postgres/CHANGELOG.md`](config/postgres/CHANGELOG.md).

## 2026-08-22

### Added `caplab-leaderboard` (`:18082`)
Tailnet-only static leaderboard for the CAPLAB advisory campaign:
`caplab-leaderboard.service` (user unit, loopback `:18082`, serving
`~/git/caplab/docs/leaderboard/`) fronted by Tailscale Serve HTTPS `:18082`.
See [`config/caplab-leaderboard/`](config/caplab-leaderboard/README.md).

- 2026-09-03: `striatum-exchange-gc.service` drop-in `striatum-exchange-gc.service.d-override.conf` sets the retention window to 6 h (was the unit's 72 h) per Principal instruction RQ-373383 §4.5, standing until STRNEX-73 lands; user-scope, `daemon-reload` applied.


## 2026-09-28 — patched harness maintenance

Installed OpenCode 1.18.33 with its local patches and a new Hermes CLI generation
with the four Cairn changes ported forward. Existing Hermes sessions/gateway are
preserved. Updated maintenance policy requires patch carry and broader periodic
inventory. See config/update-bot/VERIFICATION.md for evidence and remaining gateway
activation evidence. The gateway later transitioned through a verified idle native
drain; the interactive CLI remained alive. No reboot or inference restart occurred.


The bot now also has a fixed native Hermes gateway activation action, gated on a
fresh zero-work drain and verified source/launcher identity. 31 tests and a live
sandboxed permission/no-op probe pass; existing gateway and interactive CLI were
not restarted for this probe. See config/update-bot/VERIFICATION.md.
