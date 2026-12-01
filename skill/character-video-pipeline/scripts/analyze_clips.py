"""
Measure chained clips for drift and glitches, and make a face contact sheet.

For each clip (sorted by the start second in its name, e.g. wan105-135s.mp4) it reports:
size and fps, sharpness / saturation / brightness relative to the first clip, and any
dark exposure dip (the generator's fade-in). It also saves contact_sheet.jpg: the face
area at the start, middle and end of every clip, next to your reference image.

    python analyze_clips.py                       (all .mp4 in the current folder)
    python analyze_clips.py clips_folder --reference image_1k.png
    python analyze_clips.py full_video.mp4 --segments 30 --reference image_1k.png

Needs:  pip install numpy pillow
"""
import argparse
import csv
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ffmpeg import clip_info, find_ffmpeg, start_second  # noqa: E402

try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError:
    raise SystemExit("This script needs numpy and pillow:  pip install numpy pillow")

W, H = 480, 270          # analysis size
FPS = 10                 # analysis frame rate
FACE_BOX = (0.34, 0.0, 0.66, 0.46)   # face area as fractions of the frame (left, top, right, bottom)

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("inputs", nargs="*", default=["."], help="clips and/or folders (default: current folder)")
p.add_argument("--reference", help="character reference image for the contact sheet")
p.add_argument("--segments", type=float, help="treat one long video as segments of this many seconds")
p.add_argument("--out", default="analysis", help="output folder (default: analysis)")
p.add_argument("--ffmpeg")
a = p.parse_args()

ffmpeg = find_ffmpeg(a.ffmpeg)
out_dir = Path(a.out)
out_dir.mkdir(exist_ok=True)

files = []
for item in a.inputs:
    pth = Path(item)
    if pth.is_dir():
        files += [f for f in pth.glob("*.mp4") if not f.name.endswith(("_fixed.mp4", "_corrected.mp4"))]
    elif pth.is_file():
        files.append(pth)
if not files:
    raise SystemExit("No .mp4 files found.")
files.sort(key=lambda f: (start_second(f.name) is None, start_second(f.name) or 0, f.name))


def frames(path, start=None, dur=None):
    cmd = [ffmpeg, "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-i", str(path), "-vf", f"fps={FPS},scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (W * H * 3)
    return np.frombuffer(raw[: n * W * H * 3], np.uint8).reshape(n, H, W, 3)


def metrics(arr):
    x = arr.astype(np.float32)
    g = x.mean(axis=3)
    lap = 4 * g[:, 1:-1, 1:-1] - g[:, :-2, 1:-1] - g[:, 2:, 1:-1] - g[:, 1:-1, :-2] - g[:, 1:-1, 2:]
    sharp = lap.reshape(len(arr), -1).var(axis=1)
    mx, mn = x.max(axis=3), x.min(axis=3)
    sat = ((mx - mn) / np.maximum(mx, 1)).reshape(len(arr), -1).mean(axis=1)
    bright = x.reshape(len(arr), -1).mean(axis=1) / 255
    return sharp, sat, bright


def dark_dips(bright, t0):
    """Frames >=5% darker than the median of the previous second."""
    dips, i = [], FPS
    while i < len(bright):
        base = np.median(bright[max(0, i - FPS): i])
        if bright[i] < base * 0.95:
            j = i
            while j < len(bright) and bright[j] < base * 0.995:
                j += 1
            depth = 1 - bright[i:j].min() / base
            dips.append((t0 + i / FPS, t0 + j / FPS, depth))
            i = j + FPS
        else:
            i += 1
    # a clip that starts dark and brightens: compare first frames with the clip's median
    if len(bright) > 2 * FPS:
        med = np.median(bright)
        if bright[0] < med * 0.95:
            j = 0
            while j < len(bright) and bright[j] < med * 0.995:
                j += 1
            dips.insert(0, (t0, t0 + j / FPS, 1 - bright[:max(j, 1)].min() / med))
    return dips


# Build the list of units to analyse: (label, path, start, duration)
units = []
for f in files:
    info = clip_info(ffmpeg, f)
    if a.segments and info["duration"]:
        t = 0.0
        while t < info["duration"] - 0.5:
            d = min(a.segments, info["duration"] - t)
            units.append((f"{f.stem} {int(t)}-{int(t + d)}s", f, t, d, info))
            t += a.segments
    else:
        units.append((f.name, f, None, None, info))

rows, faces = [], []
base = None
print(f"Analysing {len(units)} clip(s) ...\n")
for label, f, start, dur, info in units:
    arr = frames(f, start, dur)
    if len(arr) == 0:
        print(f"  {label}: could not read frames")
        continue
    sharp, sat, bright = metrics(arr)
    row = dict(clip=label, size=f"{info['width']}x{info['height']}", fps=info["fps"],
               sharp=float(np.median(sharp)), sat=float(np.median(sat)), bright=float(np.median(bright)))
    if base is None:
        base = row.copy()
    row["sharp_x"] = row["sharp"] / base["sharp"]
    row["sat_x"] = row["sat"] / base["sat"]
    row["bright_x"] = row["bright"] / base["bright"]
    row["dips"] = dark_dips(bright, start or 0.0)
    flags = []
    if (info["width"], info["height"]) != (1920, 1080):
        flags.append("SIZE")
    if base and info["fps"] and base.get("fps") and info["fps"] != base["fps"]:
        flags.append("FPS")
    if row["sharp_x"] > 3:
        flags.append("SHARP!!")
    elif row["sharp_x"] > 2:
        flags.append("SHARP")
    if row["sat_x"] > 1.15:
        flags.append("SAT")
    if abs(row["bright_x"] - 1) > 0.10:
        flags.append("BRIGHT")
    if row["dips"]:
        flags.append("DIP")
    row["flags"] = " ".join(flags)
    rows.append(row)
    for frac in (0.1, 0.5, 0.95):
        img = Image.fromarray(arr[min(len(arr) - 1, int(len(arr) * frac))])
        l, t, r, b = (int(FACE_BOX[0] * W), int(FACE_BOX[1] * H), int(FACE_BOX[2] * W), int(FACE_BOX[3] * H))
        faces.append((label, frac, img.crop((l, t, r, b)).resize((180, 150))))

hdr = f"{'clip':34} {'size':>10} {'fps':>5} {'sharp':>6} {'sat':>6} {'bright':>6}  flags"
print(hdr)
print("-" * len(hdr))
for r in rows:
    print(f"{r['clip'][:34]:34} {r['size']:>10} {r['fps'] or 0:>5.0f} {r['sharp_x']:>5.2f}x {r['sat_x']:>5.2f}x "
          f"{r['bright_x']:>5.2f}x  {r['flags']}")
    for s, e, d in r["dips"]:
        print(f"{'':36}dark dip {s:.2f}s-{e:.2f}s, {d * 100:.0f}% darker")
print("\nRatios are relative to the first clip. Flags: SIZE not 1920x1080, FPS differs, SHARP >2x "
      "(SHARP!! >3x), SAT >1.15x, BRIGHT >10% off, DIP dark exposure dip.")

with open(out_dir / "analysis.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["clip", "size", "fps", "sharpness_x", "saturation_x", "brightness_x", "dark_dips", "flags"])
    for r in rows:
        w.writerow([r["clip"], r["size"], r["fps"], f"{r['sharp_x']:.2f}", f"{r['sat_x']:.2f}",
                    f"{r['bright_x']:.2f}", "; ".join(f"{s:.2f}-{e:.2f}s {d*100:.0f}%" for s, e, d in r["dips"]),
                    r["flags"]])

# Contact sheet: one row per clip (start, middle, end), reference on top.
cw, ch, lw = 180, 150, 230
labels = list(dict.fromkeys(l for l, _, _ in faces))
sheet = Image.new("RGB", (lw + 3 * cw, ch * (len(labels) + 1)), "white")
d = ImageDraw.Draw(sheet)
if a.reference and Path(a.reference).is_file():
    ref = Image.open(a.reference).convert("RGB")
    rw, rh = ref.size
    ref = ref.crop((int(FACE_BOX[0] * rw), int(FACE_BOX[1] * rh), int(FACE_BOX[2] * rw), int(FACE_BOX[3] * rh)))
    sheet.paste(ref.resize((cw, ch)), (lw, 0))
d.text((6, ch // 2), "REFERENCE", fill="black")
d.text((lw + cw + 10, ch // 2), "columns: start / middle / end", fill="black")
for i, lab in enumerate(labels):
    y = ch * (i + 1)
    d.text((6, y + ch // 2), lab[:36], fill="black")
    for j, (_, _, im) in enumerate([x for x in faces if x[0] == lab]):
        sheet.paste(im, (lw + j * cw, y))
sheet.save(out_dir / "contact_sheet.jpg", quality=88)
print(f"\nSaved {out_dir / 'analysis.csv'} and {out_dir / 'contact_sheet.jpg'}")
