#!/usr/bin/env python3
"""CPU practice run for the manhwa pipeline.

Runs every stage that does not need a GPU:
1. Law check (tools/check_law.py).
2. Import verification (tools/verify_imports.py).
3. Font load check for all manifest fonts.
4. A lettering/layout practice panel at 800 x 1280 using the WORLD BIBLE palettes
   (warm Manar side, cool Usher side) and the OFL fonts.
5. Writes verification_logs/practice_panel.png and verification_logs/practice_run.md.

Needs Pillow. Run with the local venv:
  tools/.cache/venv/bin/python tools/practice_run.py
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow is missing. Install it first: pip install pillow")


def run(cmd: list[str]) -> tuple[int, str]:
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def load_font(rel: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(ROOT / rel), size)


def wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main() -> int:
    steps: list[str] = []
    failed = False

    for label, cmd in [
        ("Law check", [sys.executable, str(ROOT / "tools" / "check_law.py")]),
        ("Import verification", [sys.executable, str(ROOT / "tools" / "verify_imports.py")]),
    ]:
        code, out = run(cmd)
        steps.append(f"### {label}\n\nExit code: {code}\n\n```\n{out}\n```\n")
        if code != 0:
            failed = True

    manifest = json.loads((ROOT / "tools" / "manifest.json").read_text(encoding="utf-8"))

    # Font load check.
    font_results = []
    try:
        for f in manifest["fonts"]:
            for rel in f["files"]:
                load_font(rel, 24)
                font_results.append(rel)
        steps.append("### Fonts\n\nLoaded: " + ", ".join(font_results) + "\n")
    except Exception as exc:
        failed = True
        steps.append(f"### Fonts\n\nFAILED: {exc}\n")

    # Practice panel: two vertical halves, warm (Manar) and cool (Usher).
    out_png = ROOT / "verification_logs" / "practice_panel.png"
    try:
        W, H = 800, 1280
        img = Image.new("RGB", (W, H), (246, 236, 218))
        d = ImageDraw.Draw(img)
        # Warm half (Manar, Lebanon).
        d.rectangle([0, 0, W // 2, H], fill=(246, 236, 218))
        d.rectangle([W // 2, 0, W, H], fill=(38, 52, 74))
        # Shared accent band (connection).
        d.rectangle([0, 520, W, 560], fill=(224, 160, 72))
        # Header.
        title_font = load_font("assets/fonts/Anton-Regular.ttf", 46)
        head_font = load_font("assets/fonts/ComicNeue-Bold.ttf", 26)
        body_font = load_font("assets/fonts/ComicNeue-Regular.ttf", 22)
        sfx_font = load_font("assets/fonts/Bangers-Regular.ttf", 54)
        note_font = load_font("assets/fonts/PatrickHand-Regular.ttf", 24)

        d.text((40, 40), "PRACTICE RUN", font=title_font, fill=(45, 32, 24))
        d.text((40, 100), "Manar / Lebanon", font=head_font, fill=(61, 43, 31))
        d.text((W // 2 + 30, 100), "Usher / South Africa", font=head_font, fill=(238, 240, 244))

        # Speech bubbles (simple white rounded boxes with tails).
        def bubble(x, y, w, text, dark=False):
            lines = wrap(d, text, body_font, w - 36)
            h = 28 + len(lines) * 28
            fill = (250, 248, 244) if not dark else (238, 240, 244)
            d.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=fill, outline=(60, 50, 40), width=3)
            ty = y + 14
            for ln in lines:
                d.text((x + 18, ty), ln, font=body_font, fill=(35, 30, 26))
                ty += 28
            return y + h

        bubble(30, 180, 330, "Practice frame: warm palette, law check passed.", False)
        bubble(W // 2 + 30, 180, 340, "Practice frame: cool palette, shared amber accent.", True)
        bubble(30, 640, 330, "Lettering with Comic Neue. SFX with Bangers.", False)
        bubble(W // 2 + 30, 640, 340, "Notes with Patrick Hand. Headlines with Anton.", True)

        # SFX.
        d.text((70, 900), "WHOOSH", font=sfx_font, fill=(196, 130, 122), stroke_width=3, stroke_fill=(45, 32, 24))
        d.text((W // 2 + 60, 900), "PING!", font=sfx_font, fill=(224, 172, 140), stroke_width=3, stroke_fill=(20, 24, 34))

        # Note strip.
        d.rectangle([0, H - 140, W, H], fill=(30, 34, 42))
        d.text((30, H - 122), "CPU practice run, not canon art. No generated characters.", font=note_font, fill=(238, 230, 214))
        d.text((30, H - 86), "Date: " + dt.date.today().isoformat(), font=note_font, fill=(200, 200, 205))

        img.save(out_png)
        steps.append(
            "### Practice panel\n\n"
            f"Saved `verification_logs/practice_panel.png` ({W} x {H}).\n"
            "Palettes: Manar warm cream/terracotta/amber; Usher cool slate/deep blue; shared amber accent.\n"
            "This is a layout and lettering test only. It is not canon art.\n"
        )
    except Exception as exc:
        failed = True
        steps.append(f"### Practice panel\n\nFAILED: {exc}\n")

    # GPU note: what this run cannot cover.
    steps.append(
        "### Not covered on this machine\n\n"
        "- Image generation (ComfyUI + Illustrious XL), LoRA training (kohya_ss), upscaling (Real-ESRGAN): need a GPU.\n"
        "- See the compute provider list in TOOLS_AND_LICENSES.md Section 4 and `compute_providers` in tools/manifest.json.\n"
    )

    status = "FAILED" if failed else "PASSED"
    log = ROOT / "verification_logs" / "practice_run.md"
    log.write_text(
        f"# Practice run log\n\n"
        f"- Date: {dt.datetime.now().isoformat(timespec='seconds')}\n"
        f"- Status: **{status}**\n"
        f"- Machine: CPU only (workspace)\n\n" + "\n".join(steps),
        encoding="utf-8",
    )
    print(f"Practice run {status}. Log: verification_logs/practice_run.md")
    print(f"Panel: verification_logs/practice_panel.png")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
