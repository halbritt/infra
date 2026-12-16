"""Compare R5 Raw Input with player telemetry for the 900 degree WF2 setting."""

import argparse
import bisect
import csv
import datetime as dt
from pathlib import Path
import statistics


def rows(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["ms"] != "ms" and None not in row.values():
                yield {k: float(v) for k, v in row.items()}


def runs(packets):
    run = []
    for row in packets:
        live = (
            row["race"] > 0
            and int(row["status"]) & 39 == 32
            and int(row["player"]) & 31 == 15
        )
        if run and (not live or row["session"] < run[-1]["session"]
                    or row["ms"] - run[-1]["ms"] > 500):
            yield run
            run = []
        if live:
            run.append(row)
    if run:
        yield run


def clock(ms):
    return dt.datetime.fromtimestamp(ms / 1000).isoformat(timespec="milliseconds")


def report(frames, samples, times, rotation, lag):
    start, end = frames[0]["ms"], frames[-1]["ms"]
    print(f"{clock(start)} to {clock(end)} ({len(frames)} game packets)")
    segment = samples[bisect.bisect_left(times, start):bisect.bisect_right(times, end)]
    if not segment:
        print("  No Windows coverage")
        return
    print("  Windows counts", {key: int(sum(s[key] for s in segment))
                              for key in ("reports", "keys", "steerKeys", "mouse", "other")})
    print("  Samples with XInput connected", sum(bool(s["xmask"]) for s in segment),
          "unfocused", sum(not s["focus"] for s in segment),
          "max report age (ms)", max(s["age"] for s in segment))
    print("  FFB disabled packets", sum(not p["ffEnabled"] for p in frames),
          "max game gap (ms)", max((b["ms"] - a["ms"] for a, b in zip(frames, frames[1:])), default=0))
    errors = []
    for frame in frames:
        t = frame["ms"] - lag
        i = bisect.bisect_left(times, t)
        if not i or i == len(times) or not frame["lock"]:
            continue
        s = min(samples[i - 1:i + 1], key=lambda r: abs(r["ms"] - t))
        if abs(s["ms"] - t) > 20 or not 0 <= s["age"] <= 20:
            continue
        raw = (s["x"] - 32767.5) / 32767.5
        expected = max(-1, min(1, raw * rotation / frame["lock"]))
        errors.append((abs(expected - frame["steer"]), frame["ms"]))
    if not errors:
        print("  No aligned steering samples")
        return
    peak, when = max(errors)
    print(f"  Steering pairs {len(errors)}, median absolute error "
          f"{statistics.median(e for e, _ in errors):.5f}, peak {peak:.5f} at {clock(when)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rotation", type=float, default=900, help="game setting in degrees")
    parser.add_argument("--lag", type=float, default=5, help="estimated input lag in ms")
    args = parser.parse_args()
    samples = list(rows(args.folder / "windows.csv"))
    times = [r["ms"] for r in samples]
    if times != sorted(times):
        parser.error("Windows clock changed. Inspect separate captures.")
    for name in ("game.csv", "race.csv"):
        path = args.folder / name
        if path.exists():
            for frames in runs(rows(path)):
                report(frames, samples, times, args.rotation, args.lag)


if __name__ == "__main__":
    main()
