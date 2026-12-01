# Styles

Contents: 1. The style card · 2. Presets · 3. Changing style · 4. Words that cause drift

## 1. The style card

A style card is a short block of wording saved in the project card. It's pasted unchanged into every scene, character, end-frame and clip prompt, which is what keeps hundreds of images looking like one film. Fill these fields:

| Field | Example (soft documentary) |
| --- | --- |
| Realism | Realistic, documentary-style photograph; natural skin texture |
| Light | Soft, even frontal light with gentle fill; face, eyes and hands fully lit with catchlights; the room behind slightly dimmer |
| Time of day | Unspecified indoor light |
| Colour | Natural soft colours, neutral true-to-life skin tones, gentle contrast |
| Lens and focus | 35–50 mm, no distortion; face sharp, background slightly soft |
| Mood words | Quiet, clinical, observational |
| Anti-creep words (always) | soft natural detail, no oversaturation, no sharpening; for faces: skin and hair texture as in the reference, no deeper or extra lines |
| Negatives | dark face, face in shadow, underexposed, harsh shadows, cartoon, distorted hands, extra fingers, warped equipment, text, logos, watermark, oversharpened, oversaturated |

The anti-creep words stay in every prompt whatever the style, because chained clips sharpen and saturate a little each time.

## 2. Presets

### A. Soft documentary (the ICU project's look)

> Realistic medical documentary photograph. Soft, even frontal light with gentle fill; the face, eyes and hands fully lit with catchlights; neutral true-to-life skin tones; the room behind slightly dimmer. 35–50 mm lens, no distortion. Natural soft colours, soft natural detail, realistic skin texture, gentle contrast, no oversaturation, no sharpening.

Best for long chains. It is the most stable style.

### B. Night-time clinical

From the user's own night-time ICU prompt:

> Nighttime ICU. Dim ambient room, cool bluish glow from the monitor, a soft overhead light. Realistic, medically accurate, documentary-style photograph, natural skin texture, sharp focus on the face, shallow depth of field.

For long chains, add a soft key on the face ("the face stays clearly lit by the soft overhead light") and the anti-creep words. Dim frames get darker over chained clips. Check brightness with `analyze_clips.py` after the first two clips.

### C. Cinematic film (warm)

> Cinematic film still, photoreal. Soft warm key light from one side with gentle fill, natural skin texture, 50 mm lens, background softly out of focus. Natural colours, soft natural detail, no oversaturation, no sharpening.

Warmth belongs in the **light** ("soft warm key light", "warm lamp light"). Described the same way in every prompt, it stays put. What creeps is grading language ("cinematic colour grade", "teal and orange", "vivid"), so keep that out and do any final grade in post. Avoid "film grain" and "high contrast" for chained clips: both compound. A wide 2.39:1 frame is a crop in post; generate 16:9.

### D. Bright daylight

> Realistic photograph in bright, soft daylight from a window on one side, with gentle fill so the face is evenly lit. Clean natural colours, neutral white balance, soft natural detail, no oversaturation, no sharpening.

Good for homes, offices and wards by day.

### E. Stylised (illustration or 3D)

> {Art style, e.g. "soft 3D animation look" / "painterly illustration"}, consistent flat lighting on the face and hands, simple shading, clean shapes, limited palette.

Characters drift less in simple styles, but text and readable screens are harder. Make the prop sheets in the same style.

## 3. Changing style

- **Between projects:** pick a new preset or card in Step 1. Nothing else changes in the method.
- **Mid-project:** the scene plate, character references, turnaround and prop sheets carry the old look, and mixing looks shows. Rebuild them in the new style (scene, then characters into it, then props), then continue the clips from a new start frame. Tell the user before switching.
- **Small tweak to an approved look mid-project (e.g. slightly warmer):** do it in post on all clips, not in the prompts, so the references stay valid.

## 4. Words that cause drift

| Word or phrase | What it does in a chain |
| --- | --- |
| handheld, drift, micro-movement, push-in, close-up, dolly | the camera moves or reframes |
| sharp, crisp, ultra-detailed, 8K, HDR | sharpness creep, halos |
| vibrant, vivid, saturated, "cinematic colour grade", teal and orange | saturation creep (warm *light* described the same way each time is fine) |
| dark, moody, low-key, noir | frames darken clip by clip; faces disappear |
| film grain, noise | grain compounds into mush |
| dramatic, intense, terrified, screaming | exaggerated, horror-like motion |
