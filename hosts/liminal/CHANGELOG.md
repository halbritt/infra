# Liminal changelog

## 2026-12-05

- Enrolled the Apple M4 MacBook Air after verifying SSH access and live host facts.
- Identified the SYSJOINT NanoVNA-F V2, checked vendor firmware availability,
  and acquired three full-VHF S11 sweeps. Firmware remained at 0.6.5 because
  the manufacturer's published V2 release was older. See the
  [instrument record](config/nanovna/README.md).
- Repeated the VHF sweep at 23:03 UTC. A separate unsegmented scan confirmed
  the open-like PORT1 response. The [repeat report](https://artifact.harm.org/e5kj3k/vhf-antenna.html)
  includes both runs for comparison.
- Corrected the setup attribution for both reports after the owner identified
  PORT2 as the antenna connection. Both sweeps measured PORT1 S11. The initial
  dummy-load check had the load on PORT2 as well.
- Acquired the antenna on PORT1 at 23:12 UTC and published its
  [VHF match and bandwidth](https://artifact.harm.org/j1712y/antenna.html).
- Added direct PORT1 readings for Fleetmap's six Mexico bank frequencies to the
  [antenna report](https://artifact.harm.org/82fjgx/antenna.html#mexico-bank).
- Compared the fully seated BR-158-S whip with approximately 25 mm of extension.
  The owner later clarified that the seated run was in the garage and the extended
  run was on the driveway ground. All six centers measured lower VSWR in the garage.
- Measured the owner’s nominal 50 Ω load through a 4 ft SMA-to-SO-239 jumper
  on PORT1 with the stored calibration active. All six Mexico channel centers read close to 1.03:1.
- Measured the fully seated BR-158-S on the driveway after the load check.
  In the driveway-only comparison, the extended whip matched better on all
  six Mexico channels.
- Compared the fully seated BR-158-S on a 4 ft plastic bin with the previous
  fully seated driveway-ground measurement. The worst Mexico-channel VSWR
  decreased from 1.868:1 to 1.816:1.
- Compared the two whip positions on the raised bin. The maximum extension
  shifted the dip down 2.55 MHz and the worst Mexico channel rose to 1.840:1.
- Repeated the fully seated BR-158-S measurement after maximum extension.
  The best match returned to 166.95 MHz. All six Mexico channel readings
  rose by 0.170–0.197 VSWR compared with the first seated run on the bin.
- Swept the second BR-158-S fully seated at the same location. Its best match
  in 130–190 MHz occurred at 163.60 MHz. Each Mexico channel fell between the
  two fully seated blue tape readings.
- Measured PORT1-to-PORT2 transmission with the wire about 15 ft from the
  whip. Channel medians ranged from −91.6 to −82.6 dB across three passes.
- Checked the small SMA part directly on PORT1. It measured close to 50 Ω
  across VHF, with a worst sampled VSWR of 1.0066:1.
- Measured the PORT2 background with the directly attached SMA termination.
  The pooled median S21 was −85.3 dB. PORT1 showed an open-circuit response.
- Swept the second antenna with the replacement NanoVNA-H. It reproduced the
  F V2 tuning peak at 163.60 MHz and agreed within 0.011 VSWR on all Mexico channels.
