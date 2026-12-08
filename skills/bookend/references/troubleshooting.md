# Troubleshooting

Contents: 1. Clip failures · 2. Reference-image failures · 3. Identity drift recovery · 4. Resolve how-tos · 5. Tool and script errors

## 1. Clip failures

| Symptom | Cause | Fix |
| --- | --- | --- |
| Camera pans, drifts or zooms | "handheld", "micro-movement", "drift", "close-up", "push-in" in the prompt | Remove all movement words; camera lock verbatim; re-roll; add handheld feel in the editor if wanted |
| Frame 1 isn't the supplied image (head higher, tighter framing) | Image loaded as a reference, or `<<<image_n>>>` legend used; prompt contradicts the image | Use the start-frame slot (Higgsfield web app: the Frames tab); drop the legend; make the prompt describe the frame exactly |
| Screen numbers change at the start | Prompt states numbers different from the frame | "The display stays as it is in the first frame"; fix numbers in the frames instead |
| Hand prop disappears mid-clip | Fingers spread or open during a reach or grab | Prop lock sentence; sideways reach at chest height; clipped finger stays curled; pinch with thumb and middle finger; re-roll |
| Wrong hand moves; a second prop appears | "right hand" is ambiguous (the person's right = screen left) | "the hand on the right side of the frame (the hand with the {prop})"; "the other hand stays still"; "only one {prop}" |
| Attached props (leads, tubing, glasses) vanish | A hand passes near them | Lock sentence for each; fidget "below the {prop} without touching it"; "one light tug, it stays on" |
| Face slowly becomes someone else | Chained last frames copy errors forward | Start + end frames, with the end frame rebuilt from the reference; see § 3 |
| Crunchy skin, halos, rising saturation, colour shifts | Processed frames fed back in; style words like "sharp", "vivid" | Raw frames only; anti-creep words; grade or blur in post |
| Impossible screen values | Digits rendered loosely; drift | Set values in every end frame; fix the start frame before generating |
| Dark fade-in in the first ~1 s | Generator exposure ramp | `drop_dark_frames.py --at <seconds>`, or trim the first second in the editor |
| Frames get darker clip by clip | Dark or night style | Keep a soft key on the face; brightness check after 2 clips; lighten end frames |
| ffmpeg join fails: "parameters do not match", e.g. 1926×1074 | A clip came out at an odd size | Scale all clips to the planned size (the scripts do); set the Resolve timeline to match |
| Last-frame extraction writes nothing, or a frame 2–3 frames before the end | A seek to "0.1 s before the end": with sound on, the audio runs past the last video frame (e.g. 900 frames in a 30.07 s file), and `-frames:v 1` takes the first frame after the seek point | Use `extract_frame.py` (decodes the last 1.5 s and keeps the final frame); check the file exists. If a clip was already started from an early frame, trim the previous clip to that frame when joining |
| The clip's first or last frame looks slightly zoomed or cropped against the supplied frame | Nano Banana's "16:9" (2752×1536) is wider than 16:9; Wan centre-crops it | Centre-crop every Nano Banana frame to 1920×1080 before using it (SKILL.md Step 6) |
| Monitor digits change during a clip (HR or BP jumps to impossible values) | Wan animates screen text; adding "the numbers never change" to the prompt made it worse (SpO2 fell into the 70s) | Re-roll the clip; accept plausible movement; patch the screen in post only if the digits must be exact |
| The clip holds its start pose (or another pose) and jumps to the end frame in its last two frames | The prompt describes a smaller or different movement than the start and end pictures require, so the generator follows the prompt and then has to land on the picture | `scripts/jump_check.py` finds it. Rewrite the prompt from the two pictures: name the final pose, describe the whole movement, say it is finished about two seconds before the end. A plain re-roll usually jumps again |
| The room sound changes at every join (beep in one clip, hum or silence in the next, one clip much louder) | The generator invents the sound per clip | `scripts/room_sound.py`: one looped bed for the whole video, speech kept from the speaking clips |
| A short flicker or brightness jump at a join | Wan's exposure differs between clips (up to 8%) | `assemble.py` eases brightness over the last second before each join that steps more than 1% |
| The person looks older, crunchier or like someone else after a few clips (deeper wrinkles, freckle patterns, different hair strands, neck lines) | Wan adds skin texture over each clip, and its last frame becomes the next start frame; Nano Banana redraws skin and hair | `check_end_frame.py` on the start frame and every candidate; `normalize_frame.py --face --face-ref` softens only the face toward the reference's texture; skin-texture sentence in the end-frame and clip prompts. Don't blur the whole frame: it makes everything soft and the face still looks different |
| Saturation creeps up across clips | Nano Banana end frames are more saturated than the video | `normalize_frame.py` on every start and end frame, against clip 1's first frame; grade in `assemble.py` |
| Flowframes: "Total Number Of Frames: 0", then "Frame extraction failed! Extracted N frames" | Flowframes 1.36 cannot count frames in a long assembled file (short clips work; restarting doesn't help) | `rife_interpolate.py` runs the same RIFE engine from the command line |
| 120 fps file ends 0.5–1 s before its audio (frame count short of factor × input frames) | `-shortest` when muxing copied audio onto the interpolated frames stops the video early | `rife_interpolate.py` no longer uses `-shortest` and checks the frame count before deleting frames. For a file already cut: interpolate the last ~25 master frames the same way, keep the frames after the cut, encode them with the same settings and append with the concat demuxer (`-c copy`), then remux the audio |
| Action all in the first seconds, then frozen | Too few beats or no pacing words | "spread evenly across the full 30 seconds, with still pauses between them"; 6–10 beats for 30 s |
| Motion too big, horror-like | The model amplifies motion | "slow", "small", "brief", "a few centimetres"; body anchored; reach sideways, never toward the lens |
| Every clip ends the same | "Settles back" endings | Ending-pose rotation (behaviour-library § 3) |
| Clip capped at 15 s | Seedance 2.0 limit | 15 s clips (twice as many), or Wan 3.0 for 30 s |
| "NSFW / credits refunded" on medical images | False positive | Ignore; generate again |
| Export at the wrong frame rate | Resolve timeline rate set before import (often 24) | New timeline with "Use Project Settings" off and the right rate; or `fix_clips.py --fps` |

## 2. Reference-image failures

| Symptom | Cause | Fix |
| --- | --- | --- |
| New character has the old character's hands or body | Built by editing another character's image | Build from scratch: Soul Cinema face, then into the empty scene plate (`characters.md`) |
| Nano Banana result has the Soul still's room and angle, not the scene plate | Whole Soul still passed as the second image | Pass a head-and-shoulders crop, "used only for the face and hair" |
| All Soul Cinema results are high-angle | Soul favours its own framing | Ignore: only the face is used; the scene plate sets the camera |
| Colour cast (teal, lavender) on clothes or skin | Model variance | Pick another candidate; don't fix colour in Nano Banana |
| Props on the wrong wrist, or extra props (e.g. big ECG patches from the Soul still) | Placement not stated by screen side; carried over from the face image | State each prop's side; tighter face crop; pick the right candidate; one prop fix per pass |
| Exaggerated expression in the reference | Soul face expression carried over | Ask for a calm neutral expression; the arc adds emotion per clip |
| Prop sheet views disagree | Too much on one sheet | Split into two sheets (angles; materials + internals); regenerate the sheet, not single panels |

## 3. Identity drift recovery

1. Run `analyze_clips.py --reference <ref.png>` on all clips. Open the contact sheet and find the last clip whose face still matches and whose sharpness is ≤ ~2× the first clip.
2. Extract its last frame (raw) as the new start. Keep the first good later clip's first frame as the final end anchor, so regenerated clips join the good later clips seamlessly.
3. Regenerate each clip in between with a start frame (the previous raw last frame) and an end frame (Nano Banana, rebuilt from the reference), following the original plan of actions and ending poses. If the last regenerated clip would start and end in the same pose, change the previous clip's ending.
4. Re-run `analyze_clips.py` on the assembled video.

Move replaced takes into `_takes/` with `_t1`, `_t2`… so only approved takes stay in the folders the tools read. If regeneration isn't possible, use a drift transition (prompt-templates § 5).

## 4. Resolve how-tos (free version)

- **Pages:** Shift+4 Edit, Shift+6 Color, Shift+8 Deliver.
- **Per-clip grade:** Color page, click the clip's thumbnail, then Primaries: Sat (50 = neutral); the Gamma wheel's first (white) number is master gamma (0 = neutral; −0.01 to −0.05 darkens midtones slightly).
- **Shot match:** right-click a good clip's viewer, Grab Still; select the other clip, right-click its thumbnail, Shot Match to This Clip.
- **Red/magenta cleanup:** Curves, Hue vs Sat; click the red and magenta points and drag down slightly.
- **Soften over-sharpening:** Blur palette (water-drop icon), Radius linked; 0.50 is neutral, 0.51–0.59 increasingly soft.
- **Copy a grade:** select the graded clip, Ctrl+C; select the next, Ctrl+V.
- **Cut a glitch:** Edit page, arrow keys to step frames, Ctrl+B to split, select the piece, right-click, Ripple Delete; optional 6-frame cross-dissolve.
- **Frame rate:** File, Project Settings, Master Settings, Timeline frame rate. It's locked once clips are on a timeline; make a new timeline with Use Project Settings unticked.
- **Render separate clips:** Deliver, Render: Individual clips; File tab, Filename uses: Source name; Add to Render Queue, Render All. Switch to Single clip for the joined video.

Example grades from the original drifted ICU video (anchored clips need far less): Sat fell from 50 to 35, gamma from 0.00 to −0.05, and blur from 0.50 to 0.59 across 0–285 s, in small steps per clip. `fix_clips.py --grades` takes the same numbers.

## 5. Tool and script errors

- **"python is not recognized":** try `py`, or install Python from the Microsoft Store (no admin rights needed).
- **"Could not find ffmpeg":** pass `--ffmpeg "C:\path\to\ffmpeg.exe"` or set the `FFMPEG` environment variable.
- **"No module named numpy/PIL":** `pip install numpy pillow` (only `analyze_clips.py` needs them).
- **Output is 30 fps but the clips were 120 fps:** `fix_clips.py` uses `--fps` (default 30); pass `--fps 120` to keep the original rate.
- **Script finds no clips:** run it in the clips' folder or pass the folder; clip names must contain `<start>-<end>s`.
- **Higgsfield "No workspace selected":** `higgsfield workspace list`, then `higgsfield workspace set <id>`.
- **Higgsfield "Session expired" / not authenticated:** the user runs `higgsfield auth login`.
- **A file won't move ("being used by another process"):** it's open in Excel, a player or Explorer. Ask the user to close it and retry.
- **.bat tool jumps to the wrong place or says a label is missing:** the file has LF line endings; save it with CRLF.
