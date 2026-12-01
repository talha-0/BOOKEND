"""Assemble chained clips into one video: frame-exact joins, every clip graded to clip 1's look, room sound
matched in loudness, and brightness eased into each join so there is no visible step.

Why each part exists (all seen on the ICU project):
- Joins: clip n+1 starts on clip n's last frame, so every clip except the last drops its final frame
  (otherwise that frame shows twice). Override per clip with --keep name=frames.
- Look: Wan clips vary a little in saturation, sharpness and brightness. Each clip is measured on 5 frames
  (480x270, the same metric as analyze_clips.py) and graded to clip 1 times the targets. --sat-target 0.92 and
  --sharp-target 0.8 make the whole video softer and less saturated than clip 1 (the user found it too crisp).
- Faces (recommended): with --face x,y,w,h --face-ref <character ref>, each clip's softening is set by the
  face-and-neck texture instead of whole-frame sharpness: just enough blur that the skin matches the reference
  (--face-target 1.0). On V3 the 0.8x sharpness target left faces at 0.4-0.6x the reference's texture (waxy,
  "the whole thing looks blurry"); face calibration needs only sigma 0.4-0.6. The blur is solved for each clip's start and end and ramped
  between them, because Wan crispens skin over a clip. --sharp-target is ignored then.
- Brightness steps: Wan's exposure differs from clip to clip, up to 8% at a join, which reads as a flicker.
  Where a join steps more than --ramp-threshold %, the earlier clip's brightness eases over its last
  --ramp-seconds to meet the next clip. The ramp is solved by rendering the actual graded frames, because
  ffmpeg's eq brightness moves the RGB frame mean about 1.2-1.3x its nominal value.
- Sound: each clip's room tone (20th-percentile level) is lifted or lowered to the median of all clips,
  peaks capped at -3 dB, with 30 ms fades at the joins. Clips without audio borrow the room sound of
  --ambient-from (a speech-free clip).

Usage:
  python assemble.py <clips folder or clip files...> -o <out.mp4> [--sat-target 1.0] [--sharp-target 1.0]
         [--face x,y,w,h --face-ref ref.png [--face-target 1.0]] [--ramp-threshold 1.0] [--ramp-seconds 1.0] [--ambient-from wan90-120s.mp4] [--keep wan0-30s.mp4=897]
         [--crf 16] [--plan-only] [--ffmpeg <path>]
Clips are ordered by the <start>-<end>s in their names. Writes <out>.plan.json beside the video.
Needs: pip install numpy
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from _ffmpeg import find_ffmpeg  # noqa: E402

FF = None


def frame_count(clip):
    err = subprocess.run([FF, "-hide_banner", "-i", str(clip), "-map", "0:v:0", "-c", "copy", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return int(err.rsplit("frame=", 1)[1].split()[0])


def grab(clip, vf, t=None, index=None):
    """One frame at 480x270 RGB, after filter vf, by time or by frame index."""
    chain = ([f"select=eq(n\\,{index})"] if index is not None else []) + ([vf] if vf else []) + \
            ["scale=480:270", "format=rgb24"]
    cmd = [FF, "-v", "error"] + (["-ss", f"{t:.3f}"] if t is not None else []) + \
          ["-i", str(clip), "-frames:v", "1", "-vf", ",".join(chain), "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(270, 480, 3).astype(np.float32)


def metrics(clip, dur, vf=""):
    """(saturation, sharpness, brightness) averaged over 5 frames spread through the clip."""
    out = []
    for f in (0.1, 0.3, 0.5, 0.7, 0.9):
        x = grab(clip, vf, t=dur * f)
        g = x.mean(axis=2)
        lap = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
        mx, mn = x.max(axis=2), x.min(axis=2)
        out.append((((mx - mn) / np.maximum(mx, 1)).mean(), lap.var(), x.mean()))
    return tuple(float(v) for v in np.mean(out, axis=0))


def audio_levels(clip):
    raw = subprocess.run([FF, "-v", "error", "-i", str(clip), "-map", "0:a:0?", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    if len(raw) < 32000:
        return None, None
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    w = 8000
    db = 20 * np.log10(np.array([np.sqrt(np.mean(x[i * w:(i + 1) * w] ** 2)) + 1e-9 for i in range(len(x) // w)]))
    return float(np.percentile(db, 20)), float(20 * np.log10(np.abs(x).max() + 1e-9))


def grade_vf(x, brightness=None, end=None):
    """The clip's grade as one filter string; end='start'/'end' uses that end's blur when the blur ramps."""
    b = x["brightness_offset"] if brightness is None else brightness
    vf = f"eq=saturation={x['saturation_factor']}:brightness={b:.4f}"
    s = x.get(f"blur_sigma_{end}", x["blur_sigma"]) if end else x["blur_sigma"]
    return vf + (f",gblur=sigma={s}" if s else "")


def main():
    global FF
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clips", nargs="+")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--sat-target", type=float, default=1.0, help="saturation vs clip 1 (V2 used 0.92)")
    p.add_argument("--sharp-target", type=float, default=1.0, help="sharpness vs clip 1 (V2 used 0.8)")
    p.add_argument("--face", help="x,y,w,h face-and-neck box on 1920x1080: soften each clip by face texture instead")
    p.add_argument("--face-ref", help="character reference image (target skin texture) for --face")
    p.add_argument("--ref-face", help="x,y,w,h of the face in the reference (default: same box, scaled)")
    p.add_argument("--face-target", type=float, default=1.0, help="face texture vs the reference (1.0 = same skin)")
    p.add_argument("--ramp-threshold", type=float, default=1.0, help="%% brightness step that gets a ramp")
    p.add_argument("--ramp-seconds", type=float, default=1.0)
    p.add_argument("--ambient-from", default=None, help="clip whose room sound fills clips without audio")
    p.add_argument("--keep", action="append", default=[], help="name=frames to keep for one clip")
    p.add_argument("--crf", type=int, default=16)
    p.add_argument("--plan-only", action="store_true")
    p.add_argument("--ffmpeg", default=None)
    a = p.parse_args()
    FF = find_ffmpeg(a.ffmpeg)

    files = []
    for c in a.clips:
        c = Path(c)
        files += sorted(c.glob("*.mp4")) if c.is_dir() else [c]
    key = lambda f: int(m.group(1)) if (m := re.search(r"(\d+)-\d+s", f.name)) else 10 ** 9  # noqa: E731
    files = sorted(files, key=key)
    if not files:
        raise SystemExit("no clips found")
    keeps = dict(k.split("=") for k in a.keep)
    print("clips:", ", ".join(f.name for f in files))

    plan = []
    for i, c in enumerate(files):
        n = frame_count(c)
        keep = int(keeps.get(c.name, n - 1 if i < len(files) - 1 else n))
        plan.append({"clip": c.name, "path": str(c), "frames": n, "frames_kept": keep, "fps": 30.0})
        err = subprocess.run([FF, "-hide_banner", "-i", str(c)], capture_output=True, text=True).stderr
        if (m := re.search(r"([\d.]+) fps", err)):
            plan[-1]["fps"] = float(m.group(1))

    face_box = None
    if a.face or a.face_ref:
        if not (a.face and a.face_ref):
            raise SystemExit("--face and --face-ref go together")
        from normalize_frame import box, ref_crop, texture
        face_box = box(a.face)
        ref_tex = texture(ref_crop(Image.open(a.face_ref).convert("RGB"), face_box, a.ref_face, (1920, 1080)))

        def face_tex(clip, dur, vf, fracs=(0.25, 0.5, 0.75)):
            """Face-and-neck texture vs the reference, averaged over full-size frames at fracs, after filter vf."""
            vals = []
            for f in fracs:
                raw = subprocess.run([FF, "-v", "error", "-ss", f"{dur * f:.3f}", "-i", str(clip), "-frames:v", "1",
                                      "-vf", (vf + "," if vf else "") + "scale=1920:1080,format=rgb24", "-f", "rawvideo",
                                      "-"], capture_output=True).stdout
                im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3))
                vals.append(texture(im.crop(face_box)) / ref_tex)
            return float(np.mean(vals))

    r_sat, r_sharp, r_luma = metrics(files[0], plan[0]["frames"] / plan[0]["fps"])
    for x in plan:
        c, dur = Path(x["path"]), x["frames"] / x["fps"]
        s0, k0, l0 = metrics(c, dur)
        sat_f = min(1.0, a.sat_target * r_sat / s0)
        bright = (r_luma - l0) / 255.0
        for _ in range(2):  # brightness changes measured saturation, so re-measure and correct
            s1, _, l1 = metrics(c, dur, f"eq=saturation={sat_f:.3f}:brightness={bright:.4f}")
            sat_f = min(1.0, sat_f * a.sat_target * r_sat / s1)
            bright += (r_luma - l1) / 255.0
        base = f"eq=saturation={sat_f:.3f}:brightness={bright:.4f}"
        target, sigma = r_sharp * a.sharp_target, 0.0
        if face_box:  # soften until the face's skin texture matches the character reference (not whole-frame sharpness)
            # Wan crispens skin over a clip, so solve the blur separately for the clip's start and end and ramp
            # between them; one blur per clip leaves a texture drop at every join.
            ends = {}
            for name, fracs in (("start", (0.02, 0.08)), ("end", (0.92, 0.98))):
                tex0 = face_tex(c, dur, base, fracs)
                s_ = 0.0
                if tex0 > a.face_target * 1.03:
                    lo, hi = 0.0, 3.0
                    for _ in range(6):
                        mid = (lo + hi) / 2
                        lo, hi = (mid, hi) if face_tex(c, dur, f"{base},gblur=sigma={mid:.3f}", fracs) > a.face_target                             else (lo, mid)
                    s_ = round(hi, 3)
                ends[name] = s_
                x[f"face_texture_{name}_before"] = round(tex0, 2)
            x["blur_sigma_start"], x["blur_sigma_end"] = ends["start"], ends["end"]
            sigma = round((ends["start"] + ends["end"]) / 2, 3)
        elif metrics(c, dur, base)[1] > target:
            lo, hi = 0.0, 4.0
            for _ in range(6):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if metrics(c, dur, f"{base},gblur=sigma={mid:.3f}")[1] > target else (lo, mid)
            sigma = round(hi, 3)
        bg, peak = audio_levels(c)
        x.update({"saturation_factor": round(sat_f, 3), "brightness_offset": round(bright, 4), "blur_sigma": sigma,
                  "before_vs_clip1": {"sat": round(s0 / r_sat, 3), "sharp": round(k0 / r_sharp, 3),
                                      "luma": round(l0 / r_luma, 3)},
                  "audio_background_db": None if bg is None else round(bg, 1),
                  "audio_peak_db": None if peak is None else round(peak, 1), "ramp_to": 0.0})
        print(f"{x['clip']}: sat {s0 / r_sat:.2f}x sharp {k0 / r_sharp:.2f}x luma {l0 / r_luma:.2f}x "
              f"-> sat x{x['saturation_factor']} blur {x.get('blur_sigma_start', sigma)}"
              f"{'->' + str(x['blur_sigma_end']) if 'blur_sigma_end' in x else ''}", flush=True)

    # brightness ramps into each join, solved on the real graded frames
    for i, x in enumerate(plan[:-1]):
        nxt = plan[i + 1]
        last = lambda b: float(grab(Path(x["path"]), grade_vf(x, b, "end"), index=x["frames_kept"] - 1).mean())  # noqa: E731
        goal = float(grab(Path(nxt["path"]), grade_vf(nxt, None, "start"), index=0).mean())
        b0 = x["brightness_offset"]
        y0 = last(b0)
        x["join_step_pct"] = round((goal / y0 - 1) * 100, 1)
        if abs(goal / y0 - 1) * 100 <= a.ramp_threshold:
            continue
        b1 = b0 + (goal - y0) / 255.0 / 1.25  # first guess, then secant steps
        y1 = last(b1)
        for _ in range(3):
            if abs(y1 - y0) < 1e-6 or abs(goal / y1 - 1) * 100 < 0.3:
                break
            b0, y0, b1 = b1, y1, b1 + (goal - y1) * (b1 - b0) / (y1 - y0)
            y1 = last(b1)
        x["ramp_to"] = round(float(b1 - x["brightness_offset"]), 4)
        x["join_step_after_pct"] = round((goal / y1 - 1) * 100, 1)
        print(f"join {x['clip']} -> {nxt['clip']}: step {x['join_step_pct']:+.1f}% -> {x['join_step_after_pct']:+.1f}%")

    have = [x for x in plan if x["audio_background_db"] is not None]
    target_db = float(np.median([x["audio_background_db"] for x in have])) if have else 0.0
    ambient = next((x for x in plan if x["clip"] == a.ambient_from), have[0] if have else None)
    for x in plan:
        src = x if x["audio_background_db"] is not None else ambient
        x["audio_from"] = src["clip"] if src else None
        x["gain_db"] = round(min(target_db - src["audio_background_db"], -3 - src["audio_peak_db"]), 1) if src else 0

    out = Path(a.out)
    total = sum(x["frames_kept"] / x["fps"] for x in plan)
    Path(str(out) + ".plan.json").write_text(json.dumps({"total_seconds": round(total, 3),
                                                         "target_background_db": round(target_db, 1),
                                                         "clips": plan}, indent=2), encoding="utf-8")
    if a.plan_only:
        print("plan written; --plan-only, not encoding")
        return

    names = [x["clip"] for x in plan]
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-stats", "-y"]
    for x in plan:
        cmd += ["-i", x["path"]]
    parts, labels = [], []
    for i, x in enumerate(plan):
        dur = x["frames_kept"] / x["fps"]
        b = x["brightness_offset"]
        if x["ramp_to"]:
            st = max(0.0, dur - a.ramp_seconds)
            eq = (f"eq=saturation={x['saturation_factor']}:brightness='{b}+{x['ramp_to']}*"
                  f"max(0\\,(t-{st:.4f})/{a.ramp_seconds})':eval=frame")
        else:
            eq = f"eq=saturation={x['saturation_factor']}:brightness={b}"
        vf = f"[{i}:v:0]trim=start_frame=0:end_frame={x['frames_kept']},setpts=PTS-STARTPTS,{eq}"
        ss, se = x.get("blur_sigma_start"), x.get("blur_sigma_end")
        if ss is not None and abs(ss - se) > 0.02:  # blur ramps from start to end of the clip
            g = lambda s: f"gblur=sigma={s}" if s else "null"  # noqa: E731
            vf += (f",format=yuv420p,split[p{i}][q{i}];[p{i}]{g(ss)}[r{i}];[q{i}]{g(se)}[u{i}];"
                   f"[r{i}][u{i}]blend=all_expr='A*(1-min(1,T/{dur:.4f}))+B*min(1,T/{dur:.4f})'")
        elif x["blur_sigma"]:
            vf += f",gblur=sigma={x['blur_sigma']}"
        parts.append(vf + f",format=yuv420p[v{i}]")
        if x["audio_from"]:
            ai = names.index(x["audio_from"])
            parts.append(f"[{ai}:a:0]atrim=0:{dur:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
                         f"aformat=channel_layouts=stereo,volume={x['gain_db']}dB,afade=t=in:d=0.03,"
                         f"afade=t=out:st={dur - 0.03:.4f}:d=0.03[a{i}]")
        else:
            parts.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.4f}[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    parts.append("".join(labels) + f"concat=n={len(plan)}:v=1:a=1[v][a]")
    cmd += ["-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", str(a.crf),
            "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(out)]
    print(f"encoding {total:.2f} s -> {out}")
    subprocess.run(cmd, check=True)
    print("saved", out)


if __name__ == "__main__":
    main()
