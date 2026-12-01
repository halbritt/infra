# Iowa OpenFOAM worker and binary compatibility

On November 30, 2026, the owner requested a 96-vCPU Iowa Spot worker with Ubuntu
26.04 and OpenFOAM matching the binaries used for CFD. Compute Engine preempted
the first allocation in us-central1-a immediately. The replacement,
`heath-stuff/us-central1-b/openfoam-c4d-96`, runs Ubuntu 26.04.1 from
`ubuntu-2604-resolute-amd64-v20261126`. Its `c4d-highcpu-96` has 48 AMD EPYC
9B45 cores, two threads per core and 180 GiB. The instance and its 80 GiB
Hyperdisk Balanced boot disk delete at 2026-12-01 04:55:16 UTC (November 30,
20:55:16 Pacific) or earlier on preemption. The worker accepts proximal's
instance-specific SSH public keys and has no service account.

```sh
gcloud compute ssh halbritt@openfoam-c4d-96 --project=heath-stuff --zone=us-central1-b
```

## Replacement after preemption on November 30

GCE preempted the us-central1-b allocation at 13:43 Pacific. At the owner's
request a new `openfoam-c4d-96` (instance ID `4488246543968871970`) started
in **us-central1-f** at 16:46 Pacific. It has the same image, shape, SSH access
and auto-deleting 80 GiB boot disk. The replacement retains the original
20:55:16 Pacific deletion deadline. The cached running cost is $1.7071/hour
including the boot disk and public IPv4, before traffic.

```sh
gcloud compute ssh halbritt@openfoam-c4d-96 --project=heath-stuff --zone=us-central1-f
```

The current proximal reference now selects the native Resolute v2606 interFoam.
Its adjacent `NATIVE_STAMP_EVIDENCE.txt` records the baseline comparison at
both hull speeds. The reference and Python environment were restored and the
project's reference identity check passed on this worker with the native
solver as the default. The 196 native runtime hashes match proximal. The
worker's OS requires newer libevent packages, so the older matching core and
pthreads libraries are scoped to the OpenFOAM user's library directory. The
worker's file manifest for this layout is `~/openfoam-check/native-worker.sha256`.
Both native and optional Noble-container solvers completed the 48-rank test.
The experimental Zen 5 solver is available under `~/foam-bench/zen`.

## Solver setup on the earlier us-central1-b worker

The native OpenCFD v2606 Resolute package is `2606.0~rc2-1`. Its interFoam
SHA-256 is `9be7b1cf5d0da58a2ac03f193caccc52e19e685fb60fdac35a45145c3cd33d02`.
Ubuntu's GCE image selected amd64v3 MPI and system libraries even at proximal's
exact package versions. Reinstalling the generic amd64 packages used on proximal
made all 196 checked files byte-identical, including interFoam, snappyHexMesh,
mpirun, the installed OpenFOAM shared libraries and interFoam's resolved
dependencies. The manifest is on the worker at `~/openfoam-check/proximal.sha256`.
The worker's APT configuration now selects generic amd64 packages for subsequent
installs. Check the manifest again after version updates.

For kayak paired CFD, the baseline was made with the **Noble** interFoam at
the same OpenCFD package version. Its SHA-256 is
`b1c3459610eab2ff65d56b293b63382fb4555d564b9bc7cae071661973452161`.
SSH sessions on this worker get
`KAYAK_RSI_OPENFOAM_CONTAINER=kayak-openfoam2606:2606.0-rc2-1-noble` from
`/etc/environment`. The image was transferred from proximal. Its four filesystem
layers and all 183 entries in the comparison manifest match proximal's image.
The project's solver identity check matched the copied reference
`cfdref_e6888dbfe02766678639152c`. Both native and container interFoam completed
the v2606 damBreak tutorial through time 0.002 using 48 MPI ranks, one per core.
The manifests and solver logs are under `~/openfoam-check/`.

The worker has `~/git/kayak-10-9` at `c195d9a`, its Python 3.12 environment
in `.venv`, and `~/git/kayak-gen` at `7273205`. These are worker-local copies.

## Zen 5 compiler trial

The owner requested one stock-versus-tuned comparison during this lease.
Using the Resolute v2606 source package at the installed version, we rebuilt
`libOpenFOAM.so`, `libfiniteVolume.so` and `interFoam` in a private copy of
the installation. GCC 15.2.0 used the project's `-O3` options plus
`-march=znver5 -ffp-contract=off`, double precision and 32-bit labels.
The other OpenFOAM libraries, MPI and system libraries were shared with the
stock build or copied byte-for-byte. The tuned interFoam SHA-256 was
`5ba3d1a1880920c20f26b8aaeb8b5ceed7fa415a05a4b36450c53db6cd2102d9`.

Both builds started from the same decomposed time-zero fields and mesh of the
saved baseline hull at 5.5 knots, `cold/run_candidate_5p5kn` under the reference
above. Each ran 150 steps on 354,436 cells. Six MPI ranks occupied physical
cores 0–5, matching the case's six-way decomposition. Each run used a fresh
directory, with force and moment output every step and a field write on the
last step. Wall time covers MPI launch through solver exit. Meshing, copying
the case and building the binaries are outside the timing.

| Build | Three measured runs (seconds) | Median (seconds) |
| --- | --- | --- |
| Stock Resolute | 60.07, 59.97, 59.91 | 59.97 |
| Zen 5 | 58.35, 58.41, 58.27 | 58.35 |

The measured order was stock, tuned, tuned, stock, stock, tuned after one
untimed-for-comparison setup run. Solver logs confirmed six ranks and the same
core bindings. Runtime library paths confirmed that each executable used its
intended core and finite-volume libraries. Tuning reduced median wall time by
2.70% (1.62 seconds). Force histories were byte-identical across all six runs,
as were moment histories. This covers the six-rank solve on this hull and time
window. Whole-node hull throughput, meshing and longer runs were outside the
measurement. The paired-CFD workflow continues to use its reference image.

On proximal the measured logs, times, identities, force and moment files and
comparison script were copied to `~/.cache/foam96.ACzsCD5h/hull-results.tgz`.
The isolated tuned binary and its two rebuilt libraries are in
`~/.cache/foam96.ACzsCD5h/zen5-runtime-overlay.tar.gz`.
