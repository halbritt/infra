# Tailscale on vna

| Item | Value |
|---|---|
| Package | `tailscale` 1.106.4 (commit `88274021a`) from `https://pkgs.tailscale.com/stable/raspbian trixie main` (`/etc/apt/sources.list.d/tailscale.list`, keyring `/usr/share/keyrings/tailscale-archive-keyring.gpg`); `tailscaled` enabled |
| Join | `sudo tailscale up --hostname=vna --ssh=false`, authorized by the owner in the browser (no auth key stored anywhere) |
| Node | `vna`, MagicDNS `vna.tail0ecc2e.ts.net`, `100.90.97.109`, `fd7a:115c:a1e0::142c:616e`; node key expires 2027-06-05 01:08 UTC |
| Prefs | Tailscale SSH off, no exit node, no advertised routes, does not accept routes (`RouteAll=false`), MagicDNS on |
| Memory | `tailscaled` 26 MB RSS logged out, 32 MB joined, measured 2026-12-06 |

The Raspbian repository is required: its `armhf` build runs on ARMv6. The
Debian `armhf` build does not.

## Verified 2026-12-06

The owner authorized the join in the browser. From proximal, `tailscale ping
vna` answered directly at `192.168.1.228:41641`, and `ssh vna` over MagicDNS
reached the same ED25519 host key as `vna.local`
(`SHA256:5uSjtp4IOrkvb9ykcAASpbT23UcTgWB3+qMk+p0n0e4`).
