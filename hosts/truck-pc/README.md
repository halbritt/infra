# truck-pc

Dell Latitude 7280 running Windows 10 Pro for Windows applications, including
FORScan and Fleetmap. Keep optional helpers off at login. Preserve hardware
drivers, security updates, Cold Turkey, and unattended remote access.

From proximal use `ssh truck-pc` over Tailscale (`100.121.157.17`,
`truck-pc.tail0ecc2e.ts.net`). The LAN fallback on December 18 was
`ssh halbritt@192.168.1.116`. The [account rename](config/identity/README.md)
preserved the Windows profile directory `C:\Users\User`.

- [Machine metadata](machine.yaml)
- [Operational notes](notes.md)
- [Changelog](CHANGELOG.md)
- [Tailscale installation and verification](config/tailscale/README.md)
- [SSH key and service record](config/ssh/README.md)
- [Startup audit and rollback](config/startup/README.md)
- [Updates](config/updates/README.md)
- [Fleetmap](config/fleetmap/README.md)
