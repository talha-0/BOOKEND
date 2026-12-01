"""Shared helpers: locate ffmpeg and read basic clip info. Imported by the other scripts."""
import os
import re
import shutil
import subprocess
from pathlib import Path


def find_ffmpeg(explicit=None):
    """Return a path to ffmpeg: --ffmpeg, $FFMPEG, PATH, or a Flowframes install."""
    candidates = [explicit, os.environ.get("FFMPEG")]
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidates.append(str(Path(local) / "Flowframes" / "FlowframesData" / "pkgs" / "av" / "ffmpeg.exe"))
    for c in candidates:
        if c and Path(c).is_file():
            return c
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise SystemExit(
        "Could not find ffmpeg. Install it, or pass --ffmpeg \"C:\\path\\to\\ffmpeg.exe\", "
        "or set the FFMPEG environment variable."
    )


def clip_info(ffmpeg, path):
    """Return dict(width, height, fps, duration) parsed from `ffmpeg -i` (no ffprobe needed)."""
    err = subprocess.run([ffmpeg, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    info = {"width": None, "height": None, "fps": None, "duration": None}
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    if m:
        h, mi, s = m.groups()
        info["duration"] = int(h) * 3600 + int(mi) * 60 + float(s)
    v = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", err)
    if v:
        info["width"], info["height"] = int(v.group(1)), int(v.group(2))
    f = re.search(r"([\d.]+) fps", err)
    if f:
        info["fps"] = float(f.group(1))
    return info


def start_second(name):
    """Start time encoded in a clip name, e.g. 'wan105-135s.mp4' -> 105. None if absent."""
    m = re.search(r"(\d+)\s*-\s*(\d+)\s*s", name)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)", name)
    return int(m.group(1)) if m else None
