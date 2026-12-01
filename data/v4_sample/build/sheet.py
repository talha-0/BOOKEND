import sys
from pathlib import Path
from PIL import Image, ImageDraw
# usage: sheet.py out.jpg end1 end2 ...  -> one row per end time: 3 candidates (full) + 3 face crops; first row = opening frame
V = Path(__file__).resolve().parents[1]
out, ends = sys.argv[1], sys.argv[2:]
W = Image.new("RGB", (3 * 640 + 3 * 360 + 60, (len(ends) + 1) * 360), "white"); d = ImageDraw.Draw(W)
op = Image.open(V / "02_frames/start/start_0s.png").convert("RGB")
W.paste(op.resize((640, 360)), (60, 0)); W.paste(op.crop((745, 55, 1175, 485)).resize((360, 360)), (60 + 1920, 0)); d.text((5, 170), "open", fill="black")
for r, e in enumerate(ends, 1):
    d.text((5, r * 360 + 170), e, fill="black")
    for i in (1, 2, 3):
        try: im = Image.open(V / f"02_frames/end/_takes/end_{e}s/end_{e}s_{i}_169.png").convert("RGB")
        except OSError: continue
        W.paste(im.resize((640, 360)), (60 + (i - 1) * 640, r * 360))
        W.paste(im.crop((745, 55, 1175, 485)).resize((360, 360)), (60 + 1920 + (i - 1) * 360, r * 360))
W.save(out, quality=88)
