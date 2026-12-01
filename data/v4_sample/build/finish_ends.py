"""Turns each picked end-frame candidate (02_frames/end/picks.txt, lines "<end second>:<candidate>") into the end frame
that Wan is given, 02_frames/end/end_<e>s.png. Approved by the user on 2026-11-12 ("match colour and sharpness"):

  1. Colour: the frame's overall brightness and colour are matched to the opening frame on the part of the picture
     that never moves, and that static room area is then taken from the opening frame itself, so the room has exactly
     the opening frame's brightness, saturation and sharpness.
  2. Face: fine skin-and-hair detail is turned down to the character reference's level only if it is above it.
  3. Gown: its colour is moved to the reference gown's colour; its pattern is softened only if it is stronger.
  Nothing is ever sharpened and there is no whole-frame blur.

Each frame is measured before and after; the log is 02_frames/end/correction_log.txt and 06_qc/end_frames/final.csv.
Usage: finish_ends.py [end times...]   (default: all picks)
"""
import csv
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import measure_ends as M  # noqa: E402

V, R = M.V, M.R
E = V / "02_frames/end"
picks = dict(l.strip().split(":") for l in (E / "picks.txt").read_text().split() if ":" in l)
want = sys.argv[1:] or sorted(picks, key=int)
rows = []
for e in want:
    src = E / f"_takes/end_{e}s/end_{e}s_{picks[e]}_169.png"
    dst = E / f"end_{e}s.png"
    before = M.measure(src)
    note = subprocess.run([sys.executable, str(M.SK), str(src), str(dst), "--opening", str(M.OPEN), "--mask", str(M.MASK),
                           "--face", "745,55,410,500", "--face-ref", str(M.REF), "--garment-patch", "790,610,360,100",
                           "--torso", "330,470,1250,570", "--garment-ref", str(M.REF), "--pattern-max", "1.0"],
                          capture_output=True, text=True, check=True).stdout.strip()
    after = M.measure(dst)
    shutil.copyfile(V / f"03_prompts/end_{e}s_prompt.txt", E / f"end_{e}s_prompt.txt")
    bad = [k for k, (lo, hi) in M.LIMITS.items() if not (lo <= after[k] <= hi)]
    rows.append([e, picks[e]] + [f"{before[k]:.2f} -> {after[k]:.2f}" for k in M.LIMITS] + ["ok" if not bad else "OUT: " + " ".join(bad)])
    print(f"{e:>4}s cand {picks[e]}: " + "  ".join(f"{k} {before[k]:.2f}->{after[k]:.2f}" for k in M.LIMITS) + ("" if not bad else "   <-- " + " ".join(bad)), flush=True)
    with open(E / "correction_log.txt", "a", encoding="utf-8") as fh:
        fh.write(f"end_{e}s (candidate {picks[e]}): {note}\n")
(V / "06_qc/end_frames").mkdir(parents=True, exist_ok=True)
with open(V / "06_qc/end_frames/final.csv", "a", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["end_s", "candidate"] + [f"{k} before -> after (limits {lo}-{hi})" for k, (lo, hi) in M.LIMITS.items()] + ["result"])
    w.writerows(rows)
