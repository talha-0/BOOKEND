"""Interpolate a finished video 2x, 4x or 8x with RIFE (rife-ncnn-vulkan), outside the Flowframes GUI.

Use it for long assembled masters. Flowframes 1.36 cannot read the frame count of a multi-minute file
(it reports "Total Number Of Frames: 0", extracts every frame, then cancels with "Frame extraction failed").
Short raw clips work in Flowframes; this script works for both. It finds the RIFE engine bundled with
Flowframes, or takes --rife <folder containing rife-ncnn-vulkan.exe>.

Older rife-ncnn builds only double the frame rate, so 4x runs two 2x passes (as Flowframes does).
Each finished stage is skipped on a re-run, so an interrupted run resumes. Temporary frames
(about 3 MB each at 1080p; a 6-minute 4x run peaks near 200 GB) are deleted at the end.
Run one RIFE job at a time: two jobs sharing a GPU crashed rife-ncnn. Speed on an RTX A1000 at 1080p: about 3.6 output frames per second, so a 6-minute video at 4x takes about 5 hours.

Usage: python rife_interpolate.py <input.mp4> <output.mp4> [--factor 4] [--model rife-v3.1] [--crf 20]
                                  [--work <temp dir>] [--rife <dir>] [--ffmpeg <path>] [--gpu 0]
The output keeps the input's audio (copied) and runs at input fps x factor.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _ffmpeg import find_ffmpeg  # noqa: E402


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def find_rife(explicit):
    cands = [explicit]
    if os.environ.get("LOCALAPPDATA"):
        cands.append(str(Path(os.environ["LOCALAPPDATA"]) / "Flowframes/FlowframesData/pkgs/rife-ncnn"))
    for c in cands:
        if c:
            exe = Path(c) / ("rife-ncnn-vulkan.exe" if os.name == "nt" else "rife-ncnn-vulkan")
            if exe.is_file():
                return exe
    raise SystemExit("Could not find rife-ncnn-vulkan. Install Flowframes or pass --rife <folder>.")


def count(d):
    return sum(1 for _ in d.glob("*.png"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--factor", type=int, default=4, choices=[2, 4, 8])
    p.add_argument("--model", default="rife-v3.1", help="model folder name next to the RIFE exe")
    p.add_argument("--crf", type=int, default=20)
    p.add_argument("--work", default=None, help="temp folder (default: <output folder>/_rife_work)")
    p.add_argument("--rife", default=None)
    p.add_argument("--ffmpeg", default=None)
    p.add_argument("--gpu", default="0")
    a = p.parse_args()

    ff = find_ffmpeg(a.ffmpeg)
    rife = find_rife(a.rife)
    model = rife.parent / a.model
    if not model.is_dir():
        raise SystemExit(f"model folder not found: {model}")
    src, out = Path(a.input).resolve(), Path(a.output).resolve()
    work = Path(a.work) if a.work else out.parent / "_rife_work"
    err = subprocess.run([ff, "-hide_banner", "-i", str(src)], capture_output=True, text=True).stderr
    m = re.search(r"([\d.]+) fps", err)
    if not m:
        raise SystemExit("could not read the input frame rate")
    fps = float(m.group(1))
    passes = {2: 1, 4: 2, 8: 3}[a.factor]
    stages = [work / f"s{i}" for i in range(passes + 1)]
    for d in stages:
        d.mkdir(parents=True, exist_ok=True)

    # The marker sits outside the frame folder: rife-ncnn reads every file in its input folder, and a
    # non-image file there made it crash on the last pair, losing the final three output frames.
    done_marker = work / "_extracted"
    if not done_marker.exists():
        log("extracting frames")
        shutil.rmtree(stages[0])
        stages[0].mkdir()
        subprocess.run([ff, "-v", "error", "-y", "-i", str(src), "-vsync", "0", str(stages[0] / "%08d.png")], check=True)
        done_marker.write_text(str(count(stages[0])))
    n = int(done_marker.read_text())
    log(f"input frames: {n}")

    for i in range(passes):
        a_dir, b_dir, expect = stages[i], stages[i + 1], n * 2 ** (i + 1)
        label = f"pass {i + 1}/{passes} (2x)"
        if count(b_dir) == expect:
            log(f"{label}: already done")
        else:
          for attempt in (1, 2, 3):  # rife-ncnn occasionally crashes (e.g. GPU memory shared with another job)
              shutil.rmtree(b_dir)
              b_dir.mkdir()
              log(f"{label}: {count(a_dir)} -> {expect} frames" + (f" (attempt {attempt})" if attempt > 1 else ""))
              proc = subprocess.Popen([str(rife), "-i", str(a_dir), "-o", str(b_dir), "-m", str(model), "-g", a.gpu,
                                       "-j", "2:2:2", "-f", "%08d.png"],
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
              t0 = time.time()
              while proc.poll() is None:
                  time.sleep(60)
                  k = count(b_dir)
                  rate = k / (time.time() - t0)
                  log(f"{label}: {k}/{expect} ({rate:.1f} fps, ~{(expect - k) / rate / 60 if rate else 0:.0f} min left)")
              if proc.returncode == 0 and count(b_dir) == expect:
                  break
              log(f"{label}: RIFE stopped (exit {proc.returncode}, {count(b_dir)} of {expect} frames)")
          else:
            raise SystemExit(f"{label} failed 3 times; run one RIFE job at a time and check GPU memory")
        shutil.rmtree(a_dir, ignore_errors=True)  # the previous stage is no longer needed

    out_fps = fps * a.factor
    log(f"encoding {out_fps:g} fps")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-framerate", f"{out_fps:g}",
                    "-i", str(stages[-1] / "%08d.png"), "-i", str(src), "-map", "0:v", "-map", "1:a?",
                    "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
    # No -shortest: with copied audio it cut the last ~0.65 s (78 frames) of a 6-minute 120 fps video.
    # Check the frame count before deleting the frames, so a bad encode can be redone without re-running RIFE.
    probe = subprocess.run([ff, "-hide_banner", "-i", str(out), "-map", "0:v", "-c", "copy", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    got = re.findall(r"frame=\s*(\d+)", probe)
    if not got or int(got[-1]) != count(stages[-1]):
        raise SystemExit(f"encoded {got[-1] if got else '?'} frames, expected {count(stages[-1])}; frames kept in {work}")
    shutil.rmtree(work, ignore_errors=True)
    log(f"saved {out}")


if __name__ == "__main__":
    main()
