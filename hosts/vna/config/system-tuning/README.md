# vna system tuning

Applied 2026-12-06 at the owner's request to reduce memory and CPU use on a
512 MB, single-core Pi Zero W used as a headless instrument host.

## Result

| Measure | Before | After |
|---|---|---|
| `MemTotal` | 436,944 kB | 485,860 kB |
| `free -m` available, idle | 310 MB | 366 MB (with `tailscaled` now running, 26 MB RSS) |
| CMA reservation | 262,144 kB | 65,536 kB |
| Loaded kernel modules | not counted (the top 40 by size included drm, vc4, bluetooth, snd and video modules) | 38 |
| Boot to finished | 5 min 19 s | 2 min 23 s |
| Ping to proximal, 5 packets | 31-454 ms | 2.4-5.9 ms (avg 3.8) |
| Failed units | 0 | 0 |

## Changes

| Change | Installed at | Why |
|---|---|---|
| `gpu_mem=16` | `/boot/firmware/config.txt` ([canonical copy](config.txt)) | Returns 48 MB from the GPU to Linux. Uses the cut-down `start_cd.elf` firmware: no camera or video codec. |
| `#dtoverlay=vc4-kms-v3d`, `#max_framebuffers=2` | same | Drops the DRM/vc4 modules and the 256 MB CMA reservation. The HDMI text console still works through the firmware framebuffer. |
| `dtparam=audio=off`, `camera_auto_detect=0`, `display_auto_detect=0` | same | Stops the sound, camera and DSI probing and their modules. |
| `dtoverlay=disable-bt`; `bluetooth.service` disabled; `mpris-proxy.service` disabled for all users | same; systemd | No Bluetooth use. Removes the Bluetooth stack and `bluetoothd`. |
| `/etc/cloud/cloud-init.disabled` | file | cloud-init had finished its first-boot work and cost about 3 minutes of CPU on every boot. Wi-Fi does not depend on it: the connection is in `/etc/netplan/90-NM-*.yaml`. |
| `udisks2.service` masked | systemd | No removable-storage automounting needed. |
| `e2scrub_all.timer`, `e2scrub_reap.service`, `man-db.timer`, `rpi-eeprom-update.service`, `NetworkManager-wait-online.service` disabled | systemd | No LVM, no EEPROM on this board, and periodic CPU work with no use here. |
| `apt-daily.timer`, `apt-daily-upgrade.timer` disabled | systemd | `unattended-upgrades` is not installed, so the timers installed nothing and only cost CPU. Updates are manual. |
| Wi-Fi power save off | [`/etc/NetworkManager/conf.d/wifi-powersave-off.conf`](wifi-powersave-off.conf) | Power save added up to 450 ms of latency to SSH. |
| Journal capped at 16 MB of RAM | [`/etc/systemd/journald.conf.d/90-vna-size.conf`](90-vna-size.conf) | The journal was already volatile (RAM only). |
| `vm.swappiness = 100` | [`/etc/sysctl.d/90-vna-zram.conf`](90-vna-zram.conf) | Swap is zram (rpi-swap default, sized to RAM, zstd), so swapping early is cheaper than dropping page cache. |

Left alone: the `ondemand` CPU governor (700-1000 MHz), no overclock,
NetworkManager and wpa_supplicant (26 MB together; replacing them risks the
only network path), AppArmor, avahi (serves `vna.local`), SSH settings.

The owner decided on 2026-12-06 to keep the stock clock (1000 MHz, no
`over_voltage`). The expected gain was about 10%, and a bad setting would need
the SD card pulled to recover.

`NetworkManager.service` still takes about 78 s to start. The journal shows
the single core busy with netplan generation and parallel unit start, not a
timeout.

## Revert

```sh
sudo cp /boot/firmware/config.txt.pre-tune-20261206 /boot/firmware/config.txt
sudo rm /etc/cloud/cloud-init.disabled /etc/NetworkManager/conf.d/wifi-powersave-off.conf \
  /etc/systemd/journald.conf.d/90-vna-size.conf /etc/sysctl.d/90-vna-zram.conf
sudo systemctl unmask udisks2.service
sudo systemctl enable bluetooth.service e2scrub_all.timer e2scrub_reap.service man-db.timer \
  rpi-eeprom-update.service NetworkManager-wait-online.service apt-daily.timer apt-daily-upgrade.timer
sudo systemctl --global enable mpris-proxy.service
sudo reboot
```
