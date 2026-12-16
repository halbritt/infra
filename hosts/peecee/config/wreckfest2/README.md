# Wreckfest 2 input capture on peecee

The owner reported steering loss while driving with a MOZA R5. The diagnostic
compares Windows Raw Input with the player's steering, pedals and force feedback
in Wreckfest 2. It does not acquire the wheel, generate input or send effects.

## Capture from 2026-12-15

**Closed at 19:48 PST.** The tasks below were temporary and have been
removed. Telemetry is back to its original disabled state. Open
`C:\Users\halbr\wf2-diag-20261215\drives.html` for the offline trace.
Segment 10 shows focus loss. The last segment follows a full Steam relaunch.
See the [host changelog](../../CHANGELOG.md) for results and limitations.

Steam app 1203190 build 27407152 (game revision 384756) ships revision 7 of
`telemetry\TelemetryDataFormatPino.h`. The matching MSVC 14.44.35207 build of
`race.cpp` is in `C:\Users\halbr\wf2-diag-20261215`. Keep saves, logs and
the game's header outside Git. Rebuild in a fresh user directory from an x64
Visual Studio 2022 developer command prompt with the installed header.

```bat
cl /std:c++17 /O2 /EHsc /D_CRT_SECURE_NO_WARNINGS /I"C:\Program Files (x86)\Steam\steamapps\common\Wreckfest 2\telemetry" race.cpp user32.lib ole32.lib hid.lib xinput.lib dinput8.lib dxguid.lib ws2_32.lib /link /subsystem:windows
```

Run in the signed-in desktop session as the user, with the capture directory as
working directory. SSH session 0 cannot observe interactive Raw Input. Check
that UDP 23123 is free before use. The on-demand task `WF2-R5-20261215-Race` runs
the observer for up to 100 minutes, with no login or boot trigger. It exits
early if a file named `stop-race` appears in the working directory.

The initial observer (`WF2-R5-20261215`, game.csv) ran until the return to
the menu at 19:29:12. The current version (race.csv) adds gear, RPM, gearbox
mode, assists, clutch and handbrake. Keep both files. Ignore repeated header
lines in windows.csv when the observer restarts. The separate `-Mouse` task
ran mouse.cpp during part of the first capture to count motion and button
reports by vendor and product ID. It also stopped at the return to the menu.
It uses the same compiler setup with user32.lib and writes a fresh mouse.csv,
so use a new working directory for a repeat.

The limited interactive task with suffix `-Focus` runs `focus.ps1` for up
to 80 minutes or until `stop-race` appears. It writes a process ID and name
on return to the game, or on the first observed transition away from it.
It omits window titles. The first observation is the foreground process at
observer startup if the game is running. It cannot identify earlier windows.
The first capture started mid-transition at 19:35:07. The original focus
flags in windows.csv and events.log cover the full interval.

The original `controllers.riub`, `settings.sets`, local graphics `settings.conf`
and telemetry `config.json` are in `original\`, verified by SHA-256. Only
`Documents\My Games\Wreckfest 2\<profile>\savegame\telemetry\config.json`
changed. Its first UDP entry was enabled before launch for 127.0.0.1 port 23123.
Server and file logging stayed off. Steam Cloud tracks the binding file and
uploaded it after the second session. Leave it untouched during baseline capture.

## Reading evidence

Run `python3 compare.py PATH_TO_CAPTURE` in Pacific time to reproduce
segment statistics. The estimate uses a 5 ms lag from the initial drive
and scales normalized X by the saved game rotation divided by the car's
lock-to-lock angle. Clip at full steering. The game rotation setting is
independent of the physical angle in Pit House. Change `--rotation` or
`--lag` for other captures. The comparison skips samples with no nearby
fresh wheel reading. Inspect coverage and game gaps before drawing conclusions.

Match rows by Unix milliseconds on peecee. Use `events.log` for DirectInput
product/instance, HID arrivals and removals, XInput slot changes and game focus.
In `windows.csv`, reports counts R5 packets with valid X since the previous
sample, age is ms since the last such packet, x is unsigned 0 to 65535.
Signed pedal fields z and rz are recorded as unsigned bit patterns, with
32768 at rest. Mouse and keyboard counts are gated on game focus. steerKeys
counts left/right arrow transitions. No text or key sequence is recorded.

`game.csv` and `race.csv` contain main Pino packets only. Exclude the loopback test row
(session -123456789). Filter to player-controlled live physics (player flags
bits 2 and 3), excluding pauses, replays, spectators and AI. Check gaps before
comparing axes. Compare steering direction and response over time, accounting
for lock, deadzone, assist settings and delay. ffEnabled and force describe
the game's output. Physical torque still needs driver confirmation.

## Binding recovery

With the game closed, first preserve the current `controllers.riub` outside
the Steam Cloud tree. Copy just one of these backups into the active
`Documents\My Games\Wreckfest 2\<profile>\savegame\controllers.riub`
if restoration is needed. Verify the hash before launch and after Cloud sync.
Do not restore unrelated progress or calibration files.

| Backup relative to the capture directory | SHA-256 |
| --- | --- |
| `launch3.riub` (working, verified across restart) | `dfa0030078ba3dac521812f25523e16e6f11f369d637e2511a3e0c3c5efd74c4` |
| `original\controllers.riub` (pre-capture) | `aa6fe18b5ce8e311f385a2e264c9a842a6821055a8d69fa6c62e5820337bf6f3` |

## Capture cleanup procedure

From the capture directory run `.\restore.ps1` to restore the original
telemetry config. It checks backup and target hashes and refuses unrelated
edits. A one-time interactive task `WF2-R5-20261215-Restore` was scheduled for
21:20:54 PST on Dec 15 with StartWhenAvailable and retired after the manual
restore. Finish a capture early from native PowerShell with

```powershell
Set-Location "$HOME\wf2-diag-20261215"
New-Item -ItemType File -Path stop-race -Force | Out-Null
Start-Sleep -Seconds 2
.\restore.ps1
Get-FileHash .\original\config.json, "$HOME\Documents\My Games\Wreckfest 2\*\savegame\telemetry\config.json"
```

After confirming exit and restore, unregister any remaining tasks
(`WF2-R5-20261215` and suffixes `-Race`, `-Mouse`, `-Focus`, `-Restore`). Keep
`original\` and capture files until acceptance. Restart the game if it had
already loaded the telemetry setting. No Steam, Pit House, driver or global
Windows setting needs restoring.
