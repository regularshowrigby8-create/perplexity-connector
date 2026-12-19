"""Shared helpers for the 15 safe compute-acquisition strategies.

No script provisions paid resources, creates accounts, prints credential values,
or combines VRAM across devices. Remote probes are read-only unless explicitly
identified otherwise (none of these scripts submits a generation).
"""
from __future__ import annotations
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
OUT = ROOT / "verification_logs" / "compute16"


def command(args: list[str], timeout: int = 8) -> dict:
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return {"available": True, "returncode": p.returncode, "stdout": p.stdout[:12000], "stderr": p.stderr[:2000]}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"available": False, "error": f"{type(exc).__name__}: {exc}"}


def nvidia_smi() -> dict:
    if not shutil.which("nvidia-smi"):
        return {"available": False, "devices": [], "reason": "nvidia-smi not installed or NVIDIA GPU not exposed"}
    result = command(["nvidia-smi", "--query-gpu=index,name,memory.total,memory.free,compute_cap", "--format=csv,noheader,nounits"])
    devices = []
    if result.get("returncode") == 0:
        for line in result.get("stdout", "").splitlines():
            cols = [x.strip() for x in line.split(",")]
            if len(cols) >= 4:
                try:
                    total_mib, free_mib = int(cols[2]), int(cols[3])
                except ValueError:
                    total_mib, free_mib = None, None
                devices.append({"index": cols[0], "name": cols[1], "memory_total_mib": total_mib, "memory_free_mib": free_mib, "compute_capability": cols[4] if len(cols) > 4 else None})
    return {"available": bool(devices), "devices": devices, "raw": result}


def write(name: str, payload: dict) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    payload.setdefault("strategy", name)
    payload.setdefault("machine", platform.node())
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    print(f"Saved: {path}")
    return 0 if payload.get("ok", True) else 1


def has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def run(name: str) -> int:
    if name == "01_local_inventory":
        return write(name, {"ok": True, "platform": platform.platform(), "python": sys.version.split()[0], "cpu_count": os.cpu_count(), "ram_bytes": _ram_bytes(), "gpus": nvidia_smi(), "goal": "At least one GPU reporting >=16384 MiB total VRAM; CPU RAM is not GPU VRAM."})
    if name == "02_cuda_runtime":
        result = {"ok": True, "nvidia_smi": shutil.which("nvidia-smi"), "torch_installed": has_module("torch"), "cupy_installed": has_module("cupy"), "cuda_visible_devices_set": "CUDA_VISIBLE_DEVICES" in os.environ}
        if result["torch_installed"]:
            try:
                import torch
                result.update(torch_version=torch.__version__, torch_cuda_build=torch.version.cuda, cuda_available=torch.cuda.is_available(), cuda_device_count=torch.cuda.device_count())
            except Exception as exc:
                result["torch_error"] = f"{type(exc).__name__}: {exc}"
        return write(name, result)
    if name == "03_single_gpu_16gb_gate":
        devices = nvidia_smi().get("devices", [])
        qualifying = [d for d in devices if (d.get("memory_total_mib") or 0) >= 16384]
        return write(name, {"ok": True, "threshold_mib": 16384, "qualifying_devices": qualifying, "total_devices": len(devices), "meets_goal": bool(qualifying), "note": "VRAM from separate cards is not added together for a single model."})
    if name == "04_model_memory_estimator":
        params_b = float(os.getenv("MODEL_PARAMS_BILLIONS", "8"))
        estimates = {"fp32_gb": params_b * 4, "fp16_bf16_gb": params_b * 2, "int8_gb": params_b * 1, "int4_gb": params_b * 0.5}
        return write(name, {"ok": True, "parameter_count_billions": params_b, "weight_only_estimate_gb": estimates, "warning": "Add runtime activations, KV cache, VAE, workspace, and fragmentation; weights-only estimates are lower bounds."})
    if name == "05_quantization_planner":
        return write(name, {"ok": True, "options": [{"format": "FP16/BF16", "weight_bytes_per_parameter": 2, "quality": "high", "notes": "Preferred if the whole model plus runtime fits."}, {"format": "INT8", "weight_bytes_per_parameter": 1, "quality": "usually high", "notes": "Use a supported quantized checkpoint/runtime."}, {"format": "4-bit", "weight_bytes_per_parameter": 0.5, "quality": "variable", "notes": "Text-model technique; not universally supported for diffusion weights."}], "guardrail": "This plans only; it does not download or convert model files."})
    if name == "06_comfyui_local_health":
        import urllib.request
        url = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188/system_stats")
        if not (url.startswith("http://127.0.0.1:") or url.startswith("http://localhost:") or url.startswith("https://")):
            return write(name, {"ok": False, "error": "Set COMFYUI_URL to localhost or a documented HTTPS endpoint; no address scanning performed."})
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Compute16-readiness/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=5) as r:
                body = r.read(8192).decode("utf-8", "replace")
                return write(name, {"ok": True, "reachable": True, "http_status": r.status, "content_type": r.headers.get("Content-Type"), "gpu_fields_present": any(x in body.lower() for x in ("vram", "devices")), "url": url})
        except Exception as exc:
            return write(name, {"ok": True, "reachable": False, "error": f"{type(exc).__name__}: {exc}", "url": url})
    if name == "07_kaggle_readiness":
        cfg = Path(os.getenv("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle")) / "kaggle.json"
        return write(name, {"ok": True, "kaggle_cli": shutil.which("kaggle"), "credential_file_present": cfg.is_file(), "credential_values_read_or_saved": False, "note": "GPU notebook quota/runtime must be checked in the account UI; this tool does not launch a kernel."})
    if name == "08_hf_token_readiness":
        present = bool(os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_HUB_TOKEN"))
        return write(name, {"ok": True, "token_present": present, "token_value_exposed": False, "huggingface_cli": shutil.which("huggingface-cli") or shutil.which("hf"), "note": "No login or API call is performed."})
    if name == "09_provider_tooling":
        bins = {x: shutil.which(x) for x in ("runpod", "modal", "vastai", "vast", "kaggle", "gcloud", "aws", "az")}
        return write(name, {"ok": True, "installed_cli_paths": bins, "installed_count": sum(v is not None for v in bins.values()), "provisioning_performed": False, "note": "Provider CLIs are reported only; no account, instance, or spend is initiated."})
    if name == "10_horde_capacity_snapshot":
        try:
            from selfhosted_gpu_scout import probe_opt_in_horde
            result = probe_opt_in_horde()
            return write(name, {"ok": bool(result.get("ok")), "pool": result, "job_submitted": False})
        except Exception as exc:
            return write(name, {"ok": False, "error": f"{type(exc).__name__}: {exc}", "job_submitted": False})
    if name == "11_public_endpoint_discovery":
        script = ROOT / "tools" / "selfhosted_gpu_scout.py"
        p = command([sys.executable, str(script), "--discover-endpoints", "--output", str(OUT / "discovered_endpoints.json")], timeout=180)
        return write(name, {"ok": p.get("returncode") == 0, "returncode": p.get("returncode"), "output": p.get("stdout", ""), "error": p.get("stderr", ""), "note": "GitHub repository metadata search only; no host/IP scan."})
    if name == "12_published_endpoint_probe":
        report = OUT / "discovered_endpoints.json"
        if not report.exists():
            return write(name, {"ok": False, "error": "Run 11 first; no discovered endpoint report exists."})
        script = ROOT / "tools" / "live_gpu_scouter.py"
        p = command([sys.executable, str(script), "--input", str(report), "--output", str(OUT / "endpoint_probe.json"), "--workers", "3"], timeout=180)
        return write(name, {"ok": p.get("returncode") == 0, "returncode": p.get("returncode"), "output": p.get("stdout", ""), "error": p.get("stderr", ""), "note": "One read-only GET per unique documented host; no generation."})
    if name == "13_tiled_render_plan":
        return write(name, {"ok": True, "plan": {"tile_size": 512, "overlap_px": 64, "vae_tiling": True, "batch_size": 1, "workflow": "render at target resolution in overlapping tiles; blend seams; upscale only if required"}, "note": "Reduces peak memory, not required VRAM of all operations; no image rendered."})
    if name == "14_multi_gpu_parallelism":
        devices = nvidia_smi().get("devices", [])
        return write(name, {"ok": True, "device_count": len(devices), "parallel_independent_jobs_possible": len(devices) > 1, "individual_vram_mib": [d.get("memory_total_mib") for d in devices], "effective_single_model_vram_mib": max([d.get("memory_total_mib") or 0 for d in devices], default=0), "note": "Parallelize separate panels across GPUs; VRAM is not pooled automatically."})
    if name == "15_16gb_readiness_verdict":
        devices = nvidia_smi().get("devices", [])
        found = max((d.get("memory_total_mib") or 0 for d in devices), default=0)
        return write(name, {"ok": True, "best_observed_vram_mib": found, "goal_mib": 16384, "meets_goal": found >= 16384, "gap_mib": max(0, 16384 - found), "next_step": "Use an existing authorized single GPU with >=16 GiB VRAM, or a permitted hosted GPU session. Avoid paid provisioning unless separately approved."})
    raise ValueError(f"Unknown strategy: {name}")


def _ram_bytes() -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) * 1024
    except OSError:
        pass
    return None
