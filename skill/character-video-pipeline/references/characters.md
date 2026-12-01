# Characters

Contents: 1. Detail sheet · 2. Prompt template · 3. Worked example · 4. Soul Cinema, 4 generations · 5. Choosing 1 of 4 · 6. Face crop · 7. Adding the person to the scene · 8. Fixes · 9. Turnaround sheet · 10. Opening frame per video · 11. Variants · 12. What goes wrong

The workflow: detail questions, then prompt, then Soul Cinema (face), then face crop, then Nano Banana adds the person into the saved scene plate, then fixes only if needed, then a turnaround sheet. Every character is built from scratch this way, even a variant of an existing one.

## 1. Detail sheet

Fill this from intake § 4 and save it in the project card under the character's name:

| Field | Example |
| --- | --- |
| Name / folder | `woman` |
| Role and condition | ICU patient; delirium in V2, calm in V4 |
| Sex, age | woman, early 60s |
| Build | average |
| Skin tone | fair |
| Hair | short grey, cut above the ears, slightly flattened against the pillow |
| Facial hair | none |
| Features | freckles on the forehead; no makeup, no jewellery |
| Clothing | pale grey-white hospital gown with a faint pattern and a button placket |
| Baseline expression and gaze | calm, neutral, eyes open, looking toward the camera |
| Skin details | none (sweat and pallor added per clip by the behaviour arc) |
| Reference pose | both hands resting on the blanket |
| Props on the body | oximeter on the index finger of the hand on the right side of the frame; IV and wristband on that forearm; cannula; ECG pads at the collar |

## 2. Prompt template

Fill from the detail sheet, the scene card and the style card. Keep the order: who and where, camera, state, look, details, background, light.

```
A photorealistic front-view image of {who: e.g. "a woman in her early 60s with fair skin and an average build"} {where: e.g. "lying in an ICU hospital bed"}{, {condition}}. The camera is {camera from the scene card}, framed {framing}{, {position details}}.

{Expression and gaze as physics, e.g. "eyes wide and unfocused, gaze drifting past the camera, brow furrowed, mouth slightly open"}. {Pose and hands, by screen side}. {Skin and hair details}.

Details: {clothing}, {each prop with its exact place}. Behind the {person}, {background from the scene card, with focus}.

Lighting: {style card light}. {Style card realism and focus}. No text, no watermarks.
```

Describe people by visible features and age in decades. Describe expressions as what the face does (eyes, brows, lips), not as labels.

## 3. Worked example (the user's own ICU prompt)

```
A photorealistic front-view image of an adult patient in their 60s lying in an ICU hospital bed, experiencing hyperactive delirium. The camera is at eye level, directly facing the patient, framed from mid-chest up with the head of the bed raised about 30 degrees.

The patient looks confused and frightened: eyes wide and unfocused, gaze drifting past the camera as if seeing something that isn't there, brow furrowed, mouth slightly open. One hand is lifted and fumbling near the nasal cannula tubing, as if trying to pull it off. Light sheen of sweat on the forehead, disheveled grey hair, pale skin with mild under-eye shadows.

Details: light blue patterned hospital gown, nasal cannula, a pulse oximeter clip on one finger, an IV line taped to the forearm, ECG leads visible at the gown collar, white patient ID wristband, raised side rails. Behind the patient, slightly out of focus: a bedside vital-signs monitor glowing with green and yellow waveforms, an IV pole with a fluid bag, beige curtains.

Lighting: nighttime ICU. Dim ambient room, cool bluish glow from the monitor, a soft overhead light. Realistic, medically accurate, documentary-style photograph, natural skin texture, sharp focus on the face, shallow depth of field. No text, no watermarks.
```

How it maps to the template, and what to tighten for a long chain:
- "an adult patient in their 60s": add **sex, build, skin tone, hair specifics** (intake 4b–4c), so variants are matched on purpose and the face is reproducible.
- "One hand … fumbling": name the hand by **screen side** and give it the props ("the hand on the right side of the frame, with the oximeter clip on its index finger").
- "a pulse oximeter clip on one finger": fix **which finger of which hand**. Wristband and IV go on that same forearm.
- The night lighting is style preset B. Add "the face stays clearly lit by the soft overhead light", plus the anti-creep words.

A second example, seated at home (a training video):

```
A photorealistic front-view image of a man in his 70s with fair skin, an average build, short neat grey hair and a trimmed white moustache, sitting at a plain wooden kitchen table at home. The camera is across the table, just above eye level, framed from the waist up with the table edge and tabletop in frame.

Calm neutral expression: eyes open, looking toward the camera, brows relaxed, mouth closed. Both forearms rest on the table; the hand on the right side of the frame lies loosely beside a white ceramic mug of tea, about two-thirds full, with no steam; the hand on the left side of the frame lies flat on the table.

Details: a plain grey cardigan over a pale blue collared shirt, sleeves at the wrists; a simple wristwatch on the wrist on the left side of the frame. Behind him, softly out of focus: kitchen counter and cabinets, a window with a net curtain.

Lighting: soft warm key light from the window side with gentle fill; face and hands fully lit with catchlights. Cinematic film still, photoreal, natural skin texture, 50 mm lens, natural soft colours, soft natural detail, no oversaturation, no sharpening. No text, no watermarks.
```

## 4. Soul Cinema, 4 generations

Soul Cinema (`soul_cinematic`, 16:9, 2k) gives the most natural faces. At this stage the face matters. Room and props come from the scene plate later, so imperfect props here are fine.

CLI: `python scripts/hf_batch.py soul_cinematic --prompt-file character_woman.txt --count 4 --param aspect_ratio=16:9 --param quality=2k --out 00_shared/characters/woman/_candidates/soul --tag soul --sheet` (about 0.12 credits each).

Windows: `.\scripts\hf_batch.ps1 -Model soul_cinematic -PromptFile character_woman.txt -Count 4 -Param aspect_ratio=16:9,quality=2k -Out 00_shared\characters\woman\_candidates\soul -Tag soul -Sheet`

Negative words (where supported): `dark face, face in shadow, underexposed, harsh shadows, eyes closed, sleeping, smiling, blood, wounds, horror makeup, cartoon, distorted hands, extra fingers, text, logos, watermark, oversharpened, oversaturated`.

## 5. Choosing 1 of 4

Score on face first. It's the only thing carried forward:

| Check | Why it matters |
| --- | --- |
| Face clear, well lit, natural, distinctive enough to recognise | Every later frame is matched to it |
| Matches the detail sheet (age, hair, skin, build) | Variants must differ only as planned |
| Expression not exaggerated (no bug eyes, no grimace) | Exaggeration carries into the reference |
| No artefacts on the face or hair | They become features |

Reject outright: wrong age or look, face in shadow, odd artefacts near the ears or mouth. If none passes, adjust the prompt and generate 4 more. Don't rescue a weak face. Zoom on faces before deciding: build a strip with `scripts/contact_sheet.py`.

## 6. Face crop

Crop the chosen still to head and shoulders, with no room and no bed visible if possible:

```
ffmpeg -i soul_4.png -vf "crop=W:H:X:Y" face.png
```

Pick `X Y W H` by looking at the image (roughly 1.2× the head's width, from the top of the hair to just below the collar). Why: when Nano Banana gets the whole Soul still as a second image, it copies that still's room and camera angle instead of keeping the scene plate. With only a face, it can only take identity from it.

## 7. Adding the person to the scene (Nano Banana Pro)

Images: (1) `00_shared/scene/scene.png`, (2) the face crop, then optionally (3+) prop sheets.

```
The first image is the scene: keep it exactly, with the same camera position and angle, framing, {furniture}, {screens with values} and the lighting and colours. The second image is a close-up portrait used only for the person's face and hair; ignore its background, angle, lighting and expression.{ The other images are reference sheets for the props; each prop must match its sheet.}

Add one {person noun} {position, e.g. "lying in the bed"}: the {person} from the second image, with exactly {their} face, {hair} and {skin tone} skin. {Age, build}, with {hands description that fits the person, e.g. "slender, feminine hands and forearms with natural older skin"}. {Position details, e.g. "Her head rests against the pillow, she is framed from the waist up, and the white blanket covers her lower body."} {Reference pose}. {Baseline expression as physics}.

{Pronoun} wears {clothing}; {each prop with its exact place by screen side}. {Negatives from the detail sheet, e.g. "No makeup, no jewellery, no rings."} Face and hands fully and evenly lit with catchlights in both eyes. {Style card realism}, natural soft colours, soft natural detail, realistic skin texture, no oversaturation, no sharpening, no text.
```

Generate 4 (`hf_batch.py nano_banana_pro --image scene.png --image face.png …`; on Windows `hf_batch.ps1 -Model nano_banana_pro -Image scene.png,face.png …`). Pick using:
- **Scene unchanged:** compare side by side with the empty plate (camera, rails, screens, curtain). The pillow may shift a little under a head.
- **Face matches the crop:** compare head crops side by side.
- **Hands and body fit the person:** no borrowed hands.
- **Props:** each one once, on the planned hand by screen side. Wristband and IV on the oximeter hand's forearm, if that's the plan.
- **Colours as the style card:** reject casts the style doesn't call for (e.g. teal or lavender in a neutral style; warm light is right in a warm style).

Save as `00_shared/characters/<name>/ref.png`, and keep the face crop beside it as `face.png`.

## 8. Fixes (only if needed)

Upload the chosen image, plus the relevant prop sheet when the fix is a prop:

```
Change only: {one or two changes, e.g. "move the white wristband to the wrist of the hand on the right side of the frame" / "make the ECG leads short, ending at the pads"}. Keep {pronoun} face, expression, hair, skin tone, build, pose, framing, lighting, colours and the room exactly the same.
```

After each pass, compare the face with the previous version. If it shifted, discard the pass and retry with fewer changes.

## 9. Turnaround sheet (Nano Banana Pro)

Upload the reference:

```
Create a character reference sheet of the {person} in this image, on a plain light grey background, photorealistic, the same person in every view: identical face, hair, {facial hair}, skin tone, build and {clothing}{, with the {props on the body}}. Same soft, even studio lighting in every view. Arrange in a clean grid with small labels:
1. Front view, head and shoulders, neutral expression
2. Three-quarter view left, head and shoulders
3. Three-quarter view right, head and shoulders
4. Left profile
5. Right profile
6. Close-up of the face, front, {expression from the arc's peak, as physics}
7. Close-up of the face, front, {expression from the arc's end, as physics}
8. Both hands, palms down and palms up, {with the props on the planned hand}
No text other than the view labels. Natural colours, no sharpening.
```

Check every panel against the reference (face shape, hairline, skin tone, ears) and regenerate panels that differ. Use the expression close-ups when writing end frames, and the hands panel when props drift.

## 9b. Garment sheet (image editor)

Make one for every character once the reference is approved. Crop the garment from the reference (a square around the chest and one sleeve) and upload (1) the reference and (2) that crop:

```
Create a garment reference sheet of the {garment} in these images, matching it exactly: the same {fabric} with the same {pattern, size and spacing}, the same {colour} (not {the colours it tends to drift to}), the same {neckline, fastening, sleeves}. Plain white background, photorealistic studio lighting, natural colours, true-to-life fabric detail, no sharpening, no oversaturation. Layout with small labels:
Top row: the garment laid flat, front and back; then worn on a plain grey mannequin torso, front, three-quarter and side views; then as worn by a person in the scene's pose, seen from the camera's position.
Bottom row: a large close-up swatch of the fabric at true scale showing the pattern and weave clearly; a close-up of the neckline and fastening; a close-up of a sleeve hem; and a plain colour patch of the fabric's base colour.
Consistent pattern scale and colour in every view, no logos, no readable text other than the short labels.
```

Check that the pattern has the same scale and strength in every view and that the colour patch matches the reference. The sheet is image 3 of every end frame. A fine printed pattern is the hardest thing for the video generator to hold: if the study does not need one, choose a plain or boldly patterned garment.

## 10. Opening frame per video

When one reference serves several behaviour versions, make each video's first start frame from it with an end-frame-style prompt (prompt-templates § End frame). Base it on the reference and describe that video's opening pose and expression (e.g. hand raised near the temple, worried, for the delirium version; hands resting, calm, for the control). Save it as `<video>/02_frames/start/start_0s.png`.

## 11. Variants

- A demographic variant (different sex, age, skin tone) is a **new character**. Run sections 1–9 again from scratch into the same scene plate, with the same prop sheets and the same style card.
- Hold constant: scene plate, camera, props and their placement, clothing type, style, and the clip plan. Change only the planned variable.
- Avoid stereotyped props, clothing or expressions. Describe people by visible features.
- Check each variant's clips with `analyze_clips.py`, so quality differences don't confound the comparison.

## 12. What goes wrong

| Symptom | Cause | Fix |
| --- | --- | --- |
| New character has the old character's hands or body | Built by editing the other character's image | Build from scratch: Soul face, then into the empty scene plate |
| Result has the Soul still's room and angle, not the scene plate | Whole Soul still passed as the second image | Pass a head-and-shoulders crop only, and say "used only for the face and hair" |
| Colour cast (teal, lavender) on clothes or skin | Model variance | Pick another candidate; don't fix colour in Nano Banana |
| Props on the wrong wrist or duplicated | Placement not stated by screen side | State each prop's screen side; pick the candidate that's right; fix one prop per pass |
| Expression too strong in the reference | Soul face expression carried over | Ask for a calm neutral expression; the arc adds emotion per clip |
