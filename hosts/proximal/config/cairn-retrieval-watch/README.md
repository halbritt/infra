# Cairn retrieval watch (prepared, not installed)

Status: **not installed.** The owner decides whether to install it
(CAIRN-1138). Nothing here is enabled on proximal.

A weekly user timer that checks whether Cairn's live search has got worse
for the labelled questions of the retrieval evaluation (CAIRN-1124), and
reports only then. It uses `cairn-retrieval-eval assess` from the Cairn
repository (`internal/retrievaleval`, `docs/developer/retrieval-evaluation.md`).

## What one run does

1. Seeds `~/.local/share/cairn-embeddings-eval/watch/` (mode 0700) once with
   `questions.jsonl`, `qrels.jsonl` and `judges.json` from the evaluation
   directory. Labels added by the watch stay in the watch directory.
2. Takes a new snapshot of the shareable, repository-scope notes and the
   stored worker vectors, read-only, in small batches with pauses
   (`snapshot`). Every note is checked to be shareable and not task- or
   run-scoped before it is written.
3. Builds the setup `live` from the stored vectors and the worker
   configuration that `cairn-api.service` runs with (read from its
   `ExecStart`), re-embedding 20 stored notes to confirm the worker matches
   the stored index (`embed --worker-config`).
4. Runs `assess --setup live --reference watch/reference.json --fresh 10
   --max-calls 12`:
   - The first run judges the unlabelled notes in the live top 10s and
     records the reference rankings. Later runs compare the live rankings
     with the reference, paired over the same questions with the current
     labels, after judging any new unlabelled notes in either top 10.
   - It writes up to 10 fresh known-item questions from the most recent
     notes no question targets (writer: the first judge from another vendor
     than the first judge, Muse with the current `judges.json`); their
     results are graded by a judge from another vendor (Fable) and reported
     apart from the verdict.
5. Exit 0 when there is nothing to report (including the first run and
   `no verdict`, `better`, `no meaningful difference`, `not enough
   evidence`). Exit 2 when the verdict is `worse`: it logs the report path
   and runs the notify hook if one is installed. Exit 1 on any failure
   (for example a judge out of quota stops the judging; the next run
   continues).

It never changes the live search setup, the database or Cairn's services.
Hosted judges run through their subscription CLIs with a reduced
environment (no API keys); there is no paid API fallback. Only shareable
notes reach a hosted model. Reports and the ledger hold no note or
question text.

Cost: a snapshot (a few minutes of light database reads), about 2 minutes
of ranking on CPU, and one or a few judge calls per week for notes new in
the top 10s, plus two writing calls and about one grading call for the
fresh questions. No run makes more than 12 model calls (writing and
judging together); a run that reaches the limit keeps what it judged and
the next run continues. `assess` waits while the load average is above twice the
number of CPUs; the unit runs at `Nice=19` and idle I/O priority.

## Files

| Source | Installed path |
|---|---|
| `cairn-retrieval-watch.sh` | `~/.local/bin/cairn-retrieval-watch.sh` |
| `cairn-retrieval-watch.service` | `~/.config/systemd/user/cairn-retrieval-watch.service` |
| `cairn-retrieval-watch.timer` | `~/.config/systemd/user/cairn-retrieval-watch.timer` |
| (optional, private) `env` | `~/.config/cairn-retrieval-watch/env` |
| (optional, private) `notify` | `~/.config/cairn-retrieval-watch/notify` |

The binary is `~/.local/share/cairn-embeddings-eval/bin/cairn-retrieval-eval`,
built from a reviewed Cairn commit with the commit stamped in:

```sh
cd ~/git/cairn
go build -ldflags "-X github.com/halbritt/cairn/internal/retrievaleval.Revision=$(git rev-parse HEAD)" \
  -o ~/.local/share/cairn-embeddings-eval/bin/cairn-retrieval-eval ./cmd/cairn-retrieval-eval
```

`env` may set `CAIRN_WATCH_DSN`, `CAIRN_WATCH_COLLECTION` (default
`~/git/cairn`), `CAIRN_WATCH_FRESH` (default 10), `CAIRN_WATCH_MAX_CALLS`
(default 12), `CAIRN_WATCH_DIR`,
`CAIRN_EVAL_DIR` or `CAIRN_EVAL_BIN`. `notify`, if present and executable,
gets the path of the report when the live setup got worse; no notification
path is chosen here. Without it, a `worse` run shows as a failed unit in
`systemctl --user --failed` and in the journal.

## Install (only after the owner agrees)

```sh
install -m 755 cairn-retrieval-watch.sh ~/.local/bin/cairn-retrieval-watch.sh
install -m 644 cairn-retrieval-watch.service cairn-retrieval-watch.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user start cairn-retrieval-watch.service   # first run: records the reference
systemctl --user enable --now cairn-retrieval-watch.timer
```

Remove: `systemctl --user disable --now cairn-retrieval-watch.timer`, then
delete the three installed files. The watch directory holds private data;
delete it with the evaluation directory when it is no longer needed.

## Operating

- Run once on demand: `systemctl --user start cairn-retrieval-watch.service`.
- Accept a change (for example after switching the embedding model) by
  deleting `watch/reference.json`; the next run records a new reference.
- Reports: `watch/assess/live_hybrid--vs--reference_reference/report.md`
  and one line per run in `watch/assess/ledger.jsonl`.
