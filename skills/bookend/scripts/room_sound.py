"""One continuous room sound for a joined video, with the patient's speech kept.

The generator invents a different sound for every clip (a monitor beep in some, a hum or breathing in others, near
silence in others). This builds one sound track for the whole video:
  1. the bed: one clip that has a clean, regular monitor beep is cut to a whole number of beep periods and looped
     (short cross-fade at a quiet moment between two beeps), at a fixed level;
  2. the speech: in the clips where the patient speaks, the loud stretch of that clip's own sound (the voice) is laid
     over the bed at its place in the video, with short fades. Nothing else of the clips' sound is used.
The picture is not touched. Output: a 48 kHz stereo WAV, to be put on any copy of the video without re-encoding it:
    ffmpeg -i video.mp4 -i room_sound.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k out.mp4

    python room_sound.py <clips folder> --bed <clip.mp4> --speech 60 240 [--bed-db -40] -o room_sound.wav

--speech takes the start second of each clip in which the person speaks. Listen to the result once: a loud noise
that is not speech in one of those clips would be kept too. Propose this step to the user before the first run.
"""
import argparse
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

from _ffmpeg import find_ffmpeg

p = argparse.ArgumentParser()
p.add_argument("clips", help="folder with the clips, named <prefix><start>-<end>s.mp4")
p.add_argument("--bed", required=True, help="one clip with a clean, regular room sound"); p.add_argument("--speech", type=int, nargs="*", default=[])
p.add_argument("--bed-db", type=float, default=-40.0, help="RMS level of the bed, dBFS")
p.add_argument("--clip-seconds", type=int, default=15); p.add_argument("--total", type=float, default=None)
p.add_argument("--fps", type=int, default=30); p.add_argument("--pattern", default="*.mp4"); p.add_argument("--ffmpeg")
p.add_argument("--window", action="append", default=[], metavar="START:A-B",
               help="also keep seconds A to B of the clip that starts at START, high-passed at 250 Hz: for a quiet line the loudness search misses under a low rumble")
p.add_argument("-o", "--out", required=True)
a = p.parse_args()
FF = find_ffmpeg(a.ffmpeg)
SR = 48000


def pcm(c, af=None):
    r = subprocess.run([FF, "-v", "error", "-i", str(c), *(["-af", af] if af else []), "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(np.float32).reshape(-1, 2) / 32768


def env(x, win=0.05):
    n = int(SR * win); m = x.mean(1)
    return np.sqrt((m[:len(m) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12), n


named = [(re.search(r"(\d+)-\d+s$", q.stem), q) for q in Path(a.clips).glob(a.pattern)]
clips = {int(m.group(1)) // a.clip_seconds: q for m, q in named if m}   # by clip number, so a clip being remade does not shift the others
nclips = max(clips) + 1
kept = [(a.clip_seconds * a.fps - (0 if i == nclips - 1 else 1)) / a.fps for i in range(nclips)]   # each clip but the last drops its final frame
starts = np.concatenate([[0], np.cumsum(kept)])
total = a.total or float(starts[-1])

# ---- bed: whole beep periods, looped
b = pcm(a.bed); e, n = env(b)
z = e - e.mean(); ac = np.correlate(z, z, "full")[len(z) - 1:]; k = 6 + int(ac[6:30].argmax()); period = k * n   # 0.3-1.5 s
thr = np.median(e) * 2.5; on = [i for i in range(1, len(e)) if e[i] > thr and e[i - 1] <= thr]
first = (on[0] * n if on else 0)
cut0 = max(0, first - period // 2)                       # start half a period before a beep: a quiet moment
nper = (len(b) - cut0 - SR // 10) // period
loop = b[cut0:cut0 + nper * period].copy()
xf = int(0.05 * SR); t = np.linspace(0, 1, xf)[:, None]   # cross-fade the loop's end into its start
tail = b[cut0 + nper * period: cut0 + nper * period + xf]
if len(tail) == xf:
    loop[:xf] = loop[:xf] * t + tail * (1 - t)
loop *= 10 ** (a.bed_db / 20) / (np.sqrt((loop ** 2).mean()) + 1e-9)
N = int(total * SR); out = np.tile(loop, (N // len(loop) + 1, 1))[:N].copy()
fi = int(0.5 * SR); out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fi:] *= np.linspace(1, 0, fi)[:, None]
print(f"bed: {Path(a.bed).name}, beep period {period / SR:.2f} s, loop {len(loop) / SR:.2f} s ({nper} beeps), level {a.bed_db} dB")

# ---- speech: the loud stretch of each speaking clip, laid over the bed
for s in a.speech:
    i = s // a.clip_seconds; c = clips[i]; x = pcm(c); e, n = env(x); db = 20 * np.log10(e); bg = np.median(db)
    loud = db > bg + 14
    if not loud.any(): print(f"speech {s}s: nothing loud found in {c.name}"); continue
    idx = np.where(loud)[0]; segs = []; st = idx[0]; pr = idx[0]
    for j in idx[1:]:
        if j - pr > 14: segs.append((st, pr)); st = j          # gap over 0.7 s: a new stretch
        pr = j
    segs.append((st, pr))
    segs = [g for g in segs if g[1] - g[0] >= 3]               # at least 0.2 s
    for g0, g1 in segs:
        s0 = max(0, g0 * n - int(0.25 * SR)); s1 = min(len(x), (g1 + 1) * n + int(0.35 * SR)); seg = x[s0:s1].copy()
        f = min(int(0.12 * SR), len(seg) // 2); seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
        o = int(starts[i] * SR) + s0; m = min(len(seg), N - o)
        if m > 0: out[o:o + m] += seg[:m]
        print(f"speech in {c.name}: {s0 / SR:.2f}-{s1 / SR:.2f} s of the clip -> {starts[i] + s0 / SR:.2f}-{starts[i] + s1 / SR:.2f} s of the video, peak {20 * np.log10(np.abs(seg).max() + 1e-9):.1f} dB")
for w in a.window:
    s, ab = w.split(":"); w0, w1 = map(float, ab.split("-")); i = int(s) // a.clip_seconds
    x = pcm(clips[i], "highpass=f=250,highpass=f=250"); seg = x[int(w0 * SR):int(w1 * SR)].copy()
    f = min(int(0.12 * SR), len(seg) // 2); seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
    o = int((starts[i] + w0) * SR); m = min(len(seg), N - o); out[o:o + m] += seg[:m]
    print(f"speech window in {clips[i].name}: {w0:.2f}-{w1:.2f} s of the clip -> {starts[i] + w0:.2f}-{starts[i] + w1:.2f} s of the video, high-passed, peak {20 * np.log10(np.abs(seg).max() + 1e-9):.1f} dB")
pk = float(np.abs(out).max())
if pk > 0.98: out *= 0.98 / pk
with wave.open(a.out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print(f"saved {a.out}: {N / SR:.2f} s")
