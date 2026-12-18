# Weekly Cairn retrieval check

CAIRN-1138 monitors search quality on proximal. The timer runs on Sundays
at 03:30 Pacific with up to 30 minutes of jitter. A missed run is caught up
when the user manager starts. Run the same service on demand for a new check.

## Operation

The watch keeps a private directory under
`~/.local/share/cairn-embeddings-eval/watch/`. It copies `questions.jsonl`,
`qrels.jsonl` and `judges.json` once from the parent. Each run locks its
directory before seeding, preserving the labels it added in prior runs.

1. `cairn-retrieval-eval assess --live-settings` reads the same owner-only
   `embeddings.json` as the API. It takes one read-only snapshot of the
   current eligible repository notes and the matching stored passages.
   An unavailable, rebuilding or incomplete index stops the check.
2. The evaluator embeds each question, including fresh ones. It verifies
   the generation's reference vectors and input formats and uses the
   configured rerank depth and head plus best passage form. A backup has
   to serve a whole phase on its own. The run never mixes scores or
   silently substitutes the Rust fallback for the active setup.
3. The first successful run records the reference after judging each new
   pair in the first ten results. Subsequent runs compare nDCG@10 against
   it. Up to ten fresh questions are written and scored separately. Only
   the signed-in subscription CLIs from the private judge file may be used.
   The total budget is 12 writing and judging calls per run. Unfinished
   labels resume on the next run. Ranking and judging yield under host load.
4. A regression exits 2. The notify hook saves a restricted summary in
   `~/.local/state/cairn-retrieval-watch/last-regression.json`, logs a
   warning and uses a local desktop notification if a display is available.
   No email, chat or remote alert is sent. A failed hook leaves the unit
   failed. Other errors and incomplete assessments exit nonzero. The first
   reference and completed comparisons without regression exit zero.

The watch measures the ranking on this snapshot. It cannot establish
interactive latency, API availability or client adoption. It does not
change live data, endpoints or model servers.

## Files

| Source | Installed path |
|---|---|
| `cairn-retrieval-watch.sh` | `~/.local/bin/cairn-retrieval-watch.sh` |
| `cairn-retrieval-watch.service` | `~/.config/systemd/user/cairn-retrieval-watch.service` |
| `cairn-retrieval-watch.timer` | `~/.config/systemd/user/cairn-retrieval-watch.timer` |
| (optional, private) `env` | `~/.config/cairn-retrieval-watch/env` |
| `notify` | `~/.config/cairn-retrieval-watch/notify` |

The binary is `~/.local/share/cairn-embeddings-eval/bin/cairn-retrieval-eval`,
built from a reviewed Cairn commit with the commit stamped in:

```sh
cd ~/git/cairn
go build -ldflags "-X github.com/halbritt/cairn/internal/retrievaleval.Revision=$(git rev-parse HEAD)" \
  -o ~/.local/share/cairn-embeddings-eval/bin/cairn-retrieval-eval ./cmd/cairn-retrieval-eval
```

`env` may set `CAIRN_WATCH_DSN`, `CAIRN_WATCH_COLLECTION` (default
`~/git/cairn`), `CAIRN_WATCH_FRESH` (10), `CAIRN_WATCH_MAX_CALLS` (1 to 12),
`CAIRN_WATCH_DIR`, `CAIRN_EVAL_DIR`, `CAIRN_EVAL_BIN`, `CAIRN_WATCH_SETTINGS`
or `CAIRN_WATCH_NOTIFY`. Never include a secret on the command line.
Review the private judge commands before activation. Ensure the CLI build
supports `assess --live-settings` and that the server index is ready.

## Install and verify

Back up existing paths before replacing them. From this directory run

```sh
install -d -m 700 ~/.config/cairn-retrieval-watch
install -m 700 notify ~/.config/cairn-retrieval-watch/notify
install -m 755 cairn-retrieval-watch.sh ~/.local/bin/cairn-retrieval-watch.sh
install -m 644 cairn-retrieval-watch.service cairn-retrieval-watch.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user start cairn-retrieval-watch.service
systemctl --user show cairn-retrieval-watch.service -p Result -p ExecMainStatus
systemctl --user enable --now cairn-retrieval-watch.timer
systemctl --user list-timers cairn-retrieval-watch.timer
```

Check `watch/reference.json` and `watch/assess/*/report.json` against the
active generation. The first comparison uses the reference from the first
successful run. Archive the reference before intentionally replacing it.

## Rollback

```sh
systemctl --user disable --now cairn-retrieval-watch.timer
systemctl --user stop cairn-retrieval-watch.service
```

Restore the previous installed files, remove files added by this change
and run `systemctl --user daemon-reload`. Retain the private evaluation data
until the owner authorizes its removal.
