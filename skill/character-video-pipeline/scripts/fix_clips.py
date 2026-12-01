"""
Apply per-clip colour grades (DaVinci Resolve-style numbers) to a folder of clips,
convert to one frame rate and exactly 1920x1080, save each corrected clip, and join them.

    python fix_clips.py                                  (clips in current folder, no grades)
    python fix_clips.py clips_folder --grades grades.json --fps 30

grades.json maps each clip's start second (the first number in its name, e.g. wan105-135s.mp4 -> 105)
to Resolve values. Any value left out is neutral:

    {
      "1":   {"sat": 50, "gamma": 0.00, "blur": 0.50},
      "105": {"sat": 43, "gamma": -0.02, "blur": 0.53},
      "255": {"sat": 35, "gamma": -0.05, "blur": 0.59}
    }

sat = Resolve Sat (50 neutral) · gamma = Resolve master Gamma (0 neutral) · blur = Resolve Blur Radius (0.50 neutral).
A clip without its own entry uses the closest earlier entry; with no file, every clip is only resized and re-timed.
Run it on the ORIGINAL clips, not on files already graded in Resolve.
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ffmpeg import find_ffmpeg, start_second  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("folder", nargs="?", default=".")
p.add_argument("--grades", help="JSON file of per-clip Resolve values")
p.add_argument("--fps", type=float, default=30, help="output frame rate (default 30; use 120 to keep RIFE output)")
p.add_argument("--blur-strength", type=float, default=15,
               help="maps Resolve blur radius to ffmpeg blur; raise for softer, lower for sharper (default 15)")
p.add_argument("--pattern", default="*.mp4")
p.add_argument("--ffmpeg")
a = p.parse_args()

ffmpeg = find_ffmpeg(a.ffmpeg)
folder = Path(a.folder).resolve()
grades = {}
if a.grades:
    grades = {int(k): v for k, v in json.loads(Path(a.grades).read_text()).items()}

clips = [c for c in folder.glob(a.pattern)
         if start_second(c.name) is not None and not c.stem.endswith(("_corrected", "_fixed"))]
clips.sort(key=lambda c: start_second(c.name))
if not clips:
    raise SystemExit(f"No clips with a start second in their name found in {folder}")


def grade_for(t):
    if not grades:
        return {}
    earlier = [k for k in grades if k <= t]
    return grades[max(earlier)] if earlier else grades[min(grades)]


def filters(g):
    sat = g.get("sat", 50) / 50
    gv = g.get("gamma", 0.0)
    gamma = math.log(0.5) / math.log(0.5 + gv) if gv else 1.0   # match Resolve's mid-grey shift
    sigma = max(0.0, (g.get("blur", 0.5) - 0.5) * a.blur_strength)
    f = [f"fps={a.fps:g}", "scale=1920:1080:flags=lanczos,setsar=1"]
    if sat != 1 or gamma != 1:
        f.append(f"eq=saturation={sat:.3f}:gamma={gamma:.3f}")
    if sigma > 0:
        f.append(f"gblur=sigma={sigma:.2f}")
    return ",".join(f)


out_dir = folder / "corrected"
out_dir.mkdir(exist_ok=True)
print(f"Using ffmpeg: {ffmpeg}\n")
done = []
for c in clips:
    g = grade_for(start_second(c.name))
    out = out_dir / f"{c.stem}_corrected.mp4"
    print(f"{c.name}: Sat {g.get('sat', 50)}, Gamma {g.get('gamma', 0.0)}, Blur {g.get('blur', 0.5)}")
    has_audio = "Audio:" in subprocess.run([ffmpeg, "-hide_banner", "-i", str(c)], capture_output=True, text=True).stderr
    cmd = [ffmpeg, "-y", "-v", "error", "-i", str(c)]
    if not has_audio:   # silent clips get a silent track so every file joins cleanly
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest"]
    cmd += ["-vf", filters(g), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out)]
    subprocess.run(cmd, check=True)
    done.append(out)

lst = out_dir / "concat_list.txt"
lst.write_text("".join(f"file '{d.name}'\n" for d in done))
full = folder / "full_video_corrected.mp4"
subprocess.run([ffmpeg, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(full)],
               check=True)
lst.unlink()
print(f"\nDone: {len(done)} clips in {out_dir}\nJoined video: {full}")
