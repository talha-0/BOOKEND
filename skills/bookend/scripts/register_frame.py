"""Put an image editor's frame onto exactly the same pixel grid as the opening frame.

Image editors do not return a picture at the video's size, and they do not always keep the room in the same place:
the same editor returns some frames with every fixed object where it was and others a fraction of a percent wider
or taller (in the ICU project about 30% of Nano Banana Pro's 2752x1536 frames were about 0.8% wide, which moved
the bed rails 5-8 px after a plain centre crop; GPT Image moved fixed objects 2-7 px in every frame). A fixed
centre crop cannot undo that, the video generator copies the displaced room, and the start-frame correction then
refuses to reset it.

This script replaces the centre crop. It measures where the fixed parts of the room are in the candidate (phase
correlation on a grid of tiles), fits one scale and one offset per axis, and resamples the candidate ONCE from its
full-size original to the video size with that mapping. It then reports what is left.

    python register_frame.py candidate.png out.png --opening start_0s.png [--mask static_mask.png]
        [--size 1920x1080] [--max-residual 1.0] [--boxes x,y,w,h ...] [--measure]

Exit code 0 = registered: nine fixed tiles in ten within --max-residual px and every named box within 1.5x that;
2 = not (reject the candidate).
One line is printed either way. Nothing is sharpened or blurred; the only resampling is the single resize every
candidate needs anyway.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def tile_shift(a, b):
    """Shift (dx, dy) of tile a against tile b, sub-pixel, and the correlation peak's strength."""
    a = a - a.mean()
    b = b - b.mean()
    w = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    F = np.fft.fft2(a * w) * np.conj(np.fft.fft2(b * w))
    c = np.fft.ifft2(F / (np.abs(F) + 1e-9)).real
    y, x = np.unravel_index(c.argmax(), c.shape)
    peak = float(c[y, x])
    H, W = c.shape

    def sub(l, m, r):
        d = l - 2 * m + r
        return 0.0 if abs(d) < 1e-9 else float(np.clip((l - r) / (2 * d), -0.5, 0.5))

    dx = x + sub(c[y, (x - 1) % W], c[y, x], c[y, (x + 1) % W])
    dy = y + sub(c[(y - 1) % H, x], c[y, x], c[(y + 1) % H, x])
    if dx > W / 2:
        dx -= W
    if dy > H / 2:
        dy -= H
    return dx, dy, peak


def warp(src, m, size):
    """Resample src (PIL) to size with x_src = m[0]*x + m[1], y_src = m[2]*y + m[3]; edges are repeated."""
    pad = 24
    a = np.asarray(src)
    a = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode="edge")
    return Image.fromarray(a).transform(size, Image.AFFINE, (m[0], 0, m[1] + pad, 0, m[2], m[3] + pad),
                                        resample=Image.BICUBIC)


def measure(img, op, tiles, static):
    """Per-tile shift of img against op. Returns rows (cx, cy, dx, dy, peak) for usable tiles."""
    g = luma(np.asarray(img, np.float32))
    rows = []
    for (x0, y0, x1, y1) in tiles:
        if static is not None and static[y0:y1, x0:x1].mean() < 0.6:
            continue
        t = op[y0:y1, x0:x1]
        if t.std() < 4:      # a flat tile has nothing to lock on to
            continue
        dx, dy, pk = tile_shift(g[y0:y1, x0:x1], t)
        rows.append(((x0 + x1) / 2, (y0 + y1) / 2, dx, dy, pk))
    return np.array(rows, np.float64) if rows else np.zeros((0, 5))


def robust_line(x, v):
    """v = p*x + q fitted with outliers (a person in the tile) dropped. Returns p, q, inlier flags."""
    keep = np.ones(len(x), bool)
    p = q = 0.0
    for _ in range(6):
        if keep.sum() < 3:
            break
        A = np.stack([x[keep], np.ones(keep.sum())], 1)
        p, q = np.linalg.lstsq(A, v[keep], rcond=None)[0]
        r = np.abs(v - (p * x + q))
        thr = max(1.0, 2.5 * np.median(r[keep]))
        new = r < thr
        if (new == keep).all():
            break
        keep = new
    return p, q, keep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--opening", required=True, help="the video's opening frame (or the scene plate) at the video size")
    ap.add_argument("--mask", help="static mask; without it every tile is tried and tiles that disagree are dropped")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--max-residual", type=float, default=1.0, help="shift allowed on nine fixed tiles in ten, px; named boxes may be 1.5x this")
    ap.add_argument("--boxes", nargs="*", default=[], metavar="x,y,w,h",
                    help="extra fixed objects to report by name-less box (rails, a monitor); they must also pass")
    ap.add_argument("--measure", action="store_true", help="report only; write the plain centre crop")
    a = ap.parse_args()

    W, H = (int(v) for v in a.size.lower().split("x"))
    src = Image.open(a.input).convert("RGB")
    sw, sh = src.size
    op_img = Image.open(a.opening).convert("RGB")
    if op_img.size != (W, H):   # a scene plate at the editor's size: bring it to the video size the usual way
        ow, oh = op_img.size
        cw, chh = min(ow, oh * W // H), min(oh, ow * H // W)
        op_img = op_img.crop(((ow - cw) // 2, (oh - chh) // 2, (ow - cw) // 2 + cw, (oh - chh) // 2 + chh)).resize((W, H), Image.LANCZOS)
    op = luma(np.asarray(op_img, np.float32))
    static = None
    if a.mask:
        static = (np.asarray(Image.open(a.mask).convert("L").resize((W, H)), np.float32) / 255 > 0.99).astype(np.float32)

    tw, th = W // 10, H // 6
    tiles = [(x, y, x + tw, y + th) for y in range(0, H - th + 1, th // 2) for x in range(0, W - tw + 1, tw // 2)]
    boxes = []
    for b in a.boxes:
        x, y, w, h = (int(v) for v in b.split(","))
        boxes.append((x, y, x + w, y + h))

    # start from the centre crop every candidate used to get
    cw, chh = min(sw, sh * W / H), min(sh, sw * H / W)
    m = [cw / W, (sw - cw) / 2, chh / H, (sh - chh) / 2]
    first = None
    for it in range(4):
        cur = warp(src, m, (W, H))
        rows = measure(cur, op, tiles, static)
        if len(rows) < 6:
            print(f"register: only {len(rows)} usable fixed tiles -> NOT registered")
            cur.save(a.output)
            sys.exit(2)
        px, qx, kx = robust_line(rows[:, 0], rows[:, 2])
        py, qy, ky = robust_line(rows[:, 1], rows[:, 3])
        keep = kx & ky
        res = np.hypot(rows[keep, 2], rows[keep, 3])
        if first is None:
            first = (float(np.median(res)), float(res.max()), px, qx, py, qy)
        if a.measure or it == 3:
            break
        # content sits at x + (px*x + qx) in the candidate: sample the source that much further along
        m = [m[0] * (1 + px), m[1] + m[0] * qx, m[2] * (1 + py), m[3] + m[2] * qy]

    cur = warp(src, m, (W, H))
    rows = measure(cur, op, tiles, static)
    px, qx, kx = robust_line(rows[:, 0], rows[:, 2])
    py, qy, ky = robust_line(rows[:, 1], rows[:, 3])
    keep = kx & ky
    res = np.hypot(rows[keep, 2], rows[keep, 3])
    g = luma(np.asarray(cur, np.float32))
    bres = []
    for (x0, y0, x1, y1) in boxes:
        dx, dy, _ = tile_shift(g[y0:y1, x0:x1], op[y0:y1, x0:x1])
        bres.append(float(np.hypot(dx, dy)))
    # nine tiles in ten within the limit (a tile half-covered by an arm reads a little off), named boxes within 1.5x
    p90 = float(np.percentile(res, 90))
    ok = p90 <= a.max_residual and all(v <= 1.5 * a.max_residual for v in bres) and keep.sum() >= (0.5 * len(rows) if a.mask else 12)
    cur.save(a.output)
    sx = m[0] / (cw / W)
    sy = m[2] / (chh / H)
    print(f"register: before, fixed tiles off by median {first[0]:.1f} px, max {first[1]:.1f} px"
          f" -> scale x {1 / sx:.4f}, y {1 / sy:.4f}, moved {(m[1] - (sw - cw) / 2) / m[0]:+.1f}, {(m[3] - (sh - chh) / 2) / m[2]:+.1f} px"
          f" -> after, median {float(np.median(res)):.2f} px, 9 in 10 within {p90:.2f} px on {int(keep.sum())} of {len(rows)} tiles"
          + (f", boxes {', '.join(f'{b:.1f}' for b in bres)} px" if bres else "")
          + (" -> OK" if ok else f" -> NOT in place (limit {a.max_residual} px)"))
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
