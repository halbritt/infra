# kayak-10-9 dual-GPU RunPod lease

On December 1 the owner selected the on-demand dual-GPU worker and requested
the connection details go to the kayak-10-9 lead, agent-3480. Pennsylvania had
sold out at creation. RunPod allocated pod `mo97pb5nw2bc4u` in Missouri
(`US-MO-2`) at 21:50:45 UTC. The quoted compute rate was $5.38/hour.

From proximal, `ssh runpod-hull-96` uses the owner's Ed25519 key as root.
Each of the two RTX PRO 6000 Blackwell Server Edition GPUs reported 97,887 MiB
and independently passed a PyTorch 2.8 CUDA 12.8 computation. RunPod recorded
96 vCPUs and 314 GB RAM. The container's CPU quota was 8,160,000 microseconds
per 100,000 microseconds, equivalent to 81.6 CPUs sustained. Its 80 GB ephemeral
container disk included /workspace. Agent-3480 received the handoff through Cairn.

The creation request included a provider termination deadline ten hours from
submission. Proximal also schedules deletion of this exact pod at 07:50:44 UTC
on December 2 (23:50:44 Pacific on December 1). The two user units are installed
under ~/.config/systemd/user. The service runs expiry.py from
~/.local/state/runpod-leases/mo97pb5nw2bc4u. The timer is persistent, and an
API failure triggers a retry. The previous GCP acquisition service was disabled
after this pod was allocated.
