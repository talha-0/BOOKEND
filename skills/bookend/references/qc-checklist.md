# Quality-control checklist

## Before generating a clip

- [ ] Start frame is the true last frame of the RAW previous download (not RIFE, upscaled, graded or exported). Check it exists and matches the clip's final video frame, not a frame or two before it.
- [ ] Start and end frames are exactly 1920×1080 (Nano Banana frames centre-cropped first).
- [ ] Start frame face still matches the reference (side by side). If not, see troubleshooting § Identity drift.
- [ ] End frame:
  - face matches the reference: `check_end_frame.py` texture between about 0.8 and 1.3×, and the side-by-side sheet shows the same face shape, eyes, hairline, hair pattern and neck lines (older faces drift most: Wan and Nano Banana deepen wrinkles and redraw hair)
  - start frame texture checked too: Wan adds skin texture over a clip, so its last frame can be 1.5–2× the reference; soften the face with `normalize_frame.py --face --face-ref --cap-sharpness 1.3` before using it (the cap also stops whole-frame sharpness compounding from clip to clip)
  - every prop present once, on its planned screen side, matching its prop sheet
  - screens show realistic values
  - framing identical to the start frame
  - soft colours
- [ ] Images are in the start-frame and end-frame slots, not reference slots.

## First and last frame check (after generating)

Compare the clip's first frame with the supplied start frame, and its last frame with the supplied end frame, at full size and with a score: ffmpeg's `ssim` filter, scaled to 1920×1080.
- **Start:** expect about 0.97 or more.
- **End:** expect about 0.90 or more; the generator approximates the end frame.
- **For scale:** two different poses in the same room score about 0.75.

Read the screens at full size; thumbnails hide changed digits.
- [ ] Prompt start pose matches the start frame; prompt ending matches the end frame; no screen numbers in the clip prompt.
- [ ] Style card wording, camera lock and prop lock sentences copied verbatim; duration matches the generator.

## After generating (scrub the whole clip)

- [ ] Camera: no pan, zoom, push-in or reframe, including at frame 1.
- [ ] Face: same person at the start, middle and end.
- [ ] Props: each stays in place through every reach and grab; none duplicates or vanishes; attached props survive any hand pass near them.
- [ ] Hands: only the intended hand moves.
- [ ] Screens: readable, with realistic values (in the ICU example, no SpO2 in the 70s, no HR above 200).
- [ ] Room: window light, clocks, reflections, liquids and steam unchanged from the start frame.
- [ ] First second: no dark exposure fade-in.
- [ ] Motion: small and slow, with no fast jumps (e.g. hand from forehead to chin in under 0.5 s); actions spread across the clip, not all in the first few seconds.
- [ ] Speech: delivered as planned (e.g. whispered, not spoken aloud).
- [ ] Ending pose matches the plan, so the next clip can start from it.
- [ ] The clip glides into its end frame: `scripts/jump_check.py` reports no jump in the last frames (play the last second once as well).

If one item fails on an otherwise good clip, re-roll with a new seed first. Change the prompt only if it fails twice.

## Measured checks (`scripts/analyze_clips.py`)

| Metric | How | Flag when |
| --- | --- | --- |
| Sharpness | variance of the Laplacian, vs the first clip | > 2× (re-check), > 3× (regenerate) |
| Saturation | mean HSV saturation, vs the first clip | > 1.15× |
| Brightness | mean pixel value, vs the first clip | beyond ±10% (watch closely with night styles) |
| Dark dip | per-frame brightness drops ≥ 5% below the clip's normal | any (cut with `drop_dark_frames.py`) |
| Size / fps | from ffmpeg | not the planned size, or fps differs between clips |
| Identity | contact sheet of faces at the start, middle and end of each clip, next to the reference | any visible change in face shape, hair, facial hair, skin tone |

Gradual drift is invisible from one clip to the next. Read the trend down the table, not just each row.

## Reference images (scene, character, props)

- [ ] Scene plate: camera and framing as the scene card; nothing left of a person; room for hand movements.
- [ ] Character reference: the face matches the chosen Soul face; the scene is unchanged from the plate; hands and body fit the person; props on the planned side; natural colours.
- [ ] Prop sheets: every view the same object; as-worn views match the reference; no brands or stray text.
- [ ] Garment sheet: the pattern has the same scale, strength and colour in every view; the colour patch matches the reference.

## End frames (before any clip is generated)

- [ ] Built from the opening frame, the character reference, the garment sheet and a prop sheet; never from a generated frame.
- [ ] Mouth closed, lips together.
- [ ] Cropped to exactly the video size.
- [ ] Measured with `anchor_frame.py --measure`, then matched to the opening frame; before-and-after numbers kept.

## After the first 3–4 clips (before generating the rest)

- [ ] Garment crops (chest and a sleeve) against the opening frame: pattern colour, weight and scale unchanged.
- [ ] Bedding and other soft textures: not harder or sharper than in the opening frame.
- [ ] The start-frame correction log shows face detail returned to about 1.05× of the reference at every boundary.
