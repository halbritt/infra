# Proximal SSH client

Install `archon` as `~/.ssh/config.d/archon` with mode 0600.
`ssh archon` uses Tailscale. `ssh archon-lan` resolves `archon.local` on
the LAN so the alias follows Wi-Fi lease changes. Both use the same pinned
host identity. Verify the LAN route with
`ssh -o StrictHostKeyChecking=yes archon-lan 'hostname; printenv SSH_CONNECTION'`.
