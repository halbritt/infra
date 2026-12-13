#!/bin/sh
# Run independent public feeds even if one upstream is offline. Keep raw
# output inside this ephemeral container (some scripts log token fragments).
set -eu
ok=0
run_feed() {
    limit=$1
    script=$2
    shift 2
    if timeout -k 5 "$limit" node "scripts/$script.mjs" "$@" >/tmp/seed.log 2>&1; then
        echo "$script completed"
        ok=$((ok + 1))
    else
        echo "$script failed ($?)" >&2
    fi
}

# Capture the slot before starting any network requests. An explicit
# "initial" run also seeds the slower snapshots after a fresh install.
slot=$(date -u +%H%M)
hour=${slot%??}
minute=${slot#??}
minute=${minute#0}
mode=${1:-scheduled}
for feed in earthquakes crypto-quotes stablecoin-markets gdelt-bulk-materializer unrest-events; do
    run_feed 90 "seed-$feed"
done
if [ "$mode" = initial ] || [ $((minute / 15 % 2)) = 0 ]; then
    run_feed 100 seed-prediction-markets
fi
if [ "$mode" = initial ] || [ "$minute" -lt 15 ]; then
    run_feed 90 seed-security-advisories
fi
if [ "$mode" = initial ] || [ "$minute" -ge 45 ]; then
    if [ "$mode" = initial ] || [ "$(date -u +%d%H)" = 0103 ]; then
        run_feed 260 seed-climate-zone-normals
    fi
    case "$hour:$mode" in
        *:initial|00:*|06:*|12:*|18:*)
            # GDACS permits 100s requests. Natural events feed the disaster collector.
            run_feed 200 seed-natural-events
            for feed in climate-disasters fear-greed economic-calendar fx-rates ecb-fx-rates climate-anomalies; do
                run_feed 90 "seed-$feed"
            done ;;
    esac
    if [ "$mode" = initial ] || [ "$hour" = 02 ]; then
        run_feed 100 fetch-gpsjam --output /tmp/gps.json
        run_feed 100 seed-co2-monitoring
    fi
fi
test "$ok" -gt 0
