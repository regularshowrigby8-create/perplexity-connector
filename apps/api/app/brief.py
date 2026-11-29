"""The brief: what a search is asking for, in the terms the rest of the engine uses.

The understander reads the question well — it finds the subject, the kind of
thing wanted, the place, the file type, the years. What it never produced was a
*decision*: something the router could act on ("this is a how-to, it needs the
open web and fresh pages, not a grant registry") and something the ranker could
score against ("these are the words that carry the subject, and this one is the
rare one").

That is what this module adds, and it is deliberately a small, flat, inspectable
object: subject terms, whether the question is a how-to or a request for a file
or a grant or a dataset or code, whether it needs to be fresh, which kinds of
result could possibly answer it, and one plain sentence saying what would.

It is built from the understander rather than replacing it — the cues, the
taxonomy and the place list stay where they are.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# The shapes a search can take. Each one decides where to look, what could
# answer it, and which ordering the answer uses.
HOWTO = "how-to"           # how/why/what/where/when questions: instructions, explanations
FILES = "files"            # a file was asked for by type
OPPORTUNITIES = "opportunities"   # grants, tenders, funding, vacancies
APPLICATIONS = "applications"     # forms, applications, learnerships, admissions
DATASETS = "datasets"      # statistics, open data, tables
CODE = "code"              # repositories, packages, errors
NEWS = "news"              # something that happened or is happening now
REFERENCE = "reference"    # who/what is X: encyclopaedic
LOOKUP = "lookup"          # a name, a place, an organisation, a product

FRESH_WORDS = ("today", "tonight", "now", "current", "currently", "latest", "breaking",
               "this week", "this month", "this year", "schedule", "live", "update",
               "updates", "recent", "recently", "new", "news", "2026", "2027")
CODE_WORDS = ("github", "repository", "repo", "npm", "pip", "pypi", "crate", "library",
              "package", "sdk", "api", "compile", "compiler", "error", "exception",
              "stack trace", "traceback", "bug", "install", "dockerfile", "docker",
              "kubernetes", "typescript", "javascript", "python", "rust", "golang",
              "java", "php", "ruby", "swift", "kotlin", "cli", "framework", "npmjs")
FILLER = {"the", "and", "for", "with", "from", "that", "this", "into", "over", "under",
          "about", "near", "next", "last", "new", "best", "top", "list", "all", "any",
          "how", "what", "when", "where", "which", "who", "why", "can", "could", "should",
          "would", "you", "your", "our", "a", "an", "to", "of", "in", "on", "at", "is",
          "are", "do", "does", "it", "i", "me", "my", "we", "us", "site", "www", "com",
          "org", "net", "http", "https", "html", "php", "please", "need", "want", "find",
          "get", "looking", "look", "free", "download", "by", "per"}

QUESTION_WORDS = ("how", "why", "what", "where", "when", "who", "which", "can", "do",
                  "does", "is", "are", "should", "will", "guide", "tutorial", "steps")


@dataclass
class Brief:
    query: str
    subject: str = ""
    terms: list[str] = field(default_factory=list)
    phrase: str = ""
    types: list[str] = field(default_factory=list)
    place: str | None = None
    shape: str = LOOKUP
    fresh: bool = False
    lens: str = "all"
    wants: tuple[str, ...] = ()      # capabilities the answer needs
    kinds: tuple[str, ...] = ()      # hit kinds that could answer it
    why: str = ""
    notes: list[str] = field(default_factory=list)

    def as_meta(self) -> dict[str, Any]:
        return {
            "shape": self.shape, "subject": self.subject, "terms": self.terms,
            "phrase": self.phrase, "types": self.types, "place": self.place,
            "fresh": self.fresh, "lens": self.lens, "wants": list(self.wants),
            "kinds": list(self.kinds), "why": self.why, "notes": self.notes,
        }


# Kinds of result that can answer each shape, best first. "page" is nearly
# always acceptable; the specialised kinds are what a shape is really after.
SHAPE_KINDS: dict[str, tuple[str, ...]] = {
    HOWTO: ("page", "document", "reference", "guide", "article"),
    FILES: ("file", "document", "page"),
    OPPORTUNITIES: ("opportunity", "application", "document", "page"),
    APPLICATIONS: ("application", "form", "document", "page"),
    DATASETS: ("dataset", "file", "page"),
    CODE: ("repository", "package", "code", "issue", "page"),
    NEWS: ("page", "article", "post", "status"),
    REFERENCE: ("reference", "page", "entity"),
    LOOKUP: ("page", "reference", "document", "repository", "entity"),
}

# Where the answer has to come from, by shape. The open web is in all of them:
# it is the only place that can answer an unanticipated question.
SHAPE_WANTS: dict[str, tuple[str, ...]] = {
    HOWTO: ("open-web", "reference", "news"),
    FILES: ("files", "open-web"),
    OPPORTUNITIES: ("opportunities", "open-web", "news"),
    APPLICATIONS: ("applications", "opportunities", "open-web"),
    DATASETS: ("datasets", "open-web", "reference"),
    CODE: ("code", "open-web"),
    NEWS: ("news", "open-web"),
    REFERENCE: ("reference", "open-web"),
    LOOKUP: ("open-web", "reference", "news"),
}


def _has(text: str, words: tuple[str, ...]) -> bool:
    return any(re.search(r"\b" + re.escape(word) + r"\b", text) for word in words)


def read(raw_query: str, understanding: Any, lens: str = "all") -> Brief:
    """Turn the query and the understanding into something the engine can act on."""
    query = (raw_query or "").strip()
    lowered = query.lower()
    subject = str(getattr(understanding, "subject", "") or "").strip()
    types = [t.lower() for t in (getattr(understanding, "file_types", []) or [])]
    kind = str(getattr(understanding, "kind", "") or "")
    places = getattr(understanding, "places", []) or []

    # The words that carry the subject, taken from what the person actually typed.
    #
    # This used to trust the understander's phrase list for the subject, and the
    # phrase list is ranked by RAKE — so "how to renew a passport in south africa"
    # came out as the subject "south africa": the place won and the question was
    # thrown away. The words are now the query's own words, minus the type asked
    # for, minus filler, minus the place and organisation names (those are
    # conditions on the answer, not its subject). The phrase is the run of those
    # words as it appears in the query, which is why it still reads like English.
    place_words: set[str] = set()
    for place in places:
        place_words.update(w for w in re.findall(r"[a-z0-9'\-]+", str(place).lower()) if len(w) > 2)
    for org in getattr(understanding, "orgs", []) or []:
        place_words.update(w for w in re.findall(r"[a-z0-9'\-]+", str(org).lower()) if len(w) > 2)
    type_words = set(types)
    tokens = [(m.group(0), m.start(), m.end())
              for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9'\-]+", query)]
    # The place stays in the subject words. Taking it out made "population by
    # province south africa" match a population page for any country — the place
    # is a condition on the answer, so a result that ignores it should score
    # lower, not the same.
    keep = [(w, start, end) for w, start, end in tokens
            if len(w) > 1
            and w.lower() not in FILLER
            and w.lower() not in type_words]
    terms = list(dict.fromkeys(w.lower() for w, _s, _e in keep))
    phrase = ""
    if keep:
        first, last = keep[0][1], keep[-1][2]
        phrase = query[first:last].strip(" ,.;:")
    if not terms:
        # a query made only of a place, or of filler: fall back to the typed words
        terms = [w.lower() for w, _s, _e in tokens if len(w) > 2]
        phrase = phrase or query

    # The shape, decided by what was asked for before what was typed.
    if lens == "opportunities" or kind == "tender":
        shape = OPPORTUNITIES
    elif lens == "applications" or kind == "form":
        shape = APPLICATIONS
    elif lens == "datasets" or kind == "dataset":
        shape = DATASETS
    elif types:
        shape = FILES
    elif _has(lowered, CODE_WORDS):
        shape = CODE
    elif _has(lowered, ("today", "tonight", "now", "latest", "breaking", "schedule", "live")):
        shape = NEWS
    elif _has(lowered, QUESTION_WORDS):
        shape = HOWTO
    elif kind in ("document", "report"):
        shape = LOOKUP
    else:
        shape = LOOKUP

    fresh = shape == NEWS or _has(lowered, FRESH_WORDS)
    wants = SHAPE_WANTS.get(shape, ("open-web",))
    if lens == "files" and "files" not in wants:
        wants = (*wants, "files")

    brief = Brief(query=query, subject=subject or query, terms=list(dict.fromkeys(terms)),
                  phrase=phrase, types=types, place=(places[0] if places else None),
                  shape=shape, fresh=fresh, lens=lens, wants=wants,
                  kinds=SHAPE_KINDS.get(shape, ("page",)))
    brief.why = describe(brief)
    if type(brief) is Brief and not brief.terms:
        brief.notes.append("no subject words survived the reading")
    return brief


def describe(brief: Brief) -> str:
    """One sentence a person can read, saying what the engine thinks it was asked."""
    about = brief.phrase or brief.subject or brief.query
    if brief.shape == FILES:
        what = f"a {brief.types[0] if brief.types else 'file'}"
    elif brief.shape == OPPORTUNITIES:
        what = "something to apply for"
    elif brief.shape == APPLICATIONS:
        what = "an application or form"
    elif brief.shape == DATASETS:
        what = "data or a table"
    elif brief.shape == CODE:
        what = "code or a package"
    elif brief.shape == NEWS:
        what = "what is happening now"
    elif brief.shape == HOWTO:
        what = "an explanation or instructions"
    elif brief.shape == REFERENCE:
        what = "a reference entry"
    else:
        what = "the thing named"
    place = f" in {brief.place.title()}" if brief.place else ""
    fresh = ", and it has to be current" if brief.fresh and brief.shape != NEWS else ""
    return f"{what.capitalize()} about “{about}”{place}{fresh}."
