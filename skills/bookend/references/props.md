# Props and prop sheets

Contents: 1. Choosing props · 2. What a prop sheet shows · 3. Prompts · 4. Example prop lists · 5. Checking a sheet · 6. Using the sheets later

Video generators lose small objects first: a clip on a finger vanishes when the hand opens, or reappears on the other hand. A prop sheet shows the model, and you, what each prop looks like from every angle the video will show, what it's made of, and how it's built. End frames and repairs are then checked and rebuilt against it.

## 1. Choosing props

- Start from what the behaviour needs (things the hands touch), then what the setting needs to be believable.
- Keep small props few. Every small object is a chance to drift.
- Give every prop a fixed place, described by **screen side**: "on the index finger of the hand on the right side of the frame". Not "his right hand": models resolve left and right inconsistently.
- Put the props a hand interacts with on the hand that moves. Then that hand is named by its prop in every prompt ("the hand with the oximeter clip").
- Objects that sit in the room (a mug on the table) are part of the scene plate (scene.md). Their sheet is made from the plate's version, so it matches exactly.
- Liquids drift: fill levels change, steam comes and goes. Choose a still state and keep it in every frame ("tea about two-thirds full, no steam"). Avoid steam.

## 2. What a prop sheet shows

Each prop gets one sheet, or two if one gets crowded. In order of importance:

1. **Multiple angles** (most important): front, back, left side, right side, top, bottom where relevant, and two three-quarter views. Plus **as worn, held or attached**, seen from the camera's angle in the scene, with fingers curled and straight for anything on a hand. As hands move, the video shows the prop from changing angles, and this row is what keeps it the same object.
2. **Material breakdown:** each part shown separately with a short label naming the part and its material (plastic housing, silicone pad, braided cable…).
3. **Internals:** a clean cutaway or exploded view showing the inner parts and how they connect.

If detail suffers, split it: sheet A = angles + as-worn, sheet B = materials + internals.

Which parts each kind of prop needs:

| Kind | Example | Sheet |
| --- | --- | --- |
| Device, worn or handled | oximeter, watch, phone, hearing aid | angles + as-worn, materials, internals |
| Simple handled object | mug, glass, reading glasses, pen | angles + as-held, materials (no internals) |
| Worn soft item | wristband, cannula, scarf | angles + as-worn, materials |
| Fixed or background object | monitor, lamp, bed rail | angles only (a screen layout close-up for screens) |

## 3. Prompts (Nano Banana Pro)

Upload the scene plate or the character reference as a style and scale reference, so the prop matches the look and size it has in the video. For a prop already visible in a frame, upload that frame and say "matching the one in this image".

Full sheet:

```
Create a product reference sheet of {prop}, matching the one in this image (same colour, size and style), on a plain white background, photorealistic studio lighting, natural colours, no sharpening. Layout with small labels:
Top row — multiple angles: front, back, left side, right side, top, three-quarter view from the left and from the right{; and as worn or held: {as-worn views}}.
Middle row — material breakdown: each part shown separately with a short label naming the part and its material.
Bottom row — internals: a clean cutaway or exploded view showing the inner components and how they connect.
Accurate real-world design, consistent proportions and colour in every view, no brand names or logos.
```

Sheet A only (angles):

```
Create a multi-angle reference sheet of {prop}, matching the one in this image, on a plain white background, photorealistic studio lighting, natural colours. Show it from the front, back, left side, right side, top, bottom, and three-quarter views from the left and the right; then {as-worn views, e.g. "clipped on an index finger seen from above, from the side and from the front, with the finger straight and curled, the cable leading to the wrist"}. Same object, same proportions and colour in every view. Small view labels only, no brand names or logos.
```

Sheet B only (materials and internals):

```
Create a technical breakdown sheet of {prop}, matching the one in this image, on a plain white background, photorealistic, natural colours. Left half: material breakdown, each part shown separately with a short label naming the part and its material ({parts list}). Right half: a clean cutaway or exploded view showing {internals}. No brand names or logos.
```

CLI: `python scripts/hf_batch.py nano_banana_pro --prompt-file prop_oximeter.txt --image 00_shared/scene/scene.png --count 2 --param aspect_ratio=16:9 --param resolution=2k --out 00_shared/props/oximeter --tag sheet --sheet`

Windows: `.\scripts\hf_batch.ps1 -Model nano_banana_pro -PromptFile prop_oximeter.txt -Image 00_shared\scene\scene.png -Count 2 -Param aspect_ratio=16:9,resolution=2k -Out 00_shared\props\oximeter -Tag sheet -Sheet`

## 4. Example prop lists

Fill `{prop}`, the as-worn views, the parts and the internals from these. For a new setting, write a row in the same shape before generating.

### ICU patient (the original project)

| Prop | As worn / attached views | Parts and materials | Internals |
| --- | --- | --- | --- |
| Fingertip pulse oximeter clip | On an index finger from above, side and front; finger curled and straight; cable to the wrist | Grey/white ABS housing, soft silicone finger pads, hinge and spring, cable with strain relief and connector | Red/infrared LEDs one side, photodiode the other, spring hinge, wiring |
| Nasal cannula | On the face: front, three-quarter, profile; prongs in both nostrils; tubing over both ears; slider under the chin | Clear soft PVC tubing, two curved prongs, ear loops, bolo slider, oxygen connector | Tubing cross-section; how the prongs branch from one line |
| ECG electrode with lead | On the upper chest by the collar, front and angled; red and green leads | Foam/cloth backing, adhesive ring, gel centre, metal snap stud, lead clip, insulated wire | Layered cutaway: backing, adhesive, gel, sensor, snap |
| Peripheral IV line on the forearm | Forearm top and side; tape pattern; tubing running off the arm | Catheter hub, clear film dressing, tape, extension tubing, cap/port | Catheter tip under the skin (simplified), hub and port |
| Patient ID wristband | On the wrist from above, side, underside | Soft white vinyl band, snap closure, label area (no readable text) | Closure mechanism |
| Vital-signs monitor | Front, three-quarter, side; mounted behind the bed | Screen, housing, cable ports, mounting arm | Instead: a close-up of the screen layout with the planned values |

### Other settings (starting points)

| Setting | Typical props |
| --- | --- |
| Home bedroom / sickbed | glasses, water glass, phone, blanket, bedside lamp |
| Waiting room / office | paper cup, clipboard and pen, phone, lanyard |
| Kitchen table | mug, glass of water, phone face-down, reading glasses, wristwatch |
| Car (parked) | steering wheel, seatbelt, phone in a mount, keys |

Kitchen example row:

| Prop | As held / placed views | Parts and materials | Internals |
| --- | --- | --- | --- |
| Mug of tea | On the table from the camera's angle; held by the handle; held in both hands; at the lips | Glazed ceramic body, handle, tea about two-thirds full, no steam | none |

## 5. Checking a sheet

- Every view shows the same object: proportions, colour, number of parts.
- The as-worn views match how the prop sits in the scene plate or character reference.
- No extra parts, no brand names, no readable text except planned screen values.
- Materials are plausible, and the internals make sense for the object.

If a view is wrong, regenerate that sheet. Don't edit one panel at a time, because the panels drift apart.

## 6. Using the sheets later

- **Adding a character to the scene, end frames and repairs:** upload the relevant sheet as an extra image and say "the {prop} must match the reference sheet".
- **Prop lost in a clip:** fix the start or end frame against the sheet's as-worn view, then re-roll the clip.
- **New angles:** when a hand rotates or the head turns, the angle row gives the correct look.
- **Variants:** prop sheets are shared by every character and every video. They're never regenerated mid-project.
