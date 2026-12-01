# C4D Spot quota watcher

The owner requested incremental worldwide Spot CPU quota growth for OpenFOAM
on 2026-11-30. Proximal's user timer checks `heath-stuff` hourly, discovering
all Compute Engine regions advertising the regional Spot CPU quota. The quota
is `PREEMPTIBLE_CPUS`, a regional pool shared with other Spot CPU workers.

Each request asks for another 32 vCPUs, with a target ceiling of 512 per region.
The watcher reuses the region's existing preference, waits for pending requests
and propagation, and spaces its submissions for the same region by at least 24
hours. After a denial the watcher waits at least 24 hours before retrying that step. An older denial for a larger step allows a smaller request.
When the global CPU limit constrains the pool, the same watcher requests up to 32 more global
vCPUs per day. Its global target uses the sum of effective regional grants, counting at
most 512 from each. There is no reservation or VM creation.

The owner account's installed gcloud credentials provide access. Install and
start the watcher from this directory on proximal:

```sh
install -m755 watch.py ~/.local/bin/c4d-spot-quota-watch
install -m644 c4d-spot-quota.{service,timer} ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now c4d-spot-quota.timer
systemctl --user start c4d-spot-quota.service
```

Inspect the most recent completed pass with
`jq . ~/.local/state/c4d-spot-quota/status.json`. Limits and usage are read
from Compute Engine before each round of submissions. Cloud Quotas preferences
contain the latest decisions. The adjacent `requests.json` records local
attempts before submission so that a lost response cannot cause rapid retries.
Use `journalctl --user -u c4d-spot-quota.service` for run progress and errors.
Disable future checks with `systemctl --user disable --now c4d-spot-quota.timer`.

## Dual-GPU G4 Spot workers

On December 1 the owner requested incremental increases across all regions for
one `g4-standard-96` VM containing two RTX PRO 6000 GPUs. Proximal runs
`g4-spot-quota.timer` hourly, independently of the CPU timer. Each pass
discovers the regions currently listing that exact shape, reads effective
regional limits from Cloud Quotas (including shared defaults), and requests
one additional Spot GPU per region with a target of two. It also checks the
project-wide GPU quota and requests one additional GPU there up to two.
Quota grants do not allocate capacity or start a VM.

The GPU watcher reuses existing preferences, waits for pending decisions and
propagation, and waits at least 24 hours between its attempts per scope or
after a denial before requesting the same increment again. An error in one
region is recorded while requests continue elsewhere. The last completed pass
is in `~/.local/state/g4-spot-quota/status.json`. The adjacent
`requests.json` persists the submission times. The project-wide entry is
`global_gpu`. A regional limit of two is a quota check; Spot capacity and
other applicable limits still need checking at launch time.

```sh
install -m755 watch.py ~/.local/bin/c4d-spot-quota-watch
install -m644 g4-spot-quota.{service,timer} ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now g4-spot-quota.timer
systemctl --user start g4-spot-quota.service
journalctl --user -u g4-spot-quota.service
```

## Regional compute worker quotas

On December 1 the owner extended incremental requests to regular and Spot CPUs,
GPUs, and VM count. Alongside the existing Spot CPU, RTX and global watchers,
proximal runs `compute-worker-quota.timer` hourly. This job covers the following
Compute Engine quotas in `heath-stuff`.

| Regional quota | Coverage | Increment | Target |
| --- | --- | ---: | ---: |
| VM instances, including Spot | All applicable regions | 1 VM | 32 |
| General-purpose CPUs | All applicable regions | 32 vCPUs | 512 |
| Regular C4D and N4A CPUs | Regions offering each worker family | 32 vCPUs | 512 per family |
| L4 GPUs, regular and Spot | G2 regions | 1 GPU | 2 per provisioning model |
| RTX PRO 6000 GPUs, regular | G4 regions | 1 GPU | 2 |

Google publishes a regional VM count quota shared by provisioning models.
Spot workers also use the applicable preemptible CPU or GPU pools. The two
existing timers continue to cover Spot vCPUs, Spot RTX PRO 6000 GPUs, and
global CPU/GPU quotas. Each job preserves pending requests and waits at least
24 hours per metric and scope between submissions and after a denial. A granted
quota represents permission to request resources. Zonal stock can still run out.

For deployment use the same installed `watch.py` executable and copy
`compute-worker-quota.service` and `compute-worker-quota.timer` to
`~/.config/systemd/user/`. Run `systemctl --user daemon-reload`, enable the
timer with `systemctl --user enable --now compute-worker-quota.timer`, and run
`systemctl --user start compute-worker-quota.service` for an immediate pass.
Inspect `~/.local/state/compute-worker-quota/status.json` for per-quota outcomes,
`requests.json` for attempted increases and the journal for live progress.

All three jobs share a write lock and back off together for an hour when Google
reports that its project-wide daily quota-increase request limit is exhausted.
Each pass prioritizes the scopes with the oldest local submission times.
