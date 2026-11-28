# OpenFOAM Spot VM

On 2026-11-28 the owner requested a single AMD EPYC Spot machine for OpenFOAM,
under $1/hour, accessible with proximal's SSH keys. The VM is `openfoam-epyc`
in project `heath-stuff`, zone `us-central1-a`. At creation, the project had
a 24-vCPU regional C4D quota. The selected `c4d-standard-16` provides 8 physical
EPYC 9B45 cores, 16 hardware threads and 62 GiB at a published Spot compute
rate of $0.334120301/hour. Disk, IP and traffic charges are additional.

The image family is `ubuntu-2404-lts-amd64` from `ubuntu-os-cloud`, with
a 60 GiB Hyperdisk Balanced boot disk. Spot preemption stops the VM and retains
the disk. Starting the VM again can change the external IP. Deleting the
instance also deletes its auto-delete boot disk.

The VM has no service account. Instance SSH metadata grants access to
`halbritt` using the authorized public keys and login public key from proximal
and its Google Compute Engine public key. Project SSH keys are blocked.
Use the existing `default` VPC. No firewall changes were required.

OpenCFD's signed Noble repository supplies `openfoam2606-default` and
`openfoam-selector`. Version `2606.0~rc2-1` matches proximal. The per-user
selector loads v2606 in login shells. An eight-rank Open MPI run of the
icoFoam cavity tutorial reached time 0.01 after blockMesh and Scotch decomposition.

```sh
gcloud compute ssh halbritt@openfoam-epyc --project=heath-stuff --zone=us-central1-a
gcloud compute instances stop openfoam-epyc --project=heath-stuff --zone=us-central1-a
```
