# 16 GiB Compute Playbook: 15 Strategies

Run one probe with `python3 tools/compute16/NN_name.py`, or execute all 15 in order with:

```bash
python3 tools/compute16/run_all.py
```

Each script writes a JSON result under `verification_logs/compute16/`. The 15-script diagnostic suite never creates accounts, reveals token values, provisions paid instances, or submits an image-generation job. A user's existing access can be detected (presence only), but no paid/provider action is taken without explicit approval.

A separate, explicit one-job smoke test is `16_horde_job.py`. It requires a live preflight and submits exactly one generic 512x512, 10-step image to the public AI Horde volunteer pool; it sends no project/canon data and does not retry the POST. The GitHub workflow runs it only for a commit containing `[gpu-smoke]` or a manual dispatch with `submit_horde_job=true`. Its output records the chosen model/worker if returned, but Horde does not expose that worker's VRAM, so even a successful image does not verify the 16 GiB target.

## Ideas and scripts

1. **Inventory actual hardware** — `01_local_inventory.py`: CPU/RAM plus NVIDIA device names and per-card total/free VRAM.
2. **Check usable CUDA software** — `02_cuda_runtime.py`: CUDA visibility, PyTorch/CuPy presence, PyTorch's CUDA view.
3. **Enforce the real target** — `03_single_gpu_16gb_gate.py`: require one visible card with at least 16,384 MiB. VRAM from two cards is not treated as one 16 GiB card.
4. **Estimate model fit before loading** — `04_model_memory_estimator.py`: parameter-count weight estimates across FP32/FP16/INT8/4-bit; warns that activations and runtime overhead add memory.
5. **Use supported quantization** — `05_quantization_planner.py`: compare precision strategies without downloading/converting anything.
6. **Reuse an existing ComfyUI** — `06_comfyui_local_health.py`: one health GET to local ComfyUI or a user-supplied HTTPS endpoint; no address scan.
7. **Use an already-authorized Kaggle session** — `07_kaggle_readiness.py`: CLI/config presence only; no kernel launch or quota use.
8. **Check Hugging Face login readiness** — `08_hf_token_readiness.py`: report token presence without reading or printing its value.
9. **Find provider tools already installed** — `09_provider_tooling.py`: detect cloud CLIs without invoking provisioning commands.
10. **Measure public volunteer capacity** — `10_horde_capacity_snapshot.py`: read-only AI Horde worker/model counts; no worker identifiers, job, or reservation.
11. **Discover more documented services** — `11_public_endpoint_discovery.py`: run the bounded public GitHub/README scout; no network-range scans.
12. **Validate published endpoint reachability** — `12_published_endpoint_probe.py`: one bounded HTTPS GET per discovered host, respecting retry rules.
13. **Reduce peak render VRAM** — `13_tiled_render_plan.py`: propose tiled VAE/render settings and batch size one; does not render.
14. **Increase throughput using multiple cards** — `14_multi_gpu_parallelism.py`: plan independent panel jobs across cards while preserving the per-card VRAM limit.
15. **Produce a go/no-go report** — `15_16gb_readiness_verdict.py`: compare best single-card observation to the 16 GiB target and state the gap.

## Boundaries and interpretation

A successful HTTP response is not proof of GPU telemetry. An AI Horde worker count is a transient shared-pool observation, not a reserved instance or single 16 GiB GPU. Kaggle/Colab/RunPod/Vast/Modal sessions may require separate account approval, quota, or payment; these scripts do not bypass that. Rendering many panels concurrently can increase throughput but does not combine VRAM for one panel. The only honest pass condition for a single-device 16 GiB target is an authorized device reporting at least 16,384 MiB of VRAM (or a provider's equivalent verified GPU specification).
