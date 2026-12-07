# vna

Read `machine.yaml`, `notes.md`, and the target subsystem README before changes.
vna is a Raspberry Pi Zero W Rev 1.1: one ARMv6 core and 512 MB of RAM. Keep
anything installed here small. Packages must be `armhf` builds for ARMv6
(Raspbian), not Debian `armhf` (ARMv7).

The only network path is Wi-Fi. Recheck the address before operating; the
recorded LAN address is an observation, not a reservation. Wi-Fi credentials
live in `/etc/netplan/` on the host and stay outside Git. A change that breaks
Wi-Fi or boot needs the owner to pull the SD card, so keep
`/boot/firmware/config.txt.pre-tune-20261206` and test network changes without
a reboot first.

Automatic apt timers are off. Update by hand:
`sudo apt-get update && sudo apt-get full-upgrade`.
