---
status: proposed
date: 2026-12-14
---

# Give each long-running Hermes agent a durable identity

## Implementation status

On 2026-12-15 the owner expanded `infra` to an [active operator](../../hosts/proximal/config/hermes-agents/README.md#infra-operator).
This supersedes the initial observer limits for the documented host repairs.
The initial rollout plan below is retained for provenance.

The [local pilot](../../services/hermes-agents/README.md) is running on
[proximal](../../hosts/proximal/config/hermes-agents/README.md). The design
below records the original proposal. The pilot uses a host timer for filtered
inputs, an isolated loopback gateway per agent and local-only inference.
The operator guide describes the implemented interface and limits.

## Recommendation

Run **one isolated Hermes installation for each mission that needs independent
authority or upgrades**. Start with `chief` and `infra` on proximal. Give each a
stable name, a private persistent home, an explicit model policy and one active
gateway. Reuse the same versioned container image where possible. Replace
the image or change a model without replacing the agent's home.

Keep the existing `@hermes` gateway and its jobs in place. Start the new
agents without Slack credentials. A useful first demonstration is to ask
`chief` for a private daily brief while `infra` investigates a synthetic
incident, change the model for just `infra`, then restart it and show that
neither the brief nor the existing gateway was interrupted.

This is a proposal. The commands prefixed with `hermes-fleet`, the deployment
manifest and the local inference adapter below are proposed additions.
The existing installation does not provide them.

## Where the pieces run

```mermaid
flowchart TD
    User[Owner CLI] -->|SSH| Control[Host deployment and task commands]
    Control -->|Private Runs API| Chief[Chief gateway]
    Control -->|Private Runs API| Infra[Infra gateway]
    Chief --> Personal[(Chief volume)]
    Infra --> Ops[(Infra volume)]
    Chief -->|Read approved items| Praxis[Praxis]
    Infra -->|Read redacted data| Monitoring[Monitoring]
    Chief --> Local[Local inference adapter]
    Infra --> Local
    Local -->|Lease per request| Fleet[gpu-fleet]
    Infra -. Approved sanitized tasks only .-> Worker[Isolated worker]
    Worker --> Hosted[Hosted provider]
```

The two gateways run in separate containers. The dashed route is disabled
in the initial deployment. The existing Slack gateway sits outside this
path. A second machine can run the same host commands and its own containers.

## What the owner would use

```sh
hermes-fleet create chief --from personal-brief --host proximal --route local-private
hermes-fleet create infra --from infra-observer --host proximal --route local-ops
hermes-fleet plan
hermes-fleet start chief
hermes-fleet start infra
hermes-fleet ask chief "What commitments need my attention today?"
hermes-fleet ask infra "Investigate the last backup failure and draft a recovery plan."
hermes-fleet status
hermes-fleet model infra ops-hosted --next-task --dry-run
hermes-fleet pause infra
hermes-fleet resume infra
```

`create` renders a disabled proposal from a reviewed template. `plan` shows a
diff of permissions, outbound destinations, cost limits, schedules, storage,
host and model changes. `start` applies an approved revision and verifies the
agent. `ask` returns a task ID immediately and routes through the active
gateway. Repeating the same input with the same request ID returns the original
task. Reusing that ID for different input is an error. The model dry run
previews the change. Applying it requires an approved route revision.
`status` shows the host, mission revision, harness build, resolved model,
last successful tick, active task, next wake, spend and any blocker.
`pause` stops admission and drains current work. A separate emergency stop
revokes access and marks unfinished actions for reconciliation. Neither
deletes memory.

The first implementation can be a small CLI over SSH, systemd, Docker and
the private Hermes gateway API. No new always-on fleet manager is needed
for two agents. The CLI is for the owner and deployment automation. An
agent cannot change its own authority by editing a prompt or asking the CLI.

| Agent | Standing mission and triggers | Proposed starting access | Explicit limits |
|---|---|---|---|
| `chief` | Morning brief in Pacific time, owner requests, changes to commitments | Read a filtered Praxis view and approved calendar items. Draft follow-ups in a private workspace. | Local inference. No operations credentials, raw mailbox copy, shared memory export or sending on the owner's behalf. |
| `infra` | Investigate alerts and failed backups, record evidence, propose a repair | Read selected monitoring data, redacted logs and infra runbooks. Draft a Plane update. | No sudo, Docker socket, unrestricted SSH, personal data or changes to production. Add specific actions individually after review. |
| Existing `@hermes` | Continue current Slack conversations and scheduled jobs | Existing grants, under its current updater | No cloned credentials, automatic task transfers or new permissions. |

[Praxis](../../hosts/proximal/config/praxis/README.md) continues to own the
owner's commitments and interruption rules. The chief can distinguish a
recorded commitment from a suggestion and link back to its source. The
infrastructure agent can return a concise incident summary to the chief
without granting access to host logs. Default to private local delivery
until the owner selects which information may go to a messaging platform.

## Why this boundary

Hermes already has [named profiles](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/profiles.md).
They separate config, soul, sessions, skills, memory and schedules. They are
a good fit for several related assistants run by the same operator with
the same privileges. For example, a research and a writing profile can use
`hermes -p research` and `hermes -p writing` under one gateway. Avoid the
sticky `profile use` selector in automation.

Three findings matter for the proposed pair.

1. On the installed build, `hermes profile create --help` says even
   `--no-credentials` leaves default logins readable for providers where
   the profile has no login of its own. A distinct working directory also
   leaves same-user filesystem access intact.
2. Some walkthroughs still show a gateway service per named profile.
   The [gateway lifecycle rules](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/multi-profile-gateways.md)
   and the installed `hermes gateway migrate --help` favor one gateway
   serving multiple profiles. The standalone override is transitional.
   Shared processes also share an upgrade and restart schedule.
3. A shared image with separate [Hermes data volumes](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/docker.md)
   lets us give each container one default home and one gateway. Each
   agent may then run a different image during rollout. The price is an
   extra gateway process per mission, separate backups and more integration
   tests. Measure idle memory and turn latency before increasing the count.

Use the stock image's init and gateway supervision inside each container.
Systemd owns container lifecycle on the host. Give each agent a separate
unprivileged runtime identity, a private network, resource limits, a
private workspace and its own writable volume mounted at `/opt/data`.
Only the deployment service can control the container runtime. Do not
mount the owner's home, SSH agent, Docker socket, sibling volumes or a
shared writable plugin tree. Restrict outbound access per mission and bind
control endpoints privately. A mission that actually needs host administration
should call an audited host-side helper with narrowly defined operations.
Use a separate VM or host for unrestricted administration.

## State that survives a new image

| Owner | Contents | Update rule |
|---|---|---|
| Infra Git | One manifest and mission text per ID, reviewed skills, tool grants, route references, schedule definitions, compatible image digests and host placement | Review a diff per target, constrain changes to that ID, and keep shared defaults versioned. |
| Agent's private volume | Sessions and databases, curated memories, learned skills, job execution state, private artifacts and pending work | Preserve across deploys. Back up encrypted, including state outside the container image. Only one active gateway writes a given home. |
| Credential service or protected host files | Per-agent identity, bot tokens, approved provider access, scoped connector credentials | Deliver only the references requested by that mission. Rotate independently. Never copy the default `.env` or `auth.json`. |
| Host | Deployment unit, resource limits, network rules, mounts and service health probes | Recreate from the host record. Keep the same agent ID across moves. |

Example proposed deployment input, separate from native Hermes YAML.

```yaml
id: infra
host: proximal
mission: infra-observer@1
runtime: hermes-stable@1
route: local-ops@1
tools: [metrics.read, logs.redacted, infra.docs.read]
triggers: [owner, alert]
delivery: private-inbox
limits:
  active_tasks: 1
  turns_per_attempt: 12
  minutes_per_attempt: 15
  hosted_usd_per_day: 0
```

Use `services/hermes-agents/` for proposed fleet-wide definitions and
`hosts/<host>/config/hermes-agents/` for placement overrides and units.
Resolve references to immutable revisions at deployment. Reject duplicate
IDs, volume paths, bot identities, conflicting schedules and unavailable
routes before starting anything. Separate mission-owned settings from
Hermes-managed files. Compare previous, actual and proposed values for
managed fields. On a conflicting edit, stop that deployment and show the
diff. Apply changes atomically while drained. Never replace a whole live
home from Git. Keep shipped skills separate from learned ones and fail on
name collisions. Promote new skills through review before granting tools.

[Hermes profile distributions](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/profile-distributions.md)
can package reviewed instructions and skills. Their update behavior
preserves local config by default and can merge jobs by ID. Use one owner
for each file and schedule. For the pilot, let the deployer reconcile the
mission and jobs using stable IDs. Skip a second profile auto-updater.

## How work keeps going

An agent is continuously reachable while idle. It spends tokens when a
request, schedule or event supplies work. A conversation, a task and a
model invocation have different lifetimes.

1. **Interactive or one-off work.** The owner CLI selects the agent's
   active host over SSH and submits to its authenticated, private
   [Hermes Runs API](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/features/api-server.md).
   Use `POST /v1/runs` with an opaque idempotency key, then poll or stream
   the returned run ID. Restrict the client to approved actions and strip
   caller-supplied model, credential, tool and policy overrides. Keep the
   API key out of the model's tool environment. Closing the client leaves
   the accepted run with the gateway.
2. **Standing routines.** [Hermes cron](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/features/cron.md)
   owns each schedule once, with an explicit time zone, provider and model.
   Prefer a script-only check for conditions such as a stale backup. Start
   an agent turn only when there is something to investigate. Deduplicate
   schedules by job ID and planned occurrence, and alerts by source event ID.
   Coalesce missed briefs into the next current brief. Recheck a missed
   alert against live state before escalating.
3. **Work spanning days.** Keep an operator-owned task record beside each
   home, outside the agent's writable filesystem. A small host command
   transactionally stores task ID, request hash, scope, route revision,
   run IDs, references to evidence, last verified step, outstanding
   approvals, next wake and action receipts. Use a local SQLite file per
   agent for the pilot. Commit the intent before submission. Keep secrets
   and transcripts out of the record, and use per-agent access controls.
   A systemd timer reconciles pending runs and wakes
   due continuations, including after reboot. It does not run a second
   copy of the cron schedule. Reconstruct a short working context from
   this record. Use [goals](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/features/goals.md)
   for bounded iteration inside a session. Enforce wall time, total turns,
   retry count and spend across continuations.

**Continuity across breaking changes.** At each checkpoint, export a
versioned, encrypted record of the mission revision, approved facts with
sources, open tasks, evidence references, schedules and action receipts.
Keep it in the same privacy boundary as the home. If the next harness
cannot read the prior database, restore this record into a fresh home and
reissue scoped credentials. Recheck permissions and pending approvals
against current policy. Keep the old transcripts as a private archive.
Test this path with the old database unavailable. The success criterion
is resuming the right work without repeating an action, even when the
original chat thread cannot be reopened.

**Recovery example for a future write-enabled role.** A gateway stops
after requesting a backup but before recording its result.
The reconciler checks the backup system for a receipt
under that action ID. If complete, continue to verification. If demonstrably
never accepted, retry within policy. If the effect is uncertain, block for
review. A new run must never infer permission to repeat an external effect
from a missing reply. Runs API deduplication is credential-scoped and
expires 24 hours after the last status update. Preserve the task record
across key rotations and longer outages. Handle `interrupted` and `unknown`
explicitly before admitting another attempt.

Use Hermes [Kanban](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/features/kanban.md)
only inside a single installation if local decomposition proves useful.
Its SQLite board and dispatcher are host-local. For approved cross-host
delegation, use an existing Cairn campaign and record its ID in the task.
Cairn then owns assignment and completion for the delegated work. Keep
personal content out of shared recall. A campaign result may wake the chief
only through an authorized binding for that specific conversation. Verify
delivery after a gateway restart. Otherwise the chief can check status on
its next authorized turn. A gateway PID cannot prove that a chat is reachable.

## Model choice and containment

Separate the agent's name from the model's name. A route revision fixes
provider, exact model, endpoint reference, allowed data classes, context
limit, tool support, credentials, retries and spending limits. Changing a
route affects the selected agent's next task. Finish an active task on its
current route or explicitly checkpoint it and review what can transfer.
Start a fresh session when reducing context or switching privacy domains.
For hosted work, submit a reviewed, redacted task to a fresh worker with
no private memory, tools or access to the agent's home. Return its result
as untrusted input. A new session in the same home could still load
sensitive context through memory or skills.

| Route | Implementation | When unavailable |
|---|---|---|
| `local-private`, `local-ops` | Separate identities using Hermes's custom OpenAI-compatible provider. Initially request the exact `qwen4-35b-a3b` model from gpu-fleet. | Queue with a deadline, then report blocked. Keep personal content local. |
| `ops-hosted` | Explicitly approved non-subscription model on OpenRouter, restricted to sanitized operations data. Use a dedicated key with a model and provider allowlist and a spend cap. | Refuse until the owner approves a model, outbound data class and nonzero budget. |
| Subscription or another provider | Use an approved native provider integration and dedicated login, or send an authorized task to the existing subscription harness through Cairn. | On subscription auth or quota failure stop that operation and report it. Never use OpenRouter for a covered model. |

Check all inference paths including compression, vision, embeddings, goal
judges, delegated work, cron and retries. Hermes supports independent
[auxiliary fallback](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/features/fallback-providers.md).
Disable unapproved helpers and fallback routes. Enforce the same rule with
credential scoping and network policy. OpenRouter supports
[per-key guardrails](https://openrouter.ai/docs/guides/features/guardrails).
At model change, preview every affected job and any surviving per-job pins.
Refresh the intended pins alongside the route. Keep explicit exceptions
visible. Use explicit model IDs in production and record the served version where
available. Treat an upstream alias change as a model rollout.

Proximal's [llama.cpp service](../../hosts/proximal/config/llama/README.md)
has **one inference slot**. Put a small authenticated adapter on the host
between the containers and gpu-fleet. It accepts only predeclared model
routes, obtains and renews an exact-model lease per inference request,
streams the response and releases on completion or disconnect. Cancel on
lease loss. Queue fairly across agents, cap request size and wait time, and
measure queue delay separately from generation time. Never hold a GPU
lease during a tool call, an approval wait or the lifetime of a gateway.
The existing `gpu-fleet-run` provides the lease semantics for finite
commands. The streaming adapter needs implementation and testing. The
containers should have neither fleet database credentials nor direct access
to the unleased endpoint.

## Deployment, upgrades and recovery

- **Placement.** Begin with one active host per agent. Manage hosts through
  existing private SSH access. Use the same image and install contract on
  another Linux host after checking storage, uptime, architecture and
  access to its allowed data. The model may be on a different machine.
  [Hermes Desktop](https://github.com/NousResearch/hermes-agent/blob/7bd5e4f251442d0d9040c06a2e5e65f822672c46/apps/docs/content/en/user-guide/multi-connection-desktop.md)
  can provide a common UI if wanted. Keep all control endpoints private.
- **Messaging.** Give an independently addressable Slack bot its own app,
  tokens, permitted users and channels. Keep `@hermes` and Praxis's bot
  separate. Reusing a token across listeners risks split delivery under
  [Slack Socket Mode](https://docs.slack.dev/apis/events-api/using-socket-mode/).
  A lower-maintenance option is one front door dispatching approved
  requests by explicit address. That front door can see the messages, so
  exclude private chief conversations from it.
- **Harness releases.** Reuse the [update bot's](../../hosts/proximal/config/update-bot/README.md)
  tested staging and drain pattern. Build once from a pinned upstream
  revision, dependency lock and any required Cairn integration changes.
  Record the digest, plugins, built-in skills and compatible state schema.
  Keep each mission pinned until individually promoted. Do not point
  mission services at the moving user launcher or let an agent self-update.
  The current activation helper targets the existing gateway only.
- **Promotion.** Test with synthetic data and disconnected outputs, then
  canary a low-risk agent. Check tool calls, session recovery, scheduler
  heartbeat, model identity, cost limits and denied actions. Pause new
  work, drain chat, cron, API and child tasks to zero, then take a consistent
  encrypted snapshot of home, workspace and task records. If still busy,
  postpone. Verify startup, stop and cleanup use the same generation.
  Resume only after health and isolation checks. Change harness and model
  in separate steps so regressions are attributable.
- **Rollback and moves.** Keep the prior image and matching snapshot.
  If a schema changed, restore the matching state into a new volume,
  reconcile newer task receipts and only then resume writes. For a move,
  stop the old instance and disable its restart and schedule first. Verify
  it cannot act, transfer an encrypted snapshot, reissue credentials and
  start the destination with outputs disabled. Verify continuity before
  enabling delivery. If the old host is unreachable, require proof it has
  been fenced from credentials and tools before takeover. No automatic
  failover or shared live SQLite files in the pilot.
- **Monitoring.** Report image, route revision, queue age, last successful
  scheduled occurrence, last verified action, failures and spend per agent.
  An external check must catch a stopped scheduler. Redact prompts,
  personal material and credentials. Test restoring one agent independently.

## Local evidence and rollout order

Read-only observations on proximal, 2026-12-14, at infra `211b920`.

- `hermes profile list` and `hermes gateway list` showed only the default
  agent. Its 11 enabled jobs included nine script-only jobs and two with
  provider and model pins. The live default model used a DeepSeek Flash
  alias on OpenRouter. The [older host record](../../hosts/proximal/config/hermes/README.md)
  names GLM. Copying either wholesale would propagate unintended settings.
- The running gateway used upstream `7bd5e4f2` plus Cairn carry `2cdb8c93`.
  Its installed stop and cleanup helpers referenced `d795726f`, which was
  still present. The version mismatch warrants a stop and rollback test on a replica.
  Keep the old generation until all consumers have moved.
- The default gateway already has Cairn messaging and gateway injection
  enabled. Review the [Hermes binding](https://github.com/halbritt/cairn/blob/0188b66db89e6a57ce88384856ed80155592bada/docs/hermes-lifecycle.md)
  and [campaign flow](https://github.com/halbritt/cairn/blob/0188b66db89e6a57ce88384856ed80155592bada/docs/guides/campaign-start.md)
  per mission. Do not copy the existing binding, shared memory credentials
  or chat routing into another installation. Verify the watcher can reach
  the intended container before relying on native wakes.
- The local model and its single 262,144-token slot were confirmed through
  `/v1/models` and `/props`. Check the
  [fleet lease contract](https://github.com/halbritt/gpu-fleet/blob/7a199e5719f23b5fdd46c65aa1e86005cd21568a/README.md)
  again at deployment.

| Pilot step | Acceptance test |
|---|---|
| 1. Two isolated, read-only agents on proximal with synthetic fixtures | Change one's model, mission, memory, credentials and schedule. Verify the other agent and existing gateway stay unchanged. Attempts to read sibling files, use another credential or reach an unapproved provider fail. |
| 2. Real private inputs and one scheduled brief | Verify approved inputs, a single daily occurrence, no cloud requests during local outages, and no overlapping local inference leases. Confirm the owner can pause and resume. |
| 3. Upgrade only the observer | Interrupt an in-progress test task, replay its request, and confirm a single verified effect. Restore the prior release and state. Verify the chief still answers throughout. |
| 4. Test a second host | Move only the observer to a qualified host such as Talos. Prove the old host stays inactive after reboot, one scheduler fires, and the owner can find the same task history. |
| 5. Optional hosted model and messaging | Demonstrate per-agent budgets, refusal on subscription exhaustion, channel isolation and a single reply per message before enabling any write actions. |

**Pilot scope.** Implement only the owner CLI, container template, task
records, local model adapter and read-only connectors first. Defer hosted
spending, new Slack apps, production write access and automated failover.
The pilot succeeds when a mission survives a model change, an upgrade and
a move with its history intact and no duplicate effects.
