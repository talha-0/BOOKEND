---
name: character-video-pipeline
description: "Interactive, step-by-step pipeline for long single-take AI videos (5–10+ min) of one consistent character in one fixed setting, chained from 15–30 s clips without the face, props or picture drifting. Any setting, character or style (worked example: an ICU patient with delirium). Guides the user through menus for the brief, style, an empty scene plate (Nano Banana), props with prop sheets (multiple angles, material breakdown, internals), detailed character questions, Soul Cinema faces added into the saved scene, the behaviour arc and clip plan, then per-clip start/end frames, Wan, Seedance or Kling prompts via Higgsfield, drift checks and assembly. Sets up folders for matched variants. Use it whenever someone plans or makes a long AI video of a person in one place, wants a character, scene, character sheet or prop sheet for one, asks for the next clip, uploads a clip or frame for review, or mentions character drift, start/end frames, chaining clips, Soul Cinema, Nano Banana, Wan, Seedance or Higgsfield."
---

# Long-take character video pipeline

Make a long (5–10+ minute), single-shot, locked-camera video of one character in one setting by chaining short generated clips, so the character, props and image quality hold steady. The method was worked out on a 10-minute ICU delirium video for a research study. That project is the worked example throughout this skill. The setting, characters, props and style come from the user's answers, so it fits a hospital bed, a kitchen table, an office or a car equally well.

## Why this pipeline exists

Video generators make 15–30 seconds at a time. Chaining clips by feeding each clip's last frame into the next works for a minute or two, then fails in predictable, compounding ways:

- **Identity drift:** each clip copies the last frame slightly wrong. By about 4 minutes the person is someone else.
- **Quality creep:** sharpness rose about 11× and saturation about 44% over 4:45 when processed frames (interpolated, upscaled, graded) were fed back in.
- **Prop loss:** small objects vanish when fingers open, or duplicate onto the wrong hand.
- **Prompt beats image:** when the prompt and the start frame disagree, the model follows the prompt and reframes.

The cure is to **anchor both ends of every clip**. Each clip's start frame comes from the raw previous clip, and its end frame is rebuilt from fixed references: one scene plate, one character reference, and one sheet per prop. Every step below builds those references, then uses them.

## How to run it: interactive steps

This skill is a guided process. Walk the user through the steps in order, one at a time, and don't jump ahead to video prompts before the references exist. For each step:

1. **Ask** the step's questions as a menu (see "Asking questions"), taken from `references/intake-menus.md`. Build the options from what is already decided. For example, the props on offer depend on the setting and the character's condition.
2. **Confirm** the answers in two or three lines and record them in the project card (`00_shared/project.md`; template in `assets/project-template.md`).
3. **Produce** the step's output. Claude generates candidates when it can run Higgsfield, or otherwise writes exact prompts and settings for the user. Show the candidates side by side and help the user pick.
4. **Save** the approved result in the project folders, then show where the project stands and offer the next step.
5. **Save every prompt with its input images** (the user wants every generation reproducible):
   - **Every generation runs in its own run folder** (`--out`/`-Out` of `hf_batch`) holding:
     - `<tag>_prompt.txt`: the exact prompt
     - copies of the exact input images, numbered in the order given (`input1_…`, `input2_…`, `input-start_…`, `input-end_…`; generic names like `sheet.png` get their folder name, e.g. `input2_oximeter_sheet.png`)
     - the outputs
     - `<tag>_jobs.json`: job ids, links, settings, inputs
     - `<tag>_run.md`: the command that reproduces the run

     `hf_batch` does all of this automatically. Never reuse a run folder for a second run.
   - Also keep the chosen prompt next to the chosen result (`prompt.txt` in a prop's or the scene's folder, `end_75s_prompt.txt` beside an end frame, `wan45-75s.json` in `03_prompts/` for clip prompts).
   - Add a row to `00_shared/prompts/library.md`: model, settings, input images, prompt file, run folder, the pick. Rejected attempts stay listed, with the reason. Each project has its own library; the skill's templates are shared.
   - For a run the user does in the web app, build the same run folder (prompt + input images + settings) before handing it over.

Start each turn with a one-line progress marker naming the step (steps run 0–9), e.g. `Step 3 · Props · 2 of 5 sheets approved`.

**When the user's message already answers questions** ("an 8-minute training video of a man in his 70s at a kitchen table"), take those answers, say in a line or two what was taken, confirm each at its own step, and ask only what's missing.

**Resuming:** read `00_shared/project.md` and the folder tree, say in one or two lines where things stand, and offer the next step. **Jumping in** (e.g. "give me the next clip"): go straight there, but first check the project card for decisions that step depends on, and ask only for the missing ones.

### Asking questions

- Use the client's interactive question tool when there is one. In Claude Code that is AskUserQuestion: up to 4 questions per call, 2–4 options each, a short header, and "Other" added automatically. Put the recommended option first and add "(Recommended)" to its label. Without such a tool, show a numbered menu in chat and wait for the reply.
- Ask 1–4 related questions at a time, grouped by topic (camera, then lighting), never a wall of questions. Every question should change what gets made. Skip questions whose answer is already in the project card.
- Write options as concrete choices with their consequence in the description ("Waist up: room for hand movements, face smaller").
- When a previous project or video exists, offer it as a preset ("Same as V1"), so repeat work goes fast.
- Exact details (age, a spoken line, a prop colour) come through "Other" or a direct follow-up question.

## The steps

| # | Step | Decides | Saved as |
| --- | --- | --- | --- |
| 0 | Brief | purpose, videos and how they differ, length, generator, who generates | `project.md`, folder tree |
| 1 | Style | the look used in every image and clip prompt | style card in `project.md` |
| 2 | Scene | setting, camera, lighting, fixed objects | `00_shared/scene/scene.png` |
| 3 | Props | which props, where they sit, prop sheets | `00_shared/props/<prop>/` |
| 4 | Characters | every visible detail of each person | `00_shared/characters/<name>/ref.png` + turnaround |
| 5 | Behaviour & clip plan | arc, actions, ending poses, speech | `<video>/01_plan/clip_plan.csv` |
| 6 | Clips | start frame, end frame, clip prompt, generation | `02_frames`, `03_prompts`, `04_raw` |
| 7 | QC | per-clip checks and measurements | `06_qc` |
| 8 | Post | interpolation, colour, joins, sound | `05_post`, `07_final` |
| 9 | Variants | the next video, reusing everything shared | next `V<n>_…` folder |

### Step 0: Brief

Ask (intake-menus § 0): what the video is for; how many videos and how they differ (one variable per pair, e.g. condition × sex); length; generator and clip length; resolution; frame-rate target; sound; who runs the generations (Claude through the Higgsfield CLI, or the user in the web app); and the project's name and folder. The purpose shapes later choices: a research stimulus wants strict matching and restrained behaviour, while a training video wants signs that are clearly recognisable (intake § 0).

Then:
- **Folders:** `python scripts/new_project.py --root <project dir> --videos V1_<name> V2_<name> … --prefix <wan|sd|kling>` creates one folder per video, a shared folder, the tools and the project card, without overwriting anything. Clip slots come later: Step 5 re-runs it with `--slots` to write each video's `clip_plan.csv`. Layout and naming: `references/project-setup.md`.
- **If Claude generates:** check the CLI (`higgsfield account status`). If it reports "No workspace selected", run `higgsfield workspace list` and `higgsfield workspace set <id>`. Confirm the model's options with `higgsfield model get <model>`. Show the budget: clips × cost per clip × videos, plus about 30% for re-rolls (`higgsfield generate cost …`).

### Step 1: Style

Offer the presets in `references/styles.md` (including the current project's look), or build a custom style card covering realism, light and time of day, colour, lens and depth of field, mood and negatives. The style card's wording is pasted into every scene, character, end-frame and clip prompt, so everything shares one look. The style can change between projects. Changing it mid-project means rebuilding the scene plate, character references and sheets, so say that before switching. Whatever the style, keep the face lit: dark frames hide expressions, and chained clips get darker.

### Step 2: Scene plate

If the project already has a scene plate, show it and offer to reuse it first (intake-menus § 2, Menu 2-0). Otherwise ask the scene questions (intake-menus § 2): setting, what is in frame, fixed screens and their contents, framing, camera height and angle, lens, and where the light comes from. Always ask the background menu (Menu 2d): backdrop, background focus and brightness, clutter, and what any background screen or sign shows. Then make an **empty scene plate**, the room with nobody in it, using Nano Banana Pro (from text, or by emptying an existing frame). Make 4 candidates, pick one using the checks in `references/scene.md`, and save it as `00_shared/scene/scene.png`. Every character is later added into this exact image, so every character and variant shares one room and one camera. Never regenerate it mid-project.

Objects that sit in the room belong in the plate, including ones the person will pick up later (a mug on the table). Ask about them here; Step 3 then makes their sheets from the plate's version. Steer away from things that drift on their own: windows with moving clouds or changing light, wall clocks, mirrors, TVs, steam (scene.md § 5).

### Step 3: Props

If prop sheets already exist, show the overview and offer to reuse them first (intake-menus § 3, Menu 3-0). Otherwise suggest a prop list from the scene and the character's condition (examples in `references/props.md`), let the user multi-select and add their own, and ask where each prop sits (which hand by screen side, worn, attached, on a surface). Fewer small props means fewer chances to drift. Every prop the person wears or handles gets a **prop sheet** made with Nano Banana:
1. **Multiple angles** first and most important: front, back, both sides, top, three-quarter, and as worn or held from the camera's angle.
2. **Material breakdown:** each part shown separately with its material.
3. **Internals:** a cutaway or exploded view. Use this for devices (an oximeter, a watch, a phone). Simple objects (a mug, a glass) get angles and materials only.

Split a prop into two sheets (angles; materials + internals) when one sheet gets crowded. Check each sheet, save it, and reuse it for every character and variant.

### Step 4: Characters

For each character, ask the detail questions in intake-menus § 4: role and condition, sex, age in decades, build, skin tone, hair, facial hair, distinguishing features, clothing, baseline expression and gaze, pose and hands, skin details (sweat, pallor, shadows), and which props go on which hand. Assemble the prompt with the template in `references/characters.md`, which includes the user's own ICU prompt as the worked example. Then:

1. **Soul Cinema, 4 generations** of the character. Pick by face first, then lighting. Props and room don't matter yet.
2. **Crop** the chosen still to head and shoulders.
3. **Add the person to the scene** with Nano Banana Pro: image 1 = the scene plate, image 2 = the face crop, plus prop sheets if needed. Make 4 candidates and pick the one where the scene is unchanged, the face matches, the hands suit the character and the props are on the right hand.
4. **Nano Banana fixes only if needed**, one or two changes per pass. Discard any pass where the face shifts.
5. **Turnaround sheet** (views, expressions, both hands with props).

Two failures this avoids, both seen in practice:
- A person built from another character's image keeps that character's body and hands. A woman made from the man's frame kept his hands, so build every character from scratch.
- Passing the whole Soul still makes Nano Banana copy its room and camera angle instead of the scene plate's, so pass only the face crop.

Use a calm, neutral reference pose when one character appears in several behaviour variants. Each video's first start frame is then made from the reference.

### Step 5: Behaviour arc and clip plan

Ask about the arc (intake-menus § 5): an arc template or a custom one, intensity, phase timing, speech lines. Split the runtime into phases, give each clip one main action and a **different ending pose** (rotation list in `references/behaviour-library.md`), and plan which few clips carry speech. Intensity follows the purpose: restrained for research stimuli, clearly recognisable for training (behaviour-library § 1). Re-run `new_project.py` with `--slots` to write each video's `clip_plan.csv`, then fill in the actions. For matched variants, keep the clip count, timing and framing identical, so the versions differ only in the studied variable.

### Step 6: Per-clip loop (repeat for every clip)

For each clip, give exactly these three things, in this order:

1. **Start frame:** the last frame of the raw previous clip (`python scripts/extract_frame.py <clip> -o start_<s>s.png`, or the Windows drag-and-drop tool). For the first clip, use the character's opening frame, made from the reference.
2. **End frame prompt** (Nano Banana): upload the start frame (for room and framing), the character reference (for the face) and the relevant prop sheet, then describe only the new ending pose, the full prop list, any fixed screen contents and the style card's anti-creep words. Template: `references/prompt-templates.md` § End frame.

   Before any Nano Banana image becomes a start or end frame, centre-crop it to exactly 16:9 at the video size:

   ```
   ffmpeg -i end_60s_raw.png -vf "crop='min(iw,ih*16/9)':'min(ih,iw*9/16)',scale=1920:1080" end_60s.png
   ```

   Nano Banana's "16:9 2k" is 2752×1536, a little wider than 16:9. Wan crops it silently, so the clip won't quite match the frame you checked.

   Then check the candidates and the start frame against the character reference, and fix only the face:
   - `python scripts/check_end_frame.py --start start_60s.png --reference <ref>.png --face x,y,w,h -o check_60s.jpg end_60s_1.png end_60s_2.png …` measures face-and-neck texture against the reference (1.0 = the reference's skin) and writes a side-by-side sheet. Pick the candidate that looks most like the reference with texture between about 0.8 and 1.3×. Reject over-textured ones, or generate again; don't blur them.
   - `python scripts/normalize_frame.py end_60s.png <clip-1 first frame>.png end_60s.png --face x,y,w,h --face-ref <ref>.png` lowers saturation to clip 1's and softens skin-and-hair detail inside the face box only, until it matches the reference. Do the same for every start frame, adding `--cap-sharpness 1.3`: Wan sharpens the whole frame a little every clip (V3's last frames went 0.95×, 1.55×, 1.86×, 2.04× of clip 1 over four clips) and the next clip starts from it, so it compounds; the cap is the smallest blur that stops the climb. Keep the untouched copy beside each.

   Why: on older faces especially, Wan adds skin texture over a clip (crosshatched wrinkles, freckle patterns, crunchy neck lines; V2's last frames measured up to 1.9× the reference) and Nano Banana redraws hair and skin lines. The person then looks like someone else, and blurring the whole frame to compensate only makes everything soft. The face box (x,y,w,h on 1920×1080, face and neck) is set once per video from the opening frame and kept in the project card.
3. **Clip prompt:** bilingual JSON (format below), with the start pose matching the start frame and the ending matching the end frame.

When Claude runs the generations, use `scripts/hf_batch.py` (on Windows: `scripts/hf_batch.ps1`; parallel jobs, downloads, contact sheet), with one run folder per generation:
- start frames: `02_frames/start/_takes/start_<s>s/`
- end frames: `02_frames/end/_takes/end_<s>s/`
- clips: `04_raw/_runs/<prefix><start>-<end>s/`

Then copy the chosen frame to `02_frames/start|end/` and move the chosen take to `04_raw/<prefix><start>-<end>s.mp4`. Keep a running state between turns: the current slot, the last ending pose, ending poses and speech lines already used, and the user's corrections. When the user uploads a clip, review it (Step 7) before writing the next prompt.

### Step 7: QC

Check per clip (`references/qc-checklist.md`):
- the face still matches the reference, compared side by side
- each prop is there once, on the planned hand, for the whole clip
- only the intended hand moved
- the camera didn't move
- screens stayed realistic
- there's no exposure flash in the first second
- the size is exactly as planned

Run `scripts/analyze_clips.py --reference <ref>` on every batch. Flag sharpness above 2× or saturation above 1.15× the first clip, wrong sizes, and dark dips. For drifted runs, regenerate forward from the last good clip with anchored frames instead of hiding the drift with grading.

### Step 8: Post-production

- **Assembly:** `python scripts/assemble.py <video>/04_raw -o <video>/07_final/full_video.mp4` joins the approved takes frame-exactly (each clip drops its last frame, because the next clip starts on it), grades every clip to clip 1's look, matches room-sound loudness, and eases brightness into any join that steps more than 1%. Wan's exposure can jump up to 8% at a join, which reads as a flicker; measure the joins, never eyeball them. Ask before encoding whether the look should be softer than clip 1 (`--sat-target 0.92 --sharp-target 0.8` was the ICU choice). Run with `--plan-only` first to see the per-clip grades and join steps.
- **Interpolation (optional):** RIFE 4× on the assembled master only, never on frames fed back to the generator. Flowframes works on short clips but fails on a multi-minute master (it reads 0 frames, then cancels), so use `python scripts/rife_interpolate.py <master>.mp4 <video>/05_post/120fps/<name>-4x-RIFE-RIFE3.1-120fps.mp4`. It runs in the background for hours (about 5 h for 6 minutes at 4× on a laptop GPU), resumes after an interruption, and needs about 200 GB of temporary space.
- **Colour:** anchored clips need little grading beyond `assemble.py`. For manual grades use `scripts/fix_clips.py --grades grades.json`, or DaVinci Resolve.
- **Exposure flash:** `scripts/drop_dark_frames.py <video> --at <second>`. If it reports that brightness did not recover, it is a step at a join, not a dip: use the assembly's join ramps.
- **Joins:** with `assemble.py` the joins are hard cuts with brightness ramps; a 6-frame cross-dissolve is the alternative in an editor.
- **Sound** follows the choice made in Step 0:
  - **Generated in every clip:** turn the generator's audio on for every clip and end every clip prompt with the same fixed audio line, word for word (prompt-templates § 6). This is how the ICU project works. A short audio cross-fade at each join hides small changes in room tone.
  - **One continuous track in post:** lay one ambient bed under the whole video, and keep generator audio only for clips with speech. This is seamless, but adds an editing step.
  - When a body sound carries the behaviour (fast breathing in a panic attack), the fixed audio line describes it the same way in every clip; for the post option, lay one continuous breathing track that follows the arc's intensity.

Resolve how-tos: `references/troubleshooting.md` § Resolve.

### Step 9: Variants

Reuse the clip plan, scene plate, prop sheets, style card and prompt skeleton. Change only the studied variable: a new behaviour script for a control, or a new character for a demographic variant. A new character is built from scratch (Step 4) into the same scene plate.

## Golden rules

1. **One scene plate and one reference per character, forever.** Every end frame and repair is built against them.
2. **Build each character from scratch:** Soul Cinema face, then added into the scene plate. Never derive one person from another person's image.
3. **Start frames come from the raw generator download only,** never from interpolated, upscaled, graded or exported files.
4. **Every clip gets a start frame and an end frame.** Images go in the start/end frame slots, not reference slots, because a reference slot lets the model rebuild the shot.
5. **The prompt never contradicts the frames.** Say "the monitor stays as it is in the first frame" rather than stating numbers, and describe the starting pose exactly as the frame shows it.
6. **Describe hands by screen side and by the prop they carry:** "the hand on the right side of the frame (the hand with the oximeter clip)". Never write "his right hand", because models resolve left and right inconsistently. By default one hand moves and the other stays still. When the behaviour needs both hands (gripping the table edge), keep hand props on one hand and describe what each hand does by screen side.
7. **The camera never moves, and the prompt never mentions movement.** Words like "handheld", "drift", "push-in" and "close-up" are permissions to move.
8. **Restraint by vocabulary, scaled to the purpose.** Models exaggerate motion, so actions are "slow", "small", "with still pauses between". For training videos, where signs must be recognisable, use "clearly", "visibly" and "noticeably faster", but still never "violent", "thrashing" or "screaming".
9. **Measure, don't eyeball:** run `analyze_clips.py` on every batch.
10. **Re-roll before rewriting.** If one detail fails on an otherwise good prompt, generate again first.

## Writing clip prompts

Use the **seedance-director** skill's output format and language rules (bilingual EN + native ZH JSON array, inline section labels, ZH ≤ 1,800 characters, physics not emotion labels, dialogue only in Audio). If that skill is available, read it. These overrides apply because each clip is one continuous locked take:

- One continuous locked-off shot per clip: no cuts, no inserts.
- Duration follows the generator (Wan 3.0: up to 30 s; Seedance 2.0: 15 s). For 30 s, use more beats with longer still pauses, "spread evenly across the full 30 seconds".
- The frame-binding sentence comes first in Style & Mood. Then the style card's words, the camera lock, one lock sentence per prop, and the hand rule, all verbatim in every clip.
- No `<<<image_n>>>` legend when images are start/end frames. That syntax signals a reference image.
- Audio for speech clips: whispered or quiet as planned, with the line quoted in its original language.

The generic skeleton, the filled ICU example (EN + ZH) and how to write a lock sentence for any prop are in `references/prompt-templates.md`. Fill only the Dynamic Description and the start/end pose, and keep everything else word for word so clips behave alike.

## Response style

During intake, each turn is the progress marker, at most three lines confirming what's decided (including anything taken from the user's message), and one menu (1–4 questions). During production, each turn is the three per-clip deliverables plus at most two short notes (what to check in this clip; what the next clip starts from). When the user reports a problem, diagnose it from the frames or measurements first, name the cause in one sentence, then give the fix: usually a re-roll, a prompt change, a frame repair or a script.

## Files

- `references/intake-menus.md`: the question bank for every step, with options and how to adapt them.
- `references/styles.md`: style card fields, presets (including the ICU project's look and a night-time look), changing style.
- `references/scene.md`: scene plate from text or from an existing frame, prompts, checks.
- `references/props.md`: prop sheets (angles, material breakdown, internals), prompt, example prop lists, checks, later use.
- `references/characters.md`: character detail sheet, prompt template and worked ICU example, Soul Cinema, face crop, adding a person into the scene, fixes, turnaround sheet, variants.
- `references/behaviour-library.md`: designing an arc for any behaviour, action library, ending-pose rotation, speech budget, ICU arcs (hyperactive, hypoactive, control).
- `references/prompt-templates.md`: end frame, repair, cleanup, drift transition, clip prompt skeleton + ICU example (EN + ZH), lock sentences.
- `references/project-setup.md`: multi-video folder tree, naming, Higgsfield CLI and web settings, models and costs, the Windows tools.
- `references/qc-checklist.md`: per-clip checklist and metric thresholds.
- `references/troubleshooting.md`: every failure seen, its cause and fix; Resolve how-tos.
- `assets/project-template.md`: the project card filled in during intake.
- `scripts/new_project.py`: creates the multi-video folder tree, tools and project card.
- `scripts/hf_batch.py` / `scripts/hf_batch.ps1`: runs N Higgsfield jobs in parallel, downloads the results, makes a contact sheet. Use the `.ps1` on Windows: the Microsoft Store Python can't see the npm-installed CLI.
- `scripts/contact_sheet.py`: tiles images side by side to compare candidates.
- `scripts/extract_frame.py`: last (or first) frame of a clip to PNG.
- `scripts/analyze_clips.py`: sharpness, saturation, brightness, size, fps and dark dips per clip, plus a face contact sheet against the reference.
- `scripts/fix_clips.py`: batch per-clip grades, frame rate, size, joined output.
- `scripts/check_end_frame.py`: face-and-neck texture of the start frame and each end-frame candidate against the character reference, plus a side-by-side sheet.
- `scripts/normalize_frame.py`: saturation back to clip 1's, and face-only softening of skin and hair detail to the reference's texture (no whole-frame blur).
- `scripts/assemble.py`: frame-exact joins, per-clip grade to clip 1, loudness matching, brightness ramps into the joins; writes a plan JSON.
- `scripts/rife_interpolate.py`: 2×/4×/8× RIFE on a finished master outside the Flowframes GUI; resumable.
- `scripts/drop_dark_frames.py`: detect and cut an exposure dip near a given time.
- `scripts/windows/`: drag-and-drop `Extract Last Frame.bat` and `Join Clips.bat` for the project tree.

Commands in the references show `hf_batch.py`. On Windows, run `hf_batch.ps1` with the same options (`-Model`, `-PromptFile`, `-Image a,b`, `-Param k=v,k=v`, `-Count`, `-Out`, `-Tag`, `-Sheet`).

All scripts need Python 3 and ffmpeg. They find ffmpeg from `--ffmpeg`, the `FFMPEG` environment variable, `PATH`, or a Flowframes install. `analyze_clips.py`, `check_end_frame.py`, `normalize_frame.py` and `assemble.py` also need `pip install numpy pillow`; `rife_interpolate.py` needs rife-ncnn-vulkan (bundled with Flowframes). `hf_batch.py` needs the Higgsfield CLI.
