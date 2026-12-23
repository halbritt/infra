# Baja 2026 photographic journal

[The journal](https://baja-2026.harm.org/) is public. On December 22, 2026 Pacific time the owner authorized publication after the password-protected review deployment. Edition `55aac976012cc20d` went public unchanged. Anyone who knows the URL can open, download and share the published files. The HTML and response headers request exclusion from search results. That request provides no access control.

The application source is the private [halbritt/baja-2026 repository](https://github.com/halbritt/baja-2026), installed from `~/git/baja-2026`. The editor reads the existing local iCloud replica without writing it. Only cropped, color-managed, stripped delivery files, the HTML and local site assets belong in a release.

## Request path

- The existing wildcard DNS record reaches [cloudflared](../cloudflared/). Exactly `baja-2026.harm.org` routes to `http://127.0.0.1:8885`. No separate DNS record, paid hosting service or ongoing build job is needed.
- The dedicated system service runs the installed Caddy binary. It has no admin listener, no publishing rights, no home access and no access to the iCloud tree. Its account and group are `baja-2026`. The existing general Caddy unit is unrelated.
- Cloudflare terminates HTTPS. The [forwarded scheme](https://developers.cloudflare.com/fundamentals/reference/http-headers/#x-forwarded-proto) triggers an HTTPS redirect on HTTP visits. The origin listens only on IPv4 loopback. The unit has no credential dependency.
- The index uses `private, no-store`. Fingerprinted assets allow a day of private browser caching. The [CDN directives](https://developers.cloudflare.com/cache/concepts/cdn-cache-control/) specify `no-store`. Caddy disables directory browsing by default and the content policy limits resources to this host.

## Installed files

| Source | Path | Owner and mode |
| --- | --- | --- |
| [Caddyfile](Caddyfile) | `/etc/baja-2026/Caddyfile` | root:root 0644 |
| [baja-2026.service](baja-2026.service) | `/etc/systemd/system/baja-2026.service` | root:root 0644 |
| [make-login](make-login) (review rollback only) | `/etc/baja-2026/make-login` | root:root 0700 |
| Inactive review secret | `/etc/baja-2026/review.txt` | root:root 0600 |
| Inactive review verifier | `/etc/baja-2026/review.caddy` | root:root 0600 |
| Publisher output | `/srv/baja-2026/releases/<id>/` | root:baja-2026 0750 directories and 0640 files |
| Atomic link | `/srv/baja-2026/current` | root, points to `releases/<id>` |

Caddy's runtime data goes under `/run/baja-2026` with mode 0700. The private inventory, decisions, cache, full resolution proofs and unpublished material remain outside the document root. The publisher disallows nested symlinks.

## First install or disaster recovery

Run from this subsystem directory. Public installation needs no login files. The old root-only review files on the original host are retained for rollback and inaccessible to the service.

```bash
getent passwd baja-2026 >/dev/null || sudo useradd --system --user-group \
  --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin baja-2026
sudo install -d -m 0755 /etc/baja-2026
sudo install -d -o root -g baja-2026 -m 0750 /srv/baja-2026 /srv/baja-2026/releases
sudo install -m 0644 Caddyfile /etc/baja-2026/Caddyfile
sudo install -m 0644 baja-2026.service /etc/systemd/system/baja-2026.service
sudo caddy validate --config /etc/baja-2026/Caddyfile
sudo systemctl daemon-reload
sudo systemctl enable --now baja-2026.service
curl -sSI http://127.0.0.1:8885/
```

With no release installed expect a 404. Install only a reviewed public build with `./baja publish` from the application checkout. On a new origin without ingress, use `./baja publish --origin-check-only` first, then follow the [tunnel procedure](../cloudflared/README.md) and verify the hostname. Both commands install a publicly readable edition as soon as there is a route to it.

## Update and verify

Normal content updates only need `./baja publish` in the application checkout after building, reviewing and pushing the edition. There is no Caddy or tunnel restart. To change server configuration, validate the canonical candidate, install it and restart only `baja-2026.service`. The service runs validation again before starting.

```bash
systemctl is-active baja-2026.service cloudflared.service
curl -sSI https://baja-2026.harm.org/
curl -sSI http://baja-2026.harm.org/
cd ~/git/baja-2026
./baja audit origin
./baja audit live
./baja browser --where live --all-frames phone desktop tablet
```

Expect 200 with no authentication challenge, a 308 redirect from HTTP, 206 for valid video ranges and 404 for private paths. The anonymous audit verifies SHA-256, media types and caching rules for the entire edition, plus range reads on both encodes. No password is required or sent.

## Rollback or withdraw

A failed post-switch audit rolls back the link. To restore an earlier known-good release manually, first match the ID to a trusted private manifest, verify that its directory exists, and stop concurrent publication. In `/srv/baja-2026` create a new relative symlink to `releases/<previous-id>` and atomically rename it over `current` using `sudo mv -Tf`. Verify with the matching local build. Do not expose the releases parent. For an immediate privacy stop use `sudo systemctl stop baja-2026.service`. To withdraw the route remove only its exact rule in both tunnel files and follow the tunnel install and verification procedure. Leave the wildcard, unrelated routes and the final 404 in place.

Content rollback leaves the site public. To restore a login on this host, stop the service first. Use the Caddyfile and unit together from the [protected deployment](https://github.com/halbritt/infra/commit/a01f75319852079dcd7050d9b61b372e4dc1ceb4), along with the original root-only review files. Restore the files at their documented paths, reload systemd and start the unit. Verify an anonymous 401 on both the index and a media URL. The public audit will correctly reject this state. Never log the review password or verifier. Previously downloaded copies can remain with visitors.
