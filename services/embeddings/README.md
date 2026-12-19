# Local embedding inventory

Checked 2026-12-17 from proximal. The scope covers the registered GPU hosts,
their Ollama model stores, the peecee WSL services and the proximal processes
listed below.

| Model | Dimensions | Where it runs | Consumer or purpose |
| --- | ---: | --- | --- |
| Qwen3-Embedding-0.6B Q8_0 | 1024 | [peecee WSL](../../hosts/peecee/config/wsl/embedding/README.md), RTX 3090 Ti, llama.cpp, `POST http://192.168.1.118:18086/v1/embeddings` | Persistent LAN service. GPU Fleet slot 2 on peecee. Used by AI Newsroom and [Missive](../../hosts/proximal/config/missive/README.md) since 2026-12-17. |
| Qwen3-Embedding-0.6B Q8_0 | 1024 | [proximal llama.cpp](../../hosts/proximal/config/llama/README.md#qwen3-embeddings-on-the-lan), RTX 3090, `POST http://192.168.1.92:18086/v1/embeddings` | Interactive LAN replica on proximal GPU Fleet slot 2. Missive query failover. Its worker stays on peecee. |
| nomic-embed-text:latest | 768 | [proximal Ollama](../../hosts/proximal/config/ollama/README.md), CPU only, `POST http://127.0.0.1:11434/api/embed` | Engram and Hippo indexes |
| BAAI/bge-small-en-v1.5 | 384 | proximal, Cairn's local ONNX helper `cairn-semantic-embed` | Private to Cairn. Identified from the running helper and its active model configuration. |

Before the CPU change, the proximal Nomic digest began with `0a109f422b47`. Ollama reported
791,006,208 bytes of GPU residency and an indefinite keepalive. The driver
attributed 520 MiB to the runner on December 17. These measurements use
different accounting.

- AI Newsroom previously used local Nomic through `/v1/embeddings`. Its digest logged
  five failed embedding requests from 08:03 to 08:05 Pacific, matching the
  five HTTP 500s in Ollama. [AI Newsroom](https://github.com/halbritt/ai-newsroom/commit/fbb2e60ddcb37e76196462d009cf4a9605c6e119)
  now uses peecee Qwen3 embeddings for topic feedback, novelty and clustering.
  The backfill used 572 titles with archived context and 184 titles alone.
- PostgreSQL showed 256,441 active Nomic segment rows in Hippo and 11,268 in
  Engram. The last Nomic cache writes were July 12 and July 28 respectively.
  Existing 768-dimensional indexes still need compatible query vectors.
  These counts do not measure current query traffic.
- Pincite's index builder and Earshot's optional Ollama classifier training
  path reference Nomic. No continuous use was established for either.
- Ollama logs show the last successful `/api/embed` call at 10:33:59 Pacific
  as of 13:08. The loopback log does not identify the originating application.

Missive moved to Qwen on 2026-12-17 with new 1024-d tables and a full re-embed.
It calls the endpoint directly for queries and small updates, and used a GPU Fleet
lease for the bulk run. Its 768-d Nomic vectors remain in the database, unused.

Ollama on Windows peecee and enceladus reported only chat/vision models.
A CPU Qwen prototype briefly listened on proximal loopback port 18125 during
the survey. It had exited at recheck. Exclude it from service discovery.

## Optional reranking

[Qwen3-Reranker-0.6B Q8_0](../../hosts/peecee/config/wsl/reranker/README.md)
runs on peecee WSL, GPU Fleet slot 3. Send the query and candidate texts
to `POST http://192.168.1.118:18087/v1/rerank`. It returns ranked document
indices and scores. Existing embedding clients require an explicit second
request to use this feature. [Missive](../../hosts/proximal/config/missive/README.md)
has used it since 2026-12-17. Close hybrid results go to peecee first and
proximal on failure, without a per-query lease. Literal lookups bypass both models.

Both Qwen3 embedding servers and both rerankers are shared, long-running slots
(owner, 2026-12-17). Standing consumers such as Missive call them directly.
Keep them running. The [gpu-fleet README](https://github.com/halbritt/gpu-fleet/blob/master/README.md)
lists the direct consumers.

[Proximal](../../hosts/proximal/config/llama/README.md#qwen3-reranker-on-the-lan)
also serves Qwen3-Reranker-0.6B at `POST http://192.168.1.92:18087/v1/rerank`
on slot 1. For explicit GPU Fleet routing use latency class `interactive`
for proximal and `batch` for peecee.

[AI Newsroom](https://github.com/halbritt/ai-newsroom/commit/879cf8eb38c2adf18512e8fa767e15e14522ad7a)
also calls peecee first and proximal on failure. The digest uses direct
LAN requests to order up to 64 candidates per member brief and to refine
which nearby stories inform topic feedback and novelty. The editor still
receives all eligible candidates. If neither server returns a valid ranking,
Newsroom keeps the original order and embedding results. To disable both
rerankers, set `NEWSROOM_RERANK_URL=` in the Newsroom service environment.

## Refresh from proximal

Inspect installed models and resident runners separately. For Cairn, inspect
the active model metadata locally without sending any notes to an endpoint.

```sh
for host in 127.0.0.1 peecee enceladus; do
    echo "$host"
    curl -fsS --max-time 5 "http://$host:11434/api/tags" | jq -r '.models[].name'
    curl -fsS --max-time 5 "http://$host:11434/api/ps" | jq '.models[] | {name,size_vram,expires_at}'
done
curl -fsS --max-time 5 http://192.168.1.118:1808{6,7}/v1/models | jq '.data[] | {id,meta}'
curl -fsS --max-time 5 http://192.168.1.92:18087/v1/models | jq ' .data[] | {id,meta}'
model_dir=$(jq -r .model_dir ~/.local/share/cairn/semantic-rust/active-embed.json)
jq '{_name_or_path,hidden_size}' "$model_dir/config.json"
```
