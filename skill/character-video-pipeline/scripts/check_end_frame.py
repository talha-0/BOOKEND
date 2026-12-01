"""Check end-frame candidates (and the start frame) against the character reference before using one.

Over a clip, Wan adds skin texture to older faces (crosshatched wrinkles, freckle patterns, crunchy neck
lines), and Nano Banana redraws hair and skin lines. Either way the person stops looking like the reference.
For the start frame and each candidate this measures, inside the face-and-neck box:

  texture = skin-and-hair detail (finer than sigma 3) / face structure (sigma 3-12), divided by the same in
  the reference.
  1.0 = the reference's skin; above 1.3 = over-textured (looks like a different, older or crunchier person);
  below 0.7 = waxy, plastic skin. The ratio is pose-independent, so a turned head still compares fairly.

It also writes a side-by-side sheet (start | candidates | reference, cropped to the face box) to judge the
identity by eye: face shape, eyes, hairline and hair pattern, neck lines.

Usage: python check_end_frame.py --start start_60s.png --reference ref.png --face 760,80,380,500
                                 [--ref-face x,y,w,h] -o check_60s.jpg candidate1.png [candidate2.png ...]
Pick the candidate that looks most like the reference with texture closest to 1.0. Then run
normalize_frame.py with --face/--face-ref on it, and on the start frame too if its texture is above 1.15.
Needs: pip install numpy pillow
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from normalize_frame import box, ref_crop, texture  # noqa: E402

SIZE = (1920, 1080)


def verdict(t):
    return "OVER-TEXTURED" if t > 1.3 else "waxy" if t < 0.7 else "ok"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("candidates", nargs="+")
    p.add_argument("--start", required=True)
    p.add_argument("--reference", required=True, help="character reference image")
    p.add_argument("--face", required=True, help="x,y,w,h of face and neck on 1920x1080")
    p.add_argument("--ref-face", help="x,y,w,h of the face in the reference (default: same box, scaled)")
    p.add_argument("-o", "--out", required=True)
    a = p.parse_args()

    fb = box(a.face)
    rc = ref_crop(Image.open(a.reference).convert("RGB"), fb, a.ref_face, SIZE)
    rt = texture(rc)
    rows = []
    for label, path in [("start frame", a.start)] + [(Path(c).name, c) for c in a.candidates]:
        im = Image.open(path).convert("RGB")
        if im.size != SIZE:
            print(f"  note: {Path(path).name} is {im.size[0]}x{im.size[1]}; crop it to 16:9 first (resized for the check)")
            im = im.resize(SIZE)
        crop = im.crop(fb)
        t = texture(crop) / rt
        rows.append((label, crop, f"texture {t:.2f}x  {verdict(t)}"))
        print(f"{label[-44:]:44} texture {t:5.2f}x of reference  {verdict(t)}")
    rows.append(("reference", rc, "texture 1.00x"))

    h = 600
    tiles = [(n, c.resize((int(c.size[0] * h / c.size[1]), h), Image.LANCZOS), s) for n, c, s in rows]
    sheet = Image.new("RGB", (sum(t.size[0] for _, t, _ in tiles) + 10 * (len(tiles) + 1), h + 70), "white")
    d = ImageDraw.Draw(sheet)
    x = 10
    for n, t, s in tiles:
        sheet.paste(t, (x, 10))
        d.text((x, h + 18), n[:48], fill="black")
        d.text((x, h + 38), s, fill="red" if "OVER" in s or "waxy" in s else "black")
        x += t.size[0] + 10
    sheet.save(a.out, quality=92)
    print("sheet:", a.out)


if __name__ == "__main__":
    main()
