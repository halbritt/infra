# Persistent Hermes agents

The [design](../../docs/adr/0002-persistent-hermes-agents.md) has a working
deployment on [proximal](../../hosts/proximal/config/hermes-agents/README.md).
Each mission uses one gateway, one private Docker volume, a distinct numeric UID
and a host-side task ledger. The owner runs the CLI on the placement host,
locally or over SSH. No inbound TCP port or shared gateway is required.

The four [specialists](SPECIALISTS.md) add engineering status, dependency
research, shop packets and independent operations checks. Start with
`hermes-fleet report` for the private daily view.

## Use the fleet

```sh
hermes-fleet status
hermes-fleet result chief
hermes-fleet report
hermes-fleet jobs infra
hermes-fleet check infra
hermes-fleet ask infra "How did the last backup go?" --session backups
hermes-fleet result infra
hermes-fleet ask infra "What should I check next?" --session backups
hermes-fleet jobs chief
hermes-fleet result chief brief-2026-12-14
```

An ask returns a task ID immediately. Pass that ID to `result AGENT ID` to
follow a particular task. With no ID, result shows the latest task. Polling
also reconciles completion. Without a session name each request gets a new
conversation. Use `ask AGENT -` to read private text from stdin. Model output
is untrusted and intended for review. CLI output is private to the operator.

- **chief** reads up to seven visible active Praxis items through the
  authenticated owner endpoint. Only label, next action and current focus
  cross into the gateway. It prepares one private brief at 08:00 Pacific,
  with same-day catch-up before noon. No calendar, mailbox or sending access.
- **infra** operates proximal. Every five minutes the host checks services, backup
  freshness, mounts, disk space and HTTP endpoints, and it subscribes to the
  active Prometheus alerts from Alertmanager with their annotations. A changed
  alert set is reviewed on the next minute tick instead of waiting for the scan.
  Changes and the first check each Pacific day trigger a review. The agent
  can select a routine repair from the [host runbooks](../../hosts/proximal/config/hermes-agents/README.md#infra-operator).
  The host verifies it and keeps a private record. Other findings appear
  under Needs attention in the report. The separate **ops** role watches
  the fleet itself.
- **local-assistant** gets only operator input and its own history.
  `--fixture` bypasses live connectors for an ask. Use a fresh session to
  avoid loading earlier live inputs.

## Follow an operations review

`hermes-fleet check infra` checks now and can initiate a repair. The first
call may return an `operate-…` ID. The host timer collects the decision and
executes eligible work on the next available tick. Another check can settle it
sooner. Use `hermes-fleet result infra ID` to inspect the decision and the
separate host receipt. A completed model run alone does not establish recovery.
Interactive questions, fixtures and result inspection never execute repairs.
Use a fresh chat session after switching from the observer mission.

The local record in `~/.local/share/hermes-agents/infra/records/` contains
the latest observation, the checkpoint and per-review evidence in `runs/`.
`history/` preserves individual actions, including the exact evidence offered,
a timestamp and the verified outcome or escalation. `actions/` holds a restart
guard per target. `hermes-fleet report` links the most recent action even
after a subsequent review. The host changelog records configuration changes.
These records travel with encrypted operator snapshots.

## Add a mission

For an on-demand experiment, write a plain text mission and run the following
on the target host. The instructions are stored in a private local draft and
shown in plan output. Keep credentials out.

```sh
hermes-fleet create editor --from local-assistant --instructions ~/editor.md --host proximal --route local-only
hermes-fleet plan editor
hermes-fleet start editor
hermes-fleet ask editor 'Edit this sentence for clarity.'
hermes-fleet pause editor
hermes-fleet resume editor
```

Create only stages a disabled draft. Start provisions its home and enables
boot persistence. To promote, put the contents of the draft under its unique
name in the host's `agents.json` with the same UID. Review instructions for
private information. Move the local `draft.json` out of the agent directory
and install the host record. The CLI rejects duplicate names and UIDs.
Never reuse a retired identity for a different mission.

## Model and release policy

Mission text and route policy live here. The placement host supplies the exact
node and endpoint per approved model. To add another local model, first verify
a routable gpu-fleet record on that host with at least 65,536 tokens of context.
Add it to the host model map and give it a new route file with the same data
scope as its mission. Update only the chosen agent's route reference. Install
and review `hermes-fleet plan AGENT`. Pause before applying with `start`.
For a preview, use `hermes-fleet model infra local-ops --next-task --dry-run`.
An actual model command requires a matching installed route. It never edits
configuration on the fly. An existing session cannot cross a route or mission
change. Start a fresh session after such a change.

Only local inference is implemented. The disabled `ops-hosted` record shows
a zero budget. No hosted key, paid fallback, subscription handoff, remote
worker or Slack bot is installed. Only the infra host runner performs repairs. Future subscription-backed
models must use their subscriptions and stop on authentication or quota
failure. Do not route a covered model through OpenRouter.

The networkless container runs the Hermes Runs API on its own loopback.
A generated per-home key stays in the volume. A Docker exec client submits
fixed payloads through stdin. The only model connection is a loopback shim
to that mission's Unix socket. A separate host broker reconstructs text-only
requests and strips caller extensions, URLs and tools. It serializes local
generations, invokes gpu-fleet-run with an exact model and checks the returned
node, endpoint and model in the leased child. The runner renews and releases
the lease. Disconnect, lease loss, time limit or absent capacity stops the
request. No direct endpoint fallback. Limits are 256 KiB input, 2,048 output
tokens per call, four turns, one active task per mission and a 15-minute stop
threshold checked every minute. Queue wait and runner timeout are each 150s.
An external fleet consumer can still occupy the slot.

## Task ownership and failure handling

The CLI records intent in a private per-agent SQLite database before POSTing
to the gateway. `--request-id` deduplicates across restarts and beyond the
gateway's own retention. Changed input under one key is rejected. A host timer
polls admitted runs, writes private results and checks scheduled triggers.
One scheduler owns these inputs. Do not duplicate them in Hermes cron.
The host scheduler lets us fetch the filtered evidence outside each sandbox.
Pausing one mission drains it while the scheduler can continue checking others.

`stop AGENT` is an emergency stop. It disables restart without waiting for a
task receipt. A failed or interrupted task stays recorded. If admission or
completion is uncertain the ledger blocks further work. Check jobs and the
gateway first. For an unknown run, stop the mission, verify the outcome,
then use `hermes-fleet resolve AGENT TASK --reviewed` and resume. This retires
the uncertain session locally. It never resubmits the task. Use a fresh session
and request ID for new work. No automatic continuation of interrupted reasoning,
automatic failover or migration across incompatible session schemas is included.

## Checks

From the infra root run `mise run host:exec -- python3 -m unittest discover -s tests -p test_hermes_agents.py`
and `mise run test`. The automated tests use disposable ledgers and fakes.
Live isolation, restore and upgrade checks are recorded in the host changelog.
