# Operating the four Hermes specialists

This is the scheduled, local phase of the owner's 2026-12-14
`Dropbox/Agents/hermes-fleet/hermes-specialist-setup.md`, version 0.1.
[Host bindings and installation](../../hosts/proximal/config/hermes-agents/README.md)
and [common operator commands](README.md) apply to each role.

## Get a report or ask a specialist

Run these on proximal as the owner. The combined view shows today's saved
reports, retrieval commands and any unresolved monitor findings. The private
reports are drafts. A report can describe an incomplete or blocked project.

```sh
hermes-fleet report
hermes-fleet status
hermes-fleet result steward
hermes-fleet result research
hermes-fleet result shop
hermes-fleet result ops
hermes-fleet ask steward 'Which revision still needs hardware evidence?'
hermes-fleet ask shop 'Which clearances should I measure on the next visit?'
hermes-fleet jobs shop
hermes-fleet check research
```

Use the ID returned by ask with `hermes-fleet result ROLE ID`. The latest
result can be a direct conversation. The combined view links to the scheduled
checkpoint. Use `check ROLE` to refresh a source now. It skips inference on
unchanged evidence. A direct ask requests an answer even when nothing changed.
Use `--request-id` for caller correlation. The same identifier and input return
the original task. For a private prompt use `-` and stdin.

## Current assignments

All wall-clock times are America/Los_Angeles. Each routine has one scheduling
owner. Host prechecks run outside the gateways to avoid putting credentials,
general file access or unrestricted network tools into the model environment.
Each role has its own home, task ledger and image pin. Shared operating policy
and its charter are rendered into its read-only SOUL.md. Gateway working
directory is /opt/data. Hermes cron and API toolsets are empty. Do not install
a second copy of a host routine in Hermes cron.

| Role | Observation and output | Cadence |
|---|---|---|
| steward | Read the latest commit touching the NanoVNA-DipStick-Rust F V2 board, board notes and manifest. Hash the matching local artifact if present. Prepare an evidence request for the existing maintainer. | Every 15 minutes and a daily reconciliation from 08:00 |
| research | Compare the board's direct embassy-executor and embassy-time pins to its Cargo.lock, publication dates, latest stable releases and yank flags on crates.io. Store a weekly applicability check. | From 09:00 weekdays |
| shop | Read the numbered drawer key in the tool cabinet layout and the private operator record. Produce a visit packet and batch unresolved measurements. | From 08:00 and 17:00, or every 30 minutes with time_sensitive set. New notes are checked on the next tick. |
| ops | Read the independent monitor report. Assess a new or changed incident set and its eventual clearance. | Minute checks, with model work only on a changed incident set or first baseline |

The steward follows the repository as its source of evidence. It neither takes
over the campaign nor assigns an existing worker. No project acceptance, code
review, firmware write or hardware access follows from producing a report.
The named cache file alone cannot establish a commit-to-binary relationship.

The optional `specialists.board_run` in the host configuration is a reviewed
snapshot. Before replacing it, check the archived commit, binary and update
file readback, USB version, sweep metadata and all CSV points. Run
`sha256sum -c SHA256SUMS` and `sha256sum SHA256SUMS` in the retained run
under `~/nanovna/runs/` and compare with the archived copy. Record only the
summary, identity and digests. The steward gets no archive access. A matching
board commit and package select the snapshot. A changed cache file remains
unverified. Use `hermes-fleet check steward` and `hermes-fleet result steward ID`
to verify the saved report. The next unchanged check should record `quiet`.

Research makes two fixed HTTPS metadata requests. It cannot browse arbitrary
URLs or submit private evidence to a provider. An available release says
nothing about board compatibility.

## Shop records

Record an observation using an immutable, short, lowercase identifier. Replace
the example with what was actually observed.

```sh
hermes-fleet note shop --id visit-yyyymmdd-1 'Describe the observed measurement and its units'
hermes-fleet check shop
```

The operator owns `~/.local/share/hermes-agents/shop/shop-record.json`.
An optional object may contain a boolean `time_sensitive` and lists named
`observations`, `parts`, `orders` and `jobs`. Each entry needs an `id` and a
`source`. Keep the serialized record below 12,000 characters. To import
structured data, pause shop, edit the private file atomically and resume.
Use distinct fields for the exact SKU, intended asset, configuration, fitment
evidence, order, shipping, delivery, receipt, installation and test evidence.
No carrier event changes a physical fact. Only the owner supplies observations.
Unknowns stay unverified. The cabinet PDF has a known two-column layout.
Changed numbering or unreadable input must be reviewed before inferring a plan.
No email, carrier, procurement, calendar or vehicle access was added.

## Receipts and recovery

Below each specialist's private state directory, `records/runs/ID.json` links a
request, scope, evidence revision, timestamps, local provider policy, image,
gateway run, reported runtime, work and message state and any retained output.
Hermes sometimes returns empty runtime fields. The exact-model broker and
gpu-fleet lease log identify the local model that actually ran. Check
`journalctl --user -u hermes-inference@ROLE` for the corresponding time.
The ledger is separate from Hermes databases. No model parses live credentials.

- `records/checkpoint.json` points to the retained scheduled report and hash.
  The processed cursor advances only after a nonempty matching result is saved.
  Work outcome `draft_retained` never means acceptance, installation or verified
  recovery. Earlier reports are history. Prefer the latest checkpoint.
- `records/observation.json` and `records/history.jsonl` record quiet,
  admitted and failed observations. An unavailable source leaves the cursor
  intact. Read-only source retries back off to hourly. The research weekly
  review is in `records/review.json`.
- One settled failed scheduled analysis can retry once with a correlated
  suffix after the cooldown, or immediately via an operator check. Inspect
  `records/failed.json` before remediation. Cancelled, interrupted and unknown
  attempts never qualify for that retry. For uncertainty use the
  [reviewed resolution procedure](README.md#task-ownership-and-failure-handling).
  Ask directly with a fresh ID after reviewing a blocked result.
- The scheduler admits at most two concurrent specialist background tasks.
  Each home allows one task. The broker serializes local generations. The
  specialist run budget is 600 seconds and four turns. The existing host
  stop threshold is 15 minutes, checked by the timer. Hosted budget is zero.

## Independent delivery

`hermes-watch.timer` checks the six enrolled units and brokers, scheduler,
ticks, last execution, missing brief, specialist observations and checkpoint
hashes once a minute. It reads application receipts only. Disabled instances
with a known home are parked. Status and stable incident files under
`~/.local/share/hermes-agents/watch/` and the user journal remain available
even when every gateway is down. Check these directly if the CLI is unavailable.

```sh
cat ~/.local/share/hermes-agents/watch/status.json
journalctl --user -u hermes-watch.service -n 20
systemctl --user list-timers hermes-watch.timer hermes-tasks.timer
python3 ~/.local/lib/hermes-agents/watch.py --canary
```

The canary creates a temporary ledger with a missing result, checks twice,
restores the result and writes a single open/restore pair under watch-canary.
At or after 17:00 the monitor saves one local summary for the day if there
are reports or unresolved incidents. No external notifications are sent.
The normal user systemd restart policy owns process recovery. Ops has no
privilege to restart arbitrary services. Check fresh outputs before concluding
that a workflow has recovered. There is no off-host reporter for host failure.

## Remaining bindings

The existing Frank tunnel is a shared ChatGPT connector. It supplies neither
four independent consumers nor a scoped claim owner for these Runs API
sessions. The legacy gateway's Cairn integration and inbox remain private
to that gateway. No identity, owner token, lease, campaign or connector
was copied. A later event integration needs explicit role identities and
campaign scope, one authenticated claim owner, renewal through completion,
recovery of uncertain sends and verification of actual delivery to Frank.
Until then use the CLI and local incident files. Do not infer permission
for purchases, external messaging, deployments or worker dispatch.
