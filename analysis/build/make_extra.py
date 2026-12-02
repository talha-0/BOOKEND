"""Extra data and figures for the paper (all from the project's own files; nothing is simulated except Figure 'model',
which plots Equations 8-10 and is labelled as such).

Writes build/extra.json and figures: model_curves, plateau_fit, ablation, brightness, sawtooth, start_correction,
end_frames, gown_drift (SVG) and references.jpg, correction_example.jpg (images).
"""
import csv
import json
import math
import os
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

P = Path(__file__).resolve().parents[1]
R = P.parent
V4 = R / "V4_nondelirium_woman"
FIG = P / "figures"
FF = os.path.expandvars(r"%LOCALAPPDATA%\Flowframes\FlowframesData\pkgs\av\ffmpeg.exe")
EX = P / "build" / "extra.json"
ex = json.loads(EX.read_text(encoding="utf-8")) if EX.exists() else {}

# ------------------------------------------------------------------ data
if "within" not in ex:  # static-area statistics at four times inside every V4 clip
    W, H = 960, 540
    mask = np.asarray(Image.open(V4 / "06_qc/static_mask.png").convert("L").resize((W, H)), np.float32) > 250

    def frame(f, t):
        raw = subprocess.run([FF, "-v", "error", "-ss", str(t), "-i", str(f), "-frames:v", "1", "-vf", f"scale={W}:{H}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)

    def st(a):
        y = a.mean(axis=2)
        mx, mn = a.max(axis=2), a.min(axis=2)
        return float(y[mask].mean()), float(((mx - mn) / np.maximum(mx, 1))[mask].mean())

    rows, base = [], None
    for s in range(0, 360, 15):
        for t in (0.0, 5.0, 10.0, 14.9):
            b, c = st(frame(V4 / f"04_raw/wan{s}-{s + 15}s.mp4", t))
            base = base or (b, c)
            rows.append([s + t, round(b / base[0], 4), round(c / base[1], 4)])
    ex["within"] = rows

if "corr" not in ex:  # what the start-frame correction measured on each raw last frame of V4
    rows = []
    for line in (V4 / "02_frames/start/correction_log.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"start_(\d+)s: room: brightness ([\d.]+)x of opening, sharpness ([\d.]+)x.*skin detail ([\d.]+)x of reference -> ([\d.]+)x.*"
                     r"colour ([\d.]+) away.*pattern ([\d.]+)x -> colour ([\d.]+) away, pattern ([\d.]+)x", line)
        if m:
            rows.append([int(m.group(1))] + [float(x) for x in m.groups()[1:]])
    ex["corr"] = rows

if "gown" not in ex:  # gown motif contrast and colour on the shoulder at every clip boundary (raw last frames)
    def hp(p, b):
        im = Image.open(p).convert("RGB").resize((1920, 1080)).crop(b)
        a = np.asarray(im, np.float32); bl = np.asarray(im.filter(ImageFilter.GaussianBlur(6)), np.float32)
        d = a - bl
        return float((d.mean(axis=2)).std()), float(np.abs(d[..., 2] - d[..., 1]).mean())
    box = (1000, 560, 1250, 700)
    r0 = hp(V4 / "02_frames/start/start_0s.png", box)
    rows = [[0, 1.0, 1.0]]
    for s in range(15, 375, 15):
        c, p_ = hp(V4 / f"02_frames/start/start_{s}s_raw.png", box)
        rows.append([s, round(c / r0[0], 3), round(p_ / r0[1], 3)])
    ends = []
    for s in range(15, 375, 15):
        c, p_ = hp(V4 / f"02_frames/end/end_{s}s.png", box)
        ends.append([s, round(c / r0[0], 3), round(p_ / r0[1], 3)])
    ex["gown"], ex["gown_end"] = rows, ends

if "ends" not in ex:  # end-frame candidates before use, and the chosen ones after matching
    cand = [r for r in csv.reader(open(V4 / "06_qc/end_frames/measurements.csv", encoding="utf-8")) if r and r[0].isdigit()]
    fin = {}
    for r in csv.reader(open(V4 / "06_qc/end_frames/final.csv", encoding="utf-8")):
        if r and r[0].isdigit():
            fin[r[0]] = [[float(x) for x in c.split(" -> ")] for c in r[2:8]]  # last run wins
    ex["ends"] = dict(candidates=[[float(x) for x in r[2:8]] for r in cand],
                      before=[[c[0] for c in v] for v in fin.values()], after=[[c[1] for c in v] for v in fin.values()])

if "ab" not in ex:
    ab = {}
    for arm in "AB":
        rows = [r for r in csv.DictReader(open(P / f"data/V2_ab_{arm}/analysis.csv", encoding="utf-8-sig"))][1:]
        ab[arm] = [[float(r["sharpness_x"]), float(r["saturation_x"]), float(r["brightness_x"])] for r in rows]
    ex["ab"] = ab
EX.write_text(json.dumps(ex), encoding="utf-8")


def series(name):
    out = []
    for r in csv.DictReader(open(P / "data" / name / "analysis.csv", encoding="utf-8-sig")):
        m = re.search(r"wan(\d+)-(\d+)s", r["clip"])
        out.append((int(m.group(1)), float(r["sharpness_x"]), float(r["saturation_x"]), float(r["brightness_x"])))
    return sorted(out)


# ------------------------------------------------------------------ svg helper
class Chart:
    def __init__(self, w, h, x0, x1, y0, y1, xlabel, ylabel, xt, yt, xfmt=str, yfmt=lambda v: f"{v:g}", legend_rows=0, left=62):
        self.W, self.H = w, h
        self.L, self.Rm, self.T, self.B = left, 18, 14, 46 + 16 * legend_rows
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.pw, self.ph = w - self.L - self.Rm, h - self.T - self.B
        s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Helvetica, Arial, sans-serif" font-size="13">',
             f'<rect width="{w}" height="{h}" fill="#fff"/>']
        for v in yt:
            s.append(f'<line x1="{self.L}" x2="{w - self.Rm}" y1="{self.Y(v):.1f}" y2="{self.Y(v):.1f}" stroke="#e5e7eb"/>')
            s.append(f'<text x="{self.L - 7}" y="{self.Y(v) + 4:.1f}" text-anchor="end" fill="#374151">{yfmt(v)}</text>')
        for v in xt:
            s.append(f'<line x1="{self.X(v):.1f}" x2="{self.X(v):.1f}" y1="{self.T}" y2="{self.T + self.ph}" stroke="#f3f4f6"/>')
            s.append(f'<text x="{self.X(v):.1f}" y="{self.T + self.ph + 17}" text-anchor="middle" fill="#374151">{xfmt(v)}</text>')
        s.append(f'<rect x="{self.L}" y="{self.T}" width="{self.pw}" height="{self.ph}" fill="none" stroke="#9ca3af"/>')
        s.append(f'<text x="{self.L + self.pw / 2}" y="{self.T + self.ph + 36}" text-anchor="middle" fill="#111827">{xlabel}</text>')
        s.append(f'<text transform="translate(15,{self.T + self.ph / 2}) rotate(-90)" text-anchor="middle" fill="#111827">{ylabel}</text>')
        self.s, self.nleg = s, 0

    def X(self, v): return self.L + self.pw * (v - self.x0) / (self.x1 - self.x0)
    def Y(self, v): return self.T + self.ph * (1 - (v - self.y0) / (self.y1 - self.y0))

    def line(self, pts, col, label=None, dash="", width=2.2, dots=True):
        p = " ".join(f"{self.X(x):.1f},{self.Y(min(max(y, self.y0), self.y1)):.1f}" for x, y in pts)
        self.s.append(f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="{width}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
        if dots:
            for x, y in pts:
                self.s.append(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(min(max(y, self.y0), self.y1)):.1f}" r="2.6" fill="{col}"/>')
        if label: self.legend(col, label, dash)

    def dots(self, pts, col, label=None, r=3.2, opacity=0.75):
        for x, y in pts:
            self.s.append(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(min(max(y, self.y0), self.y1)):.1f}" r="{r}" fill="{col}" fill-opacity="{opacity}"/>')
        if label: self.legend(col, label, dot=True)

    def hline(self, v, text=None, col="#9ca3af"):
        self.s.append(f'<line x1="{self.L}" x2="{self.W - self.Rm}" y1="{self.Y(v):.1f}" y2="{self.Y(v):.1f}" stroke="{col}" stroke-dasharray="3 3"/>')
        if text: self.s.append(f'<text x="{self.W - self.Rm - 4}" y="{self.Y(v) - 5:.1f}" text-anchor="end" fill="#6b7280" font-size="12">{text}</text>')

    def band(self, lo, hi, col="#d1fae5"):
        self.s.insert(2, f'<rect x="{self.L}" y="{self.Y(hi):.1f}" width="{self.pw}" height="{self.Y(lo) - self.Y(hi):.1f}" fill="{col}"/>')

    def vband(self, a, b, col="#f3f4f6"):
        self.s.insert(2, f'<rect x="{self.X(a):.1f}" y="{self.T}" width="{self.X(b) - self.X(a):.1f}" height="{self.ph}" fill="{col}"/>')

    def text(self, x, y, t, anchor="start", col="#111827", size=12):
        self.s.append(f'<text x="{self.X(x):.1f}" y="{self.Y(y):.1f}" text-anchor="{anchor}" fill="{col}" font-size="{size}">{t}</text>')

    def legend(self, col, label, dash="", dot=False):
        y = self.T + self.ph + 56 + 16 * self.nleg
        if dot:
            self.s.append(f'<circle cx="{self.L + 17}" cy="{y - 4}" r="4" fill="{col}"/>')
        else:
            self.s.append(f'<line x1="{self.L}" x2="{self.L + 34}" y1="{y - 4}" y2="{y - 4}" stroke="{col}" stroke-width="2.6"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
        self.s.append(f'<text x="{self.L + 42}" y="{y}" fill="#111827">{label}</text>')
        self.nleg += 1

    def save(self, name):
        (FIG / f"{name}.svg").write_text("\n".join(self.s + ["</svg>"]), encoding="utf-8")


mmss = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"
x_ = lambda v: f"{v:.1f}×" if abs(v * 10 - round(v * 10)) < 1e-6 else f"{v:.2f}×"
TT = list(range(0, 361, 60))

# 1 model curves (Equations 8-10), not data
c = Chart(900, 400, 0, 24, 0, 8, "number of clips after the first, k", "expected squared error, in units of σ²", range(0, 25, 4), range(0, 9, 2), legend_rows=4)
K = np.arange(0, 25)
c.line([(k, k) for k in K], "#ea580c", "Eq. 8 · naive chaining: random walk, E‖e‖² = kσ²", dots=False)
for lam, col in ((0.4, "#2563eb"), (0.8, "#059669")):
    v, pts = 0.0, []
    for k in K:
        pts.append((k, v)); v = (1 - lam) ** 2 * v + lam ** 2 * 0.25 + 1.0
    c.line(pts, col, f"Eq. 10 · anchored, adherence λ = {lam}, anchor error σ_a² = 0.25σ²: levels off at {(lam ** 2 * 0.25 + 1) / (1 - (1 - lam) ** 2):.2f}σ²", dots=False)
c.line([(k, 1.17 ** k - 1) for k in K if 1.17 ** k - 1 <= 8.2], "#b91c1c", "Eq. 9 · processed feedback: a statistic grows as g^k (here g = 1.17, shown as g^k − 1)", dash="7 4", dots=False)
c.save("model_curves")

# 2 plateau fit
st_ = json.loads((P / "build/stats.json").read_text(encoding="utf-8"))
c = Chart(900, 400, 0, 11, 0.95, 1.6, "clip index k (30 s clips)", "sharpness relative to the first clip", range(0, 12), [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6], yfmt=x_, legend_rows=4)
for name, col, lab in (("V3", "#2563eb", "V3"), ("V2_first_30s_clips", "#7c3aed", "V2, first build")):
    ser = series(name); f = st_[name]["sharp_plateau_fit"]
    c.dots([(i, r[1]) for i, r in enumerate(ser)], col, f"{lab}: measured", r=4.2, opacity=0.9)
    xs = np.linspace(0, 11, 111)
    c.line([(x, f["q_inf"] - (f["q_inf"] - 1) * f["rho"] ** x) for x in xs], col, f"{lab}: fit q_k = q∞ − (q∞ − 1)ρ^k with q∞ = {f['q_inf']:.2f}, ρ = {f['rho']:.2f}", dots=False, width=1.8)
c.save("plateau_fit")

# 3 ablation
c = Chart(900, 360, 0.6, 4.4, 0.95, 1.55, "clip of the test (15 s each, V2, 1:00–2:00)", "relative to the first clip of the video", [1, 2, 3, 4], [1.0, 1.1, 1.2, 1.3, 1.4, 1.5], yfmt=x_, legend_rows=4,
          xfmt=lambda v: ["", "1:00–1:15", "1:15–1:30", "1:30–1:45", "1:45–2:00"][int(v)])
A, B = ex["ab"]["A"], ex["ab"]["B"]
c.line([(i + 1, r[0]) for i, r in enumerate(B)], "#b91c1c", "sharpness, untouched raw start frames")
c.line([(i + 1, r[0]) for i, r in enumerate(A)], "#059669", "sharpness, start frames corrected by region")
c.line([(i + 1, r[1]) for i, r in enumerate(B)], "#b91c1c", "saturation, untouched raw start frames", dash="6 4")
c.line([(i + 1, r[1]) for i, r in enumerate(A)], "#059669", "saturation, start frames corrected by region", dash="6 4")
c.save("ablation")

# 4 brightness of all builds
SER = [("V1_pass1_processed_feedback", "A · naive chaining, processed frames fed back (V1, first pass)", "#b91c1c", "7 4"),
       ("V1_naive", "B · raw last frame only (V1, second pass)", "#ea580c", ""),
       ("V2_first_30s_clips", "C · both ends anchored, 30 s clips (V2, first build)", "#7c3aed", ""),
       ("V3", "C · both ends anchored, 30 s clips (V3)", "#2563eb", ""),
       ("V2_redo", "D · corrected start frames, 15 s clips (V2, rebuild)", "#059669", ""),
       ("V4", "D · corrected start frames and measured end frames, 15 s clips (V4)", "#0f172a", "")]
c = Chart(900, 430, 0, 375, 0.9, 1.25, "start time of the clip in the video (min:s)", "brightness relative to the first clip", TT, [0.9, 1.0, 1.1, 1.2], xfmt=mmss, yfmt=x_, legend_rows=6)
c.band(0.9, 1.1, "#f0fdf4"); c.hline(1.1, "acceptance limit ±10%")
for name, lab, col, dash in SER:
    ser = series(name)
    if name.startswith("V1_pass1"): ser = [r for r in ser if r[0] < 285]
    c.line([(r[0], r[3]) for r in ser], col, lab, dash)
c.save("drift_brightness")

# 5 sawtooth inside V4
w = ex["within"]
c = Chart(900, 380, 0, 360, 0.95, 1.2, "time in the video (min:s)", "static room area, relative to the opening frame", TT, [0.95, 1.0, 1.05, 1.1, 1.15, 1.2], xfmt=mmss, yfmt=x_, legend_rows=2)
for s in range(0, 360, 30): c.vband(s, s + 15)
c.line([(r[0], r[2]) for r in w], "#b45309", "saturation, sampled at 0, 5, 10 and 14.9 s of each clip (shaded bands mark alternate clips)", dots=True, width=1.6)
c.line([(r[0], r[1]) for r in w], "#0f172a", "brightness, same samples", dots=True, width=1.6)
c.save("sawtooth")

# 6 what each clip adds to the face, and what the correction removes
k = ex["corr"]
c = Chart(900, 380, 0, 375, 0.9, 1.8, "time of the clip boundary (min:s)", "fine skin detail, relative to the reference", TT, [1.0, 1.2, 1.4, 1.6, 1.8], xfmt=mmss, yfmt=x_, legend_rows=2)
c.hline(1.05, "tolerance 1.05×")
for r in k:
    c.s.append(f'<line x1="{c.X(r[0]):.1f}" x2="{c.X(r[0]):.1f}" y1="{c.Y(r[3]):.1f}" y2="{c.Y(r[4]):.1f}" stroke="#9ca3af" stroke-width="1.2"/>')
c.dots([(r[0], r[3]) for r in k], "#b91c1c", "raw last frame of each clip (what the clip added)", r=4.2, opacity=0.9)
c.dots([(r[0], r[4]) for r in k], "#059669", "after correction (what the next clip starts from)", r=4.2, opacity=0.9)
c.save("start_correction")

# 7 end frames before and after matching
e = ex["ends"]
names = ["brightness", "room sharpness", "saturation", "face detail"]
lim = [(0.97, 1.03), (0.80, 1.25), (0.92, 1.08), (0.80, 1.25)]
c = Chart(900, 400, 0.4, 4.6, 0.75, 1.55, "", "relative to the opening frame (face: to the reference)", [1, 2, 3, 4], [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5], yfmt=x_, legend_rows=3,
          xfmt=lambda v: names[int(v) - 1])
rng = np.random.default_rng(3)
for i in range(4):
    lo, hi = lim[i]
    c.s.insert(2, f'<rect x="{c.X(i + 0.62):.1f}" y="{c.Y(hi):.1f}" width="{c.X(i + 1.38) - c.X(i + 0.62):.1f}" height="{c.Y(lo) - c.Y(hi):.1f}" fill="#ecfdf5" stroke="#a7f3d0"/>')
    c.dots([(i + 0.82 + rng.uniform(-0.1, 0.1), r[i]) for r in e["candidates"]], "#b91c1c", "all 71 candidates as returned by the image editor" if i == 0 else None, r=2.8, opacity=0.55)
    c.dots([(i + 1.18 + rng.uniform(-0.07, 0.07), r[i]) for r in e["after"]], "#059669", "the 24 chosen frames after matching to the opening frame" if i == 0 else None, r=3.2, opacity=0.8)
c.legend("#a7f3d0", "accepted range for each measure")
c.save("end_frames")

# 8 gown drift
g, ge = ex["gown"], ex["gown_end"]
c = Chart(900, 380, 0, 375, 0.8, 2.2, "time in the video (min:s)", "relative to the opening frame", TT, [1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2], xfmt=mmss, yfmt=x_, legend_rows=3)
c.hline(1.0)
c.line([(r[0], r[2]) for r in g], "#7c3aed", "colour strength of the gown's motifs in the raw last frame of each clip (shoulder patch)")
c.line([(r[0], r[1]) for r in g], "#0f172a", "contrast of the motifs in the same patch", width=1.6)
c.dots([(r[0], r[2]) for r in ge], "#059669", "colour strength of the motifs in the end frame given to each clip", r=3.6, opacity=0.9)
c.save("gown_drift")

# 9 SSIM of every V4 clip against the frames it was given (data from make_ssim.py)
if (P / "build/ssim.json").exists():
    sv = json.loads((P / "build/ssim.json").read_text(encoding="utf-8"))["V4"]
    c = Chart(900, 380, 0, 360, 0.7, 1.0, "start time of the clip in the video (min:s)", "structural similarity (SSIM)", TT, [0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0], xfmt=mmss, yfmt=lambda v: f"{v:.2f}", legend_rows=3)
    xs = [i * 15 for i in range(len(sv))]
    c.line(list(zip(xs, [r[1] for r in sv])), "#0f172a", "first frame of the clip against the start frame it was given")
    c.line(list(zip(xs, [r[2] for r in sv])), "#059669", "last frame of the clip against the end frame it was given")
    c.line(list(zip(xs, [r[3] for r in sv])), "#9ca3af", "last frame against an unrelated end frame of the same video (baseline)", dash="5 4")
    c.save("ssim")

# ------------------------------------------------------------------ image figures
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if b else "C:/Windows/Fonts/arial.ttf", s)
Cw = R / "00_shared/characters/woman_v4"
items = [("1  Empty scene plate", R / "00_shared/scene/icu_scene.png"), ("2  Face, generated from text", Cw / "woman_v4_face_soul1.png"),
         ("3  Character reference (face placed into the plate)", Cw / "woman_v4_ref.png"), ("4  Garment sheet", Cw / "gown/sheet.png"),
         ("5  Prop sheet (pulse oximeter)", R / "00_shared/props/oximeter/sheet.png"), ("6  A reference-built end frame (3:00)", V4 / "02_frames/end/end_180s.png")]
cw, ch, gap, lab = 800, 450, 10, 38
im = Image.new("RGB", (3 * cw + 2 * gap, 2 * (ch + lab) + gap), "white"); d = ImageDraw.Draw(im)
for i, (t, p) in enumerate(items):
    a = Image.open(p).convert("RGB")
    sc = min(cw / a.width, ch / a.height); a = a.resize((int(a.width * sc), int(a.height * sc)), Image.LANCZOS)
    x, y = (i % 3) * (cw + gap), (i // 3) * (ch + lab + gap)
    d.rectangle([x, y + lab, x + cw, y + lab + ch], fill="#f3f4f6")
    im.paste(a, (x + (cw - a.width) // 2, y + lab + (ch - a.height) // 2))
    d.text((x + 4, y + 4), t, font=F(25, True), fill="#111827")
im.save(FIG / "references.jpg", quality=88)

# raw last frame against its corrected version (V4, boundary at 3:00), face and gown crops
raw, fix, op = [Image.open(V4 / f"02_frames/start/{n}").convert("RGB").resize((1920, 1080)) for n in ("start_180s_raw.png", "start_180s.png", "start_0s.png")]
boxes = [("face", (745, 55, 1155, 555)), ("room (bed rail and curtain, upper right)", (1400, 40, 1900, 540))]
cells = [("opening frame", op), ("raw last frame of the clip ending at 3:00", raw), ("after correction: start frame of the next clip", fix)]
cw = 560; im = Image.new("RGB", (3 * cw + 20, 2 * (cw + 8) + 40), "white"); d = ImageDraw.Draw(im)
for ci, (t, a) in enumerate(cells):
    d.text((ci * (cw + 10) + 4, 6), t, font=F(22, True), fill="#111827")
    for ri, (n, b) in enumerate(boxes):
        im.paste(a.crop(b).resize((cw, cw), Image.LANCZOS), (ci * (cw + 10), 40 + ri * (cw + 8)))
im.save(FIG / "correction_example.jpg", quality=90)
row = [r for r in ex["corr"] if r[0] == 180][0]
print("correction at 180 s:", row)
print("gown last:", g[-1], "| within sat range", min(r[2] for r in w), max(r[2] for r in w), "| corr face raw", min(r[3] for r in k), max(r[3] for r in k))
print("candidates sat", min(r[2] for r in e["candidates"]), max(r[2] for r in e["candidates"]))
