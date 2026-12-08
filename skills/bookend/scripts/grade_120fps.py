"""Apply an existing 30 fps grade plan (assemble.py's <master>.plan.json) to the 120 fps interpolated file directly,
so the graded master does not have to be interpolated again.

Each clip's grade (saturation, brightness offset, brightness ramp into the join, face-calibrated blur ramped from the
clip's start to its end) is applied to the matching span of the 120 fps file: frame n of the 30 fps join is frame 4n
of the 120 fps file. The filters are the ones assemble.py used, with the same times. The sound is copied from the
graded 30 fps master, which already carries the per-clip gains.

    python grade_120fps.py <plan.json> <120fps ungraded.mp4> <graded 30fps master.mp4> <out.mp4> [--factor 4] [--crf 18]
"""
import argparse
import json
import subprocess
from pathlib import Path

from _ffmpeg import find_ffmpeg

p = argparse.ArgumentParser()
p.add_argument("plan"); p.add_argument("src"); p.add_argument("master"); p.add_argument("out")
p.add_argument("--factor", type=int, default=4); p.add_argument("--crf", type=int, default=18)
p.add_argument("--ramp-seconds", type=float, default=1.0); p.add_argument("--ffmpeg")
a = p.parse_args()
FF = find_ffmpeg(a.ffmpeg)
plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))["clips"]
n = len(plan)
parts = ["[0:v]split=%d%s" % (n, "".join(f"[s{i}]" for i in range(n)))]
start = 0
for i, x in enumerate(plan):
    dur = x["frames_kept"] / x["fps"]
    f0, f1 = start * a.factor, (start + x["frames_kept"]) * a.factor
    start += x["frames_kept"]
    end = "" if i == n - 1 else f":end_frame={f1}"
    b = x["brightness_offset"]
    if x["ramp_to"]:
        st = max(0.0, dur - a.ramp_seconds)
        eq = f"eq=saturation={x['saturation_factor']}:brightness='{b}+{x['ramp_to']}*max(0\\,(t-{st:.4f})/{a.ramp_seconds})':eval=frame"
    else:
        eq = f"eq=saturation={x['saturation_factor']}:brightness={b}"
    vf = f"[s{i}]trim=start_frame={f0}{end},setpts=PTS-STARTPTS,{eq}"
    ss, se = x.get("blur_sigma_start"), x.get("blur_sigma_end")
    if ss is not None and abs(ss - se) > 0.02:
        g = lambda s: f"gblur=sigma={s}" if s else "null"  # noqa: E731
        vf += (f",format=yuv420p,split[p{i}][q{i}];[p{i}]{g(ss)}[r{i}];[q{i}]{g(se)}[u{i}];"
               f"[r{i}][u{i}]blend=all_expr='A*(1-min(1,T/{dur:.4f}))+B*min(1,T/{dur:.4f})'")
    elif x["blur_sigma"]:
        vf += f",gblur=sigma={x['blur_sigma']}"
    parts.append(vf + f",format=yuv420p[v{i}]")
parts.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]")
script = Path(a.out).with_suffix(".filter.txt")
script.write_text(";\n".join(parts), encoding="utf-8")
cmd = [FF, "-y", "-v", "error", "-stats", "-i", a.src, "-i", a.master, "-filter_complex_script", str(script), "-map", "[v]", "-map", "1:a:0",
       "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "120", "-c:a", "copy", "-movflags", "+faststart", a.out]
raise SystemExit(subprocess.run(cmd).returncode)
