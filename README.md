# BOOKEND: Bounding Open-ended Output with Keyframe Endpoints for Non-compounding Drift

*Long-horizon video generation with reference-anchored keyframes*

*Muhammad Talha Khan, Anil Mathur*
Behavioral Research Lab, Hofstra University

Project page with videos: **https://talha-0.github.io/BOOKEND/**

Paper: [BOOKEND: Bounding Open-ended Output with Keyframe Endpoints for Non-compounding Drift](#) *(link to be added)*

## Overview

Current video generators produce 15–30 seconds at a time. A long single take is usually made by chaining clips, feeding each clip's last frame into the next. The errors then compound:

- the person slowly turns into someone else
- sharpness and saturation creep upward
- small props vanish or duplicate

BOOKEND bounds that drift by anchoring **both ends of every clip**:

- **Start frame:** the previous clip's raw last frame, corrected region by region against the opening frame.
- **End frame:** rebuilt from a fixed set of references: one empty scene plate, one reference per character, and one sheet per prop or garment.

Each clip can still wander inside its 15 seconds, but it has to land on a frame drawn from the same references. Drift therefore stops building up from clip to clip.

We apply BOOKEND to a clinical case study: eleven 6-minute, locked-camera videos of ICU patients, with and without delirium, made for a behavioural research study. From the fourth video on, each is chained from twenty-four 15 s clips (Wan 3.0); all are interpolated to 120 fps.

**Results** (the 6-minute calm-control video, V4, compared with the same project's first video, made by naive chaining):

- Naive chaining reached **3.76× sharpness** and **1.40× saturation** of the first clip within 4–5 minutes.
- With BOOKEND, room brightness at every clip start stays within **1.00–1.03×** and saturation within **1.04–1.06×** of the opening frame over the full 6 minutes. Inside a clip, saturation peaks around 1.16× and resets at the next clip, with no build-up.
- End frames are measured before use. Every raw candidate came out **6–19% more saturated** than the opening frame. After correction they sit at 1.00–1.02× brightness, 0.93–1.03× saturation and 0.95–1.05× room sharpness.
- Identity holds across all 24 clips, and the five worn props (oximeter, wristband, IV line, cannula, ECG pads) stay in place on the same hand. The ECG lead clips and the wristband print change slightly.

<p align="center">
  <img src="assets/v1_vs_v4.jpg" alt="Naive chaining (V1) against BOOKEND (V4) at 0:00, 1:30, 3:00 and 4:40" width="100%">
</p>

*Naive chaining against BOOKEND at the same four times. Top: the project's first video (V1, first pass). By 3:00 the patient is a different man, the picture is over-sharpened and warmer, the camera has moved closer and the monitor readings have changed. Bottom: V4, made with BOOKEND. Each video shows the full frame and a zoom on the face; frames are raw generator output, only resized. The two videos show different characters and behaviours, so this illustrates the drift; it is not a controlled comparison.*

<p align="center">
  <img src="assets/v1_vs_v4_details.jpg" alt="Gown, hand with props, and monitor in V1 and V4 at the same four times" width="100%">
</p>

*The same frames, cropped to the gown, the hand with its props, and the monitor. Naive chaining: the gown's fabric turns hard and ridged, the tape, IV dressing and wristband change shape and position, the hand has left the picture by 4:40, and the monitor's colours and readings change. BOOKEND: the gown keeps its cut, buttons and electrode pads, and the oximeter, IV line and wristband stay on the same hand. Two things still change in V4: the gown's printed pattern becomes bolder, and the monitor's digits do not stay at their starting values.*

**Update: four further videos (V5–V8).** After V4 the correction was changed in three ways (the room reset tests structure instead of detail, soft surfaces are reduced toward the opening frame, fixed readouts are copied from it), a plain garment was used, and every end-frame candidate was reviewed by eye against a checklist. Four more six-minute videos (delirium or calm, man or woman, aged 40–50) were then made in one pass. Numbers are in [`analysis/data/V5`–`V8`](analysis/data) and [`analysis/build/build_e.json`](analysis/build/build_e.json).

| | V4 | V5 | V6 | V7 | V8 |
| --- | --- | --- | --- | --- | --- |
| Sharpness, highest clip (relative to the first clip) | 1.37× | 1.25× | 1.12× | 1.22× | 1.18× |
| Saturation, highest clip | 1.10× | 1.12× | 1.12× | 1.10× | 1.09× |
| Last frame against its end frame (SSIM), lowest clip | 0.874 | 0.921 | 0.919 | 0.918 | 0.914 |
| Static-area sharpness of the raw last frame at 6:00 (relative to the opening frame) | 3.46× | 1.12× | 1.17× | 1.17× | 1.16× |

This is not a controlled comparison: several things changed at once, and each video was made once. Saturation did not improve. The room reset was incomplete at 11 of the 96 clip boundaries (1.13–1.54× after correction instead of about 1.0×) and recovered at the next ones; the cause is not established. The monitor's digits are reset only at clip boundaries and still change inside clips.

**Update: three further videos (V9–V11).** In these, each clip starts on the reviewed end frame of the clip before it, so no generated frame is given back to the generator. Three more six-minute videos were made (patients with dark skin: two aged 60–70, one aged 40–50). Numbers are in [`analysis/data/V9`–`V11`](analysis/data) and [`analysis/build/build_f.json`](analysis/build/build_f.json).

| | V9 | V10 | V11 |
| --- | --- | --- | --- |
| Sharpness, range over the 24 clips (relative to the first clip) | 0.88–1.03× | 0.88–1.05× | 0.89–1.09× |
| Saturation, highest clip | 1.06× | 1.05× | 1.08× |
| Last frame against its end frame (SSIM), lowest clip | 0.959 | 0.960 | 0.954 |
| Face step at a join (grey levels of 255), median / highest | 5.4 / 6.6 | 5.9 / 7.4 | 4.5 / 9.1 |

Again not a controlled comparison. This build trades carried-over drift for a small step at every join. A new fault appeared: 3 of the 48 clips of V9 and V10 held their start pose and jumped to the end picture in the last two frames; `jump_check.py` finds this, and writing the clip prompt from the chosen end frame avoided it in all 24 clips of V11. The skill also gained `register_frame.py` (alignment check for end frames), `room_sound.py` (one room sound for the whole video), `grade_120fps.py` and `splice_120fps.py`.

**Limitations** (measured on the same video, see [`data/v4_sample/qc/`](data/v4_sample/qc)):

- The gown's fine pattern drifts from faint grey to bolder purple from about 1:15, reaching 1.6–2× contrast, although every end frame keeps the original pattern.
- Bedding and bed-rail edges outside the static area sharpen 2–3× by 6:00 (in V4; the updated correction above addresses this).

## Pipeline

<p align="center">
  <img src="assets/bookend.svg" alt="BOOKEND pipeline" width="100%">
</p>

| Step | Decides | Saved as |
| --- | --- | --- |
| 0 Brief | purpose, videos and how they differ, length, generator | `project.md`, folder tree |
| 1 Style | the look pasted into every image and clip prompt | style card |
| 2 Scene | empty scene plate: setting, camera, light, fixed objects | `00_shared/scene/scene.png` |
| 3 Props | prop sheets: angles, materials, internals | `00_shared/props/<prop>/` |
| 4 Characters | Soul Cinema face added into the scene plate; gown sheet; turnaround | `00_shared/characters/<name>/` |
| 5 Behaviour | arc, one action and a distinct ending pose per clip, speech | `<video>/01_plan/clip_plan.csv` |
| 6 Clips | corrected start frame, measured end frame, clip prompt, generation | `02_frames`, `03_prompts`, `04_raw` |
| 7 QC | identity, props, camera, sharpness and saturation per clip | `06_qc` |
| 8 Post | join, optional smoothing, RIFE 4× to 120 fps | `05_post`, `07_final` |
| 9 Variants | the next matched video, reusing everything shared | `V<n>_…` |

## Repository layout

```
skills/bookend/  the skill: this folder is what an agent loads
  SKILL.md                        the instructions the agent follows, step by step
  references/                     question menus, prompt templates, behaviour library, QC checklist, troubleshooting
  scripts/                        Python and PowerShell tools
  assets/project-template.md      project card template
  LICENSE.txt
.claude-plugin/marketplace.json   lets Claude Code install the skill as a plugin
dist/bookend.zip the skill packed for upload
data/v4_sample/                   inputs, prompts, frames, measurements and a 30 s excerpt of V4
analysis/                         per-clip measurements and the script that recomputes the results
docs/CODE.md                      guide to every code file, with example output
assets/                           figures
```

## Install the skill

The skill is the folder [`skills/bookend`](skills/bookend). Pick one way to install it.

**Claude Code, as a plugin** (run inside Claude Code):

```
/plugin marketplace add talha-0/BOOKEND
/plugin install bookend@bookend
```

**Claude Code, by copying the folder:**

```bash
git clone https://github.com/talha-0/BOOKEND.git
cp -r BOOKEND/skills/bookend ~/.claude/skills/
```

**Claude apps (claude.ai or desktop), by upload:** download [`dist/bookend.zip`](dist/bookend.zip) and add it as a custom skill in the app's skill settings.

**Any other agent that reads skills:** point it at `skills/bookend/`; `SKILL.md` is the entry file.

Then ask for a long video of one character in one place. The skill walks you through steps 0–9 with menus.

### What the skill's tools need

```bash
pip install -r requirements.txt
```

- **ffmpeg:** on `PATH`, in `$FFMPEG`, or from a Flowframes install.
- **Higgsfield CLI:** logged in, for Soul Cinema, Nano Banana Pro and Wan 3.0. Check with `higgsfield account status`.
- **rife-ncnn-vulkan (optional):** for 120 fps. Flowframes bundles it.

## Data

See [`data/README.md`](data/README.md).

| Path | Description | Size |
| --- | --- | --- |
| `data/v4_sample/scene/` | empty ICU scene plate and its prompt | 5.5 MB |
| `data/v4_sample/character/` | Soul Cinema face crop, character reference, gown sheet, turnaround, prompts | 17 MB |
| `data/v4_sample/props/` | oximeter prop sheet and prompt | 4 MB |
| `data/v4_sample/plan/` | 24-clip plan and end-frame picks | 25 KB |
| `data/v4_sample/prompts/` | all 24 end-frame prompts and 24 clip prompts, plus the script that writes them | 240 KB |
| `data/v4_sample/frames/` | opening frame, five corrected end frames, both correction logs | 17 MB |
| `data/v4_sample/qc/` | end-frame measurements before and after correction, face and drift sheets | 1.9 MB |
| `data/v4_sample/video/` | first 30 s of V4 at 120 fps | 14 MB |
| `data/v4_sample/build/` | the scripts that made V4 (end frames, chaining, assembly) | 28 KB |

**Full videos:** the [v1.0 release](https://github.com/talha-0/BOOKEND/releases/tag/v1.0) holds, at 120 fps, the full 6-minute V4 video made with BOOKEND and the V1 video, made before the method. In the V1 file, the first 1:45 is the original naive chain and the rest was regenerated from raw frames; the 3.76× figure above was measured on the original first-pass clips, which are not in the release.

All people in the videos are synthetic, generated from text prompts; no patient data is involved.

## Code guide and evidence

[`docs/CODE.md`](docs/CODE.md) describes every code file: what it does, which part of the method it implements, what is automatic and what a person decides, and an example of its real output.

[`analysis/`](analysis) holds the per-clip measurements of every video series and the script that recomputes the summary numbers and drift charts from them:

```bash
python analysis/build/make_figures.py
```

## Quick start

```bash
S=skills/bookend/scripts

# 0. Project folders for matched videos, with clip slots
python $S/new_project.py --root "My Project" --videos V1_delirium V2_control --prefix wan --length 360 --clip 15

# 6. Generate candidates through the Higgsfield CLI (one run folder per generation, prompt and inputs saved)
python $S/hf_batch.py nano_banana_pro --prompt-file end_15s_prompt.txt \
    --image start_0s.png --image ref.png --image gown_sheet.png --param aspect_ratio=16:9 --param resolution=2k \
    --count 3 --out end/_takes/end_15s --tag end_15s --sheet
python $S/hf_batch.py wan3_0 --prompt-file wan0-15s_en.txt --start-image start_0s.png --end-image end_15s.png \
    --param duration=15 --param resolution=1080p --param aspect_ratio=16:9 --param generate_audio=true \
    --count 1 --out 04_raw/_runs/wan0-15s --tag wan0-15s

# 6. Start frame for the next clip: raw last frame, corrected per region against the opening frame
python $S/extract_frame.py wan0-15s.mp4 -o start_15s_raw.png
python $S/anchor_frame.py --make-mask static_mask.png --opening start_0s.png wan*.mp4
python $S/anchor_frame.py start_15s_raw.png start_15s.png --opening start_0s.png --mask static_mask.png \
    --face 745,55,410,500 --face-ref ref.png --garment-patch 790,610,360,100 --torso 330,470,1250,570 --garment-ref ref.png

# 6. Measure an end-frame candidate before use (nothing is changed)
python $S/anchor_frame.py end_15s_1.png x.png --opening start_0s.png --mask static_mask.png \
    --face 745,55,410,500 --face-ref ref.png --garment-patch 790,610,360,100 --torso 330,470,1250,570 --garment-ref ref.png --measure

# 7. Drift report across clips
python $S/analyze_clips.py --reference start_0s.png 04_raw/*.mp4

# 8. Join and interpolate to 120 fps
python $S/assemble.py 04_raw/wan*.mp4 -o full_video.mp4 --plan-only   # shows the planned joins and fixes first
python $S/rife_interpolate.py full_video.mp4 full_video_120fps.mp4 --factor 4 --model rife-v3.1
```

Each script prints its full options with `--help`. [`data/v4_sample/build/`](data/v4_sample/build) holds the exact scripts that chained V4 end to end.

## License

MIT. See [LICENSE](LICENSE).

## AI use disclosure

All code and documentation written with the help of Claude Code. All images and videos were generated with the models listed in [`data/README.md`](data/README.md): Soul Cinema, Nano Banana Pro and Wan 3.0 through Higgsfield, and RIFE 3.1 for frame interpolation.
