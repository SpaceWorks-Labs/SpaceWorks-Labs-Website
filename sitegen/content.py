"""Every content file, loaded once. Products, platform areas, hardware and mobile come from content/."""
from .core import CONTENT, load

APP_ORDER = ["inventory", "machines", "events", "bookings", "organization", "workspace"]
AREA_ORDER = ["inventory", "stocktake", "machines", "devices", "events", "bookings", "membership", "shop",
              "payments", "notifications", "reports", "operations"]


def _optional(name, default):
    return load(name) if (CONTENT / name).exists() else default


PRODUCTS = [load(f"products/{slug}.json") for slug in APP_ORDER if (CONTENT / f"products/{slug}.json").exists()]
VERSIONS = _optional("versions.json", {})
for _p in PRODUCTS:  # the latest GitHub release wins (scripts/sync_versions.py)
    if VERSIONS.get(_p["slug"]):
        _p["version"], _p["released"] = VERSIONS[_p["slug"]]["version"], VERSIONS[_p["slug"]]["released"]
_areas = [a for part in sorted((CONTENT / "platform").glob("part*.json")) for a in load(f"platform/{part.name}")["areas"]]
AREAS = sorted(_areas, key=lambda a: AREA_ORDER.index(a["slug"]) if a["slug"] in AREA_ORDER else 99)
HARDWARE = _optional("hardware.json", {"items": []})
MOBILE = _optional("mobile.json", None)
FAQ = load("faq.json")
LANGS = load("i18n.json")["languages"]
DOCS = load("docs.json")
DOCS_LOCK = load("docs.lock.json")
DEPLOYMENTS = load("deployments.json")
GITHUB = _optional("github.json", {})  # stars and forks (scripts/sync_github.py)


def area_modules(area):
    """Module pages of an area; a single-module area is the area page itself, so it gets no sub-pages."""
    mods = area.get("modules", [])
    return [] if len(mods) <= 1 else mods
