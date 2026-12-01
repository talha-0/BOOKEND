# Data: V4 sample

A small, complete slice of one case-study video, **V4**: a calm ICU patient (the control condition), a woman in her early 60s, one locked camera, 6 minutes made from twenty-four 15 s Wan 3.0 clips. Everything that went into the video is here, except the clips themselves and most of the frames. The person is synthetic, generated from a text prompt.

## Models and settings

| Use | Model (Higgsfield job type) | Settings |
| --- | --- | --- |
| Face | `soul_cinematic` | 16:9, 2k, text only |
| Character into scene, gown sheet, prop sheet, turnaround, end frames | `nano_banana_pro` | 16:9 (turnaround 4:3), 2k |
| Clips | `wan3_0` | 15 s, 1080p, 16:9, sound on, start frame + end frame |
| 120 fps | RIFE 3.1 (rife-ncnn-vulkan) | 4×, two 2× passes, CRF 20 |

Nano Banana's 16:9 2k output is 2752×1536. Every image used as a start or end frame is centre-cropped and scaled to exactly 1920×1080.

## Files

| Folder | Contents |
| --- | --- |
| `scene/` | `icu_scene.png`: the empty scene plate every character is added into; `prompt.txt` |
| `character/` | `soul_prompt.txt` and the chosen face crop (`woman_v4_face_soul1.png`, crop in `face_crop_command.txt`); `add_to_scene_prompt.txt` and the result, `woman_v4_ref.png` (the character reference); `gown_sheet.png` + prompt; `turnaround.png` + prompt |
| `props/` | `oximeter_sheet.png` + prompt (angles, materials, internals) |
| `plan/` | `clip_plan.csv`: 24 slots with the action, ending pose and speech per clip; `end_frame_picks.txt`: which of 3 candidates became each end frame |
| `prompts/` | `end_<e>s_prompt.txt` (24 end-frame prompts), `wan<s>-<e>s_en.txt` (24 clip prompts) and `make_prompts.py`, which writes all of them from one pose table |
| `frames/start/` | `start_0s.png` (opening frame = reference cropped to 16:9) and `correction_log.txt`: for every clip, what the start-frame correction measured and changed |
| `frames/end/` | five of the 24 end frames as given to Wan (15, 90, 180, 270, 360 s) and `correction_log.txt` |
| `qc/` | `measurements.csv` (all 72 end-frame candidates measured against the opening frame), `final.csv` (the 24 picks before and after correction), `face_sheet_mid.jpg` (face at the middle of every clip), `mid_sheet.jpg` (full frame at the middle of every clip), `gown_crops.jpg` and `drift_crops.jpg` (the limitations described in the main README) |
| `video/` | `v4_first_30s_120fps.mp4`: the first 30 s of the final video at 120 fps |
| `build/` | the scripts that made V4: `make_ends.ps1` (end-frame candidates), `measure_ends.py`, `finish_ends.py` (end-frame correction), `chain.ps1` (generate, extract, correct, next clip), `sheet.py`, `assemble_raw.py` |

## Measures used

All are ratios to the opening frame (1.00 = identical), measured on the static area (the pixels that never move in any clip):

| Measure | What it is | Limit used for end frames |
| --- | --- | --- |
| brightness | mean luma | 0.97–1.03 |
| sharpness | variance of the Laplacian | 0.80–1.25 |
| saturation | mean chroma | 0.92–1.08 |
| face detail | fine skin-and-hair detail in the face box, against the character reference | 0.80–1.25 |
| gown colour | distance from the reference gown colour (Cb, Cr) | ≤ 2.0 |
| gown pattern | pattern strength in a clean gown patch, against the reference | 0.70–1.40 |

## Not included

- The full V4 video and the naive-chaining baseline (V1), both at 120 fps: see the [v1.0 release](https://github.com/talha-0/BOOKEND/releases/tag/v1.0).
- The 24 raw clips and the other case-study videos (V2, V3).
- Rejected candidates, kept in the project's run folders.
