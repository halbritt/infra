#!/bin/sh
# CAIRN-1138. Compare the current server index with the saved reference.
set -eu
umask 077

DATA=${CAIRN_EVAL_DIR:-$HOME/.local/share/cairn-embeddings-eval}
WATCH=${CAIRN_WATCH_DIR:-$DATA/watch}
EVAL=${CAIRN_EVAL_BIN:-$DATA/bin/cairn-retrieval-eval}
DSN=${CAIRN_WATCH_DSN:-"host=/var/run/postgresql port=5432 dbname=cairn user=$(id -un) sslmode=disable"}
COLLECTION=${CAIRN_WATCH_COLLECTION:-$HOME/git/cairn}
SETTINGS=${CAIRN_WATCH_SETTINGS:-$HOME/.local/share/cairn/embeddings.json}
FRESH=${CAIRN_WATCH_FRESH:-10}
MAX_CALLS=${CAIRN_WATCH_MAX_CALLS:-12}
NOTIFY=${CAIRN_WATCH_NOTIFY:-$HOME/.config/cairn-retrieval-watch/notify}

case "$MAX_CALLS" in
	[1-9]|1[0-2]) ;;
	*) echo 'CAIRN_WATCH_MAX_CALLS must be 1 to 12' >&2; exit 1 ;;
esac
[ -x "$NOTIFY" ] || { echo "missing executable notification hook" >&2; exit 1; }
[ -r "$SETTINGS" ] || { echo "missing embedding server configuration" >&2; exit 1; }
mkdir -p "$WATCH"
chmod 700 "$WATCH"
exec 9>"$WATCH/run.lock"
flock -n 9 || { echo "the retrieval watch is already running" >&2; exit 1; }
for f in questions.jsonl qrels.jsonl judges.json; do
	if [ ! -e "$WATCH/$f" ]; then
		install -m 600 "$DATA/$f" "$WATCH/$f.new"
		mv "$WATCH/$f.new" "$WATCH/$f"
	fi
done

# The evaluator reads CAIRN_DATABASE_URL for its read-only snapshot. Never
# pass the DSN on the command line or to the notification process.
out=$(CAIRN_DATABASE_URL="$DSN" "$EVAL" assess --data "$WATCH" \
	--live-settings "$SETTINGS" --collection "$COLLECTION" \
	--reference "$WATCH/reference.json" --fresh "$FRESH" --max-calls "$MAX_CALLS")
report=$(printf '%s\n' "$out" | sed -n 's/^Report: //p' | tail -n 1)
case "$report" in
	"$WATCH"/assess/*/report.md) ;;
	*) echo "missing assessment report" >&2; exit 1 ;;
esac
summary=${report%.md}.json
verdict=$(jq -er '.verdict' "$summary")
printf 'Cairn retrieval verdict %s. Report %s\n' "$verdict" "$report"
jq -r '.setup_comparison // empty' "$summary"
case "$verdict" in
	worse)
		"$NOTIFY" "$report" || echo "the notify hook failed" >&2
		exit 2 ;;
	'no verdict')
		jq -e '.reason | startswith("reference recorded:")' "$summary" >/dev/null ||
			{ echo "assessment incomplete, check the private report" >&2; exit 1; } ;;
	better|'no meaningful difference'|'not enough evidence') ;;
	*) echo "unknown assessment verdict" >&2; exit 1 ;;
esac
