# NanoVNA serial port access

The NanoVNA-H4 (USB `0483:5740`, manufacturer string `nanovna.com`) appears as
`/dev/ttyACM*`, which is `root:dialout 0660` by default. `halbritt` is in
`plugdev`, not `dialout`, so agents could reach it only with `sudo`.

`70-nanovna.rules` is installed at `/etc/udev/rules.d/70-nanovna.rules`. It sets
group `plugdev`, mode `0660`, tag `uaccess`, and the stable name `/dev/nanovna`.
It matches the manufacturer string, so other STM32 virtual COM ports keep the
default.

- Install or update: `sudo install -m 0644 70-nanovna.rules /etc/udev/rules.d/ && sudo udevadm control --reload && sudo udevadm trigger --action=change /dev/ttyACM0`
- Check: `ls -l /dev/nanovna /dev/ttyACM0` shows the symlink and group `plugdev`.
- Undo: `sudo rm /etc/udev/rules.d/70-nanovna.rules && sudo udevadm control --reload`, then replug.

Users: `~/git/antenna` (`scripts/nanovna.py`), firmware work in `~/git/NanoVNA-H`.
