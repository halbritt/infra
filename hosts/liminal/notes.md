# Liminal operational notes

On 2026-12-05, key-authenticated SSH from proximal succeeded with strict host
key checking enabled. The remote hostname and macOS local hostname were both
`liminal`. Hardware and OS fields in `machine.yaml` came from `system_profiler
SPHardwareDataType`, `sysctl`, `uname`, and `sw_vers`.

The attached VNA exposes a macOS serial callout device. See the
[NanoVNA record](config/nanovna/README.md) for identification and measurement provenance.
