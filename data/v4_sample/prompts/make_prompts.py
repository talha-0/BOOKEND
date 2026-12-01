"""Writes the end-frame prompts (Nano Banana) and clip prompts (Wan) for V4, calm control, 0-360 s in twenty-four 15 s clips.
Same method as the V2 redo: end frames are built from the opening frame, the character reference, the gown sheet and the
oximeter sheet; every end frame has her lips closed; clip prompts carry no teeth rule.
Outputs: 03_prompts/end_<e>s_prompt.txt and 03_prompts/wan<s>-<e>s_en.txt."""
from pathlib import Path

out = Path(__file__).parent
H = "the hand on the right side of the frame (the hand with the oximeter clip)"

E_HEAD = (
    "Image 1 is the opening frame of the video. Keep everything in it that is not the person's pose exactly as it is: the same room, "
    "the same camera position, framing and lens, the same bed, pillow, metal side rails, curtain, wall equipment and monitor, in the "
    "same places. Keep exactly the same lighting, exposure, colour balance, contrast and softness as image 1, so this picture looks "
    "like another frame of the same continuous shot: not brighter, not darker, not sharper, not more saturated.\n"
    "Image 2 is the person. Her face, age, hair, skin tone, skin texture and build must match image 2 exactly: the same chin-length "
    "white-silver bob, the same gentle age lines, the same soft jawline, no deeper or extra lines, no added pores or spots, no sharper "
    "hair strands. Her mouth is closed, lips together, no teeth visible.\n"
    "Image 3 is her gown. It must match image 3 exactly: the same pale grey-white fabric (not blue, not green), the same small evenly "
    "spaced faint grey motif pattern at the same size and strength, the same round neckline, short button placket and short sleeves.\n"
    "Image 4 is the pulse oximeter. The clip on her finger must match image 4 exactly.\n\n")
E_TAIL = (
    "\n\nUnchanged from image 1: the grey pulse oximeter clip on the index finger of the hand on the right side of the frame with its "
    "cable attached, the white wristband and taped IV line on that forearm, the ECG pads and their leads at the collar, the nasal "
    "cannula in both nostrils looped over both ears, the white blanket, and the monitor showing HR 112, SpO2 94%, BP 152/88. Her other "
    "hand rests still on the blanket on the left side of the frame, as in image 1. Calm, comfortable, healthy-looking; no smile. "
    "Realistic medical documentary photograph, soft natural detail.")

W_HEAD = (
    "Style & Mood: Realistic medical documentary. The video begins exactly on the provided first frame and ends exactly on the provided "
    "last frame, keeping the framing, lighting, and color unchanged throughout. Soft, even frontal light, face and hands fully lit, "
    "natural soft colors, soft natural detail, gentle contrast. Her skin texture stays exactly as in the first frame throughout: no "
    "added wrinkles, lines or skin detail. Her gown keeps exactly the same colour and the same faint pattern as in the first frame "
    "throughout. Locked-off static camera on a tripod, frontal, eye level. No pan, no tilt, no zoom, no push-in, no reframing, no cut. "
    "Only the patient moves; the bed, pillow, rails, gown, and monitor stay exactly where they are. She has only one pulse oximeter "
    "clip and one wristband, both on the hand on the right side of the frame; they never come off, move, or duplicate. The IV line "
    "stays on that same forearm. The ECG electrode pads and their leads stay attached at her collar. The nasal cannula stays in both "
    "nostrils and looped over her ears. ")
RULE = ("Only this hand moves. Her other hand stays resting still on the blanket the entire time. All movements are slow, smooth and "
        "purposeful, clearly visible, spread evenly across the full 15 seconds, with still pauses between them where she only breathes "
        "and blinks; the first movement begins within the first three seconds. ")
TAIL = " Her chest rises and falls slowly and evenly under the gown throughout. Her head stays against the pillow. "
W_STATIC = ("Static Description: The ICU room as shown in the first and last frames. Vital signs monitor behind the bed; the monitor "
            "display stays as it is in the frames; the numbers on the monitor screen stay fixed and never change, only the waveform "
            "lines move. No other people in the room. ")
AMB = ("Calm, even breathing, a soft steady hiss of oxygen from the nasal cannula, and steady monitor beeps at a regular pace. "
       "No music, no other voices.")
CALM = "eyes calm and open, brows relaxed, lips closed"

# Pose at each 15 s mark: (pose for Nano Banana, the same pose as the clip that starts there describes it).
POSE = {
    0: (None,
        f"lying back against the pillow, facing forward, looking calmly toward the camera, both hands resting on the blanket at her waist, {H} lying open and flat on the blanket"),
    15: (f"her head rests against the pillow, turned slightly toward the left side of the frame, and she looks calmly at that side of the room, {CALM}. The hand on the right side of the frame rests open and flat on the white blanket at her waist, as in image 1.",
         f"lying back against the pillow, head turned slightly toward the left side of the frame, eyes calmly on that side of the room, {H} resting flat on the blanket at her waist"),
    30: (f"her head rests against the pillow, facing forward, and she looks calmly just past the camera, {CALM}. The hand on the right side of the frame rests flat on the middle of her chest, below the ECG pads, palm on the gown; both ECG pads stay fully visible.",
         f"lying back against the pillow, facing forward, looking calmly just past the camera, {H} resting flat on the middle of her chest below the electrode pads"),
    45: (f"her head rests against the pillow, chin slightly lowered, and she looks down at her own hand, {CALM}. The hand on the right side of the frame is at her waist, its fingers resting on the top edge of the white blanket.",
         f"lying back against the pillow, chin slightly lowered, looking down at {H}, whose fingers rest on the top edge of the blanket at her waist"),
    60: (f"her head rests against the pillow, facing forward, and she looks straight into the camera lens, calm and attentive, {CALM}. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
         f"lying back against the pillow, facing forward, looking calmly straight into the camera lens, {H} resting open and flat on the blanket at her waist"),
    75: (f"her head rests against the pillow, facing forward, and she looks straight into the camera lens, calm and attentive, {CALM}. The hand on the right side of the frame rests at the collar of her gown, fingertips touching the gown just below the ECG pad on that side without covering it, the clipped index finger loosely curled.",
         f"lying back against the pillow, looking calmly straight into the camera lens, {H} resting at the collar of her gown just below the electrode pad"),
    90: (f"her head rests against the pillow, facing forward, and she looks straight into the camera lens with a relaxed, friendly look, {CALM}. The hand on the right side of the frame rests flat on the middle of her chest, below the ECG pads; both ECG pads stay fully visible.",
         f"lying back against the pillow, looking calmly straight into the camera lens, {H} resting flat on the middle of her chest below the electrode pads"),
    105: (f"her head rests against the pillow, chin slightly lowered, and she looks down at her own hand, {CALM}. The hand on the right side of the frame is held just above the blanket in front of her waist, the thumb resting on top of the oximeter clip.",
          f"lying back against the pillow, chin slightly lowered, looking down at {H}, which is held just above the blanket in front of her waist with the thumb resting on top of the oximeter clip"),
    120: (f"her head rests against the pillow, turned a little toward the right side of the frame and tilted slightly back, her eyes looking up and to that side at the monitor behind the bed, calm and attentive, brows relaxed, lips closed. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
          f"lying back against the pillow, head turned a little toward the right side of the frame, eyes up on the monitor behind the bed, {H} resting flat on the blanket at her waist"),
    135: (f"her head rests against the pillow, turned a little toward the right side of the frame and tilted slightly back, her eyes still on the monitor behind the bed, calm, brows relaxed, lips closed. The palm of the hand on the right side of the frame rests lightly on her chest, below the ECG pads; both ECG pads stay fully visible.",
          f"lying back against the pillow, head turned a little toward the right side of the frame, eyes on the monitor behind the bed, the palm of {H} resting lightly on her chest below the electrode pads"),
    150: (f"her head rests against the pillow, facing forward, and she looks straight into the camera lens, {CALM}. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
          f"lying back against the pillow, facing forward, looking calmly straight into the camera lens, {H} resting open and flat on the blanket at her waist"),
    165: (f"her head rests against the pillow, turned slightly toward the left side of the frame, her eyes looking calmly a little to that side, brows relaxed, lips closed. The hand on the right side of the frame is at her cheek on the right side of the frame, its fingertips resting lightly on the clear cannula tubing where it crosses the cheek; the tubing stays in place and the prongs remain in both nostrils.",
          f"lying back against the pillow, head turned slightly toward the left side of the frame, the fingertips of {H} resting lightly on the cannula tubing at her cheek"),
    180: (f"her head rests against the pillow, facing forward, and she looks calmly just below the camera, {CALM}. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
          f"lying back against the pillow, facing forward, looking calmly just below the camera, {H} resting open and flat on the blanket at her waist"),
    195: (f"her head rests against the pillow, chin slightly lowered, and she looks down at the blanket, {CALM}. The hand on the right side of the frame lies palm down on the white blanket over the middle of her lap, fingers together, as if it has just smoothed the blanket flat.",
          f"lying back against the pillow, chin slightly lowered, looking down at the blanket, {H} lying palm down on the blanket over the middle of her lap"),
    210: (f"her head rests comfortably against the pillow, turned slightly toward the right side of the frame, and she looks calmly at that side of the room, {CALM}. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
          f"lying back against the pillow, head turned slightly toward the right side of the frame, eyes calmly on that side of the room, {H} resting flat on the blanket at her waist"),
    225: (f"her head rests against the pillow, facing forward, and she looks calmly just past the camera, {CALM}. The hand on the right side of the frame is raised to her head, its fingertips resting lightly on her forehead at the hairline on that side, leaving both eyes, the nose and the mouth fully visible.",
          f"lying back against the pillow, facing forward, looking calmly just past the camera, the fingertips of {H} resting lightly on her forehead at the hairline"),
    240: (f"her head rests against the pillow, turned slightly toward the left side of the frame, and she looks calmly at that side of the room, {CALM}. The hand on the right side of the frame rests flat on the middle of her chest, below the ECG pads; both ECG pads stay fully visible.",
          f"lying back against the pillow, head turned slightly toward the left side of the frame, eyes calmly on that side of the room, {H} resting flat on the middle of her chest below the electrode pads"),
    255: (f"her head rests against the pillow, facing forward, and she looks straight into the camera lens, calm and attentive, {CALM}. The hand on the right side of the frame rests flat on the middle of her chest, below the ECG pads; both ECG pads stay fully visible.",
          f"lying back against the pillow, facing forward, looking calmly straight into the camera lens, {H} resting flat on the middle of her chest below the electrode pads"),
    270: (f"her head rests against the pillow, facing forward, and she looks straight into the camera lens, calm, brows very slightly raised in a polite, waiting look, lips closed. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
          f"lying back against the pillow, facing forward, looking calmly straight into the camera lens, {H} resting open and flat on the blanket at her waist"),
    285: (f"her head rests against the pillow, turned a little toward the right side of the frame and tilted slightly back, her eyes looking up and to that side at the monitor behind the bed, calm, brows relaxed, lips closed. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
          f"lying back against the pillow, head turned a little toward the right side of the frame, eyes up on the monitor behind the bed, {H} resting flat on the blanket at her waist"),
    300: (f"her head rests against the pillow, facing forward, and she looks calmly just past the camera, face relaxed, {CALM}. The palm of the hand on the right side of the frame rests lightly on her chest, below the ECG pads; both ECG pads stay fully visible.",
          f"lying back against the pillow, facing forward, looking calmly just past the camera, the palm of {H} resting lightly on her chest below the electrode pads"),
    315: (f"her head rests against the pillow, turned slightly toward the left side of the frame, her eyes resting calmly on the far corner of the room on that side, {CALM}. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
          f"lying back against the pillow, head turned slightly toward the left side of the frame, eyes calmly on the far corner on that side, {H} resting flat on the blanket at her waist"),
    330: (f"her head rests against the pillow, facing forward, and she looks straight into the camera lens, calm and comfortable, {CALM}. The hand on the right side of the frame is at her waist, its fingers resting on the top edge of the white blanket.",
          f"lying back against the pillow, facing forward, looking calmly straight into the camera lens, the fingers of {H} resting on the top edge of the blanket at her waist"),
    345: (f"her head rests back against the pillow, facing forward, chin slightly raised, her eyes looking calmly up at the ceiling above the camera, {CALM}. The hand on the right side of the frame rests open and flat on the white blanket at her waist.",
          f"lying back against the pillow, facing forward, eyes calmly on the ceiling above the camera, {H} resting flat on the blanket at her waist"),
    360: (f"her head rests comfortably against the pillow, facing forward, and she looks calmly just past the camera, face fully relaxed and at ease, eyes open, brows relaxed, lips closed. The hand on the right side of the frame rests open and flat on the white blanket at her waist, still.",
          None),
}

# start second: (beats, speech line or None)
B = {
    0: ("Her eyes move calmly to the right side of the room, pause there, then travel slowly across to the left side of the room, her head turning slightly that way. She takes one slow, comfortable breath in and out. The fingers of the hand shift slightly on the blanket and settle. She keeps looking calmly at the left side of the room, lips closed, matching the last frame.", None),
    15: ("A still pause. Her eyes come back from the left side of the room and her head turns to face forward. The hand lifts slowly from the blanket and moves up to her chest, where it comes to rest flat on the gown below the electrode pads. A slow breath out. She looks calmly just past the camera, lips closed, matching the last frame.", None),
    30: ("A still pause. The hand slides slowly down from her chest to her waist. Her eyes follow it down, her chin lowering slightly. The fingers take the top edge of the white blanket, straighten it once with a small, neat pull, and rest on it. She keeps looking down at her hand, lips closed, matching the last frame.", None),
    45: ("Her eyes rise from her hand to the camera lens and her chin lifts. Her head makes one small, comfortable shift against the pillow and settles. The fingers let go of the blanket edge and the hand comes to rest open and flat on the blanket. She looks calmly straight into the camera lens, lips closed, matching the last frame.", None),
    60: ("A still pause, looking calmly into the lens. She blinks at a normal, relaxed pace. The hand rises slowly from the blanket to the collar of her gown and its fingertips come to rest on the gown just below the electrode pad, without covering it. She keeps looking calmly into the camera lens, lips closed, matching the last frame.", None),
    75: ("A still pause. She gives one small nod, her lips move and she says one short, clear sentence in a calm voice, then her lips close again. A still pause. The hand moves slowly down from the collar and comes to rest flat on the middle of her chest, below the electrode pads. She keeps looking into the camera lens with a relaxed, friendly look, lips closed, matching the last frame.",
         "Thank you, I'm comfortable."),
    90: ("Her eyes drop calmly from the lens to her own hand, her chin lowering slightly. The hand lowers slowly from her chest and is held just above the blanket in front of her waist. The thumb presses the oximeter clip gently, once, settling it on the finger, and comes to rest on top of the clip. She keeps looking down at her hand, lips closed, matching the last frame.", None),
    105: ("A still pause. The thumb lifts off the clip and the hand comes down to rest open and flat on the blanket at her waist. Her eyes rise and move calmly up to the monitor behind the bed on the right side of the frame, her head turning a little toward it and tilting slightly back. She keeps looking up at the monitor, lips closed, matching the last frame.", None),
    120: ("She reads the monitor calmly, her eyes moving slowly along the screen from one side to the other and back, blinking at a normal pace. She gives one very small, satisfied nod. The hand rises slowly from the blanket and its palm comes to rest lightly on her chest, below the electrode pads. Her eyes stay on the monitor, lips closed, matching the last frame.", None),
    135: ("A still pause, eyes on the monitor. Her eyes leave the monitor and come back to the camera lens, her head turning to face forward. The hand slides slowly down from her chest and comes to rest open and flat on the blanket at her waist. One slow, even breath. She looks calmly straight into the camera lens, lips closed, matching the last frame.", None),
    150: ("A still pause. The hand rises slowly from the blanket, past her chest, to her cheek. The fingertips find the clear cannula tubing where it crosses her cheek and settle it gently, one small adjustment, then rest lightly on it; the tubing stays in place. Her head turns slightly toward the left side of the frame, her eyes going calmly a little to that side, lips closed, matching the last frame.", None),
    165: ("A still pause. The fingertips leave the tubing, which stays in place, and the hand lowers slowly, past her chest, to the blanket, where it comes to rest open and flat at her waist. Her head turns back to face forward. One slow breath out. She looks calmly just below the camera, lips closed, matching the last frame.", None),
    180: ("Her eyes go down to the blanket, her chin lowering slightly. The hand moves slowly to the middle of her lap and smooths the white blanket with the flat of the palm, one slow stroke away from her, then one more. The hand comes to rest palm down on the blanket over the middle of her lap. She keeps looking down at the blanket, lips closed, matching the last frame.", None),
    195: ("A still pause. The hand draws back slowly to her waist and rests open and flat on the blanket. Her chin lifts and her head makes one small, comfortable shift against the pillow, settling turned slightly toward the right side of the frame. Her eyes rest calmly on that side of the room. Lips closed, matching the last frame.", None),
    210: ("A still pause. Her head turns back to face forward and her eyes settle just past the camera. The hand rises slowly from the blanket to her forehead and its fingertips rub the forehead lightly at the hairline, once, slowly, then rest there, leaving her eyes uncovered. She looks calmly just past the camera, lips closed, matching the last frame.", None),
    225: ("A still pause. The hand comes slowly down from her forehead and settles flat on the middle of her chest, below the electrode pads. She breathes out slowly, her shoulders easing. Her head turns slightly toward the left side of the frame and her eyes go calmly to that side of the room. Lips closed, matching the last frame.", None),
    240: ("A still pause, eyes on the left side of the room. She blinks at a normal pace. Her eyes come slowly back to the camera lens and her head turns to face forward. The hand stays resting on her chest, the fingers shifting only slightly. She looks calmly straight into the camera lens, lips closed, matching the last frame.", None),
    255: ("A still pause, looking into the lens. Her lips move and she asks one short, clear, polite question in a calm voice, then her lips close again. A still pause. The hand slides slowly down from her chest and comes to rest open and flat on the blanket at her waist. She keeps looking into the camera lens with a polite, waiting look, lips closed, matching the last frame.",
          "What time is it, please?"),
    270: ("She holds the calm look into the lens for a few seconds, blinking at a normal pace. Her eyes then lift calmly to the monitor behind the bed on the right side of the frame, her head turning a little toward it and tilting slightly back. The fingers of the hand shift slightly on the blanket and settle. She keeps looking up at the monitor, lips closed, matching the last frame.", None),
    285: ("A still pause, eyes on the monitor. Her eyes leave the monitor and her head turns back to face forward. She blinks slowly, twice, her brows relaxed. The hand rises slowly from the blanket and its palm comes to rest lightly on her chest, below the electrode pads. She looks calmly just past the camera, lips closed, matching the last frame.", None),
    300: ("A still pause. The hand slides slowly down from her chest to her waist, smooths the blanket once with the flat of the palm, and rests open and flat on it. Her eyes move slowly to the far corner of the room on the left side of the frame, her head turning slightly that way. She keeps looking calmly at that corner, lips closed, matching the last frame.", None),
    315: ("A still pause, eyes on the corner. Her eyes come slowly back to the camera lens and her head turns to face forward. The fingers move to the top edge of the blanket at her waist and rest on it. One slow, even breath. She looks calmly straight into the camera lens, lips closed, matching the last frame.", None),
    330: ("She holds the calm look into the lens, blinking slowly. The fingers let go of the blanket edge and the hand comes to rest open and flat on the blanket. Her head settles back into the pillow, chin lifting slightly, and her eyes move calmly up to the ceiling above the camera. She keeps looking up at the ceiling, lips closed, matching the last frame.", None),
    345: ("She looks at the ceiling for a few seconds, breathing slowly and evenly. She blinks slowly. Her eyes come down from the ceiling and settle calmly just past the camera, her chin lowering to rest. The fingers on the blanket shift once, slightly, and are still. Her face is fully relaxed, eyes open, lips closed, matching the last frame.", None),
}

for s in range(0, 360, 15):
    e = s + 15
    beats, speech = B[s]
    (out / f"end_{e}s_prompt.txt").write_text(E_HEAD + "The only thing that changes is her pose: " + POSE[e][0] + E_TAIL, encoding="utf-8")
    dyn = f"Dynamic Description: The patient begins in the exact pose of the first frame, {POSE[s][1]}. " + RULE + beats + TAIL
    audio = (f'A calm, clear, quiet female voice says: "{speech}" Then ' + AMB[0].lower() + AMB[1:]) if speech else AMB
    (out / f"wan{s}-{e}s_en.txt").write_text(W_HEAD + dyn + W_STATIC + "Audio: " + audio, encoding="utf-8")
print(len(B), "slots written to", out)
