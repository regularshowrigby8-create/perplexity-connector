# TOOLS AND LICENSES — LAW
## Approved manhwa production toolchain, quality research and license rules
### Version 2.0 | Rank 4 Law | Canon: Manar and Usher

**STATUS: LAW (Rank 4).**
Only tools, models and fonts listed here (and in `tools/manifest.json`) may be used for canon work. Every tool has a license text copy in `licenses/`. Do not add a tool without a license file and a manifest entry.

---

# 1. RESEARCH: WHAT HIGH-QUALITY MANHWA NEEDS

Quality comes from seven layers. Each layer has a tool role.

| Layer | Need | Why it matters | Best approved choice |
|-------|------|----------------|----------------------|
| 1. Script and boards | Story, panel breakdown, dialogue | Pacing and canon control | Law files + `WORLD_BIBLE.md` structure; any LLM for drafts only |
| 2. Reference sheets | Master sheet, face closeup, outfit sheets | The anchor for all identity | ComfyUI + SDXL-family checkpoint + IP-Adapter (plain) + ControlNet |
| 3. Identity lock | Same face across chapters | The hardest problem in AI comics | Character LoRA (kohya_ss, 15-30 sheet images per character) + IP-Adapter (plain) |
| 4. Composition control | Pose, camera, perspective, height gap | Panel art that matches the board | Blender 3D blockout (depth/lineart passes) + ControlNet + controlnet_aux |
| 5. Render refinement | Clean face, hair, hands, repair | Removes drift and artifacts | ComfyUI Impact Pack detailer + inpainting (LaMa / IOPaint) + Krita AI Diffusion |
| 6. Finishing | Cutout, upscale, color correction | Print and web quality | rembg + Real-ESRGAN + Krita / GIMP / ImageMagick / Pillow |
| 7. Lettering and page assembly | Bubbles, SFX, panels, export | Readable webtoon rhythm | Pillow + Inkscape + OFL fonts (Comic Neue, Bangers, Anton, Patrick Hand) |

**What fits (use first):** image reference over long text prompts; one character per generation; clean line art + two-tone cel shading; vertical scroll segments 800 x 1280; fixed lighting words; master sheets over previous frames; LoRA per lead for the final lock.

**What does not fit (avoid):**
- Long poetic prompts with flattery words ("beautiful", "perfect") cause face drift.
- Two faces in one text-to-image prompt blend identities. Composite or inpaint instead.
- More than two shadow tones per cell adds drift and noise.
- Named artists or series in prompts push models to copy faces. Describe the technique instead.
- Face-swap and face-ID research models are not cleared for commercial release (see Section 3).
- Heavy 3D full rendering is slow and off-style. Use Blender only for blockout, depth and lineart passes.
- Automatic full-page generation without per-frame checks breaks canon.

---

# 2. APPROVED STACK AND SOURCES

Each entry is pinned to a commit in `tools/manifest.json`. License texts are in `licenses/`.

## 2.1 Core generation and consistency

| Tool | Role | License | License file |
|------|------|---------|--------------|
| ComfyUI (`comfyanonymous/ComfyUI`) | Node-based local generation engine and pipeline | GPL-3.0 | `licenses/comfyui.txt` |
| Hugging Face Diffusers | Model loading, LoRA training helpers, batch inference | Apache-2.0 | `licenses/diffusers.txt` |
| ControlNet (`lllyasviel/ControlNet`) | Pose, depth and lineart conditioning | Apache-2.0 | `licenses/controlnet.txt` |
| IP-Adapter (`tencent-ailab/IP-Adapter`) | Plain image-prompt identity adapter (non-FaceID) | Apache-2.0 | `licenses/ip-adapter.txt` |
| kohya_ss | Character LoRA training (15-30 refs per lead) | Apache-2.0 | `licenses/kohya-ss.txt` |
| ComfyUI ControlNet Aux | Preprocessors (pose, depth, lineart, edges) | Apache-2.0 | `licenses/comfyui-controlnet-aux.txt` |
| ComfyUI IPAdapter Plus | ComfyUI nodes for plain IP-Adapter | GPL-3.0 | `licenses/comfyui-ipadapter-plus.txt` |
| ComfyUI Impact Pack | Face/hand detailer, inpainting helpers | GPL-3.0 | `licenses/comfyui-impact-pack.txt` |
| Blender | 3D blockout, camera, depth and lineart passes | GPL-3.0-or-later | `licenses/blender.txt` |

## 2.2 Refinement and finishing

| Tool | Role | License | License file |
|------|------|---------|--------------|
| Real-ESRGAN | Upscale final frames and key art | BSD-3-Clause | `licenses/real-esrgan.txt` |
| rembg | Background removal and cutouts | MIT | `licenses/rembg.txt` |
| LaMa (`advimman/lama`) | Inpainting for background and object repair | Apache-2.0 | `licenses/lama.txt` |
| IOPaint | Inpainting and erasing interface/CLI | Apache-2.0 | `licenses/iopaint.txt` |
| Krita AI Diffusion | In-editor inpaint and refine inside Krita | GPL-3.0 | `licenses/krita-ai-diffusion.txt` |

## 2.3 Authoring and lettering

| Tool | Role | License | License file |
|------|------|---------|--------------|
| Krita | Painting, lettering, frame repair | GPL-3.0-or-later | `licenses/krita.txt` |
| GIMP | Image editing and color correction | GPL-3.0-or-later | `licenses/gimp.txt` |
| Inkscape | Panel layout, vector text and SFX | GPL-3.0-or-later | `licenses/inkscape.txt` |
| Pillow | Programmatic lettering, bubbles, page assembly | MIT-CMU / HPND | `licenses/pillow.txt` |
| ImageMagick | Batch conversion, crops, color checks | ImageMagick License | `licenses/imagemagick.txt` |
| Comic Neue (fonts) | Dialogue lettering | SIL OFL 1.1 | `licenses/comic-neue.txt` |
| Patrick Hand (font) | Informal dialogue / notes | SIL OFL 1.1 | `licenses/patrick-hand.txt` |
| Bangers (font) | SFX and titles | SIL OFL 1.1 | `licenses/bangers.txt` |
| Anton (font) | Headlines and chapter cards | SIL OFL 1.1 | `licenses/anton.txt` |

Font files are stored in `assets/fonts/`.

## 2.4 Model weights (not stored in this repo)

Models are large and have their own licenses. Download them only after reading the model card.

| Model | Use | License | License file | Notes |
|-------|-----|---------|--------------|-------|
| Stable Diffusion XL base 1.0 | Base for manhwa checkpoints, LoRA and ControlNet | CreativeML Open RAIL++-M | `licenses/sdxl-base.txt` | Permits commercial use with use-based restrictions |
| Illustrious XL v1.1 (source: `OnomaAIResearch/Illustrious-XL-v1.1`) | Anime/manhwa-style checkpoint family | CreativeML Open RAIL++-M (SDXL license, as stated on the v1.1 model card) | `licenses/sdxl-base.txt` | Use only the v1.1 page. v0.1 used FAIPL 1.0-SD; v2.0 shows CreativeML Open RAIL-M on its model card and is not pinned here |
| Animagine XL 4.0 | Alternative anime-style checkpoint | CreativeML Open RAIL++-M | `licenses/sdxl-base.txt` | Alternative if Illustrious is unavailable |

**Not approved by default:**
- NoobAI-XL — FAIPL plus a commercial-use ban.
- Pony Diffusion V6 XL — modified FAIPL with paid-inference limits.
- Any checkpoint whose model card does not state a license.

---

# 3. LICENSE LIMITS YOU MUST RESPECT

## 3.1 Research-only face tools (do not use for commercial release)

| Tool | Code license | Model / weight license | Status |
|------|--------------|------------------------|--------|
| InsightFace (`deepinsight/insightface`) | MIT | Pretrained models: non-commercial research only | Optional research only |
| IP-Adapter FaceID | Apache-2.0 code | FaceID weights: research only; needs InsightFace models | Do not use for commercial |
| InstantID | Apache-2.0 code | Checkpoints and InsightFace face models: research only | Do not use for commercial |

Use **plain IP-Adapter**, **ControlNet**, and **character LoRA** (kohya_ss) for the commercial identity lock instead. They are license-safe with the approved base models.

## 3.2 Copyleft (GPL) tools

ComfyUI, Krita, GIMP, Inkscape, Blender, Krita AI Diffusion, ComfyUI IPAdapter Plus and ComfyUI Impact Pack are GPL. Using them to produce art does not make the art GPL. If you redistribute modified versions of those tools, follow GPL terms and keep the source available.

## 3.3 Fonts

All imported fonts are SIL OFL 1.1. Keep the license text with the font files. Do not sell the fonts by themselves.

## 3.4 Asset and likeness rules

- Reference sheets must be generated or drawn for this project, or used with written permission.
- No real people's faces without consent.
- Keep `licenses/` and the license text with any redistributed tool or font.

---

# 4. WHAT RUNS WHERE

| Job | GitHub-hosted runner | Notes |
|-----|----------------------|-------|
| Law check (`tools/check_law.py`) | Yes | Runs on every push/PR |
| Tool import (`tools/import-tools.sh`) | Yes | Clones pinned repos into `tools/repos/` |
| Lettering and assembly (Pillow) | Yes | CPU only |
| Image generation, LoRA training, upscaling (ComfyUI, kohya_ss, Real-ESRGAN) | No | Needs a GPU (8 GB+ VRAM for SDXL; 12 GB+ recommended for training and detailer). Use a self-hosted GPU runner or a cloud GPU. |

GitHub-hosted Linux runners have no GPU. `.github/workflows/install-tools.yml` handles import on GitHub. Generation jobs run on a GPU machine with the same pinned commits.

## 4.1 Free compute options (checked December 2026)

These are third-party services, not imported tools. They have terms of service, not open-source licenses. Read the terms before use. Free limits can change. The list is also in `tools/manifest.json` (`compute_providers`).

| Provider | Hardware | Free limit | Session | Card | Fits |
|----------|----------|-----------|---------|------|------|
| Kaggle Notebooks | 2x T4 16 GB, 4 CPU, ~29 GB RAM | ~30 GPU hours/week (resets weekly) | 12 h | No; phone | Best free pick: ComfyUI SDXL practice runs, trial LoRA |
| Google Colab (free) | T4 16 GB when free | Not published, varies | 12 h | No | Short interactive tests |
| Lightning AI (free) | T4 / L4 and larger | One-time credits, up to ~50-80 GPU hours | CPU Studio restarts every 4 h | No | Trial LoRA training; credits run out |
| Comfy Cloud (free) | Cloud ComfyUI GPUs | 5 free runs for new accounts | Per run | No | Quick ComfyUI smoke test |
| Hugging Face ZeroGPU | Half/full RTX PRO 6000 | ~5 min GPU per day | 60 s per call | No; email + 30-day account | Short demos only |
| Modal Starter | T4 to H100 | $30 credits per month | Per second | Yes | Batch generation if card is OK |
| GitHub Actions runner | 2-4 CPU, no GPU | 2,000 min/month (private; free on public) | 6 h per job | No | Law check, import, Pillow lettering |

**Read the terms:** free tiers allow personal and learning use. Some ban commercial use or web front ends. Before a paid or commercial release, check the terms of the chosen service.

**Recommended free path:** import the stack on GitHub, then run the practice panel on CPU, then use Kaggle (2x T4, 16 GB) for the first SDXL reference frames, then trial LoRA training.

---

# 5. IMPORT RULES

1. `tools/manifest.json` is the only list of approved repos, commits, models and fonts.
2. To import on GitHub: run the **Install tools** workflow (`.github/workflows/install-tools.yml`) and choose a group: `core`, `consistency`, `refinement`, `authoring`, `lettering`, `all`.
3. To import locally (when convenient): `bash tools/import-tools.sh --group core`.
4. Imported source goes to `tools/repos/` and is git-ignored. Never commit third-party source code into this repo.
5. The `licenses/` folder is committed. Each manifest entry must point to a license file that exists.
6. Research-only entries are skipped unless `--include-research` is passed. Never use them in a commercial release.
7. Run `python3 tools/check_law.py` after any manifest change.
8. Confirm the stack with `python3 tools/verify_imports.py` (checks every pinned commit, license, font and model link).
9. CPU practice run: `pip install pillow`, then `python3 tools/practice_run.py`. It runs the law check, the import check, the font check and a lettering panel, and writes `verification_logs/practice_run.md` and `verification_logs/practice_panel.png`.

---

*TOOLS AND LICENSES v2.0 — LAW*
*Canon: Manar and Usher*
*License texts fetched from source repositories on 2026-12-18*
