# General-purpose Spot worker

On November 28, 2026, the owner requested a reusable worker for times when
proximal is busy. The owner explicitly approved retaining the 60 GiB boot disk, including its
ongoing storage charge, between sessions. The stopped VM remains available
to restart with those files and caches. GCE stops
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

## Weekly Ubuntu updates

Proximal's lingering systemd user manager runs `build-worker-update.timer`
every Sunday at 04:00 America/Los_Angeles. It catches up after proximal
downtime. The service starts the stopped worker, refreshes its APT indexes,
upgrades installed packages from the configured repositories (including new
dependencies), checks package dependencies and stops the VM. A new kernel
takes effect on the next boot. The ordinary four-hour GCE limit also applies
to the maintenance start.

Maintenance defers when the VM is running or a proximal launcher session is
using it. A launcher request during maintenance waits until the worker has
been released. Use the proximal launcher for lifecycle operations so they
participate in this lock. A failed or deferred run retries hourly, up to six
attempts within 12 hours. Each maintenance start incurs Spot compute and IP
charges for the time used.

Install the two adjacent unit files into `~/.config/systemd/user/` on proximal,
install the launcher as above, then run:

```sh
systemctl --user daemon-reload
systemctl --user enable --now build-worker-update.timer
systemctl --user list-timers --all build-worker-update.timer
journalctl --user -u build-worker-update.service
```

To run the same cycle immediately, use
`systemctl --user start build-worker-update.service`. To retire weekly
maintenance, disable and stop the timer and cancel any pending service retry
before retiring the worker.

The first service run on November 28, 2026 upgraded nine packages and passed
`apt-get check`. A concurrent maintenance invocation returned the deferral
status (75) without launching another run.
