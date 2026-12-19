#!/usr/bin/env python3
"""Push the canon sheet notebook to Kaggle, run it on GPU T4 x2 and fetch the sheets.

Needs Kaggle API credentials in the environment:
  KAGGLE_USERNAME  - your Kaggle username
  KAGGLE_KEY       - your Kaggle API key (Kaggle -> Settings -> API -> Create New Token)

In Freebuff, save these in Settings -> Project settings -> Secrets. Do not paste
them in chat or put them in a file in this repo.

Examples:
  python3 tools/kaggle_run.py --dry-run
  python3 tools/kaggle_run.py
  python3 tools/kaggle_run.py --timeout 7200

Only the Python standard library is used, plus the Kaggle CLI installed into the
git-ignored tools/.cache/kaggle-venv.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK = ROOT / "tools" / "notebooks" / "kaggle_illustrious.ipynb"
CACHE = ROOT / "tools" / ".cache"
VENV = CACHE / "kaggle-venv"
CLI = VENV / "bin" / "kaggle"
STAGING = CACHE / "kaggle_push"
DEFAULT_OUT = CACHE / "kaggle_out"


def run(cmd: list[str], check: bool = True, env: dict | None = None) -> subprocess.CompletedProcess:
    print("$", " ".join(cmd), flush=True)
    proc = subprocess.run(cmd, text=True, capture_output=True, env=env)
    if proc.stdout.strip():
        print(proc.stdout.strip(), flush=True)
    if proc.stderr.strip():
        print(proc.stderr.strip(), file=sys.stderr, flush=True)
    if check and proc.returncode != 0:
        raise SystemExit(f"Command failed with exit code {proc.returncode}: {' '.join(cmd)}")
    return proc


def ensure_cli() -> None:
    if CLI.exists():
        return
    print("Installing the Kaggle CLI into tools/.cache/kaggle-venv ...", flush=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    run([sys.executable, "-m", "venv", str(VENV)])
    run([str(VENV / "bin" / "pip"), "install", "-q", "kaggle"])


def write_staging(username: str, slug: str) -> dict:
    STAGING.mkdir(parents=True, exist_ok=True)
    shutil.copy2(NOTEBOOK, STAGING / NOTEBOOK.name)
    meta = {
        "id": f"{username}/{slug}",
        "title": "Manhwa Illustrious Sheets",
        "code_file": NOTEBOOK.name,
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": True,
        "enable_internet": True,
        # NvidiaTeslaT4 is the Kaggle "GPU T4 x2" option. Without it the CLI picks P100.
        "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": [],
    }
    (STAGING / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


def fetch_outputs(cli: str, kernel_id: str, out_dir: Path, env: dict) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    run([cli, "kernels", "output", kernel_id, "-p", str(out_dir)], check=False, env=env)
    zip_path = out_dir / "manhwa_references.zip"
    if not zip_path.exists():
        print(f"No {zip_path} in the Kaggle output.", file=sys.stderr)
        return 1
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        bad = [n for n in names if not n.startswith("references/") or ".." in Path(n).parts]
        if bad:
            raise SystemExit(f"Refusing to extract unexpected paths from {zip_path}: {bad[:5]}")
        zf.extractall(ROOT)
        images = [n for n in names if n.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
    print(f"Extracted {len(images)} image(s) into references/:")
    for name in sorted(images):
        print("  " + name)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Run tools/notebooks/kaggle_illustrious.ipynb on Kaggle GPU T4 x2 and fetch the sheets.")
    ap.add_argument("--id", default="manhwa-illustrious-sheets", help="Kernel slug on Kaggle")
    ap.add_argument("--timeout", type=int, default=7200, help="Seconds to wait for the run to finish")
    ap.add_argument("--poll", type=int, default=20, help="Seconds between status checks")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="Folder for downloaded Kaggle output")
    ap.add_argument("--dry-run", action="store_true", help="Write the metadata file only and stop")
    args = ap.parse_args()

    username = os.environ.get("KAGGLE_USERNAME", "").strip()
    key = os.environ.get("KAGGLE_KEY", "").strip()

    if args.dry_run and not username:
        username = "your-username"
    if not username or not key:
        if args.dry_run:
            meta = write_staging(username, args.id)
            print(json.dumps(meta, indent=2))
            return 0
        print(
            "Missing Kaggle credentials.\n"
            "Save KAGGLE_USERNAME and KAGGLE_KEY in Settings -> Project settings -> Secrets.\n"
            "Get the key from Kaggle: Settings -> API -> Create New Token.",
            file=sys.stderr,
        )
        return 2

    meta = write_staging(username, args.id)
    kernel_id = meta["id"]
    if args.dry_run:
        print(json.dumps(meta, indent=2))
        return 0

    env = dict(os.environ)
    env["KAGGLE_USERNAME"] = username
    env["KAGGLE_KEY"] = key

    ensure_cli()
    cli = str(CLI)
    out_dir = Path(args.out)
    run([cli, "kernels", "push", "-p", str(STAGING)], env=env)

    deadline = time.time() + args.timeout
    final = ""
    while time.time() < deadline:
        proc = run([cli, "kernels", "status", kernel_id], check=False, env=env)
        text = (proc.stdout + " " + proc.stderr).lower()
        if "complete" in text:
            final = "complete"
            break
        if "error" in text or "cancel" in text:
            final = "error"
            break
        print(f"Status: still working. Next check in {args.poll}s ...", flush=True)
        time.sleep(args.poll)

    code = fetch_outputs(cli, kernel_id, out_dir, env)
    if final != "complete":
        print(f"Kaggle run did not complete (state: {final or 'timeout'}). Check the notebook log on Kaggle.", file=sys.stderr)
        return 1
    return code


if __name__ == "__main__":
    sys.exit(main())
