#!/usr/bin/env python3
"""Process an acquire.py run on proximal: summary, channel table, plots, HTML.

Usage: process.py RUN_DIR --title TEXT [--note HTML] [--compare OTHER_RUN --compare-label TEXT]
RUN_DIR holds vhf/ and bank/ from acquire.py. Output goes to RUN_DIR/report/.
"""

from __future__ import annotations

import argparse
import glob
import json
import pathlib
import shutil

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

CHANNELS = [("MX OVR 3", 151.82e6), ("MX OVR 4", 151.88e6), ("MX OVR 5", 152.93e6),
            ("MX OVR 6", 153.32e6), ("MX OVR 1", 154.57e6), ("MX OVR 2", 154.60e6)]


def load(directory: pathlib.Path) -> tuple[np.ndarray, np.ndarray]:
    passes = []
    freqs = None
    for name in sorted(glob.glob(str(directory / "pass*.csv"))):
        a = np.loadtxt(name, delimiter=",", skiprows=1)
        fr, s = a[:, 1], a[:, 2] + 1j * a[:, 3]
        freqs = np.unique(fr)
        passes.append(np.array([s[fr == x].mean() for x in freqs]))
    return freqs, np.array(passes)


def vswr(g: np.ndarray) -> np.ndarray:
    m = np.abs(g)
    return (1 + m) / (1 - m)


def summary(run: pathlib.Path) -> dict:
    f, p = load(run / "vhf")
    m = p.mean(0)
    v = vswr(m)
    i = int(v.argmin())
    lo = hi = i
    while lo > 0 and v[lo - 1] <= 2:
        lo -= 1
    while hi < len(f) - 1 and v[hi + 1] <= 2:
        hi += 1
    z = 50 * (1 + m[i]) / (1 - m[i])
    fb, pb = load(run / "bank")
    mb = pb.mean(0)
    chans = []
    for name, c in CHANNELS:
        k = int(np.where(fb == c)[0][0])
        zc = 50 * (1 + mb[k]) / (1 - mb[k])
        pv = vswr(pb[:, k])
        chans.append({"channel": name, "freq_hz": int(c), "vswr": float(vswr(mb[k])),
                      "pass_min": float(pv.min()), "pass_max": float(pv.max()),
                      "return_loss_db": float(-20 * np.log10(abs(mb[k]))),
                      "r_ohm": float(zc.real), "x_ohm": float(zc.imag)})
    return {"f": f, "passes": p, "mean": m, "vswr": v,
            "best_mhz": f[i] / 1e6, "best_vswr": float(v[i]),
            "best_rl_db": float(-20 * np.log10(abs(m[i]))), "best_z": (float(z.real), float(z.imag)),
            "two_to_one": (f[lo] / 1e6, f[hi] / 1e6) if v[i] <= 2 else None,
            "pass_spread": float(np.abs(p - m).max()), "channels": chans,
            "meta": json.loads((run / "vhf" / "metadata.json").read_text())}


def zfmt(r: float, x: float) -> str:
    return f"{r:.1f} {'+' if x >= 0 else '−'} j{abs(x):.1f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=pathlib.Path)
    ap.add_argument("--title", required=True)
    ap.add_argument("--note", default="")
    ap.add_argument("--compare", type=pathlib.Path)
    ap.add_argument("--compare-label", default="previous run")
    ap.add_argument("--label", default="this run")
    args = ap.parse_args()

    s = summary(args.run)
    o = summary(args.compare) if args.compare else None
    out = args.run / "report"
    if out.exists():
        shutil.rmtree(out)
    (out / "raw").mkdir(parents=True)
    for part in ("vhf", "bank"):
        shutil.copytree(args.run / part, out / "raw" / part)

    f, m, v = s["f"], s["mean"], s["vswr"]
    with open(out / "vhf-mean.s1p", "w") as fh:
        fh.write(f"! {args.title}; complex mean of {len(s['passes'])} passes\n# HZ S RI R 50\n")
        for x, g in zip(f, m):
            fh.write(f"{int(x)} {g.real:.6f} {g.imag:.6f}\n")
    rows = ["channel,freq_hz,vswr_mean,vswr_pass_min,vswr_pass_max,return_loss_db,r_ohm,x_ohm"]
    rows += [f"{c['channel']},{c['freq_hz']},{c['vswr']:.4f},{c['pass_min']:.4f},{c['pass_max']:.4f},"
             f"{c['return_loss_db']:.3f},{c['r_ohm']:.2f},{c['x_ohm']:.2f}" for c in s["channels"]]
    (out / "channels.csv").write_text("\n".join(rows) + "\n")

    for name, lo, hi, top in (("vhf-vswr.png", 30, 300, 6), ("vswr-120-180.png", 120, 180, 4.5)):
        fig, ax = plt.subplots(figsize=(9, 4.5))
        if o:
            ax.plot(o["f"] / 1e6, o["vswr"], lw=1.1, color="#b0b0b0", label=args.compare_label)
        ax.plot(f / 1e6, v, lw=1.3, color="#1f5fa8", label=args.label)
        ax.axhline(2, color="#999", lw=.8, ls="--")
        ax.axvspan(151.82, 154.60, color="#e0a030", alpha=.35, label="Mexico bank 151.82–154.60 MHz")
        ax.set(xlim=(lo, hi), ylim=(1, top), xlabel="MHz", ylabel="VSWR", title=f"VSWR, {lo}–{hi} MHz")
        ax.grid(alpha=.3)
        ax.legend()
        fig.tight_layout()
        fig.savefig(out / name, dpi=110)
        plt.close(fig)

    def cell(c, oc):
        return f"<td>{oc['vswr']:.3f}</td>" if oc else ""
    chan_rows = "".join(
        f"<tr><td>{c['channel']}</td><td>{c['freq_hz'] / 1e6:.3f}</td><td>{c['vswr']:.3f}</td>"
        f"<td>{c['pass_min']:.3f}–{c['pass_max']:.3f}</td><td>{c['return_loss_db']:.2f}</td>"
        f"<td>{zfmt(c['r_ohm'], c['x_ohm'])}</td>{cell(c, oc)}</tr>"
        for c, oc in zip(s["channels"], o["channels"] if o else [None] * 6))
    cmp_head = f"<th>VSWR, {args.compare_label}</th>" if o else ""

    def col(d):
        t = d["two_to_one"]
        return [f"{d['best_vswr']:.3f}:1 at {d['best_mhz']:.2f} MHz", f"{d['best_rl_db']:.2f} dB",
                zfmt(*d["best_z"]) + " Ω", f"{t[0]:.2f}–{t[1]:.2f} MHz" if t else "none below 2:1",
                f"{d['pass_spread']:.3f}"]
    names = ["Best match", "Return loss at best match", "Impedance at best match", "2:1 interval around best match",
             "Largest pass-to-pass difference in complex S11"]
    a, b = col(s), col(o) if o else None
    srows = "".join(f"<tr><td>{n}</td><td>{a[i]}</td>" + (f"<td>{b[i]}</td>" if b else "") + "</tr>" for i, n in enumerate(names))
    shead = f"<tr><th>Measure</th><th>{args.label}</th>" + (f"<th>{args.compare_label}</th>" if o else "") + "</tr>"
    meta = s["meta"]
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{args.title}</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:920px;margin:2rem auto;padding:0 1rem;color:#1c1c1c}}h1{{font-size:1.5rem}}h2{{font-size:1.15rem;margin-top:2rem}}
table{{border-collapse:collapse;margin:1rem 0}}td,th{{border:1px solid #ccc;padding:.35rem .7rem;text-align:right}}td:first-child,th:first-child{{text-align:left}}th{{background:#f3f3f3}}
img{{max-width:100%;height:auto;border:1px solid #ddd}}.note{{background:#fff6e0;border-left:4px solid #e0a030;padding:.6rem 1rem}}code{{background:#f3f3f3;padding:0 .25rem}}</style></head><body>
<h1>{args.title}</h1>
<p>Acquired {meta['started_utc']} with the SYSJOINT NanoVNA-F V2 (firmware {meta['version'][0]}) through the Raspberry Pi host <code>vna</code>; processed on proximal.</p>
{f'<p class="note">{args.note}</p>' if args.note else ''}
<h2>Full VHF, 30–300 MHz</h2>
<p><img src="vhf-vswr.png" alt="VSWR from 30 to 300 MHz"></p>
<table>{shead}{srows}</table>
<p><img src="vswr-120-180.png" alt="VSWR from 120 to 180 MHz"></p>
<h2>Mexico bank channel centers</h2>
<table><tr><th>Channel</th><th>MHz</th><th>VSWR (mean)</th><th>Pass range</th><th>Return loss (dB)</th><th>Impedance (Ω)</th>{cmp_head}</tr>{chan_rows}</table>
<h2>Method</h2>
<ul><li>Full VHF: {len(s['passes'])} passes, 30–300 MHz at 50 kHz spacing, segments of 201 points, command <code>scan START STOP 201 3</code>.</li>
<li>Mexico bank: 151.80–154.65 MHz at 10 kHz spacing, so each channel center is a measured point.</li>
<li>Shared segment endpoints were averaged within each pass, then complex S11 was averaged across passes. Reference impedance 50 Ω.</li>
<li>Stored calibration: <code>{meta['cal'][0]}</code>, electrical delay {meta['edelay'][0]}. The calibration plane and accuracy were not verified in this run.</li>
<li>Display sweep before <code>{meta['sweep_before'][0]}</code>, after <code>{meta['sweep_after'][0]}</code>.</li></ul>
<h2>Data</h2>
<ul><li><a href="vhf-mean.s1p">vhf-mean.s1p</a> — complex mean S11, Touchstone</li><li><a href="channels.csv">channels.csv</a> — channel readings</li>
<li>Raw passes and metadata: <a href="raw/vhf/metadata.json">vhf/metadata.json</a>, <a href="raw/vhf/pass1.csv">pass1</a>, <a href="raw/vhf/pass2.csv">pass2</a>, <a href="raw/vhf/pass3.csv">pass3</a>; <a href="raw/bank/metadata.json">bank/metadata.json</a>, <a href="raw/bank/pass1.csv">pass1</a>, <a href="raw/bank/pass2.csv">pass2</a>, <a href="raw/bank/pass3.csv">pass3</a></li></ul>
</body></html>"""
    (out / "index.html").write_text(html)
    for d, lab in ((s, args.label),) + (((o, args.compare_label),) if o else ()):
        print(lab, col(d), [f"{c['channel']} {c['vswr']:.3f}" for c in d["channels"]])
    if o and len(o["f"]) == len(f):
        print("max |dS11| between runs (mean) %.4f" % np.abs(m - o["mean"]).max())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
