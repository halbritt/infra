# SYSJOINT NanoVNA-F V2 on vna

This is the same instrument recorded under
[Liminal](../../../liminal/config/nanovna/README.md) (USB serial number
`00000000001A`). The owner moved it to vna on 2026-12-06.

## Serial link check on 2026-12-06

| Item | Observed |
|---|---|
| USB | `0483:5740` SYSJOINT NanoVnaPro Virtual ComPort, full speed, on the Zero W's single OTG data port |
| Driver and device | `cdc_acm`, `/dev/ttyACM0`, group `dialout` (`halbritt` is a member) |
| Stable path | `/dev/serial/by-id/usb-SYSJOINT_NanoVnaPro_Virtual_ComPort_00000000001A-if00` |
| `info` | `NanoVNA-F_V2`, 50k ~ 3GHz, build Jun 4 2026 16:06:29 CST |
| `version` | 0.6.5 |
| `sweep` | 50000 3000000000 101 (unchanged; only read) |
| Data reads | Five passes of `data 0` and `frequencies`: 101 points each, every pass complete, 0.14-0.42 s per command |
| Power | `vcgencmd get_throttled` = `0x0` after the reads |

Only read commands were sent. No sweep, calibration or firmware setting was
changed.

The check used Python's standard library (`termios`); `pyserial` is not
installed. Use the `by-id` path, not `ttyACM0`.

## Reboot when the instrument was connected

When the owner connected the instrument at about 17:20 PST, vna left the
network and came back with a fresh boot (up 2 minutes at 17:23:50). The cause
was not established: the journal is volatile, so nothing survives from the
earlier boot, and `get_throttled` only covers the current boot.
