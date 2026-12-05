# rsp-frank-bridge: Frank's voice tunnel

The owner supplied `tunnel_6b1330d3f1d481918b4e101f954e9443` on 2026-12-04 for the ReSpeaker
voice assistant's direct path to Frank (the owner's ChatGPT Dot). It is separate from the
Cairn messaging tunnel ([`../cairn/frank-tunnel.md`](../cairn/frank-tunnel.md)) so that it can
be switched off alone and has its own plugin with one tool and one event.

```text
rsp-hub --Unix socket--> rsp-frank-bridge --signed HTTPS POST to ChatGPT's callback--> Frank
rsp-hub <--same socket-- rsp-frank-bridge <--answer tool, through the OpenAI tunnel--- Frank
```

The bridge is `hub/rsp-frank-bridge` in `~/git/respeaker-core-v2-revival` (public repository
`halbritt/respeaker-core-v2-revival`). Its design, protocol, retention and tests are in that
repository's `hub/rsp-frank-bridge.md`. It is one standard-library Python file, run as the
tunnel client's stdio child. It opens no network port; the tunnel client dials out, and the
bridge's only network traffic is the HTTPS POST to the callback ChatGPT gives at subscribe time.
The person's words and Frank's answer are held in memory only until the request ends.

## Installed files

| Source | Installed location |
| --- | --- |
| `hub/rsp-frank-bridge` in the respeaker repository | `~/.local/bin/rsp-frank-bridge` (0755) |
| `rsp-frank-bridge.yaml` | `~/.config/tunnel-client/rsp-frank-bridge.yaml` (0600) |
| `bridge-settings.conf` | `~/.config/rsp-frank-bridge/env` (0600, directory 0700) |
| `rsp-frank-bridge-tunnel.service` | `~/.config/systemd/user/rsp-frank-bridge-tunnel.service` |

The profile references the existing OpenAI runtime key file
`~/.config/missive/openai-tunnel-key`, shared with the other tunnels; the key is not copied here.
The bridge keeps its subscriptions (id, callback URL, signing secrets, times) in
`~/.local/state/rsp-frank-bridge/` (0700). That directory holds callback credentials: do not
print or copy its contents. The hub's socket is `$XDG_RUNTIME_DIR/rsp-frank-bridge/hub.sock`
(directory 0700, socket 0600); both ends check that the peer is the same user.

Installed 2026-12-04 13:31 PST from respeaker commit `5b5d5f3` (SHA-256 `a8e5c777…`). Replaced
2026-12-04 21:49 PST from respeaker commit `57fb985` (RESPEAKER-54: Frank's `speak` tool, the
hub's attending connection, `re` on a reply); the installed bridge's SHA-256 is
`22ff68a8…f64992`. Replaced again 2026-12-04 22:25 PST from respeaker commit `ff2d717`
(RESPEAKER-57: one sentence on `speak` and `re` in the initialize instructions); the installed
bridge's SHA-256 is `886d4cac873540950bbcc4ea9d6f7bb5d615fe74288656d1754237802b2611b7`. The
subscription survived both restarts. `speak` does nothing until `HUB_FRANK_START=1` is set for rsp-hub. Tunnel client
`0.0.20+c2144b0904980bcbae2636cdca4f4167e9818e0b`.

## Install and operate

```sh
install -Dm755 ~/git/respeaker-core-v2-revival/hub/rsp-frank-bridge ~/.local/bin/rsp-frank-bridge
install -Dm600 rsp-frank-bridge.yaml ~/.config/tunnel-client/rsp-frank-bridge.yaml
install -d -m700 ~/.config/rsp-frank-bridge
install -m600 bridge-settings.conf ~/.config/rsp-frank-bridge/env
install -Dm644 rsp-frank-bridge-tunnel.service ~/.config/systemd/user/rsp-frank-bridge-tunnel.service
systemctl --user daemon-reload
systemctl --user enable --now rsp-frank-bridge-tunnel.service
tunnel-client health --url-file ~/.local/state/tunnel-client/rsp-frank-bridge-health.url \
  --require-control-plane-poll --json
journalctl --user -u rsp-frank-bridge-tunnel -o cat | grep '^rsp-frank-bridge:'
```

The first control-plane poll is a long poll: the health check reports
`no successful control-plane poll observed` for about 30 s after a start, then `ok`.
The bridge's own lines are the non-JSON lines in the journal and begin `rsp-frank-bridge:`.
After a start it logs `waiting for ChatGPT and the hub; …` with the subscription state.
`--mcp.stdio-failure-policy exit` makes a bridge that refuses to start or dies end the tunnel
client, so systemd shows the failure and retries after ten seconds.

After replacing the bridge or its settings: `systemctl --user restart
rsp-frank-bridge-tunnel.service`. Subscriptions survive a restart (they are reloaded from the
state directory); requests in flight do not, and the hub falls back to Cairn for them.

## The ChatGPT side (owner)

In ChatGPT's plugin settings, add a custom MCP server, choose Tunnel, select this tunnel and
**No authentication**. The plugin page should list the tool `answer` and the event
`voice.requested`. Then, in a chat with Frank, subscribe it to `voice.requested` with the
message recorded in Plane ticket RESPEAKER-44 (also summarised in the respeaker repository's
`hub/rsp-frank-bridge.md`, "Owner setup"). Only the ChatGPT side can install the subscription.

## The hub side

rsp-hub uses the bridge only when `HUB_FRANK_BRIDGE` in `~/.config/rsp-hub/env` names the
socket (`$XDG_RUNTIME_DIR/rsp-frank-bridge/hub.sock`). With it empty, every "ask Frank" request
takes the Cairn path as before. With it set and `HUB_FRANK_FALLBACK=1`, a request the bridge
cannot take falls back to Cairn, which keeps the person's words as a shared note; the hub logs
each fallback. rsp-hub itself has no record in this repository yet (a known gap).

On proximal the setting has been on since 2026-12-04 15:42 PST, after Frank's first subscription
(the previous hub settings are kept as `~/.config/rsp-hub/env.pre-bridge-20261204`).
Since 16:05 PST the same day `HUB_FRANK_FALLBACK=0` is set as well, by the owner's decision:
voice requests to Frank are not sent through Cairn, also when the bridge cannot take them.
Since 17:55 PST the same day `HUB_DOT=0` is set too, also by the owner's decision: the hub no
longer sends background requests to Frank through Cairn during a session, and it no longer
watches the Cairn wake subscription. The hub's start line reads `Dot off; wake unwatched; Frank
bridge on, Cairn fallback off`. The bridge is now the hub's only connection to Frank (the
settings before this change are kept as `~/.config/rsp-hub/env.pre-dot-off-20261204`).

## Turning it off

- Hub only: empty `HUB_FRANK_BRIDGE` and `systemctl --user restart rsp-hub`. With `HUB_DOT=0`
  the hub then has no connection to Frank at all.
- The tunnel and bridge: `systemctl --user disable --now rsp-frank-bridge-tunnel.service`. The
  hub then logs `Frank bridge: not reachable`; with `HUB_FRANK_FALLBACK=0` a request fails with
  the hub's fixed sentence.
- The subscription: ask Frank to stop the `voice.requested` subscription, or delete
  `~/.local/state/rsp-frank-bridge/subscriptions.json` while the service is stopped.
- Remove everything: also delete the four installed files above and the tunnel in the OpenAI
  platform's tunnel settings.

## Verification

At install the service was active with no restarts, the health check passed with a successful
control-plane poll, the bridge process had inherited its three settings, and it logged
`waiting for ChatGPT and the hub; no active subscription`. The state directory was 0700 and the
socket 0600. Not yet verified at install: the plugin's discovery of the tool and event, a
subscription from ChatGPT, a signed callback delivery, and an answer through the tunnel. Those
need the owner's steps; the host changelog records the result.

Verified 2026-12-04 after the owner's steps: ChatGPT's discovery calls at 15:28 PST, the
subscription at 15:38 PST, signed callback deliveries accepted in 0.3 to 0.4 s, and answers
through the tunnel (11 of 11 bridge requests answered). The subscription survived two service restarts.
