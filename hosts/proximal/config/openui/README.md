# OpenUI report viewer

Proximal serves agent-authored OpenUI Lang reports at
https://proximal.tail0ecc2e.ts.net:8788/ through the existing Tailscale daemon.
The owner requested a standalone trial on December 4, 2026. The first report
compares modeled speed deltas from the December 1 kayak-10-9 promotion record
at ~/.cache/kayak-10-9/campaigns/k109_rsi_v18_wave/release/logs/promote_apply.json.
Chart units are thousandths of a knot. Table values are in knots.

The upstream checkout is ~/git/openui (thesysdev/openui revision
0532274a577ef606345bdb374074b7f03a8ea72b). install.sh verifies the SHA-512 of
the published 0.2.4 browser bundle matching that revision and installs the
renderer, stylesheet and example under ~/.local/share/openui. Run it as the
owner. Existing user-created reports are preserved. The browser uses local
assets, needs no model credential and has no backend tool or mutation handler.

From this directory on proximal:

```sh
./install.sh
sudo tailscale serve --bg --https=8788 "$HOME/.local/share/openui"
```

For a new version, match packages/browser-bundle/package.json to the published
tarball and update the integrity pin. Check the example table and chart and edit
a report in the live viewer. For UI regression checks serve the installed
directory with a loopback HTTP fixture and use the included UIPass manifest.
The skillpack openui skill documents authoring and the local publish command.
To withdraw the viewer, run `sudo tailscale serve --https=8788 off`.
