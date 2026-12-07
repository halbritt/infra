# Tailscale on vna

| Item | Value |
|---|---|
| Package | `tailscale` 1.106.4 (commit `88274021a`) from `https://pkgs.tailscale.com/stable/raspbian trixie main` (`/etc/apt/sources.list.d/tailscale.list`, keyring `/usr/share/keyrings/tailscale-archive-keyring.gpg`); `tailscaled` enabled |
| Join | `sudo tailscale up --hostname=vna --ssh=false`, authorized by the owner in the browser (no auth key stored anywhere) |
| Prefs | Tailscale SSH off, no exit node, no advertised routes |
| Memory | `tailscaled` 26 MB RSS while logged out, measured 2026-12-06 |

The Raspbian repository is required: its `armhf` build runs on ARMv6. The
Debian `armhf` build does not.

## State on 2026-12-06

Installed and running, **not yet joined**. `tailscale up` printed a login link
and the owner had not opened it when this record was written. The node name,
tailnet address and key expiry are recorded here after the join.
