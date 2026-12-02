"""Packs skills/character-video-pipeline into dist/character-video-pipeline.zip, the file to upload as a custom
skill (the zip holds one folder, character-video-pipeline/, with SKILL.md at its top)."""
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = root / "skills" / "character-video-pipeline"
out = root / "dist" / "character-video-pipeline.zip"
out.parent.mkdir(exist_ok=True)
files = sorted(p for p in src.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in files:
        info = zipfile.ZipInfo(str(Path("character-video-pipeline") / p.relative_to(src)).replace("\\", "/"), date_time=(2026, 12, 2, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, p.read_bytes())
print(out, len(files), "files", out.stat().st_size // 1024, "KB")
