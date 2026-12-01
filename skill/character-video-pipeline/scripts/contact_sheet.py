"""
Tile images (or the first frame of videos) into one sheet to compare candidates side by side.
Order is left to right, top to bottom, and is printed.

    python contact_sheet.py soul_1.png soul_2.png soul_3.png soul_4.png -o sheet.jpg
    python contact_sheet.py ref.png cand_1.png --cols 2 --width 960 -o compare.jpg
    python contact_sheet.py a.png b.png --crop 1100:760:640:60 -o faces.jpg   # same crop on every input
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ffmpeg import clip_info, find_ffmpeg  # noqa: E402


def make_sheet(files, out, cols=2, width=960, crop=None, ffmpeg=None):
    """Write a tiled sheet of `files` to `out`. Returns the output path."""
    ffmpeg = find_ffmpeg(ffmpeg)
    files = [Path(f) for f in files]
    if not files:
        raise SystemExit("No images given.")
    for f in files:
        if not f.is_file():
            raise SystemExit(f"Can't find {f}")
    if crop:
        cw, ch = (int(x) for x in crop.split(":")[:2])
        aspect = ch / cw
    else:
        info = clip_info(ffmpeg, files[0])
        aspect = (info["height"] / info["width"]) if info["width"] else 9 / 16
    w = width - width % 2
    h = max(2, int(round(w * aspect / 2)) * 2)
    cols = max(1, min(cols, len(files)))

    pre = f"crop={crop}," if crop else ""
    chains = [f"[{i}:v]{pre}scale={w}:{h}:force_original_aspect_ratio=decrease,"
              f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1[v{i}]" for i in range(len(files))]
    if len(files) == 1:
        graph = chains[0].replace("[v0]", "[out]")
    else:
        layout = "|".join(f"{(i % cols) * w}_{(i // cols) * h}" for i in range(len(files)))
        labels = "".join(f"[v{i}]" for i in range(len(files)))
        graph = ";".join(chains) + f";{labels}xstack=inputs={len(files)}:layout={layout}:fill=black[out]"

    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"]
    for f in files:
        cmd += ["-i", str(f)]
    cmd += ["-filter_complex", graph, "-map", "[out]", "-frames:v", "1", str(out)]
    subprocess.run(cmd, check=True)
    return Path(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+")
    p.add_argument("-o", "--output", default="sheet.jpg")
    p.add_argument("--cols", type=int, default=2)
    p.add_argument("--width", type=int, default=960, help="width of each tile in pixels")
    p.add_argument("--crop", help="ffmpeg crop W:H:X:Y applied to every input first")
    p.add_argument("--ffmpeg")
    a = p.parse_args()
    out = make_sheet(a.files, a.output, a.cols, a.width, a.crop, a.ffmpeg)
    for i, f in enumerate(a.files, 1):
        print(f"{i}. {f}")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
