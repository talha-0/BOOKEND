"""Measures every end-frame candidate against the opening frame and the character reference. Nothing is changed.

An end frame steers the clip that is generated toward it, so a candidate that is softer, sharper, brighter or more
saturated than the opening frame pulls the video that way. For each candidate (02_frames/end/_takes/end_<e>s/*_169.png):
  room   brightness, sharpness and colour saturation of the part of the picture that never moves, as a ratio of the
         opening frame (1.00 = identical)
  face   fine skin-and-hair detail in the face box, as a ratio of the character reference
  gown   colour distance from the reference gown and pattern strength as a ratio of it
A candidate passes when all of these are inside the limits below. Results: 06_qc/end_frames/measurements.csv.
Usage: measure_ends.py [end times...]   (default: every end time that has candidates)
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

V = Path(__file__).resolve().parents[1]
R = V.parent
SK = Path.home() / ".claude/skills/character-video-pipeline/scripts/anchor_frame.py"
OPEN = V / "02_frames/start/start_0s.png"
REF = R / "00_shared/characters/woman_v4/woman_v4_ref.png"
MASK = R / "V2_delirium_woman/_redo/static_mask.png"  # same room and camera; V4's own mask is narrower still
LIMITS = {"bright": (0.97, 1.03), "sharp": (0.80, 1.25), "sat": (0.92, 1.08), "face": (0.80, 1.25), "gown_col": (0, 2.0), "pattern": (0.70, 1.40)}

mask = np.asarray(Image.open(MASK).convert("L").resize((1920, 1080)), np.float32) > 250


def chroma(path):
    a = np.asarray(Image.open(path).convert("RGB").resize((1920, 1080)), np.float32)
    y = a @ np.array([0.299, 0.587, 0.114], np.float32)
    cb, cr = (a[..., 2] - y) * 0.564, (a[..., 0] - y) * 0.713
    return float(np.sqrt(cb ** 2 + cr ** 2)[mask].mean())


op_sat = chroma(OPEN)


def measure(path):
    out = subprocess.run([sys.executable, str(SK), str(path), "x.png", "--opening", str(OPEN), "--mask", str(MASK),
                          "--face", "745,55,410,500", "--face-ref", str(REF), "--garment-patch", "790,610,360,100",
                          "--torso", "330,470,1250,570", "--garment-ref", str(REF), "--measure"], capture_output=True, text=True).stdout
    g = lambda pat: (lambda m: float(m.group(1)) if m else float("nan"))(re.search(pat, out))
    return {"bright": g(r"brightness ([\d.]+)x"), "sharp": g(r"sharpness ([\d.]+)x"), "sat": chroma(path) / op_sat,
            "face": g(r"skin detail ([\d.]+)x"), "gown_col": g(r"colour ([\d.]+) away"), "pattern": g(r"pattern ([\d.]+)x")}


def main():
    ends = sys.argv[1:] or sorted((d.name[4:-1] for d in (V / "02_frames/end/_takes").glob("end_*s")), key=int)
    rows = []
    for e in ends:
        for i in (1, 2, 3):
            f = V / f"02_frames/end/_takes/end_{e}s/end_{e}s_{i}_169.png"
            if not f.is_file():
                continue
            m = measure(f)
            bad = [k for k, (lo, hi) in LIMITS.items() if not (lo <= m[k] <= hi)]
            rows.append([e, i] + [f"{m[k]:.2f}" for k in LIMITS] + ["ok" if not bad else "OUT: " + " ".join(bad)])
            print(f"{e:>4}s cand {i}: " + "  ".join(f"{k} {m[k]:.2f}" for k in LIMITS) + ("" if not bad else "   <-- " + " ".join(bad)), flush=True)
    qc = V / "06_qc/end_frames"
    qc.mkdir(parents=True, exist_ok=True)
    with open(qc / "measurements.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["end_s", "candidate"] + [f"{k} (limits {lo}-{hi})" for k, (lo, hi) in LIMITS.items()] + ["result"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
