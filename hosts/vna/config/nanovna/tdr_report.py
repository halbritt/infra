#!/usr/bin/env python3
"""Locate reflections along a feedline from S11 runs and estimate the antenna alone.

Usage: tdr_report.py OUT_DIR --title TEXT --run LABEL=RUN_DIR [--run ...]
       [--cable-ft 50] [--loss-db-100ft 4.5] [--vf 0.85] [--note HTML]

Each RUN_DIR holds report/vhf-mean.s1p from process.py. The last --run is the
one the antenna-only estimate is made from. Writes OUT_DIR/index.html and PNGs.
Runs on proximal (numpy, matplotlib).
"""

from __future__ import annotations

import argparse
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

C_FT_PER_NS = 0.983571  # speed of light, feet per nanosecond
COLORS = ["#9aa3ad", "#1f5fa8", "#c2571a"]


def read_s1p(path: pathlib.Path) -> tuple[np.ndarray, np.ndarray]:
    rows = [line.split() for line in path.read_text().splitlines() if line and line[0] not in "!#"]
    a = np.array(rows, float)
    return a[:, 0], a[:, 1] + 1j * a[:, 2]  # process.py writes Hz, real, imaginary


def vswr(g: np.ndarray) -> np.ndarray:
    m = np.abs(g)
    return (1 + m) / (1 - m)


def time_domain(f: np.ndarray, s: np.ndarray, pad: int = 1 << 16) -> tuple[np.ndarray, np.ndarray]:
    """Windowed transform for the picture: round-trip delay in ns, |reflection| per unit bandwidth."""
    df = f[1] - f[0]
    w = np.hanning(len(s))
    t = np.fft.ifft(s * w, pad) * pad / w.sum()
    return np.arange(pad) / (pad * df) * 1e9, np.abs(t)


def peaks(tt: np.ndarray, a: np.ndarray, floor: float = 0.08) -> list[tuple[float, float]]:
    half = len(a) // 2
    return [(tt[i], a[i]) for i in range(1, half) if a[i] > a[i - 1] and a[i] > a[i + 1] and a[i] > floor * a[:half].max()]


def gate(f: np.ndarray, s: np.ndarray, lo_ns: float, hi_ns: float, edge_ns: float = 8.0) -> np.ndarray:
    """Keep the part of S11 that returns between lo and hi (round trip)."""
    n = len(f)
    tt = np.arange(n) / (n * (f[1] - f[0])) * 1e9
    g = 0.5 * (np.tanh((tt - lo_ns) / edge_ns) - np.tanh((tt - hi_ns) / edge_ns))
    return np.fft.fft(np.fft.ifft(s) * g)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--title", required=True)
    ap.add_argument("--run", action="append", required=True, help="LABEL=RUN_DIR")
    ap.add_argument("--cable-ft", type=float, default=50.0)
    ap.add_argument("--loss-db-100ft", type=float, default=4.5, help="at 150 MHz; scaled by sqrt(f)")
    ap.add_argument("--vf", type=float, default=0.85)
    ap.add_argument("--note", default="")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    runs = []
    for item in args.run:
        label, path = item.split("=", 1)
        f, s = read_s1p(pathlib.Path(path).expanduser() / "report" / "vhf-mean.s1p")
        tt, a = time_domain(f, s)
        runs.append(dict(label=label, f=f, s=s, tt=tt, a=a, peaks=peaks(tt, a)))

    # Plot 1: VSWR at the instrument.
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for r, c in zip(runs, COLORS[-len(runs):]):
        ax.plot(r["f"] / 1e6, vswr(r["s"]), color=c, lw=1.4, label=r["label"])
    ax.axhline(2, color="#888", ls="--", lw=0.8)
    ax.set(xlim=(30, 300), ylim=(1, 6), xlabel="MHz", ylabel="VSWR at the instrument", title="VSWR, 30–300 MHz")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(args.out / "vswr.png", dpi=130)
    plt.close(fig)

    # Plot 2: where the reflections come from.
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for r, c in zip(runs, COLORS[-len(runs):]):
        ax.plot(r["tt"], r["a"], color=c, lw=1.4, label=r["label"])
    ax.set(xlim=(-5, 200), xlabel="Round-trip delay, ns", ylabel="Reflection size (linear)",
           title="Reflections along the feedline")
    top = ax.secondary_xaxis("top", functions=(lambda t: t * C_FT_PER_NS * args.vf / 2,
                                               lambda d: d / (C_FT_PER_NS * args.vf / 2)))
    top.set_xlabel(f"Distance from the instrument, ft (velocity factor {args.vf:.2f})")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(args.out / "reflections.png", dpi=130)
    plt.close(fig)

    # The antenna alone, from the last run: gate round the largest reflection, undo the cable loss.
    last = runs[-1]
    t_far = max(last["peaks"], key=lambda p: p[1])[0]
    f = last["f"]
    far = np.abs(gate(f, last["s"], t_far - 35, t_far + 45))
    near = np.abs(gate(f, last["s"], -20, 30))
    loss = args.loss_db_100ft * args.cable_ft / 100 * np.sqrt(f / 150e6)  # dB, one way
    g_ant = np.clip(far * 10 ** (2 * loss / 20), 0, 0.95)
    keep = (f >= 115e6) & (f <= 280e6)  # the gate is not reliable at the ends of the sweep
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.plot(f / 1e6, vswr(last["s"]), color="#9aa3ad", lw=1.2, label="at the instrument (measured)")
    ax.plot(f[keep] / 1e6, vswr(g_ant[keep]), color="#c2571a", lw=2, label="at the antenna (estimate)")
    ax.axhline(2, color="#888", ls="--", lw=0.8)
    ax.set(xlim=(100, 300), ylim=(1, 4), xlabel="MHz", ylabel="VSWR", title=f"The antenna alone: {last['label']}")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(args.out / "antenna.png", dpi=130)
    plt.close(fig)

    def at(x_mhz: float) -> int:
        return int(np.argmin(np.abs(f - x_mhz * 1e6)))

    rows = "".join(
        f"<tr><td>{x}</td><td>{vswr(last['s'])[at(x)]:.2f}</td><td>{far[at(x)]:.3f}</td><td>{near[at(x)]:.3f}</td>"
        f"<td>{loss[at(x)]:.1f}</td><td><b>{vswr(g_ant)[at(x)]:.2f}</b></td></tr>"
        for x in (120, 140, 150, 155, 160, 175, 200, 225, 250, 275))
    peak_rows = ""
    for r in runs:
        big = max(p[1] for p in r["peaks"])
        for t, a in r["peaks"]:
            if a < 0.3 * big:
                continue
            peak_rows += (f"<tr><td>{r['label']}</td><td>{t:.1f}</td><td>{t * C_FT_PER_NS * args.vf / 2:.1f}</td>"
                          f"<td>{a / big:.2f}</td></tr>")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{args.title}</title>
<style>
body{{font:17px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;color:#1d2733;background:#fbfaf7;
max-width:900px;margin:0 auto;padding:2rem 1.2rem 4rem}}
h1{{font-size:1.8rem;line-height:1.2;margin:0 0 .5rem}}h2{{font-size:1.25rem;margin:2.4rem 0 .5rem;
padding-top:1rem;border-top:1px solid #dcd8cf}}
img{{width:100%;height:auto;border:1px solid #dcd8cf;border-radius:6px;background:#fff}}
table{{border-collapse:collapse;width:100%;font-size:.95rem;font-variant-numeric:tabular-nums}}
th,td{{text-align:left;padding:.4rem .6rem;border-bottom:1px solid #dcd8cf}}th{{color:#4a5663;font-weight:600}}
.wrap{{overflow-x:auto}}.small{{color:#4a5663;font-size:.92rem}}
</style></head><body>
<h1>{args.title}</h1>
{args.note}
<h2>VSWR at the instrument</h2>
<img src="vswr.png" alt="VSWR of each run from 30 to 300 MHz">
<h2>Where the reflections come from</h2>
<p>S11 transformed to the time domain. Each peak is a reflection; its position is the round-trip delay.</p>
<img src="reflections.png" alt="Reflection size against round-trip delay for each run">
<div class="wrap"><table><tr><th>Run</th><th>Round trip, ns</th><th>Distance, ft (vf {args.vf:.2f})</th>
<th>Size, relative to the largest</th></tr>{peak_rows}</table></div>
<p class="small">Peaks under 0.3 of the largest are left out of the table. A peak that follows the main one
by a few nanoseconds is part of the same reflection.</p>
<h2>The antenna alone</h2>
<p>From the run "{last['label']}". The largest reflection is separated from the rest by time gating, then
corrected for the loss of {args.cable_ft:.0f} ft of cable ({args.loss_db_100ft} dB per 100 ft at 150 MHz,
scaled with the square root of frequency). The loss figure is assumed, not measured.</p>
<img src="antenna.png" alt="VSWR at the instrument and the estimate at the antenna">
<div class="wrap"><table><tr><th>MHz</th><th>VSWR at the instrument</th><th>Antenna reflection, at the instrument</th>
<th>Near reflection</th><th>Cable loss, dB one way</th><th>VSWR at the antenna (estimate)</th></tr>{rows}</table></div>
</body></html>
"""
    (args.out / "index.html").write_text(html)
    for r in runs:
        print(r["label"], [(round(t, 1), round(a, 3)) for t, a in r["peaks"]])
    print("wrote", args.out / "index.html")


if __name__ == "__main__":
    main()
