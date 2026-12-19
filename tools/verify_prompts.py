#!/usr/bin/env python3
"""Check that tools/prompts/canon_blocks.json matches the law file word for word.

The guide (MANHWA_MASTER_PRODUCTION_GUIDE.md) is law. The JSON copy is used by
tools/generate_sheet.py so prompts are never retyped by hand.

Exit code 0 = pass, 1 = fail.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    guide = (ROOT / "MANHWA_MASTER_PRODUCTION_GUIDE.md").read_text(encoding="utf-8")
    data = json.loads((ROOT / "tools" / "prompts" / "canon_blocks.json").read_text(encoding="utf-8"))

    errors: list[str] = []
    checked = 0

    groups = [("block", data.get("blocks", {})), ("hair", data.get("usher_hair", {})), ("outfit", data.get("outfits", {}))]
    for kind, items in groups:
        for key, text in items.items():
            checked += 1
            if text not in guide:
                errors.append(f"{kind} {key}: text does not appear in {data.get('source')}")

    # Every outfit and hair code in the law must also be in the JSON.
    for key in ("M-01", "M-02", "M-03", "U-01", "U-02", "U-03"):
        if key not in data.get("outfits", {}):
            errors.append(f"outfit {key}: missing from canon_blocks.json")
    for n in range(1, 6):
        key = f"USHER-HAIR-0{n}"
        if key not in data.get("usher_hair", {}):
            errors.append(f"hair {key}: missing from canon_blocks.json")

    print(f"Prompt blocks checked against law: {checked}")
    if errors:
        print(f"Prompt check FAILED with {len(errors)} error(s):")
        for e in errors:
            print(f"- {e}")
        return 1
    print("Prompt check PASSED: canon_blocks.json matches MANHWA_MASTER_PRODUCTION_GUIDE.md word for word.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
