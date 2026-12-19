#!/usr/bin/env python3
"""Verify that the approved tool stack and licenses are fully present.

Checks, from tools/manifest.json:
1. Every pinned repo is imported in tools/repos/<id> at the exact pinned commit.
2. Every repo license file exists and is not empty.
3. Every font file exists, every font and model license file exists.
4. Every model source URL is https and its license file exists.
5. Every compute provider entry has https links for signup and terms.

Exit code 0 = pass, 1 = fail.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git_head(repo_dir: Path) -> str | None:
    if not (repo_dir / ".git").exists():
        return None
    try:
        out = subprocess.run(
            ["git", "-C", str(repo_dir), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True,
        )
        return out.stdout.strip()
    except Exception:
        return None


def main() -> int:
    manifest = json.loads((ROOT / "tools" / "manifest.json").read_text(encoding="utf-8"))
    errors: list[str] = []
    ok_repos = 0

    def has_file(label: str, rel: str | None, min_size: int = 200) -> bool:
        if not rel:
            errors.append(f"{label}: no file path")
            return False
        p = ROOT / rel
        if not p.exists() or p.stat().st_size < min_size:
            errors.append(f"{label}: missing or too small: {rel}")
            return False
        return True

    for r in manifest.get("repos", []):
        rid = r.get("id", "?")
        head = git_head(ROOT / "tools" / "repos" / rid)
        if head is None:
            errors.append(f"repo {rid}: not imported (run tools/import-tools.sh)")
        elif head != r.get("commit"):
            errors.append(f"repo {rid}: HEAD {head[:8]} != pinned {str(r.get('commit'))[:8]}")
        else:
            ok_repos += 1
        if has_file(f"repo {rid} license", r.get("license_file")):
            pass

    fonts_ok = 0
    for f in manifest.get("fonts", []):
        fid = f.get("id", "?")
        has_file(f"font {fid} license", f.get("license_file"))
        files = f.get("files", [])
        if not files:
            errors.append(f"font {fid}: no font files listed")
        for rel in files:
            if has_file(f"font {fid} file", rel, min_size=1000):
                fonts_ok += 1

    models_ok = 0
    for m in manifest.get("models", []):
        mid = m.get("id", "?")
        src = m.get("source", "")
        if not src.startswith("https://"):
            errors.append(f"model {mid}: source is not an https URL")
        if has_file(f"model {mid} license", m.get("license_file")):
            models_ok += 1

    providers_ok = 0
    for c in manifest.get("compute_providers", []):
        cid = c.get("id", "?")
        for key in ("signup", "terms"):
            if not str(c.get(key, "")).startswith("https://"):
                errors.append(f"compute {cid}: {key} is not an https URL")
        providers_ok += 1

    n_repos = len(manifest.get("repos", []))
    n_fonts = len(manifest.get("fonts", []))
    n_models = len(manifest.get("models", []))
    print(f"Repos verified at pinned commit: {ok_repos}/{n_repos}")
    print(f"Font entries and files verified: {fonts_ok} files across {n_fonts} font entries")
    print(f"Model sources and license files verified: {models_ok}/{n_models}")
    print(f"Compute provider entries verified: {providers_ok}")

    if errors:
        print(f"\nImport verification FAILED with {len(errors)} error(s):")
        for e in errors:
            print(f"- {e}")
        return 1
    print("Import verification PASSED: all pinned repos, fonts, models and licenses are present.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
