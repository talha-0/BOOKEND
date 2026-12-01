# Behaviour library

Contents: 1. Designing an arc for any behaviour · 2. Action library · 3. Ending-pose rotation · 4. Speech budget · 5. ICU arc: hyperactive delirium · 6. ICU arc: hypoactive delirium · 7. ICU arc: calm control · 8. Variants · 9. Generic arc: build-up and recovery

Describe behaviour as visible physics (eyes, brows, lips, hands, breathing), never as a label. The prompts never need the condition's name (e.g. "delirium").

## 1. Designing an arc for any behaviour

1. **Phases:** split the runtime into 4–5 phases with a feel each (e.g. waking, building, peak, stillness, tiring). Give each phase 3–6 clip ideas from the action library.
2. **One main action per clip,** with still pauses between beats. Too many actions makes the model rush and freeze. By default one hand moves. When the behaviour needs both (gripping the table edge, hands to the chest), keep any hand props on one hand only and describe each hand by screen side.
3. **Intensity follows the purpose.** Models exaggerate, so even the peak stays controlled and the body stays anchored (head on the pillow, back against the chair).
   - **Research stimulus:** restrained. The peak is "a little more often", "slightly", "faint tremor".
   - **Training:** the signs must be recognisable, so describe them plainly and visibly: "breathing clearly fast and shallow, shoulders rising", "visible trembling in both hands", "grips the table edge". Movements stay slow and in place. Never "violent", "thrashing", "screaming" or "terrified", which tip into horror.
4. **A different ending pose per clip** (§ 3), so the next clip has something to release and the video doesn't feel looped.
5. **Speech sparingly** (§ 4).
6. **A control version** keeps the same clip count, timing, framing and the number of movements and lines, so it differs only in the behaviour's quality: purposeful and calm instead of searching and anxious.

Write the arc as a table (time, phase, feel, clip ideas) in `clip_plan.csv` or the project card, then show it to the user to approve (intake menu 5b).

## 2. Action library (all slow, small, one hand)

The hand items name the ICU props as examples. Swap in the project's own props.

**Eyes:**
- dart left and right with brief holds
- track something across the room or ceiling
- fix on a point in empty air
- look into the lens for a few seconds, then slide away
- drift up to a corner
- slow blink; hard blink

**Face:**
- brows lift and draw together
- fine forehead creases
- thin sheen of sweat
- lips move in an unintelligible mutter, then still
- mouth slightly open
- jaw shifts slightly

**Hand** (the one with the prop):
- picks at the air in small pinching motions
- plucks at clothing, the blanket edge, a band
- rubs a thumb over the prop
- feels along tubing or a cable, one light tug, nothing comes off
- reaches sideways at chest height and closes on nothing
- looks at the empty palm
- palm across the forehead, rests there
- fidgets at the collar without touching attached props
- grips a fold of blanket, or pulls it up to the chest
- rests on a rail or armrest
- brushes at the air, fingers together
- half-raised, palm outward
- index finger loosely points at something

**Body:**
- chest rises and falls (slightly fast for distress, slow for calm)
- head turns a few degrees and back
- faint hand tremor that comes and goes

**Seated at a table:**
- both forearms on the table, fingers spread flat
- grips the table edge with one or both hands
- wraps both hands around a mug, then lets go
- picks up a glass with the hand on the {side} side of the frame, sips, puts it back in the same place
- hand flat on the chest, feeling the heartbeat
- two fingers on the opposite wrist, checking the pulse
- leans back against the chair, then forward over the table
- small rocking forward and back, a few centimetres

**Calm actions (for controls and recovery):**
- eyes move purposefully and settle
- looks at a screen or the window with understanding, then back
- adjusts the blanket or a sleeve once and stops
- a small, comfortable shift
- slow, deep breath out, shoulders lowering
- normal blink rate, relaxed brows, slow breathing

## 3. Ending-pose rotation

Never end two clips in a row the same way. During active phases, avoid "settles back down" endings, which make the video feel looped. In a calming or recovery phase, settling is the content. Vary the settled poses instead (hands around the mug, forearms on the table, hand resting on the chest, eyes on the window, leaning back), so consecutive clips still end differently. Rotate through (adapt the props and furniture):

1. Hand raised at chest height, eyes on the hand
2. Fingers holding a fold of blanket at the waist, head turned to one side
3. Looking into the lens, fingers at the collar
4. Head turned to one side, fingers holding tubing or a cable at the cheek
5. Palm resting on the forehead, eyes on the ceiling
6. Hand half-raised, palm outward, eyes on one side of the room
7. Fist of clothing at the chest, head turned to one side
8. Blanket pulled up and gripped at the chest, eyes on an upper corner
9. Hand flat on the blanket, still, eyes into the lens
10. Index finger loosely pointing toward one side of the room
11. Hand resting on the rail or armrest, eyes on the far corner
12. (Tiring) hand resting, lids heavy, eyes on the ceiling

Each new clip starts from the previous ending pose, so its first beat usually releases that pose.

## 4. Speech budget

About one line per 2 minutes; otherwise unintelligible mutters or silence. Put the line in the Audio section only, in its original language in both the EN and ZH prompts, described as planned (e.g. faint and hoarse). After generating, check that it is delivered as planned (whispered, not spoken aloud). Matched controls use the same number of lines, said calmly.

Lines used in the ICU delirium video: "Where… where am I?" (around 1:15–1:45) and "Don't let them in…" (around 4:15–4:45).

## 5. ICU arc: hyperactive delirium (10 min, 20 × 30 s clips)

| Time | Phase | Feel | Clip ideas |
| --- | --- | --- | --- |
| 0:00–2:00 | Waking, searching | Eyes wide, darting; little sound | Eyes scan left/right; hand lowers from temple; muttering + weak reach; first look into lens |
| 2:00–4:00 | Muttering and reaching | Mutters more often; tracks unseen things | Fixates on own hand, picks at oximeter/wristband; reaches sideways and closes on nothing; a sound pulls gaze to the monitor; tracks something across the ceiling; feels along cannula tubing |
| 4:00–6:00 | Restrained peak | Most restless, still small and slow | Picks at air more often; wipes sweaty forehead; whispers "Don't let them in…" with hand half-raised; clutches gown; brushes at air; pulls blanket to chest |
| 6:00–8:00 | Stillness, eye contact | Fearful stillness, renewed quiet searching | Long anxious look into lens; gaze drops; slow search resumes; points weakly at something on one side; hand lowers as the "thing" fades |
| 8:00–10:00 | Exhaustion | Slower blinks, heavier lids, eyes stay open | Long stares at ceiling; occasional slow darts; hand rests; breathing still a little fast; eyelids droop but do not close |

## 6. ICU arc: hypoactive delirium

Same room, props, framing and clip plan, with a different action script:
- lethargic and withdrawn
- lids heavy and half-closed, but not shut
- blank, flat expression; long vacant stares
- very slow, infrequent eye movements
- hands still on the blanket
- minimal or no speech
- slow responses to sounds (a delayed glance toward the monitor)

Keep breathing visible. The hypoactive form is easily mistaken for calm sleep, so the eyes stay at least half open.

## 7. ICU arc: calm control (non-delirium)

Same everything except behaviour: calm, oriented, attentive.
- Eyes move purposefully and settle.
- Looks at the monitor with understanding, then back.
- Adjusts the blanket once and stops.
- A small, comfortable shift on the pillow.
- Normal blink rate, relaxed brows, calm breathing.
- No tremor, sweat, picking, reaching or muttering.

Optionally a clear, calm line ("Is someone coming?") to match the speech count. Use the same monitor values or slightly calmer ones (HR 84). Decide once and keep it consistent across the control.

## 8. Variants

Hold constant: scene plate, camera, props and placement, clothing type, lighting, clip timings, prompt skeleton, and the behaviour script (unless behaviour is the variable). Change only the studied variable.
- **Behaviour variant:** same character reference and a new arc. Make the opening frame from the reference in that arc's opening pose.
- **Demographic variant:** a new character built from scratch into the same scene plate (`characters.md` § 11), running the same arc.

Check every variant with `analyze_clips.py`, so quality differences don't confound the comparison.

## 9. Generic arc: build-up and recovery (e.g. a panic or anxiety episode, 8 min)

A template for any episode that builds, peaks and resolves. Adapt the signs to the condition, and have a clinician check them for training use.

| Time | Phase | Feel | Clip ideas (seated at a table) |
| --- | --- | --- | --- |
| 0:00–1:30 | Baseline | Ordinary, a little preoccupied | Sips tea; looks at the window; small sigh; hands loose on the table |
| 1:30–3:00 | Early signs | Restless, breathing a bit faster | Glances around; rubs the back of the neck; fingers tap; hand to the chest briefly; shifts in the chair |
| 3:00–4:30 | Build | Breathing clearly fast and shallow; distress visible | Grips the table edge; hand flat on the chest; checks the pulse at the wrist; trembling hands; leans forward |
| 4:30–5:30 | Peak (controlled) | The most visible signs, body still anchored | Shoulders rising with each fast breath; eyes wide; both hands pressed on the table; small rocking |
| 5:30–6:30 | Turning point | Deliberate slower breaths | Long slow breath out; eyes close briefly and open; hands open on the table; sip of water |
| 6:30–8:00 | Recovery | Tired, relieved, breathing slowing | Leans back; hands around the mug; looks at the window; rubs the face slowly; still, eyes open |

Sound: a continuous breathing track that follows the phases (SKILL.md Step 8) carries a lot of this arc. Keep the generator audio off, apart from any speech clips.
