"""Correct a start (or end) frame region by region against fixed references, with no whole-frame blur.

Wan changes every clip a little: skin gets more lined, the clothing's colour shifts and its pattern gets
crisper, the room gets sharper and brighter. Each clip's last frame is the next start frame, so the changes
compound. This script brings each region back to its own reference:

1. Room: everything that never moves (locked camera) is restored from the opening frame. First the frame's
   overall brightness and colour are matched to the opening frame on that static area, so there is no seam.
   Pixels where this frame differs from the opening frame (a hand or head inside the static area) are kept.
2. Face and neck: fine skin-and-hair detail is turned down to the character reference's level (as in
   normalize_frame.py; never turned up).
3. Clothing: the garment's colour is moved back to the reference colour, and its pattern strength is matched
   to the reference (up or down). Garment pixels are found by colour inside the torso box, so hands, blanket
   and pillow are left alone.

Build the static mask once per video with:  anchor_frame.py --make-mask <mask.png> --opening <frame> <clips...>
Then:  anchor_frame.py <in.png> <out.png> --opening <opening.png> --mask <mask.png>
           --face x,y,w,h --face-ref <character_ref.png>
           --garment-patch x,y,w,h --torso x,y,w,h [--garment-ref <character_ref.png>] [--debug <folder>]
--garment-patch is a small box of clean fabric on the chest in the opening frame (1920x1080); the reference's
colour and pattern are read from the same box in --garment-ref (default: the opening frame).
Needs: pip install numpy pillow; ffmpeg for --make-mask.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from _ffmpeg import find_ffmpeg  # noqa: E402
from normalize_frame import blur, box, ref_crop, soften_face, texture  # noqa: E402


def load(p, size=None):
    im = Image.open(p).convert("RGB")
    return im.resize(size, Image.LANCZOS) if size and im.size != size else im


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def ycc(a):
    y = luma(a)
    return y, (a[..., 2] - y) * 0.564, (a[..., 0] - y) * 0.713


def from_ycc(y, cb, cr):
    r, b = y + cr / 0.713, y + cb / 0.564
    g = (y - 0.299 * r - 0.114 * b) / 0.587
    return np.stack([r, g, b], axis=2)


def make_mask(out, opening, clips, ffmpeg, every=3.0, thresh=16.0):
    """Static area = pixels whose blurred brightness stays close to the opening frame in every sampled frame."""
    w, h = 480, 270
    op = np.asarray(load(opening, (1920, 1080)).resize((w, h), Image.BILINEAR).convert("L"), np.float32)
    opb = blur(op, 3)
    worst = np.zeros((h, w), np.float32)
    n = 0
    for c in clips:
        raw = subprocess.run([ffmpeg, "-v", "error", "-i", str(c), "-vf", f"fps=1/{every},scale={w}:{h}", "-f", "rawvideo",
                              "-pix_fmt", "gray", "-"], capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
        for f in fr:
            fb_ = blur(f, 3)
            fb_ *= np.median(opb) / np.median(fb_)  # ignore overall brightness drift
            worst = np.maximum(worst, np.abs(fb_ - opb))
            n += 1
    static = (worst < thresh).astype(np.float32)
    static = (blur(static, 4) > 0.97).astype(np.float32)  # erode: stay clear of anything that moved
    m = Image.fromarray((static * 255).astype(np.uint8)).resize((1920, 1080), Image.BILINEAR)
    m.save(out)
    print(f"static mask from {n} frames: {static.mean() * 100:.0f}% of the frame never moves -> {out}")


def garment_stats(a, patch, weight=None):
    y, cb, cr = ycc(a)
    sl = (slice(patch[1], patch[3]), slice(patch[0], patch[2]))
    band = (y - blur(y, 2.0))[sl]
    if weight is None:
        return float(np.median(cb[sl])), float(np.median(cr[sl])), float((band ** 2).mean())
    wgt = weight[sl]
    if wgt.sum() < 50:
        return None
    return (float((cb[sl] * wgt).sum() / wgt.sum()), float((cr[sl] * wgt).sum() / wgt.sum()),
            float(((band ** 2) * wgt).sum() / wgt.sum()))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", nargs="?")
    p.add_argument("output", nargs="?")
    p.add_argument("clips", nargs="*")
    p.add_argument("--make-mask")
    p.add_argument("--opening", required=True)
    p.add_argument("--mask")
    p.add_argument("--face")
    p.add_argument("--face-ref")
    p.add_argument("--ref-face")
    p.add_argument("--tolerance", type=float, default=1.05)
    p.add_argument("--garment-patch")
    p.add_argument("--torso")
    p.add_argument("--garment-ref")
    p.add_argument("--pattern-max", type=float, default=1.6,
                   help="largest gain on the garment pattern; 1.0 = only ever soften it, never strengthen")
    p.add_argument("--room-test", choices=["structure", "detail"], default="structure",
                   help="how the room restoration decides that something moved into the static area: 'structure' "
                        "(default) compares the pictures after a wide blur, so edges that only got sharper are reset; "
                        "'detail' is the older rule, which leaves them alone")
    p.add_argument("--restore-box", action="append", metavar="x,y,w,h",
                   help="a region always copied from the opening frame (repeatable), e.g. a monitor's digits")
    p.add_argument("--soften-rest", type=float, metavar="LIMIT",
                   help="outside the static area, the face box and the garment: reduce fine detail to at most LIMIT "
                        "times the opening frame's level (e.g. 1.15); detail is never added")
    p.add_argument("--ffmpeg", help="path to ffmpeg (default: $FFMPEG, PATH, or a Flowframes install)")
    p.add_argument("--debug")
    p.add_argument("--measure", action="store_true", help="only print the frame's measurements; write nothing")
    a = p.parse_args()

    if a.make_mask:
        clips = [c for c in [a.input, a.output] + a.clips if c]
        make_mask(a.make_mask, a.opening, clips, find_ffmpeg(a.ffmpeg))
        return

    size = (1920, 1080)
    img = load(a.input, size)
    op = np.asarray(load(a.opening, size), np.float32)
    x = np.asarray(img, np.float32)
    notes = []
    gmask = None
    static = np.asarray(Image.open(a.mask).convert("L").resize(size), np.float32) / 255 if a.mask else None

    # measurements that the report and the corrections share
    def sharp(arr, m):
        g = luma(arr)
        lap = g[1:-1, 1:-1] * -4 + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
        mm = m[1:-1, 1:-1] > 0.99
        return float((lap[mm] ** 2).mean())

    if static is not None:
        sel = static > 0.99
        gains = np.array([op[..., c][sel].mean() / x[..., c][sel].mean() for c in range(3)])
        room_sharp = sharp(x, static) / sharp(op, static)
        notes.append(f"room: brightness {1 / gains.mean():.3f}x of opening, sharpness {room_sharp:.2f}x")
        if not a.measure:
            x = x * np.clip(gains, 0.85, 1.15)
            # keep anything that is not the room (a hand or head that reached into the static area)
            if a.room_test == "detail":
                # older rule: any local difference keeps the frame's pixels, so edges that only got sharper
                # (bed rails) count as "changed" and are never reset
                d = blur(np.abs(luma(x) - luma(op)), 6)
                m = static * (d < 10)
            else:
                # compare the two pictures after a wide blur: an object that moved in changes the local average
                # brightness; a rail or curtain edge that only became sharper does not, and is reset
                d = np.abs(blur(luma(x), 10) - blur(luma(op), 10))
                m = static * (d < 8)
            m = np.clip(blur((blur(m, 5) > 0.9).astype(np.float32), 5), 0, 1)
            x = x * (1 - m[..., None]) + op * m[..., None]
            notes[-1] += (f" -> restored from the opening frame ({m.mean() * 100:.0f}% of the frame), "
                          f"static-area sharpness now {sharp(x, static) / sharp(op, static):.2f}x")
            if a.debug:
                Path(a.debug).mkdir(parents=True, exist_ok=True)
                Image.fromarray((m * 255).astype(np.uint8)).save(Path(a.debug) / "room_mask.jpg")
    img = Image.fromarray(x.clip(0, 255).astype(np.uint8))

    if a.face and a.face_ref:
        fb = box(a.face)
        target = texture(ref_crop(load(a.face_ref), fb, a.ref_face, size))
        before = texture(img.crop(fb))
        gain = 1.0
        if not a.measure:
            img, gain = soften_face(img, fb, target, a.tolerance)
        notes.append(f"face: skin detail {before / target:.2f}x of reference"
                     + ("" if a.measure else f" -> {texture(img.crop(fb)) / target:.2f}x (gain {gain:.2f})"))

    if a.garment_patch and a.torso:
        gp, tb = box(a.garment_patch), box(a.torso)
        ref = np.asarray(load(a.garment_ref or a.opening, size), np.float32)
        rcb, rcr, rpat = garment_stats(ref, gp)
        x = np.asarray(img, np.float32)
        y, cb, cr = ycc(x)
        ccb, ccr, _ = garment_stats(x, gp)  # median: robust to a hand crossing the patch
        yy = float(np.median(y[gp[1]:gp[3], gp[0]:gp[2]]))
        covered = float(np.hypot(ccb - rcb, ccr - rcr))
    if a.garment_patch and a.torso and covered > 4.0:
        # the patch does not show fabric (a hand or arm lies over it): its colour would select skin as "garment"
        # and pull it toward the fabric colour, so the garment is left as it is and the readings are not used
        notes.append(f"garment: patch covered (colour {covered:.1f} away from the reference fabric, most likely a hand "
                     f"over it) -> garment not measured or changed")
    elif a.garment_patch and a.torso:
        near = (np.hypot(blur(cb, 2) - ccb, blur(cr, 2) - ccr) < 3.0) & (np.abs(blur(y, 6) - yy) < 55)
        gm = np.zeros(y.shape, np.float32)
        gm[tb[1]:tb[3], tb[0]:tb[2]] = near[tb[1]:tb[3], tb[0]:tb[2]]
        gm = np.clip(blur((blur(gm, 5) > 0.6).astype(np.float32), 4), 0, 1)
        gmask = gm
        st = garment_stats(x, gp, gm) or (ccb, ccr, rpat)
        dist = float(np.hypot(st[0] - rcb, st[1] - rcr))
        pg = float(np.clip(np.sqrt(rpat / max(st[2], 1e-6)), 0.5, a.pattern_max))
        notes.append(f"garment: colour {dist:.1f} away from reference (Cb {st[0]:+.1f} vs {rcb:+.1f}, Cr {st[1]:+.1f} vs {rcr:+.1f}), "
                     f"pattern {st[2] / rpat:.2f}x")
        if not a.measure:
            cb2, cr2 = cb + gm * (rcb - st[0]), cr + gm * (rcr - st[1])
            base = blur(y, 2.0)
            y2 = base + (y - base) * (1 + gm * (pg - 1))
            x = from_ycc(y2, cb2, cr2)
            img = Image.fromarray(x.clip(0, 255).astype(np.uint8))
            after = garment_stats(np.asarray(img, np.float32), gp, gm)
            notes[-1] += (f" -> colour {np.hypot(after[0] - rcb, after[1] - rcr):.1f} away, pattern {after[2] / rpat:.2f}x "
                          f"(garment area {gm.mean() * 100:.0f}% of the frame)")
            if a.debug:
                Image.fromarray((gm * 255).astype(np.uint8)).save(Path(a.debug) / "garment_mask.jpg")

    # fixed regions that must read exactly as in the opening frame at a clip boundary (e.g. a monitor's digits)
    if a.restore_box and not a.measure:
        x = np.asarray(img, np.float32)
        for spec in a.restore_box:
            bx = box(spec)
            bm = np.zeros(x.shape[:2], np.float32)
            bm[bx[1]:bx[3], bx[0]:bx[2]] = 1
            bm = np.clip(blur(bm, 3), 0, 1)
            x = x * (1 - bm[..., None]) + op * bm[..., None]
        img = Image.fromarray(x.clip(0, 255).astype(np.uint8))
        notes.append(f"restored {len(a.restore_box)} fixed box(es) from the opening frame")

    # soft surfaces outside the room, face and garment (bedding, pillow): fine detail may only be reduced, never
    # added, down to at most --soften-rest times the opening frame's level in the same region
    if a.soften_rest:
        x = np.asarray(img, np.float32)
        region = np.ones(x.shape[:2], np.float32)
        if static is not None:
            region *= (static < 0.5)
        if a.face:
            fb = box(a.face)
            region[fb[1]:fb[3], fb[0]:fb[2]] = 0
        if gmask is not None:
            region *= (gmask < 0.5)
        sel = region > 0.5
        y, cb, cr = ycc(x)
        base = blur(y, 2.0)
        yo = luma(op)
        e_x = float(((y - base)[sel] ** 2).mean())
        e_o = float(((yo - blur(yo, 2.0))[sel] ** 2).mean())
        ratio = e_x / max(e_o, 1e-6)
        gain = float(np.clip(np.sqrt(a.soften_rest / max(ratio, 1e-6)), 0.5, 1.0))
        notes.append(f"other surfaces: fine detail {ratio:.2f}x of opening")
        if not a.measure and gain < 0.999:
            rf = np.clip(blur(region, 4), 0, 1)
            y2 = base + (y - base) * (1 + rf * (gain - 1))
            x = from_ycc(y2, cb, cr)
            img = Image.fromarray(x.clip(0, 255).astype(np.uint8))
            y3 = luma(np.asarray(img, np.float32))
            notes[-1] += f" -> {float(((y3 - blur(y3, 2.0))[sel] ** 2).mean()) / max(e_o, 1e-6):.2f}x (gain {gain:.2f})"

    if not a.measure:
        img.save(a.output)
    print(" | ".join(notes))


if __name__ == "__main__":
    main()
