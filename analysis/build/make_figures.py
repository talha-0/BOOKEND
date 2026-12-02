"""Reads paper/data/*/analysis.csv (written by the skill's analyze_clips.py) and writes
figures/drift_sharpness.svg, figures/drift_saturation.svg and build/stats.json (every number the paper quotes)."""
import csv
import json
import math
import re
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parents[1]
SER = [("V1_pass1_processed_feedback", "A · naive chaining, processed frames fed back (V1, first pass)", "#b91c1c", "7 4"),
       ("V1_naive", "B · raw last frame only, no end anchor in the loop (V1, second pass)", "#ea580c", ""),
       ("V2_first_30s_clips", "C · both ends anchored, 30 s clips (V2, first build)", "#7c3aed", ""),
       ("V3", "C · both ends anchored, 30 s clips (V3)", "#2563eb", ""),
       ("V2_redo", "D · corrected start frames, 15 s clips (V2, rebuild)", "#059669", ""),
       ("V4", "D · corrected start frames and measured end frames, 15 s clips (V4)", "#0f172a", "")]


def load(name):
    out = []
    for r in csv.DictReader(open(P / "data" / name / "analysis.csv", encoding="utf-8-sig")):
        m = re.search(r"wan(\d+)-(\d+)s", r["clip"])
        out.append(dict(clip=r["clip"], s=int(m.group(1)), e=int(m.group(2)), sharp=float(r["sharpness_x"]),
                        sat=float(r["saturation_x"]), bright=float(r["brightness_x"]), size=r["size"], dips=r["dark_dips"]))
    return sorted(out, key=lambda d: (d["s"], d["e"]))


data = {n: load(n) for n, *_ in SER}
# first pass: the last take (285-315 s) is an off-size regeneration, not part of the chained run
data["V1_pass1_processed_feedback"] = [d for d in data["V1_pass1_processed_feedback"] if d["s"] < 285]
# rebuild: the old 30-60 s clip is cut at 45 s in the video; keep its reading at 30 s only
stats = {}


def logfit(rows, key):
    x = np.array([d["s"] / 60 for d in rows])
    y = np.log(np.array([d[key] for d in rows]))
    a, b = np.polyfit(x, y, 1)
    r2 = 1 - ((y - (a * x + b)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return float(math.exp(a)), float(r2)


def plateau(rows, key):
    """Least-squares fit of q_k = q_inf - (q_inf - 1) * rho**k (the bounded model), k = clip index."""
    y = np.array([d[key] for d in rows])
    k = np.arange(len(y))
    best = None
    for qinf in np.arange(1.0, 2.5, 0.005):
        for rho in np.arange(0.0, 0.99, 0.01):
            err = ((y - (qinf - (qinf - 1) * rho ** k)) ** 2).sum()
            if best is None or err < best[0]:
                best = (err, qinf, rho)
    return dict(q_inf=round(float(best[1]), 3), rho=round(float(best[2]), 2), rmse=round(float(math.sqrt(best[0] / len(y))), 3))


for name, label, *_ in SER:
    rows = data[name]
    st = dict(label=label, clips=len(rows), seconds=rows[-1]["e"] - rows[0]["s"])
    for key in ("sharp", "sat", "bright"):
        v = [d[key] for d in rows]
        g, r2 = logfit(rows, key)
        third = v[-max(1, len(v) // 3):]
        st[key] = dict(max=max(v), min=min(v), last=v[-1], mean_last_third=round(sum(third) / len(third), 3),
                       growth_per_minute=round(g, 3), r2=round(r2, 3))
    st["sharp_plateau_fit"] = plateau(rows, "sharp")
    st["off_size_clips"] = [d["clip"] for d in rows if d["size"] != "1920x1080"]
    st["dark_dips"] = sum(1 for d in rows if d["dips"])
    stats[name] = st
# per-clip (30 s) growth for the first pass, on its 30 s clips from 45 s on, as in the working notes
p1 = [d for d in data["V1_pass1_processed_feedback"] if d["s"] >= 45]
for key in ("sharp", "sat"):
    x = np.arange(len(p1)); y = np.log([d[key] for d in p1]); a, b = np.polyfit(x, y, 1)
    r2 = 1 - ((y - (a * x + b)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    stats["V1_pass1_processed_feedback"][key]["growth_per_30s_clip_from_45s"] = round(float(math.exp(a)), 3)
    stats["V1_pass1_processed_feedback"][key]["r2_per_clip"] = round(float(r2), 3)
(P / "build" / "stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")


def chart(key, title, ymax, yticks, fname, limit=None):
    W, H, L, R, T, B = 900, 470, 62, 20, 16, 150
    pw, ph = W - L - R, H - T - B
    X = lambda t: L + pw * t / 375
    Y = lambda v: T + ph * (1 - (v - 0.9) / (ymax - 0.9))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif" font-size="13">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>']
    for v in yticks:
        s.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#e5e7eb"/>')
        s.append(f'<text x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end" fill="#374151">{v:.1f}×</text>')
    for t in range(0, 376, 60):
        s.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{T}" y2="{T + ph}" stroke="#f3f4f6"/>')
        s.append(f'<text x="{X(t):.1f}" y="{T + ph + 18}" text-anchor="middle" fill="#374151">{t // 60}:00</text>')
    if limit:
        s.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(limit):.1f}" y2="{Y(limit):.1f}" stroke="#9ca3af" stroke-dasharray="3 3"/>')
        s.append(f'<text x="{W - R - 4}" y="{Y(limit) - 5:.1f}" text-anchor="end" fill="#6b7280" font-size="12">acceptance limit {limit}×</text>')
    s.append(f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none" stroke="#9ca3af"/>')
    s.append(f'<text x="{L + pw / 2}" y="{T + ph + 38}" text-anchor="middle" fill="#111827">start time of the clip in the video (min:s)</text>')
    s.append(f'<text transform="translate(16,{T + ph / 2}) rotate(-90)" text-anchor="middle" fill="#111827">{title}</text>')
    for i, (name, label, col, dash) in enumerate(SER):
        rows = data[name]
        pts = " ".join(f"{X(d['s']):.1f},{Y(min(d[key], ymax)):.1f}" for d in rows)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.2"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
        for d in rows:
            s.append(f'<circle cx="{X(d["s"]):.1f}" cy="{Y(min(d[key], ymax)):.1f}" r="2.6" fill="{col}"/>')
        ly = T + ph + 58 + i * 15.5
        s.append(f'<line x1="{L}" x2="{L + 34}" y1="{ly - 4}" y2="{ly - 4}" stroke="{col}" stroke-width="2.6"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
        s.append(f'<text x="{L + 42}" y="{ly}" fill="#111827">{label}</text>')
    s.append("</svg>")
    (P / "figures" / fname).write_text("\n".join(s), encoding="utf-8")


chart("sharp", "sharpness relative to the first clip", 4.0, [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0], "drift_sharpness.svg", limit=2.0)
chart("sat", "saturation relative to the first clip", 1.5, [0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5], "drift_saturation.svg", limit=1.15)
for n, st in stats.items():
    print(n, st["clips"], "clips | sharp max", st["sharp"]["max"], "last-third", st["sharp"]["mean_last_third"], "g/min", st["sharp"]["growth_per_minute"],
          "R2", st["sharp"]["r2"], "| sat max", st["sat"]["max"], "| bright", st["bright"]["min"], "-", st["bright"]["max"], "| plateau", st["sharp_plateau_fit"],
          "| offsize", len(st["off_size_clips"]), "dips", st["dark_dips"])
print({k: stats["V1_pass1_processed_feedback"][k] for k in ("sharp", "sat")})
