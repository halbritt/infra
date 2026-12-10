#!/usr/bin/env bash
# Find the largest context at which dealignai Qwen4-35B-A3B-UNCENSORED Q4_K_M
# (with its separate MTP draft head) loads fully on the RTX 3090.
#
#   gpu-fleet-run --model <served> --job <id> -- fit-uncensored.sh RUN_DIR LABEL:CTX:MODE[:NCMOE]...
#
# Stops llama-server.service, tries each configuration on 127.0.0.1:8091 with the live
# residency flags (--fit off: a load that does not fit fails), runs one
# long prompt and the generation probes per configuration that loads, and always
# restarts llama-server.service on exit.
set -uo pipefail

run_dir=${1:?usage: fit-uncensored.sh RUN_DIR LABEL:CTX:MODE[:NCMOE]...}; shift
here=$(cd "$(dirname "$0")" && pwd)
bin=$HOME/.local/state/llama-cpp-update/current/bin/llama-server
dir=$HOME/models/qwen4-35b-a3b-uncensored
url=http://127.0.0.1:8091/v1
am=http://100.85.100.81:9093
pid=

stop_candidate() {
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then kill "$pid"; wait "$pid" 2>/dev/null; fi
    pid=
}
restore() {
    stop_candidate
    sudo -n systemctl start llama-server
    for _ in $(seq 1 240); do
        curl -sf -m 2 localhost:8081/health >/dev/null && { echo "llama-server restored"; amtool --alertmanager.url=$am silence expire "$silence"; return; }
        sleep 1
    done
    echo "ERROR: llama-server did not become healthy" >&2
}
trap restore EXIT
gpu() { nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader; }

silence=$(amtool --alertmanager.url=$am silence add job=llama --duration=2h \
    --author="${USER}-llama-bench" --comment="planned llama-server stop for a model fit test") || exit 1
sudo -n systemctl stop llama-server || exit 1
echo "gpu after stopping llama-server: $(gpu)"

# Each argument is LABEL:CTX:MODE[:NCMOE]. MODE mtp loads the MTP draft head;
# nomtp serves without speculative decoding. NCMOE keeps the expert weights of
# the first N layers in system RAM (deterministic placement, still --fit off).
for spec in "$@"; do
    IFS=: read -r label ctx mode ncmoe <<< "$spec"
    extra=()
    [ "$mode" = mtp ] && extra+=(-md "$dir/mtp-Qwen4-35B-A3B-Q4_K_M.gguf" -ngld all
        --spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-p-min 0.0)
    [ -n "${ncmoe:-}" ] && extra+=(-ncmoe "$ncmoe")
    log="$run_dir/uncensored-server-$label.log"
    "$bin" -m "$dir/Qwen4-35B-A3B-Q4_K_M.gguf" \
        -c "$ctx" -ctk q8_0 -ctv q8_0 -fa on -np 1 -ngl all --fit off -lzm on "${extra[@]}" \
        --jinja --host 127.0.0.1 --port 8091 --alias qwen4-35b-a3b-uncensored > "$log" 2>&1 &
    pid=$!
    ok=0
    for _ in $(seq 1 400); do
        curl -sf -m 2 localhost:8091/health >/dev/null && { ok=1; break; }
        kill -0 "$pid" 2>/dev/null || break
        sleep 1
    done
    if [ "$ok" = 1 ]; then
        echo "$label: loaded, gpu $(gpu)" | tee -a "$run_dir/uncensored-ctx-fit.txt"
        chars=$(( ctx >= 110000 ? 300000 : ctx * 5 / 2 ))
        python3 "$here/bench.py" throughput --url "$url" --profile qwen4 --reps 1 \
            --corpus "$run_dir/corpus.md" --pp-chars "$chars" \
            --out "$run_dir/uncensored-throughput-$label.json"
        echo "$label: after inference, gpu $(gpu), alive $(kill -0 "$pid" 2>/dev/null && echo yes || echo no)" | tee -a "$run_dir/uncensored-ctx-fit.txt"
    else
        echo "$label: load failed" | tee -a "$run_dir/uncensored-ctx-fit.txt"
        grep -i -E 'error|failed|out of memory' "$log" | tail -3
    fi
    stop_candidate
    sleep 3
done
