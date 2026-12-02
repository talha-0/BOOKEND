"""Runs the skill's ssim_check.py on every clip of V4 and of the V2 rebuild, and on V2's first two anchored clips.
Writes paper/data/ssim/<video>.csv and build/ssim.json, and figures/ssim.svg.
The unrelated-frame baseline for a clip is the end frame of the clip four slots later (a different pose)."""
import csv
import json
import statistics
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
R = P.parent
sys.path.insert(0, str(Path.home() / ".claude/skills/bookend/scripts"))
import ssim_check as S  # noqa: E402

out = {}
(P / "data/ssim").mkdir(parents=True, exist_ok=True)


def run(name, items):
    rows = []
    for label, clip, start, end, other in items:
        if not (clip.is_file() and start.is_file() and end.is_file()):
            print("skip", label, clip.is_file(), start.is_file(), end.is_file()); continue
        r = S.check(clip, start, end, other if other and other.is_file() else None)
        rows.append([label, round(r["start"], 4), round(r["end"], 4), round(r.get("other", float("nan")), 4)])
        print(name, rows[-1], flush=True)
    with open(P / f"data/ssim/{name}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["clip", "ssim_first_vs_start", "ssim_last_vs_end", "ssim_last_vs_unrelated_end_frame"]); w.writerows(rows)
    out[name] = rows


V4 = R / "V4_nondelirium_woman"
items = []
for s in range(0, 360, 15):
    e = s + 15; o = ((e + 60 - 15) % 360) + 15
    items.append((f"wan{s}-{e}s", V4 / f"04_raw/wan{s}-{e}s.mp4", V4 / f"02_frames/start/start_{s}s.png", V4 / f"02_frames/end/end_{e}s.png", V4 / f"02_frames/end/end_{o}s.png"))
run("V4", items)

V2 = R / "V2_delirium_woman/_redo/full"
items = []
for s in range(45, 360, 15):
    e = s + 15; o = e + 60 if e + 60 <= 360 else e - 60
    items.append((f"wan{s}-{e}s", V2 / f"clips/wan{s}-{e}s/wan{s}-{e}s_1.mp4", V2 / f"frames/start_{s}s.png", V2 / f"frames/end_{e}s.png", V2 / f"frames/end_{o}s.png"))
run("V2_rebuild", items)

(P / "build/ssim.json").write_text(json.dumps(out), encoding="utf-8")
for name, rows in out.items():
    if rows:
        a, b = [r[1] for r in rows], [r[2] for r in rows]
        c = [r[3] for r in rows if r[3] == r[3]]
        print(name, len(rows), "clips | start", min(a), "-", max(a), "median", round(statistics.median(a), 3), "| end", min(b), "-", max(b), "median",
              round(statistics.median(b), 3), "| unrelated", (min(c), max(c), round(statistics.median(c), 3)) if c else None)
