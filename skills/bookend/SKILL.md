---
name: bookend
description: "Interactive, step-by-step pipeline for long single-take AI videos (5–10+ min) of one consistent character in one fixed setting, chained from 15–30 s clips without the face, props or picture drifting. Any setting, character or style (worked example: an ICU patient with delirium). Guides the user through menus for the brief, style, an empty scene plate (Nano Banana), props with prop sheets (multiple angles, material breakdown, internals), detailed character questions, Soul Cinema faces added into the saved scene, the behaviour arc and clip plan, then per-clip start/end frames, Wan, Seedance or Kling prompts via Higgsfield, drift checks and assembly. Sets up folders for matched variants. Use it whenever someone plans or makes a long AI video of a person in one place, wants a character, scene, character sheet or prop sheet for one, asks for the next clip, uploads a clip or frame for review, or mentions character drift, start/end frames, chaining clips, Soul Cinema, Nano Banana, Wan, Seedance or Higgsfield."
---

# BOOKEND: long-take character video pipeline

Make a long (5–10+ minute), single-shot, locked-camera video of one character in one setting by chaining short generated clips, so the character, props and image quality hold steady. The method was worked out on a 10-minute ICU delirium video for a research study. That project is the worked example throughout this skill. The setting, characters, props and style come from the user's answers, so it fits a hospital bed, a kitchen table, an office or a car equally well.

## Why this pipeline exists

Video generators make 15–30 seconds at a time. Chaining clips by feeding each clip's last frame into the next works for a minute or two, then fails in predictable, compounding ways:

- **Identity drift:** each clip copies the last frame slightly wrong. By about 4 minutes the person is someone else.
- **Quality creep:** sharpness rose to 3.76× and saturation to 1.40× of the first clip over 4:45 when processed frames (interpolated, upscaled, graded) were fed back in, growing about 17% per 30 s clip.
- **Prop loss:** small objects vanish when fingers open, or duplicate onto the wrong hand.
- **Prompt beats image:** when the prompt and the start frame disagree, the model follows the prompt and reframes.

The cure is to **anchor both ends of every clip**. Each clip's end frame is rebuilt from fixed references (the opening frame, one character reference, a garment sheet and one sheet per prop) and measured before use; its start frame is the raw last frame of the previous clip, corrected by region against the same references. Every step below builds those references, then uses them.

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
| 4 | Characters | every visible detail of each person | `00_shared/characters/<name>/ref.png` + turnaround + garment sheet |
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
6. **Garment sheet:** crop the garment from the finished reference and have the image editor make a sheet of it (laid flat, worn, a close swatch of the fabric and pattern at true scale, a plain colour patch; `references/characters.md` § Garment sheet). It goes into every end frame, so the clothing's colour and pattern have their own reference. Then set the three boxes used by the frame checks (face and neck, a clean patch of fabric, the torso) and record them in the project card.

Two failures this avoids, both seen in practice:
- A person built from another character's image keeps that character's body and hands. A woman made from the man's frame kept his hands, so build every character from scratch.
- Passing the whole Soul still makes Nano Banana copy its room and camera angle instead of the scene plate's, so pass only the face crop.

Use a calm, neutral reference pose when one character appears in several behaviour variants. Each video's first start frame is then made from the reference.

### Step 5: Behaviour arc and clip plan

Ask about the arc (intake-menus § 5): an arc template or a custom one, intensity, phase timing, speech lines. Split the runtime into phases, give each clip one main action and a **different ending pose** (rotation list in `references/behaviour-library.md`), and plan which few clips carry speech. Intensity follows the purpose: restrained for research stimuli, clearly recognisable for training (behaviour-library § 1). Re-run `new_project.py` with `--slots` to write each video's `clip_plan.csv`, then fill in the actions. For matched variants, keep the clip count, timing and framing identical, so the versions differ only in the studied variable.

### Step 6: End frames, then the clip loop

Every clip gets a start frame and an end frame. The end frames do not depend on any generated clip, so make and check them for the whole plan first, then chain the clips.

**6a. End frames for the whole plan** (image editor, 3 candidates per clip):

1. Inputs, in this order: (1) **one picture of the person in the room, at the editor's own output size** (the character reference as the editor made it, e.g. 2752×1536; the opening frame is this same picture brought to the video size); (2) the **garment sheet**; (3) the sheet of the prop most at risk in that pose. Give the room and person once and at one size: when the same picture was given twice at two sizes (1920×1080 and 2752×1536, whose proportions differ by 0.8%), about 30% of candidates came back 0.8% wider, which moved the bed rails 5–8 px at the frame edges. Never give a frame taken from a generated clip: an end frame built from a generated frame carries that clip's drift forward. Template: `references/prompt-templates.md` § End frame.
2. The prompt changes only the pose. Every end frame shows the **mouth closed, lips together**: teeth visible in a boundary frame change the face in the next clip. This is a rule for boundary frames only; inside a clip the person may speak.
3. **Align every candidate to the opening frame** at the video size, and reject it if the room is not in place:

   ```
   python scripts/register_frame.py end_60s_1.png end_60s_1_reg.png --opening start_0s.png --mask static_mask.png --boxes <x,y,w,h of fixed objects near the edges, e.g. each bed rail>
   ```

   It measures the offset of the static room on a grid of tiles, fits one scale and shift per axis, and resamples once from the full-size picture. It passes when 9 tiles in 10 sit within 1.0 px and every named box within 1.5 px (exit code 2 = reject). A plain centre crop is not enough: the editor's "16:9 2k" is 2752×1536, a little wider than 16:9, and it sometimes returns the room slightly stretched or shifted. Make the opening frame from the reference with the same tool.
4. **Measure** every candidate against the opening frame and the reference (nothing is changed):

   ```
   python scripts/anchor_frame.py end_60s_1_169.png x.png --opening start_0s.png --mask static_mask.png \
       --face x,y,w,h --face-ref <ref>.png --garment-patch x,y,w,h --torso x,y,w,h --garment-ref <ref>.png --measure
   ```

   It reports room brightness and sharpness relative to the opening frame, face skin detail relative to the reference, and garment colour distance and pattern strength. Working limits: brightness 0.97–1.03×, room sharpness 0.80–1.25×, saturation 0.92–1.08×, face detail 0.80–1.25×, garment colour within 2 units, pattern 0.70–1.40×. Also compare the face's skin brightness and colour with the opening frame: on dark skin the editor returned faces 1.03–1.21× lighter, which the room and saturation readings do not show; bring the skin tone back when matching (limits used: brightness 0.90–1.10× before, about 1.00× after). Image editors return frames that are consistently too saturated (6–19% in the ICU project), so expect to correct every pick.
5. **Review every candidate by eye** against the checklist in `references/end-frame-review.md`, from a contact sheet (`scripts/contact_sheet.py`). The measurements cannot see a duplicated prop, an added ring, an open mouth or the wrong hand moving; in the 40s-group ICU videos this look rejected about one candidate in three. The user picks one per clip, or, when the user has asked for the videos to be made without stopping, one reviewer subagent per video does it and writes its reasons to `06_qc/end_frames/`. Where no candidate passes, reword the pose and make a second round (same file, sections 4–5); never pass a frame with a prop, face or garment defect.
6. **Match** each pick to the opening frame: the same command without `--measure`, writing `end_<s>s.png`, with `--pattern-max 1.0` so a pattern can only be softened. It aligns overall colour on the static area, takes the static room from the opening frame, turns face detail down to the reference only where it is above it, and moves the garment's colour to the reference. Nothing is sharpened and there is no whole-frame blur. **Propose this step to the user in plain words before the first time it is run**, and keep the before-and-after numbers.
7. **Write down what each picked frame shows.** After the picks, describe from the pictures themselves the pose in each chosen end frame (head, gaze, expression, where each hand is) and the movement that leads from the frame before it, and save it per video (`01_plan/pose_as_pictured.json`: for each end time a `pose` and a `beat`). The clip prompts are written from these words, not from the plan's wording: a picked frame often differs a little from what was asked (the hand higher, the head turned further), and a prompt that describes less movement than the two pictures need makes the clip jump (6b).

The boxes (on the video size) are set once per character and recorded in the project card: `--face` (face and neck), `--garment-patch` (a small patch of clean fabric on the chest), `--torso` (the area where the garment can be). The **static mask** is the part of the picture that never moves. Build it from the clips made so far and rebuild it as clips are added (`python scripts/anchor_frame.py --make-mask static_mask.png --opening start_0s.png <clips…>`); before the first clip exists, use the mask of an earlier video of the same room, or generate the first two clips and build it from them. When a pose puts a hand over the garment patch, the tool reports "patch covered" and leaves the garment unmeasured and unchanged for that frame; a high pattern reading with the hand partly on the patch means the hand, not the fabric.

**6b. Start frames: two ways.** Preferred: **each clip starts on the reviewed, matched end frame of the previous clip** (the same file is clip n's end frame and clip n+1's start frame; the first clip starts on the opening frame). No generated frame is ever fed back, so nothing the generator adds in a clip (wrinkles, stubble dots, marks, redder skin, a sharper room) can reach the next clip; clips no longer depend on each other and can be generated several at a time; at the join each clip but the last drops its final frame. Cost: a small step at each join, because the generator's last frame is close to the end frame but not equal to it. On two six-minute ICU videos made this way (48 clips) the last frame matched its end frame at SSIM 0.959–0.971, the face stepped 4.7–7.4 grey levels at a join, and the skin detail of the clips' last frames stayed at 0.81–1.20× the opening frame with no rise over time; in the four videos chained on the generator's last frame, raw last frames carried 1.2–1.9× and faces visibly aged. Keep each clip's own last frame only for checking. Show the user a two-clip join test before making the rest.

**The jump into the end frame.** A clip given two pictures can hold its start pose for the whole clip and jump to the end picture in its last two frames. On those two videos 3 of 48 clips did, each where the prompt described a smaller movement than the pictures required ("lifts a few centimetres" where the end picture had the hand at chest height). A plain re-roll jumped again; a prompt that described the whole movement did not. So every clip prompt (a) begins with the start pose as pictured, (b) names the final pose in words, as pictured, (c) describes the whole movement between them and which hand makes it, and (d) says the movement is finished about two seconds before the end and the pose is then held, never jumping or snapping. A third video written this way from the start had no jump in 24 clips on the first take. Run `scripts/jump_check.py` on every clip (Step 7); a sheet of mid-clip frames does not show a jump.

The older way, chaining on the generator's last frame, is below; use it only when a visible step at the joins is worse than slow drift.

**The clip loop when chaining on the last frame** (repeat for every clip):

1. **Start frame:** the true last frame of the **raw** previous clip (`python scripts/extract_frame.py <clip> -o start_<s>s_raw.png`), then corrected by region against the references:

   ```
   python scripts/anchor_frame.py start_60s_raw.png start_60s.png --opening start_0s.png --mask static_mask.png \
       --face x,y,w,h --face-ref <ref>.png --garment-patch x,y,w,h --torso x,y,w,h --garment-ref <ref>.png        --soften-rest 1.15 --restore-box <x,y,w,h of any fixed readout, e.g. a monitor's digits>
   ```

   The generator adds skin detail and sharpens the room a little in every clip (raw last frames in the ICU project carried 1.1–1.7× the reference's skin detail), and the next clip starts from whatever it is given. The correction restores the room from the opening frame, turns the face back to the reference's level and matches the garment. Three things learned on the ICU project are built into this command. (a) The room is reset wherever the frame still has the opening frame's structure (the default `--room-test structure`): the older rule left alone any pixel that looked different, so bed-rail edges that had only become sharper were never reset and reached 4.6× the opening frame's sharpness by six minutes; with the new rule the static area read 1.6× instead of 3.4× after correction on the same frame. (b) `--soften-rest 1.15` reduces fine detail on bedding and other soft surfaces to at most 1.15× the opening frame's; it never adds detail (2.6× came down to 1.4× on that frame). (c) `--restore-box` copies a fixed readout, such as the monitor's digits, from the opening frame, because the generator animates digits. Over four further six-minute videos made with these three options, the static-area reading of the raw last frame stayed between 1.03× and 1.73× of the opening frame and ended at 1.12–1.17× (without them it had climbed to 3.5× by six minutes), and per-clip sharpness stayed at or below 1.25× of the first clip. A fixed readout is only reset at clip boundaries: inside a clip the generator still changes the digits, so keep readouts small and out of the viewer's focus, or plan to cover them in post. Tell the user in plain words what these do before the first run. Append the one-line report to `02_frames/start/correction_log.txt`. For the first clip, the start frame is the opening frame itself. Never take a start frame from an interpolated, graded or re-encoded file.
2. **Clip prompt:** from the fixed skeleton (below), with the start pose matching the start frame and the ending matching the end frame.
3. **Generate** with the start frame and the end frame in the start and end slots.

**Checkpoint after the first 3–4 clips. Do not chain the whole video blind.** Stop and compare crops of the **garment** (chest and a sleeve) and of the **bedding or other soft furnishings** with the opening frame, by eye and with `--measure`. Fine printed pattern on fabric is where endpoint anchoring is weakest: in the ICU project a faint grey motif turned bolder and purple from the fifth clip on, while every end frame kept the original, and the correction's pattern reading (brightness detail in one chest patch) did not show it. If the pattern or its colour is moving, fix it before continuing: a plainer garment, a stronger garment sentence in the clip prompt, or a correction that also restores the pattern's colour.

A plain garment passed this checkpoint in all four 40s-group videos and stayed unchanged to six minutes. When several videos are made at once, run them side by side (clips of one video are sequential; videos are independent), give each its own checkpoint, and retry a clip whose upload or job fails before stopping the chain: server errors are common over a day of generation.

**Clip length:** prefer 15 s clips. In the ICU project 30 s clips let the face and exposure wander further between anchors; the same video rebuilt in 15 s clips held.

A simpler fallback when no static mask can be built (a moving background): `scripts/check_end_frame.py` and `scripts/normalize_frame.py --face … --face-ref …` check and soften the face only; add `--cap-sharpness 1.3` for start frames.

When Claude runs the generations, use `scripts/hf_batch.py` (on Windows: `scripts/hf_batch.ps1`; parallel jobs, downloads, contact sheet), with one run folder per generation:
- start frames: `02_frames/start/` (raw and corrected, with the correction log)
- end frames: `02_frames/end/_takes/end_<s>s/`
- clips: `04_raw/_runs/<prefix><start>-<end>s/`

Then copy the chosen end frame to `02_frames/end/` and move the chosen take to `04_raw/<prefix><start>-<end>s.mp4`. Keep a running state between turns: the current slot, the last ending pose, ending poses and speech lines already used, and the user's corrections. When the user uploads a clip, review it (Step 7) before writing the next prompt.

### Step 7: QC

Check per clip (`references/qc-checklist.md`):
- the face still matches the reference, compared side by side
- each prop is there once, on the planned hand, for the whole clip
- only the intended hand moved
- the camera didn't move
- screens stayed realistic
- there's no exposure flash in the first second
- the size is exactly as planned
- the garment's colour and pattern still match the garment sheet (compare crops of the chest and a sleeve with the opening frame; a slow change in a printed pattern is easy to miss clip by clip)
- bedding, upholstery and other soft textures have not turned hard or over-sharp

Run `scripts/analyze_clips.py --reference <ref>` on every batch, and `python scripts/ssim_check.py <clip> --start start_<s>s.png --end end_<e>s.png --other <another end frame>` to see whether the clip began and ended on its frames (in the ICU project: about 0.99 at the start, 0.87–0.95 at the end, and always above the unrelated-frame baseline; a clip at or below its baseline did not follow its end frame). When clips start and end on pictures, also run `python scripts/jump_check.py <video>/04_raw --ends <video>/02_frames/end`: it flags a clip that stays away from its end picture and jumps to it in the last frames (exit code 2); rewrite that clip's prompt to describe the full movement and generate it again. Flag sharpness above 2× or saturation above 1.15× the first clip, wrong sizes, and dark dips. For drifted runs, regenerate forward from the last good clip with anchored frames instead of hiding the drift with grading.

### Step 8: Post-production

- **Assembly:** with corrected start frames and measured end frames a **plain join** is the default: join the approved takes frame-exactly, each clip dropping its last frame because the next clip starts on it, with no grading. Do not add blur, colour or loudness changes unless the user asked; propose them first. When clips do need it, `python scripts/assemble.py <video>/04_raw -o <video>/07_final/full_video.mp4` joins the same way and also grades every clip to clip 1's look, matches room-sound loudness, and eases brightness into any join that steps more than 1%. Wan's exposure can jump up to 8% at a join, which reads as a flicker; measure the joins, never eyeball them. Ask before encoding whether the look should be softer than clip 1 (`--sat-target 0.92 --sharp-target 0.8` was the ICU choice). Run with `--plan-only` first to see the per-clip grades and join steps.
- **Interpolation (optional):** RIFE 4× on the assembled master only, never on frames fed back to the generator. Flowframes works on short clips but fails on a multi-minute master (it reads 0 frames, then cancels), so use `python scripts/rife_interpolate.py <master>.mp4 <video>/05_post/120fps/<name>-4x-RIFE-RIFE3.1-120fps.mp4`. It runs in the background for hours (about 5 h for 6 minutes at 4× on a laptop GPU), resumes after an interruption, and needs about 200 GB of temporary space. Run one RIFE job at a time. When a clip is remade after the interpolation, do not interpolate the whole video again: `scripts/splice_120fps.py` interpolates the new clip alone (with the first frame of the next clip, so the join is right) and replaces its span in the existing file. When a grade is wanted on the interpolated file, apply the 30 fps grade plan to it directly with `scripts/grade_120fps.py <master>.plan.json <120 fps file> <graded 30 fps master> <out>` instead of interpolating the graded master again (checked on one video: mean difference from the interpolated graded master about 0.6 grey levels).
- **Colour:** anchored clips need little grading beyond `assemble.py`. For manual grades use `scripts/fix_clips.py --grades grades.json`, or DaVinci Resolve.
- **Exposure flash:** `scripts/drop_dark_frames.py <video> --at <second>`. If it reports that brightness did not recover, it is a step at a join, not a dip: use the assembly's join ramps.
- **Joins:** with `assemble.py` the joins are hard cuts with brightness ramps; a 6-frame cross-dissolve is the alternative in an editor.
- **Sound** follows the choice made in Step 0:
  - **Generated in every clip:** turn the generator's audio on for every clip and end every clip prompt with the same fixed audio line, word for word (prompt-templates § 6). This is how the ICU project works. A short audio cross-fade at each join hides small changes in room tone.
  - **One continuous track in post:** lay one ambient bed under the whole video, and keep generator audio only where the person speaks. `python scripts/room_sound.py <video>/04_raw --bed <one clip with a clean, regular room sound> --speech <start second of each speaking clip> -o room_sound.wav` builds it: the bed clip is cut to whole periods of its repeating sound (a monitor beep) and looped at a fixed level, and the loud stretch of each speaking clip is laid over it at its place; then put it on any copy of the video without re-encoding the picture (`ffmpeg -i video.mp4 -i room_sound.wav -map 0:v -map 1:a -c:v copy -c:a aac out.mp4`). Use one bed for every video of a matched set. In the ICU project the generator gave a different room sound in almost every clip (a beep in some, a hum or near silence in others, one clip 30 dB louder), so this became the default after the user heard a trial; propose it and play a trial first.
  - When a body sound carries the behaviour (fast breathing in a panic attack), the fixed audio line describes it the same way in every clip; for the post option, lay one continuous breathing track that follows the arc's intensity.

Resolve how-tos: `references/troubleshooting.md` § Resolve.

### Step 9: Variants

Reuse the clip plan, scene plate, prop sheets, style card and prompt skeleton. Change only the studied variable: a new behaviour script for a control, or a new character for a demographic variant. A new character is built from scratch (Step 4) into the same scene plate.

## Golden rules

1. **One scene plate and one reference per character, forever.** Every end frame and repair is built against them.
2. **Build each character from scratch:** Soul Cinema face, then added into the scene plate. Never derive one person from another person's image.
3. **Start frames are the reviewed end-frame pictures (preferred), or else come from the raw generator download only,** never from interpolated, upscaled, graded or exported files, and are corrected by region against the references before reuse.
4. **Every clip gets a start frame and an end frame.** Images go in the start/end frame slots, not reference slots, because a reference slot lets the model rebuild the shot. End frames are built from the opening frame and the reference sheets, never from a generated frame, are measured before use, and show the mouth closed.
5. **The prompt never contradicts the frames.** Say "the monitor stays as it is in the first frame" rather than stating numbers, describe the starting pose exactly as the frame shows it, and describe the whole movement to the end pose as the end frame shows it, finished about two seconds before the end: a prompt that asks for less movement than the two pictures need makes the clip jump into its end frame.
6. **Describe hands by screen side and by the prop they carry:** "the hand on the right side of the frame (the hand with the oximeter clip)". Never write "his right hand", because models resolve left and right inconsistently. By default one hand moves and the other stays still. When the behaviour needs both hands (gripping the table edge), keep hand props on one hand and describe what each hand does by screen side.
7. **The camera never moves, and the prompt never mentions movement.** Words like "handheld", "drift", "push-in" and "close-up" are permissions to move.
8. **Restraint by vocabulary, scaled to the purpose.** Models exaggerate motion, so actions are "slow", "small", "with still pauses between". For training videos, where signs must be recognisable, use "clearly", "visibly" and "noticeably faster", but still never "violent", "thrashing" or "screaming".
9. **Measure, don't eyeball:** run `analyze_clips.py` on every batch, measure every end frame before it is used, and check garment and bedding crops after the first 3–4 clips before generating the rest.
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
- `references/end-frame-review.md`: the by-eye checklist for end-frame candidates, what to do when none passes, and pose wording that fails.
- `references/qc-checklist.md`: per-clip checklist and metric thresholds.
- `references/troubleshooting.md`: every failure seen, its cause and fix; Resolve how-tos.
- `assets/project-template.md`: the project card filled in during intake.
- `scripts/new_project.py`: creates the multi-video folder tree, tools and project card.
- `scripts/hf_batch.py` / `scripts/hf_batch.ps1`: runs N Higgsfield jobs in parallel, downloads the results, makes a contact sheet. Use the `.ps1` on Windows: the Microsoft Store Python can't see the npm-installed CLI.
- `scripts/contact_sheet.py`: tiles images side by side to compare candidates.
- `scripts/extract_frame.py`: last (or first) frame of a clip to PNG.
- `scripts/analyze_clips.py`: sharpness, saturation, brightness, size, fps and dark dips per clip, plus a face contact sheet against the reference.
- `scripts/ssim_check.py`: structural similarity between a clip's first and last frames and the start and end frames it was given, with an optional unrelated-frame baseline.
- `scripts/jump_check.py`: flags a clip that holds another pose and jumps to its end frame in the last frames.
- `scripts/fix_clips.py`: batch per-clip grades, frame rate, size, joined output.
- `scripts/check_end_frame.py`: face-and-neck texture of the start frame and each end-frame candidate against the character reference, plus a side-by-side sheet.
- `scripts/register_frame.py`: aligns an image-editor frame to the opening frame at the video size (scale and shift per axis from the static room) and rejects it when the room is not in place.
- `scripts/anchor_frame.py`: the main frame tool. Builds the static mask from clips; measures a frame against the opening frame and the references; corrects it by region (room restored from the opening frame, face detail to the reference, garment colour and pattern matched). Used on every end frame and every start frame.
- `scripts/normalize_frame.py`: the simpler fallback: saturation back to clip 1's, and face-only softening of skin and hair detail to the reference's texture.
- `scripts/assemble.py`: frame-exact joins, per-clip grade to clip 1, loudness matching, brightness ramps into the joins; writes a plan JSON.
- `scripts/rife_interpolate.py`: 2×/4×/8× RIFE on a finished master outside the Flowframes GUI; resumable.
- `scripts/splice_120fps.py`: replaces single remade clips inside an existing interpolated file.
- `scripts/grade_120fps.py`: applies an `assemble.py` grade plan to the interpolated file directly.
- `scripts/room_sound.py`: one looped room-sound bed for the whole video, with the speech of the speaking clips kept.
- `scripts/drop_dark_frames.py`: detect and cut an exposure dip near a given time.
- `scripts/windows/`: drag-and-drop `Extract Last Frame.bat` and `Join Clips.bat` for the project tree.

Commands in the references show `hf_batch.py`. On Windows, run `hf_batch.ps1` with the same options (`-Model`, `-PromptFile`, `-Image a,b`, `-Param k=v,k=v`, `-Count`, `-Out`, `-Tag`, `-Sheet`).

All scripts need Python 3 and ffmpeg. They find ffmpeg from `--ffmpeg`, the `FFMPEG` environment variable, `PATH`, or a Flowframes install. `analyze_clips.py`, `anchor_frame.py`, `ssim_check.py`, `check_end_frame.py`, `normalize_frame.py`, `jump_check.py`, `room_sound.py` and `assemble.py` also need `pip install numpy pillow`; `rife_interpolate.py` and `splice_120fps.py` need rife-ncnn-vulkan (bundled with Flowframes). `hf_batch.py` needs the Higgsfield CLI.
