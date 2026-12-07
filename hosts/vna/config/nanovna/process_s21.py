#!/usr/bin/env python3
"""Process an `acquire.py --s21` band run on proximal into an HTML report.

Usage: process_s21.py RUN_DIR --title TEXT [--note HTML] [--compare OTHER_RUN --compare-label TEXT]
RUN_DIR holds band/ from acquire.py. A pass is set aside as disturbed when its
S21 differs from the per-frequency median of all passes by more than 1 dB
(mean absolute difference). Output goes to RUN_DIR/report/.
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
LIMIT_DB = 1.0


def db(x):
    return 20 * np.log10(np.abs(x))


def load(run: pathlib.Path) -> dict:
    names = sorted(glob.glob(str(run / "band" / "pass*.csv")), key=lambda s: int(s.split("pass")[-1][:-4]))
    P, Q = [], []
    for name in names:
        a = np.loadtxt(name, delimiter=",", skiprows=1)
        fr = a[:, 1]
        f = np.unique(fr)
        P.append(np.array([(a[fr == x, 2] + 1j * a[fr == x, 3]).mean() for x in f]))
        Q.append(np.array([(a[fr == x, 4] + 1j * a[fr == x, 5]).mean() for x in f]))
    P, Q = np.array(P), np.array(Q)
    qd = db(Q)
    dev = np.abs(qd - np.median(qd, 0)).mean(1)
    good = [i for i in range(len(Q)) if dev[i] <= LIMIT_DB]
    qm, pm = Q[good].mean(0), P[good].mean(0)
    s21 = db(qm)
    sd = qd[good].std(0, ddof=1)
    g = np.abs(pm)
    vs = (1 + g) / (1 - g)
    sm = np.convolve(s21, np.ones(21) / 21, mode="valid")
    fv = f[10:-10]
    i = int(sm.argmax())
    lo = hi = i
    while lo > 0 and sm[lo - 1] >= sm[i] - 3:
        lo -= 1
    while hi < len(sm) - 1 and sm[hi + 1] >= sm[i] - 3:
        hi += 1
    j = int(vs.argmin())
    return {"f": f, "P": P, "Q": Q, "qd": qd, "dev": dev, "good": good, "s21": s21, "sd": sd, "vs": vs,
            "pm": pm, "qm": qm, "peak": float(sm[i]), "peak_f": fv[i] / 1e6, "w3": (fv[lo] / 1e6, fv[hi] / 1e6),
            "best_vswr": float(vs[j]), "best_f": f[j] / 1e6,
            "meta": json.loads((run / "band" / "metadata.json").read_text())}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=pathlib.Path)
    ap.add_argument("--title", required=True)
    ap.add_argument("--note", default="")
    ap.add_argument("--label", default="this run")
    ap.add_argument("--compare", type=pathlib.Path)
    ap.add_argument("--compare-label", default="previous run")
    args = ap.parse_args()
    s = load(args.run)
    o = load(args.compare) if args.compare else None
    f, n = s["f"], len(s["Q"])
    bad = [i for i in range(n) if i not in s["good"]]
    ix = lambda hz: int(np.where(f == hz)[0][0])
    same = o is not None and len(o["f"]) == len(f) and np.array_equal(o["f"], f)

    out = args.run / "report"
    if out.exists():
        shutil.rmtree(out)
    (out / "raw").mkdir(parents=True)
    shutil.copytree(args.run / "band", out / "raw" / "band")
    with open(out / "band.csv", "w") as fh:
        fh.write("freq_hz,s21_db_mean,s21_db_std,port1_vswr" + (",s21_db_compare" if same else "") + "\n")
        for t in range(len(f)):
            fh.write(f"{int(f[t])},{s['s21'][t]:.3f},{s['sd'][t]:.3f},{s['vs'][t]:.4f}" + (f",{o['s21'][t]:.3f}" if same else "") + "\n")
    with open(out / "band-mean.s2p", "w") as fh:
        fh.write(f"! {args.title}; complex mean of {len(s['good'])} passes. S12 and S22 were not measured and are written as 0.\n# HZ S RI R 50\n")
        for t in range(len(f)):
            fh.write(f"{int(f[t])} {s['pm'][t].real:.6f} {s['pm'][t].imag:.6f} {s['qm'][t].real:.6f} {s['qm'][t].imag:.6f} 0 0 0 0\n")

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 7.5), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
    for i in bad:
        a1.plot(f / 1e6, s["qd"][i], lw=.7, color="#d08a8a", label=f"pass {i + 1} (disturbed, not used)")
    if same:
        a1.plot(f / 1e6, o["s21"], lw=1.1, color="#9a9a9a", label=args.compare_label)
        a2.plot(f / 1e6, o["vs"], lw=1.1, color="#9a9a9a")
    a1.plot(f / 1e6, s["s21"], lw=1.4, color="#1f5fa8", label=f"{args.label}, mean of {len(s['good'])} passes")
    for _, c in CHANNELS:
        a1.axvline(c / 1e6, color="#e0a030", lw=.8)
        a2.axvline(c / 1e6, color="#e0a030", lw=.8)
    a1.plot([], [], color="#e0a030", label="Mexico channel centers")
    a1.set(ylabel="S21 (dB)", title="PORT1 (transmit antenna) to PORT2 (receive antenna)")
    a1.grid(alpha=.3)
    a1.legend(fontsize=9)
    a2.plot(f / 1e6, s["vs"], lw=1.2, color="#a8431f")
    a2.set(xlabel="MHz", ylabel="PORT1 VSWR", xlim=(f[0] / 1e6, f[-1] / 1e6))
    a2.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(out / "s21.png", dpi=110)

    def row(label, hz):
        t = ix(hz)
        extra = f"<td>{o['s21'][t]:.2f}</td><td>{s['s21'][t] - o['s21'][t]:+.2f}</td>" if same else ""
        return f"<tr><td>{label}</td><td>{s['s21'][t]:.2f}</td><td>{s['sd'][t]:.2f}</td>{extra}<td>{s['vs'][t]:.3f}</td></tr>"
    extra_head = f"<th>{args.compare_label} (dB)</th><th>Change (dB)</th>" if same else ""
    head = f"<th>S21 (dB)</th><th>Std dev (dB)</th>{extra_head}<th>PORT1 VSWR</th></tr>"
    chan = "".join(row(f"{nm} — {c / 1e6:.3f} MHz", c) for nm, c in CHANNELS)
    step = "".join(row(f"{x / 1e6:.0f} MHz", x) for x in np.arange(f[0], f[-1] + 1, 2e6))
    csv = ["channel,freq_hz,s21_db_mean,s21_db_std,port1_vswr" + (",s21_db_compare" if same else "")]
    for nm, c in CHANNELS:
        t = ix(c)
        csv.append(f"{nm},{int(c)},{s['s21'][t]:.3f},{s['sd'][t]:.3f},{s['vs'][t]:.4f}" + (f",{o['s21'][t]:.3f}" if same else ""))
    (out / "channels.csv").write_text("\n".join(csv) + "\n")
    passes = "".join(f"<tr><td>{i + 1}</td><td>{s['dev'][i]:.2f}</td><td>{'used' if i in s['good'] else 'disturbed, not used'}</td></tr>" for i in range(n))
    cmp_line = ""
    if same:
        d = s["s21"] - o["s21"]
        cmp_line = (f"<li>Against {args.compare_label}: median change {np.median(d):+.2f} dB, range {d.min():+.2f} to {d.max():+.2f} dB; "
                    f"peak then {o['peak']:.2f} dB near {o['peak_f']:.2f} MHz.</li>")
    meta = s["meta"]
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{args.title}</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:920px;margin:2rem auto;padding:0 1rem;color:#1c1c1c}}h1{{font-size:1.5rem}}h2{{font-size:1.15rem;margin-top:2rem}}table{{border-collapse:collapse;margin:1rem 0}}td,th{{border:1px solid #ccc;padding:.35rem .7rem;text-align:right}}td:first-child,th:first-child{{text-align:left}}th{{background:#f3f3f3}}img{{max-width:100%;height:auto;border:1px solid #ddd}}.note{{background:#fff6e0;border-left:4px solid #e0a030;padding:.6rem 1rem}}</style></head><body>
<h1>{args.title}</h1>
<p>Acquired {meta['started_utc']} to {meta['finished_utc']} with the SYSJOINT NanoVNA-F V2 (firmware {meta['version'][0]}) through the Raspberry Pi host <code>vna</code>; processed on proximal.</p>
{f'<p class="note">{args.note}</p>' if args.note else ''}
<p><img src="s21.png" alt="S21 and PORT1 VSWR"></p>
<h2>Summary</h2>
<ul><li>S21 peak {s['peak']:.2f} dB near {s['peak_f']:.2f} MHz (201 kHz smoothing); within 3 dB of the peak from {s['w3'][0]:.2f} to {s['w3'][1]:.2f} MHz.</li>
<li>{len(f):,} frequencies; {len(s['good'])} of {n} passes used. Standard deviation of the per-pass dB values at each frequency: median {np.median(s['sd']):.2f} dB, worst {s['sd'].max():.2f} dB.</li>
{cmp_line}
<li>PORT1 best match {s['best_vswr']:.3f}:1 at {s['best_f']:.2f} MHz.</li></ul>
<h2>Mexico channel centers</h2><table><tr><th>Channel</th>{head}{chan}</table>
<h2>Every 2 MHz</h2><table><tr><th>Frequency</th>{head}{step}</table>
<h2>Passes</h2>
<table><tr><th>Pass</th><th>Mean difference from the all-pass median (dB)</th><th>Status</th></tr>{passes}</table>
<p>A pass is set aside when that difference exceeds {LIMIT_DB:.0f} dB.</p>
<h2>Limits</h2>
<ul><li>This is a path measurement between two antennas, not an effective radiated power figure. It includes both antennas' responses, the distance, reflections and any coupling along the coax shields.</li>
<li>The spread figures describe repeatability, not absolute accuracy. Stored calibration <code>{meta['cal'][0]}</code>; the thru calibration and the receive antenna's match were not verified.</li></ul>
<h2>Data</h2><ul><li><a href="band.csv">band.csv</a></li><li><a href="channels.csv">channels.csv</a></li><li><a href="band-mean.s2p">band-mean.s2p</a> — S12 and S22 were not measured and are written as 0</li>
<li>Raw passes: {' '.join(f'<a href="raw/band/pass{x}.csv">pass{x}</a>' for x in range(1, n + 1))}, <a href="raw/band/metadata.json">metadata</a></li></ul></body></html>"""
    (out / "index.html").write_text(html)
    print(json.dumps({"peak": round(s["peak"], 2), "peak_f": round(s["peak_f"], 2), "w3": [round(x, 2) for x in s["w3"]],
                      "used": [i + 1 for i in s["good"]], "dev": [round(float(x), 2) for x in s["dev"]],
                      "sd_median": round(float(np.median(s["sd"])), 3), "sd_max": round(float(s["sd"].max()), 3),
                      "best_vswr": round(s["best_vswr"], 3), "best_f": round(s["best_f"], 2),
                      "channels": {nm: [round(float(s["s21"][ix(c)]), 2), round(float(s["sd"][ix(c)]), 2)] + ([round(float(o["s21"][ix(c)]), 2)] if same else []) for nm, c in CHANNELS},
                      "edges": [round(float(s["s21"][0]), 1), round(float(s["s21"][-1]), 1)],
                      "vs_compare": ([round(float(np.median(s["s21"] - o["s21"])), 2), round(float((s["s21"] - o["s21"]).min()), 2), round(float((s["s21"] - o["s21"]).max()), 2), round(o["peak"], 2), round(o["peak_f"], 2), o["good"] and [i + 1 for i in o["good"]]] if same else None)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
