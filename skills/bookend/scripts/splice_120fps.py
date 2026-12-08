"""Replace single clips inside an existing interpolated (e.g. 120 fps) video, without interpolating the whole video again.

For each replaced clip (start second s, clip number k = s / clip length):
  1. a short input at the clips' frame rate is made: the new clip's kept frames plus the first frame of the next clip,
     so the interpolated frames across the join into the next clip are right too;
  2. that input alone is interpolated with RIFE (about 10 minutes per 15 s clip at 4x; one RIFE job at a time);
  3. its first keep x factor frames replace the same span of the existing file.
The video is re-encoded once. The sound is taken from the rebuilt join at the clips' frame rate, so rebuild that first.
Keep the old interpolated file until the new one has been checked. The last clip cannot be spliced this way.

    python splice_120fps.py --clips <clips folder> --full <interpolated.mp4> --join <rebuilt join.mp4> -o <out.mp4> <start> [<start> ...]
        [--prefix wan] [--keep 449] [--factor 4] [--fps 30] [--clip-seconds 15] [--crf 15] [--work <folder>]
"""
import argparse
import subprocess
import sys
from pathlib import Path

from _ffmpeg import find_ffmpeg

p = argparse.ArgumentParser()
p.add_argument("starts", type=int, nargs="+")
p.add_argument("--clips", required=True); p.add_argument("--full", required=True); p.add_argument("--join", required=True)
p.add_argument("-o", "--out", required=True); p.add_argument("--prefix", default="wan")
p.add_argument("--keep", type=int, default=449, help="frames each clip keeps in the join (clip frames minus the dropped last one)")
p.add_argument("--factor", type=int, default=4); p.add_argument("--fps", type=int, default=30)
p.add_argument("--crf", type=int, default=15); p.add_argument("--clip-seconds", type=int, default=15)
p.add_argument("--work"); p.add_argument("--ffmpeg")
a = p.parse_args()
FF = find_ffmpeg(a.ffmpeg)
SK = Path(__file__).resolve().parent
full = Path(a.full); join30 = Path(a.join); out = Path(a.out)
W = Path(a.work) if a.work else out.parent / "_splice"; W.mkdir(parents=True, exist_ok=True)
cs = a.clip_seconds; span = a.keep * a.factor


def clip(s):
    return Path(a.clips) / f"{a.prefix}{s}-{s + cs}s.mp4"


minis = {}
for s in sorted(a.starts):
    nxt = clip(s + cs)
    assert clip(s).is_file() and nxt.is_file(), f"clip at {s}s or the one after it is missing (the last clip cannot be spliced this way)"
    m30 = W / f"mini_{s}s_in.mp4"; m120 = W / f"mini_{s}s_out.mp4"
    if not m120.is_file():
        fc = (f"[0:v]trim=end_frame={a.keep},setpts=PTS-STARTPTS[x];[1:v]trim=end_frame=1,setpts=PTS-STARTPTS[y];"
              f"[x][y]concat=n=2:v=1:a=0[v]")
        subprocess.run([FF, "-y", "-v", "error", "-i", str(clip(s)), "-i", str(nxt), "-filter_complex", fc, "-map", "[v]",
                        "-an", "-r", str(a.fps), "-c:v", "libx264", "-crf", "10", "-preset", "medium", "-pix_fmt", "yuv420p", str(m30)], check=True)
        subprocess.run([sys.executable, str(SK / "rife_interpolate.py"), str(m30), str(m120), "--factor", str(a.factor),
                        "--model", "rife-v3.1", "--crf", "12", "--work", str(W / f"_rife_{s}s")], check=True)
    minis[s] = m120

# one pass over the existing file: its untouched stretches and the new stretches, in order
inputs = ["-i", str(full)]; parts = []; labels = []; pos = 0; n = 0
for j, s in enumerate(sorted(minis)):
    f0 = (s // cs) * span
    if f0 > pos:
        parts.append(f"[0:v]trim=start_frame={pos}:end_frame={f0},setpts=PTS-STARTPTS[o{n}]"); labels.append(f"[o{n}]"); n += 1
    inputs += ["-i", str(minis[s])]
    parts.append(f"[{j + 1}:v]trim=end_frame={span},setpts=PTS-STARTPTS,format=yuv420p[o{n}]"); labels.append(f"[o{n}]"); n += 1
    pos = f0 + span
parts.append(f"[0:v]trim=start_frame={pos},setpts=PTS-STARTPTS[o{n}]"); labels.append(f"[o{n}]"); n += 1
fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={n}:v=1:a=0[v]"
ai = len(minis) + 1
subprocess.run([FF, "-y", "-v", "error", "-stats", *inputs, "-i", str(join30), "-filter_complex", fc, "-map", "[v]", "-map", f"{ai}:a:0",
                "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(a.fps * a.factor), "-c:a", "copy",
                "-movflags", "+faststart", str(out)], check=True)
print("saved", out)
