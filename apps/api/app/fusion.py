"""The connector: many sources in, one ordered answer out, and it can say why.

The old ordering scored a result by how highly its source had ranked it, times a
quality nudge. That is a vote count, not relevance: a journal index and the open
web both put *something* first, so a DOI about the wrong country could beat the
page that answered the question, and there was no way to look at a row and see
what it was doing there.

This module replaces that with features you can point at:

* **coverage** — how much of the subject the result actually carries, weighted by
  how rare each word is *in this result set*. "passport" appearing everywhere is
  worth little; "learnership" appearing in four rows out of four hundred is worth
  a lot. This is the single biggest difference between an answer and a pile.
* **the phrase** — the exact subject, ideally in the title.
* **the type** — a file of the type asked for, or a page that offers it.
* **the kind** — a repository can answer a code question; it cannot answer a
  how-to, whatever words it happens to share.
* **the source** — only a tie-break, and only from measured history.
* **the date** — a real tie-break, and a bonus only when the question asked for
  something current.

Nothing is deleted here. Every row carries a `why` list, so the page can show
what a result did to earn its place, and rows that earn nothing are marked and
sorted last rather than dropped.
"""
from __future__ import annotations

import math
import re
from typing import Any, Iterable

from . import region as region_mod
from .brief import CODE, FILES, Brief
from .freshness import age_seconds, parse as parse_date, utcnow

WORD = re.compile(r"[a-z0-9][a-z0-9'\-]{1,}")

# kinds that answer a code question and get in the way of every other one
CHATTER = {"commit", "issue", "pull", "status", "toot", "post", "comment", "thread"}
# kinds that are somebody else's search box, not a result
HUB = {"portal", "dork", "search", "hub"}

WEIGHT_TITLE, WEIGHT_URL, WEIGHT_SNIPPET = 3.0, 1.4, 1.0


def _text(hit: Any) -> dict[str, str]:
    return {
        "title": (getattr(hit, "title", "") or "").lower(),
        "url": (getattr(hit, "url", "") or "").lower(),
        "snippet": (getattr(hit, "snippet", "") or "").lower(),
    }


def idf(terms: Iterable[str], hits: list[Any]) -> dict[str, float]:
    """How much each subject word is worth in *this* set of results.

    A word in every title separates nothing; a word in four rows out of four
    hundred is the reason those four are the answer.
    """
    terms = [t for t in dict.fromkeys(terms)]
    if not terms:
        return {}
    total = max(len(hits), 1)
    weights: dict[str, float] = {}
    for term in terms:
        seen = 0
        for hit in hits:
            fields = _text(hit)
            if term in fields["title"] or term in fields["snippet"] or term in fields["url"]:
                seen += 1
        weights[term] = math.log((total + 1) / (seen + 1)) + 1.0
    return weights


def coverage(hit: Any, weights: dict[str, float]) -> float:
    """How much of the subject this result carries, 0..1."""
    if not weights:
        return 0.0
    fields = _text(hit)
    total = sum(weights.values()) or 1.0
    earned = 0.0
    for term, weight in weights.items():
        if term in fields["title"]:
            earned += weight * WEIGHT_TITLE
        elif term in fields["url"]:
            earned += weight * WEIGHT_URL
        elif term in fields["snippet"]:
            earned += weight * WEIGHT_SNIPPET
    ceiling = sum(w * WEIGHT_TITLE for w in weights.values()) or 1.0
    return max(0.0, min(1.0, earned / ceiling))


def _phrase_hit(hit: Any, phrase: str) -> str:
    if not phrase:
        return ""
    lowered = phrase.lower()
    fields = _text(hit)
    if lowered in fields["title"]:
        return "title"
    if lowered in fields["snippet"]:
        return "snippet"
    if lowered.replace(" ", "-") in fields["url"] or lowered.replace(" ", "") in fields["url"]:
        return "url"
    return ""


def _type_state(hit: Any, types: list[str]) -> str:
    if not types:
        return ""
    ext = (getattr(hit, "file_ext", None) or "").lower()
    wanted = {t.lower() for t in types}
    if ext and ext in wanted:
        return "is"
    if "offers-type" in (getattr(hit, "tags", []) or []):
        return "offers"
    return "other"


def _fresh_bonus(hit: Any, brief: Brief) -> float:
    if not brief.fresh:
        return 0.0
    stamp = parse_date(getattr(hit, "published_at", None) or getattr(hit, "published", None))
    age = age_seconds(stamp, utcnow()) if stamp else None
    if age is None:
        return 0.0
    if age < 0:
        return 0.0
    days = age / 86400.0
    if days <= 1:
        return 10.0
    if days <= 7:
        return 8.0
    if days <= 30:
        return 5.0
    if days <= 180:
        return 2.0
    return 0.0


def score(hit: Any, brief: Brief, weights: dict[str, float], trust: float = 0.5,
          region: str | None = None) -> tuple[float, list[str], bool]:
    """One result's place in the answer, and the reasons for it.

    Returns (score 0..100, why, answers_the_question). A row that answers
    nothing is *not* thrown away — it comes back with `answers_the_question`
    False so it can be kept, counted and sorted below the rest.
    """
    why: list[str] = []
    points = 0.0

    covered = coverage(hit, weights)
    points += 60.0 * covered
    hit_words = sum(1 for term in weights if term in _text(hit)["title"]
                    or term in _text(hit)["snippet"] or term in _text(hit)["url"])
    if weights:
        why.append(f"{hit_words} of {len(weights)} subject word{'s' if len(weights) != 1 else ''}")

    phrase_where = _phrase_hit(hit, brief.phrase)
    if phrase_where == "title":
        points += 20.0
        why.append("the whole subject is in its title")
    elif phrase_where:
        points += 10.0
        why.append(f"the whole subject is in its {phrase_where}")

    state = _type_state(hit, brief.types)
    if state == "is":
        points += 15.0
        why.append(f"it is a {brief.types[0]}")
    elif state == "offers":
        points += 8.0
        why.append(f"it offers a {brief.types[0]}")

    kind = (getattr(hit, "kind", "") or "").lower()
    if kind in brief.kinds:
        points += 6.0
        why.append("it is the kind of result the question wants")
    if kind in CHATTER and brief.shape != CODE:
        points -= 18.0
        why.append("a commit or post, not an answer")
    if kind in HUB:
        points -= 25.0
        why.append("a search box, not a result")

    # Whose answer is this? A page about the right subject in the wrong country is
    # the failure the suite kept catching, so the place counts — visibly, and as a
    # nudge rather than a filter: the row is moved, not removed.
    place_code, place_name = region_mod.expected(brief.place, region)
    bump = 0
    if place_name:
        text = " ".join(str(getattr(hit, field, "") or "")
                        for field in ("title", "snippet", "url"))
        bump, reason = region_mod.affinity(text, place_name, place_code)
        bump += region_mod.tld_bonus(getattr(hit, "url", "") or "", place_code)
        if bump:
            points += bump
        if reason:
            why.append(reason)

    points += _fresh_bonus(hit, brief)
    if brief.fresh and (hit.age_seconds if getattr(hit, "age_seconds", None) is not None
                        else None) is not None:
        why.append(f"dated {hit.age_human or 'recently'}")

    # A language label is a guess made by a detector on a sample of the page, and
    # it was penalising South African English pages as "not English". It only
    # counts against a result that is not about the place the answer is for: if
    # the page is about the right country, the label is our error, not its fault.
    language = str(getattr(hit, "language", "") or "")
    if language and not language.startswith("en") and bump <= 0:
        points -= 6.0
        why.append(f"not in English (looks like {language})")

    # only a tie-break, and only measured: how often this source's results have
    # survived into the top of an answer before
    points += 8.0 * max(0.0, min(1.0, trust)) - 2.0

    answers = covered >= 0.34 or bool(phrase_where)
    if brief.types and state == "is":
        answers = True
    if not answers:
        why.append("none of the subject words are in it")
    return max(0.0, min(100.0, points)), why, answers


def order(hits: list[Any], brief: Brief, trust: dict[str, float] | None = None,
          ascending: bool = False, region: str | None = None) -> list[Any]:
    """Order the answer: relevance first, freshness inside it, hubs last.

    `trust` maps a source id to how well it has done for this kind of question;
    missing means unknown, which is scored as average rather than as bad.
    """
    if not hits:
        return []
    weights = idf(brief.terms, hits)
    trust = trust or {}
    scored: list[tuple[tuple, Any]] = []
    for hit in hits:
        value, why, answers = score(hit, brief, weights,
                                    trust.get(hit.provider, 0.5), region)
        meta = dict(getattr(hit, "meta", None) or {})
        meta["why"] = why
        hit.meta = meta
        hit.off_topic = not answers
        scored.append(((0 if answers else 1,
                        -value if not ascending else value,
                        -(getattr(hit, "freshness", 0.0) or 0.0),
                        -(getattr(hit, "depth", 0) or 0)), hit))
    scored.sort(key=lambda pair: pair[0])
    return [hit for _, hit in scored]
