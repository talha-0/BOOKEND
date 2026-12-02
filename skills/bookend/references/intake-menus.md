# Intake menus: the question bank

Contents: How to use · 0. Brief · 1. Style · 2. Scene · 3. Props · 4. Characters · 5. Behaviour and clip plan · 6. Per-clip loop · Presets

## How to use

Each step lists its menus. A menu is 1–4 related questions sent together. With AskUserQuestion, each question needs a header (12 characters or less), 2–4 options with a one-line description, and `multiSelect` where several answers can be true. "Other" is added automatically, so never add it yourself. Put the recommended option first, with "(Recommended)" on its label.

- **Build options from context.** The examples below are starting points, many of them from the ICU project. Replace them with options that fit what's already decided, including which one is "(Recommended)": a kitchen scene offers kitchen props, not an oximeter, and a seated person isn't offered pillow or blanket poses.
- **Skip what's known.** If the project card or the user's message already answers a question, don't ask it. Confirm it in the step summary instead.
- **Preset first.** If a matching preset exists (e.g. the ICU delirium study below, or an earlier video), offer "Use preset: …" as the first menu of the step. If it's accepted, ask only what differs.
- **After each menu**, restate the decisions in two or three lines, update `00_shared/project.md`, and move to the next menu or the step's output.

## 0. Brief

Menu 0a: purpose and scope
- **Purpose** (header "Purpose"): Research stimulus (matched versions, strict consistency) · Training/education · Film or story · Other.
- **Videos** (header "Videos"): One video · Two versions differing in one thing (e.g. condition vs control) · Four versions, 2×2 (e.g. condition × sex) · Other.
- **Length** (header "Length"): about 6 min · about 10 min · Other.
- **Project folder** (header "Folder"): A new folder named after the project here (Recommended) · The current folder · Other (a path).

What the purpose changes later:

| Purpose | Behaviour intensity | Variants | Extra questions |
| --- | --- | --- | --- |
| Research stimulus | restrained; signs subtle and natural | strictly matched: one variable per pair | which variable each pair studies |
| Training/education | clear and recognisable; still slow, never theatrical | optional | learning goals (which signs must be visible), who checks accuracy (e.g. a clinician), captions or labels added in post |
| Film or story | as the story needs | optional | mood, pacing |

Menu 0b: generator and output
- **Generator** (header "Generator"):
  - Wan 3.0, 30 s clips with start and end frames (Recommended)
  - Seedance 2.0, 15 s, start and end frames (24 fps; about 3.4× Wan's cost per second, twice the clips)
  - Kling 3.0 Omni Frames
  - Other

  Show the clip count and a rough budget in the descriptions when the length is known.
- **Who generates** (header "Runs"):
  - Claude runs Higgsfield from here (Recommended when the CLI is installed)
  - I generate in the Higgsfield web app (Claude writes prompts and settings)
- **Format** (header "Format"): 1920×1080 landscape (Recommended) · 1080×1920 vertical · Other. A "cinematic" wide look (2.39:1) is a crop in post, so generate 16:9 anyway.
- **Frame rate** (header "FPS"): 30 fps as generated (Recommended) · 60 fps via RIFE on final clips only · 120 fps via RIFE on final clips only.

Menu 0c: sound
- **Sound** (header "Sound"):
  - Generated in every clip (Recommended: sound straight away; a fixed audio line keeps it consistent, with small changes at joins)
  - One continuous track added in post (seamless; generated audio only for speech clips)
  - Continuous track plus a breathing track (when breathing is part of the behaviour)
  - Silent
- **Speech** (header "Speech"): None · A few whispered or quiet lines · Regular dialogue (harder to keep consistent).

If sound is generated, write the fixed audio line now (the setting's sounds, plus how breathing sounds) and save it in the project card. Every clip prompt ends with it, word for word.

When there are several videos, ask for their names and what differs, then show the plan as a table (`V1_<name>` … with the variable for each) before creating folders.

## 1. Style

Menu 1a: preset (header "Style"). Offer 3 of the presets in `styles.md` that fit the purpose, the current project's style first when there is one. For example:
- Soft documentary (the ICU project's look)
- Night-time clinical
- Cinematic film

Menu 1b, only for custom or tweaks:
- **Light** (header "Light"): Soft even frontal, face fully lit (Recommended) · Dim room with a soft key on the face · Window daylight from one side · Other.
- **Colour** (header "Colour"): Natural and soft (Recommended) · Cool clinical · Warm · Other.
- **Depth** (header "Depth"): Everything readable, background slightly soft (Recommended) · Shallow depth of field, background blurred · Deep focus.
- **Realism** (header "Realism"): Photoreal documentary (Recommended) · Cinematic photoreal · Stylised (illustration or 3D).

Warn when an option risks drift. Very dark, high contrast, film grain and heavy stylisation all creep over chained clips. Test them on two clips first.

## 2. Scene

Menu 2-0: reuse (ask first whenever the project already has a scene plate, e.g. `00_shared/scene/*.png`; show the plate)
- **Scene** (header "Scene"): Reuse the existing plate as it is (Recommended for matched variants: one room and camera for every video) · Reuse it with background changes (an edit of the plate, saved as a new plate; the original stays) · Build a new plate from scratch.
If the plate is reused as it is, skip 2a–2c and still ask Menu 2d, with "Keep as in the plate" as the first option of each question.

Menu 2a: place
- **Setting** (header "Setting"): offer 3 settings that fit the brief, e.g. ICU bed bay · General hospital ward · Bedroom at home.
- **Time of day** (header "Time"): Day · Night · Unspecified (indoor artificial light).
- **Character's position** (header "Position"): offer the positions that fit the setting, e.g. Sitting at a table · Sitting in an armchair · Lying in bed, head of the bed raised about 30°.

Menu 2b: camera
- **Framing** (header "Framing"):
  - Waist up (Recommended: room for hand movements)
  - Mid-chest up (bigger face, hands may leave frame)
  - Full body
- **Angle** (header "Angle"):
  - Straight on, just above eye level (Recommended)
  - Slightly from one side (three-quarter)
  - High, looking down
- **Lens** (header "Lens"): 35–50 mm natural, no distortion (Recommended) · 85 mm, compressed background.

Menu 2c: what's in frame (header "In frame", multiSelect). Offer 4 elements typical of the setting, e.g. for an ICU: vital-signs monitor behind the bed · metal side rails · privacy curtain · IV pole with a fluid bag. For a kitchen: counter and cabinets behind, softly out of focus · window with a net curtain · pendant lamp over the table.

Then:
- **On surfaces** (header "On table", multiSelect): objects that sit in the room, including ones the person will pick up later (e.g. a mug of tea · a glass of water · a phone face-down). They go into the scene plate, and Step 3 makes their sheets.
- **Screen** (header "Screen"), only if a screen is in frame: what it shows, e.g. monitor values HR 112, SpO2 94%, BP 152/88 · calmer values · screen dark or not visible.

Warn about things that drift on their own: windows with moving clouds or changing light (offer a net curtain or frosted glass), wall clocks (no hands, or leave them out), mirrors, TVs, steam, patterned fabrics.

Menu 2d: background (always ask; this is what sits behind the person for the whole video)
- **Backdrop** (header "Backdrop"): what fills the area behind the person, built from the setting, e.g. for an ICU: beige privacy curtain and dark wall panel · plain pale wall · glass partition to a corridor (people may appear: avoid). For a kitchen: cabinets and counter · plain wall with a shelf.
- **Background focus** (header "Focus"): Softly out of focus, still readable (Recommended) · Strongly blurred, only shapes · Sharp, everything readable (more detail that can drift).
- **Background brightness** (header "Bg light"): A little darker than the face, so the face stands out (Recommended) · As bright as the face · Dark (warn: chained clips get darker; hides drift but also hides detail).
- **Clutter** (header "Clutter"): Sparse, only what the setting needs (Recommended: fewer things to drift) · Realistic, busy · Other.
- **Screens and signs**, only when they are in the background: what each shows (values, text), and whether it may change. Fixed values must match the purpose; for matched variants keep them identical so only the studied variable differs.

Warn about background elements that drift or distract: moving people, windows, clocks, TVs, readable text and posters (letters scramble), patterned curtains.

## 3. Props

Menu 3-0: reuse (ask first whenever the project already has prop sheets, e.g. `00_shared/props/*/sheet.png`; show the overview)
- **Props** (header "Props"): Reuse all existing sheets (Recommended for variants in the same scene) · Reuse some and add new ones · Make new sheets from scratch.
Reused sheets are not regenerated; only the placement questions (Menu 3b "Where") are asked for the new character.

Menu 3a: props (header "Props", multiSelect). Offer up to 4 props typical of the setting and the condition, starting with the ones the behaviour needs, plus the surface objects chosen in 2c. Ask for more through "Other". If there are more than 4 candidates, ask twice. Keep the count low, because every small prop is a chance to drift.

Menu 3b, per prop (1–2 questions):
- **Where** (header "Where"): e.g. On the index finger of the hand on the right side of the frame · On the table in front of the hand on the right side of the frame · Worn on the face/body · Fixed in the room, never touched.
- **Sheet** (header "Sheet"):
  - Full sheet: angles, materials, internals (Recommended for devices: oximeter, watch, phone)
  - Angles + as-held views + materials (Recommended for simple objects: mug, glass, glasses)
  - Angles only (enough for fixed or background objects)

Then make the prop sheets (`props.md`), show them, and ask for approval one prop at a time: "Approve" · "Regenerate" · "Fix one detail".

## 4. Characters

Menu 4a: cast
- **How many** (header "Characters"): One · Two (one per variant) · Four (one per variant) · Other.
- **Shared?** (header "Reuse"):
  - Same person across behaviour versions (Recommended for matched studies)
  - A different person for every video

Then for each character, run menus 4b–4e. Describe people by visible features and age in decades, never by stereotype. Ask the user, don't assume.

Menu 4b: who
- **Sex** (header "Sex"): Man · Woman · Other.
- **Age** (header "Age"): 40s · 50s · 60s · 70s or older. Offer decades that fit the brief.
- **Build** (header "Build"): Slim · Average · Heavier · Other.
- **Skin tone** (header "Skin"): offer 3 plain descriptions that fit the study design, e.g. Fair · Medium brown · Dark brown. Use "Other" for anything else.

Menu 4c: look
- **Hair** (header "Hair"): e.g. Short grey, cut above the ears · Thinning/balding · Longer, tied back · Other. Short hair drifts less, and keeps the ears and anything worn on the face (glasses, a cannula) visible.
- **Hair state** (header "Hair state"): Neat · Dishevelled · Flattened (only for a person lying down).
- **Facial hair** (header "Facial hair"): None · Light grey stubble · Full beard.
- **Features** (header "Features"): None in particular · Freckles or age spots · Glasses (an extra prop: check it makes the props list) · Other.

Menu 4d: state (skip parts the behaviour arc sets later)
- **Baseline expression** (header "Expression"):
  - Calm and neutral, eyes open (Recommended: one reference serves every phase and variant)
  - Mildly preoccupied, brows slightly drawn
  - Worried and confused, eyes wide
  - Tired, heavy lids
- **Gaze** (header "Gaze"): Into the lens · Drifting past the camera · Toward one side of the room.
- **Skin details** (header "Skin state", multiSelect): Light sheen of sweat on the forehead · Pale skin · Mild under-eye shadows · None. Skip this when the arc adds them per clip.
- **Reference pose** (header "Pose"): neutral poses that fit the position, e.g.
  - in bed: both hands resting on the blanket (Recommended)
  - at a table: both forearms on the table, hands loose (Recommended)
  - one hand raised near the face

Menu 4e: clothing and props on the body
- **Clothing** (header "Clothing"): offer what fits the setting, e.g. hospital: light blue patterned gown · pale grey gown; home: plain cardigan over a collared shirt · plain knit jumper · dressing gown over pyjamas. Plain fabrics drift less than checks or prints.
- **Prop placement check** (header "Props on"): restate which props go on which screen side and ask for confirmation. "Correct" · "Change".

Then show the assembled character prompt (template in `characters.md`) and ask "Generate 4 with Soul Cinema?". After each generation round, ask the user to pick: one option per candidate (up to 4), with "None, adjust the prompt" through "Other".

## 5. Behaviour and clip plan

Menu 5a
- **Arc** (header "Arc"): offer templates from `behaviour-library.md` that fit the brief, e.g. Build-up and recovery (panic or anxiety) · Steady calm (control) · Hyperactive delirium · Other (custom, described in their words).
- **Intensity** (header "Intensity"), recommended by purpose:
  - Restrained: small, slow, natural (Recommended for research stimuli)
  - Clear and recognisable: signs plainly visible, still slow (Recommended for training)
- **Clip slots** (header "Slots"): Same as V1 (when one exists) · Even 30 s clips · Other.

Menu 5b
- **Speech lines** (header "Lines"): None · One or two whispered lines (ask for the exact words next) · Other.
- **Plan check** (header "Plan"): show the phase table and clip list. "Approve" · "Change a phase".

## 6. Per-clip loop

After each clip is delivered or reviewed (header "Next"):
- Next clip (Recommended when QC passed)
- Re-roll this clip (same prompt, new seed)
- Fix the end frame first
- Review an upload

## Presets

### ICU delirium study (the original project)

- **Brief:** research stimulus; 4 videos (delirium × non-delirium, man × woman); 6:00 in 12 slots of 30 s (the first video, made earlier, ran 6:15 in 13 slots); Wan 3.0, 30 s, 1080p, start and end frames; 120 fps via RIFE; sound generated in every clip with a fixed audio line (breathing, oxygen hiss, monitor beeps), plus two whispered lines.
- **Style:** soft documentary (styles.md § A).
- **Scene:** ICU bed bay; patient lying, head of the bed raised about 30°; straight on, just above eye level; waist up; monitor top centre behind the bed showing HR 112, SpO2 94%, BP 152/88; metal side rails; beige curtain; cream striped pillow; pale blue sheets; white blanket.
- **Props:**
  - fingertip pulse oximeter on the index finger of the hand on the right side of the frame
  - IV line taped to that forearm
  - white ID wristband on that wrist
  - nasal cannula
  - small ECG pads with red and green leads at the collar
- **Characters:**
  - Man in his 60s, fair skin, balding with grey stubble.
  - Woman in her early 60s, fair skin, average build, short grey hair above the ears, no makeup or jewellery.
  - Both: calm neutral reference pose; pale grey or light patterned gown.
- **Arcs:** hyperactive delirium (V1 and V2), calm control (V3 and V4).
