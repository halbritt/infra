# SYSJOINT NanoVNA-F V2 on Liminal

On 2026-12-05, macOS reported a SYSJOINT NanoVnaPro Virtual ComPort, USB
`0483:5740`, at `/dev/cu.usbmodem00000000001A1`. The instrument's serial
`info` command identified a NanoVNA-F_V2 (50 kHz–3 GHz). Its `version` command
returned 0.6.5 and its reported build time was June 4, 2026 at 16:06:29 CST.
The [manufacturer's model page](https://www.sysjoint.com/index.php?id=65&lang=en&list=2&pid=11&sno=1&tpl=product_detail&uid=17)
listed 0.6.0 as the latest V2 download. No firmware was flashed.

## Antenna identity

**blue tape** is the owner's name for the first Tram-Browning BR-158-S.
All PORT1 antenna sweeps through the [fully seated repeat](https://artifact.harm.org/wyw929/repeat.html)
used this unit. The owner assigned the label after that sweep to distinguish
it from a second BR-158-S.

## Antenna connection clarified by the owner

The owner confirmed the antenna was on PORT2 throughout both antenna runs
below. Those reports contain PORT1 S11. They establish no antenna impedance,
VSWR, resonance or bandwidth. The subsequent first dummy-load attempt also
had the load on PORT2. For a one-port reflection measurement on this model,
attach the load or antenna to PORT1 (TX). PORT2 is the transmission receiver.
The [SYSJOINT user guide](https://www.sysjoint.com/ueditor/php/upload/file/PDF/NanoVNA-F%20V2%20Portable%20Vector%20Network%20Analyzer%20User%20Guide%20V2.0.pdf)
shows the port layout in section 2 and the PORT1 load check in section 4.4.
See the [published setup correction and PORT2-load data](https://artifact.harm.org/2m50bn/port-setup.html).

## VHF measurement on 2026-12-05

Three PORT1 reflection sweeps ran from 30 to 300 MHz with 50 kHz spacing.
Each pass used 27 segments of 201 points. The serial command form was
`scan START_HZ STOP_HZ 201 3`, returning frequency plus real and imaginary S11.
The analysis averaged shared endpoints within each pass before averaging
complex S11 across passes. The instrument reported calibration enabled with
load, open, short and thru terms. The stored calibration plane and accuracy
were unverified. The original 50 kHz–3 GHz, 101-point sweep was restored,
continuous sweeping resumed, and the range, point count and calibration flag
were read back.

Peak mean return loss was 0.170 dB at 134.95 MHz. The port looked close to
an open circuit and no sampled frequency reached 3:1 VSWR. A remote sweep
cannot identify the cause of that mismatch.

- [Rendered HTML, plots, derived values and raw passes](https://artifact.harm.org/acf337/vhf-antenna.html)
- [Complex S11 in Touchstone format](https://artifact.harm.org/acf337/vhf-mean.s1p)
- [Original per-pass CSVs and instrument metadata](https://artifact.harm.org/acf337/acquisition.zip)

## Repeat measurement at 23:03 UTC

On 2026-12-05 three new passes on the same frequency grid again showed nearly
total reflection. Peak mean return loss was 0.087 dB at 132.05 MHz, about 98%
reflected power. Phase was close to zero across VHF, consistent with an open at
the measurement plane. The physical connection and the calibration reference
plane could not be verified remotely. A separate single-segment 101-point sweep
peaked at 0.089 dB. The console's frequency and S11 array readbacks reproduced
all 101 points. The original display sweep and calibration state were verified
again after this check.

[Repeat report with both traces, raw passes and cross-check](https://artifact.harm.org/e5kj3k/vhf-antenna.html)

## Antenna on PORT1 at 23:12 UTC

The owner moved the antenna to PORT1 before this acquisition. Three 30–300 MHz
passes gave a best complex-mean match at 164.00 MHz, with VSWR 1.065:1,
30.06 dB return loss, and input impedance 47.8 − j2.1 Ω. The measured 2:1
interval was 146.25–177.70 MHz. A separate 101-point sweep agreed with the
dense mean to within 0.005 in complex S11. The saved calibration was active,
the dummy-load check was deferred, and the original sweep was restored.

[HTML report, plots and raw measurements](https://artifact.harm.org/j1712y/antenna.html)

### Fleetmap Mexico bank

The [expanded antenna report](https://artifact.harm.org/82fjgx/antenna.html#mexico-bank)
includes three direct PORT1 measurements at each of the six simplex channel
centers from Fleetmap's `fleets/baja-fleet/channels.toml` at `705102f44456`.
The bank measured 1.445:1 to 1.557:1 VSWR. The new report preserves the
full-band data and adds the channel table, raw bank scans and a channel CSV.

### BR-158-S whip extension

The owner identified the antenna as a Tram-Browning BR-158-S and reported
extending the whip approximately 25 mm from fully seated. Three further
passes on the same Mexico bank grid showed higher VSWR on all six channels.
The highest rose from 1.557:1 to 1.734:1 (MX OVR 3). Within 130–190 MHz,
the best sampled match moved from 164.00 MHz to 164.25 MHz (1.118:1).
The owner subsequently clarified the setup. The magnetic NMO base was on a
10 lb weight for both runs. For the seated run the weight was on a plastic box
in the garage. For the extended run the weight sat on the driveway ground.
Both location and whip length changed. These data cannot identify the effect
of extension alone.

[Corrected comparison, plots and channel data](https://artifact.harm.org/0km0fp/whip-comparison.html) (supersedes the [original interpretation](https://artifact.harm.org/gquzm0/whip-comparison.html)).

### PORT1 dummy-load check at 02:09 UTC on 2026-12-06

The owner connected a 4 ft SMA-to-SO-239 coax jumper to PORT1 and fitted
a nominal 50 Ω dummy load (identified by the owner as the 50 W unit) at the SO-239 end. The existing
calibration remained active. Across the six Mexico channel centers, the
three-pass complex mean gave VSWR 1.029–1.031:1 and resistance 48.51–48.67 Ω.
The worst of 201 full-VHF sample points was 1.050:1 at 275.70 MHz. These readings describe the input match of the
terminated jumper. Jumper insertion loss and load tolerance were not measured
separately. The original sweep settings were restored.

[Load report, channel CSV and raw sweeps](https://artifact.harm.org/qf5f81/load.html)

### Fully seated driveway retest

After the dummy-load check the owner reconnected the antenna fully
seated. Comparing only the driveway runs, the approximately +25 mm setting
gave lower VSWR on all six Mexico channels by 0.132–0.143. The worst channel
was MX OVR 3 at 151.820 MHz, 1.734:1 extended versus 1.868:1 seated.
The best sampled match in 130–190 MHz was at 164.25 MHz extended versus
167.10 MHz seated. Both measurements used the driveway weight and mount.
The coax was reconnected between runs and its precise routing was unverified.

[Driveway-only comparison, data and plots](https://artifact.harm.org/cq6b8v/driveway.html)

### Fully seated whip raised on a 4 ft plastic bin

Compared with the fully seated driveway-ground run, the raised setup gave
lower VSWR on MX OVR 3–6. MX OVR 1 and 2 changed by less than 0.005. The worst
channel was MX OVR 3 at both heights, 1.868:1 on the ground and 1.816:1
on the bin. The minimum in 130–190 MHz shifted from 167.10 to 166.20 MHz and
became shallower (1.094:1 to 1.281:1). The owner reported changing the height
with the whip fully seated. The readings cannot identify whether nearby ground,
feedline geometry or another setup difference produced the change.

[Height comparison, channel data and raw sweeps](https://artifact.harm.org/wxceay/height.html)

### Maximum whip extension on the 4 ft plastic bin

The owner set the BR-158-S whip to its maximum available extension. The actual
extension distance was unmeasured. Compared with the preceding seated run on
the bin, the best sampled match moved from 166.20 to 163.65 MHz. MX OVR 1 and 2
improved slightly and the other four measured higher VSWR. The worst channel
was MX OVR 3, 1.816:1 seated and 1.840:1 extended. All six remained below 2:1.

[Same-height length comparison, channel data and raw sweeps](https://artifact.harm.org/b3xvce/length.html)

### Fully seated repeat after maximum extension

The owner fully seated the whip again. The comparison assumes the mount and
weight remained on the 4 ft bin. The 130–190 MHz minimum returned to 166.95 MHz
(1.247:1), compared with 166.20 MHz (1.281:1) on the first seated run and
163.65 MHz (1.247:1) at maximum extension. All six Mexico channels increased
by 0.170–0.197 VSWR from the first seated run. MX OVR 3 and 4 both read
2.010:1. The largest within-run spread at a channel across the two seated
runs was 0.012. Stored calibration and electrical delay matched across runs.

[Repeat comparison, plots, channel data and raw sweeps](https://artifact.harm.org/wyw929/repeat.html)

### Second BR-158-S, fully seated

The owner installed the second BR-158-S fully seated in the same location.
Its best sampled match in 130–190 MHz was 1.236:1 (19.53 dB return loss) at
163.60 MHz, 2.60 and 3.35 MHz below the two fully seated blue tape runs.
All six Mexico channels measured between the two corresponding blue tape
readings. The second unit ranged from 1.787:1 at 154.600 MHz (MX OVR 2)
to 1.911:1 at 151.820 MHz (MX OVR 3).

[Second antenna comparison, full VHF sweep and raw data](https://artifact.harm.org/cmz9fe/second.html)

### PORT2 wire reception at approximately 15 ft

The owner reported a wire just under 19 inches long on a right-angle PORT2
connector, about 15 ft from the whip. Three scans recorded complex S11 and
S21 on the Mexico bank grid. Median S21 at the six channel centers ranged
from −91.6 to −82.6 dB. The smallest three-pass range at a single channel
was 6.3 dB and the largest was 20.2 dB. PORT1 VSWR was 1.788–1.916:1.
Without a PORT2 background measurement, the contribution from the wire
remains unresolved.

[PORT2 trace, channel readings and raw data](https://artifact.harm.org/mwee51/port2.html)

### Small SMA part attached directly to PORT1

The small SMA part from the NanoVNA case behaved like a 50 Ω termination.
Across 201 points from 30 to 300 MHz the median indicated VSWR was 1.0019:1
and the highest was 1.0066:1 at 40.80 MHz. At 151.820 MHz the indicated
impedance was 49.94 + j0.08 Ω. These are three-pass complex means using the
stored calibration. The part's power rating and precision grade are unknown.

[Direct SMA load check, channel readings and raw sweeps](https://artifact.harm.org/v9d1d1/load.html)

### PORT2 background with the small SMA termination

The owner moved the verified SMA load to PORT2. Over three passes through
151.80–154.65 MHz, the pooled median S21 was −85.3 dB with the termination,
the same to 0.1 dB as the earlier wire run. Terminated medians at the six
Mexico channels ranged from −93.9 to −81.8 dB. The three-pass ranges overlapped
on every channel. PORT1 measured like an open circuit during this run and
had the whip connected during the wire run, limiting the comparison.
These S21 levels include any leakage and receiver noise with the source active.

[Background comparison, channel readings and raw sweeps](https://artifact.harm.org/wfvmer/background.html)

## NanoVNA-H cross-check on the second BR-158-S

Liminal enumerated the replacement analyzer as NanoVNA-H on
`/dev/cu.usbmodem4001`. Its USB console reported firmware 1.2.50,
an STM32F072xB, 101 points, 1 kHz measurement bandwidth, active calibration
and zero electrical delay. The owner confirmed the same antenna and location.
The comparison assumes the second whip remained fully seated.

Three CH0 reflection passes covered 30–300 MHz at 50 kHz spacing. The H and
F V2 tuning sweeps each found the best sampled match at 163.60 MHz, at
1.244:1 and 1.236:1 respectively. The H measured 2:1 or better across
150.65–175.75 MHz. At the six exact Mexico channel centers its readings were
0.002–0.011 higher than the F V2, with a worst VSWR of 1.922:1 at 151.820 MHz.
The agents used each analyzer's existing calibration. The H's initial sweep
and calibration status were verified after acquisition.

[Instrument comparison, channel readings and raw sweeps](https://artifact.harm.org/996ugn/comparison.html)
