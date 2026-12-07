#!/usr/bin/env python3
"""Acquire segmented S11 (and optionally S21) scans from a NanoVNA-F V2.

Runs on vna with pyserial only. Writes one CSV per pass and a metadata JSON.
Processing happens on another host. The display sweep is read first and
restored afterwards; calibration is never changed.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys
import time

import serial

PORT = "/dev/serial/by-id/usb-SYSJOINT_NanoVnaPro_Virtual_ComPort_00000000001A-if00"
PROMPT = b"ch> "


class Vna:
    def __init__(self, port: str) -> None:
        self.s = serial.Serial(port, 115200, timeout=15)
        self.s.reset_input_buffer()
        self.s.write(b"\r")
        self.s.read_until(PROMPT)

    def cmd(self, text: str) -> list[str]:
        self.s.write((text + "\r").encode())
        raw = self.s.read_until(PROMPT)
        if not raw.endswith(PROMPT):
            raise RuntimeError(f"no prompt after {text!r}: {raw[-80:]!r}")
        lines = raw[: -len(PROMPT)].decode(errors="replace").splitlines()
        return [line.strip() for line in lines[1:] if line.strip()]


def segments(start: int, stop: int, step: int, points: int) -> list[tuple[int, int, int]]:
    out = []
    lo = start
    while lo < stop:
        hi = min(lo + step * (points - 1), stop)
        out.append((lo, hi, (hi - lo) // step + 1))
        lo = hi
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, required=True, help="Hz")
    ap.add_argument("--stop", type=int, required=True, help="Hz")
    ap.add_argument("--step", type=int, required=True, help="Hz")
    ap.add_argument("--passes", type=int, default=3)
    ap.add_argument("--points", type=int, default=201, help="points per segment")
    ap.add_argument("--s21", action="store_true", help="also record S21")
    ap.add_argument("--label", default="")
    ap.add_argument("--out", type=pathlib.Path, required=True)
    ap.add_argument("--port", default=PORT)
    args = ap.parse_args()
    if (args.stop - args.start) % args.step:
        ap.error("span must be a whole number of steps")

    args.out.mkdir(parents=True, exist_ok=True)
    vna = Vna(args.port)
    mask = 7 if args.s21 else 3
    meta = {
        "label": args.label,
        "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "info": vna.cmd("info"),
        "version": vna.cmd("version"),
        "sweep_before": vna.cmd("sweep"),
        "cal": vna.cmd("cal"),
        "edelay": vna.cmd("edelay"),
        "request": {"start": args.start, "stop": args.stop, "step": args.step,
                    "passes": args.passes, "points": args.points, "mask": mask},
        "passes": [],
    }
    segs = segments(args.start, args.stop, args.step, args.points)
    try:
        for n in range(1, args.passes + 1):
            t0 = time.time()
            rows = []
            for seg, (lo, hi, pts) in enumerate(segs):
                lines = vna.cmd(f"scan {lo} {hi} {pts} {mask}")
                if len(lines) != pts:
                    raise RuntimeError(f"pass {n} segment {seg}: {len(lines)} of {pts} lines; first {lines[:1]}")
                for line in lines:
                    fields = line.split()
                    if len(fields) != (5 if args.s21 else 3):
                        raise RuntimeError(f"pass {n} segment {seg}: bad line {line!r}")
                    rows.append([seg] + fields)
            path = args.out / f"pass{n}.csv"
            head = "segment,freq_hz,s11_re,s11_im" + (",s21_re,s21_im" if args.s21 else "")
            path.write_text(head + "\n" + "\n".join(",".join(map(str, r)) for r in rows) + "\n")
            meta["passes"].append({"file": path.name, "rows": len(rows), "seconds": round(time.time() - t0, 2)})
            print(f"pass {n}: {len(rows)} rows in {time.time() - t0:.1f} s", file=sys.stderr)
    finally:
        before = meta["sweep_before"][0].split() if meta["sweep_before"] else []
        if len(before) == 3:
            vna.cmd("sweep " + " ".join(before))
        vna.cmd("resume")
        meta["sweep_after"] = vna.cmd("sweep")
        meta["cal_after"] = vna.cmd("cal")
        meta["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        (args.out / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps({k: meta[k] for k in ("sweep_before", "sweep_after", "cal", "cal_after", "edelay")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
