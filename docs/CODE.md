# Code guide

Every code file in this repository: what it does, what goes in and comes out, which part of the method it implements, and an example of its real output. Commands are run from the repository root. All example output below was produced from the files in this repository.

Shorthand: `S/` = `skills/bookend/scripts/`, `D/` = `data/v4_sample/`.

## Contents

1. [What is automatic and what a person decides](#1-what-is-automatic-and-what-a-person-decides)
2. [Skill tools](#2-skill-tools-s)
3. [Scripts that built V4](#3-scripts-that-built-v4-dbuild-and-dprompts)
4. [Analysis: the numbers and charts](#4-analysis-the-numbers-and-charts-analysis)
5. [Evidence files](#5-evidence-files)
6. [What is not in the repository](#6-what-is-not-in-the-repository)

## 1. What is automatic and what a person decides

| Step | Done by | Notes |
| --- | --- | --- |
| Folders, clip plan | `S/new_project.py` | automatic |
| Every generation, with prompt, inputs, outputs and re-run command saved | `S/hf_batch.py` | automatic |
| Choosing a face, a scene plate, an end-frame candidate | a person | the tools show candidates side by side and measure them |
| Three boxes per character: face and neck, a clean patch of fabric, the torso | a person, once | fixed for the whole video because the camera does not move |
| Static area, measuring, matching end frames, correcting start frames | `S/anchor_frame.py` | automatic; no frame is edited by hand |
| The clip loop: generate, extract last frame, rebuild mask, correct, next clip | `D/build/chain.ps1` | automatic; ran all 24 clips of V4 in sequence |
| Per-clip statistics and flags | `S/analyze_clips.py` | automatic |
| Whether a face still matches | a person | from the contact sheet; no identity metric is used |

## 2. Skill tools (`S/`)

Each script starts with a description and prints its options with `--help`. They need Python 3 with `numpy` and `pillow`, and ffmpeg (found from `--ffmpeg`, `$FFMPEG`, `PATH` or a Flowframes install).

### `anchor_frame.py`: static area, measuring and region correction

The main frame tool. Three uses:

**a. Build the static area** (the pixels that never move). Each clip is sampled every 3 s at 480×270, blurred, scaled to the opening frame's median brightness and compared with the opening frame; a pixel is static if it never differs by 16 grey levels or more. The result is shrunk slightly.

```bash
python S/anchor_frame.py --make-mask static_mask.png --opening start_0s.png clip1.mp4 clip2.mp4
```

Output on the first two V4 clips: `static mask from 10 frames: 75% of the frame never moves`. Over all 24 clips it narrows to about a third of the frame (`D/qc/static_mask.png`).

**b. Measure a frame** against the opening frame and the references. Nothing is changed.

```bash
python S/anchor_frame.py D/frames/end/end_180s.png x.png --opening D/frames/start/start_0s.png \
    --mask D/qc/static_mask.png --face 745,55,410,500 --face-ref D/character/woman_v4_ref.png \
    --garment-patch 790,610,360,100 --torso 330,470,1250,570 --garment-ref D/character/woman_v4_ref.png --measure
```

Real output:

```
room: brightness 0.999x of opening, sharpness 1.06x | face: skin detail 1.00x of reference | garment: colour 0.2 away from reference (Cb +2.4 vs +2.6, Cr +4.8 vs +4.8), pattern 0.96x
```

**c. Correct a frame** (the same command without `--measure`, writing the second path). Four operations, in order:

1. Colour: one gain per channel so the static area matches the opening frame (each gain limited to 0.85–1.15).
2. Room: the static area is taken from the opening frame; pixels that still differ (a hand or head that moved in) are kept.
3. Face: detail finer than 3 pixels inside the face box is scaled down until the face-detail measure is within 5% of the reference. Never scaled up.
4. Garment: the fabric is found inside the torso box by colour; its two colour channels are shifted to the reference's; its pattern is scaled by `clip(sqrt(reference energy / energy), 0.5, --pattern-max)`. `--pattern-max 1.0` (end frames) only softens; the default 1.6 (start frames) can also restore a faded pattern.

Evidence: `D/frames/start/correction_log.txt` holds the line this printed at each of V4's 24 clip boundaries, and `D/frames/end/correction_log.txt` the same for the end frames. Example (boundary at 3:00):

```
start_180s: room: brightness 1.016x of opening, sharpness 1.95x -> restored from the opening frame (37% of the frame) | face: skin detail 1.67x of reference -> 1.05x (gain 0.72) | garment: colour 0.9 away from reference ..., pattern 0.79x -> colour 0.0 away, pattern 0.95x
```

Options added after V4, used for V5–V8:

- `--room-test structure` (now the default; `detail` is the V4 rule). The V4 rule kept any static-area pixel that differed locally from the opening frame, so bed-rail edges that had only become sharper were never reset and reached 4.6× by 6:00 (`analysis/data/room_sharpness_split_V4.txt`). The new rule compares the two pictures after a 10-pixel blur and keeps only pixels whose local average brightness differs by 8 grey levels or more: a hand that moved in is kept, a sharper edge is reset. On V4's raw last frame at 6:00 the static-area reading after correction fell from 3.4× to 1.6×.
- `--soften-rest LIMIT` reduces detail finer than 2 pixels outside the static area, the face box and the garment toward `LIMIT` times the opening frame's level. The gain is limited to 0.5–1.0, so detail is never added.
- `--restore-box x,y,w,h` (repeatable) copies a fixed region, such as a monitor's digits, from the opening frame.
- Covered patch: when the garment patch is more than 4 colour levels from the reference fabric (a hand lies over it), the garment is not measured or changed, and the report says `patch covered`.

Evidence: `analysis/data/V5`–`V8/start_correction_log.txt` hold the line printed at every clip boundary of the four later videos (static-area sharpness of the raw last frame 1.03–1.73×, never building up; 3.46× in V4 by 6:00). Example (V5, boundary at 3:00):

```
start_180s: room: brightness 1.004x of opening, sharpness 1.24x -> restored from the opening frame (29% of the frame), static-area sharpness now 1.01x | face: skin detail 1.69x of reference -> 1.05x (gain 0.69) | garment: colour 0.8 away from reference (Cb +2.1 vs +2.8, Cr +6.2 vs +6.3), pattern 9.61x -> colour 0.0 away, pattern 4.13x (garment area 18% of the frame) | restored 1 fixed box(es) from the opening frame | other surfaces: fine detail 1.55x of opening -> 1.24x (gain 0.86)
```

Known limits: in V5–V8 the room reset was incomplete at 11 of 96 boundaries (1.13–1.54× after correction), recovering at the next ones; the cause is not established. And the pattern measure is brightness detail in one chest patch. It did not catch the change in the colour and weight of the gown's motifs in V4 (`D/qc/gown_crops.jpg`).

### `analyze_clips.py`: per-clip statistics

For each clip, sampled at 10 frames per second and 480×270: sharpness (variance of the Laplacian of the channel-mean grey image), saturation (mean of (max − min)/max over the three channels), brightness (mean level). Each is the median over the clip's frames, reported as a ratio to the first clip. It also reports size, frame rate and dark dips, flags values beyond 2× sharpness, 1.15× saturation and ±10% brightness, and writes a face contact sheet.

```bash
python S/analyze_clips.py D/video/v4_first_30s_120fps.mp4 --segments 15 --out analysis_out
```

Real output (the first two clips of V4; the same values as the first two rows of `analysis/data/V4/analysis.csv`):

```
clip                                     size   fps  sharp    sat bright  flags
v4_first_30s_120fps 0-15s           1920x1080   120  1.00x  1.00x  1.00x
v4_first_30s_120fps 15-30s          1920x1080   120  1.08x  1.04x  1.01x
```

Evidence: `analysis/data/<series>/report.txt` and `analysis.csv` are this tool's output for all six video series and the two arms of the controlled test.

### `ssim_check.py`: did the clip begin and end on its frames?

Structural similarity (SSIM, Wang et al. 2004) between a clip's first frame and the start frame it was given, and between its last frame and the end frame it was given. With `--other` it also compares the last frame with an unrelated frame of the same scene, as a baseline. Frames are converted to luma and reduced to 960×540; the window is the standard 11×11 Gaussian (sigma 1.5).

```bash
python S/ssim_check.py wan0-15s.mp4 --start start_0s.png --end end_15s.png --other end_75s.png
```

Real output for the first clip of V4:

```
wan0-15s.mp4: first frame vs start frame 0.989 | last frame vs end frame 0.953 | last frame vs unrelated frame 0.872
```

Evidence: `analysis/data/ssim/V4.csv` and `V2_rebuild.csv` hold the values for every clip (24 and 21). In V4 the end-frame score is 0.87–0.95 and above the baseline in all 24 clips. Two images can also be compared directly: `python S/ssim_check.py a.png b.png`.

### `normalize_frame.py` and `check_end_frame.py`: face detail

`normalize_frame.py` defines the face-detail measure used throughout: energy finer than a 3-pixel Gaussian blur divided by energy between the 3- and 12-pixel blurs, inside a face crop. It can also soften the face only, and cap whole-frame sharpness. `check_end_frame.py` applies the measure to end-frame candidates against the character reference and writes a side-by-side sheet. Both are the simpler fallback to `anchor_frame.py` for scenes where no static area exists.

### `extract_frame.py`: true last frame

Decodes the end of a clip and saves the last frame (or the first with `--first`). A plain seek can return a frame two short of the end when the audio track outlasts the video.

```bash
python S/extract_frame.py D/video/v4_first_30s_120fps.mp4 -o last.png
```

### `hf_batch.py`, `hf_batch.ps1`: generation with provenance

Runs one Higgsfield job N times in parallel and downloads the results. The output folder becomes a run folder: the exact prompt, numbered copies of the input images, the outputs, the job ids, and a file with the command that reproduces the run. Needs the Higgsfield CLI, logged in.

### `new_project.py`: project tree

Creates one folder per video, a shared folder for references, a project card and each video's clip plan. Safe to re-run.

```bash
python S/new_project.py --root "My Project" --videos V1_delirium V2_control --prefix wan --length 360 --clip 15
```

Result: `V1_delirium/01_plan/clip_plan.csv` with rows `wan0-15s,0,15,15,…,todo` through `wan345-360s`.

### `contact_sheet.py`: candidates side by side

```bash
python S/contact_sheet.py D/frames/end/end_15s.png D/frames/end/end_90s.png D/frames/end/end_180s.png -o sheet.jpg
```

### `assemble.py`, `fix_clips.py`, `drop_dark_frames.py`: joining and repair

`assemble.py` joins clips frame-exactly (each clip drops its last frame) and can grade every clip to the first clip's look and ease brightness into joins. `fix_clips.py` applies per-clip grades and fixes size and frame rate. `drop_dark_frames.py` cuts a dark exposure dip. These were used on the earlier videos; V4 used a plain join (below).

### `rife_interpolate.py`: 120 fps

Interpolates a finished video 2×, 4× or 8× with rife-ncnn-vulkan, resumable. V4: 10,777 frames at 30 fps to 43,108 at 120 fps.

### `_ffmpeg.py`

Shared helper that locates ffmpeg and reads a clip's size and frame rate.

## 3. Scripts that built V4 (`D/build/` and `D/prompts/`)

These are the exact scripts that made the fourth video. Paths inside them assume the project layout created by `new_project.py`.

| File | What it did | Evidence in this repository |
| --- | --- | --- |
| `D/prompts/make_prompts.py` | wrote all 24 end-frame prompts and 24 clip prompts from one table of poses and a fixed skeleton | the 48 prompt files beside it |
| `D/build/make_ends.ps1` | three end-frame candidates per clip from the opening frame, character reference, gown sheet and oximeter sheet; cropped to 1920×1080 | `D/plan/end_frame_picks.txt` |
| `D/build/measure_ends.py` | measured all 71 candidates (uses `anchor_frame.py --measure`) | `D/qc/measurements.csv` |
| `D/build/finish_ends.py` | matched each chosen candidate to the opening frame and logged before and after | `D/qc/final.csv`, `D/frames/end/correction_log.txt`, five matched frames in `D/frames/end/` |
| `D/build/chain.ps1` | the loop: generate a clip between its start and end frame, extract the raw last frame, rebuild the static mask, correct the frame, continue | `D/frames/start/correction_log.txt` |
| `D/build/sheet.py` | candidate sheets for picking | |
| `D/build/assemble_raw.py` | plain join, no processing | `D/video/v4_first_30s_120fps.mp4` (first 30 s), full video in the v1.0 release |

## 4. Analysis: the numbers and charts (`analysis/`)

| File | What it is |
| --- | --- |
| `analysis/data/<series>/analysis.csv`, `report.txt` | per-clip statistics from `analyze_clips.py` for the six series and the two arms of the controlled test |
| `analysis/build/make_figures.py` | recomputes every summary number (maximum, late mean, gain per clip with R², plateau fit) and redraws the two drift charts from those CSV files |
| `analysis/build/stats.json` | its output |
| `analysis/build/make_extra.py` | computed the within-clip samples, start-frame and end-frame chart data and the gown measure; it needs the full set of raw clips, which are not in the repository |
| `analysis/build/extra.json` | its output |
| `analysis/data/ssim/*.csv`, `analysis/build/ssim.json` | SSIM of every clip of V4 and of the V2 rebuild against the frames it was given, from `S/ssim_check.py` via `analysis/build/make_ssim.py` (needs the raw clips) |
| `analysis/data/V5`–`V8/` | the four later videos: `analysis.csv` (per-clip statistics), `start_correction_log.txt`, `ssim_log.txt`, `end_frame_candidates.csv` (every measurement run, so second-round end times appear more than once), `end_frames_matched.csv` |
| `analysis/build/build_e.json` | summary of those four videos (ranges, medians and the per-boundary series) |
| `analysis/figures/` | the charts |

Reproduce the summary table:

```bash
python analysis/build/make_figures.py
```

Real output (first lines):

```
V1_pass1_processed_feedback 10 clips | sharp max 3.76 last-third 3.417 g/min 1.392 R2 0.993 | sat max 1.4 | bright 1.0 - 1.21 | ...
V1_naive 13 clips | sharp max 1.52 last-third 1.153 ...
V2_first_30s_clips 12 clips | sharp max 1.54 last-third 1.422 ... | plateau {'q_inf': 1.44, 'rho': 0.56, 'rmse': 0.055} | ...
```

Series names: `V1_pass1_processed_feedback` (naive chain, processed frames fed back; only clips starting before 285 s are used), `V1_naive` (the regenerated second pass; clips from 105 s on are the regenerated ones), `V2_first_30s_clips` and `V3` (both ends anchored, 30 s clips), `V2_redo` (the rebuild; its first two rows are the two kept 30 s clips) and `V4` (the full method), `V2_ab_A` (controlled test, corrected start frames) and `V2_ab_B` (untouched start frames).

Definitions: late mean = mean of the last ⌊K/3⌋ clips; gain per clip = exp of the slope of a straight line fitted to the logarithm of the series; plateau fit = least squares of q∞ − (q∞ − 1)·ρ^k with k counted from 0.

## 5. Evidence files

| Claim | File |
| --- | --- |
| Per-clip sharpness, saturation, brightness of every series | `analysis/data/*/analysis.csv` |
| All end-frame candidates of V4 as returned by the image editor | `data/v4_sample/qc/measurements.csv` (71 rows) |
| The chosen end frames before and after matching | `data/v4_sample/qc/final.csv` |
| What each clip added to the face and room, and what the correction removed | `data/v4_sample/frames/start/correction_log.txt` |
| Where the room's sharpness rise sits, and what the correction does and does not reset | `analysis/data/room_sharpness_split_V4.txt` |
| Every clip began and ended on the frames it was given | `analysis/data/ssim/V4.csv`, `V2_rebuild.csv` |
| The same face in every clip of V4 | `data/v4_sample/qc/face_sheet_mid.jpg` |
| The gown-pattern drift (a measured limitation) | `data/v4_sample/qc/gown_crops.jpg`, `drift_crops.jpg` |
| Naive chaining against BOOKEND, frames | `assets/v1_vs_v4.jpg`, `assets/v1_vs_v4_details.jpg` |
| Every prompt used for V4 | `data/v4_sample/prompts/` |

## 6. What is not in the repository

- The raw clips of the four videos and the first video's archive (file size). The full V4 video and the V1 video are in the v1.0 release.
- An identity metric. Faces are compared by eye on contact sheets.
