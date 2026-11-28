# proximal/mtc180 - MTC-180 Simulator & Game (`mtc180.harm.org`)

Static Vite/WebGL app served over loopback on `proximal` (`127.0.0.1:8882`) and
exposed publicly at `https://mtc180.harm.org/` via [`../cloudflared/`](../cloudflared/).

## Files -> install paths

| repo file | installed path | notes |
|---|---|---|
| [`Caddyfile`](Caddyfile) | `~/.config/mtc180/Caddyfile` | loopback `:8882`, read-only GET/HEAD, `/healthz` |
| [`mtc180.service`](mtc180.service) | `~/.config/systemd/user/mtc180.service` | systemd `--user` unit serving `~/.local/share/mtc180/current` |
| [`build-site`](build-site) | run from repo | builds clean `HEAD` of `halbritt/mtc180` on SSD3 cache into atomic symlink |

## Deploy / Update

```bash
cd ~/git/infra/hosts/proximal/config
./mtc180/build-site
install -Dm 0644 mtc180/Caddyfile ~/.config/mtc180/Caddyfile
install -Dm 0644 mtc180/mtc180.service ~/.config/systemd/user/mtc180.service
systemctl --user daemon-reload
systemctl --user enable --now mtc180.service
```

## Verify

```bash
curl -fsS http://127.0.0.1:8882/healthz
curl -fsSI https://mtc180.harm.org/
```
