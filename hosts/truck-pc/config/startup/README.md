# Startup cleanup

The owner requested a broad startup audit and updates on 2026-09-15, reporting
severe slowness. They explicitly confirmed the Wacom tablet is no longer used.

## Observations before cleanup

Dell Latitude 7280, i7-7600U (2 cores / 4 logical CPUs), approximately 16 GiB RAM.
Samsung 990 EVO Plus 1 TB SSD reports Healthy; C: has approximately 572 GB free.
A 10-second process CPU-delta sample, normalized across all four logical CPUs,
observed System at 25.8%, Defender at 16.3%, and Dell support processes at roughly
19%. This sample overlapped a Dell SupportAssist update and is not an idle
baseline or proof of the cause of all reported slowness. Wacom services were
running despite the absent tablet.

## Wacom removal

Run [remove-wacom.ps1](remove-wacom.ps1) in an elevated Windows PowerShell session.
This is a one-time recipe transmitted from the canonical repository over SSH.
It uses the registered vendor uninstaller and checks the exit code. Verify
uninstall registration and remaining services afterward; deferred driver removal
may require a later reboot. Reinstall the vendor driver if a tablet returns.

Reference: [Wacom installer arguments](https://developer-docs.wacom.com/docs/icbt/windows/driver-install/installer-arguments/).

## Applied startup decisions — 2026-09-15

The owner explicitly chose: "Make optional helpers manual."

| Component | Decision and reason |
|---|---|
| Wacom Tablet 6.4.13-4 | Uninstalled: tablet no longer exists. Vendor exit 2 means success with reboot required; service and uninstall registration are gone. |
| Dell SupportAssistAgent, DellTechHub, DellClientManagementService | Manual; stop support/analytics work at idle. SupportAssist automatic update task disabled, apps remain available for deliberate maintenance. |
| SamsungMagicianSVC, CMigrationService | Manual; SSD utility and migration tool need not run continuously. Magician scheduled launch disabled. Migration service cannot accept stop requests and remains until reboot. |
| EpsonScanSvc | Manual per owner. Start with `Start-Service EpsonScanSvc` if the scanner app needs it. |
| CoworkVMService | Manual and stopped. Claude's packaged service denies SCM configuration even to SYSTEM, but the registry key grants Administrators full control; changed `Start` from 2 to 3 without changing its ACL. |
| Adobe Creative Cloud / CCXProcess | Removed machine-wide login entries; stopped desktop/cloud helper processes. AdobeUpdateService retained to preserve application updating. |
| Garmin Express | Removed User's minimized login launch. GarminUpdaterTask retained for application updates. |
| Spotify, Roblox | Removed Adam's tray/login launches; applications retained. |
| SSH, Tailscale | Automatic: remote administration must survive logout and reboot. |
| Windows Update, Defender, firewall, browser updaters | Retained: OS and security maintenance. |
| Alps touchpad, Intel graphics/thermal/storage/TPM, Realtek/Waves audio, Thunderbolt | Retained: hardware, power management, audio-jack handling, and platform security. |
| Credential Vault services | Retained: authentication hardware integration. |
| Bonjour, Print Spooler, Windows Image Acquisition | Retained: Apple-device and scanner/printer integration; usage is not disproven by the removed tablet. |
| Cold Turkey service/task | Retained: intentional user-configured blocking software. |
| OneDrive, Zoom, Firefox scheduled updaters | Retained: application updates and sync maintenance. |
| Other Windows automatic services | Retained pending specific evidence of a fault; names and observed states are recorded below. |
| Browser experience/default-browser tasks and Intel status tray | Retained in this pass; no measured contribution established, revisit after an idle baseline. |

The [automatic-service snapshot](automatic-services-after.csv) and
[non-Microsoft scheduled-task snapshot](scheduled-tasks-after.csv) enumerate the
remaining surface. These are observations, not instructions to re-enable services.
Claude's user StartupTask was already disabled (`State=0`).

Apply [manual-helpers.ps1](manual-helpers.ps1) in elevated PowerShell. It preserves
the first rollback snapshot at `C:\ProgramData\Infra\startup-before-20260915.json`
and can resume after a partial failure. Apply [manual-cowork.ps1](manual-cowork.ps1)
separately; its original registry setting is saved alongside the snapshot.
Canonical scripts are transmitted over SSH; installed working copies live under
`C:\ProgramData\Infra\`. Run [restore-helpers.ps1](restore-helpers.ps1) to restore
the recorded startup choices. Already closed tray processes return at next login
or when their application is launched.

Application upgrades can restore vendor startup entries or packaged-service
settings. Recheck and reapply this policy after upgrades. Manual services can be
started with `Start-Service SERVICE_NAME` from administrator PowerShell.

## First post-restart verification — 2026-09-15

After the owner-approved restart, all seven optional services were Manual and
Stopped, including CMigrationService. The Dell and Samsung launch tasks stayed
disabled. SSH and Tailscale were Automatic and Running before anyone logged in.
Wacom remained absent from installed-program registration. This verifies service
startup behavior; a desktop-login check and a settled CPU sample are separate
observations.

Windows' built-in `WacomPen` serial HID driver remains Manual and Stopped. Its
file metadata identifies Microsoft Corporation, version 10.0.19041.1. It is
separate from the removed vendor tablet package and contributes no running helper.

## Performance evidence limits

These changes remove owner-rejected startup work. A numerical speedup is not yet
established: the first measurement overlapped updates, and there is no controlled
before/after desktop workload. After the second restart and installer completion,
a [30-sample CPU observation](postboot-cpu-sample-20260915.json) at the login screen
averaged **2.12%** CPU, with a **26.81%** peak. Defender averaged approximately
1.46% across the four logical CPUs; the diagnostic PowerShell process used 0.59%.
The optional vendor helpers were absent. This establishes low background load in
that logged-out sample; it does not quantify desktop responsiveness after login.

Doctrine packet `pkt-e3f8ab89966107b9`, SHA-256
`e3f8ab89966107b9aadce75b8f31ce223c33a5cf93f5dc6d8a571d9b2ef1f98c`,
used `performance-profile-causal-bottleneck`, `performance-metric-semantics`, and
`universal-preserve-behavior-by-default`. Validated release commit
`d3e0c0d4ccd1920b2e045c156f1cf0db4fc5f04f`, corpus `corpus-2026-07-12-a11702cc9217`,
doctrine `doctrine-f6bbb5196a3f8bf9`, retriever `retriever-ec995ecdd083b2c8`.
Source locators: *100 Go Mistakes*, chapter 12, "Not using Go diagnostics tooling";
*Designing Data-Intensive Applications* (2nd ed.), chapter 2, "Average, Median,
and Percentiles"; *Efficient Go*, chapter 3, "Functionality Phase".
Its recommendation ceiling did not grant operational authority; the owner's
explicit cleanup/manual-start instructions did. Unmet benchmark, repetition,
causal attribution, and numeric-target obligations preclude a performance claim.
They are nonmaterial to the narrower owner-selected startup-policy change.
Stop before unapproved reboot, hardware/firmware changes, or loss of remote access.

## On-demand desktop policy, December 18, 2026

The owner wants the two-core laptop available for Windows applications with
minimal idle memory use. The earlier seven optional services were already
stopped. The logged-in sample showed 58 MiB private bytes for Tailscale's UI,
33 MiB for the Intel status icon, and 31 MiB for the Intel graphics control
service. These are individual process observations. Chrome was open in the
first sample, so a comparison against the login screen would overstate savings.

Apply [on-demand.ps1](on-demand.ps1) in elevated Windows PowerShell after
the September policy. It saves the original settings in
`C:\ProgramData\Infra\on-demand-before-20261218.json`. Run the installed
`C:\ProgramData\Infra\on-demand.ps1 -Restore` to reverse this layer. The
restore and reapplication were exercised during maintenance.

- Keep the Tailscale service automatic and unattended. Save its Common Startup
  shortcut alongside the snapshot and leave the UI available from Start.
- Stop Intel Graphics Command Center's helper and Bonjour and set them to
  Manual. Use `Start-Service igccservice` for graphics settings or
  `Start-Service 'Bonjour Service'` if device discovery needs it.
- Skip the Realtek control panel and Intel status icon at login. Retain the
  audio driver, jack detection, graphics driver and management engine services.
- Disable Chrome and [Edge background mode](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-policies/BackgroundModeEnabled),
  [Edge startup boost](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-policies/StartupBoostEnabled)
  and keep Windows taskbar feeds off. Disable three Google Platform Experience
  Helper tasks and the Firefox Default Browser Agent. Keep browser updates enabled.
- Keep Cold Turkey, Defender, firewall profiles, Windows Update, SSH and storage,
  thermal, touchpad and serial drivers available. No memory cleaner or resident
  optimization program is installed.

## Removing bundled software, December 18, 2026

The owner requested removal of bloatware. [remove-extras.ps1](remove-extras.ps1)
defaults to inventory. It uses an exact list so it can leave the touchpad,
serial and audio drivers, Intel hardware components, browser, WebView2,
frameworks, Store, WinGet, Defender and servicing tools installed. Keep
operator applications such as FORScan, Dynojet Power Core, StnFirmwareUpdater,
Fleetmap, Garmin Express, iMazing, scanner tools and creative applications.
Keep existing mail, chat, notes and media data. No user profile cleanup.

Run from elevated Windows PowerShell after the system and application installers
finish. Save the inventory before removal at
`C:\ProgramData\Infra\extras-before-20261218.json` on the laptop.

- `-Mode Desktop` runs the Dell recovery plug-in bundle before SupportAssist.
  It also removes PC Health Check, Samsung Magician (including migration
  service) and the standalone Copilot client. The new Windows RE partition
  is separate from the Dell plug-in.
- `-Mode Store` removes the selected provisioned packages for new logins
  and their removable registrations for existing users. It leaves protected
  components such as XboxGameCallableUI alone.
- Run inventory again to identify anything left. After uninstalling, the
  September scripts skip absent services and scheduled tasks. Their rollback
  restores startup settings for installed components only. Reinstall a
  removed app from its publisher or Microsoft Store if needed. Uninstalling
  can discard app settings.

The December maintenance log supersedes September's installed software list.

Both cleanup modes returned 0 on a repeat run. Inventory showed no remaining
target desktop registrations, installed Store packages or provisioned copies.
The desktop Copilot uninstaller initially returned 19. Its executable and
uninstall registration were gone. The script accepts this result only if
both are absent. The remaining disabled Dell AutoUpdate task referred to a
missing installer and service. Saved its XML to the host before removal.

Removed 22 distinct preinstalled Store app names, of which 21 were provisioned.
They included the Dell front end, Copilot, Cortana, Solitaire, removable Xbox
apps, Phone Link and its companion, the unused new Outlook app, tips, weather,
Mixed Reality, 3D Viewer, Wallet, Feedback Hub, Maps, Get Help and Dev Home.
The original Mail and Skype packages had local data and were retained.

### Login screen measurements

[Three 30-second samples](postboot-samples-20261218.json) used the total
processor time and available memory counters once per second. With no desktop
session, CPU averaged 49.16% during post-update work and 32.36% during a second
sample that included .NET compilation. After the .NET tasks exited, CPU averaged
1.00% with a 6.51% peak. Available memory averaged 13,827 MiB of 16,265 MiB
visible to Windows. These measurements describe the login screen. They do not
measure an interactive workload or establish a before-and-after speedup.
