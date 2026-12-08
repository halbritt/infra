# vna changelog

## 2026-12-06

- Enrolled the Raspberry Pi Zero W Rev 1.1 (`vna.local`, Raspberry Pi OS Lite
  trixie 13.6) after verifying SSH access and live host facts.
- Ran `apt-get update && apt-get full-upgrade`: nothing to upgrade; the image
  was current (kernel 6.18.65+rpt-rpi-v6).
- Tuned memory and CPU use and rebooted. `MemTotal` rose from 437 MB to 486 MB
  and boot time fell from 5 min 19 s to 2 min 23 s. See
  [system tuning](config/system-tuning/README.md).
- Installed Tailscale 1.106.4. The owner authorized the join; the node is
  `vna` at `100.90.97.109`, verified by ping and SSH from proximal. See [Tailscale](config/tailscale/README.md).
- The owner connected the SYSJOINT NanoVNA-F V2. vna rebooted around the time
  of the connection; the owner had jostled the power connector. After the boot the serial link
  answered `info`, `version`, `sweep` and five complete 101-point data reads.
  See the [instrument record](config/nanovna/README.md).
- Installed the Python tools for NanoVNA work from apt: pyserial 3.5, numpy
  2.2.4, scikit-rf 1.6.2 (with scipy and pandas), matplotlib 3.10.1 and pip.
  Verified by reading a sweep and writing a Touchstone file and a plot. See the
  [instrument record](config/nanovna/README.md#python-tools).

## 2026-12-07 (UTC)

- Added `acquire.py` (pyserial only) and ran the first antenna sweep through
  vna: blue tape on PORT1, best match 1.365:1 at 139.65 MHz, Mexico channels
  2.54-2.64:1. Processing ran on proximal. See the
  [instrument record](config/nanovna/README.md#blue-tape-on-port1-2026-12-07-0343-utc).
- The owner explained the low 139.65 MHz match: an extra-long copper wire was in
  the antenna for that run. Record and published report corrected.
- Repeat sweep at 07:59 UTC: best match 1.285:1 at 145.30 MHz, Mexico channels
  1.74-1.85:1. Added `process.py` for reports on proximal.
- Third sweep at 08:15 UTC: best match 1.283:1 at 156.25 MHz, Mexico channels
  1.31-1.35:1.
- Fourth sweep at 15:42 UTC: best match 1.338:1 at 149.60 MHz, Mexico channels
  1.36-1.40:1.
- Measured S21 from blue tape to a receive antenna on PORT2: about -43 dB on the
  Mexico channels, 40 dB above the terminated background. Not an ERP figure.
- Ten-pass S21 test over 140-160 MHz at 10 kHz: peak -39.24 dB near 147.79 MHz;
  two passes disturbed and excluded.
- Repeat S21 test at 16:33 UTC: peak -39.48 dB near 147.89 MHz, all ten passes
  clean; PORT1 match had moved to 156.35 MHz. Added `process_s21.py`.
- The owner reported that the receive antenna is an amateur dual-band handheld
  antenna, and that run 4 and the 16:16 UTC transmission run had a wire taped
  to the top of blue tape extending it about 25 mm; it was removed for the
  16:33 UTC run, which is at the same length as run 3. The owner is working
  on a flatter receive antenna.
- Fifth sweep at 18:53 UTC with about 12 mm of wire taped on: best match
  1.325:1 at 149.70 MHz, Mexico channels 1.34-1.38:1. Nearly the same as the
  25 mm wire; the linear tuning rate did not hold.
- Sixth sweep at 19:50 UTC after the owner lengthened the antenna very
  slightly: best match 1.286:1 at 156.00 MHz, Mexico channels 1.30-1.32:1.
- The owner reported that the element in blue tape is 8 AWG copper wire, used
  to find a length for a stainless whip.
- The owner measured the copper element of run 6: 843 mm exposed.
