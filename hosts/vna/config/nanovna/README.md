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
115 MB RSS. The owner decided on 2026-12-06: acquire on vna with pyserial only and do
all processing on proximal.

## Acquisition

[`acquire.py`](acquire.py) is installed at `~/nanovna/acquire.py` on vna. It
uses pyserial only. It reads `info`, `version`, `sweep`, `cal` and `edelay`,
runs segmented `scan START STOP POINTS 3` commands (201 points a segment),
writes one CSV per pass plus `metadata.json`, then restores the display sweep
and sends `resume`. It never changes calibration. Runs go to
`~/nanovna/runs/<UTC time>-<label>/` on vna and are copied with `rsync` to the
same path on proximal for processing.

```sh
python3 ~/nanovna/acquire.py --start 30000000 --stop 300000000 --step 50000 \
  --passes 3 --label "..." --out ~/nanovna/runs/<run>/vhf
```

A full 30-300 MHz pass (5,401 frequencies in 27 segments) takes 89 s.

## Blue tape on PORT1, 2026-12-07 03:43 UTC

First sweep through vna. The owner reported the antenna (blue tape, the first
BR-158-S, with an extra-long copper wire as explained below) connected and the instrument power cycled. The mount, location,
whip setting and feedline were not reported for this run. Stored calibration
was active (`load open short thru`), electrical delay 0, firmware 0.6.5; the
sweep read back `50000 3000000000 101` before and after.

Three 30-300 MHz passes at 50 kHz spacing, complex mean after averaging shared
segment endpoints:

- Best match 1.365:1 at 139.65 MHz (16.23 dB return loss, 42.0 + j11.9 ohm).
- 2:1 interval 128.30-146.05 MHz. A second dip reached 2.09:1 near 251 MHz.
- Largest pass-to-pass difference in complex S11 at any frequency: 0.016.

Three passes at 10 kHz spacing over 151.80-154.65 MHz, read at the six
Fleetmap Mexico channel centers:

| Channel | MHz | VSWR (mean) | Pass range | Impedance (ohm) |
|---|---|---|---|---|
| MX OVR 3 | 151.820 | 2.543 | 2.538-2.545 | 50.8 + j48.8 |
| MX OVR 4 | 151.880 | 2.542 | 2.536-2.547 | 52.4 + j49.4 |
| MX OVR 5 | 152.930 | 2.560 | 2.556-2.563 | 91.9 + j51.1 |
| MX OVR 6 | 153.320 | 2.575 | 2.569-2.580 | 110.9 + j40.4 |
| MX OVR 1 | 154.570 | 2.642 | 2.639-2.646 | 115.8 - j39.8 |
| MX OVR 2 | 154.600 | 2.641 | 2.639-2.644 | 114.3 - j41.1 |

This differs from every blue tape run recorded under Liminal on 2026-12-05
and 2026-12-06, where the best match lay between 163.65 and 167.10 MHz and
the Mexico channels read 1.45-2.01:1. The minimum is now about 25 MHz lower.
The owner explained after the run: "I put an extra long copper wire in there,
thus the 139mhz peak." This run therefore measured a longer radiator, not the
stock blue tape whip. The wire length, mount and location are unrecorded.

Raw passes, `vhf-mean.s1p` and `vhf-vswr.png` are in
`~/nanovna/runs/20261207T0343Z-blue-tape/` on proximal.

[HTML report, plots, channel data and raw passes](https://artifact.harm.org/8ab00j/blue-tape.html) (supersedes the
[first version](https://artifact.harm.org/gqdxgg/blue-tape.html), which called the shift unexplained, and an
[intermediate version](https://artifact.harm.org/9wdhs7/blue-tape.html) whose wording about the wire was the agent's guess).

## Repeat sweep, 2026-12-07 07:59 UTC

The owner asked for the sweep again. Same grids, three passes each, same
calibration state and sweep readback. What changed in the antenna or its
surroundings since the first run was not reported.

- Best match 1.285:1 at 145.30 MHz (18.07 dB return loss, 64.3 - j0.7 ohm),
  5.65 MHz above the first run.
- 2:1 interval 136.35-156.75 MHz, which now covers the Mexico bank.
- Mexico channels 1.740:1 (MX OVR 3, 151.820 MHz) to 1.849:1 (MX OVR 2,
  154.600 MHz); the first run read 2.54-2.64:1.
- Largest pass-to-pass difference in complex S11: 0.015. Largest difference
  between the two runs' means: 0.352, so the change is in the setup, not noise.

[Repeat report with both traces, channel data and raw passes](https://artifact.harm.org/64c1df/index.html).
Raw data: `~/nanovna/runs/20261207T0759Z-blue-tape-rerun/` on proximal.

## Third sweep, 2026-12-07 08:15 UTC

Same grids, passes, calibration state and sweep readback. What the owner
changed since run 2 was not reported.

- Best match 1.283:1 at 156.25 MHz (18.13 dB return loss, 59.2 + j10.0 ohm),
  10.95 MHz above run 2 and 16.60 MHz above run 1.
- 2:1 interval 144.95-164.90 MHz.
- Mexico channels 1.305:1 (MX OVR 1 and 2) to 1.346:1 (MX OVR 3); run 2 read
  1.74-1.85:1.
- Largest pass-to-pass difference in complex S11: 0.012. Largest difference
  from run 2's mean: 0.376.

[Third report with runs 2 and 3 overlaid, channel data and raw passes](https://artifact.harm.org/xqfwha/index.html).
Raw data: `~/nanovna/runs/20261207T0815Z-blue-tape-run3/` on proximal.

## Fourth sweep, 2026-12-07 15:42 UTC

Same grids, passes, calibration state and sweep readback, about seven and a
half hours after run 3. The owner said later that a wire taped to the top of the antenna, extending it
about 25 mm, was in place (see the 16:33 UTC transmission run).

- Best match 1.338:1 at 149.60 MHz (16.80 dB return loss, 43.1 - j11.7 ohm),
  6.65 MHz below run 3. The minimum is now below the Mexico bank; in run 3 it
  was above.
- 2:1 interval 142.70-161.95 MHz.
- Mexico channels 1.358:1 (MX OVR 3) to 1.401:1 (MX OVR 2); run 3 read
  1.31-1.35:1.
- Largest pass-to-pass difference in complex S11: 0.013. Largest difference
  from run 3's mean: 0.135.

[Fourth report with runs 3 and 4 overlaid, channel data and raw passes](https://artifact.harm.org/3tec42/index.html).
Raw data: `~/nanovna/runs/20261207T1542Z-blue-tape-run4/` on proximal.

## Transmission to a receive antenna on PORT2, 2026-12-07 15:55 UTC

The owner reported an antenna on the receive port and suggested testing ERP.
`acquire.py --s21` recorded S11 and S21 (`scan ... 7`): three 30-300 MHz
passes and five passes over the Mexico bank grid. The receive antenna's type,
gain, match and distance from blue tape were not reported.

- Mexico channel medians: S21 -42.6 dB at 151.820 MHz falling to -44.0 dB at
  154.570 MHz. The five passes agree within 0.6 dB on every channel.
- That is about 40 dB above the terminated PORT2 background recorded under
  Liminal on 2026-12-06 (-85.3 dB pooled median).
- Highest S21 in 30-300 MHz: -36.8 dB near 63.9 MHz. The median falls from
  -42.9 dB in 120-150 MHz to -67.0 dB in 270-300 MHz.
- PORT1 during this run: best match 1.338:1 at 149.90 MHz; mismatch loss on
  the Mexico channels about 0.1 dB.

This is a relative path measurement, not ERP. An ERP figure needs the receive
antenna's gain, the separation (far field: several metres at 2 m wavelength),
and the transmitter power. Coupling along the two coax shields was not
excluded.

[Transmission report, channel data and raw passes](https://artifact.harm.org/d2tda0/index.html).
Raw data: `~/nanovna/runs/20261207T1555Z-s21-rx-antenna/` on proximal.

## Transmission, 140-160 MHz at 10 kHz, 2026-12-07 16:16 UTC

The owner asked for a more precise transmission test over 140-160 MHz. Ten
passes of 2,001 frequencies, about 42 s each, S11 and S21, same antennas.

- Passes 4 and 5 were disturbed: from about 142 MHz in pass 4 to about
  147 MHz in pass 5 (roughly a minute around 16:19 UTC) S21 read up to 8 dB
  low. PORT1's complex S11 stayed within 0.004 of pass 1 throughout, so the
  change was in the path or the receive antenna, not in blue tape. The owner
  said afterwards: "I think I walked in front of the receive antenna."
- Result from passes 6-10 (complex mean): S21 peaks at -39.24 dB near
  147.79 MHz (201 kHz smoothing) and is within 3 dB of the peak from 144.88 to
  151.35 MHz. It reads -51.9 dB at 140 MHz and -52.5 dB at 160 MHz.
- Repeatability across passes 6-10: median standard deviation 0.15 dB, worst
  0.95 dB. Passes 1-3 read a median 0.49 dB higher than passes 6-10.
- Mexico channels: -42.56 dB (151.820), -42.58 (151.880), -43.79 (152.930),
  -44.26 (153.320), -44.62 (154.570), -44.49 (154.600).
- PORT1 best match 1.335:1 at 149.74 MHz.

Still a relative path figure; the receive antenna, distance and shield
coupling remain uncharacterised.

[140-160 MHz transmission report, all passes and data](https://artifact.harm.org/mmu13x/index.html)
(supersedes the [first version](https://artifact.harm.org/pzakwf/index.html), which left the cause open).
Raw data: `~/nanovna/runs/20261207T1616Z-s21-140-160/` on proximal.

## Transmission repeat, 140-160 MHz, 2026-12-07 16:33 UTC

Same grid and ten passes. All ten were clean (each within 0.17 dB of the
all-pass median); median standard deviation 0.19 dB, worst 0.75 dB.

- S21 peak -39.48 dB near 147.89 MHz; within 3 dB from 144.66 to 151.81 MHz.
  The 16:16 run peaked at -39.21 dB near 147.80 MHz.
- Change from the 16:16 run across the band: median -0.12 dB, range -1.44 to
  +1.52 dB.
- Mexico channels: -42.46 dB (151.820), -42.69 (151.880), -43.32 (152.930),
  -43.55 (153.320), -43.95 (154.570), -44.02 (154.600).
- PORT1 best match moved to 1.283:1 at 156.35 MHz, from 1.335:1 at
  149.74 MHz in the 16:16 run. The antenna on PORT1 was therefore changed
  between the runs; the owner did not report what was changed.
- The S21 peak stayed near 147.8 MHz while the PORT1 match moved 6.6 MHz.
  Reading (agent's): the shape of S21 over this band is set mostly by the
  receive antenna and the path. Not tested.
- The owner said afterwards: "the rx antenna is an amateur radio HT dual band
  antenna....  I shortened the antenna about 25mm", and then: "an earlier run
  was at the current length, I taped a bit of wire to the top of the antenna
  extending it about 25mm then removed it for the last sweep."
- Sequence this gives (the matching of runs to lengths is the agent's, from
  the measured match): run 3 at 08:15 UTC and this run are at the same length
  (156.25 and 156.35 MHz); run 4 at 15:42 UTC and the 16:16 UTC transmission
  run had the taped wire, about 25 mm longer (149.60 and 149.74 MHz). The
  match moved about 0.26 MHz per mm (6.6 MHz for about 25 mm), and returned
  to within 0.1 MHz when the wire was removed.
- A dual-band amateur handheld antenna is normally made for 144-148 MHz. That
  agrees with the S21 peak near 147.8 MHz and with the reading above. The
  receive antenna's model, gain and distance are still not reported.

[Repeat transmission report with both runs overlaid](https://artifact.harm.org/zymmud/index.html).
Raw data: `~/nanovna/runs/20261207T1633Z-s21-140-160-run2/` on proximal.

## Fifth sweep, 12 mm wire added, 2026-12-07 18:53 UTC

Same grids, passes, calibration state and sweep readback as run 4. The owner
taped about 12 mm of wire to the top of blue tape first (owner's estimate),
after the agent predicted that 12 mm would put the best match near 153.2 MHz.

- Best match 1.325:1 at 149.70 MHz (17.09 dB return loss, 44.5 - j12.1 ohm).
  The prediction was wrong: this is 0.1 MHz from run 4 with about 25 mm of
  wire (149.60 MHz).
- Mexico channels 1.340-1.379:1; bare (run 3) they were 1.305-1.346:1.
- The 12 mm and 25 mm curves differ by at most 0.04 in |S11| over
  140-165 MHz. The minimum is broad and shallow, so its frequency is a poor
  measure of tuning. Centre of the band under 1.5:1: 154.65 MHz bare,
  152.38 MHz with 12 mm, 151.93 MHz with 25 mm.
- The linear rate of 0.26 MHz per mm recorded with the 16:33 UTC run does not
  hold: most of the change comes with the first 12 mm. Cause not established.

[Run 5 report, overlaid on run 3](https://artifact.harm.org/umbt74/index.html).
Raw data: `~/nanovna/runs/20261207T1853Z-blue-tape-run5/` on proximal.

## Sixth sweep, lengthened very slightly, 2026-12-07 19:50 UTC

Same grids, passes, calibration state and sweep readback as run 4. The owner
said: "try again, lengthened very slightly." The amount was not reported. The
taped wire of run 5 is taken to be removed, because the curve is back at the
bare position; the owner did not say so, and the published report states it
as fact.

- Best match 1.286:1 at 156.00 MHz (18.05 dB return loss, 57.7 + j11.1 ohm);
  run 3, before lengthening, was 1.283:1 at 156.25 MHz.
- Mexico channels 1.296-1.322:1; in run 3 they were 1.305-1.346:1.
- Centre of the band under 1.5:1: 154.45 MHz, against 154.65 MHz in run 3.
- The shift is about 0.2 MHz down. Run 3 is about eleven and a half hours
  older, so drift or changed surroundings may account for part of it.

- The owner said afterwards: "it's also an 8awg copper wire... I'll use it to
  get close on a stainless whip". The element in blue tape for this run is
  therefore 8 AWG copper wire, not the stock whip. Which earlier runs used
  the copper wire, and its exposed length, were not reported.

- The owner then measured the copper wire: "843mm exposed length". This is
  the length for run 6 (best match 156.00 MHz, band centre under 1.5:1 at
  154.45 MHz). Insertion depth was not reported.
- Comparison (agent's): the stock whip on blue tape at 772 mm exposed gave a
  best match of 163.65 MHz on 2026-12-06 (different element diameter,
  location and day). That is 71 mm and 7.65 MHz, about 0.11 MHz per mm. The
  two BR-158-S units differed by 0.12 MHz per mm. Treat about 0.1 MHz per mm
  as a rough trim rate only.

[Run 6 report, overlaid on run 3](https://artifact.harm.org/64m9ez/index.html).
Raw data: `~/nanovna/runs/20261207T1950Z-blue-tape-run6/` on proximal.

## Tram 1410 discone on PORT1, 2026-12-10 19:12 UTC

The owner said: "there is a nanovna-f v2 with an antenna connected to what I
think is port 1. go run a sweep on it." The antenna, feedline and location
were not reported. Same grids and passes as run 4 (S11 only), stored
calibration active (`load open short thru`), electrical delay 0, sweep read
back `50000 3000000000 101` before and after, `get_throttled` 0x0. vna had
been up 7 minutes when the run started.

- VSWR is under 2:1 from 113.55 MHz to the 300 MHz end of the sweep, and
  rises steadily below 100 MHz (above 5:1 under 50 MHz). There is no single
  resonance.
- Regular ripple with a period of about 8.3 MHz across the whole sweep,
  between about 1.05:1 and 1.8:1 above 120 MHz. Agent's reading: two
  reflections separated by roughly 14 to 15 m of coax at a velocity factor of
  0.8. Not confirmed.
- 140-175 MHz: return loss 11.1 to 26.5 dB. Mexico channels 1.11-1.34:1.
- Largest pass-to-pass difference in complex S11 0.066 at 94.1 MHz; all seven
  frequencies above 0.02 lie between 88 and 106 MHz (FM broadcast band), and
  the median is 0.0012.

- The owner identified it after the run: "a tram 1410 on 25ft of RG8x mostly
  coiled up, in the attic, probably near some metal".
- Time-domain transform of S11 (agent's): the larger reflection is 139 ns
  away (round trip), 16.6 m or 54.5 ft of cable at a velocity factor of 0.80;
  a smaller one, a little under half its size, is 19.5 ns away (2.3 m, 7.7 ft
  from the instrument). This replaces the 14 to 15 m ripple estimate above.
  The owner then corrected the cable length: "50ft, not 25", which agrees.
  The owner then described the feedline: "there is an sma-so239 pigtail that
  is ~6ft and then the RG8x which is 50ft". The near reflection is therefore
  the SO-239 joint at the end of the pigtail: 19.5 ns round trip is 6.3 ft at
  a velocity factor of 0.66 (pigtail cable type not reported). The remaining
  119.5 ns to the antenna is 47 ft at 0.80 or 50 ft at 0.85.
- Antenna alone (agent's estimate): far reflection separated by time gating
  and corrected for 50 ft of RG-8X at an assumed 4.5 dB per 100 ft at
  150 MHz. VSWR about 1.9 at 120 MHz, 1.45 at 150, 1.6 at 160, 1.8 at 175,
  2.3 at 200-225, 1.5 at 275 MHz.

[Report, overlaid on run 6](https://artifact.harm.org/wutmu3/index.html).
Raw data: `~/nanovna/runs/20261210T1912Z-port1-antenna/` on proximal.

## Tram 1410, pigtail removed, 2026-12-10 19:33 UTC

The owner said: "run the sweep again, I've removed the pigtail". Same
antenna, 50 ft RG-8X, grids, passes and calibration state as the 19:12 UTC
run; sweep read back unchanged, `get_throttled` 0x0. How the cable now joins
the SMA port was not reported.

- Antenna reflection at 119.6 ns round trip (138.5 ns with the pigtail): 50 ft
  at a velocity factor of 0.85.
- The second reflection remains, now at the port (0.6 ns), about 0.11 in size
  (0.08 before). It belongs to the SMA to SO-239 transition, not the pigtail
  cable. The ripple remains and is slightly larger; VSWR at the instrument
  passes 2:1 between about 175 and 230 MHz.
- Antenna reflection at 150 MHz 0.141 against 0.109: the pigtail lost about
  1.1 dB each way.
- Antenna alone (agent's estimate, time gated, 4.5 dB per 100 ft at 150 MHz
  assumed): VSWR about 2.1 at 120 MHz, 1.7 at 140, 1.6 at 150, 1.75 at 160,
  2.2 at 175, 2.8 at 200-225, 2.0 at 250, 1.45 at 275 MHz. This supersedes
  the estimate in the 19:12 UTC section, which did not include pigtail loss.
- 140-175 MHz at the instrument: return loss 9.3 to 28.6 dB. Mexico channels
  1.13-1.36:1.

[Report, overlaid on the 19:12 UTC run](https://artifact.harm.org/9g55fe/index.html).
[Combined page for both sweeps, with the time-domain and antenna-only plots](https://artifact.harm.org/3hm5b9/index.html).
Raw data: `~/nanovna/runs/20261210T1933Z-tram1410-no-pigtail/` on proximal.

## Antenna work summary

The whip-length search for blue tape (lengths, trim rate, plan for the
stainless whip, Touchstone files of runs 1-6) is summarised in
`~/git/antenna/designs/br158s_whip/README.md` (`halbritt/antenna`). This file
stays the per-run record.

## Processing

[`process.py`](process.py) runs on proximal (numpy and matplotlib). Given a
run directory from `acquire.py` it writes `report/` with `index.html`, plots,
`vhf-mean.s1p`, `channels.csv` and the raw passes, and can overlay an earlier
run with `--compare`. [`process_s21.py`](process_s21.py) does the same for
`acquire.py --s21` band runs and sets aside passes that differ from the
all-pass median by more than 1 dB. [`tdr_report.py`](tdr_report.py) takes one
or more processed S11 runs, locates the reflections along the feedline in the
time domain and estimates the antenna alone after cable loss. Publish with `artifact publish RUN/report/ --entry index.html`.

## Reboot when the instrument was connected

When the owner connected the instrument at about 17:20 PST, vna left the
network and came back with a fresh boot (up 2 minutes at 17:23:50). The owner
reported the cause: the power connector was jostled while connecting the
instrument. It was not a brownout from the USB load.
