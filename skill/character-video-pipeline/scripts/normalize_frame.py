"""Bring a start or end frame back to the video's look and the character's real skin texture, without
blurring the whole image.

Two kinds of creep make the person look like someone else:
- Wan adds skin texture over a clip: by the last frame, older skin shows crosshatched wrinkles, freckle
  patterns and crunchy neck lines that the reference does not have. That frame becomes the next start frame.
- Nano Banana end frames come back more saturated and crisper, and redraw hair and skin lines.
Blurring the whole frame to compensate only makes everything soft. This script:

1. Scales saturation down to the look reference (clip 1's first frame); never raises it.
2. With --face and --face-ref (recommended): measures skin-and-hair detail (finer than sigma 3) relative to
   face structure (sigma 3-12) in the face-and-neck box, compares it with the same box in the character reference,
   and turns down only that detail band, only inside that box (feathered edges), until it matches. Hair strands,
   skin lines and pores soften; face shape, eyes and edges stay. Ratios work across poses because both
   bands are measured on the same crop.
3. --cap-sharpness 1.3 (recommended for start frames): the smallest uniform blur that brings whole-frame
   sharpness down to that multiple of the look reference. Wan sharpens the whole frame a little every clip
   (gown pattern, pillow, sheets: V3's last frames went 0.95x, 1.55x, 1.86x, 2.04x over four clips), and the
   next clip starts from it, so it compounds. Capping at 1.3x stops the climb without visibly softening.
4. --global-blur: the old mode, a uniform blur until whole-frame sharpness matches the look reference.

Usage:
  python normalize_frame.py <in.png> <look_reference.png> <out.png> --face x,y,w,h --face-ref <character_ref.png>
         [--ref-face x,y,w,h] [--tolerance 1.05] [--cap-sharpness 1.3] [--global-blur]
The face box is on 1920x1080 and includes the neck; set it once per video from the opening frame (locked
camera, head on the pillow). --ref-face is the box in the reference image; by default the same box is scaled
to the reference's size (right when the reference was made in the same scene plate).
Check the result with check_end_frame.py. If a candidate needs heavy softening (gain below about 0.5),
prefer another candidate.
Needs: pip install numpy pillow
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter


def stats(img):
    hsv = np.asarray(img.convert("HSV"), dtype=np.float32)
    g = np.asarray(img.convert("L"), dtype=np.float32)
    lap = g[1:-1, 1:-1] * -4 + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return hsv[..., 1].mean(), lap.var()


def blur(a, r):
    """Separable Gaussian blur of a 2-D float array (numpy only; PIL cannot blur float images)."""
    a = np.asarray(a, dtype=np.float32)
    rad = max(1, int(round(3 * r)))
    k = np.exp(-0.5 * (np.arange(-rad, rad + 1) / float(r)) ** 2).astype(np.float32)
    k /= k.sum()
    for axis in (0, 1):
        p = np.pad(a, [(rad, rad) if ax == axis else (0, 0) for ax in (0, 1)], mode="edge")
        n = a.shape[axis]
        a = sum(w * (p[i:i + n] if axis == 0 else p[:, i:i + n]) for i, w in enumerate(k))
    return a


def texture(crop):
    """Skin-and-hair detail (finer than sigma 3) divided by face structure (sigma 3-12) in a crop.
    Pose-independent; tested on V2 frames, it ranks a crunchy Wan last frame (1.9x the reference) far above
    Nano Banana end frames (1.0-1.1x), matching what the eye sees. A fine/mid ratio (sigma 1 vs 1-3) did not."""
    g = np.asarray(crop.convert("L"), dtype=np.float32)
    b3, b12 = blur(g, 3.0), blur(g, 12.0)
    return float(((g - b3) ** 2).mean() / (((b3 - b12) ** 2).mean() + 1e-6))


def box(s):
    x, y, w, h = (int(v) for v in s.split(","))
    return (x, y, x + w, y + h)


def ref_crop(ref, fb, ref_face, size):
    if ref_face:
        rb = box(ref_face)
    else:
        sx, sy = ref.size[0] / size[0], ref.size[1] / size[1]
        rb = (int(fb[0] * sx), int(fb[1] * sy), int(fb[2] * sx), int(fb[3] * sy))
    return ref.crop(rb).resize((fb[2] - fb[0], fb[3] - fb[1]), Image.LANCZOS)


def soften_face(img, fb, target, tolerance):
    """Turn down the fine band inside the face box until texture() is at most target * tolerance."""
    rgb = np.asarray(img, dtype=np.float32)
    base = np.stack([blur(rgb[..., c], 3.0) for c in range(3)], axis=2)
    mask = np.zeros(rgb.shape[:2], np.float32)
    mask[fb[1]:fb[3], fb[0]:fb[2]] = 1
    mask = blur(mask, 20)  # feathered edge
    gain = 1.0
    for _ in range(6):
        cur = texture(img.crop(fb))
        if cur <= target * tolerance:
            break
        gain = max(0.3, gain * float(np.sqrt(target * tolerance / cur)))
        g = 1 - mask * (1 - gain)
        img = Image.fromarray((base + g[..., None] * (rgb - base)).clip(0, 255).astype(np.uint8))
    return img, gain


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input")
    p.add_argument("look_reference", help="clip 1's first frame (the video's colour look)")
    p.add_argument("output")
    p.add_argument("--face", help="x,y,w,h of face and neck on 1920x1080")
    p.add_argument("--face-ref", help="character reference image (target skin texture)")
    p.add_argument("--ref-face", help="x,y,w,h of the face in the character reference")
    p.add_argument("--tolerance", type=float, default=1.05)
    p.add_argument("--cap-sharpness", type=float, help="blur the whole frame just enough to stay at or below this "
                   "multiple of the look reference's sharpness (e.g. 1.3)")
    p.add_argument("--global-blur", action="store_true", help="old mode: blur the whole frame to the look reference")
    a = p.parse_args()

    img = Image.open(a.input).convert("RGB")
    look = Image.open(a.look_reference).convert("RGB").resize(img.size)
    s0, k0 = stats(img)
    sr, kr = stats(look)
    if s0 > sr:
        hsv = np.asarray(img.convert("HSV"), dtype=np.float32)
        hsv[..., 1] *= sr / s0
        img = Image.fromarray(hsv.clip(0, 255).astype(np.uint8), "HSV").convert("RGB")
    notes = []
    if a.cap_sharpness and stats(img)[1] > kr * a.cap_sharpness:
        before = stats(img)[1] / kr
        radius = 3.0
        for r in [round(0.2 + 0.05 * i, 2) for i in range(57)]:
            if stats(img.filter(ImageFilter.GaussianBlur(r)))[1] <= kr * a.cap_sharpness:
                radius = float(r)  # plain float: PIL rejects numpy floats
                break
        img = img.filter(ImageFilter.GaussianBlur(radius))
        notes.append(f"sharpness cap {before:.2f}x -> {stats(img)[1] / kr:.2f}x (blur {radius:.2f})")
    if a.face and a.face_ref:
        fb = box(a.face)
        target = texture(ref_crop(Image.open(a.face_ref).convert("RGB"), fb, a.ref_face, img.size))
        before = texture(img.crop(fb))
        img, gain = soften_face(img, fb, target, a.tolerance)
        after = texture(img.crop(fb))
        notes.append(f"face texture {before / target:.2f}x -> {after / target:.2f}x of reference (fine-band gain {gain:.2f})"
                     + ("  [heavy: consider another candidate]" if gain < 0.5 else ""))
    elif a.face or a.face_ref:
        raise SystemExit("--face and --face-ref go together")
    if a.global_blur:
        radius = 0.0
        if stats(img)[1] > kr * 1.02:
            for r in [round(0.2 + 0.1 * i, 1) for i in range(29)]:
                if stats(img.filter(ImageFilter.GaussianBlur(r)))[1] <= kr * 1.02:
                    radius = float(r)  # plain float: PIL rejects numpy floats
                    break
            else:
                radius = 3.0
            img = img.filter(ImageFilter.GaussianBlur(radius))
        notes.append(f"global blur {radius:.1f}")
    s1, k1 = stats(img)
    img.save(a.output)
    print(f"saturation {s0 / sr:.2f}x -> {s1 / sr:.2f}x | whole-frame sharpness {k0 / kr:.2f}x -> {k1 / kr:.2f}x"
          + "".join(" | " + n for n in notes))


if __name__ == "__main__":
    main()
