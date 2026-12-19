# MANHWA PROJECT: DUALITY

## AI-Assisted Manhwa Production — Character and Story Law

**STATUS: LAW (story v3.0, character lock v2.1)** — The Markdown files in this repo are the single source of truth for this manhwa. All tools, prompts, frames and scripts must obey them.

**Canon characters:** Manar (female lead, Lebanon) and Usher (male lead, South Africa).
**Canon story:** WORLD_BIBLE.md v3.0, the nineteen-chapter arc. Appearance tables did not change.

---

## 1. WHAT "LAW" MEANS HERE

The `.md` files in this repository are binding rules, not notes.

1. Every generated frame, prompt, caption and script must obey them.
2. If a tool, a model or a person conflicts with these files, the files win.
3. A change to canon is a **law change**. It needs one pull request that updates every affected file, updates the version number and passes `tools/check_law.py`.
4. Legacy working names (the earlier placeholder characters) are retired. They must not appear in canon files, prompts or logs.

### Order of authority (highest first)

| Rank | File | What it governs |
|------|------|-----------------|
| 1 | `CONSISTENCY_LOCK.md` | Character identity: face, skin, eyes, hair, body, height, outfits, prohibitions |
| 2 | `WORLD_BIBLE.md` | Story canon, cast, places, culture, palettes, care rules |
| 3 | `MANHWA_MASTER_PRODUCTION_GUIDE.md` | Production workflow, prompt blocks, panels, quality checks, repair |
| 4 | `TOOLS_AND_LICENSES.md` + `tools/manifest.json` | Approved tools, models, licenses and import rules |
| 5 | `QUICK_START_AI_COMMANDS.md` | Short copy-paste commands derived from the files above; it adds no new rules |
| — | `README.md` | This index and overview |

If two law files ever disagree, the higher rank wins, and the conflict must be fixed in the same pull request.

---

## 2. STORY CANON (SUMMARY)

Full canon is in `WORLD_BIBLE.md` v3.0. The v2.0 family summary below is retired.

- **Manar** — Lebanese, law student at the University of Lebanon, 23 when Usher lands. Three years of messages, then Beirut. Her father is Hussein Haidar. Her mother is still in the house. There is no little brother.
- **Usher** — South African, self-taught, 20 when he flies. He sleeps on the floor; his sister Hannah, 21, has the bed. His father is in that house, not in Namibia. The Beirut job is a front. He later holds the chair, then leaves it.

Faces, skin, eyes, hair texture and height are still `CONSISTENCY_LOCK.md` and did not move in this merge.

Both characters are fictional. Harm in the story is canon. Frames follow WORLD_BIBLE Part 3.6: no sexual image, no torture, no child in harm.

---

## 3. FILE STRUCTURE

| Path | Purpose |
|------|---------|
| `README.md` | This overview and law index |
| `CONSISTENCY_LOCK.md` | **LAW** — zero-deviation character locks for Manar and Usher |
| `WORLD_BIBLE.md` | **LAW** — story, cast, places, palettes, care rules |
| `MANHWA_MASTER_PRODUCTION_GUIDE.md` | **LAW** — production guide, prompts, panels, quality and repair |
| `QUICK_START_AI_COMMANDS.md` | Short commands derived from the law files |
| `TOOLS_AND_LICENSES.md` | **LAW** — approved toolchain and license limits |
| `tools/manifest.json` | Pinned repo commits, groups, licenses, model and font list |
| `tools/import-tools.sh` | Imports pinned tool repos on GitHub (or locally) into `tools/repos/` |
| `tools/check_law.py` | Checks canon terms, banned legacy names and license coverage |
| `tools/gpu_scout.py` | Anonymous GitHub repo scout, local GPU/custom-node check, AI Horde test, and guarded local ComfyUI startup |
| `tools/selfhosted_gpu_scout.py` | Safe public-repo scout plus aggregate status for explicitly opted-in volunteer GPU capacity |
| `GPU_CLOUD_RESEARCH.md` | Research summary distinguishing GPU discovery endpoints from actual compute |
| `licenses/` | License text copied from each source repo |
| `assets/fonts/` | Open-license lettering fonts (SIL OFL 1.1) |
| `references/manar/`, `references/usher/`, `references/environment/` | Reference sheets and environment packs |
| `generated_frames/` | Rendered frames by chapter |
| `verification_logs/` | Frame log and pass/fail checks |
| `.github/workflows/` | GitHub checks and tool import jobs |

---

## 4. HOW TO USE

### With an AI generation tool

1. Attach the relevant master sheet, face closeup and outfit sheet from `references/`.
2. Paste the locked block from `MANHWA_MASTER_PRODUCTION_GUIDE.md` word for word. Do not paraphrase.
3. Use one outfit ID and one shot code per frame.
4. Check the frame with the guide (Part 8). Repair or discard a failed frame.
5. Log every frame in `verification_logs/frame_log.md`.

### With GitHub

- **Law check:** `.github/workflows/law-check.yml` runs `tools/check_law.py` on every push and pull request.
- **Import tools:** `.github/workflows/install-tools.yml` (manual run) imports pinned tool repos for a selected group and prints what was installed.
- **GPU note:** GitHub-hosted runners have no GPU. Image generation with diffusion models needs a self-hosted GPU runner or a cloud GPU. The law check, tool import, license checks, lettering and page assembly can run on GitHub-hosted runners.

### GPU scout and guarded startup

```sh
python3 tools/gpu_scout.py --scan
python3 tools/gpu_scout.py --status
python3 tools/gpu_scout.py --probe-endpoints
python3 tools/gpu_scout.py --horde-test       # queues one anonymous 512x512 test generation
python3 tools/gpu_scout.py --start-local-comfyui
python3 tools/selfhosted_gpu_scout.py --scan-github
python3 tools/selfhosted_gpu_scout.py --discover-endpoints
python3 tools/selfhosted_gpu_scout.py --probe-published
python3 tools/selfhosted_gpu_scout.py --probe-opt-in-pool
```

`tools/selfhosted_gpu_scout.py` searches public GitHub repos using bounded multithreaded queries (four concurrent workers, with expanded GPU-provider search terms), fetches candidate READMEs concurrently, and extracts HTTPS service endpoints explicitly published in those READMEs. To independently check live reachability from the machine where you run it, use `python3 tools/live_gpu_scouter.py`; it reads the latest scout report and makes bounded, read-only HTTPS GETs, distinguishes TLS/DNS/HTTP/auth failures, respects `Retry-After`, and reports GPU telemetry only when returned. Generic HTTP 200 does not establish compute availability. It sends no prompts and submits no jobs. The original scout also offers one read-only GET per unique published host with `--probe-published`. It sends a non-browser User-Agent and `ngrok-skip-browser-warning: 1`; HTTP 200 HTML is reported as alive/non-JSON, not dead, and redirects are not followed. Documented HTTPS hostnames are probed, including public custom domains when the README labels them as service endpoints; bare IPs and unadvertised ports are excluded, and no address-range or port scans are performed. `--probe-opt-in-pool` reports aggregate AI Horde volunteer worker/model counts. GitHub is the only repository source enabled in this sandbox; “every dev site” cannot be guaranteed. A generation test is a separate explicit action (`python3 tools/gpu_scout.py --horde-test`) against the documented anonymous AI Horde API.

Import and link the pinned HordeAI custom node (plus the other configured ComfyUI custom nodes) with:

```sh
bash tools/import-tools.sh --ids comfyui-controlnet-aux,comfyui-ipadapter-plus,comfyui-impact-pack,hordeai-comfy
```

HordeAI is a public ComfyUI client for anonymous AI Horde inference. Its source is pinned and linked into the ignored ComfyUI checkout. Its upstream `LICENSE` says AGPL-3.0 but `pyproject.toml` says GPL-3.0; this discrepancy is recorded in `TOOLS_AND_LICENSES.md`. The node source is imported but not loaded here because its runtime dependencies and model weights are absent.

`--scan` searches GitHub's public API without credentials and writes `verification_logs/gpu_scout.json` and `.md`. Search results are untrusted leads only: the script never clones, installs, or executes them. `--status` detects local ComfyUI nodes and their license files. `--probe-endpoints` performs read-only checks against AI Horde's public anonymous model/worker API. `--horde-test` explicitly submits one generic test image to volunteer GPU workers and records the returned result metadata; no account is needed, but queue time and worker/model availability vary. This is suitable as an external tester, not a persistent server or canon-art pipeline. `--start-local-comfyui` only launches a loopback ComfyUI process when an NVIDIA GPU and a real local model checkpoint are detected. It will not provision a remote service. Public MCP entries in `.vscode/mcp.json` discover prices only; neither provides compute. See `GPU_CLOUD_RESEARCH.md`.

---

## 5. TECHNICAL SPECS

| Spec | Value |
|------|-------|
| Canvas | 800 x 1280 px per webtoon scroll segment (minimum); 1600 x 2560 px for final master |
| Resolution | 300 DPI for print export |
| Color | RGB for web; CMYK only for print conversion at the end |
| Style | Manhwa — clean line art, cel shading, soft flat colors, consistent character design |
| Reading format | Vertical scroll, full color |
| Fonts | Only fonts listed in `tools/manifest.json` (SIL OFL 1.1) |

---

## 6. CRITICAL RULES (SHORT FORM)

1. **NEVER** alter skin tone, hair texture, eye shape or face shape of Manar or Usher.
2. **NEVER** "beautify" or "idealize" a locked character.
3. **ALWAYS** anchor generation to the reference sheets.
4. **ALWAYS** obey `CONSISTENCY_LOCK.md` and `WORLD_BIBLE.md`.
5. **NEVER** import or use a tool or model whose license is missing from `TOOLS_AND_LICENSES.md`.
6. **NEVER** use research-only face models in a commercial release.

---

## 7. SUPPORT

If consistency fails:

1. Re-read `CONSISTENCY_LOCK.md`.
2. Confirm reference sheets are attached and current.
3. Follow `MANHWA_MASTER_PRODUCTION_GUIDE.md` Part 9 (repair workflow).
4. Run `python3 tools/check_law.py` before committing.

---

*Project canon set: December 18, 2026*
*Version: 3.0 story merge (19 December 2026). Character measurements remain lock v2.1 / tables from v2.0.*
*Status: Production law*
