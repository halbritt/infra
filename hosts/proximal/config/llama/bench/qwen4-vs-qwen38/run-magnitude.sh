#!/usr/bin/env bash
# Benchmark Qwen4-35B-A3B NVFP4 served by the Magnitude engine on the RTX 3090.
#
# Run it under a gpu-fleet lease on the proximal llama slot:
#
#   gpu-fleet-run --model qwen3.8-27b --job <id> -- run-magnitude.sh RUN_DIR
#
# Stops llama-server.service, restarts `magnitude serve` so it assesses the free
# GPU, loads the model at Magnitude's default settings, runs the probes, then
# unloads the model and always restarts llama-server.service on exit.
set -uo pipefail

run_dir=${1:?usage: run-magnitude.sh RUN_DIR}
here=$(cd "$(dirname "$0")" && pwd)
mag=$HOME/.magnitude/bin/magnitude
id='hf:magnitudedev/Qwen4-35B-A3B-GGUF/NVFP4/Qwen4-35B-A3B-NVFP4-00001-of-00002.gguf'
url=http://127.0.0.1:10100/inference/v1

gpu() { nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader; }

restore() {
    "$mag" models stop >/dev/null 2>&1
    pkill -f 'magnitude serve' 2>/dev/null
    for _ in $(seq 1 30); do
        nvidia-smi --query-compute-apps=name --format=csv,noheader | grep -q magnitude || break
        sleep 1
    done
    sudo -n systemctl start llama-server
    for _ in $(seq 1 180); do
        curl -sf -m 2 localhost:8081/health >/dev/null && { echo "llama-server restored"; amtool --alertmanager.url=$am silence expire "$silence"; return; }
        sleep 1
    done
    echo "ERROR: llama-server did not become healthy" >&2
}
trap restore EXIT

"$mag" --version > "$run_dir/magnitude.version" 2>&1
# The Hermes alert responder restarts llama-server when LlamaServerDown fires, and
# the restarted unit then crash-loops against the occupied GPU. Silence the
# llama alerts for the run; the silence is expired when the service is back.
am=http://100.85.100.81:9093
silence=$(amtool --alertmanager.url=$am silence add job=llama --duration=8h \
    --author="${USER}-llama-bench" --comment="planned llama-server stop for a model benchmark") || exit 1
echo "alert silence: $silence"
sudo -n systemctl stop llama-server || exit 1
echo "gpu after stopping llama-server: $(gpu)"

pkill -f 'magnitude serve' 2>/dev/null; sleep 3
# Magnitude measures the GPU when it first sees a model. If that happened while
# llama-server held the card, the failed measurement is cached as permanent
# ("the plan has no prices") and every load fails. RESET_ASSESSMENT=1 sets the
# cached assessments aside so they are measured again on the free GPU.
if [ "${RESET_ASSESSMENT:-0}" = 1 ]; then
    aside="$run_dir/magnitude-cache-set-aside.$(date +%s)"
    mkdir -p "$aside"
    # kernels/ holds the measurement records and attempts; assessments/ the plans built on them.
    for d in kernels indexes/assessments; do
        [ -d "$HOME/.magnitude/cache/$d" ] && mv "$HOME/.magnitude/cache/$d" "$aside/$(basename "$d")"
    done
fi
nohup setsid "$mag" serve > "$run_dir/magnitude-serve-bench.log" 2>&1 &
for _ in $(seq 1 60); do
    "$mag" status 2>/dev/null | grep -q -E 'Runtime +(Ready|Running)' && break
    sleep 2
done
"$mag" status | tee "$run_dir/magnitude-status-before.txt"
# Let the assessment measure the free GPU before asking for a load.
sleep 20
for _ in $(seq 1 120); do
    "$mag" models list 2>/dev/null | grep -q 'Assessment: In progress' || break
    sleep 10
done
"$mag" models list 2>&1 | grep -E 'Assessment|NVFP4'
"$mag" models show "$id" > "$run_dir/magnitude-show-before-load.txt" 2>&1

"$mag" models load "$id" 2>&1 | tail -5
for _ in $(seq 1 180); do
    "$mag" models list 2>/dev/null | grep 'NVFP4' | grep -q -E 'Loading|Preparing|Measuring' || break
    sleep 5
done
"$mag" models list 2>&1 | grep NVFP4
"$mag" models show "$id" > "$run_dir/magnitude-show-loaded.txt" 2>&1
"$mag" status > "$run_dir/magnitude-status-loaded.txt" 2>&1
curl -s -m 10 "$url/models" > "$run_dir/magnitude-models.json"
model=$(jq -r '.data[0].id' "$run_dir/magnitude-models.json")
echo "api model id: $model"
echo "gpu after load: $(gpu)" | tee "$run_dir/magnitude-vram.txt"

# One plain request, saved whole, to record the response shape.
curl -s -m 600 "$url/chat/completions" -H 'Content-Type: application/json' \
    -d "$(jq -n --arg m "$model" '{model:$m,max_tokens:200,reasoning_effort:"off",messages:[{role:"user",content:"What is 17*23? Answer briefly."}]}')" \
    > "$run_dir/magnitude-sanity.json"
jq -e -c 'if .error then error(.error.message) else {content:.choices[0].message.content, usage, keys:keys} end' "$run_dir/magnitude-sanity.json" \
    || { echo "sanity request failed"; head -c 600 "$run_dir/magnitude-sanity.json"; exit 1; }

python3 "$here/bench.py" throughput --stream --url "$url" --profile magnitude --model "$model" \
    --corpus "$run_dir/corpus.md" --pp-chars 100000 300000 \
    --out "$run_dir/magnitude-throughput.json"
echo "gpu after throughput: $(gpu)" | tee -a "$run_dir/magnitude-vram.txt"
free -g | sed -n 2p | tee -a "$run_dir/magnitude-vram.txt"

python3 "$here/bench.py" aime --url "$url" --profile magnitude --model "$model" \
    --data "$run_dir/aime25.json" --out "$run_dir/magnitude-aime.jsonl"
echo "gpu after aime: $(gpu)" | tee -a "$run_dir/magnitude-vram.txt"
echo "llama-server active during run: $(systemctl is-active llama-server)"
