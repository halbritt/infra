# Qwen3 reranking on peecee

`POST http://192.168.1.118:18087/v1/rerank` scores candidate passages for a
query. Send `query`, a `documents` array of strings and optionally `top_n`.
Each result has the zero-based input `index` and a `relevance_score`.
Keep the query and each passage together within 4096 tokens. The server
reserves 4352 tokens including its ranking template. A smaller `top_n` limits
the output. The model still evaluates every candidate.

Use GPU Fleet on proximal for a smoke test.

```sh
~/git/gpu-fleet/bin/gpu-fleet-run --model Qwen3-Reranker-0.6B \
  --max-context 4096 --job rerank-check --timeout 30 -- \
  curl --noproxy '*' -fsS --json '{
    "query":"Which planet is known as the Red Planet?",
    "documents":["An apple is a fruit.","Mars is called the Red Planet."],
    "top_n":1
  }' '@@GPU_FLEET_ENDPOINT_URL@@/rerank' | \
  jq -e '.model == "Qwen3-Reranker-0.6B" and (.results | length == 1) and .results[0].index == 1'
```

The service receives plain text over HTTP on the LAN without a key. The
listener binds to the mirrored IP, with inbound rules on both firewall
layers limited to `192.168.1.0/24`. The existing embedder remains on
TCP 18086. Clients opt in by passing their first-pass results to this
service. Preserve the original result order if optional reranking is down.

## Restore and operate

1. Restore [WSL](../README.md) and the [embedder's verified b13418 CUDA
   build](../embedding/README.md) first. Run `./install` from a Linux copy
   of this directory as the regular Ubuntu user. It verifies the pinned
   [ggml-org Q8_0 conversion](https://huggingface.co/ggml-org/Qwen3-Reranker-0.6B-Q8_0-GGUF/tree/a02f48bb4f057028298c21fa033da2b30d7742d5)
   and copies the runtime and GPU check into `/opt/qwen3-reranker/b13418`.
   Rerunning the installer restarts only the reranker.
2. Run `./allow-lan.ps1` in elevated Windows PowerShell on peecee.
   Verify `curl -fsS http://192.168.1.118:18087/health` from proximal.
3. Deploy [GPU Fleet's reranking support](https://github.com/halbritt/gpu-fleet/commit/908a1b2934e79275061734ee372605299d40c680)
   and restart the puller before applying migration 021 once. Wait for
   peecee slot 3 to graduate, then run the test above. The idle probe
   ranks two synthetic passages. Only exact-model picks can use this slot.

The Windows WslKeepalive task starts Ubuntu at boot. Systemd enables
`qwen3-reranker.service` independently. Startup waits for 4096 MiB of free
GPU memory and retries every 30 seconds. Check
`sudo journalctl -u qwen3-reranker` in WSL if unavailable.

To free VRAM between jobs, stop the service with
`sudo systemctl stop qwen3-reranker` and use `start` to resume.
For retirement, retire slot 3 by fleet migration, let leases finish,
then run `sudo systemctl disable --now qwen3-reranker` in WSL. Remove
the dedicated rules in elevated PowerShell.

```powershell
Remove-NetFirewallRule -Name WSL-Qwen3-Reranker-18087
Remove-NetFirewallHyperVRule -Name WSL-Qwen3-Reranker-18087
```

## Verification on 2026-12-17

Proximal used separate leases for retrieval and reranking on the LAN.
Both services responded after a reranker restart. The boot trigger and
unit enablement were checked without restarting Windows. A 4168-token
formatted pair completed without truncation. A synthetic request with
one relevant passage and 49 short, identical distractors returned the
relevant passage first in 353 ms. Longer passages may take more time.

In a second test, the embedder retrieved four candidates for “Why was the
server moved to the basement?” The reranker ranked the date ahead of the
reason even with reversed candidate order. Asking “What problem did moving
the server downstairs solve?” ranked the reason first. Evaluate on real
application queries before adopting a score cutoff.
