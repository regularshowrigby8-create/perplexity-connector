"""Where the answer should be from, when the question implies somewhere.

The suite kept catching the same failure: a South African asking "load shedding
schedule today" was answered by a Pakistani electricity company, and "population
by province south africa" by a page about another country's provinces. The words
matched; the place did not. Mainstream engines get this right because they know
where the searcher is, and because they treat a named country as a condition on
the answer rather than as one more word.

Two small things fix that here, and both are visible:

* the searcher's region, taken from the page's own `navigator.language` (the
  region subtag of `en-ZA` is ZA) and passed with the search — no IP lookup, no
  geo service, nothing stored;
* the named place in the question, from the understander.

A result that mentions that place is lifted a little. A result that names a
*different* country and not this one is moved down — kept, counted, never
deleted. Nothing here decides relevance; it only decides whose answer it is.
"""
from __future__ import annotations

# Country code -> the names a page would use, and its internet country code.
COUNTRIES: dict[str, tuple[str, tuple[str, ...]]] = {
    "ZA": ("South Africa", ("south africa", "rsa")),
    "NG": ("Nigeria", ("nigeria",)),
    "KE": ("Kenya", ("kenya",)),
    "GH": ("Ghana", ("ghana",)),
    "EG": ("Egypt", ("egypt",)),
    "TZ": ("Tanzania", ("tanzania",)),
    "UG": ("Uganda", ("uganda",)),
    "ZW": ("Zimbabwe", ("zimbabwe",)),
    "ZM": ("Zambia", ("zambia",)),
    "BW": ("Botswana", ("botswana",)),
    "NA": ("Namibia", ("namibia",)),
    "MZ": ("Mozambique", ("mozambique",)),
    "GB": ("United Kingdom", ("united kingdom", "england", "scotland", "wales", " uk ")),
    "IE": ("Ireland", ("ireland",)),
    "US": ("United States", ("united states", "usa", "u.s.", "america")),
    "CA": ("Canada", ("canada",)),
    "AU": ("Australia", ("australia",)),
    "NZ": ("New Zealand", ("new zealand",)),
    "IN": ("India", ("india",)),
    "PK": ("Pakistan", ("pakistan",)),
    "BD": ("Bangladesh", ("bangladesh",)),
    "LK": ("Sri Lanka", ("sri lanka",)),
    "CN": ("China", ("china",)),
    "JP": ("Japan", ("japan",)),
    "KR": ("South Korea", ("south korea", "korea")),
    "SG": ("Singapore", ("singapore",)),
    "MY": ("Malaysia", ("malaysia",)),
    "ID": ("Indonesia", ("indonesia",)),
    "PH": ("Philippines", ("philippines",)),
    "TH": ("Thailand", ("thailand",)),
    "VN": ("Vietnam", ("vietnam",)),
    "AE": ("United Arab Emirates", ("united arab emirates", "uae", "dubai")),
    "SA": ("Saudi Arabia", ("saudi arabia",)),
    "TR": ("Turkey", ("turkey", "türkiye")),
    "IL": ("Israel", ("israel",)),
    "DE": ("Germany", ("germany", "deutschland")),
    "FR": ("France", ("france",)),
    "ES": ("Spain", ("spain",)),
    "IT": ("Italy", ("italy",)),
    "NL": ("Netherlands", ("netherlands", "holland")),
    "BE": ("Belgium", ("belgium",)),
    "SE": ("Sweden", ("sweden",)),
    "NO": ("Norway", ("norway",)),
    "DK": ("Denmark", ("denmark",)),
    "FI": ("Finland", ("finland",)),
    "PL": ("Poland", ("poland",)),
    "PT": ("Portugal", ("portugal",)),
    "GR": ("Greece", ("greece",)),
    "CH": ("Switzerland", ("switzerland",)),
    "AT": ("Austria", ("austria",)),
    "RU": ("Russia", ("russia",)),
    "UA": ("Ukraine", ("ukraine",)),
    "BR": ("Brazil", ("brazil",)),
    "AR": ("Argentina", ("argentina",)),
    "MX": ("Mexico", ("mexico",)),
    "CL": ("Chile", ("chile",)),
    "CO": ("Colombia", ("colombia",)),
    "PE": ("Peru", ("peru",)),
}

# Places people name that are not countries but still decide whose answer it is
SUBREGIONS = {
    "scotland": "GB", "england": "GB", "wales": "GB", "northern ireland": "GB",
    "texas": "US", "california": "US", "new york": "US", "florida": "US",
    "ontario": "CA", "quebec": "CA", "queensland": "AU", "victoria": "AU",
    "gauteng": "ZA", "kwazulu-natal": "ZA", "western cape": "ZA", "limpopo": "ZA",
    "free state": "ZA", "mpumalanga": "ZA", "north west": "ZA", "eastern cape": "ZA",
    "northern cape": "ZA", "johannesburg": "ZA", "pretoria": "ZA", "cape town": "ZA",
    "durban": "ZA", "bloemfontein": "ZA", "port elizabeth": "ZA", "soweto": "ZA",
}


def from_language(tag: str | None) -> str:
    """`en-ZA` -> ZA. Anything unexpected means no hint, not a guess."""
    if not tag:
        return ""
    parts = str(tag).replace("_", "-").split("-")
    for part in parts[1:]:
        if len(part) == 2 and part.isalpha():
            return part.upper()
    return ""


def from_timezone(zone: str | None) -> str:
    """A coarse fallback: the city in the timezone name, when it is a known place."""
    if not zone:
        return ""
    city = str(zone).split("/")[-1].replace("_", " ").lower()
    return SUBREGIONS.get(city, "")


def expected(place: str | None, region: str | None) -> tuple[str, str]:
    """Which place the answer should be about: (code, name).

    A place named in the question wins: if somebody typed "kenya", they want
    Kenya whatever country they are searching from.
    """
    if place:
        lowered = str(place).strip().lower()
        if lowered in SUBREGIONS:
            code = SUBREGIONS[lowered]
            return code, COUNTRIES[code][0]
        for code, (name, aliases) in COUNTRIES.items():
            if lowered == name.lower() or lowered in aliases:
                return code, name
        return "", str(place).title()
    code = (region or "").upper()
    if code in COUNTRIES:
        return code, COUNTRIES[code][0]
    return "", ""


def affinity(text: str, place_name: str, place_code: str) -> tuple[int, str]:
    """How this result sits with the expected place: points and a reason."""
    if not place_name:
        return 0, ""
    lowered = f" {text.lower()} "
    wanted_names = COUNTRIES.get(place_code, ("", ()))[1] if place_code else ()
    if place_name.lower() in lowered or any(name in lowered for name in wanted_names):
        return 9, f"it is about {place_name}"
    others = [(name, aliases) for code, (name, aliases) in COUNTRIES.items()
              if code != place_code]
    for name, aliases in others:
        if name.lower() in lowered:
            return -9, f"it is about {name}, not {place_name}"
    for alias in ("pakistan", "ngeria"):
        if alias in lowered and alias not in place_name.lower():
            return -9, f"it is about {alias.title()}, not {place_name}"
    return 0, ""


def tld_bonus(url: str, place_code: str) -> int:
    if not place_code:
        return 0
    host = ""
    try:
        host = url.split("//", 1)[-1].split("/", 1)[0].lower()
    except Exception:
        return 0
    if host.endswith("." + place_code.lower()):
        return 5
    return 0
