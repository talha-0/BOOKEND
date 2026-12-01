"""
Save the last (default) or first frame of a video clip as a PNG.

Use the RAW generator download, never an interpolated, upscaled or graded file:
processed frames fed back into the generator make sharpness and saturation creep.

    python extract_frame.py wan165-195s.mp4                 -> wan165-195s_last.png
    python extract_frame.py wan165-195s.mp4 -o start_195s.png
    python extract_frame.py wan165-195s.mp4 --first
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ffmpeg import clip_info, find_ffmpeg  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("clip")
p.add_argument("-o", "--output")
p.add_argument("--first", action="store_true", help="extract the first frame instead of the last")
p.add_argument("--ffmpeg")
a = p.parse_args()

ffmpeg = find_ffmpeg(a.ffmpeg)
clip = Path(a.clip)
if not clip.is_file():
    raise SystemExit(f"Can't find {clip}")
out = Path(a.output) if a.output else clip.with_name(f"{clip.stem}_{'first' if a.first else 'last'}.png")

if out.exists():
    out.unlink()  # never let an old file pass for a new extraction

if a.first:
    cmd = [ffmpeg, "-y", "-v", "error", "-i", str(clip), "-map", "0:v:0", "-frames:v", "1", str(out)]
    subprocess.run(cmd, check=True)
else:
    # Decode the last 1.5 s of video and keep overwriting, so the file ends as the true last frame.
    # A seek to "0.1 s before the end" fails silently when the audio track runs longer than the
    # video (seen with Wan clips with sound: 900 frames, 30.07 s container).
    subprocess.run([ffmpeg, "-y", "-v", "error", "-sseof", "-1.5", "-i", str(clip),
                    "-map", "0:v:0", "-update", "1", str(out)])
    if not out.is_file() or out.stat().st_size == 0:
        dur = clip_info(ffmpeg, clip)["duration"] or 0
        subprocess.run([ffmpeg, "-y", "-v", "error", "-ss", f"{max(0, dur - 2):.3f}", "-i", str(clip),
                        "-map", "0:v:0", "-update", "1", str(out)], check=True)

if not out.is_file() or out.stat().st_size == 0:
    raise SystemExit("Frame extraction failed.")
print(f"Saved {out}")
