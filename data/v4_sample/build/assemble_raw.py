"""V4 plain join with NO processing (no grading, blur, brightness or loudness changes).
The 24 clips of 04_raw in order; every clip but the last drops its final frame (the next clip starts on it).
All clips have sound; it is cut to the same length as the picture."""
import subprocess
from pathlib import Path
FF = str(Path.home() / "AppData/Local/Flowframes/FlowframesData/pkgs/av/ffmpeg.exe")
V = Path(__file__).resolve().parents[1]
items = [(V / f"04_raw/wan{s}-{s + 15}s.mp4", 450 if s == 345 else 449) for s in range(0, 360, 15)]
out = V / "07_final/full_video_0-360s_raw.mp4"
out.parent.mkdir(exist_ok=True)
args, parts = [FF, "-hide_banner", "-loglevel", "error", "-y"], []
for i, (c, n) in enumerate(items):
    assert c.is_file(), c
    args += ["-i", str(c)]
    parts.append(f"[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{i}];[{i}:a]atrim=end={n / 30:.6f},asetpts=PTS-STARTPTS[a{i}];")
fc = "".join(parts) + "".join(f"[v{i}][a{i}]" for i in range(len(items))) + f"concat=n={len(items)}:v=1:a=1[v][a]"
args += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
subprocess.run(args, check=True)
print("saved", out, sum(n for _, n in items), "frames expected")
