# Practice run log

- Date: 2026-12-19T00:24:31
- Status: **PASSED**
- Machine: CPU only (workspace)

### Law check

Exit code: 0

```
Law check PASSED: canon names, retired-name scan, manifest and license coverage are OK.
```

### Import verification

Exit code: 0

```
Repos verified at pinned commit: 20/20
Font entries and files verified: 5 files across 4 font entries
Model sources and license files verified: 3/3
Compute provider entries verified: 7
Import verification PASSED: all pinned repos, fonts, models and licenses are present.
```

### Fonts

Loaded: assets/fonts/ComicNeue-Regular.ttf, assets/fonts/ComicNeue-Bold.ttf, assets/fonts/PatrickHand-Regular.ttf, assets/fonts/Bangers-Regular.ttf, assets/fonts/Anton-Regular.ttf

### Practice panel

Saved `verification_logs/practice_panel.png` (800 x 1280).
Palettes: Manar warm cream/terracotta/amber; Usher cool slate/deep blue; shared amber accent.
This is a layout and lettering test only. It is not canon art.

### Not covered on this machine

- Image generation (ComfyUI + Illustrious XL), LoRA training (kohya_ss), upscaling (Real-ESRGAN): need a GPU.
- See the compute provider list in TOOLS_AND_LICENSES.md Section 4 and `compute_providers` in tools/manifest.json.
