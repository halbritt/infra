# Baja 2026 review site

[The journal](https://baja-2026.harm.org/) is a private family photo story. The owner authorized a protected deployment on December 22, 2026. **Keep the review challenge for the entire host until the owner explicitly authorizes public visibility.** The owner can run `sudo cat /etc/baja-2026/review.txt` in a private terminal on proximal. The account name is `review`. Never put the password, verifier, credentials or private media in Git, logs, tickets or a URL.

The application source is the private [halbritt/baja-2026 repository](https://github.com/halbritt/baja-2026), installed from `~/git/baja-2026`. The editor reads the existing local iCloud replica without writing it. Only cropped, color-managed, stripped delivery files, the HTML and local site assets belong in a release.

## Request path

- The existing wildcard DNS record reaches [cloudflared](../cloudflared/). Exactly `baja-2026.harm.org` routes to `http://127.0.0.1:8885`. No separate DNS record, paid hosting service or ongoing build job is needed.
- The dedicated system service runs the installed Caddy binary. It has no admin listener, no publishing rights, no home access and no access to the iCloud tree. Its account and group are `baja-2026`. The existing general Caddy unit is unrelated.
- Cloudflare terminates HTTPS. The [forwarded scheme](https://developers.cloudflare.com/fundamentals/reference/http-headers/#x-forwarded-proto) triggers an HTTPS redirect before an HTTP visitor receives a login prompt. The origin listens only on IPv4 loopback. The [Caddy login directive](https://caddyserver.com/docs/caddyfile/directives/basic_auth) uses the spelling `basicauth` for the installed 2.6.2 package. Only a bcrypt verifier reaches the service through a systemd credential.
- Every path, including media and byte ranges, requires the review login. The index and challenges use `private, no-store`. Fingerprinted assets allow a day of private browser caching. The [CDN directives](https://developers.cloudflare.com/cache/concepts/cdn-cache-control/) specify `no-store`. Crawling and third-party subresources are disabled. There is no directory browser.

## Installed files

| Source | Path | Owner and mode |
| --- | --- | --- |
| [Caddyfile](Caddyfile) | `/etc/baja-2026/Caddyfile` | root:root 0644 |
| [baja-2026.service](baja-2026.service) | `/etc/systemd/system/baja-2026.service` | root:root 0644 |
| [make-login](make-login) | `/etc/baja-2026/make-login` | root:root 0700 |
| Local review secret | `/etc/baja-2026/review.txt` | root:root 0600 |
| Local verifier | `/etc/baja-2026/review.caddy` | root:root 0600 |
| Publisher output | `/srv/baja-2026/releases/<id>/` | root:baja-2026 0750 directories and 0640 files |
| Atomic link | `/srv/baja-2026/current` | root, points to `releases/<id>` |

Caddy's runtime data goes under `/run/baja-2026` with mode 0700. The private inventory, decisions, cache, full resolution proofs and unpublished material remain outside the document root. The publisher disallows nested symlinks.

## First install or disaster recovery

Run from this subsystem directory. The generator refuses to replace an existing credential. For a restore, use the existing secret and verifier as a pair and skip the generator. Never show the adapted Caddy JSON because it contains the verifier.

```bash
getent passwd baja-2026 >/dev/null || sudo useradd --system --user-group \
  --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin baja-2026
sudo install -d -m 0755 /etc/baja-2026
sudo install -d -o root -g baja-2026 -m 0750 /srv/baja-2026 /srv/baja-2026/releases
sudo install -m 0644 Caddyfile /etc/baja-2026/Caddyfile
sudo install -m 0700 make-login /etc/baja-2026/make-login
sudo install -m 0644 baja-2026.service /etc/systemd/system/baja-2026.service
sudo /etc/baja-2026/make-login
sudo env CREDENTIALS_DIRECTORY=/etc/baja-2026 caddy validate --config /etc/baja-2026/Caddyfile
sudo systemctl daemon-reload
sudo systemctl enable --now baja-2026.service
curl -sSI http://127.0.0.1:8885/
```

Expect a 401 challenge even with no release installed. With a reviewed build run `./baja publish --origin-check-only` from the application checkout **before** installing the hostname in both tunnel configs. The flag limits checks and does not change who can see an installed site. Follow the [tunnel procedure](../cloudflared/README.md) for validation, parity, installation and external checks. During the initial change a temporary second connector carried traffic while the normal service restarted. It was stopped once the normal service had four ready connections.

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

Expect 401 with no credentials, 308 to HTTPS from HTTP, 200 for signed-in files, 206 for valid signed-in video ranges, and 404 for private paths after sign-in. The audit computes SHA-256 of the served bodies and repeats anonymous requests after warming the URLs. It sends the review password only to the fixed HTTPS hostname or loopback endpoint. Never pass it in a command argument.

## Rollback or withdraw

A failed post-switch audit rolls back the link. To restore an earlier known-good release manually, first match the ID to a trusted private manifest, verify that its directory exists, and stop concurrent publication. In `/srv/baja-2026` create a new relative symlink to `releases/<previous-id>` and atomically rename it over `current` using `sudo mv -Tf`. Verify with the matching local build. Do not expose the releases parent. For an immediate privacy stop use `sudo systemctl stop baja-2026.service`. To withdraw the route remove only its exact rule in both tunnel files and follow the tunnel install and verification procedure. Leave the wildcard, unrelated routes and the final 404 in place.
