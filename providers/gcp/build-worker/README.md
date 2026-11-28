# General-purpose Spot worker

On November 28, 2026, the owner requested a reusable worker for times when
proximal is busy. The VM and boot disk persist between sessions. GCE stops
compute after four hours per start or on Spot preemption.

## Access from proximal

```sh
build-worker           # start if stopped, then SSH as halbritt
build-worker status    # state and GCE's scheduled stop time when running
build-worker stop      # stop early and retain the disk
```

Install the adjacent `build-worker` script at `~/.local/bin/build-worker`
on proximal. It uses the existing gcloud credentials and addresses the
instance by name across external IP changes. Reconnecting to a running VM
keeps its current deadline. A stopped worker requires available Spot capacity
to start. Check a build's output before restarting after preemption.

## Provisioned resources

| Setting | Value |
|---|---|
| Project / zone | heath-stuff / us-central1-a |
| Name / shape | build-worker / c4d-standard-8 (8 vCPUs, 31 GiB) |
| Image | ubuntu-os-cloud / ubuntu-2604-resolute-amd64-v20261126 |
| Scheduling | SPOT, maxRunDuration 14400 seconds, STOP, automaticRestart false |
| Boot disk | 60 GiB Hyperdisk Balanced, 3000 IOPS, 140 MiB/s, auto-delete on VM deletion |
| Network | Default VPC, ephemeral external IPv4 |
| Access | Instance-level public SSH keys from proximal for halbritt, project keys blocked, no VM service account |

The Iowa compute price at setup was $0.16706/hour. The baseline disk costs
about $4.80/month while retained, including when compute is stopped. IPv4 and
traffic charges may apply while running. [Spot pricing](https://cloud.google.com/spot-vms/pricing)
and [storage pricing](https://cloud.google.com/products/block-storage).

## Guest environment

Run the adjacent `setup.sh` as `halbritt` on the worker. Ubuntu packages
provide GCC, Clang, CMake, Ninja, Go, Rust/Cargo, Python with pip and venv,
Git, rsync, ripgrep, jq and tmux. Use `~/git` for checkouts. Login shells
use ccache compiler wrappers with a 5 GiB limit. The home directory, source
trees and build caches share the persistent boot disk.

To retire the worker, first copy out any required files. Deleting the instance
also deletes its boot disk.

On November 28, the proximal launcher started the stopped worker and logged in
with its GCE SSH key. Recompiling the same C file after the stop/start produced
a ccache hit. GCE assigned a new termination timestamp four hours after the
second start. A manual stop ended the provisioning check.
