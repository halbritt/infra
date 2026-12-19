# Host notes

## Initial observation — 2026-09-15

The owner requested Tailscale setup over the newly enabled Windows OpenSSH server.
SSH to `User@192.168.1.116` reported hostname `USERPAS-GBB8OPO`, Windows 10 Pro
build 19045, 64-bit, and an elevated administrator session. `sshd` was running
with automatic startup. No Tailscale service or default-path executable existed.

The resource name follows the observed hostname; no Windows rename was requested.
The supplied SSH password remains outside Git on the operator host.

## Identity change and power diagnosis — 2026-09-16

The owner requested `truck-pc` for the computer, `halbritt` for the existing `User`
login, and Heath Albritton for its display name.

### Power and sleep diagnosis
On 2026-09-16 when the laptop reconnected, inspection of Windows power/shutdown
event logs confirmed the earlier unreachable state was standard idle sleep, not a
hardware fault or crash:
- Active power plan is Balanced with 30-minute idle sleep on AC (`STANDBYIDLE` 1800s).
- Event logs show clean sleep entry (Kernel-Power Event 42) at 2026-09-15 18:31:16,
  exactly 30 minutes after post-update boot (18:00:42).
- Zero unexpected shutdowns (Event 6008) and zero Kernel-Power crash events (Event 41)
  in the 7-day log history.
- The system resumed normally from low power (Event 107 / Power-Troubleshooter Event 1)
  at 2026-09-16 11:18:59 on console activity.

### Live application and verification
- Copied canonical recipe `config/identity/rename.ps1` to `C:\ProgramData\Infra\rename.ps1`
  after Windows AST parser check passed with 0 errors.
- Executed `rename.ps1`: saved non-secret identity snapshot to
  `C:\ProgramData\Infra\identity-before-20260915.json`, staged computer rename `truck-pc`,
  updated Tailscale node name to `truck-pc`, and renamed local user `User` to `halbritt`
  (display name Heath Albritton).
- Account SID `S-1-5-21-1644079127-1291031853-2162120719-1002`, profile `C:\Users\User`,
  files, permissions, and administrator membership were preserved.
- Verified key-authenticated SSH as `halbritt@100.121.157.17` prior to restart.
- Initiated reboot and verified:
  - Hostname is `truck-pc`.
  - SSH login is `halbritt` with full name `Heath Albritton`.
  - Both `sshd` and `Tailscale` returned running automatically before login.
  - Tailscale DNS `truck-pc.tail0ecc2e.ts.net` is active and reachable over SSH.

### SSH key pair installation
Installed owner's ED25519 SSH key pair from proximal `~/.ssh/` to `C:\Users\User\.ssh/`
with strict ACLs restricted to `halbritt`, `SYSTEM`, and `Administrators`:
- Private key `id_ed25519` and public key `id_ed25519.pub` placed in `C:\Users\User\.ssh/`.
- `authorized_keys` and `C:\ProgramData\ssh\administrators_authorized_keys` updated.
- Proximal `~/.ssh/authorized_keys` updated and outgoing SSH from `truck-pc` to
  `proximal` verified with key authentication.
- Client alias configured in `~/.ssh/config.d/truck-pc` on proximal.

### Power policy: disable sleep on AC
The owner requested disabling sleep on AC power on 2026-09-16 to keep `truck-pc`
consistently reachable for remote SSH and Tailscale administration. When the request
arrived, the laptop had returned to idle sleep ~30 minutes after prior maintenance.
Upon host wake at 16:00 local time:
- Backed up initial power configuration to `C:\ProgramData\Infra\power-before-20260916.json`
  (AC standby 1800s, AC hibernate 10800s).
- Executed `config/power/set-power.ps1`: set `standby-timeout-ac 0` and `hibernate-timeout-ac 0`.
- Verified live settings: `Current AC Power Setting Index` is `0x00000000` (disabled)
  for both standby and hibernate. Battery/DC settings were retained (`STANDBYIDLE` 900s /
  15 min, `HIBERNATEIDLE` 10800s / 3 hours).

## Windows application laptop, December 18, 2026

The owner asked for an updated machine with Fleetmap, minimal idle software
and removal of bloatware. The owner confirmed work was saved, approved
restarts, and agreed to repair WinRE while retaining the old volume.

- Use [Fleetmap](config/fleetmap/README.md) from the desktop or Start menu.
  The interactive test opened the window, checked the local service and
  closed the app. The backend exited too. No radio or vehicle was used
  for testing.
- The [maintenance record](config/updates/README.md#december-18-2026-maintenance)
  covers Windows, recovery, Defender, FORScan and application installations.
  WinRE now uses the 2 GiB volume at offset 997496717312, numbered 4 after
  reboot. The original volume at 999644241920 is now number 5. Leave it intact.
- The [startup record](config/startup/README.md#on-demand-desktop-policy-december-18-2026)
  covers cleanup, rollback and the remaining intentional services. Recheck
  vendor tasks and the common Tailscale shortcut after future updates.
