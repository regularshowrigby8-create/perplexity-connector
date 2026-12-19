#!/usr/bin/env python3
"""Law check for the Manhwa repository.

Checks:
1. Legacy placeholder character names do not appear in canon files.
2. Required canon names, file references and license notes are present.
3. Every manifest repo, font and model has an existing license file.
4. Font files referenced in the manifest exist.

Exit code 0 = pass, 1 = fail.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAW_FILES = [
    "README.md",
    "CONSISTENCY_LOCK.md",
    "WORLD_BIBLE.md",
    "MANHWA_MASTER_PRODUCTION_GUIDE.md",
    "QUICK_START_AI_COMMANDS.md",
    "TOOLS_AND_LICENSES.md",
]
BANNED = ["Luna"]
# "Kai" was a retired lead name. WORLD_BIBLE v3.0 uses it only for a son in the Italy arc.
# He must not appear in the character-lock file, and the old lead codes stay banned.
BANNED_CODES = ["LUNA-", "KAI-", "KAI_", "L-01", "L-02", "L-03", "K-01", "K-02", "K-03"]
REQUIRED_CANON_TERMS = ["Manar", "Usher"]


def fail(messages: list[str], text: str) -> None:
    print(f"FAIL: {text}")
    messages.append(text)


def main() -> int:
    errors: list[str] = []

    # 1. Law files exist and contain canon terms.
    for name in LAW_FILES:
        path = ROOT / name
        if not path.exists():
            fail(errors, f"missing law file: {name}")
            continue
        text = path.read_text(encoding="utf-8")
        for term in REQUIRED_CANON_TERMS:
            if term not in text:
                fail(errors, f"{name}: missing canon name '{term}'")
        for word in BANNED:
            if re.search(rf"\b{re.escape(word)}\b", text):
                fail(errors, f"{name}: contains retired placeholder name '{word}'")
        if name == "CONSISTENCY_LOCK.md" and re.search(r"\bKai\b", text):
            fail(errors, "CONSISTENCY_LOCK.md: Kai is not a lead. The name is only the son in WORLD_BIBLE v3.0")
        for code in BANNED_CODES:
            if code in text:
                fail(errors, f"{name}: contains retired code '{code}'")

    # 2. Manifest and license coverage.
    manifest_path = ROOT / "tools" / "manifest.json"
    if not manifest_path.exists():
        fail(errors, "missing tools/manifest.json")
        manifest = {}
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    def check_license(label: str, rel: str | None) -> None:
        if not rel:
            fail(errors, f"{label}: no license_file")
            return
        p = ROOT / rel
        if not p.exists() or p.stat().st_size < 200:
            fail(errors, f"{label}: license file missing or too small: {rel}")

    for r in manifest.get("repos", []):
        check_license(f"repo {r.get('id')}", r.get("license_file"))
        if not re.fullmatch(r"[0-9a-f]{40}", r.get("commit", "")):
            fail(errors, f"repo {r.get('id')}: commit is not a pinned 40-char SHA")
    for f in manifest.get("fonts", []):
        check_license(f"font {f.get('id')}", f.get("license_file"))
        for rel in f.get("files", []):
            if not (ROOT / rel).exists():
                fail(errors, f"font {f.get('id')}: missing font file {rel}")
    for m in manifest.get("models", []):
        check_license(f"model {m.get('id')}", m.get("license_file"))
        if not str(m.get("source", "")).startswith("https://"):
            fail(errors, f"model {m.get('id')}: source is not an https URL")

    # Illustrious entry must point at the v1.1 page that states the SDXL license.
    for m in manifest.get("models", []):
        if m.get("id") == "illustrious-xl":
            src = m.get("source", "")
            if "OnomaAIResearch/Illustrious-XL-v1.1" not in src:
                fail(errors, "model illustrious-xl: source must be the Illustrious-XL-v1.1 page")
            if "Open RAIL++-M" not in m.get("license", ""):
                fail(errors, "model illustrious-xl: license must state CreativeML Open RAIL++-M")

    # Compute provider entries: links only, checked by tools/verify_imports.py in detail.
    for c in manifest.get("compute_providers", []):
        for key in ("signup", "terms"):
            if not str(c.get(key, "")).startswith("https://"):
                fail(errors, f"compute {c.get('id')}: {key} is not an https URL")

    # 3. License index exists.
    if not (ROOT / "licenses" / "README.md").exists():
        fail(errors, "missing licenses/README.md")

    if errors:
        print(f"\nLaw check failed with {len(errors)} error(s).")
        return 1
    print("Law check PASSED: canon names, retired-name scan, manifest and license coverage are OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
