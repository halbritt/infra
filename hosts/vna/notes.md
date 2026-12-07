# vna operational notes

On 2026-12-06, key-authenticated SSH from proximal to `halbritt@vna.local`
succeeded and `sudo` needed no password. The image was written with Raspberry
Pi Imager (cloud-init `nocloud` seed on the boot partition). Hardware and OS
fields in `machine.yaml` came from `/proc/device-tree/model`, `/proc/cpuinfo`,
`/etc/os-release`, `/etc/debian_version`, `uname` and `lsblk`.

The owner named the host for VNA work. No instrument was attached on
2026-12-06; the only USB device was a Logitech K200 keyboard.

SSH still accepts passwords (`PasswordAuthentication yes`, the image default).
This was left unchanged.

The HDMI console uses the firmware framebuffer (`/dev/fb0`) since the KMS
driver was turned off. See [system tuning](config/system-tuning/README.md).
