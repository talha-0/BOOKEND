# Project setup

Contents: 1. Folder tree · 2. Naming · 3. Folder rules · 4. new_project.py · 5. Windows tools · 6. Higgsfield (CLI and web) · 7. Models and costs · 8. hf_batch.py

## 1. Folder tree

One folder per video, everything shared stored once:

```
<Project>/
├── README.md                  how the tree works (written by new_project.py)
├── _tools/                    copies of the scripts; work for every video
├── 00_shared/                 same for every video, never regenerated mid-project
│   ├── project.md             the project card: every decision from the menus
│   ├── scene/                 scene.png = THE empty scene plate (+ _candidates/)
│   ├── characters/<name>/     ref.png = THE reference, face.png, turnaround.png, _candidates/
│   ├── props/<prop>/          sheet.png + prompt.txt + the V1 crop it was made from
│   ├── prompts/               library.md = every prompt used, with model, inputs and pick
│   └── audio/                 one ambient sound bed
└── V1_<name>/  (V2_…, V3_… identical)
    ├── 01_plan/clip_plan.csv  one row per clip: action, end pose, speech, status
    ├── 02_frames/start/       start_45s.png, only ever from 04_raw (+ _takes/)
    ├── 02_frames/end/         end_75s.png, Nano Banana
    ├── 03_prompts/            wan45-75s.json
    ├── 04_raw/                wan45-75s.mp4, the generator download, never edited (+ _takes/)
    ├── 05_post/120fps/        interpolated, never fed back (+ _takes/)
    ├── 05_post/graded/        colour-fixed + grades.json (+ _takes/)
    ├── 06_qc/                 analyze_clips reports, contact sheets
    ├── 07_final/              full_video_0-375s_<source>.mp4 (+ _takes/)
    └── 08_results/            study data, if any
```

Name video folders by what differs, e.g. `V1_delirium_man`, `V2_delirium_woman`, `V3_nondelirium_man`, `V4_nondelirium_woman`.

## 2. Naming

| File | Name | Folder |
| --- | --- | --- |
| raw clip | `wan45-75s.mp4` (prefix = generator) | `04_raw` |
| older/rejected take | `wan45-75s_t1.mp4` | `04_raw/_takes` |
| start frame | `start_45s.png` | `02_frames/start` |
| end frame | `end_75s.png` | `02_frames/end` |
| clip prompt | `wan45-75s.json` | `03_prompts` |
| interpolated | `wan45-75s-4x-RIFE-RIFE3.1-120fps.mp4` | `05_post/120fps` |
| joined video | `full_video_0-375s_120fps.mp4` | `07_final` |

The scripts sort clips by the seconds in their names, so keep `<start>-<end>s` in every clip file name.

## 3. Folder rules

1. **Start frames come only from `04_raw`.** Processed frames fed back make sharpness and saturation creep. The Windows extract tool refuses anything else.
2. **One approved take per slot.** Older or rejected takes go into that folder's `_takes/` with `_t1`, `_t2`… added, so a join never picks up a duplicate.
3. **`00_shared` is locked** once the second video starts.
4. **Keep candidates.** Each `_candidates/` folder keeps what wasn't chosen, so a choice can be revisited without paying again.
5. **One run folder per generation,** holding the prompt, copies of the exact input images in the order given, the outputs, the job log and a run file with the re-run command (§ 8). Anyone can reproduce or explain any image or clip from its folder alone.

## 4. new_project.py

In Step 0 (no slots yet), create the folders:

```
python scripts/new_project.py --root "<project dir>" --videos V1_delirium_man V2_delirium_woman V3_nondelirium_man V4_nondelirium_woman --prefix wan
```

In Step 5, once the clip plan is approved, run it again with the slots to write each video's `clip_plan.csv`:

```
python scripts/new_project.py --root "<project dir>" --videos V1_delirium_man V2_delirium_woman V3_nondelirium_man V4_nondelirium_woman --prefix wan --slots 1-30,30-45,45-75,75-105,105-135,135-165,165-195,195-225,225-255,255-285,285-315,315-345,345-375
```

or `--length 480 --clip 30` for even slots. `--prefix` names the clips after the generator: `wan` (default), `sd` for Seedance, `kling` for Kling. The script creates the tree, copies the scripts and Windows tools into `_tools/`, writes `00_shared/project.md` from the template, `README.md`, and the clip plans. It never overwrites an existing file, so it is safe to re-run, and adds a video when given a new name. A video added later needs its row added to `project.md` by hand.

## 5. Windows tools (`_tools/`)

- **Extract Last Frame.bat:** drag raw clips from any video's `04_raw` onto it. It saves `start_<end>s.png` into that video's `02_frames/start` and refuses clips from other folders.
- **Join Clips.bat:** drag a folder (e.g. `V2_…\05_post\120fps`) or clips onto it. It joins them in time order into that video's `07_final` as `full_video_0-<end>s_<folder>.mp4`, a lossless join that falls back to re-encoding.

Both find ffmpeg on PATH or in a Flowframes install. Batch files must be saved with CRLF line endings, or `goto` and `call` fail.

## 6. Higgsfield (CLI and web)

**CLI first run:**
1. `higgsfield account status`. If not logged in, the user runs `higgsfield auth login` (opens a browser).
2. If any command says "No workspace selected": `higgsfield workspace list`, then `higgsfield workspace set <id>`. This is needed once, even with only one workspace.
3. `higgsfield model get <model>` shows the options. `higgsfield generate cost <model> --prompt x --duration 30 --resolution 1080p` shows the price.

**Generating a clip (CLI):**

```
higgsfield generate create wan3_0 --prompt "<clip prompt EN>" --start-image <start.png> --end-image <end.png> --duration 30 --resolution 1080p --aspect_ratio 16:9 --generate_audio false --wait
```

Use `--generate_audio true` only for clips with speech. Local paths upload automatically.

**Web app (user generates):** Create Video, then the **Frames** tab (not References), Wan 3.0, duration 30 s, 1080p. Start frame and end frame in their slots. Audio off unless the clip has speech. Save the download straight into `04_raw` with the slot name.

## 7. Models and costs (checked 2026-11; recheck with `generate cost`)

| Use | Model id | Frames | Length | Frame rate | Cost |
| --- | --- | --- | --- | --- | --- |
| Clips (recommended) | `wan3_0` | start + end | 2–30 s | 30 fps | ~105 credits / 30 s at 1080p (3.5 credits/s) |
| Clips | `seedance_2_0` | start + end | up to 15 s | 24 fps | ~180 credits / 15 s at 1080p (12 credits/s, about 3.4× Wan) |
| Clips | `kling_o3_flf` | start + end | — | check | check |
| Avoid for chaining | `seedance_2_5` | frames only in omni_reference mode (a reference slot) | up to 15 s | 24 fps | ~240 credits / 15 s at 1080p |
| Avoid for chaining | `wan2_6` | no end-frame slot | — | — | — |
| Character faces | `soul_cinematic` | one optional reference | still | — | ~0.12 credits |
| Scene, props, end frames, fixes | `nano_banana_pro` | up to 14 images | still | — | ~2 credits |

Seedance outputs 24 fps while Wan outputs 30 fps: never mix the two in one video (the joins stutter and every clip must be retimed), and for a 120 fps final, 24 fps needs 5× interpolation instead of 4×. A video made with Seedance also needs twice as many clips (15 s each), so twice the end frames, joins and drift risk.

Budget: (clips per video × cost per clip × videos) × 1.3 for re-rolls, plus about 2 credits per end frame. A 13-clip, 6¼-minute video on Wan 3.0 is about 1,313 credits before re-rolls.

## 8. hf_batch.py

Runs the same job N times in parallel, downloads the results and makes a contact sheet:

```
python scripts/hf_batch.py <model> --prompt-file prompt.txt [--image a.png --image b.png] [--start-image s.png --end-image e.png] [--param key=value …] --count 4 --out <dir> --tag <name> [--sheet]
```

The `--out` folder becomes a self-contained **run folder**:

| File | What |
| --- | --- |
| `<tag>_prompt.txt` | the exact prompt |
| `input1_<name>`, `input2_<name>`, `input-start_<name>`, `input-end_<name>` | copies of the exact input images, numbered in the order given; generic names (`sheet.png`) get their folder name (`input2_oximeter_sheet.png`) |
| `<tag>_1.png …` or `.mp4` | the outputs |
| `<tag>_jobs.json` | job ids, download links, settings, inputs |
| `<tag>_run.md` | model, settings, inputs in order, and the command that reproduces the run from inside the folder |
| `<tag>_sheet.jpg` | contact sheet, with `--sheet` |

Give every run its own folder. The prompt is passed on stdin, so quotes and `%` in prompts are safe. Image order matters for Nano Banana: the first image is "the first image" in the prompt.

**On Windows use `hf_batch.ps1`** (same behaviour). The Microsoft Store Python redirects `AppData\Roaming`, so neither it nor anything it launches can see the npm-installed CLI; `hf_batch.py` says so when this happens.

```
.\hf_batch.ps1 -Model nano_banana_pro -PromptFile add_person.txt -Image scene.png,face.png -Param aspect_ratio=16:9,resolution=2k -Count 4 -Out cand -Tag place -Sheet
```

Windows PowerShell 5.1 breaks double quotes inside arguments passed to native programs, which is why both scripts send the prompt on stdin (as UTF-8) instead of `--prompt "…"`.
