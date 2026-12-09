# Providers

This directory holds provider-level policy, reusable resource declarations, and
operational evidence for external infrastructure control planes such as Runpod.
Use one stable, lowercase kebab-case directory per provider.

Provider credentials remain outside plaintext Git or in an approved SOPS/age
workflow. A long-lived provisioned machine may also have a record under
`hosts/` when host-level desired state and history matter. Follow
[`docs/importing-resources.md`](../docs/importing-resources.md) when a provider
already has a repository.

## Verify recurring charges

- **Before provisioning or changing resources**, identify the provider account,
  project, and relevant regions. Record existing billable resources and their
  recurring rates as a baseline. Estimate the added cost, including storage.
  Give temporary resources a teardown deadline and arrange cleanup that will
  run even if the agent session ends. Record any resource the owner explicitly
  wants to keep, its purpose, and its ongoing cost.
- **After teardown or scheduled expiry**, query the provider again. Check the
  resource IDs and inventory, including stopped instances, unattached disks and
  network volumes, snapshots, reserved IPs, idle endpoints, and schedules that
  can recreate resources. For example, deleting a RunPod pod can leave its
  separately billed network volume in place.
- **Verify the money as well as the inventory.** Compare the provider's current
  spend rate with the baseline. If only delayed billing data is available,
  record the latest covered time and arrange a follow-up after the next billing
  update. Report any gap in access or coverage. A low balance or an empty
  compute list alone cannot establish that charges stopped.
- **At handoff or closeout**, report when and where you checked, which
  resources still incur charges, and their hourly or monthly cost. For a
  temporary job, verify that its added recurring cost reached zero. Flag
  unexplained spend separately and ask before deleting pre-existing resources
  or data outside the authorized cleanup.
