# ComfyUI startup log (CPU only)

- Date: 2026-12-19
- Machine: workspace VM, 4 CPU, 8 GB RAM, no GPU
- ComfyUI: 0.49.0 (pinned commit `677c36e228`)
- Python env: `tools/.cache/comfy-venv` with `torch 2.16.0+cpu`
- Model: `Illustrious-XL-v1.1.safetensors` (6.94 GB) in `tools/.cache/models/checkpoints/`
  - Source: https://huggingface.co/OnomaAIResearch/Illustrious-XL-v1.1
  - License: CreativeML Open RAIL++-M (`licenses/sdxl-base.txt`)
- Server: `http://0.0.0.0:3000` for preview; default port 8188 in `tools/start-comfyui.sh`
- Check: `/object_info/CheckpointLoaderSimple` lists `Illustrious-XL-v1.1.safetensors`
- Start command: `bash tools/start-comfyui.sh [port]`

## Limits found

- A CPU smoke generation (512 x 768, 4 steps) was queued. ComfyUI stopped when it started to load the checkpoint.
- Cause: the SDXL checkpoint needs more than 8 GB RAM in this VM, and the VM has no swap.
- Image generation therefore needs a GPU machine. Use the free compute list in `TOOLS_AND_LICENSES.md` Section 4.1 (Kaggle first pick).
- The web UI starts and lists the model on CPU.

## Cache note

- `tools/.cache/` is git-ignored. The workspace restore removed it (venv and model).
- `bash tools/start-comfyui.sh 3000` rebuilt it on 2026-12-19: venv, CPU torch, ComfyUI requirements, and the 6.94 GB model. ComfyUI served HTTP again and listed the model.
- Custom nodes (`comfyui-controlnet-aux`, `comfyui-ipadapter-plus`, `comfyui-impact-pack`) are linked and installed by `tools/notebooks/kaggle_illustrious.ipynb` on the GPU machine. They are not installed in the local CPU venv.
- Sheet generation is ready: `tools/generate_sheet.py` (prompts from `tools/prompts/canon_blocks.json`, checked by `tools/verify_prompts.py`). See `verification_logs/master_sheets_plan.md`.
