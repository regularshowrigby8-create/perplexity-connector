# Master sheets plan (GUIDE Part 2)

- Date: 2026-12-19
- Source of truth for prompts: `tools/prompts/canon_blocks.json` (checked word for word against `MANHWA_MASTER_PRODUCTION_GUIDE.md` by `tools/verify_prompts.py`).
- Generator: `tools/generate_sheet.py` (ComfyUI API, Illustrious XL v1.1, 28 steps, cfg 5.5, euler_ancestral, clip skip -2, fixed seed per sheet).
- Settings follow GUIDE Part 5: one character per image, locked blocks, one outfit per sheet, plain background, soft even studio light.

## Sheet list

| # | Sheet id | Character | Hair | Outfit | Size | Output | Status |
|---|----------|-----------|------|--------|------|--------|--------|
| 1 | manar-master | Manar | n/a | M-01 | 1280 x 800 | `references/manar/MASTER_SHEET.png` | not made (needs GPU) |
| 2 | manar-face | Manar | n/a | none | 1024 x 1024 | `references/manar/FACE_CLOSEUP.png` | not made (needs GPU) |
| 3 | usher-afro | Usher | USHER-HAIR-01 | U-01 | 1280 x 800 | `references/usher/MASTER_SHEET_afro.png` | not made (needs GPU) |
| 4 | usher-braids | Usher | USHER-HAIR-02 | U-02 | 1280 x 800 | `references/usher/MASTER_SHEET_braids.png` | not made (needs GPU) |
| 5 | usher-beanie | Usher | USHER-HAIR-03 | U-03 | 1280 x 800 | `references/usher/MASTER_SHEET_beanie.png` | not made (needs GPU) |
| 6 | usher-locs | Usher | USHER-HAIR-04 | U-01 | 1280 x 800 | `references/usher/MASTER_SHEET_locs.png` | not made (needs GPU) |
| 7 | usher-tapered | Usher | USHER-HAIR-05 | U-01 | 1280 x 800 | `references/usher/MASTER_SHEET_tapered.png` | not made (needs GPU) |
| 8 | usher-face | Usher | USHER-HAIR-01 | none | 1024 x 1024 | `references/usher/FACE_CLOSEUP.png` | not made (needs GPU) |
| 9 | manar-outfit-m01 | Manar | n/a | M-01 | 1280 x 800 | `references/manar/OUTFIT_M-01.png` | not made (needs GPU) |
| 10 | manar-outfit-m02 | Manar | n/a | M-02 | 1280 x 800 | `references/manar/OUTFIT_M-02.png` | not made (needs GPU) |
| 11 | manar-outfit-m03 | Manar | n/a | M-03 | 1280 x 800 | `references/manar/OUTFIT_M-03.png` | not made (needs GPU) |
| 12 | usher-outfit-u01 | Usher | USHER-HAIR-01 | U-01 | 1280 x 800 | `references/usher/OUTFIT_U-01.png` | not made (needs GPU) |
| 13 | usher-outfit-u02 | Usher | USHER-HAIR-02 | U-02 | 1280 x 800 | `references/usher/OUTFIT_U-02.png` | not made (needs GPU) |
| 14 | usher-outfit-u03 | Usher | USHER-HAIR-03 | U-03 | 1280 x 800 | `references/usher/OUTFIT_U-03.png` | not made (needs GPU) |

## Rules after generation

1. Look at each sheet against `CONSISTENCY_LOCK.md` (Part 8 checklist of the guide).
2. Regenerate with a new seed only while a sheet fails. A sheet that passes is never regenerated.
3. When a sheet passes, add it to `verification_logs/frame_log.md` and commit it.
4. Make frames only after the sheets exist (GUIDE Part 2: sheets are the source of truth).

## How to run

- Local (CPU, not enough RAM for SDXL): `bash tools/start-comfyui.sh 3000` then `python3 tools/generate_sheet.py --all`.
- Cloud GPU (free): open `tools/notebooks/kaggle_illustrious.ipynb` on Kaggle with GPU T4 x2 and run all cells. See `TOOLS_AND_LICENSES.md` Section 4.1 for the provider list.
- Cloud GPU from this VM (when `KAGGLE_USERNAME` and `KAGGLE_KEY` are saved as project secrets): `python3 tools/kaggle_run.py` pushes the notebook, runs it on GPU T4 x2 (`machine_shape: NvidiaTeslaT4`), downloads `manhwa_references.zip` and extracts the images into `references/`. Use `--dry-run` to check the metadata only.
