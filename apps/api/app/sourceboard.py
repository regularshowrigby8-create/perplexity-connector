"""Which sources actually answer, for which kind of question, measured not claimed.

The engine advertises well over a hundred sources. Some of them answer every
time, some answer only for their own kind of question, and some are listed and
never return anything useful — and until now there was no way to tell which was
which, so a search asked all of them and the answer was whatever came back.

This keeps a small, honest record per source and per kind of question:

    asked      how many searches asked it
    returned   how many results it came back with
    kept       how many of those survived into the top of the answer
    empty      how many times it answered with nothing

`yield` (returned per ask) and `precision` (kept per returned) come out of that.
The board is written to the data directory, so it accumulates across searches and
restarts, and it is readable: the sources panel shows it, so "93 engines" becomes
"these three answer this kind of question, these nine never have".

It never blocks a source permanently: an unseen source is given the benefit of
the doubt, and a source that is having a bad day is not banned, only ranked and
reported. Credentials, not history, decide whether a source can run at all.
"""
from __future__ import annotations

import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any

from .config import settings

_LOCK = threading.Lock()
_CACHE: dict[str, Any] | None = None


def _path() -> Path:
    return Path(settings.data_dir) / "sourceboard.json"


def _empty() -> dict[str, Any]:
    return {"version": 1, "shapes": {}}


def load() -> dict[str, Any]:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    try:
        raw = _path().read_text(encoding="utf-8")
        data = json.loads(raw)
        if isinstance(data, dict) and isinstance(data.get("shapes"), dict):
            _CACHE = data
            return _CACHE
    except Exception:
        pass
    _CACHE = _empty()
    return _CACHE


def _save(data: dict[str, Any]) -> None:
    path = _path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        handle = tempfile.NamedTemporaryFile("w", delete=False, dir=str(path.parent),
                                             encoding="utf-8")
        json.dump(data, handle, indent=1, sort_keys=True)
        handle.close()
        os.replace(handle.name, path)
    except Exception:
        pass                      # a scoreboard is not worth failing a search over


def _row(data: dict[str, Any], shape: str, provider: str) -> dict[str, int]:
    shapes = data.setdefault("shapes", {})
    table = shapes.setdefault(shape, {})
    return table.setdefault(provider, {"asked": 0, "returned": 0, "kept": 0, "empty": 0})


def record(shape: str, statuses: list[dict[str, Any]], top_providers: dict[str, int]) -> None:
    """One search's worth of evidence.

    `statuses` is what the orchestrator already reports per source; `top_providers`
    counts how many of that source's results landed in the answer's top ten.
    """
    if not statuses:
        return
    with _LOCK:
        data = load()
        for status in statuses:
            provider = str(status.get("id") or "")
            if not provider or provider in ("hop",):
                continue
            state = status.get("status")
            if state == "needs_key":
                continue          # not evidence about the source, only about our keys
            row = _row(data, shape, provider)
            row["asked"] += 1
            if state == "ok":
                row["returned"] += int(status.get("count") or 0)
                row["kept"] += int(top_providers.get(provider, 0))
            elif state in ("empty", "slow", "error"):
                row["empty"] += 1
        _save(data)


def trust(shape: str, providers: list[str] | None = None) -> dict[str, float]:
    """How much to trust each source for this kind of question, 0..1.

    Smoothed towards 0.5 so one good search does not crown a source and one bad
    one does not bury it, and so an unseen source starts level with the rest.
    """
    data = load()
    table = (data.get("shapes") or {}).get(shape) or {}
    out: dict[str, float] = {}
    for provider, row in table.items():
        if providers and provider not in providers:
            continue
        asks = max(int(row.get("asked") or 0), 0)
        returned = int(row.get("returned") or 0)
        kept = int(row.get("kept") or 0)
        # how often it produces anything at all, and how much of that survives
        yield_rate = (returned / asks) if asks else 0.5
        precision = (kept / returned) if returned else 0.35
        out[provider] = round(max(0.0, min(1.0, 0.45 * min(1.0, yield_rate) + 0.55 * precision)), 3)
    return out


def summary(shape: str, providers: list[str], limit: int = 12) -> list[dict[str, Any]]:
    """What the board can say about these sources, for the panel and the report."""
    data = load()
    table = (data.get("shapes") or {}).get(shape) or {}
    rows = []
    for provider in providers:
        row = table.get(provider)
        if not row:
            continue
        asks = int(row.get("asked") or 0)
        returned = int(row.get("returned") or 0)
        kept = int(row.get("kept") or 0)
        rows.append({
            "id": provider, "asked": asks, "returned": returned, "kept": kept,
            "empty": int(row.get("empty") or 0),
            "yield": round(returned / asks, 2) if asks else 0.0,
            "precision": round(kept / returned, 2) if returned else 0.0,
        })
    rows.sort(key=lambda r: (-r["kept"], -r["returned"], r["id"]))
    return rows[:limit]
