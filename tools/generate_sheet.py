#!/usr/bin/env python3
"""Generate the canon reference sheets on a ComfyUI server (Illustrious XL v1.1).

Prompts use the locked blocks from tools/prompts/canon_blocks.json, which
tools/verify_prompts.py checks against MANHWA_MASTER_PRODUCTION_GUIDE.md.
The sheet list follows the guide Part 2 (master sheets, face closeups, outfit
sheets). The frame recipe follows Part 5.

Examples:
  python3 tools/generate_sheet.py --list
  python3 tools/generate_sheet.py --sheet manar-master --prompt-only
  python3 tools/generate_sheet.py --sheet manar-master --workflow-out /tmp/wf.json
  COMFYUI_URL=http://127.0.0.1:8188 python3 tools/generate_sheet.py --all

Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCKS_PATH = ROOT / "tools" / "prompts" / "canon_blocks.json"
MODEL_NAME = "Illustrious-XL-v1.1.safetensors"

# Settings locked for the whole project (GUIDE Part 5).
STEPS = 28
CFG = 5.5
SAMPLER = "euler_ancestral"
SCHEDULER = "normal"
CLIP_SKIP = -2

# Guide Part 2 sheet list. Sizes: landscape sheet 1280x800, face 1024x1024.
VIEWS = "character reference sheet, front view, three-quarter view, side view, back view, four face expressions, full body neutral standing pose, arms relaxed at sides"
OUTFIT_VIEWS = "character outfit sheet, front view and back view, full body neutral standing pose, arms relaxed at sides"

SHEETS = [
    {
        "id": "manar-master", "path": "references/manar/MASTER_SHEET.png", "character": "Manar",
        "hair": None, "outfit": "M-01", "size": [1280, 800], "seed": 4821,
        "pose": VIEWS, "expression": "neutral, soft gaze", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "manar-face", "path": "references/manar/FACE_CLOSEUP.png", "character": "Manar",
        "hair": None, "outfit": None, "size": [1024, 1024], "seed": 4822,
        "pose": "face closeup, front view, head and shoulders", "expression": "neutral, soft gaze",
        "camera": "close-up, eye level", "background": "flat light grey background",
        "lighting": "soft even studio light",
    },
    {
        "id": "usher-afro", "path": "references/usher/MASTER_SHEET_afro.png", "character": "Usher",
        "hair": "USHER-HAIR-01", "outfit": "U-01", "size": [1280, 800], "seed": 4831,
        "pose": VIEWS, "expression": "neutral, intense", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "usher-braids", "path": "references/usher/MASTER_SHEET_braids.png", "character": "Usher",
        "hair": "USHER-HAIR-02", "outfit": "U-02", "size": [1280, 800], "seed": 4832,
        "pose": VIEWS, "expression": "neutral, intense", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "usher-beanie", "path": "references/usher/MASTER_SHEET_beanie.png", "character": "Usher",
        "hair": "USHER-HAIR-03", "outfit": "U-03", "size": [1280, 800], "seed": 4833,
        "pose": VIEWS, "expression": "neutral, intense", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "usher-locs", "path": "references/usher/MASTER_SHEET_locs.png", "character": "Usher",
        "hair": "USHER-HAIR-04", "outfit": "U-01", "size": [1280, 800], "seed": 4834,
        "pose": VIEWS, "expression": "neutral, intense", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "usher-tapered", "path": "references/usher/MASTER_SHEET_tapered.png", "character": "Usher",
        "hair": "USHER-HAIR-05", "outfit": "U-01", "size": [1280, 800], "seed": 4835,
        "pose": VIEWS, "expression": "neutral, intense", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "usher-face", "path": "references/usher/FACE_CLOSEUP.png", "character": "Usher",
        "hair": "USHER-HAIR-01", "outfit": None, "size": [1024, 1024], "seed": 4836,
        "pose": "face closeup, front view, head and shoulders", "expression": "neutral, intense",
        "camera": "close-up, eye level", "background": "flat light grey background",
        "lighting": "soft even studio light",
    },
    {
        "id": "manar-outfit-m01", "path": "references/manar/OUTFIT_M-01.png", "character": "Manar",
        "hair": None, "outfit": "M-01", "size": [1280, 800], "seed": 4841,
        "pose": OUTFIT_VIEWS, "expression": "neutral, soft gaze", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "manar-outfit-m02", "path": "references/manar/OUTFIT_M-02.png", "character": "Manar",
        "hair": None, "outfit": "M-02", "size": [1280, 800], "seed": 4842,
        "pose": OUTFIT_VIEWS, "expression": "neutral, soft gaze", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "manar-outfit-m03", "path": "references/manar/OUTFIT_M-03.png", "character": "Manar",
        "hair": None, "outfit": "M-03", "size": [1280, 800], "seed": 4843,
        "pose": OUTFIT_VIEWS, "expression": "neutral, soft gaze", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "usher-outfit-u01", "path": "references/usher/OUTFIT_U-01.png", "character": "Usher",
        "hair": "USHER-HAIR-01", "outfit": "U-01", "size": [1280, 800], "seed": 4844,
        "pose": OUTFIT_VIEWS, "expression": "neutral, intense", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "usher-outfit-u02", "path": "references/usher/OUTFIT_U-02.png", "character": "Usher",
        "hair": "USHER-HAIR-02", "outfit": "U-02", "size": [1280, 800], "seed": 4845,
        "pose": OUTFIT_VIEWS, "expression": "neutral, intense", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
    {
        "id": "usher-outfit-u03", "path": "references/usher/OUTFIT_U-03.png", "character": "Usher",
        "hair": "USHER-HAIR-03", "outfit": "U-03", "size": [1280, 800], "seed": 4846,
        "pose": OUTFIT_VIEWS, "expression": "neutral, intense", "camera": "full body, eye level",
        "background": "flat light grey background", "lighting": "soft even studio light",
    },
]


def load_blocks() -> dict:
    return json.loads(BLOCKS_PATH.read_text(encoding="utf-8"))


def build_prompt(sheet: dict, blocks: dict, glasses: bool = False) -> str:
    """Build the GUIDE Part 5 frame recipe prompt from the locked blocks."""
    char_block = blocks["blocks"]["MANAR_BLOCK" if sheet["character"] == "Manar" else "USHER_BLOCK"]
    lines = [char_block]
    if sheet.get("hair"):
        lines.append("Hair: " + blocks["usher_hair"][sheet["hair"]])
    if sheet.get("outfit"):
        outfit = blocks["outfits"][sheet["outfit"]]
        if "GLASSES_M" in outfit:
            if glasses:
                outfit = outfit.replace("optional GLASSES_M", blocks["blocks"]["GLASSES_M"])
            else:
                outfit = outfit.replace(", optional GLASSES_M", "")
        lines.append("Outfit: " + outfit)
    lines.append("Pose and action: " + sheet["pose"])
    lines.append("Expression: " + sheet["expression"])
    lines.append("Camera: " + sheet["camera"])
    lines.append("Background: " + sheet["background"])
    lines.append("Lighting: " + sheet["lighting"])
    lines.append(blocks["blocks"]["STYLE_BLOCK"])
    return "\n".join(lines)


def build_negative(blocks: dict) -> str:
    return blocks["blocks"]["NEGATIVE_BLOCK"]


def build_workflow(sheet: dict, positive: str, negative: str, seed: int | None = None) -> dict:
    """ComfyUI API workflow: checkpoint -> clip skip -> text -> latent -> sampler -> decode -> save."""
    width, height = sheet["size"]
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": MODEL_NAME}},
        "2": {"class_type": "CLIPSetLastLayer", "inputs": {"clip": ["1", 1], "stop_at_clip_layer": CLIP_SKIP}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": positive}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": negative}},
        "5": {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
        "6": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["1", 0], "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0],
                "seed": sheet["seed"] if seed is None else seed,
                "steps": STEPS, "cfg": CFG, "sampler_name": SAMPLER, "scheduler": SCHEDULER, "denoise": 1.0,
            },
        },
        "7": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveImage", "inputs": {"images": ["7", 0], "filename_prefix": "manhwa_" + sheet["id"]}},
    }


def http_json(url: str, payload: dict | None = None, timeout: int = 30) -> dict:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def submit(server: str, workflow: dict) -> str:
    client_id = str(uuid.uuid4())
    res = http_json(server.rstrip("/") + "/prompt", {"prompt": workflow, "client_id": client_id})
    if "prompt_id" not in res:
        raise RuntimeError(f"ComfyUI did not accept the prompt: {res}")
    return res["prompt_id"]


def wait_for_image(server: str, prompt_id: str, timeout: int) -> dict:
    deadline = time.time() + timeout
    base = server.rstrip("/")
    while time.time() < deadline:
        hist = http_json(f"{base}/history/{prompt_id}")
        entry = hist.get(prompt_id)
        if entry:
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI error: {json.dumps(status.get('messages', []))[:800]}")
            images = []
            for out in entry.get("outputs", {}).values():
                images.extend(out.get("images", []))
            if images:
                return images[0]
        time.sleep(2)
    raise TimeoutError(f"ComfyUI did not finish prompt {prompt_id} in {timeout}s")


def download_image(server: str, image: dict, dest: Path) -> None:
    query = urllib.parse.urlencode({"filename": image["filename"], "subfolder": image.get("subfolder", ""), "type": image.get("type", "output")})
    req = urllib.request.Request(server.rstrip("/") + "/view?" + query)
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def find_sheet(sheet_id: str) -> dict:
    for s in SHEETS:
        if s["id"] == sheet_id:
            return s
    raise SystemExit(f"Unknown sheet id: {sheet_id}. Use --list.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate canon reference sheets with ComfyUI + Illustrious XL v1.1.")
    ap.add_argument("--list", action="store_true", help="List sheet ids and output paths")
    ap.add_argument("--sheet", action="append", help="Sheet id to generate (repeatable)")
    ap.add_argument("--all", action="store_true", help="Generate every sheet")
    ap.add_argument("--seed", type=int, default=None, help="Override seed for all sheets")
    ap.add_argument("--glasses", action="store_true", help="Add GLASSES_M for M-02 outfit prompts")
    ap.add_argument("--server", default=os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188"))
    ap.add_argument("--prompt-only", action="store_true", help="Print prompt and negative only")
    ap.add_argument("--workflow-out", help="Write the ComfyUI API workflow JSON to this path and do not submit")
    ap.add_argument("--force", action="store_true", help="Regenerate even if the output file exists")
    ap.add_argument("--timeout", type=int, default=900, help="Seconds to wait per image")
    args = ap.parse_args()

    if args.list:
        for s in SHEETS:
            print(f"{s['id']:20s} {s['size'][0]}x{s['size'][1]}  {s['path']}")
        return 0

    blocks = load_blocks()
    if not args.all and not args.sheet:
        ap.error("Use --list, --all or --sheet ID")

    targets = SHEETS if args.all else [find_sheet(i) for i in args.sheet]
    failures = 0
    for sheet in targets:
        positive = build_prompt(sheet, blocks, glasses=args.glasses)
        negative = build_negative(blocks)
        if args.prompt_only:
            print(f"=== {sheet['id']} -> {sheet['path']} ===")
            print(positive)
            print("NEGATIVE: " + negative)
            continue
        workflow = build_workflow(sheet, positive, negative, seed=args.seed)
        if args.workflow_out:
            Path(args.workflow_out).write_text(json.dumps(workflow, indent=2), encoding="utf-8")
            print(f"Wrote workflow for {sheet['id']} to {args.workflow_out}")
            continue
        dest = ROOT / sheet["path"]
        if dest.exists() and not args.force:
            print(f"SKIP {sheet['id']}: {sheet['path']} exists (use --force)")
            continue
        print(f"QUEUE {sheet['id']} -> {sheet['path']}")
        try:
            prompt_id = submit(args.server, workflow)
            image = wait_for_image(args.server, prompt_id, args.timeout)
            download_image(args.server, image, dest)
            print(f"SAVED {dest}")
        except Exception as exc:  # noqa: BLE001 - report and continue with the next sheet
            failures += 1
            print(f"FAIL {sheet['id']}: {exc}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
