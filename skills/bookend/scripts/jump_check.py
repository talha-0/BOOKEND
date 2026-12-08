"""Does each clip glide into its end frame, or hold another pose and jump to the end frame in its last frames?

When a clip is given a start frame and an end frame, the generator sometimes keeps the start pose for the whole clip
and jumps to the end picture in the last two frames. It happens when the prompt describes a smaller or different
movement than the two pictures require. The jump is invisible on a sheet of mid-clip frames and obvious in playback.

For every clip this prints the mean absolute difference (grey levels, 480x270) between the end-frame picture and the
clip one second before its end, two frames before its end, and at its last frame; and the largest frame-to-frame
change in the last 4 frames against the clip's typical change. A clip is flagged JUMP when that largest change is
over max(2.0, 4 x typical) and the clip is still far from the end picture two frames before the end.
Fix for a flagged clip: rewrite the prompt so that it describes the whole movement to the end pose and says the
movement is finished about two seconds before the end; a plain re-roll often jumps again.

    python jump_check.py <clips folder> --ends <end-frames folder> [--pattern "*.mp4"] [--ffmpeg path]
    python jump_check.py clip.mp4 --end end_60s.png

In folder mode a clip named <prefix><start>-<end>s.mp4 is paired with end_<end>s.png. Exit code 2 if any clip jumps.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from _ffmpeg import find_ffmpeg

W, H = 480, 270
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("clips", help="a folder of clips, or one clip")
p.add_argument("--ends", help="folder with end_<end>s.png")
p.add_argument("--end", help="the end frame, when one clip is given")
p.add_argument("--pattern", default="*.mp4")
p.add_argument("--tail-frames", type=int, default=60, help="how many frames at the end of the clip are read")
p.add_argument("--ffmpeg")
a = p.parse_args()
FF = find_ffmpeg(a.ffmpeg)


def frames_tail(clip, n):
    """The last n frames of the clip, small and grey."""
    r = subprocess.run([FF, "-v", "error", "-sseof", "-4", "-i", str(clip), "-vf", f"scale={W}:{H},format=gray", "-vsync", "0",
                        "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(np.float32)[-n:]


def picture(path):
    r = subprocess.run([FF, "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H},format=gray", "-frames:v", "1",
                        "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W).astype(np.float32)


src = Path(a.clips)
if src.is_file():
    if not a.end:
        sys.exit("give --end <end frame> with a single clip")
    pairs = [(src, Path(a.end))]
else:
    if not a.ends:
        sys.exit("give --ends <folder of end frames> with a folder of clips")
    pairs = []
    for c in sorted(src.glob(a.pattern), key=lambda q: [int(x) for x in re.findall(r"\d+", q.stem)] or [0]):
        m = re.search(r"(\d+)-(\d+)s$", c.stem)
        e = Path(a.ends) / f"end_{m.group(2)}s.png" if m else None
        if e and e.is_file():
            pairs.append((c, e))
        else:
            print(f"{c.name}: no end frame found, skipped")

print("clip                      far 1 s before  far 2 frames before  far at last  biggest step in last 4 / typical  verdict")
bad = []
for c, e in pairs:
    f = frames_tail(c, a.tail_frames)
    d = np.abs(f - picture(e)).mean((1, 2))
    step = np.abs(np.diff(f, axis=0)).mean((1, 2))
    typical = float(np.median(step[:-4]))
    big = float(step[-4:].max())
    jump = big > max(2.0, 4 * typical) and d[-3] > 1.5 * d[-1]
    if jump:
        bad.append(c.name)
    one_s = d[-31] if len(d) > 31 else d[0]
    print(f"{c.name:<25} {one_s:10.2f} {d[-3]:18.2f} {d[-1]:15.2f} {big:14.2f} / {typical:4.2f}            {'JUMP' if jump else 'ok'}")
print("jumps into the end frame:", ", ".join(bad) if bad else "none")
sys.exit(2 if bad else 0)
