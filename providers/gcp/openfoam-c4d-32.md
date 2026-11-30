# 16-core EPYC OpenFOAM worker

On November 29, 2026 the owner requested a CPU-only `c4d-highcpu-32` Spot
worker for OpenFOAM with a ten-hour expiry. Compute Engine allocated
`openfoam-c4d-32` in `heath-stuff/us-central1-a`. Ubuntu 24.04 reports one
AMD EPYC 9B45 socket with 16 physical cores and 32 hardware threads. The VM
has 60 GiB of RAM.

```sh
gcloud compute ssh halbritt@openfoam-c4d-32 --zone=us-central1-a --project=heath-stuff
```

The VM's maximum run duration is 36,000 seconds. Compute Engine reported
a deletion deadline of November 30 at 05:09:06 Pacific (13:09:06 UTC).
The Spot termination action is DELETE and the 80 GiB Hyperdisk Balanced
boot disk auto-deletes with the VM. Copy results to proximal throughout
the run. At launch, compute was $0.562/hour, about $5.83 for the ten-hour
allocation including disk and public IPv4, before network traffic.
Access uses proximal's instance-specific SSH public keys and the VM has no
service account.

The worker uses the signed OpenCFD Noble package repository and the same
OpenFOAM v2606 release as proximal. Its shallow checkouts are
`~/git/kayak-10-9` at `20a4749` and `~/git/kayak-gen` at `7273205`.
Use the Python environment in `~/git/kayak-10-9/.venv` for the hull CLI.
For a 16-rank case, set the decomposition to 16 subdomains and bind one MPI
rank per physical core.
