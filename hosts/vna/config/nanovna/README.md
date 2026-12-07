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

This check used Python's standard library (`termios`), before the tools below
were installed. Use the `by-id` path, not `ttyACM0`.

## Python tools

Installed 2026-12-06 at the owner's request, from the Raspbian apt repository
(prebuilt for ARMv6; no pip builds, no virtual environment):

```sh
sudo apt-get install --no-install-recommends python3-serial python3-numpy \
  python3-scikit-rf python3-matplotlib python3-pip
```

| Package | Version | Use |
|---|---|---|
| `python3-serial` | 3.5-2 | Serial commands to the instrument |
| `python3-numpy` | 1:2.2.4+ds-1 | Complex S-parameter arrays |
| `python3-scikit-rf` | 1.6.2-1 | Touchstone files, VSWR, impedance, calibration maths |
| `python3-scipy` | 1.15.3-1 | Pulled in by scikit-rf |
| `python3-pandas` | 2.2.3+dfsg-9+rpi1 | Pulled in by scikit-rf |
| `python3-matplotlib` | 3.10.1+dfsg1-4 | Plots to file (`Agg` backend; there is no display server) |
| `python3-pip` | 25.1.1+dfsg-1+rpt1 | For later additions |

The install took 333 MB of disk and 14 minutes of CPU. Root is at 2.8 GB of 29 GB.

Verified against the instrument: pyserial read `version` (0.6.5),
`frequencies` and `data 0` (101 points); scikit-rf built a one-port network,
wrote `check.s1p` and read it back equal; matplotlib saved a PNG of |S11|.
The test files were removed.

Cost on this board: `import serial, numpy` takes 2 s; `import skrf` takes
33 s (scipy and pandas load on one ARMv6 core); the whole check peaked at
115 MB RSS. For repeated sweeps, keep one Python process running, or acquire
here with pyserial and numpy only and analyse on another host.

## Reboot when the instrument was connected

When the owner connected the instrument at about 17:20 PST, vna left the
network and came back with a fresh boot (up 2 minutes at 17:23:50). The owner
reported the cause: the power connector was jostled while connecting the
instrument. It was not a brownout from the USB load.
