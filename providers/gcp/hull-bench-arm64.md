# Arm Spot hull benchmark worker

On November 29, 2026, the owner requested an Iowa `n4a-highcpu-64` Spot
worker to measure hull throughput on Arm. Compute Engine allocated
`hull-bench-arm64` in `heath-stuff/us-central1-a`. The Ubuntu 24.04 guest
reports aarch64 and 64 available CPUs on Google Axion. The shape has
128 GiB of memory. The published Spot compute rate at launch was
$0.674944/hour. Throughput on this shape needs to be measured on Arm.

Compute Engine enforces a four-hour maximum and a DELETE termination
action. Its reported deadline is 2026-11-30 02:44:43 UTC (November 29
at 6:44 p.m. Pacific). The 60 GiB Hyperdisk Balanced boot disk is
auto-deleted on termination. Copy benchmark results off the VM as they are
produced. The VM has instance-specific SSH public keys from proximal and
no service account.

```sh
gcloud compute ssh halbritt@hull-bench-arm64 --project=heath-stuff --zone=us-central1-a
cd ~/git/kayak-10-9
source .venv/bin/activate
kayak109-rsi --help
```

The guest has shallow checkouts of kayak-10-9 at `6d9685a` and kayak-gen at
`7273205`, installed editable into a native Python 3.12 environment.
Capytaine 3.0.0's source distribution unconditionally links `-lquadmath`
and identifies that flag as required for its Windows build. The guest build
omits that flag on Linux aarch64. Its float64 Fortran extension imports
successfully. The modified package sources are in `~/src/capytaine-3.0.0-arm64`
on the guest.

For this campaign, Google granted 512 global vCPUs and 96 dedicated
preemptible vCPUs in Iowa. Compute Engine reported 64 of the Iowa Spot vCPUs
in use by this benchmark VM. Recheck the effective regional quota and usage
before scheduling another simultaneous Spot worker.

A fixed-pose NumPy panel solve on the tracked hull at 5.5 knots completed
with 3.106 N wave resistance on a 16 × 4 hull mesh with eight free-surface
rows. This small check verifies the CPU code path. It supplies no throughput
estimate. OpenFOAM `2606.0~rc2-1` from OpenCFD's signed Noble arm64
repository also completed an eight-rank icoFoam cavity test through time 0.01.
