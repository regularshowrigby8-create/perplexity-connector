#!/usr/bin/env bash
# Set up and start ComfyUI with Illustrious XL v1.1 on CPU.
# Everything downloaded here goes to tools/.cache/ (git-ignored).
# Usage: bash tools/start-comfyui.sh [port]   (default port 8188)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${1:-8188}"
CACHE="$ROOT/tools/.cache"
VENV="$CACHE/comfy-venv"
MODELS="$CACHE/models/checkpoints"
MODEL="Illustrious-XL-v1.1.safetensors"
MODEL_URL="https://huggingface.co/OnomaAIResearch/Illustrious-XL-v1.1/resolve/main/$MODEL"
COMFY="$ROOT/tools/repos/comfyui"

[ -f "$COMFY/main.py" ] || { echo "ComfyUI is not imported. Run: bash tools/import-tools.sh --group core"; exit 1; }

# 1. Python environment (CPU torch).
if [ ! -x "$VENV/bin/python" ]; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --upgrade pip
  "$VENV/bin/pip" install -q --index-url https://download.pytorch.org/whl/cpu torch torchvision
  "$VENV/bin/pip" install -q -r "$COMFY/requirements.txt"
fi

# 2. Model weights (license: CreativeML Open RAIL++-M, see licenses/sdxl-base.txt).
mkdir -p "$MODELS"
if [ ! -f "$MODELS/$MODEL" ]; then
  curl -L -C - -o "$MODELS/$MODEL" "$MODEL_URL"
fi

# 3. Model path config for ComfyUI.
cat > "$CACHE/extra_model_paths.yaml" <<EOF
comfyui:
  base_path: $CACHE/models
  checkpoints: checkpoints
  clip: clip
  clip_vision: clip_vision
  vae: vae
  loras: loras
  controlnet: controlnet
  upscale_models: upscale_models
  embeddings: embeddings
  ipadapter: ipadapter
EOF

# 4. Start the server.
exec "$VENV/bin/python" "$COMFY/main.py" --cpu --listen 0.0.0.0 --port "$PORT" \
  --extra-model-paths-config "$CACHE/extra_model_paths.yaml"
