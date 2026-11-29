"""What each source is actually for.

The engine lists a lot of sources and that list was never the problem. The
problem is that it treated them as interchangeable: a search for a learnership
form went to the same fan-out as a search for a Rust crate, and 90-odd sources
that cannot possibly answer were asked anyway, spent the budget, and filled the
answer with whatever they had (journal DOIs, npm packages, map services).

A source's family was supposed to say this, but the families had grown into a
list of synonyms — `opportunities` next to `opportunity`, `opendata` next to
`dataset`, `serp`, `web`, `general`, `independent`, `metasearch` all meaning
"the open web". Routing on synonyms is why routing never worked.

So: one small vocabulary of capabilities, mapped onto what exists today, with
the source's own declared family as the fallback. Nothing is removed — every
source keeps working and can still be asked by name — but a search only asks the
sources that can answer *that kind* of question, and says how many it left.
"""
from __future__ import annotations

# The capabilities a search can need.
OPEN_WEB = "open-web"          # the general web: pages, articles, most questions
FILES = "files"                # file hosts: APKs, PDFs, software
OPPORTUNITIES = "opportunities"  # grants, tenders, funding, vacancies
DATASETS = "datasets"          # statistics, open data, tables
CODE = "code"                  # repositories, packages, issues
SCHOLAR = "scholar"            # papers, preprints, DOIs
REFERENCE = "reference"        # encyclopaedias, wikis, catalogues
NEWS = "news"                  # fresh, dated, this-hour things
LOCAL = "local"                # the searcher's own vault and crawl

ALL = (OPEN_WEB, FILES, OPPORTUNITIES, DATASETS, CODE, SCHOLAR, REFERENCE, NEWS, LOCAL)

# Families as they exist in the registry today, normalised. Synonyms on the left,
# capability on the right; the routing reads this, not the family name.
FAMILY_CAPS: dict[str, tuple[str, ...]] = {
    "web": (OPEN_WEB,),
    "general": (OPEN_WEB,),
    "serp": (OPEN_WEB,),
    "metasearch": (OPEN_WEB,),
    "independent": (OPEN_WEB,),
    "community": (OPEN_WEB,),
    "p2p": (OPEN_WEB,),
    "reference": (REFERENCE, OPEN_WEB),
    "archive": (OPEN_WEB, FILES),
    "document": (OPEN_WEB,),
    "filehost": (FILES,),
    "opportunities": (OPPORTUNITIES,),
    "opportunity": (OPPORTUNITIES,),
    "dataset": (DATASETS,),
    "datasets": (DATASETS,),
    "open data": (DATASETS,),
    "opendata": (DATASETS,),
    "code": (CODE,),
    "scholar": (SCHOLAR,),
    "open-science": (SCHOLAR,),
    "realtime": (NEWS, OPEN_WEB),
    "news": (NEWS,),
    "ai": (OPEN_WEB,),
    "local": (LOCAL,),
    "launcher": (LOCAL,),
    "crawl": (LOCAL, OPEN_WEB),
}

# Sources whose family says one thing and whose behaviour says another. Kept as
# small and as specific as possible: this is a correction list, not a taxonomy.
OVERRIDES: dict[str, tuple[str, ...]] = {
    "internetarchive": (OPEN_WEB, FILES),
    "archivefiles": (FILES,),
    "openlibrary": (REFERENCE, OPEN_WEB),
    "wikipedia": (REFERENCE, OPEN_WEB),
    "wikidata": (REFERENCE, DATASETS),
    "reddit": (OPEN_WEB, NEWS),
    "mastodon": (NEWS, OPEN_WEB),
    "stackexchange": (CODE, OPEN_WEB),
    "github": (CODE,),
    "github-issues": (CODE,),
    "github-commits": (CODE,),
    "npm": (CODE,),
    "npm-new": (CODE,),
    "pypi": (CODE,),
    "hop": (OPEN_WEB,),
    "vault": (LOCAL,),
    "vault_docs": (LOCAL,),
}


def normalise(family: str) -> str:
    """One spelling per family: plurals, hyphens and spacing are not meaning."""
    name = (family or "").strip().lower()
    for candidate in (name, name.rstrip("s"), name.replace("-", ""), name.replace("_", " ")):
        if candidate in FAMILY_CAPS:
            return candidate
    return name


def caps_of(provider) -> tuple[str, ...]:
    """The capabilities a source offers, without asking it anything."""
    found = OVERRIDES.get(getattr(provider, "id", ""))
    if found:
        return found
    family = normalise(getattr(provider, "family", ""))
    caps = FAMILY_CAPS.get(family)
    if caps:
        return caps
    # an unknown family is treated as the open web rather than as nothing:
    # a source that answers pages is more useful than a source that is skipped
    return (OPEN_WEB,)


def can(provider, capability: str) -> bool:
    return capability in caps_of(provider)
