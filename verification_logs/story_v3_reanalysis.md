# Story merge v3.0 — re-analysis for rendering

- Date: 2026-12-19
- Commit pulled: `f2aeb28` ("Merge the nineteen-chapter story into WORLD_BIBLE v3.0.")
- Changed files: `WORLD_BIBLE.md` (v3.0, 19 chapters), `README.md`, `tools/check_law.py`.

## Checks run after the pull

| Check | Result |
|-------|--------|
| `python3 tools/check_law.py` | PASSED |
| `python3 tools/verify_imports.py` | PASSED (20/20 repos, fonts, 3/3 models, 7 compute providers) |
| `python3 tools/verify_prompts.py` | PASSED (16 blocks match the guide word for word) |

## Effect on the reference sheets

No change. `CONSISTENCY_LOCK.md` and the appearance tables did not move in the merge.
The 14 sheets in `tools/prompts/canon_blocks.json` and `tools/generate_sheet.py` stay valid.
The prompt blocks use only appearance, outfit and style law, not the family plot facts.

## New story facts to respect when frames start (GUIDE Part 1–2, WORLD_BIBLE v3.0)

- No little brother for Manar. Usher's father is in the South Africa house, not Namibia.
- World Bible Part 2 locks the secondary cast (Hannah, Hussein Haidar, Manar's mother,
  Dagher family, Karam, Faris, Walid, Tony, Nour, Kaya, the Italy family).
- "Kai" is now only the son in the Italy arc. It is still not a lead name.
- Frame care rules: WORLD_BIBLE Part 3.6 (no sexual frame, no child in harm, no torture).

## GPU status

- Workspace VM: 4 CPU, 8 GB RAM, no GPU device (`/dev/nvidia*` absent). It cannot run SDXL.
- No Kaggle credentials are present in the VM environment yet.
- Render path: `tools/notebooks/kaggle_illustrious.ipynb` on Kaggle GPU T4 x2, or
  `python3 tools/kaggle_run.py` when `KAGGLE_USERNAME` and `KAGGLE_KEY` exist as project secrets.
