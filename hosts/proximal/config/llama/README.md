# proximal/llama — llama.cpp inference service (`llama-server.service`)

Proximal serves Qwen4-35B-A3B MoE (ISTA-DASLab GSQ-RCO IQ3_S) on port 8081.
On 2026-12-10 the owner selected the original Qwen4 MoE weights and requested a
service rename. The system unit is `llama-server.service`. Systemd installs
`llama-27b.service` as an alias for existing callers. Both names control the same process.

| Setting | Live configuration |
|---|---|
| Executable | `~/.local/state/llama-cpp-update/current/bin/llama-server` |
| Weights | `~/models/qwen4-35b-a3b/Qwen4-35B-A3B-GSQ-RCO-IQ3_S-00001-of-00002.gguf` with the BF16 n-gram shard in system RAM |
| API and gpu-fleet model | `qwen4-35b-a3b` on proximal slot 0 |
| Context | 262144 tokens in one slot, flash attention and q8_0 KV |
| GPU placement | All model and MTP draft layers, fitting disabled |
| Speculative decoding | Embedded MTP, maximum draft depth 2 |
| Sampler | Temperature 1.0, top-p 0.95, top-k 20, min-p 0.0 |

Missive leases the exact model. OpenCode defaults to `llamacpp/qwen4-35b-a3b`.
For planned stops, acquire the fleet slot and silence the `job=llama` alert.
The daily llama.cpp updater publishes a bundle for the next managed restart.

## Qwen3 embeddings on the LAN

`qwen3-embedding.service` serves `Qwen3-Embedding-0.6B` at
`POST http://192.168.1.92:18086/v1/embeddings`. It mirrors the
[peecee Q8_0 model](../../../peecee/config/wsl/embedding/README.md).
Send at most 4096 tokens per input. One 4352-token slot uses last-token
pooling and returns normalized 1024-dimensional vectors. The unit binds
to the LAN IP and permits local and 192.168.1.0/24 traffic only.

Run [install-embedding](install-embedding) as halbritt on proximal.
It checks the pinned model digest in `~/models/qwen3-embedding`, installs
both Qwen3 units in `/etc/systemd/system/` and installs the
[CPU-only Ollama drop-in](../ollama/README.md). If the running Ollama
process still sees CUDA, restart Ollama when idle and rerun the installer.
Only the embedding unit is restarted by the installer. At boot it waits
for healthy Qwen4 and reranking endpoints and at least 2048 MiB free,
retrying after 30 seconds if needed.

[GPU Fleet migration 023](https://github.com/halbritt/gpu-fleet/blob/6a867052fbca67e55b08ab0889616c26e62aa6ca/migrations/023_proximal_qwen3_embedding.sql)
adds proximal slot 2. Select `interactive` for proximal or `batch` for peecee.

```sh
~/git/gpu-fleet/bin/gpu-fleet-run --model Qwen3-Embedding-0.6B \
  --latency-class interactive --max-context 4096 --job embedding-check --timeout 30 -- \
  curl --noproxy '*' -fsS --json '{"model":"Qwen3-Embedding-0.6B","input":"hello"}' \
  '@@GPU_FLEET_ENDPOINT_URL@@/embeddings' | jq -e '.data[0].embedding | length == 1024'
```

For rollback, move direct clients to peecee, retire proximal slot 2 with a
new migration, allow leases to drain and disable the embedding unit with
`sudo systemctl disable --now qwen3-embedding`. Only then consider removing
the Ollama CPU restriction. Keep the legacy Nomic indexes in their own space.

## Qwen3 reranker on the LAN

`qwen3-reranker.service` runs a separate Q8_0 instance on the same 3090.
Clients post a query and documents to `http://192.168.1.92:18087/v1/rerank`.
The [peecee request format](../../../peecee/config/wsl/reranker/README.md)
also applies here. The listener binds to the LAN IP and systemd allows
loopback and 192.168.1.0/24. HTTP is keyless. This is a second endpoint.
Existing peecee clients keep their configured address.

Run [install-reranker](install-reranker) as halbritt on proximal. It verifies
the pinned ggml-org weights, installs the unit in `/etc/systemd/system/`,
enables it and restarts only the reranker. The server uses the same managed
llama.cpp build path as the MoE (tested with b13409). A startup check
requires healthy Qwen4 on port 8081 and at least 2560 MiB free on cold
start. When the embedding replica is already healthy, a reranker restart
requires 2048 MiB free. Failed checks retry after 30 seconds. A cold start thus gives Qwen4 priority. Check
`journalctl -u qwen3-reranker` if the service is waiting.

[GPU Fleet migration 022](https://github.com/halbritt/gpu-fleet/blob/53fe822096516e1957dd5250f80ae236c9f0d0d3/migrations/022_proximal_qwen3_reranker.sql)
registers proximal slot 1 as interactive. Use `--latency-class batch` for
peecee instead. Keep each query and passage within 4096 combined tokens.

```sh
~/git/gpu-fleet/bin/gpu-fleet-run --model Qwen3-Reranker-0.6B \
  --latency-class interactive --max-context 4096 --job local-rank-check --timeout 30 -- \
  curl --noproxy '*' -fsS --json '{"query":"What is the capital of France?","documents":["Bees make honey.","Paris is the capital of France."],"top_n":1}' \
  '@@GPU_FLEET_ENDPOINT_URL@@/rerank' | jq -e '.results[0].index == 1'
```

For retirement, disable the fleet row via a new migration, let outstanding
leases finish and run `sudo systemctl disable --now qwen3-reranker.service`.
Leave the shared llama.cpp build and primary server intact.

## Stock unit vs. the override (history)

- **`llama-27b.service`** (stock): Qwen3.6-27B dense (`Qwen3.6-27B-IQ4_XS.gguf`, ~15.7 GiB) at
  196608 ctx **with MTP speculative decoding** (`--spec-type draft-mtp`, draft acceptance
  ~0.8–1.0 — the IQ4_XS file carries the MTP `nextn` tensors on blk.64), alias `qwen3.6-27b`.
- **`override.conf`** (the live config): empties `ExecStart=` and replaces it with
  **Qwen3.8-27B dense (UD-Q4_K_XL)** at 131072 ctx with MTP draft and strict all-layer GPU
  placement (Q5_K_M at 65536 from 2026-08-14 to 2026-08-20; prior config saved on-box as
  `override.pre-q4km-ctx-20260820`). Originally swapped in 2026-08-14 from the
  prior **Qwen3.6-35B-A3B APEX MoE + Striatum-FT LoRA** config (which ran 262144 ctx, no MTP
  draft). See "Why Qwen3.8-27B" below for the decision.

The retired stock unit and its drop-ins are preserved in Git history.
The 2026-12-10 cutover also archived the deployed unit and drop-ins under
`/var/backups/llama-service-20261210-agent3662/`.

## Why Qwen3.8-27B (2026-08-14)

Replaced the 35B-A3B MoE with the dense Qwen3.8-27B after a clean before/after eval against
**Qwen3.6-27B** (the true same-size predecessor), both at **Q5_K_M** quant, same corpus
(wikitext-2 test), same hardware (RTX 3090, `-ngl 99`):

| metric | Qwen3.6-27B Q5_K_M | Qwen3.8-27B Q5_K_M | Δ |
|---|---|---|---|
| perplexity (wikitext-2 test) | 8.493 ± 0.068 | 6.232 ± 0.039 | **−26.6%** |
| prompt processing (pp512) | 1335 t/s | 1357 t/s | +1.6% |
| token generation (tg128) | 37.2 t/s | 35.9 t/s | −3.4% |

Lower perplexity = better language modeling; the ~27% drop is a large single-point-release gain,
and throughput is a wash. Raw logs: `~/git/qwen-eval/results/{qwen3.6-27b,qwen3.8-27b}-ppl.log`;
corpus at `~/git/qwen-eval/corpus/wikitext-2-test.txt` (built from `Salesforce/wikitext`
`wikitext-2-raw-v1` test split). Note this compares 3.6→3.8 (27B vs 27B), not against the 35B
MoE the box had been serving — the 35B was a MoE-throughput choice for the long-context backfill,
not a quality ceiling, and the 27B dense wins on quality per the eval.

The model transition initially dropped context from 262144 to 196608 because a dense 27B + q8_0
KV cache at 262k would exceed the 24 GiB card. The 2026-08-18 serving incident showed that
196608 with automatic fitting was not a safe operational setting: the observed chair workload
decoded at 8.317 tokens/s (a later long run averaged about 7.6), processed its prompt at 13.870
tokens/s, held about 21.1 GiB on the GPU, mapped another 6.57 GiB on the host, and had about
4.9 GiB swapped.

### Strict GPU residency (2026-08-18)

After unloading whisper.cpp and Ollama GPU residents and reducing context to 65536, the same
service reached 63.957 generation tokens/s and 181.646 prompt tokens/s. A second launch with the
exact durable flags now in `override.conf` — `-c 65536 -ngl all -ngld all --fit off` — reached
64.181 generation tokens/s and 137.200 prompt tokens/s, accepted 35 of 42 MTP draft tokens, and
used 22.676 GiB of GPU memory.

The all-layer flags cover both the main model and its embedded MTP draft. `--fit off` is a
fail-closed resource policy: if another process has consumed the required VRAM, llama-server
must fail to load rather than silently shrink or move work to CPU. Keep whisper.cpp and Ollama
GPU models unloaded while this service is active. If a workload needs more than 131072 tokens,
select a smaller model/KV quant or explicitly re-benchmark a larger context; do not re-enable
automatic fitting as an implicit fallback.

### Q4_K_M at 131072 (2026-08-20)

The Council `qwen-chair` turn on the long `quartermaster` topic measured ~85k tokens of
rendered input and could not fit the 65536 slot (`provider_http_error` on every chair
dispatch). Swapped the weights Q5_K_M (~19.3 GiB) → unsloth **UD-Q4_K_M** (~15.3 GiB) and
doubled context to **131072**, keeping q8_0 KV, `--fit off`, and all-layer residency. Loads
resident at ~21.6 GiB of 24 GiB (≈3 GiB headroom); the UD quant retains the
`qwen35.nextn_predict_layers` MTP tensors and the draft context initializes. Validated the
same day by a successful ~90k-token chair turn on `quartermaster`.
No Qwen3.8 MoE exists as of 2026-08-20 (the 3.8 generation is dense 27B + closed Max; the
MoE line remains Qwen3.6-35B-A3B, still on disk).

### UD-Q4_K_XL and the long-context benchmark (2026-08-21)

Swapped UD-Q4_K_M → **UD-Q4_K_XL** (~16.4 GiB, unsloth's recommended dynamic 4-bit) at the
same 131072 ctx. A/B through the live server (real serving config, MTP on, thinking
suppressed, identical probes; `timings` from the completion response):

| metric | UD-Q4_K_M | UD-Q4_K_XL |
|---|---|---|
| prompt processing @ 27,338 tok | 1144.6 tok/s | 1167.2 tok/s |
| generation (≈550 tok essay) | 58.1 tok/s | 57.6 tok/s |
| MTP draft acceptance | 0.57 | 0.57 |
| VRAM used / free after inference | 21.6 GiB / ~2.5 GiB | 22.6 GiB / **1.46 GiB** |

Throughput is a wash; the XL costs ~1.1 GiB of headroom purely for quant quality. whisper
`small.en` (~0.95 GiB) still fits beside it, with almost nothing to spare — anything larger
on the GPU will make the next llama restart fail closed. The 2026-08-18 numbers (64 tg /
137–181 pp on Q5@65536) were measured from server-log slot timings under different
conditions; the pp figures are not comparable to this table's response-timings method.

### MTP draft-depth sweep (2026-08-21)

`--spec-draft-n-max` swept 1/2/3 on the live XL config, one prose and one code probe each:

| depth | prose tg (acceptance) | code tg (acceptance) |
|---|---|---|
| 1 | 55.2 tok/s (0.70) | 62.8 tok/s (0.94) |
| **2 (kept)** | 56.9 tok/s (0.56) | 75.8 tok/s (0.93) |
| 3 | 51.2 tok/s (0.43) | 81.0 tok/s (0.89) |

Depth 3 wins only on highly predictable output; on prose its acceptance collapses and
generation drops ~10%. Depth 2 stays the balanced default (confirmed 58.8 tok/s prose on
re-test). Acceptance is strongly content-dependent (0.43–0.94), so single-figure acceptance
numbers in older entries are not comparable across workloads.

### Qwen4-35B-A3B benchmark: GSQ-RCO IQ3_S and Magnitude NVFP4 (2026-12-07, candidates only — not serving)

A/B against the live Qwen3.8-27B UD-Q4_K_XL, llama.cpp build 13043 (`6606b17dd`). Each
candidate ran with `llama-27b` stopped under a gpu-fleet lease.

- **IQ3_S (16.6 GB, 3.5 bpw), llama.cpp** on `127.0.0.1:8091` at the live flags (131072 ctx,
  q8_0 KV, all layers resident, `--fit off`, MTP depth 2, `-np 1`).
- **NVFP4 (44.8 GB), Magnitude 0.3.19** (`~/.magnitude`, `magnitude serve` on
  `127.0.0.1:10100/inference/v1`) at its defaults: 1M context, DFlash2 drafter, weights that
  do not fit in VRAM streamed from system RAM. Not like for like with the 131k llama.cpp runs;
  no context setting was found in its CLI.

Mean of three runs, prompt cache off. llama.cpp figures are response `timings`; Magnitude
figures are client-side streamed timing (validated within 1% of llama.cpp `timings`):

| metric | Qwen3.8-27B UD-Q4_K_XL | Qwen4 IQ3_S, llama.cpp | Qwen4 NVFP4, Magnitude |
|---|---|---|---|
| prompt processing @ 32k tok | 1325 tok/s | 3102 tok/s | 2255 tok/s |
| prompt processing @ 89k tok | 1040 tok/s | 3037 tok/s | 1910 tok/s |
| generation, prose / code (thinking off) | 72.8 / 88.1 tok/s | 141.8 / 183.3 tok/s | 50.7 / 75.2 tok/s |
| generation, code (thinking on) | 80.2 tok/s | 162.7 tok/s | 64.1 tok/s |
| draft acceptance, prose / code | 0.64 / 0.89 | 0.49 / 0.84 | 0.20 / 0.38 |
| VRAM used / free after inference | 23.5 / 1.0 GiB | 19.4 / 5.2 GiB | 23.5 / 1.0 GiB, plus host RAM at 93 GB used |
| AIME25, 30 problems, thinking on | 29/30 in each of two runs (18,065 and 18,470 tok mean, 2 h 10 min and 2 h 13 min) | 29/30 and 26/30 in two runs (9,638 and 12,041 tok mean, 30 and 37 min) | 26/30 (10,561 tok mean, 1 h 19 min) |

IQ3_S also loads fully resident at 262144 ctx (22.1 GiB used); 1048576 ctx fails to allocate
the q8_0 KV cache. AIME25 misses: the 27B's one miss per run (problem 13 both times) and one or two per Qwen4 run hit the
65536-token output cap while thinking; IQ3_S run 2 gave two wrong answers and NVFP4 three
(each after fewer than 1,800 tokens). With one or two samples near the ceiling the test does
not rank the models reliably; no coding or agentic quality test was run, and Qwen4 ran at its
default reasoning effort (`high`), not the card's `xhigh`. Magnitude estimated about 183 tok/s
for this card up to 75k context and about 103 tok/s at the served 1M context; its benchmark
page lists 88 tok/s for a 3090.

Operational findings:

- **The Hermes alert responder restarts `llama-27b` during a planned stop.**
  `~/.hermes/scripts/prom_alert_responder.py` acts on an active `LlamaServerDown` or
  `TargetDown` (job `llama`) alert, about 5 minutes into the stop. With the GPU occupied the
  restarted unit crash-loops (`--fit off`); it did so 269 times during IQ3_S run 1. The run
  scripts now add an Alertmanager silence (`amtool silence add job=llama`) before the stop and
  expire it once the service is healthy again. Throughput in the contended run 1 and the
  clean run 2 agreed within 7%; the table uses run 2.
- **Magnitude caches a failed GPU measurement as permanent.** Installed while `llama-27b`
  held the card, it then refused every load with `the plan has no prices`. Moving
  `~/.magnitude/cache/kernels` and `cache/indexes/assessments` aside with the GPU free
  (`RESET_ASSESSMENT=1` in `run-magnitude.sh`) fixed it. Its installer added PATH blocks to
  `~/.bashrc` and `~/.profile`, and `magnitude serve` updates itself while running.
- Right after a gpu-fleet lease is released the slot is not routable until the next heartbeat
  (about 15 s), so back-to-back `gpu-fleet-run` calls can exit 75.

Files: `~/models/qwen4-35b-a3b/` (16.6 GB model + 41.0 GB BF16 n-gram table, memory-mapped
from system RAM, linked as shard 2), from `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` at
`cd2fc3d`, SHA-256 verified; NVFP4 in `~/.magnitude/models`. Scripts: `bench/qwen4-vs-qwen38/`;
raw results: `~/.local/state/infra-maintenance/20261207-agent3593/`; report:
https://artifact.harm.org/efn23d/report.html.

### Serving trial: Qwen4-35B-A3B IQ3_S replaces Qwen3.8-27B (2026-12-07)

At the owner's request, `llama-27b.service` served
`~/models/qwen4-35b-a3b/Qwen4-35B-A3B-GSQ-RCO-IQ3_S-00001-of-00002.gguf` "for a bit" in place
of Qwen3.8-27B UD-Q4_K_XL. Changes in `override.conf`: `-m`, `--temp 0.6` → `1.0` (Qwen4
card), `-c 131072` → `262144` and `--alias qwen4-35b-a3b` (both 2026-12-08, owner). KV type,
residency and MTP flags are unchanged. VRAM after load at 262144: 22.05 GiB used, about
2.5 GiB free.

- **Names:** `/v1/models` reports `qwen4-35b-a3b`. On 2026-12-07 the alias was
  `qwen4-35b-a3b,qwen3.8-27b`; llama-server sorts aliases, so the reported id stayed
  `qwen3.8-27b`, and the owner asked for that to be fixed. The server still ignores the
  request `model` field, so direct callers that send `qwen3.8-27b` keep working. gpu-fleet
  discovers the new name; `fleet_nodes` was updated by gpu-fleet migration 016, and
  `missive-enrich` now leases `--model qwen4-35b-a3b`. Any other consumer that leases
  `qwen3.8-27b` through gpu-fleet gets exit 75 until it is changed.
- **Thinking:** `chat_template_kwargs={"enable_thinking": false}` still gives zero reasoning
  tokens; `reasoning_effort` (`xhigh|high|low|off`, default `high`) is the model's own control.
  Tool calls parse (verified with one function call).
- **System RAM:** the 41 GB n-gram table shard is memory-mapped; it lives in page cache.
The pre-trial configuration was saved as `override.pre-qwen4-20261207`.

### Previous deployment: dealignai Qwen4-35B-A3B-UNCENSORED Q4_K_M (2026-12-08)

At the owner's request, `llama-27b.service` served
`~/models/qwen4-35b-a3b-uncensored/Qwen4-35B-A3B-Q4_K_M.gguf` (37.4 GB file,
`dealignai/Qwen4-35B-A3B-UNCENSORED-GGUF` at `0f8c356`, SHA-256 verified) as alias
`qwen4-35b-a3b-uncensored`, replacing the GSQ-RCO IQ3_S trial above. Flags: `-c 98304`,
`-lzm on` (the embedded n-gram table is read from disk on demand), q8_0 KV, `-ngl all`,
`--fit off`, temp 1.0, **no speculative decoding**.

The quant holds about 20.6 GiB on the GPU, so context and drafting compete for the rest.
Measured on 2026-12-08 (`bench/qwen4-vs-qwen38/fit-uncensored.sh`, one run each):

| configuration | result | generation | prompt processing |
|---|---|---|---|
| MTP head (`-md`), ctx 65536 / 49152 | load fails | | |
| MTP head, ctx 40960 | loads, aborts on the first long prompt | | |
| MTP head, ctx 32768 | 24.07 GiB used after inference | 113–152 tok/s | 2683 tok/s @ 21k |
| no MTP, ctx 131072 | load fails | | |
| **no MTP, ctx 98304 (serving)** | 23.9 GiB used after inference | 116–121 tok/s | 3349 tok/s @ 73k |
| no MTP, ctx 65536 | 23.35 GiB used | 116–123 tok/s | 3650 tok/s @ 50k |
| MTP + `-ncmoe 6`, ctx 131072 | 23.35 GiB used | 52–111 tok/s | 1016 tok/s @ 89k |
| MTP + `-ncmoe 4`, ctx 131072 | 24.17 GiB used | not usable | |
| MTP + `-ncmoe 3`, ctx 98304 | 23.99 GiB used | 15–26 tok/s | 1406 tok/s @ 73k |

32768 with MTP was served first, but opencode's first request is about 33–35k tokens
(system prompt, tools, instruction files) and failed with "exceeds the available context
size"; 98304 without MTP is the fastest configuration that fits it. About 0.65 GiB of VRAM
stays free, so another GPU process of that size will make the next restart fail to load.
Council chair turns of about 85k tokens fit only just.

- **Fleet:** gpu-fleet migrations 017 (name) and 018 (`max_context` 98304);
  `missive-enrich` leases `--model qwen4-35b-a3b-uncensored`.
- **opencode:** `~/.config/opencode/opencode.json` has `llamacpp/qwen4-35b-a3b-uncensored`
  (and `-structured`, thinking off) with a 98304 context limit and is the default `model`.
  The old `qwen3.8-27b` keys remain and reach the same server. Previous file:
  `opencode.json.pre-qwen4-uncensored-20261208` (default was `zai/glm-5.3`).
- **Checked:** plain, thinking on/off and tool-call requests; a 35k-token opencode run that
  read a file with its tool; no service restarts.
- **Restored 2026-12-10:** the IQ3_S settings from `override.pre-uncensored-20261208` now live in `llama-server.service`. Fleet migration 019 restores the alias and context.
  The MTP head `mtp-Qwen4-35B-A3B-Q4_K_M.gguf` stays on disk beside the model.

Magnitude and its NVFP4 model (`~/.magnitude`, 44 GB) and the installer's PATH blocks in
`~/.bashrc` and `~/.profile` were removed the same day; `bench/qwen4-vs-qwen38/run-magnitude.sh`
remains as the record of that run and needs a fresh install to run again.

## Daily llama.cpp updater (historical repair, 2026-09-27)

This section records the September incident and implementation. The November
complete-bundle repair below supersedes its worktree/build and installation flow.

`llama-cpp-update.timer` fires `llama-cpp-update.service` daily (04:50 UTC, `RandomizedDelaySec=20m`,
`Persistent=true`). The service runs `~/.local/bin/llama-cpp-update`, which refuses to run unless
`~/git/llama.cpp` is clean and on `master`, checks out `origin/master` into a detached candidate
worktree (`~/.local/state/llama-cpp-update/worktree`), configures and builds `llama-server`,
`llama-cli`, `llama-quantize` there, then fast-forwards `master` and installs the three binaries.
**It never restarts live processes** — `llama-27b` picks up the new binary at its next managed restart.

### Incident: the updater had never worked (2026-07-31 → 2026-09-26, 20/20 runs failed)

Every scheduled run died at the CMake configure step:

```
CMake Error at ggml/src/ggml-cuda/CMakeLists.txt:59 (enable_language):
  No CMAKE_CUDA_COMPILER could be found.
```

**Cause:** CMake resolves `nvcc` from `PATH` (or `CUDACXX`) when enabling the CUDA language.
`nvcc` lives at `/usr/local/cuda/bin/nvcc` and that directory is added to `PATH` only by
`~/.profile` — i.e. by **login shells**. The unit is a *user* unit, and the systemd user manager
environment does not inherit `~/.profile`, so `/usr/local/cuda/bin` was absent and configure
failed. The stock `llama-27b.service` unit already carried the explicit
`Environment=PATH=/usr/local/cuda/bin:...` line for exactly this reason; the updater unit was
written without it.

**Reproduced 2026-09-27** with a two-line `project(t LANGUAGES CXX CUDA)`: fails under the
systemd-manager `PATH`, succeeds with `/usr/local/cuda/bin` prepended.

**Fix:** the unit now sets both, matching the `llama-27b.service` pattern:

```
Environment=PATH=/usr/local/cuda/bin:/home/halbritt/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
Environment=CUDACXX=/usr/local/cuda/bin/nvcc
```

A second failure mode was latent but did **not** need a workaround: the candidate build dir held a
poisoned cache entry (`CMAKE_CUDA_COMPILER:FILEPATH=CMAKE_CUDA_COMPILER-NOTFOUND`) from the earlier
failed runs. CMake re-runs compiler detection when the cached value is `*-NOTFOUND`, so once `PATH`
was correct the cache self-healed on the next configure (`CMAKE_CUDA_COMPILER=/usr/local/cuda/bin/nvcc`).
No cache wipe is required; do not add one pre-emptively.

**Verified end-to-end 2026-09-27 10:32–10:41 PDT:** `systemctl --user start llama-cpp-update.service`
→ `Result=success`, `ExecMainStatus=0`; `master` fast-forwarded `000547513` → `a97cce86a`
(build 10210 → 11222); `llama-server --version` reports the new build; `llama-cpp-update --check`
returns `status=current`; `llama-27b` stayed `active` with `:8081/health` = `{"status":"ok"}` on the
old process throughout.

⚠️ **Note the observability gap this exposed:** a failing oneshot unit with no watchdog is silent.
Nothing alerted on 20 consecutive daily failures — it was found by asking. There is still no alert
on `llama-cpp-update.service` failure or on "llama.cpp has not advanced in N days".

## Files → install locations

| repo file | install path |
|---|---|
| `llama-server.service` | `/etc/systemd/system/llama-server.service` |
| `llama-cpp-update` | `/home/halbritt/.local/bin/llama-cpp-update` (mode 0755) |
| `llama-cpp-update.service` | `/home/halbritt/.config/systemd/user/llama-cpp-update.service` (user unit) |
| `llama-cpp-update.timer` | `/home/halbritt/.config/systemd/user/llama-cpp-update.timer` (user timer) |

Install the updater trio and reload:

```bash
install -m 0755 llama-cpp-update            ~/.local/bin/llama-cpp-update
install -m 0644 llama-cpp-update.service    ~/.config/systemd/user/
install -m 0644 llama-cpp-update.timer      ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user start llama-cpp-update.service   # run once, verify Result=success
systemctl --user list-timers llama-cpp-update.timer
```

## Archived models

Other model/quants are **archived on the spinning disk** at `/nvr/models-archive/` (moved
2026-08-04 to relieve root-FS pressure). Archived: Qwen3.6-27B Q5_K_M, Qwen3.6-27B IQ4_XS,
Qwen3.6-27B MTP Q4_K_M, Qwen3.6-35B-A3B (MoE) IQ4_XS, the raw bf16 build source (`hf/`), the
gemma-4 models, and the Qwen3 0.6B/1.7B draft quants. The only models that live in `~/models/`
are the ones actually in service: the live `Qwen3.8-27B-Q5_K_M.gguf`, plus the still-on-box
`Qwen3.6-35B-A3B-APEX-I-Compact.gguf` and its Striatum-FT LoRA symlink (kept for the revert path
above).

⚠️ `Qwen3.6-27B-MTP-IQ4_KS.gguf` (also archived) is an **ik_llama.cpp quant** (ggml types
#144/#152) — mainline llama-server cannot load it; it belongs to the `ik-llama-server` user unit
/ `~/git/ik_llama.cpp` build. Never point this unit at it.

After editing: `sudo systemctl daemon-reload && sudo systemctl restart llama-server`.

## Manage

```bash
systemctl status llama-server
sudo systemctl restart llama-server
journalctl -u llama-server -f
curl -s localhost:8081/health                          # {"status":"ok"}
curl -s localhost:8081/metrics | grep -c '^llamacpp:'  # 11 Prometheus series (--metrics)
curl -s localhost:8081/v1/models | jq '.data[].id'     # loaded model alias
~/git/gpu-fleet/bin/gpu-fleet-run --model qwen4-35b-a3b --job llama-smoke --timeout 60 -- \
  curl -fsS localhost:8081/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"qwen4-35b-a3b","messages":[{"role":"user","content":"hi"}],"max_tokens":256,"chat_template_kwargs":{"enable_thinking":false}}' \
  | jq -r '.choices[0].message.content'
```

⚠️ **Do not take `:8081` down casually** — it is the standing inference endpoint for local agents
(opencode, Praxis, skill-mining). Restarts are fine; leaving it stopped is not.

**Values, never credentials** — the server runs keyless on purpose (LAN/tailnet trust boundary);
nothing secret lives in the unit or this directory.

## CUDA and complete-bundle repair — 2026-11-03

The Ubuntu 26.04 transition left CUDA 12.8.93 incompatible with GCC 15.2 and
glibc 2.43. Independent CMake probes reproduced the GCC version rejection, then
`cospi`/`sinpi`/`rsqrt` exception-specification errors with GCC 12 and 13. A compiler
pin alone cannot repair the latter. The owner authorized repair and clarified
that CUDA release identity is flexible; successful builds and measured inference
performance govern selection.

Install the existing NVIDIA Ubuntu 26.04 packages `cuda-nvcc-13-4`,
`cuda-cudart-dev-13-4`, and `libcublas-dev-13-4`. The resolved transaction added
13 packages (976 MB archives, about 2 GB installed), without replacing the R615
driver. CUDA 13.4 supports this GCC/glibc combination. CUDA 12.8 remains available
for the previous serving binary's runtime dependencies and rollback.

The repaired updater uses `/usr/local/cuda-13.4` explicitly. It archives the
selected source revision into a private build directory, builds for the RTX3090
(`86-real`, native CPU), and copies all generated executables and libraries into
`~/.local/state/llama-cpp-update/releases/<revision>-cuda13.4`. Its relative
`$ORIGIN` RUNPATH resolves llama/ggml libraries in that bundle; CUDA libraries
resolve in the explicit toolkit directory. It verifies the copied executable,
dependency resolution and checksums before publication.

`llama-cpp-update --stage` prepares a bundle without advancing the source checkout
or the `current` symlink. The ordinary invocation fast-forwards the clean source
and atomically switches `current`, preserving an existing target as `previous`.
It never restarts inference. The service override now executes
`~/.local/state/llama-cpp-update/current/bin/llama-server`. A later managed restart
loads the published bundle; existing processes retain their old library files.
Failed builds and corrupt bundles leave the published target intact.

The legacy `~/.local/state/llama-cpp-update/worktree/build/bin` must not be rebuilt
or removed while old binaries depend on it. That old updater's executable had an
absolute RUNPATH into this directory, so replacing only the executable never
provided safe library isolation. The new updater neither modifies that worktree
nor creates persistent Git worktrees. Keep old release directories until no
process or rollback target uses them.

Install the script and user unit at the existing locations, reload the user
manager, install the canonical service override, and reload the system manager.
For a rollback to a new-format release, atomically repoint `current` to the
retained bundle and restart in an idle window. The initial migration also keeps
the original override and packages under the root-only
`/var/backups/infra-maintenance-20261103-agent1012/`; that override uses the retained
legacy build and CUDA 12.8 libraries. Preserve the model and serving flags.

### Activation and measured result

Activated source `149f5641b931aaf33697d70f9abc90c3e5300247` (build 12098) with
CUDA 13.4.92 and GCC 15.2.0 on November 3. `/proc/<pid>/exe` and mapped libraries
confirm the release directory and CUDA 13.4 runtime; health and model APIs pass.
The native user updater service subsequently completed successfully without
restarting inference. The model, context, quantized KV and speculative flags
remain unchanged.

Two fixed prompts, each repeated three times with cache disabled and a 256-token
output limit, measured these medians on the same host:

| Case | Before prompt tok/s | After prompt tok/s | Before generation tok/s | After generation tok/s |
| --- | ---: | ---: | ---: | ---: |
| Short (31 prompt tokens) | 191.29 | 174.73 | 70.00 | 75.01 |
| Long (5513 prompt tokens) | 1440.24 | 1414.03 | 77.23 | 77.31 |

Generation improved about 7% for the short case and was effectively unchanged
for the long case. Prompt processing fell about 9% for the tiny prompt (roughly
16 ms) and 1.8% for the long case. These limited samples support this deployment;
they do not establish an optimal configuration or isolate toolkit changes from
upstream source changes. All six requests produced text without runtime errors.
The local evidence directory
`~/.local/state/infra-maintenance/20261103-agent1012/` contains the benchmark
script, before/after samples, build and activation logs, and package receipts.
CUDA 12.8 has no permanent pin: it is retained for the legacy rollback target.

## Missing NVML header in the CUDA 13.4 updater (2026-11-30)

The November 29 mainline build failed compiling `ggml-cuda.cu` at
`#include <nvml.h>`. The host had headers for CUDA 12.8. Install
`cuda-nvml-dev-13-4` from the configured NVIDIA repository to supply
`/usr/local/cuda-13.4/targets/x86_64-linux/include/nvml.h` for this toolchain.
The native user service builds under `~/.cache/llama-cpp-update` on SSD3 and
stages publication on the releases filesystem for atomic renaming.
