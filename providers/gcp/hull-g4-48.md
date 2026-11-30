# Full-GPU Spot worker for hull simulations

On November 29, 2026, the owner requested one G4 Spot VM after Google declined
the two-GPU quota required by the larger G4. Compute Engine allocated
`hull-g4-48` in `heath-stuff/us-central1-b`. Its `g4-standard-48` shape has
48 AMD EPYC 9B45 vCPUs, 180 GiB RAM and one NVIDIA RTX PRO 6000 Blackwell
Server Edition GPU with 96 GB of memory.

The native ten-hour deadline is 2026-11-30 10:41:47 UTC (November 30 at
2:41 a.m. Pacific). Spot preemption or the deadline deletes the VM and its
80 GiB Hyperdisk Balanced boot disk. Copy results off the VM during a run.
The Iowa Spot compute rate at launch was $1.73788/hour, about $17.38 for
the full allocation or $17.59 with the provisioned disk and IPv4 before
traffic charges.

```sh
gcloud compute ssh halbritt@hull-g4-48 --project=heath-stuff --zone=us-central1-b
cd ~/git/kayak-10-9
source .venv/bin/activate
```

The worker uses Ubuntu 24.04 LTS, instance-specific SSH public keys from
proximal and no service account. The shallow checkouts are kayak-10-9
`a3713ac` and kayak-gen `7273205`. The Python environment uses the kayak
GPU extra and the CuPy CUDA 12 toolkit dependencies.

Ubuntu supplied the precompiled `linux-modules-nvidia-580-server-open`
package for the running GCP kernel, with matching `nvidia-utils-580-server`
and `libnvidia-compute-580-server`. The full GPU reported driver 580.178.04
and 97,887 MiB available to the guest. OpenCFD's signed Noble packages
provided OpenFOAM v2606; an eight-rank icoFoam cavity test reached time 0.01.

The CuPy backend completed the fixed-pose 5.5-knot panel solve on the
tracked hull, using 16 waterline panels, four girth panels and eight
free-surface rows. It reported 3.106 N panel wave resistance, matching
the Arm CPU check to the displayed precision. This was a functional check;
campaign throughput remains unmeasured on this size.
