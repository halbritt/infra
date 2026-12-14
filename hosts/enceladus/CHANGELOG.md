# Host changelog

## SolidCraft 0.62.0 → 0.64.0 — 2026-12-14

Updated the machine-wide SolidCraft installation at `C:\Program Files\SolidCraft`
to 0.64.0. Downloaded `solidcraft-windows-x64-0.64.0.msi` and `SHA256SUMS.txt`
from [upstream v0.64.0](https://github.com/tangency-labs/solidcraft/releases/tag/v0.64.0)
into `/home/halbritt/.hermes/cache/scratch/solidcraft-064/` on proximal. The
published checksum and Windows `Get-FileHash -Algorithm SHA256` matched:

```text
7d1aa2b8b7031b30934b4753013ee72b7488b75de713a633e839215f55f1bf13
```

Copied the MSI to `C:\Users\halbritt\Downloads\solidcraft-windows-x64-0.64.0.msi`.
No SolidCraft process was running; Saturn was logged in on the console session.
Ran elevated through `ssh enceladus`:

```powershell
msiexec.exe /i "C:\Users\halbritt\Downloads\solidcraft-windows-x64-0.64.0.msi" /qn /norestart /L*v "C:\Users\halbritt\Downloads\solidcraft-064-upgrade.log"
# Exit: 0
```

The 0.62.0 product entry was replaced by product `{81E74C96-CCC8-4F85-82D4-78DF3251A33A}`
reporting `DisplayVersion=0.64.0`. The common Start Menu shortcut still targets
`C:\Program Files\SolidCraft\solidcraft.exe`; Saturn's old per-user directory is
absent. Both executables returned 0.64.0:

```text
CLI_VERSION=solidcraft-cli 0.64.0        CLI_EXIT=0
GUI_VERSION=solidcraft 0.64.0            GUI_EXIT=0
```

Ran the 3 × 4 × 5 mm box STEP round trip in
`C:\Users\halbritt\Downloads\solidcraft-064-verification\`:

```text
RUN_EXIT=0
EVAL_EXIT=0
BODY_COUNT=1
CLOSED=True
VOLUME=60.0
OPEN_SKIPPED=0
STEP_FILE_BYTES=9357
```

The first verification script wrote the JSON with PowerShell's BOM-prefixed
`Set-Content -Encoding UTF8`; the CLI rejected the BOM (`expected value at line
1 column 1`), so the script was rewritten with `UTF8Encoding($false)` and run
again. Installer log remains at `C:\Users\halbritt\Downloads\solidcraft-064-upgrade.log`;
source MSI and checksum are retained on proximal under
`/home/halbritt/.hermes/cache/scratch/solidcraft-064/`.

## SolidCraft 0.62.0 migration completed for Saturn — 2026-12-12

The owner authorized removing the old MSI in Saturn's own session. `query user`
showed Saturn active in console session 1. `Get-Process` found neither
`solidcraft.exe` nor `solidcraft-cli.exe` running, so no application had to be
closed. `WScript.Shell.CreateShortcut` showed that Saturn's user Start Menu
shortcut resolved to `C:\Users\halbritt\AppData\Local\Programs\SolidCraft\solidcraft.exe`.
The common Start Menu shortcut resolved to `C:\Program Files\SolidCraft\solidcraft.exe`.
The loaded Saturn registry hive had no 0.53.0 entry in the checked uninstall or
Installer Products keys. The HKLM uninstall entry still showed 0.53.0.

From elevated `ssh enceladus`, registered and started a task with no triggers
using the logged-in Saturn account's limited interactive token:

```powershell
$action = New-ScheduledTaskAction -Execute 'msiexec.exe' -Argument '/x {331F1A1D-81D8-4AFA-B895-52AFC3849A83} /qn /norestart /L*v C:\Users\Saturn\Downloads\solidcraft-053-uninstall.log'
$principal = New-ScheduledTaskPrincipal -UserId 'ENCELADUS\Saturn' -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName 'solidcraft-053-removal' -TaskPath '\' -Action $action -Principal $principal
Start-ScheduledTask -TaskName 'solidcraft-053-removal' -TaskPath '\'
```

Task Scheduler reported `State=Running; LastTaskResult=267009` and then
`State=Ready; LastTaskResult=0`. `msiexec.exe` exited `0`. The log at
`C:\Users\Saturn\Downloads\solidcraft-053-uninstall.log` recorded
`MSI (c) (F0:88) [10:27:20:665]: MainEngineThread is returning 0`. Unregistered
the task after it completed and verified `RemovalTaskExists=False`.

The MSI removed Saturn's old directory, both 0.53.0 binaries, and his user Start
Menu shortcut. The old product code was absent from the checked Saturn and
machine registry keys, including the HKLM uninstall entry that was present
before the task. The machine-wide product `{07DA07B2-4DAD-4B4F-ACB1-7C6A4C0004F1}`
still reported `DisplayVersion=0.62.0`. The common Start Menu shortcut remained
at `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\SolidCraft.lnk` and
still targeted `C:\Program Files\SolidCraft\solidcraft.exe`.

Both machine-wide executables returned exit code `0`. Used the same 3 × 4 × 5 mm
box fixture as the first upgrade, with a fresh temporary STEP file. The export
and reimport both exited `0`. Output from the verification:

```text
solidcraft-cli 0.62.0
VERSION_EXIT_CODE=0
solidcraft 0.62.0
VERSION_EXIT_CODE=0
RUN_EXIT_CODE=0
EVAL_EXIT_CODE=0
STEP_FILE_BYTES=9357
STEP_READBACK: body_count=1; closed=true; volume_mm3=60; bounds_mm=[0.0,0.0,0.0]-[3.0,4.0,5.0]; open_bodies_skipped=0
STEP_ASSERTION=PASS
```

The transcripts are `saturn-followup-*.txt` under
`/home/halbritt/.hermes/cache/scratch/solidcraft-062/` on proximal. Saturn stayed
signed in and can use the machine-wide installation via the common shortcut.

## SolidCraft 0.53.0 → 0.62.0 attempt; side-by-side installation — 2026-12-12

Owner requested an in-place MSI upgrade, checksum verification and a STEP round
trip, with only one fallback and no reboot, commit or push. No Windows Installer
COM objects were used. Upgrade remains incomplete: 0.62.0 is installed and
verified, but the original 0.53.0 product and binaries remain unchanged.

Downloaded `solidcraft-windows-x64.msi` and `SHA256SUMS.txt` from
[upstream v0.62.0](https://github.com/tangency-labs/solidcraft/releases/tag/v0.62.0)
into `/home/halbritt/.hermes/cache/scratch/solidcraft-062/` on proximal.
The published checksum, Linux MSI hash, and Windows `Get-FileHash -Algorithm
SHA256` all matched:

```text
91875a530c8cb329ecb0377ede0df16b62be884f41985dd1ad045e5253fc7a4f
```

Copied the MSI to
`C:\Users\halbritt\Downloads\solidcraft-windows-x64-0.62.0.msi`.
All remote commands ran through `ssh enceladus` using
`powershell -NoLogo -NoProfile -NonInteractive -EncodedCommand` with UTF-16LE
base64; the administrator elevation check returned `True`.

Baseline under `C:\Users\Saturn\AppData\Local\Programs\SolidCraft`:

| Executable | `--version` output | Bytes | LastWriteTimeUtc |
| --- | --- | ---: | --- |
| solidcraft-cli.exe | `solidcraft-cli 0.53.0` | 326466048 | 2026-12-01T02:46:22Z |
| solidcraft.exe | `solidcraft 0.53.0` | 436427776 | 2026-12-01T02:29:36Z |

Both version calls exited 0; no SolidCraft process was running.

Ran elevated and waited for each installer process to exit:

```powershell
msiexec.exe /i "C:\Users\halbritt\Downloads\solidcraft-windows-x64-0.62.0.msi" /qn /norestart /L*v "C:\Users\halbritt\Downloads\solidcraft-062-upgrade.log"
# Exit: 0
```

The installer selected `ALLUSERS=1` and
`INSTALLFOLDER=C:\Program Files\SolidCraft\`. `FindRelatedProducts` and
`RemoveExistingProducts` completed without removing 0.53.0. Because this left
the original product intact, used the one authorized uninstall-then-install
fallback:

```powershell
msiexec.exe /x {331F1A1D-81D8-4AFA-B895-52AFC3849A83} /qn /norestart /L*v "C:\Users\halbritt\Downloads\solidcraft-062-fallback-uninstall.log"
# Exit: 1605
```

Windows Installer did not recognize the old product in the elevated `halbritt`
execution context. The log tail included:

```text
MSI (s) (38:00) [10:17:04:410]: MainEngineThread is returning 1605
MSI (c) (78:D0) [10:17:04:411]: MainEngineThread is returning 1605
```

Stopped the fallback before its install step; made no further installer
attempts. The last-known-good 0.53.0 binaries, versions, sizes and dates were
verified unchanged afterward. No reboot or sign-out occurred.

Final HKLM uninstall registry evidence (both have empty `InstallLocation`):

```text
ProductCode={331F1A1D-81D8-4AFA-B895-52AFC3849A83}; DisplayVersion=0.53.0; InstallLocation=""
ProductCode={07DA07B2-4DAD-4B4F-ACB1-7C6A4C0004F1}; DisplayVersion=0.62.0; InstallLocation=""
```

New binaries under `C:\Program Files\SolidCraft`:

| Executable | Verbatim `--version` output | Bytes | LastWriteTimeUtc |
| --- | --- | ---: | --- |
| solidcraft-cli.exe | `solidcraft-cli 0.62.0` | 342016 | 2026-12-12T09:37:54Z |
| solidcraft.exe | `solidcraft 0.62.0` | 587360768 | 2026-12-12T10:00:38Z |

Both version calls exited 0. CLI syntax was confirmed using `run --help` and
`eval --help`: `run <script.json> --out <part.step>` and `eval <part.step>`.
Created this UTF-8 JSON script in the owner's Downloads verification directory:

```json
{"commands":[{"command":"solid.box","params":{"length":3,"width":4,"height":5,"body_name":"upgrade_box_3x4x5"}}]}
```

Executed:

```powershell
& 'C:\Program Files\SolidCraft\solidcraft-cli.exe' run 'C:\Users\halbritt\Downloads\solidcraft-062-verification\box-3x4x5.json' --out 'C:\Users\halbritt\Downloads\solidcraft-062-verification\box-3x4x5.step'
& 'C:\Program Files\SolidCraft\solidcraft-cli.exe' eval 'C:\Users\halbritt\Downloads\solidcraft-062-verification\box-3x4x5.step'
```

Both exited 0. Reimported STEP measured one body, `closed: true`,
`volume_mm3: 60.0`, bounds `[0,0,0]` to `[3,4,5]`, six planar faces,
12 edges, eight vertices, one shell, and `open_bodies_skipped: 0`.
STEP size: 9357 bytes. Parsed the actual eval JSON and asserted one closed
body, volume 60 within 1e-9 mm³, and no open bodies skipped:

```text
STEP_ASSERTION=PASS: body_count=1; closed=true; volume_mm3=60; open_bodies_skipped=0
```

Complete verbatim CLI output, baseline, final verification, CLI help,
installer logs, source JSON, STEP and eval JSON are retained on proximal in
`/home/halbritt/.hermes/cache/scratch/solidcraft-062/`. Windows installer logs
remain in `C:\Users\halbritt\Downloads\`, with STEP/script/eval artifacts in
its `solidcraft-062-verification\` subdirectory.

Unresolved: removing/replacing Saturn's original 0.53.0 installation after the
1605 failure requires a separately authorized follow-up; this run exhausted
the permitted fallback. No claim that Saturn's existing launch paths use
0.62.0 has been made.

## Wacom Center login autostart disabled (Saturn) — 2026-09-26

Owner request: Saturn doesn't use Wacom Center. Set `WCAutoStart` to `false` in
`C:\Users\Saturn\AppData\Roaming\WTablet\Wacom_Tablet.{dat,bak}` while
only `halbritt` was logged in. Backups are under
`C:\ProgramData\Infra\wacom-prefs-before-20260926\Saturn\`. Not yet checked
at Saturn's next login.

## Wacom Center login autostart disabled (halbritt) — 2026-09-26

Owner request. Set `WCAutoStart` to `false` in the halbritt Wacom driver prefs,
stopping and restarting `WTabletServicePro` around the edit. The tablet driver
itself is unchanged. After restart, the driver's user processes came back but
`WacomCenterUI` did not. See
[config/startup](config/startup/README.md).

## Tailscale unattended mode — 2026-09-26

After a reboot, the owner logged into the child's account first, and Tailscale
never connected. The Windows client ties the connection to the Windows user who
authenticated it unless unattended mode is on. Ran `tailscale set --unattended`
(client 1.98.9). Verified `ForceDaemon: true`, `WantRunning: true`, and service
`Tailscale` Running/Automatic. Pre-login connection is not yet verified by a
reboot. See [config/tailscale](config/tailscale/README.md).

## Initial record — 2026-09-26

Added host partition from a live SSH probe.
