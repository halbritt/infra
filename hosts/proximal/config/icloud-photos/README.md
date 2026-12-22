# iCloud Photos on proximal

The owner requested ongoing access for agents on this Linux host. Agents running as
`halbritt` can read originals under `/srv/icloud-photos/YYYY/MM/DD/`. Ignore
`.part` files. Keep any derived files elsewhere. Use ordinary file access without
sudo. Do not upload, publish or share private media without owner authorization.

## Start or renew access

In a private terminal on proximal, run `icloud-photos login`. Only the owner
enters Apple credentials or approves device prompts. The command asks whether
Advanced Data Protection is enabled. Answer yes when applicable and approve
Apple's web access request on a trusted device. Check Settings → your name →
iCloud → Access iCloud Data on the Web if access is denied. ADP can stay enabled.
The command uses the console password provider without a keyring. It checks
a one-item library listing using the saved session before it accepts the
configuration and queues the first copy. Later logins refresh the same account.

Run `icloud-photos status` to check enrollment, the most recent successful copy
and full scan, service result and next scheduled start. An idle oneshot is
normal between runs. While copying it shows as activating. Check
`journalctl -u icloud-photos.service -n 20` for sanitized outcomes. To retry
immediately after resolving a fault, run
`sudo systemctl start --no-block icloud-photos.service`.

The primary library includes videos and the motion part of Live Photos. The
default date layout includes a short asset ID in filenames to reduce collisions.
The first copy and weekly rescans enumerate the library. Hourly runs in between
stop at 200 consecutive existing assets. The timer cannot overlap an active
oneshot. A lock also excludes interactive login. The downloader uses copy mode
and never requests remote deletion, local pruning or edits. Deleting an item
in iCloud leaves the local copy in place. Separate shared libraries need their
own explicit configuration. No photo server or web login endpoint is exposed.

## Installation record

The official [icloudpd v1.36.2 release](https://github.com/icloud-photos-downloader/icloud_photos_downloader/releases/tag/v1.36.2)
provided `icloudpd-1.36.2-linux-amd64`, commit `7c6eb78`, verified SHA-256
`d9bc47de4c2e92a8fe38fec7c7351983168fc121534474ecc7784d4b55702d5d`.
The bundled executable and the local wrapper use the following paths.

| Source | Installed path | Mode |
| --- | --- | --- |
| Verified release executable | `/usr/local/bin/icloudpd` | root 0755 |
| `icloud-photos` | `/usr/local/bin/icloud-photos` | root 0755 |
| `photos.mount` | `/etc/systemd/system/srv-icloud\x2dphotos.mount` | root 0644 |
| `icloud-photos.service` and `icloud-photos.timer` | `/etc/systemd/system/` | root 0644 |
| [Monitoring rules](../observability/prometheus/rules/icloud-photos.rules.yml) | `/etc/victoria-metrics/rules/` and `/etc/prometheus/rules/` | root 0644 |

- System user and private group `icloudpd` use shell `/usr/sbin/nologin`.
  Home `/var/lib/icloudpd` is 0700, owned by that identity. The private
  `session/` directory, `account.json` (0600), lock and status markers stay
  there. The Apple password is only prompted for during login. The account
  identifier can appear in the client's process arguments. The session carries
  authority beyond a local read-only photo view. Keep it private. Administrators
  and agents able to elevate with sudo can bypass these Linux access controls.
- At deployment the root disk was 93% used. SSD1 had 1.7 TiB free. Btrfs
  subvolume `/srv/ssd1/icloud-photos` on that disk is mounted separately by
  UUID and subvolume ID 257. Verify both before reinstalling the mount unit.
  Recreating a subvolume changes its ID. Keep the unmounted target root-owned
  0000. Mount first, then assign the subvolume root to `icloudpd:halbritt`
  with mode 2750. Setgid and umask 0027 give files mode 0640 and directories
  mode 2750. The copy checks free space before starting and every ten seconds
  during transfer, stopping at 200 GiB to protect the Git workspaces on SSD1.
  Short bursts can cross the threshold between checks.
- After installing units, run `sudo systemctl daemon-reload` and
  `sudo systemctl enable --now "$(systemd-escape -p --suffix=mount /srv/icloud-photos)" icloud-photos.timer`.
  The account condition skips scheduled starts before initial enrollment.
  Verify with `systemd-analyze verify --generators=yes` and the installed unit names.
- Validate the rules with `promtool check rules` and reload `vmalert`.
  Existing node_exporter systemd metrics drive the five-minute failed-copy
  and fifteen-minute stopped-timer warnings through Alertmanager to
  `#proximal-alerts`. The alerts contain no account or media information.

To pause, run `sudo systemctl disable --now icloud-photos.timer` followed by
`sudo systemctl stop icloud-photos.service`. For retirement remove the two
installed rule copies, reload vmalert, disable and stop the photo mount,
remove the installed units and executables, and reload systemd. Preserve the
photo subvolume. Handle private session removal and deletion of media only
under explicit owner direction.
