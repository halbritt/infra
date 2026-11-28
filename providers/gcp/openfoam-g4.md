# Fractional G4 Spot worker for OpenFOAM

On November 28, 2026, the owner requested a GPU counterpart to the EPYC
OpenFOAM worker. Compute Engine allocated `openfoam-g4` in project
`heath-stuff`, zone `us-central1-b`. The `g4-standard-24` has 24 AMD Turin
vCPUs, 90 GiB RAM and half an NVIDIA RTX PRO 6000 Blackwell GPU (48 GB).
The published Iowa Spot rate at launch was $0.9992/hour for the machine and
GPU. Four hours costs about $4 before disk, IP and traffic charges.

The VM uses Ubuntu 24.04 LTS and an 80 GB Hyperdisk Balanced boot disk.
Instance metadata authorizes proximal's public SSH keys for `halbritt`
and blocks project SSH keys. The service account has the `userinfo.email`
OAuth scope. To connect during this allocation:

```sh
gcloud compute ssh halbritt@openfoam-g4 --project=heath-stuff --zone=us-central1-b
```

The Spot termination action is `DELETE`, the boot disk is auto-deleted, and
the initial maximum run duration was four hours. Compute Engine initially reported a
deadline of 2026-11-29 02:14:46 UTC (November 28 at 6:14 p.m. Pacific).

The owner subsequently raised the total run budget to $10. The revised
absolute deletion deadline is **2026-11-29 08:00 UTC** (midnight Pacific at
the start of Sunday, November 29). This allows about 9 hours 45 minutes from
the original launch, including setup. At the launch rate that is about $9.75
in compute before accounting for the brief stop, plus the boot disk and IP.
Data transfer and changes in Spot pricing can affect the final charge.
Compute Engine required stopping the VM to change its time limit.
Copy case outputs off the VM as they are produced because Spot can preempt it
before the deadline.

## Guest setup

The fractional GPU needs Google's NVIDIA vGPU guest driver. On Ubuntu, the
Google CUDA installer prepared the kernel dependencies and rebooted the guest.
Run `install_driver` again after reconnecting. With only the email scope,
the installer's `gsutil cp` received HTTP 403. Fetching the same Google-hosted
driver by HTTPS into `/opt/google/cuda-installer/` let the installer reuse the
file and verify its embedded SHA-256 checksum. For this run the file was
`NVIDIA-Linux-x86_64-580.159.03-grid-gcp.run` from
`https://storage.googleapis.com/compute-gpu-installation-us/drivers/`.

OpenFOAM uses the same signed OpenCFD Noble repository and package selection
as the [CPU worker](openfoam-epyc.md).

After installation, `lscpu` identified the processor as AMD EPYC 9B45.
`nvidia-smi` reported a licensed RTX Pro 6000 Blackwell DC-2-48Q with
49,152 MiB and driver 580.159.03. As the SSH user, a CUDA driver API check
compiled a PTX kernel, launched it and read back the expected value (42).
Independently, OpenCFD package `2606.0~rc2-1` completed the icoFoam cavity
tutorial through time 0.01 with eight MPI ranks on the CPU.
