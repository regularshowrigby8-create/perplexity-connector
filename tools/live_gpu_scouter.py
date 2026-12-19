#!/usr/bin/env python3
"""Validate documented GPU service endpoints with bounded, read-only HTTPS probes.

Reads endpoint candidates from the selfhosted GPU scout JSON report (or an
explicit JSON file). It never scans networks, follows redirects, sends prompts,
uses credentials, or submits generation jobs. A successful HTTP response is
service reachability, not proof of available/reservable GPU capacity.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import email.utils
import json
import ipaddress
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "verification_logs/selfhosted_gpu_scout.json"
DEFAULT_OUTPUT = ROOT / "verification_logs/live_gpu_probe.json"
AGENT = "Duality-Live-GPU-Scout/1.0 (read-only; no generation)"
GPU_MARKERS = ("devices", "vram_total", "vram_free", "gpu_name", "worker_count", "workers", "model_count")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_url(value: str) -> urllib.parse.SplitResult:
    parts = urllib.parse.urlsplit(value)
    if parts.scheme.lower() != "https" or not parts.hostname:
        raise ValueError("only absolute HTTPS URLs are accepted")
    if parts.username or parts.password or parts.fragment:
        raise ValueError("URL userinfo and fragments are not accepted")
    try:
        port = parts.port
    except ValueError as exc:
        raise ValueError("invalid endpoint port") from exc
    if port is not None and not 1 <= port <= 65535:
        raise ValueError("invalid endpoint port")
    try:
        ipaddress.ip_address(parts.hostname)
    except ValueError:
        pass
    else:
        raise ValueError("bare IP endpoint is not accepted; use its documented hostname")
    return parts


def retry_delay(value: str | None) -> float | None:
    """Parse Retry-After (seconds or HTTP date); caller applies a bounded wait."""
    if not value:
        return None
    try:
        return max(0.0, float(value.strip()))
    except ValueError:
        try:
            when = email.utils.parsedate_to_datetime(value)
            if when.tzinfo is None:
                when = when.replace(tzinfo=dt.timezone.utc)
            return max(0.0, (when - dt.datetime.now(dt.timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return None


def classify_http(status: int, body: bytes, content_type: str, service_hint: str) -> tuple[str, bool]:
    text = body.decode("utf-8", errors="replace").lower()
    if status in (301, 302, 303, 307, 308):
        return "redirect_not_followed", False
    if status in (401, 403, 407):
        return "reachable_auth_or_access_denied", False
    if status == 429:
        return "reachable_rate_limited", False
    if status in (502, 503, 504):
        return "reachable_service_unavailable", False
    if not 200 <= status < 300:
        return f"reachable_http_{status}", False
    if "horde" in service_hint.lower() and ("worker" in text or "model" in text or "[]" == text.strip()):
        return "reachable_horde_status", bool(text.strip() not in ("[]", "{}", "null"))
    if service_hint.lower() == "comfyui":
        if any(marker in text for marker in ("devices", "vram_total", "vram_free")):
            return "reachable_comfyui_gpu_telemetry", True
        return ("reachable_comfyui_no_gpu_telemetry" if "json" in content_type.lower() else "reachable_non_json"), False
    if service_hint.lower() == "ollama":
        return "reachable_ollama_service", any(k in text for k in ("models", "version"))
    return ("reachable_json" if "json" in content_type.lower() else "reachable_non_json"), False


def probe(endpoint: dict[str, Any], timeout: float, retries: int, max_retry_wait: float) -> dict[str, Any]:
    result = {
        "host": endpoint.get("host"),
        "url": endpoint.get("url"),
        "service_hint": endpoint.get("service_hint", "unknown"),
        "source": endpoint.get("published_in"),
        "attempts": 0,
        "status": "not_tested",
        "gpu_evidence": False,
    }
    try:
        parts = validate_url(str(endpoint.get("url", "")))
    except (ValueError, TypeError) as exc:
        result.update(status="rejected_unsafe_url", error=str(exc))
        return result

    opener = urllib.request.build_opener(NoRedirect)
    headers = {
        "User-Agent": AGENT,
        "Accept": "application/json, text/plain;q=0.8, text/html;q=0.5",
        "ngrok-skip-browser-warning": "1",
        "Connection": "close",
    }
    req = urllib.request.Request(urllib.parse.urlunsplit(parts), headers=headers, method="GET")
    for attempt in range(retries + 1):
        result["attempts"] += 1
        try:
            with opener.open(req, timeout=timeout) as response:
                body = response.read(8192)
                content_type = response.headers.get("Content-Type", "")
                status, evidence = classify_http(response.status, body, content_type, result["service_hint"])
                result.update(status=status, http_status=response.status, content_type=content_type, gpu_evidence=evidence)
                return result
        except urllib.error.HTTPError as exc:
            body = exc.read(8192)
            content_type = exc.headers.get("Content-Type", "") if exc.headers else ""
            status, evidence = classify_http(exc.code, body, content_type, result["service_hint"])
            result.update(status=status, http_status=exc.code, content_type=content_type, gpu_evidence=evidence)
            delay = retry_delay(exc.headers.get("Retry-After") if exc.headers else None)
            if exc.code in (429, 503) and attempt < retries and delay is not None:
                if delay > max_retry_wait:
                    result["retry_skipped"] = "Retry-After exceeds configured wait ceiling"
                    return result
                result["retry_after_seconds"] = delay
                time.sleep(delay)
                continue
            return result
        except ssl.SSLCertVerificationError as exc:
            result.update(status="tls_certificate_error", error=str(exc))
            return result
        except ssl.SSLError as exc:
            result.update(status="tls_handshake_error", error=str(exc))
            return result
        except (urllib.error.URLError, TimeoutError, socket.timeout, OSError) as exc:
            reason = getattr(exc, "reason", exc)
            if isinstance(reason, ssl.SSLError):
                state = "tls_handshake_error"
            elif isinstance(reason, socket.gaierror):
                state = "dns_error"
            elif isinstance(reason, (TimeoutError, socket.timeout)):
                state = "connection_timeout"
            else:
                state = "connection_error"
            result.update(status=state, error=f"{type(reason).__name__}: {reason}")
            return result
    return result


def load_endpoints(path: Path) -> tuple[list[dict[str, Any]], str | None]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    endpoints = payload.get("published_endpoints", [])
    if not isinstance(endpoints, list):
        raise ValueError("input JSON must contain a published_endpoints array")
    unique: dict[str, dict[str, Any]] = {}
    for item in endpoints:
        url = item.get("url")
        if isinstance(url, str):
            # Keep a single read per host to avoid duplicating requests.
            unique.setdefault(str(item.get("host") or url), item)
    return list(unique.values()), payload.get("generated_at")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="scout JSON containing README-published endpoint candidates")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--workers", type=int, default=3, help="maximum concurrent endpoint GETs (1-6)")
    parser.add_argument("--timeout", type=float, default=12.0)
    parser.add_argument("--retries", type=int, default=1, help="retries only 429/503 when Retry-After is supplied")
    parser.add_argument("--max-retry-wait", type=float, default=60.0, help="do not wait beyond this Retry-After delay")
    args = parser.parse_args()
    if not 1 <= args.workers <= 6 or args.timeout <= 0 or args.retries < 0 or args.max_retry_wait < 0:
        parser.error("workers must be 1-6; timeout and wait must be positive; retries cannot be negative")
    endpoints, source_generated_at = load_endpoints(args.input)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(probe, ep, args.timeout, args.retries, args.max_retry_wait) for ep in endpoints]
        results = [future.result() for future in futures]
    data = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_report": str(args.input),
        "source_report_generated_at": source_generated_at,
        "probes": results,
        "summary": {
            "candidates": len(results),
            "http_reachable": sum("reachable" in row["status"] for row in results),
            "gpu_telemetry_observed": sum(row["gpu_evidence"] for row in results),
            "not_tested_or_failed": sum("reachable" not in row["status"] for row in results),
        },
        "limits": "Read-only HTTPS GETs only. No prompts, auth, endpoint discovery, redirects, network scans, or generation jobs. HTTP reachability does not establish free or reservable GPU capacity.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(data["summary"], indent=2))
    print(f"Detailed results: {args.output}")
    return 0 if data["summary"]["http_reachable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
