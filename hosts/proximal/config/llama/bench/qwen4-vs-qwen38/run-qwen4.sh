#!/usr/bin/env bash
# Benchmark Qwen4-35B-A3B GSQ-RCO IQ3_S on the RTX 3090 in place of llama-server.
#
# Run it under a gpu-fleet lease on the proximal llama slot, so no fleet
# consumer is routed to :8081 while the service is stopped:
#
#   gpu-fleet-run --model qwen3.8-27b --job <id> -- run-qwen4.sh RUN_DIR
#
# The script stops llama-server.service, serves the candidate on 127.0.0.1:8091
# with the live service's flags, runs the probes, and always restarts
# llama-server.service on exit.
set -uo pipefail

run_dir=${1:?usage: run-qwen4.sh RUN_DIR}
here=$(cd "$(dirname "$0")" && pwd)
bin=$HOME/.local/state/llama-cpp-update/current/bin/llama-server
model=$HOME/models/qwen4-35b-a3b/Qwen4-35B-A3B-GSQ-RCO-IQ3_S-00001-of-00002.gguf
url=http://127.0.0.1:8091/v1
pid=

stop_candidate() {
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
        kill "$pid"; wait "$pid" 2>/dev/null
    fi
    pid=
}

restore() {
    stop_candidate
    sudo -n systemctl start llama-server
    for _ in $(seq 1 180); do
        curl -sf -m 2 localhost:8081/health >/dev/null && { echo "llama-server restored"; amtool --alertmanager.url=$am silence expire "$silence"; return; }
        sleep 1
    done
    echo "ERROR: llama-server did not become healthy" >&2
}
trap restore EXIT

# start_candidate CTX LOG [extra flags]: same flags as the live override.conf.
start_candidate() {
    local ctx=$1 log=$2; shift 2
    "$bin" -m "$model" -c "$ctx" -ctk q8_0 -ctv q8_0 -fa on -np 1 \
        -ngl all -ngld all --fit off \
        --spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-p-min 0.0 \
        --jinja --host 127.0.0.1 --port 8091 --alias qwen4-35b-a3b-iq3s "$@" \
        > "$log" 2>&1 &
    pid=$!
    for _ in $(seq 1 300); do
        curl -sf -m 2 localhost:8091/health >/dev/null && return 0
        kill -0 "$pid" 2>/dev/null || { echo "candidate exited during load ($log)" >&2; pid=; return 1; }
        sleep 1
    done
    echo "candidate load timed out ($log)" >&2
    return 1
}

gpu() { nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader; }

"$bin" --version > "$run_dir/llama-server.version" 2>&1
# The Hermes alert responder restarts llama-server when LlamaServerDown fires, and
# the restarted unit then crash-loops against the occupied GPU. Silence the
# llama alerts for the run; the silence is expired when the service is back.
am=http://100.85.100.81:9093
silence=$(amtool --alertmanager.url=$am silence add job=llama --duration=8h \
    --author="${USER}-llama-bench" --comment="planned llama-server stop for a model benchmark") || exit 1
echo "alert silence: $silence"
sudo -n systemctl stop llama-server || exit 1
echo "gpu after stopping llama-server: $(gpu)"

start_candidate 131072 "$run_dir/qwen4-server-131072.log" || exit 1
echo "gpu after load, ctx 131072: $(gpu)" | tee "$run_dir/qwen4-vram-131072.txt"

python3 "$here/bench.py" throughput --url "$url" --profile qwen4 \
    --corpus "$run_dir/corpus.md" --pp-chars 100000 300000 \
    --out "$run_dir/qwen4-throughput.json"
echo "gpu after throughput: $(gpu)" | tee -a "$run_dir/qwen4-vram-131072.txt"

python3 "$here/bench.py" aime --url "$url" --profile qwen4 \
    --data "$run_dir/aime25.json" --out "$run_dir/qwen4-aime.jsonl"
if [ "${XHIGH:-0}" = 1 ]; then
    python3 "$here/bench.py" aime --url "$url" --profile qwen4 --effort xhigh \
        --data "$run_dir/aime25.json" --out "$run_dir/qwen4-aime-xhigh.jsonl"
fi
stop_candidate

# Does a larger context fit fully resident beside the weights? (--fit off: a
# load that does not fit fails instead of spilling to CPU.)
for ctx in 262144 1048576; do
    if start_candidate "$ctx" "$run_dir/qwen4-server-$ctx.log"; then
        echo "ctx $ctx: loaded, gpu $(gpu)" | tee -a "$run_dir/qwen4-ctx-fit.txt"
    else
        echo "ctx $ctx: load failed" | tee -a "$run_dir/qwen4-ctx-fit.txt"
    fi
    stop_candidate
done
echo "llama-server active during run: $(systemctl is-active llama-server)"
