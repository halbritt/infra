# Windows updates

## September 15, 2026

The September maintenance ended on build **19045.7725** after two restarts
and 11 application upgrades. WinRE was disabled and its partition was too
small. The [December maintenance](#december-18-2026-maintenance) addressed
those findings.

The owner requested software updates on 2026-09-15, including FORScan explicitly.
The initial Windows version was 22H2, build 19045.6396. Defender was enabled with
current signatures, but the newest installed OS hotfix date was September 2025.

[windows-update.ps1](windows-update.ps1) is installed at
`C:\ProgramData\Infra\windows-update.ps1` and run by the temporary SYSTEM task
`InfraWindowsUpdates-20260915`. It installs applicable, non-hidden software
updates offered by the configured Windows Update service, records each result at
`C:\ProgramData\Infra\windows-update-result.json`, and never initiates a reboot.
Remove the temporary task after it completes. Preserve the result locally.

The script accepts EULAs for offered updates under the owner's update instruction.
It does not select driver or firmware updates. Recheck offered updates after a
later authorized reboot; this first scan can be limited by pending prerequisites.

## FORScan in September

The official [download page](https://forscan.org/download.html) lists Windows
2.3.71, released 2026-05-08. Initial installed registration already reports
`2.3.71.release`. The executable is present at
`C:\Program Files (x86)\FORScan\FORScan.exe` but has no FileVersion or
ProductVersion resource. Installed registration matches the current public
release; there is no newer public installer to apply. No vehicle connection or
license changes were made.

## WinGet over SSH

WinGet 1.29.290 exists, but source refresh under the OpenSSH session failed:
`A specified logon session does not exist. It may already have been terminated.`
This is a package-source/session failure, not evidence that every app is current.
An elevated task with `LogonType Interactive` under the already logged-in `User`
account successfully refreshed the source and found 13 upgrades. No password is
stored in the task. Use that context for [application-updates.ps1](application-updates.ps1),
installed as `C:\ProgramData\Infra\application-updates.ps1` and run with the
temporary task `InfraApplicationUpdates-20260915` once Windows Update finishes.

The application recipe selects 11 observed upgrades (Creative Cloud, calibre,
Claude, Garmin Express, four VC++ runtimes, PC Health Check, and two Windows App
Runtime versions). The two .NET upgrades are handled by Windows Update. Each
WinGet result is recorded in `C:\ProgramData\Infra\application-update-result.json`
with detailed output in `application-update-log.txt`. A nonzero package result
requires inspection; completion of the loop is not proof that every upgrade worked.

Recheck vendor startup choices after installing. The task does not request a
reboot. Remove maintenance tasks after their recorded result has been inspected.

## Windows Update result — 2026-09-15

All six offered updates reported `ResultCode=2` (succeeded), `HResult=0`; the
aggregate result requires a reboot. [Per-update evidence](windows-update-result-20260915.json)
records KB5066747, KB5126106, KB5126104, Defender platform KB4052623, MRT KB890830,
and Windows cumulative KB5066791. The temporary Windows Update task was removed.

During cumulative-update processing, CBS logged missing `prjflt.sys` and
`0x800f0984`. Servicing subsequently succeeded without a separate repair attempt;
that intermediate log entry alone did not justify an additional DISM operation.
Defender platform now reports 4.18.26080.3 with real-time protection enabled.

The OS cumulative update offered was from October 2025. This does not establish
that Windows has current 2026 OS security patches. After reboot, rescan and check
Extended Security Updates enrollment. The observed licensing query returned the
active Windows Professional retail license and no active ESU product. Microsoft's
[Windows 10 release information](https://learn.microsoft.com/en-us/windows/release-health/release-information)
explains the distinction between the final standard updates and ESU updates.

## Runtime installer observation

While updating Windows App Runtime 1.7, an older bootstrapper remained at
`C:\Windows\SystemTemp\SupportAssistAgent\windowsappruntimeinstall-x64.exe`.
It had started at 16:51 local time, before the application-update batch, and its
SupportAssist parent was gone. After verifying that exact path and absent parent,
terminated only that orphaned process (PID 15064). The WinGet-owned runtime
installer was left running. This observation did not by itself prove which
process owned the deployment queue.

## Application result before restart — 2026-09-15

Nine installers returned exit 0: Creative Cloud, calibre, Claude, Garmin Express,
both VC++ 2013 architectures, both current VC++ v14 architectures, and PC Health
Check. [The saved result](application-update-result-20260915.json) preserves those
outcomes. Windows App Runtime 1.7 remained queued in AppX deployment, and 1.8 had
not started. No failure code identified the cause of that queue.

Stopped the temporary update task and its verified WinGet/runtime client
processes, preserved the successful results, and removed the task. Windows
deployment services were left running. Reapplied the manual-start policy because
the Garmin upgrade recreated its login entry. The result is `PausedForRestart`;
the two runtime upgrades are still pending.

After an owner-approved reboot, use the same elevated Interactive scheduled-task
context to run `C:\ProgramData\Infra\application-updates.ps1 -Resume` with
PowerShell's process-local `-ExecutionPolicy Bypass`. Resume retains recorded
successes and retries only the packages without an exit-0 result. Inspect any
nonzero result, including an already-current package, before declaring completion.
Then recheck startup policy, remove the temporary task, rescan Windows Update,
and verify Tailscale and SSH after boot. Two existing logged-in user sessions
require coordination before restarting to avoid discarding unsaved work.

## Approved restart and follow-up — 2026-09-15

The owner confirmed work was saved and approved restart. Windows booted at
17:43:44 local time into build 19045.6456. Tailscale and passwordless SSH started
before an interactive login; all seven optional services were Manual and Stopped.
Both disabled vendor tasks stayed disabled. Defender real-time protection and
all three firewall profiles remained enabled.

The next successful Windows Update scan offered September 2026 updates
KB5126146, KB5127070, and KB5122878. This supersedes the earlier concern that the
October 2025 cumulative update might be the last available: completing that
prerequisite exposed the current updates. The retail-license query alone did not
establish the machine's update eligibility.

WinGet source reads now work over SSH. Its upgrade inventory lists only Runtime
1.8, but Runtime 1.7 still has mismatched architectures: x64 7000.785.2325.0 and
x86 7000.676.1651.0. Use [runtime-updates.ps1](runtime-updates.ps1) for these two
remaining packages after Windows Update finishes. It runs Microsoft's complete
installers for 1.7.9 and 1.8.10, verifies their published hashes and Microsoft
signatures, and checks both x86 and x64 framework registrations before recording
success. Existing application outcomes are preserved. Installed path:
`C:\ProgramData\Infra\runtime-updates.ps1`; run in elevated PowerShell with
process-local `-ExecutionPolicy Bypass`.

Installer provenance: Microsoft WinGet manifests for
[1.7.9](https://github.com/microsoft/winget-pkgs/blob/master/manifests/m/Microsoft/WindowsAppRuntime/1/7/1.7.9/Microsoft.WindowsAppRuntime.1.7.installer.yaml)
and [1.8.10](https://github.com/microsoft/winget-pkgs/blob/master/manifests/m/Microsoft/WindowsAppRuntime/1/8/1.8.10/Microsoft.WindowsAppRuntime.1.8.installer.yaml).
Microsoft's [deployment guide](https://learn.microsoft.com/en-us/windows/apps/windows-app-sdk/deploy-unpackaged-apps)
documents the installer and architecture requirements.

All three September updates subsequently returned `ResultCode=2`, `HResult=0`,
with another restart required; see [second-pass results](windows-update-second-pass-20260915.json).
Removed the completed task. No interactive sessions had returned, so the second
restart continued the owner's approved maintenance window.

## Final verification — 2026-09-15

The second boot completed at 18:00:42 local time with build **19045.7725**, matching
September's KB5122878. Tailscale and key-authenticated SSH survived both restarts.
[Post-boot evidence](postboot-verification-20260915.json) records enabled Defender
and firewall profiles, seven stopped manual services, and disabled vendor tasks.
All temporary Infra maintenance tasks were removed after their results were saved.
The [final scan](windows-update-final-scan-20260915.json) shows no CBS or Windows
Update restart flag and only the recovery update below still offered.

[Final application results](application-update-final-20260915.json) contain all
11 successful installer exits. Runtime 1.7.9 now has healthy x86 and x64 frameworks
at 7000.785.2325.0; Runtime 1.8.10 has both at 8000.921.1539.0. WinGet's final
upgrade query lists no available upgrade. Older framework registrations can
remain for dependent applications; they were not forcibly removed.

## Remaining recovery issue

Windows Update re-offered KB5127070 after reporting success. One bounded retry
also [reported success without a reboot](windows-recovery-retry-20260915.json),
but the recovery image itself remains at build 19041.6094, modified 2025-09-25.
Do not equate this update's success result with a patched recovery image.

`reagentc /info` reports Disabled, including after the update task finished.
Disk 0 partition 4 is a 560,623,616-byte recovery partition with only 22,634,496
bytes free. Its existing `Recovery\WindowsRE\winre.wim` is 519,130,902 bytes.
Microsoft's [KB5127070 instructions](https://support.microsoft.com/en-us/servicing/os/windows/winre/2026/09/kb5127070-windows-10-22h2-standalone-exe)
require 250 MB free and a resulting WinRE version of at least 19041.7722.

The registration also refers to offset 253,496,918,016, while the current recovery
partition starts at 999,644,241,920. C: ends at 899,624,768,000, leaving about
100 GB unallocated before recovery. These facts suggest stale registration after
a disk-layout change; the cause and timing were not established. A separate
repair should preserve the existing recovery image, correct the registration,
and provide sufficient recovery space before retrying this update. No partition,
boot configuration, or recovery registration was changed in this maintenance pass.

## December 18, 2026 maintenance

The owner authorized software updates, restarts after saving work and WinRE
repair while retaining the old partition. At intake the OS was still on
19045.7725, Defender intelligence was dated September 21 and the machine was
on AC. The September evidence above describes the previous maintenance window.

### Recovery repair

`reagentc /info` showed Disabled. ReAgent.xml still named offset 253496918016.
The actual recovery volume at 999644241920 had 22,634,496 bytes free.
[Microsoft KB5137348](https://support.microsoft.com/en-us/servicing/os/windows/winre/2026/12/kb5137348-windows-10-21h2-22h2-standalone-exe)
requires 250 MB free and a resulting image of at least 10.0.19041.7940.

1. Saved `bcdedit /export`, the original ReAgent.xml and partition metadata
   under `C:\ProgramData\Infra\Recovery-20261218` with access restricted to
   Administrators and SYSTEM. Temporarily mounted the old volume under that
   directory with mountvol, copied winre.wim and boot.sdi to `original` with
   robocopy, compared source and backup SHA-256 and removed the mount point.
   DISM confirmed x64 Windows RE 10.0.19041.6094.
2. Ran [the one-time repair](repair-winre-20261218.ps1) from
   `C:\ProgramData\Infra`. It refuses a changed layout. A new 2 GiB NTFS
   volume at offset 997496717312 occupies the end of the unallocated gap.
   The OS and old recovery partition retained their offsets and sizes.
   The script verifies the new image and uses [REAgentC](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/reagentc-command-line-options)
   and the [Microsoft GPT recovery attributes](https://support.microsoft.com/en-us/topic/kb5028997-instructions-to-manually-resize-your-partition-to-install-the-winre-update-400faa27-9343-461c-ada9-24c8229763bf).
3. DiskPart reported the new partition hidden and required, with GPT attributes
   0x8000000000000001. REAgentC reported Enabled on the new partition, with
   1,608,486,912 bytes free before servicing. Identify the volume by offset
   after reboot because partition numbers can change.
4. For recovery from an unsuccessful registration, check the live layout,
   preserve both images and use REAgentC to point to a verified copy. Do not
   restore the stale offset or rerun the partition creation step.

### Applications

Installed [FORScan 2.3.73](https://forscan.org/download.html) from the vendor
over 2.3.71. The installer had valid Authenticode status and SHA-256
`793ef10084b7a63d43a2bae8af9e2214b2ea16f151a877c672f4558dffe93e71`.
Inno Setup returned 0 and registration reported 2.3.73.release. Closed only
the installer-launched session 0 instance. No vehicle connection was made.
[Fleetmap](../fleetmap/README.md) was installed separately.

WinGet source refresh failed in the SSH logon. The elevated interactive
`halbritt` task refreshed it and found 14 upgrades. Windows Update covers the
two .NET runtimes. Run [application-updates.ps1](application-updates.ps1)
as `C:\ProgramData\Infra\application-updates-20261218.ps1 -Batch 20261218`
after Windows Update in that same interactive context. Results go to
`application-update-20261218.json`. Confirm LAN SSH first since Tailscale
updates last. Check the final inventory and startup policy again after updates.

### December installation results

[Windows Update](windows-update-result-20261218.json) returned result 2 and
HRESULT 0 for all seven items. The Microsoft removal tool finished with code 0
and no infection found. After KB5137348, DISM read 10.0.19041.7940 from the
active 694,731,000-byte recovery image. The volume had 1,432,883,200 bytes free.

The initial interactive task ended while waiting for Windows Update, before
starting a package. Relaunched the application script once servicing ended.
The [WinGet batch](application-update-20261218.json) returned exit 1. Eight
installer exits were zero and the following checks resolved four exceptions.

| Package | Result |
|---|---|
| Chrome | 159.0.8154.113 |
| Edge | WinGet rejected the installer type. Installed the [Microsoft stable x64 MSI](https://edgeupdates.microsoft.com/api/products?view=enterprise) in place, exit 0, registration 159.0.4402.72. SHA-256 `72e4456828bf437f9976329fe8fd05d3c9b34f0f528f471dc12c4118827902d5`. |
| VC++ v14 | Both architectures 14.52.37029.0 |
| Windows App Runtime 1.8 and 2 | WinGet reported no newer version for either. During the Store refresh x86 and x64 were already healthy at 8000.994.2142.0 and 2.7.2.0 respectively. |
| Garmin Express | 7.29.1 was machine-wide. WinGet rejected the new per-user scope. Installed [Garmin's signed executable](https://download.garmin.com/omt/express/GarminExpress.exe) with `--silent` under the standard user token. SHA-256 `09ddcd77fb02195b98c5a24a9d73f14048614c6833e7958427c960a35e538846`. Verified 8.0.2 and shortcuts under the owner's profile. |
| iMazing | 3.7.1.0, mobile device installer reported successful integrity check |
| calibre | 9.21.0 |
| Creative Cloud | 6.11.1.1.9, reapplied login cleanup |
| Claude | 19.28495.1.0, startup task state 0 and Cowork manual |
| Tailscale | 1.106.6, unattended mode preserved. Reapplied tray policy to the new shortcut. |

Exported the three Garmin and ANT driver packages with PnPUtil before removing
the superseded 7.29.1 bundle using its registered quiet uninstaller. The
uninstaller also removed those drivers. Restored them from the local signed
exports under `Recovery-20261218\garmin-drivers` using `pnputil /add-driver`.
The driver store showed Garmin 2.3.1.0, Dynastream 1.2.40.201 and Silicon Labs
3.1.0.0 again. Garmin 8 is installed for `halbritt` only.

The final interactive `winget upgrade --source winget` query exited 0 with no
matching packages. This covers packages tracked by that source. No firmware
updates or device programming were performed.

### December reboot and rescan

Rebooted once with the owner's approval. The new boot at 23:23:42 local
time reported 19045.7943 and KB5143583. The 2 GiB WinRE volume was now
partition 4 and the original volume was 5. REAgentC pointed to partition 4.
DISM still read build 7940. Did not boot into recovery. The first rescan
offered only newer Defender intelligence. MpCmdRun updated to 1.467.70.0,
then an online Windows Update scan for applicable non-hidden software
returned result 2 and zero updates. Both reboot flags were clear.
