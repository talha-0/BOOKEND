"""
Run one Higgsfield job N times in parallel, download the results, and optionally tile them into
a contact sheet. Needs the Higgsfield CLI, logged in, with a workspace selected.

    python hf_batch.py soul_cinematic --prompt-file woman.txt --param aspect_ratio=16:9 \
        --param quality=2k --count 4 --out characters/woman/_candidates/soul --tag soul --sheet
    python hf_batch.py nano_banana_pro --prompt-file add_person.txt --image scene.png --image face.png \
        --param aspect_ratio=16:9 --param resolution=2k --count 4 --out cand --tag place --sheet
    python hf_batch.py wan3_0 --prompt-file wan45-75s_en.txt --start-image start_45s.png \
        --end-image end_75s.png --param duration=30 --param resolution=1080p \
        --param aspect_ratio=16:9 --param generate_audio=false --count 1 --out V2/04_raw --tag wan45-75s

Image order matters: the first --image is "the first image" in a Nano Banana prompt.
The prompt goes to the CLI on stdin, so quotes and % signs in prompts are safe.

The --out folder becomes a self-contained run folder: <tag>_prompt.txt, copies of the input images
(input1_…, input2_…, input-start_…, input-end_…), the outputs, <tag>_jobs.json and <tag>_run.md
with the command to reproduce the run. Give every run its own folder.
"""
import argparse
import concurrent.futures
import json
from datetime import datetime
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
GENERIC = {"sheet", "ref", "face", "scene", "turnaround", "image"}


def find_cli():
    for name in ("higgsfield", "hf", "higgs"):
        path = shutil.which(name)
        if path:
            return path
    if sys.platform == "win32" and "WindowsApps" in sys.executable:
        raise SystemExit("Higgsfield CLI not visible from this Python: the Microsoft Store Python hides "
                         r"AppData\Roaming\npm. Use scripts\hf_batch.ps1 (same options) or a python.org Python.")
    raise SystemExit("Higgsfield CLI not found. Install it and run `higgsfield auth login`.")


def parse_json(text):
    """The CLI prints a JSON array with --json; tolerate log lines before it."""
    for start_char in ("[", "{"):
        i = text.find(start_char)
        if i != -1:
            try:
                data = json.loads(text[i:])
                return data if isinstance(data, list) else [data]
            except json.JSONDecodeError:
                continue
    return None


def run_one(cli, base_cmd, prompt, n, timeout):
    p = subprocess.run(base_cmd, input=prompt, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    jobs = parse_json(p.stdout)
    if not jobs:
        return n, None, (p.stderr or p.stdout).strip()[-800:]
    return n, jobs[0], None


def download(url, dest):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https":
        raise ValueError(f"refusing non-https URL: {url}")
    urllib.request.urlretrieve(url, dest)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("model", help="job type, e.g. soul_cinematic, nano_banana_pro, wan3_0")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt-file")
    g.add_argument("--prompt")
    p.add_argument("--image", action="append", default=[], help="reference image (repeat; order matters)")
    p.add_argument("--start-image")
    p.add_argument("--end-image")
    p.add_argument("--param", action="append", default=[], help="model param key=value (repeat)")
    p.add_argument("--count", type=int, default=4)
    p.add_argument("--out", required=True, help="output folder")
    p.add_argument("--tag", required=True, help="file name stem, e.g. soul -> soul_1.png")
    p.add_argument("--sheet", action="store_true", help="also write <tag>_sheet.jpg")
    p.add_argument("--timeout-min", type=int, default=20)
    a = p.parse_args()

    prompt = Path(a.prompt_file).read_text(encoding="utf-8").strip() if a.prompt_file else a.prompt
    cli = find_cli()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    # The run folder is self-contained: the prompt, copies of the exact input images (numbered in the
    # order they are passed), the outputs, the job log and a run file with the command to reproduce it.
    inputs = []  # (label, copied path, source path)
    def copy_input(path, label):
        src = Path(path).resolve()
        # Generic names (sheet.png, ref.png...) get their folder name so the copy says what it is
        name = f"{src.parent.name}_{src.name}" if src.stem in GENERIC else src.name
        dst = out.resolve() / f"{label}_{name}"
        if src != dst:
            shutil.copy2(src, dst)
        inputs.append((label, dst, src))
    for i, img in enumerate(a.image, 1):
        copy_input(img, f"input{i}")
    if a.start_image:
        copy_input(a.start_image, "input-start")
    if a.end_image:
        copy_input(a.end_image, "input-end")
    (out / f"{a.tag}_prompt.txt").write_text(prompt + "\n", encoding="utf-8")

    cmd = [cli, "generate", "create", a.model]
    flag = {"input-start": "--start-image", "input-end": "--end-image"}
    for label, dst, _ in inputs:
        cmd += [flag.get(label, "--image"), str(dst)]
    for kv in a.param:
        if "=" not in kv:
            raise SystemExit(f"--param needs key=value, got '{kv}'")
        k, v = kv.split("=", 1)
        cmd += [f"--{k}", v]
    cmd += ["--wait", "--wait-timeout", f"{a.timeout_min}m", "--json"]

    rerun = [f"python hf_batch.py {a.model} --prompt-file {a.tag}_prompt.txt"]
    rerun += [f"{flag.get(label, '--image')} {dst.name}" for label, dst, _ in inputs]
    rerun += [f"--param {kv}" for kv in a.param] + [f"--count {a.count} --out . --tag {a.tag}_rerun"]
    run = [f"# Run: {a.tag}", "", f"- Date: {datetime.now():%Y-%m-%d %H:%M}", f"- Model: {a.model}",
           f"- Settings: {', '.join(a.param) or 'defaults'}", f"- Count: {a.count}",
           f"- Prompt: {a.tag}_prompt.txt", "- Inputs, in the order given:"]
    run += [f"  - {label}: {dst.name}  (copied from {src})" for label, dst, src in inputs] or ["  - none (text only)"]
    run += [f"- Outputs: {a.tag}_1… and {a.tag}_jobs.json", "",
            "Re-run from this folder (hf_batch is in the project's _tools):", "", "```", " ".join(rerun), "```"]
    (out / f"{a.tag}_run.md").write_text("\n".join(run) + "\n", encoding="utf-8")

    print(f"Submitting {a.count} x {a.model} ...")
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.count) as ex:
        futs = [ex.submit(run_one, cli, cmd, prompt, n, a.timeout_min * 60 + 120) for n in range(1, a.count + 1)]
        for f in concurrent.futures.as_completed(futs):
            n, job, err = f.result()
            results[n] = (job, err)

    log, files = [], []
    for n in sorted(results):
        job, err = results[n]
        if err or not job:
            print(f"  {a.tag}_{n}: FAILED - {err}")
            log.append({"n": n, "error": err})
            continue
        url, status = job.get("result_url"), job.get("status")
        if status != "completed" or not url:
            print(f"  {a.tag}_{n}: status {status}")
            log.append({"n": n, "id": job.get("id"), "status": status})
            continue
        ext = Path(urllib.parse.urlparse(url).path).suffix or ".bin"
        dest = out / f"{a.tag}_{n}{ext}"
        if dest.exists():
            dest = out / f"{a.tag}_{n}_{job.get('id', 'new')[:8]}{ext}"
        download(url, dest)
        params = job.get("params") or {}
        size = f"{params.get('width')}x{params.get('height')}" if params.get("width") else ""
        print(f"  {dest.name}  {size}")
        files.append(dest)
        log.append({"n": n, "id": job.get("id"), "status": status, "url": url, "file": dest.name,
                    "width": params.get("width"), "height": params.get("height")})

    (out / f"{a.tag}_jobs.json").write_text(json.dumps({
        "model": a.model, "settings": a.param,
        "inputs": [{"label": label, "file": dst.name, "source": str(src)} for label, dst, src in inputs],
        "prompt": prompt, "jobs": log}, indent=2), encoding="utf-8")
    if a.sheet and len(files) > 0 and all(f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".mp4") for f in files):
        from contact_sheet import make_sheet
        sheet = make_sheet(files, out / f"{a.tag}_sheet.jpg", cols=2 if len(files) > 1 else 1)
        print(f"Sheet: {sheet}")
    print(f"{len(files)} of {a.count} saved to {out}")


if __name__ == "__main__":
    main()
