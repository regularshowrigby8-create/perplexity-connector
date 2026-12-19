#!/usr/bin/env python3
"""Submit exactly one generic, low-cost AI Horde render after a live preflight.

This uses the public anonymous API (no user key), requests one 512x512 ten-step
non-NSFW test image, and stops after one submission. It does not send project or
canon material. AI Horde does not expose worker VRAM in generation results, so a
successful render proves allocated image compute, not >=16 GiB on that worker.
"""
from __future__ import annotations
import datetime as dt
import email.utils
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "verification_logs" / "compute16" / "horde_job.json"
API = "https://aihorde.net/api/v2"
HEADERS = {"apikey": "0000000000", "Client-Agent": "compute16-scout:1.0:anonymous", "User-Agent": "compute16-scout/1.0"}
PROMPT = "Compute smoke test: a simple colorful geometric landscape at sunrise, clean shapes, no people, no words, no logos."
MAX_WAIT_SECONDS = 300


def request(path: str, method: str = "GET", payload: dict | None = None, timeout: int = 25) -> tuple[dict, object]:
    data = json.dumps(payload).encode() if payload is not None else None
    headers = dict(HEADERS)
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response), response.headers


def delay_from(headers) -> float | None:
    value = headers.get("Retry-After") if headers else None
    if not value:
        return None
    try:
        return max(0, float(value))
    except ValueError:
        try:
            date = email.utils.parsedate_to_datetime(value)
            if date.tzinfo is None:
                date = date.replace(tzinfo=dt.timezone.utc)
            return max(0, (date - dt.datetime.now(dt.timezone.utc)).total_seconds())
        except Exception:
            return None


def save(report: dict) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    report["generated_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    report = {"service": "AI Horde anonymous volunteer pool", "job_submitted": False, "request_count": 0, "prompt_sent": PROMPT, "privacy_note": "Generic synthetic prompt only; no manuscript/canon or reference images sent."}
    try:
        models, _ = request("/status/models?type=image")
        active = [m for m in models if int(m.get("count", m.get("workers", 0)) or 0) > 0]
        if not active:
            report.update(state="no_active_image_models", preflight_ok=True)
            save(report)
            print(json.dumps(report, indent=2))
            return 1
        chosen = sorted(active, key=lambda m: int(m.get("count", m.get("workers", 0)) or 0), reverse=True)[0]
        model = chosen.get("name")
        if not model:
            raise RuntimeError("Active model status had no model name; refusing to submit")
        report.update(preflight_ok=True, selected_model=model, selected_model_workers=int(chosen.get("count", chosen.get("workers", 0)) or 0))

        # Exactly one POST, only after preflight. No automatic submission retries.
        submission, _ = request("/generate/async", "POST", {
            "prompt": PROMPT,
            "models": [model],
            "params": {"width": 512, "height": 512, "steps": 10, "n": 1, "cfg_scale": 7.0, "sampler_name": "k_euler"},
            "nsfw": False,
            "censor_nsfw": True,
            "r2": True,
        }, timeout=35)
        request_id = submission.get("id")
        if not request_id:
            raise RuntimeError("AI Horde accepted no request ID; submission cannot be verified")
        report.update(job_submitted=True, request_id=request_id, queue_position=submission.get("queue_position"), state="queued")

        deadline = time.monotonic() + MAX_WAIT_SECONDS
        check = {}
        while time.monotonic() < deadline:
            time.sleep(10)
            try:
                check, response_headers = request(f"/generate/check/{urllib.parse.quote(str(request_id))}")
                report["request_count"] += 1
            except urllib.error.HTTPError as exc:
                if exc.code in (429, 503):
                    delay = delay_from(exc.headers)
                    if delay is not None and delay <= 60 and time.monotonic() + delay < deadline:
                        time.sleep(delay)
                        continue
                raise
            if check.get("faulted") or check.get("done"):
                break
            wait_time = check.get("wait_time")
            if wait_time:
                report["reported_wait_seconds"] = wait_time

        try:
            status, _ = request(f"/generate/status/{urllib.parse.quote(str(request_id))}")
            report["request_count"] += 1
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 503):
                delay = delay_from(exc.headers)
                if delay is not None and delay <= 60:
                    time.sleep(delay)
                    status, _ = request(f"/generate/status/{urllib.parse.quote(str(request_id))}")
                    report["request_count"] += 1
                else:
                    raise
            else:
                raise
        generations = status.get("generations") or []
        report.update(
            state="completed" if status.get("done") and generations else "faulted" if status.get("faulted") or check.get("faulted") else "timed_out",
            done=bool(status.get("done")),
            faulted=bool(status.get("faulted") or check.get("faulted")),
            processing=status.get("processing"),
            generations=[{k: g.get(k) for k in ("model", "worker_name", "seed", "img") if g.get(k) is not None} for g in generations],
            worker_vram_reported=False,
            capacity_note="A completed render proves a worker executed one image job; the API does not report that worker's VRAM, so it cannot prove the 16 GiB target.",
        )
        save(report)
        print(json.dumps(report, indent=2))
        return 0 if report["state"] == "completed" else 1
    except Exception as exc:
        report.update(state="error", error=f"{type(exc).__name__}: {exc}")
        save(report)
        print(json.dumps(report, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
