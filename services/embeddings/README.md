# Local embedding inventory

Checked 2026-12-17 from proximal. The scope covers the registered GPU hosts,
their Ollama model stores, the peecee WSL services and the proximal processes
listed below.

| Model | Dimensions | Where it runs | Consumer or purpose |
| --- | ---: | --- | --- |
| Qwen3-Embedding-0.6B Q8_0 | 1024 | [peecee WSL](../../hosts/peecee/config/wsl/embedding/README.md), RTX 3090 Ti, llama.cpp, `POST http://192.168.1.118:18086/v1/embeddings` | Persistent LAN service. GPU Fleet slot 2 on peecee. Used by [Missive](../../hosts/proximal/config/missive/README.md) since 2026-12-17. |
| nomic-embed-text:latest | 768 | [proximal Ollama](../../hosts/proximal/config/ollama/README.md), GPU resident, `POST http://127.0.0.1:11434/api/embed` | Engram's documented embedder and Hippo's configured default |
| BAAI/bge-small-en-v1.5 | 384 | proximal, Cairn's local ONNX helper `cairn-semantic-embed` | Private to Cairn. Identified from the running helper and its active model configuration. |

The proximal Nomic digest began with `0a109f422b47`. Ollama reported
791,006,208 bytes of GPU residency and an indefinite keepalive. Engram and Hippo entries describe configuration, without
assuming continuous traffic. Preserve the embedding model and prefix convention
for each existing index.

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
request to use this feature.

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
model_dir=$(jq -r .model_dir ~/.local/share/cairn/semantic-rust/active-embed.json)
jq '{_name_or_path,hidden_size}' "$model_dir/config.json"
```
