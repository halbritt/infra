# One-GPU Spot launcher

Proximal retries the owner's December 1 request for one full RTX PRO 6000 on a
48-vCPU G4 in `heath-stuff`. Each pass checks zones that offer the shape, using
the current regional rates in the local gcloud skill's SQLite catalog. The
compute cap is $1.74/hour. Disk, public IPv4 and traffic are billed separately.

An explicitly armed search lasts four hours. It tries one zone at a time,
cheapest first, and waits five minutes between passes. A successful allocation
spends the request, including if the VM is subsequently preempted. The VM and its
80 GB boot disk have a native ten-hour deletion deadline from allocation.

Install and start an authorized search from proximal:

```sh
launcher=~/git/infra/providers/gcp/g4-spot-launcher
install -Dm644 "$launcher/g4-spot-launcher.service" ~/.config/systemd/user/g4-spot-launcher.service
systemctl --user daemon-reload
python3 "$launcher/launch.py" arm
systemctl --user enable --now g4-spot-launcher.service
```

Read status and the hostname-based SSH command with
`cat ~/.local/state/g4-spot-launcher/status.json`. Follow attempts or GPU setup with
`journalctl --user -fu g4-spot-launcher.service`. To stop searching across restarts,
run `systemctl --user disable --now g4-spot-launcher.service`.

The status file preserves the request and the latest insert across service
restarts. An ambiguous result enters `needs-review` if the original operation
cannot be reconciled. Inspect the project operations and instance inventory
before authorizing a new search. An allocated VM receives proximal's SSH public
keys. The launcher verifies a CUDA kernel over SSH, syncs the worker catalog,
and then records `ready`.
