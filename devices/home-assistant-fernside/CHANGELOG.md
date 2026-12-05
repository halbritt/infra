# Home Assistant at Fernside changelog

## 2026-12-05 — ReSpeaker Voice custom integration installed (rsp_voice)

The owner asked for the deploy and copied `ha/custom_components/rsp_voice`
(respeaker commit `3a26562`, version 0.1.0, 15 files) into the config
directory's `custom_components/` by hand; ha-mcp gives agents no way to write
there. The rest was done through ha-mcp by the campaign lead:

- 11:22 PST: full backup `8aa0f19e` made with the automatic-backup settings
  (54 s, database included). Core was 2026.12.0 (updated by the owner earlier
  that morning from 2026.11.3).
- 11:23 PST: Home Assistant restarted; back at 11:24:55. The loader found
  `rsp_voice` beside `google_home_faces` and `mcp_proxy`.
- 11:25 PST: integration added through its config flow (hub address on the LAN,
  port 8913, with the integration's own token from proximal's
  `~/.config/rsp-hub/ha-client-token`; never the board's token). Entry
  `ReSpeaker` is loaded; its device (Seeed Studio, ReSpeaker Core v2) was put
  in the board's room. Nine entities: `assist_satellite.respeaker`,
  `media_player.respeaker`, `binary_sensor.respeaker_online`,
  `binary_sensor.respeaker_room_speech`, `sensor.respeaker_state`,
  `sensor.respeaker_talker_azimuth`, `select.respeaker_default_model`,
  `switch.respeaker_chime`, `switch.respeaker_mute`; plus the action
  `rsp_voice.start_conversation`. With the board connected they read online,
  idle, chime on, mute off; the two room entities have no value because room
  sensors are off on the hub. No error from `rsp_voice` in the system log.

Checked before the restart: the same files loaded and worked in a real Home
Assistant core 2026.11.3 and 2026.12.0 in a scratch environment on proximal.
Not checked yet: sound (announcements, started conversations), which are the
owner's live trials (RESPEAKER-66). To remove: delete the `ReSpeaker` entry,
delete `custom_components/rsp_voice`, restart Home Assistant; on proximal
restore `~/.config/rsp-hub/env.before-ha-bridge` and restart rsp-hub.

## 2026-11-22 — Owner SSH access from the Fernside hosts

At the owner's request, configured the short SSH client aliases and pinned the
add-on host key on each client listed in the [access record](README.md).
Kept proximal's existing authorization and added six public keys to both the
Supervisor options and the running SSH server's authorized keys. No service
restart was needed. Verified a fresh key-only login from each of the seven
clients and read the Supervisor host identity as `home-assistant-fernside`.
Truck-PC was offline on Tailscale and unreachable at its recorded LAN address.
The GCP gate is a disposable build image and has no owner login configured here.

## 2026-10-08 — Subscribe to Nest events and resolve familiar faces inside HA

Installed native Nest Pub/Sub and the custom `google_home_faces` integration.
The owner's ring reached HA in 1.920 seconds; Heath's name was emitted 28.185
seconds after the ring, with the duplicate person/chime visit suppressed. The
Myra/Adam rule now consumes fresh named API events and retains its allowlist,
cooldown, replay, locked-state and manual-action guards. Physical Myra/Adam
unlock remains unverified. Published the OAuth app and renewed both grants to
remove Testing expiry. See [runbook and evidence](config/home-assistant-core/google-home-faces.md).

## 2026-10-08 — Confirm Heath recognition through the Google Home API

After charging, the owner rang the doorbell. The same API history event contained
the ring and a familiar-face track named Heath. The query retrieved it 54.790
seconds after the ring; the earlier capture had ended, so this is only an upper
bound on availability. No lock action ran and the phone bridge remains active.
See [physical test evidence](../../hosts/proximal/config/google-home-mcp/README.md#physical-recognition-test--2026-10-08).

## 2026-10-07 — Verify named history through Google Home's API

Authorized a separate read-only Google Home MCP probe on proximal. Live history
returned Heath and Adam face names for the front-door doorbell. Separate consent
was completed at 23:49 PDT after owner account re-verification. Fresh ring-to-event
timing is deferred until the critically low doorbell battery is charged; no API
event is connected to a lock action. The active notification bridge and midnight
exception were preserved. See the [probe runbook](../../hosts/proximal/config/google-home-mcp/README.md).

## 2026-10-07 — Add Adam recognition and hold the door unlocked until midnight

At the owner's request, added Adam to the existing Myra unlock rule. Recorded
Google Home alerts proved that the name is in `android.title`, the camera is in
`android.text`, and the channel carries an account suffix; corrected all three
assumptions. Preserved freshness, replay, cooldown and manual-action guards.
Thirty strict HA template fixtures passed; installed config readback matched.
Real notification delivery is now proven, but physical arrival unlock is not.

Added an absolute October 8 midnight PDT exception to the two existing
away/departure lock automations. The door was already unlocked; no test lock or
manual unlock was issued. The midnight lock remains enabled and unchanged.
HA Core configuration check, infrastructure unit tests and validation passed.
See [current status and rollback](config/home-assistant-core/doorbell-notification-bridge.md).


## 2026-10-05 — Enable Myra front-door unlock automation

Under explicit owner authorization, installed and enabled the Google Home
notification-triggered Myra unlock automation. Verified config readback, HA
state `on`, Core validation and 24 matcher fixtures. Real notification delivery
and recognition-to-unlock verification remain unresolved; Moto USB access now
requires authorization. No test unlock was issued. See
[current status and rollback](config/home-assistant-core/doorbell-notification-bridge.md).

## 2026-10-02 — Moto G doorbell notification setup

Enabled Google Home's Android notification permission and Home Assistant's
notification-listener access on the Moto G; HA's own notification permission
was already enabled. Completed Google Home initial account setup and verified
doorbell People/familiar-face push alerts are enabled without away-only filtering.
Enabled the Companion app Last notification sensor for the Google Home bridge.
See [configuration and verification limits](config/home-assistant-core/doorbell-notification-bridge.md).
Named-face delivery and lock automation remain unverified; no unlock action ran.


## 2026-09-26 — Stream Deck webhooks

Created `automation.stream_deck_peecee` (ten local-only webhook triggers), plus
`script.movie_mode` and `script.goodnight`, for the peecee Stream Deck. The
Red Light webhook was tested end-to-end from peecee. See
[Stream Deck webhooks](config/home-assistant-core/stream-deck.md).
## 2026-09-25 — Gemini announcement service

Added generated-media playback to the shared Announce script at the owner's
request. The proximal request service uses exact Gemini 3.8 Flash TTS with
selectable delivery styles, durable job/idempotency state and cached audio.
HA retains serialization, quiet hours and the persistent uncertainty latch.
Existing direct Luna calls remain compatible. See
[Announce operations](config/home-assistant-core/announce.md) for deployment,
verification, credentials locations and rollback. Config validation/readback,
25 tests and an urgent bedroom playback passed.


## 2026-09-08

### Added a daily plant watering summary to the iPhone

The owner found the morning watering alerts bundled with other notifications
and approved a daily daytime reminder while plants remain dry. Installed
`automation.plant_watering_daily_summary` (unique ID `1788880838740`) through
the HA config API from the canonical
[`plant-watering-daily.yaml`](config/home-assistant-core/plant-watering-daily.yaml).
It runs at 09:00 America/Los_Angeles, reads all six plants, and sends one
ordinary-priority summary directly to `notify.mobile_app_dont_panic` when any
plant is below threshold. It sends nothing for an empty dry-plant list and
excludes unavailable/nonnumeric readings. Ficus uses the deep probe below 30%.

Verified the installed configuration matches the canonical YAML and all ten
pre-existing automations retained their configuration. HA template checks
covered watered plants, exact thresholds, just-below thresholds, zero moisture,
unknown/unavailable/missing readings, invalid numbers, and empty-summary
suppression. The entity/threshold pairs match the bridge. `ha core check`
passed without a restart.

A manual run with conditions enabled at 08:21:22 PDT completed successfully,
listing Lisa 13.2%, fern 28.1%, and Michiko 10.8%. Trace
`15a9b7d725db75ef8d4f8fcf6a6a9c61` recorded the rendered message, the passing
condition, and the direct iPhone action; the phone notification entity advanced
to `2026-09-08T15:21:22.732990Z`. The owner confirmed receipt of this summary.
The first scheduled 09:00 run had not occurred at verification time.

### Investigated missing plant watering notifications

The enabled watering automation completed three runs at 05:08 PDT, and both
phone notification entities recorded sends. Receipt of those morning messages
remains unverified. The owner authorized a direct `Don't Panic` iPhone test at
08:15 PDT and confirmed it appeared; the service returned success and the
notification entity recorded the send without a matching system-log error.
Recorded the trace, current moisture values, bridge-to-Plane handoff, reminder
suppression, and Ficus configuration mismatch in the
[investigation report](config/home-assistant-core/plant-alert-investigation-2026-09-08.md).
No live configuration changed. The direct test did not reproduce the reported
missing notification, and the cause of the earlier missed alerts remains open.

## 2026-08-31

### Moved allowlisted telemetry writes to VictoriaMetrics

Changed the existing imported InfluxDB integration config entry from the local
InfluxDB add-on to proximal's authenticated VictoriaMetrics ingress at
`100.85.100.81:8427`. Connection credentials remain runtime-only. YAML now
owns a 34-entity numeric sensor allowlist, `max_retries: 3`, and millisecond
precision; this avoids exporting people, locks, trackers, or other unrelated
Home Assistant state.

The source InfluxDB history was copied before cutover and a final delta import
added 74 samples without retries. VictoriaMetrics retained all 34 expected
series, started at the same `2026-02-07T06:50:20.035Z` timestamp, and advanced
past the final InfluxDB sample after Core restarted. The InfluxDB add-on remains
running and its data was not deleted.

Recorder was not redirected. After cutover, the Core UI returned HTTP 200,
configuration validation passed, the Recorder WAL continued updating, no
Recorder/Influx write errors appeared, and the existing seven-entity 72-hour
native history card remained present. Config-entry and YAML rollback copies are
stored on the appliance with the `before-vm-cutover-20260831` suffix.

### Extended Recorder history and reduced SQLite commit frequency

Added explicit Recorder policy to the canonical Core configuration:
`purge_keep_days: 30` retains raw states and events for 30 days, and
`commit_interval: 30` replaces the five-second default to reduce routine disk
writes. Recorder remains the source for native Home Assistant History,
Activity, dashboard history cards, events, and long-term statistics; the
separate VictoriaMetrics migration does not replace it.

A full local appliance backup (`a84408eb`) was created before installation.
The live canonical file passed `ha core check`, Core restarted successfully,
the UI returned HTTP 200, and the Recorder WAL continued to advance without
Recorder/database errors. The pre-change configuration and full backup remain
the rollback paths.

## 2026-08-12

### Re-enabled the plant watering automation as a redundant channel

Turned `automation.plant_drying_rate_has_slowed` ("Plant needs water — per-plant
rewater point") back on, reversing the 2026-07-23 decision that made Praxis the
sole watering channel. Cause: the proximal `plant-praxis-bridge` stopped firing
for 5 days across the 2026-08-07 reboot and nothing surfaced the outage, so
Praxis is not yet trusted as a single path. Duplicate alerts with Praxis are
expected and deliberate; retire this again only once the bridge has proven it
survives reboots.

Two changes beyond flipping it on:

- Added the missing **Dracaena Michiko** trigger (`below: 20`, `for: 06:00:00`).
  That plant was paired 2026-07-29, six days *after* this automation was
  disabled, so it had never been represented here — re-enabling as-is would have
  silently left one plant uncovered on this channel.
- Set `initial_state: true` (was `false`). Left at `false` the automation would
  have switched itself back off at the next HA restart, which is precisely the
  silent-failure shape being guarded against.

Verified: state `on`, six `numeric_state` triggers, action `notify.notify`
fanning out to `notify.dont_panic` and `notify.moto_g_power_5g_2024`.

Known gap: this channel covers THIRSTY only. A dark sensor never crosses a
numeric threshold, so staleness detection remains exclusive to the bridge's DARK
check. `sensor.ficus_audrey_top_soil_moisture` reads `unavailable` right now
(silent since 2026-08-07 02:14Z) — a battery/sensor fault to chase separately.

## 2026-08-06

### Completed the live hostname migration

Changed the Supervisor host hostname from `homeassistant` to
`home-assistant-fernside` through an authenticated Terminal & SSH add-on shell.
Verified the new mDNS name, key-only SSH, LAN and Tailnet UI, Observer,
fixed-address InfluxDB and ha-mcp listener reachability, and the post-reboot
Tailscale node identity. No checked hostname consumer required a compatibility
alias.

### Installed all available updates

Created a protected pre-update backup, then updated Core to `2026.8.0`, HAOS to
`18.2`, OpenThread Border Router to `3.1.0`, ESPHome Device Builder to
`2026.7.4`, Matter Server to `9.1.1`, Home Assistant MCP Server to installed
version `8.1.1`, and the Midea U Window AC firmware to `0x00000038`.

Rebooted into the HAOS 18.2 slot and verified that Core, Supervisor, Observer,
the UI, and every installed add-on recovered. Supervisor reported no remaining
updates. The Midea OTA completed despite a client timeout and a transient ZHA
unknown-event warning; the update entity confirmed the new firmware with no
operation in progress.

The ha-mcp add-on recovered and its listener was reachable, but the active
Claude configuration lacked the intended user-scope registration and retained
only a legacy project-local entry. This client-side drift remains a separate,
credential-aware follow-up.

## 2026-08-05

### Renamed the installation for its site

Renamed the resource from `home-assistant-yellow` to
`home-assistant-fernside`. Fernside identifies the Home Assistant installation;
Yellow remains its current hardware model. Updated the desired hostname but did
not change the live appliance, which still reports `homeassistant`.

### Imported and assigned a stable resource name

Imported all eight commits from `github.com/halbritt/homeassistant` without
squashing. The infrastructure identity is `home-assistant-yellow` so additional
Home Assistant installations can receive distinct resource names. The live
hostname remains `homeassistant`; no appliance, network, integration, or
automation state changed during the import.

The clean standalone checkout was moved to desktop trash after its tip was
verified as an ancestor of pushed `infra/master`. Its GitHub repository remains
available as historical source provenance.

### Recorded the hostname migration boundary

Audited live mDNS and Tailnet identity plus the known Grafana,
plant-praxis-bridge, and ha-mcp consumers. The fixed-address consumers do not
depend on the generic hostname. Documented the authenticated Supervisor/CLI
operation and its before-and-after probes. The live hostname was not changed:
the registered agent surface does not expose host options and network SSH is
disabled.

## 2026-09-25 — Shared spoken announcements

Installed `script.announce` and the persistent playback-uncertainty helper via
HA config APIs. Reuses Google Translate TTS and Cast. The queue serializes speech,
suppresses progress and 22:00–07:00 requests, and expires stale requests. Two
authorized audible tests were heard by the owner. The second identified the
kid-bedroom Mini as `media_player.dining_room_speaker` (old room name), now the
default; the unavailable historical kid-bedroom entity is a different device.
See `config/home-assistant-core/announce.md` for source and recovery.

Follow-up: assigned the confirmed Mini’s device and entity to Bedroom 2 and set
both HA display names to Kid Bedroom Mini. Preserved the entity ID and verified
the registry records.

Voice follow-up: switched Announce to existing Home Assistant Cloud TTS, Sonia
(`en-GB`, `SoniaNeural`), at the owner’s request for a distinct female reminder
voice. Native voice discovery confirmed support; a sample completed on the
kid-bedroom Mini.

Final voice choice: after hearing Aria, Jenny and Luna sequentially on the bedroom
Nest Audio, the owner chose Luna. Set `en-US` / `LunaNeural` in Announce and
verified the live script matches its source.

## 2026-10-21 — Overdue maintenance: core, add-ons, tailnet

The appliance had not been updated since the 2026-07 period and had dropped off
the tailnet; tailnet reachability was restored before this pass. Work done over
the Terminal & SSH add-on (`ha` CLI) rather than ha-mcp, because the update path
is Supervisor-side.

- Took a **full backup** first: `pre-core-2026.10.2` (full, 2026-10-21T18:33Z).
  The rolling automatic backups are `partial` and would not have restored core.
- **HA core 2026.10.1 → 2026.10.2**; `ha core check` OK, core `boot`/`watchdog`
  true, `:8123` answers 200.
- **Add-ons:** OpenThread Border Router 3.1.0 → 3.3.0, Grafana 13.0.2 → 13.0.3,
  Studio Code Server 6.0.1 → 7.2.0, ESPHome Device Builder 2026.9.0 → 2026.10.0.
  All ten add-ons `started` afterwards.
- **OS 18.3 and Supervisor 2026.10.3 were already current** — no OS update was
  pending, so no reboot was required.
- Post-update Supervisor log is clean apart from two pre-existing benign
  warnings: stale `enable_skills`/`enable_skills_as_tools` options left in the
  ha-mcp add-on configuration (not in its current schema), and ESPHome's
  discovery for the `mcp` service, which it does not declare (maintainer bug,
  upstream). Neither affects operation; the stale ha-mcp options are cosmetic
  leftovers that can be pruned on the add-on's configuration page.

Versions re-captured in `inventory.md` (new "Re-capture — 2026-10-21" section).

## 2026-11-11 — Activate HAOS 18.5, clear the reboot-required repair

The owner asked for the pending repairs and updates to be handled. Work done
through ha-mcp. By the time this pass started nothing was left to install: the
Supervisor log shows every pending update had already been applied earlier the
same day (not by this pass), and HAOS 18.5 was staged in the inactive slot
waiting for a reboot.

- **Already applied before this pass** (Supervisor log, 2026-11-11 PST):
  Supervisor → 2026.11.0 (10:04, self-update); at 11:12–11:14 HA core
  2026.11.0 → 2026.11.1, OpenThread Border Router 3.3.0 → 3.4.0, Grafana
  13.0.4 → 13.1.0, ESPHome Device Builder 2026.10.0 → 2026.10.2, Matter Server
  9.2.0 → 9.3.0, and HAOS 18.5 downloaded and installed ("reboot required");
  at 13:50 Home Assistant MCP Server 9.1.2 → 9.2.0. No full backup preceded
  those; the newest was the 05:00 automatic backup (`36c4e225`, core 2026.11.0).
- Took a **full backup** before the reboot: `pre-os-18.5-reboot-2026-11-11`
  (`dc8d4fdc`, 13:55 PST, core 2026.11.1 + database, all ten add-ons, folders
  share/addons-local/ssl/media, 478.8 MB, local only, no failed parts). No
  existing backup was deleted (21 → 22).
- **HAOS 18.4 → 18.5** activated with `hassio.host_reboot` at 13:56 PST — the
  fix for the `hassio` repair `issue_system_reboot_required`. 18.5 is a
  Raspberry Pi/Yellow security release (kernel 6.18.59, CVE-2026-98432); no
  breaking changes listed. The appliance booted slot A, RAUC marked it good,
  the UI answered 200 at 13:58:38 and ha-mcp was back by 13:59:11 (about
  2.5 minutes of downtime).
- Verified afterwards: host reports HAOS 18.5 / kernel `6.18.59-haos-raspi`,
  Supervisor healthy and supported, core `RUNNING`, config check valid, all ten
  add-ons `started`, 536 entities (same as before), no update pending, the
  reboot repair gone. Lock, weather, calendar, plant-moisture and light
  entities readable with unchanged entity IDs; the Ecowitt sensors returned
  with their first push at 13:59:25. The proximal agent board logged "HA MCP
  is unreachable" 13:56–13:58 and nothing after.
- **Repairs left open (3)**, all `entity_own_area_without_own_name`, not
  auto-fixable: `media_player.living_room_display`,
  `media_player.kitchen_display`, `lock.aqara_smart_lock_u200`. Each entity has
  its own area but no own name. The owner must either give the entity a name or
  drop its area override in the entity settings; entity IDs need not change.
- **No device firmware update was offered** for any device, so none was
  applied or withheld. Nine Zigbee firmware entities report `unknown` (no
  version information) and three are `unavailable`.
- Not fixed, pre-existing and unchanged by the reboot: core 2026.11.1 logs
  `cannot import name 'MCPError' from 'mcp'` when the ha-mcp add-on's `mcp`
  discovery reaches the built-in `mcp` integration (the discovery flow fails;
  nothing else is affected); `elgato` (desk lamp) and `ipp` "OmezizyD450 @
  proximal" sit in `setup_retry`; Zigbee Bathroom Nightlight and Hall Light,
  the LG TV and the ESPHome node at 192.168.1.66 are offline; Supervisor
  cannot refresh the `halbritt/claude-code-ha` add-on repository (git exit
  128); stale ha-mcp add-on options `enable_skills`, `enable_skills_as_tools`,
  `backup_hint` still draw schema warnings.

Versions re-captured in `inventory.md` ("Re-capture — 2026-11-11").

## 2026-11-11 — Clear the three area/name repairs, uninstall the Grafana add-on

Follow-up to the entry above, at the owner's request and through ha-mcp. The
owner delegated the per-entity choice for the repairs.

- **`entity_own_area_without_own_name` repairs (3) — all cleared**; Repairs now
  lists nothing. Entity IDs, friendly names and effective areas were read
  before and after and are identical.
  - `lock.aqara_smart_lock_u200`: entity area override `living_room` equalled
    the device's area, so the override was removed; the entity inherits
    `living_room` from the device, as its ten sibling entities already did.
  - `media_player.living_room_display`: the Cast device had no area and this is
    its only entity, so the device was assigned `living_room` and the entity
    override removed.
  - `media_player.kitchen_display`: same case; device assigned `kitchen`,
    entity override removed.
  - Undo: set the entity's area again in its settings (and clear the device
    area for the two displays).
- **Grafana add-on (`a0d7b954_grafana`, 13.1.0) uninstalled** at 15:20 PST.
  Supervisor removed the container, image and the add-on's data folder; its
  ingress sidebar panel went with it. No dashboard card referenced it (the four
  storage dashboards were searched for `grafana`, `:3000` and iframe cards; the
  default dashboard is the generated one). The remaining nine add-ons are all
  `started`. The add-on and its data are in today's backup
  `pre-os-18.5-reboot-2026-11-11` (`dc8d4fdc`). Grafana on proximal, which
  serves the Plant Moisture and Indoor Environment dashboards, is a separate
  installation and was not touched.
- Left as found: `update.grafana_update` still exists in the entity registry
  (state `off`) after the uninstall; it was not deleted.

`inventory.md` "Re-capture — 2026-11-11" now lists nine add-ons.
