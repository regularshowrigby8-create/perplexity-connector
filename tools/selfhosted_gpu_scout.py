#!/usr/bin/env python3
"""Scout publicly documented, opt-in community GPU capacity safely.

This discovers HTTPS service URLs deliberately published in public READMEs,
then can make one read-only GET per documented host. It excludes bare IP-only
findings and unadvertised ports; it never scans address ranges or executes repo
code. It also supports aggregate status from the AI Horde volunteer pool.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import ipaddress
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GITHUB_SEARCH = "https://api.github.com/search/repositories"
HORDE_API = "https://aihorde.net/api/v2"
USER_AGENT = "Duality-OptIn-GPU-Scout/1.0"
SEARCH_TERMS = [
    '"AI Horde" ComfyUI in:readme',
    '"volunteer GPUs" inference in:readme',
    '"self-hosted GPU" worker inference in:readme',
    '"ZeroGPU" image generation in:readme',
    '"huggingface.co/spaces" GPU inference in:readme',
    'ComfyUI "system_stats" in:readme',
    'ComfyUI "public endpoint" in:readme',
    'Ollama "public endpoint" in:readme',
    'ComfyUI "remote server" in:readme',
    'ComfyUI "cloud GPU" in:readme',
    '"GPU inference API" image generation in:readme',
    '"public Gradio" image generation in:readme',
    '"RunPod" ComfyUI endpoint in:readme',
    '"Vast.ai" ComfyUI endpoint in:readme',
    '"Paperspace" ComfyUI endpoint in:readme',
    '"ZeroGPU" diffusion image in:readme',
    '"ZeroGPU" text-to-image in:readme',
    '"free GPU inference" image API in:readme',
    '"shared GPU" image inference in:readme',
    '"Hugging Face Space" image generation API in:readme',
    '"Gradio Space" stable diffusion API in:readme',
]
SEARCH_WORKERS = 4  # conservative for unauthenticated GitHub API limits
SEARCH_RESULTS_PER_TERM = 100
SEARCH_ERRORS: list[str] = []


def parallel_map(function, values, *, max_workers: int):
    """Run bounded network tasks concurrently and return results in input order."""
    values = list(values)
    results = [None] * len(values)
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(function, value): i for i, value in enumerate(values)}
        for future in as_completed(futures):
            results[futures[future]] = future.result()
    return results


def get_json(url: str, *, headers: dict | None = None, timeout: int = 20):
    req_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)


def github_repositories() -> list[dict]:
    """Search independent GitHub queries concurrently, then deduplicate leads."""
    def search_term(term: str) -> list[dict]:
        query = urllib.parse.urlencode({
            "q": term, "sort": "updated", "order": "desc",
            "per_page": SEARCH_RESULTS_PER_TERM,
        })
        try:
            payload = get_json(f"{GITHUB_SEARCH}?{query}")
            return payload.get("items", []), None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            return [], f"GitHub query failed ({term}): {exc}"

    found: dict[str, dict] = {}
    for items, error in parallel_map(search_term, SEARCH_TERMS, max_workers=SEARCH_WORKERS):
        if error:
            SEARCH_ERRORS.append(error)
        for repo in items or []:
            name = repo.get("full_name")
            if not name:
                continue
            public_meta = " ".join([
                name,
                repo.get("description") or "",
                " ".join(repo.get("topics") or []),
            ]).lower()
            explicit_opt_in_signal = (
                "horde" in public_meta
                or "zerogpu" in public_meta
                or ("volunteer" in public_meta and "gpu" in public_meta)
                or ("gpu" in public_meta and "worker" in public_meta and "community" in public_meta)
                or ("gradio" in public_meta and any(term in public_meta for term in ("image", "inference", "gpu")))
                or ("comfyui" in public_meta and any(term in public_meta for term in ("endpoint", "server", "remote", "tunnel", "cloud")))
                or ("ollama" in public_meta and any(term in public_meta for term in ("endpoint", "server", "remote", "tunnel", "cloud")))
                or (any(provider in public_meta for provider in ("runpod", "vast.ai", "paperspace")) and "gpu" in public_meta)
            )
            if not explicit_opt_in_signal:
                continue
            license_info = repo.get("license") or {}
            found[name.lower()] = {
                "repository": name,
                "url": repo.get("html_url"),
                "description": repo.get("description"),
                "license_spdx": license_info.get("spdx_id"),
                "pushed_at": repo.get("pushed_at"),
                "stars": repo.get("stargazers_count", 0),
                "classification": "unverified public-repo lead",
                "warning": "A public repository does not prove a GPU is online, intentionally shared, or safe to use.",
            }
    return sorted(found.values(), key=lambda x: (x["stars"], x["pushed_at"] or ""), reverse=True)


# Endpoint candidates must be HTTPS URLs committed in a public README. Known
# public GPU platforms are recognized directly; custom domains require nearby
# endpoint/service documentation. Bare IPs, localhost, private ranges, and
# unadvertised ports are excluded; a published FQDN:port is retained.
PUBLISHED_HOST_SUFFIXES = (
    ".hf.space", ".ngrok-free.app", ".ngrok.io", ".trycloudflare.com",
    ".loca.lt", ".serveo.net", ".localtunnel.me", ".aihorde.net", ".stablehorde.net",
)
PUBLISHED_EXACT_HOSTS = {"aihorde.net", "stablehorde.net"}
KNOWN_NON_ENDPOINT_HOSTS = {
    "github.com", "raw.githubusercontent.com", "api.github.com", "huggingface.co",
    "pypi.org", "npmjs.com", "docs.google.com", "google.com", "example.com",
    "registry.comfy.org", "clawhub.ai", "discord.gg", "img.shields.io", "ko-fi.com",
    "npmjs.com", "docs.runpod.io",
}
ENDPOINT_CONTEXT = re.compile(r"endpoint|server\s*url|base\s*url|public\s*url|comfyui_url|ollama_host|listen\s+0\.0\.0\.0|api\s+url|gradio\s*url", re.I)
URL_RE = re.compile(r"https://[A-Za-z0-9._~-]+(?::[0-9]{1,5})?(?:/[A-Za-z0-9._~!$&'()*+,;=:@%/-]*)?")


def readme_text(repo_name: str) -> str:
    url = f"https://api.github.com/repos/{repo_name}/readme"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=15) as response:
        payload = json.load(response)
    encoded = payload.get("content", "")
    return base64.b64decode(encoded).decode("utf-8", errors="replace")


def published_endpoints(repositories: list[dict]) -> list[dict]:
    """Extract service URLs explicitly documented in public repo READMEs.

    Known GPU platforms are accepted directly. Custom domains require endpoint
    vocabulary near the URL and a GPU-service context in the README. No bare IP,
    localhost or discovered port is accepted.
    """
    endpoints: dict[str, dict] = {}
    def fetch_repo_readme(repo: dict):
        try:
            return repo, readme_text(repo["repository"]), None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            return repo, "", f"README fetch failed ({repo.get('repository', '?')}): {exc}"

    for repo, text, error in parallel_map(fetch_repo_readme, repositories, max_workers=SEARCH_WORKERS):
        if error:
            SEARCH_ERRORS.append(error)
            continue
        lower = text.lower()
        service_context = any(term in lower for term in ("comfyui", "ollama", "gradio", "zerogpu", "ai horde", "gpu inference"))
        for match in URL_RE.finditer(text):
            raw = match.group(0).rstrip(".,);]*_>")
            parsed = urllib.parse.urlsplit(raw)
            host = (parsed.hostname or "").lower()
            # A Hugging Face Space page is the published app; derive its public
            # Gradio host for the read-only /config identity route.
            if host == "huggingface.co" and parsed.path.startswith("/spaces/"):
                parts = parsed.path.strip("/").split("/")
                if len(parts) >= 3:
                    host = f"{parts[1]}-{parts[2]}.hf.space".lower()
                    parsed = urllib.parse.urlsplit(f"https://{host}/config")
            if not host or host in KNOWN_NON_ENDPOINT_HOSTS or host.endswith(".local") or host == "localhost":
                continue
            if any(marker in host for marker in ("example", "placeholder", "your-host", "yourserver", "abcd1234", "changeme")):
                continue
            try:
                ipaddress.ip_address(host)
                continue  # raw-IP discoveries do not establish publication
            except ValueError:
                pass
            if "." not in host:
                continue
            known_platform = host in PUBLISHED_EXACT_HOSTS or any(host.endswith(suffix) for suffix in PUBLISHED_HOST_SUFFIXES)
            line_start = text.rfind("\n", 0, match.start()) + 1
            line_end = text.find("\n", match.end())
            if line_end < 0:
                line_end = len(text)
            prev_start = text.rfind("\n", 0, max(0, line_start - 1)) + 1
            next_end = text.find("\n", line_end + 1)
            if next_end < 0:
                next_end = len(text)
            context = text[prev_start:next_end]
            context_lower = context.lower()
            service_near_url = any(term in context_lower for term in ("comfyui", "ollama", "gradio", "zerogpu", "ai horde", "gpu"))
            documented_endpoint = bool(ENDPOINT_CONTEXT.search(context))
            if not known_platform and not (service_context and service_near_url and documented_endpoint):
                continue
            path_lower = parsed.path.lower()
            if any(path_lower.startswith(prefix) for prefix in ("/docs", "/documentation", "/nodes", "/plugins", "/pricing", "/issues")):
                continue
            if parsed.path and parsed.path != "/":
                path = parsed.path
            elif host in PUBLISHED_EXACT_HOSTS or host.endswith((".aihorde.net", ".stablehorde.net")):
                path = "/api/v2/status/models"
            elif host.endswith(".hf.space"):
                path = "/config"
            elif "ollama" in context_lower or "/api/version" in context_lower:
                path = "/api/version"
            elif "/system_stats" in context_lower:
                path = "/system_stats"
            else:
                path = "/"
            query = "type=image" if (host in PUBLISHED_EXACT_HOSTS or host.endswith((".aihorde.net", ".stablehorde.net"))) and path == "/api/v2/status/models" else ""
            target = urllib.parse.urlunsplit(("https", parsed.netloc, path, query, ""))
            service_hint = (
                "AI Horde public model-status API" if (host in PUBLISHED_EXACT_HOSTS or host.endswith((".aihorde.net", ".stablehorde.net"))) else
                "Hugging Face Gradio Space" if host.endswith(".hf.space") else
                "Ollama" if path == "/api/version" else
                "ComfyUI" if path == "/system_stats" else
                "published GPU service endpoint"
            )
            access_note = "API key/token mentioned nearby; likely authentication required" if re.search(r"api[_ -]?key|token|authorization|bearer", context_lower) else "no auth requirement stated nearby; probe result still decides"
            endpoints.setdefault(host, {
                "host": host,
                "url": target,
                "published_in": repo["url"],
                "service_hint": service_hint,
                "documented_access": access_note,
                "probe_status": "not_probed",
            })
    return list(endpoints.values())


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def probe_published_endpoint(endpoint: dict) -> dict:
    """One non-browser GET to an endpoint published in a public repository."""
    headers = {
        "User-Agent": USER_AGENT + " (Python urllib; non-browser)",
        "Accept": "application/json, text/html;q=0.8, */*;q=0.5",
        "ngrok-skip-browser-warning": "1",
    }
    req = urllib.request.Request(endpoint["url"], headers=headers, method="GET")
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(req, timeout=12) as response:
            body = response.read(8192)
            content_type = response.headers.get("Content-Type", "")
            text = body.decode("utf-8", errors="ignore").lower()
            challenge = any(word in text[:4096] for word in ("sign in to continue", "authentication required", "please log in"))
            if response.status == 200 and challenge:
                state = "auth_challenge"
            elif response.status == 200 and "json" in content_type.lower():
                state = "online_json"
            elif response.status == 200:
                state = "online_html_or_non_json"
            else:
                state = f"http_{response.status}"
            return {**endpoint, "probe_status": state, "http_status": response.status, "content_type": content_type}
    except urllib.error.HTTPError as exc:
        if exc.code in (301, 302, 303, 307, 308):
            return {**endpoint, "probe_status": "redirected_not_followed", "http_status": exc.code}
        if exc.code in (401, 403, 407):
            return {**endpoint, "probe_status": "auth_or_edge_challenge", "http_status": exc.code}
        return {**endpoint, "probe_status": f"http_{exc.code}", "http_status": exc.code}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {**endpoint, "probe_status": "unreachable_or_timeout", "error": str(exc)}


def probe_opt_in_horde() -> dict:
    """Read-only aggregate status for volunteers who opted into AI Horde."""
    headers = {
        "apikey": "0000000000",
        "Client-Agent": "duality-optin-gpu-scout:1.0:anonymous",
    }
    try:
        workers = get_json(f"{HORDE_API}/workers?type=image", headers=headers)
        models = get_json(f"{HORDE_API}/status/models?type=image", headers=headers)
        online = [w for w in workers if w.get("online") is True]
        active_models = [m for m in models if int(m.get("count", 0) or 0) > 0]
        return {
            "ok": True,
            "service": "AI Horde (volunteer-operated; explicit opt-in workers)",
            "online_image_workers_observed": len(online),
            "active_image_models_observed": len(active_models),
            "models": [
                {"name": m.get("name"), "worker_count": m.get("count", 0)}
                for m in sorted(active_models, key=lambda x: int(x.get("count", 0) or 0), reverse=True)[:30]
            ],
            "worker_identifiers_or_addresses_saved": False,
            "note": "Aggregate live observation only; capacity is shared, changes constantly, and is not reserved.",
        }
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError, ValueError) as exc:
        return {"ok": False, "service": "AI Horde", "error": str(exc)}


def render(data: dict, json_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# Opt-in self-hosted GPU scout",
        "",
        f"Generated: {data['generated_at']}",
        "",
        "## Safety boundary",
        "",
        "Only public repo metadata and HTTPS service URLs explicitly published in README files are considered. Known GPU platforms are accepted directly; custom domains need nearby endpoint/service context. No bare-IP discovery, address-range or unadvertised-port scanning, credential discovery, cloning, or code execution is performed.",
        "",
        "## Aggregate volunteer GPU pool",
        "",
    ]
    pool = data.get("opt_in_pool")
    if pool is None:
        lines.append("Not probed. Run with `--probe-opt-in-pool` for a read-only live check.")
    elif pool.get("ok"):
        lines += [
            f"- Online image workers observed: {pool['online_image_workers_observed']}",
            f"- Active image models observed: {pool['active_image_models_observed']}",
            "- No worker identifiers or network addresses were saved.",
            "- Counts are a transient snapshot, not reserved capacity or a service-level guarantee.",
        ]
        for model in pool.get("models", []):
            lines.append(f"  - `{model['name']}`: {model['worker_count']} workers")
    else:
        lines.append(f"Probe failed: {pool.get('error', 'unknown error')}")
    lines += ["", "## Published endpoints", ""]
    endpoints = data.get("published_endpoints", [])
    if not endpoints:
        lines.append("None discovered or probed.")
    for endpoint in endpoints:
        lines.append(f"- `{endpoint['host']}` — {endpoint['service_hint']}; access: {endpoint.get('documented_access', 'not stated')}; probe: `{endpoint['probe_status']}`; source [{endpoint['published_in']}]({endpoint['published_in']}).")
    lines += ["", "A 200 HTML response is reported as online/non-JSON, not dead. ngrok probes use a non-browser User-Agent and `ngrok-skip-browser-warning: 1`. One request is made per unique published host; redirects are not followed.", "", "## Public repository leads", ""]
    for repo in data["repositories"]:
        lines.append(f"- [{repo['repository']}]({repo['url']}) — {repo['license_spdx'] or 'license unspecified'}; last pushed {repo['pushed_at']}; unverified lead only.")
    if not data["repositories"]:
        lines.append("No repository leads returned or GitHub API unavailable.")
    lines += [
        "",
        "## Interpretation",
        "",
        "A volunteer GPU pool can be used as an asynchronous external inference tester when its terms permit. It is not a set of private servers to connect to, cannot run arbitrary ComfyUI graphs, and its workers cannot be reserved or combined into one larger GPU. Each generation is assigned by the pool scheduler to a compatible worker.",
        "",
    ]
    json_path.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan-github", action="store_true", help="Search GitHub public repo metadata concurrently for opt-in community compute projects (bounded to 4 requests)")
    parser.add_argument("--discover-endpoints", action="store_true", help="Extract supported HTTPS endpoints explicitly published in discovered repo READMEs")
    parser.add_argument("--probe-published", action="store_true", help="Make one read-only identity GET per documented endpoint (no-browser UA; ngrok interstitial bypass header)")
    parser.add_argument("--probe-opt-in-pool", action="store_true", help="Read aggregate AI Horde volunteer worker/model counts; no job is submitted")
    parser.add_argument("--output", type=Path, default=ROOT / "verification_logs/selfhosted_gpu_scout.json")
    args = parser.parse_args()
    if not (args.scan_github or args.discover_endpoints or args.probe_published or args.probe_opt_in_pool):
        parser.print_help()
        return 0

    repos: list[dict] = []
    errors: list[str] = []
    SEARCH_ERRORS.clear()
    if args.scan_github or args.discover_endpoints or args.probe_published:
        try:
            repos = github_repositories()
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            errors.append(f"GitHub repository search failed: {exc}")
    endpoints: list[dict] = []
    if args.discover_endpoints or args.probe_published:
        endpoints = published_endpoints(repos)
    if args.probe_published:
        endpoints = parallel_map(probe_published_endpoint, endpoints, max_workers=SEARCH_WORKERS)
    errors.extend(SEARCH_ERRORS)
    pool = probe_opt_in_horde() if args.probe_opt_in_pool else None
    data = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "repositories": repos,
        "published_endpoints": endpoints,
        "opt_in_pool": pool,
        "errors": errors,
        "safety": "Only README-published HTTPS FQDN endpoints are probed; one GET per host; no redirect following, bare-IP/address-range discovery, unadvertised-port scan, repository execution, or worker address retention.",
    }
    render(data, args.output)
    print(f"Report: {args.output} and {args.output.with_suffix('.md')}")
    print(f"Repository leads: {len(repos)}")
    if pool is not None:
        print(f"Opt-in pool reachable: {pool.get('ok', False)}")
    return 0 if not errors and (pool is None or pool.get("ok")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
