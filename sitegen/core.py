"""Shared paths, content loading and small HTML helpers for the site generator."""
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DESIGN = ROOT / "design"
VENDOR = ROOT / "vendor" / "docs"


def load(name):
    return json.loads((CONTENT / name).read_text(encoding="utf-8"))


SITE = load("site.json")
URL = SITE["url"]
ORG = SITE["org"]
ORG_ID = URL + "#organization"
LICENSE_URL = "https://www.gnu.org/licenses/agpl-3.0.html"


def e(value):
    return escape(str(value), quote=True)


def gh(repo, path=""):
    return f"{ORG}/{repo}" + (f"/{path}" if path else "")


def absolute(path):
    return URL + path.lstrip("/")


def ld(data):
    """A JSON-LD data block; `</` is escaped so the JSON can never close the tag."""
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>")


@dataclass
class Page:
    """One generated HTML page. `path` is URL-relative ("" for home, "platform/" for a section)."""
    path: str
    title: str
    description: str
    body: str
    crumbs: list = field(default_factory=list)  # [(name, path)] after Home
    graph: list = field(default_factory=list)   # extra JSON-LD nodes
    lastmod: str = SITE["updated"]
    noindex: bool = False
    body_class: str = ""
    scripts: list = field(default_factory=list)
    styles: list = field(default_factory=list)
    og_type: str = "website"

    @property
    def url(self):
        return absolute(self.path)

    @property
    def file(self):
        return "404.html" if self.path == "404.html" else (self.path + "index.html")


ARROW = ('<svg class="icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
         'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
         '<path d="M5 12h14m-6-6 6 6-6 6"/></svg>')
EXTERNAL = ('<svg class="icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            '<path d="M7 17 17 7M8 7h9v9"/></svg>')
CHECK = ('<svg class="icon tick" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
         'stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
         '<path d="m5 12.5 4.5 4.5L19 7.5"/></svg>')

STATUS = {
    "shipped": ("Shipped", "pill-success"), "released": ("Released", "pill-success"),
    "planned": ("Coming soon", "pill-warn"), "in development": ("In development", "pill-info"),
    "early": ("Early access", "pill-info"),
    "core": ("Always on", "pill-accent"), "on": ("On by default", "pill-success"), "off": ("Optional", "pill-neutral"),
}


def pill(status):
    label, cls = STATUS.get(str(status).lower(), (str(status), "pill-neutral"))
    return f'<span class="pill {cls}">{e(label)}</span>'
