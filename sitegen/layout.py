"""The page shell every page shares: head, header, footer and the pre-paint theme script."""
import base64
import hashlib
from .brand import lockup
from .content import AREAS, PRODUCTS, MOBILE, HARDWARE, DOCS
from .core import SITE, URL, e, gh, ld, Page, ORG_ID
from .icons import icon

# Paints html.dark before first paint (design/docs/theming.md); same storage key as motion/theme-reveal.
PREPAINT = ("(function(){try{if(localStorage.getItem('makerspace.theme')==='dark'){document.documentElement.classList.add('dark');"
            "var m=document.querySelector('meta[name=\"theme-color\"]');if(m)m.content='#000000';}}catch(_){}})();")
PREPAINT_HASH = "sha256-" + base64.b64encode(hashlib.sha256(PREPAINT.encode()).digest()).decode()
VERSION = SITE["hub"]["version"]
ASSET_VERSION = {}


def asset(url):
    """A content hash on our own CSS and JS, so a new deploy is never served with an old cached file."""
    return f"{url}?v={ASSET_VERSION[url]}" if url in ASSET_VERSION else url


def head(page: Page):
    v = SITE.get("verification", {})
    verify = "".join(f'<meta name="{n}" content="{e(v[k])}">' for k, n in
                     (("google", "google-site-verification"), ("bing", "msvalidate.01")) if v.get(k))
    robots = "noindex, follow" if page.noindex else "index, follow, max-image-preview:large, max-snippet:-1"
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(page.title)}</title>
<meta name="description" content="{e(page.description)}">
<link rel="canonical" href="{page.url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#FFF4E8">
<meta name="color-scheme" content="light dark">
<meta name="view-transition" content="same-origin">
<script>{PREPAINT}</script>
<link rel="icon" href="/brand/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/brand/icon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/brand/icon-180.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/fonts/Outfit-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/Gilroy-ExtraBold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{asset("/assets/site.css")}">{"".join(f'<link rel="stylesheet" href="{asset(x)}">' for x in page.styles)}
<link rel="alternate" type="text/plain" title="Space Works for AI answer engines" href="{URL}llms.txt">
{"" if page.noindex else f'<link rel="alternate" type="text/markdown" title="This page as Markdown" href="/{page.path}index.md">'}
<meta property="og:site_name" content="Space Works">
<meta property="og:locale" content="en_GB">
<meta property="og:type" content="{page.og_type}">
<meta property="og:title" content="{e(page.title)}">
<meta property="og:description" content="{e(page.description)}">
<meta property="og:url" content="{page.url}">
<meta property="og:image" content="{URL}brand/og-1200x630.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The Space Works open-box logo on warm cream">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(page.title)}">
<meta name="twitter:description" content="{e(page.description)}">
<meta name="twitter:image" content="{URL}brand/og-1200x630.png">{verify}'''


def nav_links():
    return [("Platform", "/platform/"), ("Apps", "/apps/"), ("Hardware", "/hardware/"),
            ("Compare", "/compare/"), ("Guides", "/guides/"), ("Docs", "/docs/")]


def theme_toggle():
    """Light and dark only, light by default (theme-reveal grows the new theme from this button)."""
    return (f'<button type="button" class="theme-toggle" data-theme-toggle aria-label="Switch to dark theme">'
            f'{icon("moon", 20, "icon only-lt")}{icon("sun", 20, "icon only-dk")}</button>')


def header(current):
    links = "".join(f'<a href="{h}"{" aria-current=page" if current.startswith(h.strip("/")) and h != "/" and current else ""}>{t}</a>'
                    for t, h in nav_links())
    links += f'<a href="{gh(SITE["hub"]["repo"])}" class="ext">GitHub{icon("arrow-up-right", 16)}</a>'
    return f'''<header class="top" data-header>
  <div class="wrap bar">
    <a class="brand" href="/" aria-label="Space Works home">{lockup()}</a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <div class="bar-actions">{theme_toggle()}<a class="btn btn-primary btn-sm" href="/#install">Get started</a>
      <details class="mobile-menu"><summary aria-label="Menu">{icon("menu")}<span class="sr-only">Menu</span></summary>
        <nav class="mobile-nav" aria-label="Mobile">{links}<a href="/#install">Get started</a></nav></details>
    </div>
  </div>
</header>'''


def footer():
    def column(title, rows):
        return (f'<nav class="foot-col" aria-label="{e(title)}"><p class="foot-title">{e(title)}</p>'
                + "".join(f'<a href="{h}">{e(t)}</a>' for t, h in rows) + "</nav>")
    platform = [("The platform", "/platform/"), ("Every module", "/platform/modules/")] + [(a["name"], f'/platform/{a["slug"]}/') for a in AREAS]
    apps = [("All apps", "/apps/")] + [(p["short"], f'/{p["slug"]}/') for p in PRODUCTS]
    if MOBILE:
        apps.append(("Mobile apps", "/mobile/"))
    more = [("Hardware", "/hardware/")] + [(i["name"], f'/hardware/{i["slug"]}/') for i in HARDWARE["items"][:6]]
    more += [("Ecosystem", "/ecosystem/"), ("Compare", "/compare/"), ("Guides", "/guides/"), ("Design system", "/design-system/"), ("Used at TinkerSpace", "/tinkerspace/"), ("About Space Works", "/about/")]
    docs = [("All docs", "/docs/")] + [(d["name"].replace("Space Works for ", "").replace("Space Works ", "") if d["key"] != "space-works" else "Platform", f'/docs/{d["key"]}/') for d in DOCS["products"]]
    project = [("GitHub", SITE["org"]), ("Releases", gh(SITE["hub"]["repo"], "releases")),
               ("Changelog", gh(SITE["hub"]["repo"], "blob/main/CHANGELOG.md")),
               ("Design system", SITE["design"]), ("Licence (AGPL-3.0)", "https://www.gnu.org/licenses/agpl-3.0.html"),
               ("Founder: shaans.works", SITE["founder"]["url"]), ("TinkerHub", SITE["tinkerhub"]["url"]),
               ("For AI tools: llms.txt", "/llms.txt")]
    return f'''<footer class="foot">
  <div class="wrap closing" data-reveal>
    <div><p class="accent-phrase">Let’s get making.</p><h2 class="closing-title">Your space, in working order.</h2></div>
    <div class="actions"><a class="btn btn-primary" href="/#install">Set up your space{icon("arrow-right")}</a>
      <a class="btn btn-neutral" href="/docs/">Read the docs</a></div>
  </div>
  <div class="wrap foot-grid">
    <div class="foot-brand"><a class="brand" href="/" aria-label="Space Works home">{lockup()}</a>
      <p class="foot-tagline">Run the space. Not the spreadsheets.</p>
      <p>Free, open-source software for makerspaces, fab labs, tool libraries and the communities around them.
        Made at <a href="{SITE["tinkerhub"]["tinkerspace"]}">TinkerSpace Kochi</a> by <a href="{SITE["tinkerhub"]["url"]}">TinkerHub</a>’s
        maker community, and founded by <a href="{SITE["founder"]["url"]}" rel="author">Shaan Shoukath</a>.</p>
      <p class="foot-meta">Space Works {e(VERSION)} · AGPL-3.0-or-later</p></div>
    {column("Platform", platform)}{column("Apps", apps)}{column("Explore", more)}{column("Docs", docs)}{column("Project", project)}
  </div>
</footer>'''


def breadcrumbs(page: Page):
    if not page.crumbs:
        return ""
    trail = [("Home", "")] + page.crumbs
    items = "".join(
        f'<li><a href="/{p}">{e(n)}</a></li>' if i < len(trail) - 1 else f'<li><span aria-current="page">{e(n)}</span></li>'
        for i, (n, p) in enumerate(trail))
    return f'<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>{items}</ol></nav>'


def crumb_ld(page: Page):
    trail = [("Space Works", "")] + page.crumbs
    return {"@type": "BreadcrumbList", "@id": page.url + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": URL + p} for i, (n, p) in enumerate(trail, 1)]}


def render(page: Page):
    from .schema import base_graph
    graph = base_graph(page) + ([crumb_ld(page)] if page.crumbs else []) + page.graph
    scripts = "".join(f'<script src="{asset(s)}" defer></script>' for s in
                      ["/assets/scroll-reveal.js", "/assets/theme-reveal.js", *page.scripts, "/assets/site.js"])
    return f'''<!doctype html>
<html lang="en-GB" data-sw-vt="route" data-sw-nav="forward">
<head>
{head(page)}
{ld({"@context": "https://schema.org", "@graph": graph})}
</head>
<body class="{e(page.body_class)}">
<a class="skip-link" href="#main">Skip to content</a>
{header(page.path)}
<main id="main" tabindex="-1" data-sw-main>
{breadcrumbs(page)}
{page.body}
</main>
{footer()}
<div class="page-loader" data-page-loader role="status" aria-live="polite" hidden><div class="sw-box loop" aria-hidden="true"></div><span>Loading</span></div>
{scripts}
</body>
</html>
'''
