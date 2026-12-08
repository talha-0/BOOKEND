# End-frame review

The measurements of Step 6a check colour, sharpness and face detail. They cannot see a second oximeter clip, an added ring or a hand on the wrong side. Every candidate therefore also gets a look, against a fixed checklist, before one is picked. In the 40s-group ICU videos (four videos, 96 end times, about 300 candidates) this look rejected roughly one candidate in three, and every candidate at 12 end times.

Contents: 1. Who reviews · 2. The checklist · 3. Choosing among those that pass · 4. When nothing passes · 5. Poses and wording that fail · 6. Reading the measurements

## 1. Who reviews

The user, from a contact sheet, or a reviewer subagent when the user has asked for the videos to be made without stopping at each end frame. A subagent is given this file, the candidates, the opening frame, the character reference, each end frame's prompt and the measurements. It only looks and writes notes: it does not edit or generate. Use one reviewer per video so they run side by side. Its notes are saved in `06_qc/end_frames/` with the reason for every rejection, so a pick can be traced later.

Check a reviewer's work where it matters: look yourself at any pick it flags as doubtful and at every second-round pick.

## 2. The checklist: reject a candidate if any of these is true

1. The face is not clearly the same person as the reference (age, hair, features).
2. The mouth is open or teeth show. Lips must be together in every end frame.
3. A hand prop (an oximeter clip, a held object) is missing, duplicated, on the other hand, or lying loose.
4. Any other item in the opening frame is missing, duplicated, moved or changed: tubing, wristband, tape, pads and leads, screens, furniture, bedding. An item only hidden behind the hand, in a pose that puts the hand there, is acceptable; note it, and check that the next end frame shows it again.
5. The garment is not the same garment: a pattern on a plain fabric, a different colour, a new placket, seam or neckline.
6. The framing, the furniture or the room differs from the opening frame (a window where there was a wall, a different bed).
7. A hand is malformed, or jewellery or other items appear that are not in the opening frame. Image editors add a ring to a raised hand often and an earring occasionally.
8. The wrong hand does the action, an extra arm appears, or the pose clearly does not match the prompt. A small difference in hand height or finger shape is acceptable; note it.
9. The expression contradicts the video (a smile where the prompt says none; distress in a calm video).

## 3. Choosing among those that pass

Prefer the candidate closest to the planned pose, then the one whose measurements are nearest the limits. Saturation is always high and is corrected by matching, so it does not decide a pick. Face detail up to about 1.6× and garment colour distance up to about 3 are corrected by matching.

## 4. When nothing passes

Do not pass a frame with a prop, face or garment defect to have a pick. Change the pose wording (section 5) and generate a second round of three in a new run folder; keep the first round and its prompt. If two rounds do not give the exact pose, take the cleanest frame whose only fault is the hand's height or finger shape, and change the clip prompt so that it describes the pose in that frame. A frame that disagrees with its clip prompt is worse than a slightly different pose.

## 5. Poses and wording that fail

- **Palm up with something taped to the back of the hand.** No candidate in three videos turned the hand over; the editor keeps the tape and clip visible. Plan the hand palm down, or rolled onto its side.
- **A small gesture "in front of the stomach".** The editor raises the hand to the face or shoulder. Write the limit: "the forearm rests on the blanket and only the hand lifts a hand's width above it, well below the chest and face".
- **A raised hand.** Add "no rings, earrings or other jewellery".
- **A relaxed or slack expression.** The jaw drops with it. Add "jaw closed, lips firmly together, touching along their whole length; slack only in the eyes and brows".
- **One hand acting.** The editor often moves the other hand, or gives it a copy of the prop. Add "only that hand (the hand with the {prop}); the other hand stays flat and still on the {surface}, with no {prop} on it".
- **A hand at the neck or collar.** It covers whatever is fixed there (pads, a badge). Either accept that the item is hidden in that one frame, or move the pose.

## 6. Reading the measurements

- A garment pattern reading far above the limit usually means a hand, folds or a lead lies over the measured patch, not that the fabric changed. Look before rejecting.
- When the patch is fully covered, `anchor_frame.py` reports "patch covered" and leaves the garment unmeasured and unchanged. Earlier versions treated the hand's skin as fabric and pulled its colour toward the garment.
- A pattern reading a little below the lower limit on a plain garment (0.6–0.7×) is harmless: there is no pattern to lose, and matching never adds one.


## Stricter review (added after the 60s-group ICU videos)

Whatever is wrong in a picked frame is copied into two clips. Review at full size, not from thumbnails: put the opening frame first, then each candidate, with rows for the whole frame, the face and neck at 100%, and both hands. A doubtful frame is a rejected frame. Beyond the list above, reject for:

- looking older than the opening frame (deeper or extra wrinkles, folds beside the mouth), any new mark (spot, mole, speck, sweat, shine, stubble, redness), new lines on the neck;
- skin clearly lighter, darker or redder than the opening frame;
- a bruise-like patch on an elbow or forearm (common when the arm is raised), extra tape or a second IV connector, tubing hanging below the ear (common when the head turns to profile), an extra arm;
- the room not in place by the alignment tool.

Poses that failed twice are replaced, not re-rolled a third time: keep the forearm supported and the head toward the camera. When the picked frame's pose differs from the wording, change the clip prompt to describe the picked frame.

Other image editors: GPT Image 2.6 gave the truest skin tone and colour in a 14-frame comparison but was softer (0.68–0.84× room sharpness) and moved room objects 1–3 px unevenly, so every frame failed the alignment check.
