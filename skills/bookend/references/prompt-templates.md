# Prompt templates

Contents: 1. Frame commands · 2. End frame · 3. Frame repair · 4. Cleanup only · 5. Drift transition · 6. Clip prompt (skeleton) · 7. Clip prompt (ICU example, EN + ZH) · 8. Lock sentences

Replace everything in `{braces}` from the project card (style card, scene card, character detail sheet, prop list). Keep everything else word for word across clips, because consistency between prompts is what makes clips behave alike. Scene, character and prop sheet prompts are in `scene.md`, `characters.md` and `props.md`.

## 1. Frame commands

Last frame of a clip (use the RAW generator download):

```
ffmpeg -sseof -0.1 -i "wan165-195s.mp4" -frames:v 1 -update 1 start_195s.png
```

or `python scripts/extract_frame.py wan165-195s.mp4 -o start_195s.png` (`--first` for the first frame), or the Windows drag-and-drop tool. On Windows, quote paths with spaces.

## 2. End frame (image editor, every clip)

Upload, in this order: (1) the video's **opening frame**, (2) the character reference, (3) the garment sheet, (4) the sheet of the prop most at risk in this pose. Never upload a frame taken from a generated clip.

```
Image 1 is the opening frame of the video. Keep everything in it that is not the person's pose exactly as it is: the same room, the same camera position, framing and lens, {fixed objects from the scene card}, in the same places. Keep exactly the same lighting, exposure, colour balance, contrast and softness as image 1, so this picture looks like another frame of the same continuous shot: not brighter, not darker, not sharper, not more saturated.
Image 2 is the person. {Pronoun} face, age, hair, skin tone, skin texture and build must match image 2 exactly: {hair; two or three identifying features}, no deeper or extra lines, no added pores or spots, no sharper hair strands. {Pronoun} mouth is closed, lips together, no teeth visible.
Image 3 is {pronoun} {garment}. It must match image 3 exactly: {fabric and colour, with the colours it must not become}, {pattern, "at the same size and strength"}, {cut: neckline, fastening, sleeves}.
Image 4 is the {prop}. The {prop as worn} must match image 4 exactly.

The only thing that changes is {pronoun} pose: {head position; gaze and expression as physics; "lips closed"}. The hand on the {side} side of the frame {exact hand position}. {What must stay visible, e.g. "both ECG pads stay fully visible"}.

Unchanged from image 1: {every prop with its place, by side of the frame}, {screen line, e.g. "the monitor showing HR 112, SpO2 94%, BP 152/88"}. {Pronoun} other hand {rests still where}, as in image 1. {Condition and style card realism}, soft natural detail.
```

Wording that prevents the commonest failures (details in `end-frame-review.md` § 5): name the acting hand by its prop and add "only that hand; the other hand stays flat and still on the {surface}, with no {prop} on it"; give a height limit for small gestures ("only the hand lifts a hand's width above the blanket, well below the chest and face"); add "no rings, earrings or other jewellery" when a hand is raised; add "jaw closed, lips firmly together" to any relaxed or slack expression; do not ask for palm up when something is taped to the back of the hand.

Generate 3, crop them to 16:9, measure each with `anchor_frame.py --measure`, and pick by:
- the checklist in `end-frame-review.md` § 2 first: a candidate with a prop, face, garment or room defect is out, whatever it measures
- pose and hand position as planned; every prop present once, on the planned side
- face closest to the reference
- measurements inside the limits (brightness 0.97–1.03×, room sharpness 0.80–1.25×, saturation 0.92–1.08×, face detail 0.80–1.25×, garment colour within 2, pattern 0.70–1.40×), or the closest to them

Then match the pick to the opening frame with `anchor_frame.py … --pattern-max 1.0` (SKILL.md, Step 6a). Editors return frames that are consistently too saturated, so matching is the normal case, not the exception.

Ignore "NSFW / credits refunded" results on medical or bed scenes. They're false positives; generate again.

## 3. Frame repair (when a start frame has drifted)

Upload the drifted frame + the reference:

```
Make this {person}'s face, {hair}, skin tone{, facial hair} and build match the reference image exactly. Keep {every prop with its place}. {Screen line.} Natural, soft colours with no oversaturation and no sharpening. Keep the pose, framing and {room} identical.
```

A repaired start frame no longer matches the previous clip's last frame exactly, so the join may show. Anchoring with end frames makes repairs rare.

## 4. Cleanup only (keep the face as is)

```
Remove the sharpening halos and oversaturation. Keep the {person}'s face, pose, framing and everything else exactly the same.
```

## 5. Drift transition (when the previous clip ends on a drifted face)

Best: regenerate forward from the last clip whose face still matches the reference, with anchored start and end frames.

If that isn't possible:
- Start frame: the drifted last frame, cleaned with template 4.
- End frame: a reference-matched frame in the next planned pose. The model changes the face gradually over 30 s, which is far less visible than a cut.

Last resort: start from a reference-matched frame and put a 1-second cross-dissolve at the join.

## 6. Clip prompt (skeleton)

Output as a JSON array, seedance-director style: `[{"lang":"en","prompt":"..."},{"lang":"zh","prompt":"..."}]`. The ZH prompt is a native rewrite of the EN (≤ 1,800 characters), with spoken lines kept in their original language. For a start-frame-only clip, replace the begins/ends sentence with "The video begins exactly on the provided first frame and keeps its composition, framing, lighting, and color unchanged.", and end with "{Pronoun} holds this pose" instead of "matching the last frame".

```
Style & Mood: {style card realism}. The video begins exactly on the provided first frame and ends exactly on the provided last frame, keeping the framing, lighting, and color unchanged throughout. {Style card light}, face and hands fully lit, natural soft colors, soft natural detail, gentle contrast. {Pronoun} skin texture stays exactly as in the first frame throughout: no added wrinkles, lines or skin detail. Locked-off static camera on a tripod, {angle from the scene card}. No pan, no tilt, no zoom, no push-in, no reframing, no cut. Only the {person} moves; {fixed objects} stay exactly where they are. {One lock sentence per prop — § 8.}

Dynamic Description: The {person} begins in the exact pose of the first frame, {start pose, naming "the hand on the {side} side of the frame (the hand with the {prop})"}. Only this hand moves. {Pronoun} other hand stays resting still {where} the entire time. All movements are slow and small, spread evenly across the full {15|30} seconds, with still pauses between them where {pronoun} only breathes and blinks. {Beats: 6–10 short sentences for 30 s, 4–6 for 15 s; eyes, brows, lips and one hand; "A still pause." between groups.} {The whole movement to the end pose, in order, and which hand makes it.} The movement is finished about two seconds before the end; from then on {pronoun} holds the final pose and only breathes and blinks, and the picture never jumps or snaps. {Ending pose in words, as the end frame shows it}, matching the last frame. {Breathing line.} {Body anchor, e.g. "Her head stays against the pillow."}

Static Description: The {setting} as shown in the first and last frames. {Screen line: "The monitor display stays as it is in the frames."} No other people.

Audio: {the project's fixed audio line, word for word; for a speech clip, the line first, quoted and described as planned (whispered, hoarse), then the same fixed sounds}
```

**Describe the whole movement.** Write the start pose, the beats and the ending pose from the two pictures themselves, after the end frames have been picked (SKILL.md Step 6a, item 7). If the end picture has the hand at chest height, the prompt says the hand rises to the chest; "lifts a few centimetres" there made the clip hold its start pose and jump to the end picture in its last two frames (3 of 48 clips in two ICU videos; none in 24 once the prompts were written this way).

**Generated sound:** turn the generator's audio on (`generate_audio=true` on Wan 3.0) and end every clip prompt with the same fixed audio line from the project card, word for word. Clips then sound alike, and only small changes remain at the joins. The ICU project's line:

> Audio: Quiet, slightly fast breathing, a soft steady hiss of oxygen from the nasal cannula, and steady monitor beeps at a regular pace. No music, no other voices.

**Sound in post instead:** turn generator audio off for clips without speech, and lay one continuous track in the editor (SKILL.md Step 8).

Breathing that carries the behaviour (e.g. a panic attack) is also described visibly in the Dynamic Description ("shoulders rise with each fast, shallow breath").

## 7. Clip prompt (ICU example, EN + ZH)

EN:

```
Style & Mood: Realistic medical documentary. The video begins exactly on the provided first frame and ends exactly on the provided last frame, keeping the framing, lighting, and color unchanged throughout. Soft, even frontal light, face and hands fully lit, natural soft colors, soft natural detail, gentle contrast. Locked-off static camera on a tripod, frontal, eye level. No pan, no tilt, no zoom, no push-in, no reframing, no cut. Only the patient moves; the bed, pillow, rails, gown, and monitor stay exactly where they are. He has only one pulse oximeter clip and one wristband, both on the hand on the right side of the frame; they never come off, move, or duplicate. The IV line stays on that same forearm. The ECG electrode pads and their red and green leads stay attached at his collar. The nasal cannula stays in both nostrils and looped over his ears. Dynamic Description: The patient begins in the exact pose of the first frame, {start pose, naming "the hand on the right side of the frame (the hand with the oximeter clip)"}. Only this hand moves. His other hand stays resting still on the blanket the entire time. All movements are slow and small, spread evenly across the full {15|30} seconds, with still pauses between them where he only breathes and blinks. {Beats} {Ending pose}, matching the last frame. His chest rises and falls slightly fast under the gown throughout. His head stays against the pillow. Static Description: The ICU room as shown in the first and last frames. Vital signs monitor behind the bed. No other people in the room. Audio: {Two low, unintelligible mutters, no clear words. | A faint, hoarse whisper: "…" Then one low, unintelligible mutter.} Quiet quick breathing, soft hiss of oxygen, steady monitor beeps.
```

ZH:

```
风格与氛围：写实医疗纪录片质感。视频严格从所提供的首帧开始，并严格以所提供的尾帧结束，全程构图、光线与色彩保持不变。柔和均匀的正面光，面部与双手清晰，色彩自然柔和，细节柔和自然，对比度适中。三脚架固定机位，正面平视。无横摇、无纵摇、无变焦、无推镜、无重新构图、无剪切。画面中只有患者在动；病床、枕头、护栏、病号服与监护仪均保持原位。他只有一个血氧夹和一条腕带，均在画面右侧那只手上；从不脱落、移位或重复出现。输液管保持在同一前臂上。领口处的心电电极片及红绿导线全程贴附不动。鼻导管全程插在双侧鼻孔内并挂在双耳上。动态描述：患者以首帧姿态开始，{起始姿态，手称为"画面右侧那只手（夹着血氧夹的手）"}。只有这只手在动。他的另一只手全程静静搭在被子上不动。所有动作缓慢细微，均匀分布在整整{15|30}秒内，动作之间留有静止停顿，其间只有呼吸与眨眼。{动作节拍}{结束姿态}，与尾帧一致。全程胸口在病号服下起伏略快。头部始终贴着枕头。静态描述：病房与首帧和尾帧所示一致。床后为生命体征监护仪。病房内无其他人。音频：{两次低沉含混的喃喃声，听不清字句。| 微弱沙哑的低语："…" 随后一次低沉含混的喃喃声。}轻微短促的呼吸，轻微氧气嘶声，监护仪规律提示音。
```

For a woman character, change he/his to she/her (她) throughout.

## 8. Lock sentences

Write one lock sentence per prop, in this shape, and paste it into every clip:

> {Pronoun} has only one {prop}, {exact place by screen side}; it never comes off, moves, or duplicates.

For worn or attached props: "The {prop} stays {attached where} throughout." For fixed objects: "The {object} stays exactly where it is." For screens: "The {screen} display stays as it is in the frames." Never state numbers in the clip prompt; they live in the frames.

For a prop that is picked up and put back: "There is only one {prop}. Only the hand on the {side} side of the frame picks it up, and it puts it back in the same place on the {surface}; {liquid state, e.g. 'the tea level stays the same, no steam'}." If the clip ends with the prop in the hand, the end frame shows it there, and the next clip's lock sentence starts from that.

For windows and lamps: "The light through the window stays the same throughout." Clocks: leave them out, or "the clock has no visible hands".

Why each lock block exists:

| Block | Prevents |
| --- | --- |
| begins/ends exactly on the provided frames | reframing at frame 1, drift toward the prompt |
| No pan … no cut; only the person moves | camera drift, zoom, push-in |
| one {prop}, on the hand on the {side} side of the frame | props vanishing, or duplicating onto the other hand |
| worn/attached props stay attached | tubing, leads, glasses dissolving after a hand passes near them |
| only this hand moves; the other hand stays still | the wrong hand performing the action |
| slow and small, still pauses, body anchor | exaggerated, horror-like motion |
| screens stay as in the frames (no numbers in the prompt) | the prompt overriding the frame's numbers |
| natural soft colors, soft natural detail | saturation and sharpening creep |

Hand actions that keep props stable:
- reach sideways at chest height, not toward the lens
- keep a clipped finger loosely curled
- pinch with the thumb and middle finger
- keep the fingers "loosely together" when brushing

Spread-finger grabs toward the camera are the most common cause of a lost hand prop.
