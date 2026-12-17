# Qwen3 embeddings on peecee

Use the OpenAI-compatible base `http://192.168.1.118:18086/v1` and model
`Qwen3-Embedding-0.6B`. Clients connect directly to the mirrored LAN address.
The API uses plain HTTP without a key. Windows and Hyper-V allow inbound
TCP 18086 from `192.168.1.0/24` only. The listener binds to `192.168.1.118`
and depends on that address staying assigned to peecee. No SSH forward,
Windows port proxy or public route is involved.

The owner selected WSL, CUDA, a persistent service and LAN access. The
[official Q8_0 weights](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/tree/370f27d7550e0def9b39c1f16d3fbaa13aa67728)
and [llama.cpp b13418 CUDA 12.8](https://github.com/ggml-org/llama.cpp/releases/tag/b13418)
are pinned in `install` and `SHA256SUMS`. The system service runs under a
dynamic user from `/opt/qwen3-embedding/b13418`. WslKeepalive starts Ubuntu
at Windows boot. Systemd retries every 30 seconds if the address or GPU is
unavailable. The startup check waits for 4096 MiB of free VRAM to leave
headroom for Windows workloads. It never unloads other models.

The server uses one slot, last-token pooling and L2 normalization. Budget
4096 tokens per input including special tokens. The context is 4352 because
this build rejected a 4096-token input at exactly 4096 context. The smaller
working set lets the model share the 3090 Ti with Marker.

## Install or restore

Use mirrored WSL networking and the existing WslKeepalive task described in
the [WSL setup](../README.md). Copy this directory to peecee. Run
`./allow-lan.ps1` in elevated Windows PowerShell and `./install` as the
regular Ubuntu user in a Linux copy of the directory. The installer verifies
the downloads before installation, enables the service and restarts it.
Schedule a reinstall between jobs.

GPU Fleet migration [020](https://github.com/halbritt/gpu-fleet/blob/9deb19310d4afbe3606bbdf7907670308db71d79/migrations/020_peecee_qwen3_embedding.sql)
registers peecee slot 2. Deploy the corresponding heartbeat and picker first.
Proximal probes the LAN endpoint when idle and polls GPU telemetry through
the existing Windows management connection. No database credentials on peecee.

## Verify from proximal

```sh
curl --noproxy '*' -fsS --max-time 5 http://192.168.1.118:18086/health
~/git/gpu-fleet/bin/gpu-fleet-run --model Qwen3-Embedding-0.6B \
  --max-context 4096 --job embedding-check --timeout 30 -- \
  curl --noproxy '*' -fsS --json '{"model":"Qwen3-Embedding-0.6B","input":"hello"}' \
  '@@GPU_FLEET_ENDPOINT_URL@@/embeddings' | jq -e '.data[0].embedding | length == 1024'
```

On 2026-12-17 the startup log at verbosity 4 showed 29/29 layers on CUDA0.
After a systemd restart, a leased request from proximal returned normalized
1024-element vectors. A Paris query scored 0.730 against the answer and 0.163
against an unrelated passage. A 4096-token request reported all 4096 tokens
used. A 4352-token request returned HTTP 400. The Windows boot trigger and
the enabled systemd unit were checked without rebooting the shared machine.

## Roll back

Retire slot 2 with a new GPU Fleet migration, allow any lease to finish,
then run `sudo systemctl disable --now qwen3-embedding.service` in WSL.
Remove only the two dedicated inbound rules in elevated PowerShell.

```powershell
Remove-NetFirewallRule -Name WSL-Qwen3-Embedding-18086
Remove-NetFirewallHyperVRule -Name WSL-Qwen3-Embedding-18086
```

The binary and weights can stay in place for recovery. Other WSL workloads
depend on the keepalive task and the SSH firewall rules.
