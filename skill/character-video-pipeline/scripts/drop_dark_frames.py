"""
Find and cut a dark exposure dip (a generator "fade-in") near a given time in a video.

It measures per-frame brightness around --at, finds where the dip starts and where brightness is
back to normal, removes that stretch from video and audio, scales every frame to 1920x1080
(clips of odd sizes like 1926x1074 otherwise break the join), and saves <name>_fixed.mp4.
The original file is not changed.

    python drop_dark_frames.py full_video.mp4 --at 285
    python drop_dark_frames.py full_video.mp4 --at 285 --sat-boost 1.08 --boost-until 315

Use analyze_clips.py to find dips; it prints their times.
"""
import argparse
import statistics
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ffmpeg import clip_info, find_ffmpeg  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("video")
p.add_argument("--at", type=float, required=True, help="approximate time of the dip, in seconds")
p.add_argument("--window", type=float, default=4.0, help="search this many seconds either side (default 4)")
p.add_argument("--min-dip", type=float, default=0.05, help="minimum darkening to count (default 0.05 = 5%%)")
p.add_argument("--sat-boost", type=float, default=1.0,
               help="optional saturation multiplier for the footage right after the cut (e.g. 1.08)")
p.add_argument("--boost-until", type=float, help="original-time second where the boost stops (e.g. end of that clip)")
p.add_argument("--ffmpeg")
a = p.parse_args()

ffmpeg = find_ffmpeg(a.ffmpeg)
src = Path(a.video).resolve()
if not src.is_file():
    raise SystemExit(f"Can't find {src}")

start = max(0.0, a.at - a.window)
out = subprocess.run([ffmpeg, "-v", "error", "-ss", f"{start:.3f}", "-t", f"{2 * a.window:.3f}", "-i", str(src),
                      "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-", "-an", "-f", "null", "-"],
                     capture_output=True, text=True).stdout
frames, t = [], None
for line in out.splitlines():
    if line.startswith("frame:") and "pts_time:" in line:
        t = start + float(line.split("pts_time:")[1].split()[0])
    elif "YAVG=" in line and t is not None:
        frames.append((t, float(line.split("=")[1])))
        t = None
if len(frames) < 10:
    raise SystemExit("Could not read frames around that time.")

i_min = min(range(len(frames)), key=lambda i: frames[i][1])
t_min, y_min = frames[i_min]
before = [y for tt, y in frames if t_min - 1.5 <= tt <= t_min - 0.5]
if not before:
    raise SystemExit("Not enough footage before the dip to measure normal brightness; use a larger --window.")
normal = statistics.median(before)
if y_min > normal * (1 - a.min_dip):
    raise SystemExit(f"No dip of {a.min_dip:.0%} or more near {a.at}s (darkest is {1 - y_min / normal:.1%}). Nothing cut.")

i0 = i_min
while i0 > 0 and frames[i0 - 1][1] < normal * 0.998:
    i0 -= 1
i1 = i_min
while i1 < len(frames) - 1 and frames[i1][1] < normal * 0.998:
    i1 += 1
if frames[i1][1] < normal * 0.998:
    raise SystemExit("Brightness did not recover inside the window; use a larger --window.")
cut0, cut1 = frames[i0][0], frames[i1][0]
print(f"Dark frames: {cut0:.3f}s to {cut1:.3f}s ({cut1 - cut0:.2f}s, up to {1 - y_min / normal:.0%} darker)")

boost = ""
if a.sat_boost != 1.0:
    until = (a.boost_until - cut1) if a.boost_until else 1e9
    boost = f",eq=saturation={a.sat_boost}:enable='lte(t,{until:.3f})'"
norm = "scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p"
has_audio = "Audio:" in subprocess.run([ffmpeg, "-hide_banner", "-i", str(src)], capture_output=True, text=True).stderr
graph = f"[0:v]{norm},setpts=PTS-STARTPTS[v0];[1:v]{norm},setpts=PTS-STARTPTS{boost}[v1];"
if has_audio:
    graph += "[0:a]asetpts=PTS-STARTPTS[a0];[1:a]asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]"
    maps = ["-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
else:
    graph += "[v0][v1]concat=n=2:v=1:a=0[v]"
    maps = ["-map", "[v]"]

dst = src.with_name(src.stem + "_fixed.mp4")
print(f"Writing {dst.name} (re-encodes the whole video; this can take a while) ...")
# Open the file twice (up to the cut, and from the end of the cut) so nothing is held in memory.
# Small margins keep partly-dark frames at the edges out of the result.
subprocess.run([ffmpeg, "-y", "-v", "error", "-stats",
                "-t", f"{cut0 - 0.04:.4f}", "-i", str(src),
                "-ss", f"{cut1 + 0.03:.4f}", "-i", str(src),
                "-filter_complex", graph, *maps,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(dst)],
               check=True)
info = clip_info(ffmpeg, dst)
print(f"Done: {dst} ({info['width']}x{info['height']}, {info['duration']:.2f}s)")
