# Scene plate

Contents: 1. Why an empty scene first · 2. Scene card · 3. From text · 4. From an existing frame · 5. Choosing 1 of 4 · 6. Saving and reuse

## 1. Why an empty scene first

The scene plate is the room with nobody in it. Every character is added into this one image. That way all characters and variants share exactly the same room, camera, lens and light, and the only thing that differs between versions is the person. Building a new person by editing another person's image instead leaks the old body and hands into the new one.

## 2. Scene card

Write the answers from intake § 2 into the project card as a scene card:

- **Setting:** e.g. ICU bed bay, night or day
- **Camera:** framing (waist up), height and angle (straight on, just above eye level), lens (35–50 mm)
- **Furniture and fixed objects:** bed, rails, pillow, sheets, blanket, curtain, monitor, IV pole…
- **Screens:** what each shows (e.g. HR 112, SpO2 94%, BP 152/88 with waveforms)
- **Where the person will be:** e.g. lying on the bed, head on the pillow, head of the bed raised about 30°
- **Light:** from the style card

## 3. From text (Nano Banana Pro, or Soul Location for rooms)

```
A photorealistic {style card realism} image of an empty {setting}, with no people. The camera is {height and angle}, {lens}, framed {framing as if a person were {position}} so there is room for a person and their hand movements. {Furniture and fixed objects, with positions: e.g. "a hospital bed centred in frame with the head raised about 30 degrees, a cream pillow with thin blue stripes, pale blue sheets, a white blanket folded down over the lower half, metal side rails at both frame edges"}. {Screens: e.g. "behind the bed at the top centre, a vital-signs monitor showing HR 112, SpO2 94%, BP 152/88 with green, cyan and red waveforms"}. {Background: e.g. "beige privacy curtain on the right, wall equipment on the left"}.

{Style card light and colour}. Natural soft colours, soft natural detail, no oversaturation, no sharpening, no text other than the screen values, no watermark.
```

CLI: `python scripts/hf_batch.py nano_banana_pro --prompt-file scene.txt --count 4 --param aspect_ratio=16:9 --param resolution=2k --out 00_shared/scene/_candidates --tag scene --sheet`

Windows: `.\scripts\hf_batch.ps1 -Model nano_banana_pro -PromptFile scene.txt -Count 4 -Param aspect_ratio=16:9,resolution=2k -Out 00_shared\scene\_candidates -Tag scene -Sheet`

Include in the plate every object that sits in the room, even ones the person will pick up later (a mug on the table, with its fill level stated). The plate is never regenerated, so anything missing now has to be added later with Nano Banana.

## 4. From an existing frame (to match a video that already exists)

Upload the existing frame:

```
Remove the {person} completely so the {bed/chair} is empty, with no person in it. Show the {bed/chair} as it would look without them: {e.g. "the pillow with a slight dent where a head rested, the sheets, and the blanket folded down over the lower half"}.

Remove every item that belongs to the person too: {e.g. "no gown, no nasal cannula, no ECG leads, no pulse oximeter or its cable, no IV line, no wristband"}.

Keep everything else exactly the same: the camera position and angle, framing and lens, {furniture}, {screens with their values}, and the lighting and colours. Photorealistic, natural soft colours, soft natural detail, no oversaturation, no sharpening, no text.
```

This is how the ICU project's plate was made from the first video's reference frame. All 4 candidates came out clean.

## 5. Choosing 1 of 4

| Check | Why |
| --- | --- |
| Camera and framing exactly as the scene card (and as the existing video, if matching one) | It's locked for every clip of every video |
| Room for the person and their hand movements inside the frame | Hands leaving the frame lose props |
| Screens readable, values realistic | Fixed later only at a cost |
| Nothing of a person left behind (no gown, tubing, cables) | Leftovers turn into extra props |
| Light even where the face will be | Dark faces hide expressions |
| Soft colours, no over-sharpening | Creep starts here |
| No drifting elements (below) | They change on their own across clips |

Things that drift on their own:
- **Windows:** clouds, sun and outside light change between clips. Use a net curtain or frosted glass, or "the light through the window stays the same".
- **Clocks:** hands move or blur. Leave them out, or no hands.
- **Mirrors and glass:** reflections show things that change.
- **TVs and phones with lit screens.**
- **Steam and smoke.**
- **Busy patterns:** checks, prints and tiles shimmer.

Show the 4 side by side (`scripts/contact_sheet.py`) and let the user pick.

## 6. Saving and reuse

Save the chosen plate as `00_shared/scene/scene.png` and keep the other candidates in `00_shared/scene/_candidates/`. It's never regenerated mid-project. A new setting means a new project, or a second plate with its own name for a deliberate scene change.
