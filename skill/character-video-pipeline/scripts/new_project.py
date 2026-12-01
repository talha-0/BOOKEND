"""
Create the folder tree for a long-take video project with one or more videos.
Safe to re-run: existing files are never overwritten, so it also adds a video to a project.

    python new_project.py --root "ICU Patient" --videos V1_delirium_man V2_delirium_woman \
        --slots 1-30,30-45,45-75,75-105
    python new_project.py --root MyProject --videos V1_main --length 600 --clip 30

Video folder names should start with V and a digit (V1_..., V2_...): the Windows Join tool finds
the video folder by that prefix.
"""
import argparse
import csv
import re
import shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
VIDEO_DIRS = ["01_plan", "02_frames/start/_takes", "02_frames/end", "03_prompts", "04_raw/_takes",
              "05_post/120fps/_takes", "05_post/graded/_takes", "06_qc", "07_final/_takes", "08_results"]
SHARED_DIRS = ["_tools", "00_shared/scene/_candidates", "00_shared/characters", "00_shared/props",
               "00_shared/prompts", "00_shared/audio"]
TOOLS = ["_ffmpeg.py", "extract_frame.py", "analyze_clips.py", "fix_clips.py", "drop_dark_frames.py",
         "hf_batch.py", "hf_batch.ps1", "contact_sheet.py"]

README = """# {name}

Long-take video project. The decisions are in `00_shared/project.md`.

- `00_shared/`: one scene plate, one reference per character, prop sheets, prompts, audio. Never regenerated mid-project.
- `V<n>_<name>/`: one folder per video. Clips are named `<generator><start>-<end>s.mp4`.
- Start frames come only from `04_raw`. Older or rejected takes go in `_takes/` with `_t1`, `_t2`...
- `_tools/`: drag raw clips onto `Extract Last Frame.bat`; drag a folder onto `Join Clips.bat`.
"""


LIBRARY = """# Prompt library: {name}

Every prompt used in this project, with its model, settings, input images and the pick. Each prompt is
also saved as a .txt next to what it made. Paths are relative to `00_shared/`.

| # | Step | What | Model | Inputs | Prompt file | Picked | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
"""


def parse_slots(a):
    if a.slots:
        slots = []
        for part in a.slots.split(","):
            m = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*", part)
            if not m:
                raise SystemExit(f"Bad slot '{part}': use start-end in seconds, e.g. 30-60")
            slots.append((int(m.group(1)), int(m.group(2))))
        return slots
    if a.length:
        return [(s, min(s + a.clip, a.length)) for s in range(0, a.length, a.clip)]
    return []


def write_new(path, text):
    if path.exists():
        return False
    path.write_text(text, encoding="utf-8")
    return True


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", required=True, help="project folder (created if missing)")
    p.add_argument("--videos", nargs="+", required=True, help="video folder names, e.g. V1_delirium_man")
    p.add_argument("--slots", help="comma-separated clip slots in seconds, e.g. 1-30,30-45,45-75")
    p.add_argument("--length", type=int, help="video length in seconds (even slots, with --clip)")
    p.add_argument("--clip", type=int, default=30, help="clip length in seconds for --length (default 30)")
    p.add_argument("--prefix", default="wan", help="clip name prefix, e.g. wan or sd (default wan)")
    a = p.parse_args()

    root = Path(a.root)
    for v in a.videos:
        if not re.fullmatch(r"[A-Za-z0-9_\-]+", v):
            raise SystemExit(f"Video name '{v}' should use letters, digits, - and _ only")
        if not re.match(r"[Vv]\d", v):
            print(f"Note: '{v}' doesn't start with V<digit>; the Windows Join tool won't find its 07_final.")
    slots = parse_slots(a)
    created = []

    for d in SHARED_DIRS:
        (root / d).mkdir(parents=True, exist_ok=True)
    for v in a.videos:
        for d in VIDEO_DIRS:
            (root / v / d).mkdir(parents=True, exist_ok=True)

    tools = root / "_tools"
    for name in TOOLS:
        src, dst = SKILL / "scripts" / name, tools / name
        if src.is_file() and not dst.exists():
            shutil.copy2(src, dst)
            created.append(dst)
    for src in sorted((SKILL / "scripts" / "windows").glob("*.bat")):
        dst = tools / src.name
        if not dst.exists():
            shutil.copy2(src, dst)  # copied byte for byte: keeps CRLF line endings
            created.append(dst)

    template = (SKILL / "assets" / "project-template.md").read_text(encoding="utf-8")
    rows = "\n".join(f"| `{v}` | | | |" for v in a.videos)
    card = template.replace("{project name}", root.name).replace("{videos}", rows)
    if write_new(root / "00_shared" / "project.md", card):
        created.append(root / "00_shared" / "project.md")
    if write_new(root / "README.md", README.format(name=root.name)):
        created.append(root / "README.md")
    if write_new(root / "00_shared" / "prompts" / "library.md", LIBRARY.format(name=root.name)):
        created.append(root / "00_shared" / "prompts" / "library.md")

    for v in a.videos:
        plan = root / v / "01_plan" / "clip_plan.csv"
        if slots and not plan.exists():
            with plan.open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["clip", "start_s", "end_s", "length_s", "action", "end_pose", "speech", "status", "notes"])
                for s, e in slots:
                    length = e - s + (1 if s == 1 else 0)  # a first slot named 1-30 is 30 s long
                    w.writerow([f"{a.prefix}{s}-{e}s", s, e, length, "", "", "", "todo", ""])
            created.append(plan)

    print(f"Project: {root.resolve()}")
    print(f"Videos: {', '.join(a.videos)}" + (f" | {len(slots)} clip slots" if slots else " | no slots given"))
    for c in created:
        print(f"  + {c.relative_to(root)}")
    if not created:
        print("  (everything already existed; nothing overwritten)")


if __name__ == "__main__":
    main()
