"""How closely does a clip begin and end on the frames it was given?

Prints the structural similarity (SSIM, Wang et al. 2004) between
  - the clip's first frame and the start frame it was given, and
  - the clip's last frame and the end frame it was given,
and, with --other, between the clip's last frame and an unrelated frame of the same scene (a baseline: two frames
of one room with different poses already score well above zero, so the end-frame score only means something
next to it).

    python ssim_check.py wan0-15s.mp4 --start start_0s.png --end end_15s.png
    python ssim_check.py wan0-15s.mp4 --start start_0s.png --end end_15s.png --other end_75s.png
    python ssim_check.py a.png b.png                      (two images)

Method: frames are converted to luma (Rec. 601) and reduced to 960x540; SSIM is computed with the standard
11x11 Gaussian window (sigma 1.5), K1 = 0.01, K2 = 0.03, L = 255, and averaged over the picture.
1.00 = identical. Use the RAW generator download for the clip. Needs: pip install numpy pillow; ffmpeg.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from _ffmpeg import find_ffmpeg  # noqa: E402

W, H = 960, 540


def luma_of_image(path):
    a = np.asarray(Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS), np.float64)
    return a @ np.array([0.299, 0.587, 0.114])


def clip_frames(clip, ffmpeg):
    """(first frame, last frame) of a clip as luma arrays at W x H."""
    def run(args):
        raw = subprocess.run([ffmpeg, "-v", "error", *args, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo",
                              "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        n = len(raw) // (W * H * 3)
        if n == 0:
            raise SystemExit(f"could not read frames from {clip}")
        return np.frombuffer(raw[: n * W * H * 3], np.uint8).reshape(n, H, W, 3).astype(np.float64)
    first = run(["-i", str(clip), "-frames:v", "1"])[0]
    last = run(["-sseof", "-1.5", "-i", str(clip)])[-1]  # decode the tail and keep the true last frame
    k = np.array([0.299, 0.587, 0.114])
    return first @ k, last @ k


def _gauss(a, kernel):
    pad = len(kernel) // 2
    a = np.apply_along_axis(lambda r: np.convolve(np.pad(r, pad, mode="reflect"), kernel, mode="valid"), 1, a)
    return np.apply_along_axis(lambda c: np.convolve(np.pad(c, pad, mode="reflect"), kernel, mode="valid"), 0, a)


def ssim(x, y):
    """Mean SSIM of two luma arrays of the same size (values 0-255)."""
    g = np.exp(-((np.arange(11) - 5) ** 2) / (2 * 1.5 ** 2))
    g /= g.sum()
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mx, my = _gauss(x, g), _gauss(y, g)
    sxx = _gauss(x * x, g) - mx * mx
    syy = _gauss(y * y, g) - my * my
    sxy = _gauss(x * y, g) - mx * my
    m = ((2 * mx * my + c1) * (2 * sxy + c2)) / ((mx * mx + my * my + c1) * (sxx + syy + c2))
    return float(m.mean())


def check(clip, start=None, end=None, other=None, ffmpeg=None):
    """Returns a dict with the SSIM values that could be computed."""
    first, last = clip_frames(clip, find_ffmpeg(ffmpeg))
    out = {}
    if start:
        out["start"] = ssim(first, luma_of_image(start))
    if end:
        out["end"] = ssim(last, luma_of_image(end))
    if other:
        out["other"] = ssim(last, luma_of_image(other))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("inputs", nargs="+", help="a clip, or two images")
    p.add_argument("--start", help="the start frame the clip was given")
    p.add_argument("--end", help="the end frame the clip was given")
    p.add_argument("--other", help="an unrelated frame of the same scene, as a baseline for the end-frame score")
    p.add_argument("--ffmpeg")
    a = p.parse_args()
    if len(a.inputs) == 2:
        print(f"SSIM {ssim(luma_of_image(a.inputs[0]), luma_of_image(a.inputs[1])):.3f}")
        return
    r = check(a.inputs[0], a.start, a.end, a.other, a.ffmpeg)
    bits = []
    if "start" in r: bits.append(f"first frame vs start frame {r['start']:.3f}")
    if "end" in r: bits.append(f"last frame vs end frame {r['end']:.3f}")
    if "other" in r: bits.append(f"last frame vs unrelated frame {r['other']:.3f}")
    print(f"{Path(a.inputs[0]).name}: " + " | ".join(bits) if bits else "give --start and/or --end")


if __name__ == "__main__":
    main()
