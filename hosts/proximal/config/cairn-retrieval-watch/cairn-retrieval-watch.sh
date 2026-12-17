#!/bin/sh
# Weekly check that Cairn's live search has not got worse (CAIRN-1138).
# Takes a read-only snapshot of the shareable notes into a private watch
# directory, builds the live setup from the stored vectors and the live
# worker, writes fresh questions from recent notes, and compares the live
# rankings with the recorded reference. Exit 0: nothing to report (the first
# run records the reference). Exit 2: the live setup got worse; the notify
# hook, if present, gets the report. Any other failure exits 1.
set -eu
umask 077

DATA=${CAIRN_EVAL_DIR:-$HOME/.local/share/cairn-embeddings-eval}
WATCH=${CAIRN_WATCH_DIR:-$DATA/watch}
EVAL=${CAIRN_EVAL_BIN:-$DATA/bin/cairn-retrieval-eval}
DSN=${CAIRN_WATCH_DSN:-"host=/var/run/postgresql port=5432 dbname=cairn user=$(id -un) sslmode=disable"}
COLLECTION=${CAIRN_WATCH_COLLECTION:-$HOME/git/cairn}
FRESH=${CAIRN_WATCH_FRESH:-10}
MAX_CALLS=${CAIRN_WATCH_MAX_CALLS:-12}
NOTIFY=${CAIRN_WATCH_NOTIFY:-$HOME/.config/cairn-retrieval-watch/notify}

mkdir -p "$WATCH"
chmod 700 "$WATCH"
# The question set, its labels and the judge commands come from the
# evaluation directory once; labels added here stay here.
for f in questions.jsonl qrels.jsonl judges.json; do
	[ -e "$WATCH/$f" ] || cp -p "$DATA/$f" "$WATCH/$f"
done

# The worker configuration the live API runs with.
config=$(systemctl --user show cairn-api.service -p ExecStart --value |
	tr ' ;' '\n\n' | sed -n -e 's/^--semantic-rust-config=//p' -e '/^--semantic-rust-config$/{n;p;}' | head -n 1)
if [ -z "$config" ] || [ ! -r "$config" ]; then
	echo "cannot find the live worker configuration in cairn-api.service" >&2
	exit 1
fi

"$EVAL" snapshot --data "$WATCH" --dsn "$DSN" --collection "$COLLECTION"
"$EVAL" embed --data "$WATCH" --label live --worker-config "$config"
out=$("$EVAL" assess --data "$WATCH" --setup live --worker-config "$config" \
	--reference "$WATCH/reference.json" --fresh "$FRESH" --max-calls "$MAX_CALLS")
printf '%s\n' "$out"
report=$(printf '%s\n' "$out" | sed -n 's/^Report: //p' | tail -n 1)
verdict=$(jq -r .verdict "${report%.md}.json")
if [ "$verdict" = worse ]; then
	echo "Cairn's live search got worse than the reference: $report" >&2
	if [ -x "$NOTIFY" ]; then
		"$NOTIFY" "$report" || echo "the notify hook failed" >&2
	fi
	exit 2
fi
