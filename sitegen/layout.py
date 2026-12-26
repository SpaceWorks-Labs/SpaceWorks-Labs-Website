"""The page shell every page shares: head, header, footer and the pre-paint theme script."""
import base64
import hashlib
from .brand import lockup, box_markup
from .content import AREAS, PRODUCTS, MOBILE, HARDWARE, DOCS, LANGS, GITHUB
from .core import SITE, URL, e, gh, ld, Page, ORG_ID
from .icons import icon

# Paints html.dark before first paint (design/docs/theming.md); same storage key as motion/theme-reveal.
PREPAINT = ("(function(){var d=document.documentElement;try{if(localStorage.getItem('makerspace.theme')==='dark'){d.classList.add('dark');"
            "var m=document.querySelector('meta[name=\"theme-color\"]');if(m)m.content='#000000';}}catch(_){}"
            "try{if(d.hasAttribute('data-cold-splash')&&!sessionStorage.getItem('sw.splash')){d.classList.add('sw-splash');"
            "sessionStorage.setItem('sw.splash','1');}}catch(_){}})();")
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
    clarity_meta = f'\n<meta name="sw-clarity" content="{e(SITE["clarity_project"])}">' if SITE.get("clarity_project") else ""
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(page.title)}</title>
<meta name="description" content="{e(page.description)}">
<link rel="canonical" href="{page.url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#FFF4E8">
<meta name="color-scheme" content="light dark">{clarity_meta}
<meta name="view-transition" content="same-origin">
<script>{PREPAINT}</script>
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 192x192">
<link rel="icon" href="/brand/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/brand/icon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/brand/icon-180.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/fonts/Outfit-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/Gilroy-ExtraBold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{asset("/assets/site.css")}">{"".join(f'<link rel="stylesheet" href="{asset(x)}">' for x in page.styles)}
<link rel="alternate" type="text/plain" title="Space Works for AI answer engines" href="{URL}llms.txt">
{"" if page.noindex else hreflang(page) + f'<link rel="alternate" type="text/markdown" title="This page as Markdown" href="/{page.path}index.md">'}
<meta property="og:site_name" content="Space Works">
<meta property="og:locale" content="{page.locale}">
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


def hreflang(page: Page):
    """Reciprocal language alternates (developers.google.com/search/docs/specialty/international/localized-versions):
    every version lists every version and itself, and x-default is the English page."""
    alts = page.alternates or {"en": page.url, "x-default": page.url}
    return "".join(f'<link rel="alternate" hreflang="{k}" href="{v}">' for k, v in alts.items())


def nav_links(ui=None):
    labels = (ui or {}).get("nav") or ["Platform", "Apps", "Hardware", "Compare", "Guides", "Docs"]
    return list(zip(labels, ["/platform/", "/apps/", "/hardware/", "/compare/", "/guides/", "/docs/"]))


def lang_nav(page: Page):
    """Every language's landing page, each named in its own language; never an automatic redirect."""
    rows = [("en", "English", "/")] + [(l["hreflang"], l["name"], f'/{l["code"]}/') for l in LANGS]
    links = "".join(f'<a href="{h}" hreflang="{c}" lang="{c}"{" aria-current=true" if c == page.lang else ""}>{e(n)}</a>' for c, n, h in rows)
    label = page.ui.get("lang", "Language")
    return f'<nav class="foot-langs wrap" aria-label="{e(label)}"><span class="foot-title">{e(label)}</span>{links}</nav>'


def theme_toggle():
    """Light and dark only, light by default (theme-reveal grows the new theme from this button)."""
    return (f'<button type="button" class="theme-toggle" data-theme-toggle aria-label="Switch to dark theme">'
            f'{icon("moon", 20, "icon only-lt")}{icon("sun", 20, "icon only-dk")}</button>')


def gh_count_text():
    """'16 stars and 2 forks', from content/github.json (scripts/sync_github.py); empty without counts."""
    if not GITHUB.get("stars"):
        return ""
    n = lambda k, one: f'{GITHUB[k]:,} {one}{"" if GITHUB[k] == 1 else "s"}'
    return f'{n("stars", "star")} and {n("forks", "fork")}'


def gh_counts():
    return f' · <a href="{gh(SITE["hub"]["repo"])}">{gh_count_text()} on GitHub</a>' if gh_count_text() else ""


def header(current, ui=None):
    ui = ui or {}
    links = "".join(f'<a href="{h}"{" aria-current=page" if current.startswith(h.strip("/")) and h != "/" and current else ""}>{e(t)}</a>'
                    for t, h in nav_links(ui))
    repo = gh(SITE["hub"]["repo"])
    gh_link = f'<a href="{repo}" class="ext">GitHub{icon("arrow-up-right", 16)}</a>'
    chip = (f'<a class="gh-chip" href="{repo}" aria-label="Space Works on GitHub: {gh_count_text()}"><span>GitHub</span>'
            f'<span class="gh-n">★ {GITHUB["stars"]:,}</span><span class="gh-n">{GITHUB["forks"]:,} {"fork" if GITHUB["forks"] == 1 else "forks"}</span></a>'
            if gh_count_text() else "")
    home, start, menu = ui.get("root", "/"), ui.get("start", "Get started"), ui.get("menu", "Menu")
    return f'''<header class="top" data-header>
  <div class="wrap bar">
    <a class="brand" href="{home}" data-sw-logo-target aria-label="{e(ui.get("home", "Space Works home"))}">{lockup()}</a>
    <nav class="nav" aria-label="Main">{links}{"" if chip else gh_link}</nav>
    <div class="bar-actions">{chip}{theme_toggle()}<a class="btn btn-primary btn-sm" href="{home}#install">{e(start)}</a>
      <details class="mobile-menu"><summary aria-label="{e(menu)}">{icon("menu")}<span class="sr-only">{e(menu)}</span></summary>
        <nav class="mobile-nav" aria-label="Mobile">{links}{gh_link}<a href="{home}#install">{e(start)}</a></nav></details>
    </div>
  </div>
</header>'''


def local_footer(page: Page):
    """The footer of a localised page: the same closing band and brand block, all in the page's language."""
    t = page.ui
    return f'''<footer class="foot">
  <div class="wrap closing" data-reveal>
    <div><p class="accent-phrase">{e(t["closing_phrase"])}</p><h2 class="closing-title">{e(t["closing_title"])}</h2></div>
    <div class="actions"><a class="btn btn-primary" href="{t["root"]}#install">{e(t["cta"])}{icon("arrow-right")}</a>
      <a class="btn btn-neutral" href="/docs/" hreflang="en">{e(t["cta2"])}</a></div>
  </div>
  <div class="wrap foot-grid">
    <div class="foot-brand"><a class="brand" href="{t["root"]}" aria-label="{e(t["home"])}">{lockup()}</a>
      <p class="foot-tagline">{e(t["foot_tagline"])}</p>
      <p>{e(t["foot_about"])} {e(t["made_by"])} <a href="{SITE["founder"]["url"]}" rel="author">{SITE["founder"]["name"]}</a>.</p>
      <p class="foot-meta">Space Works {e(VERSION)} · AGPL-3.0-or-later · <a href="{gh(SITE["hub"]["repo"])}">GitHub</a></p></div>
  </div>
  {lang_nav(page)}
</footer>'''


def footer(page: Page):
    if page.ui:
        return local_footer(page)

    def column(title, rows):
        return (f'<nav class="foot-col" aria-label="{e(title)}"><p class="foot-title">{e(title)}</p>'
                + "".join(f'<a href="{h}">{e(t)}</a>' for t, h in rows) + "</nav>")
    platform = [("The platform", "/platform/"), ("Every module", "/platform/modules/")] + [(a["name"], f'/platform/{a["slug"]}/') for a in AREAS]
    apps = [("All apps", "/apps/")] + [(p["short"], f'/{p["slug"]}/') for p in PRODUCTS]
    if MOBILE:
        apps.append(("Mobile apps", "/mobile/"))
    more = [("Hardware", "/hardware/")] + [(i["name"], f'/hardware/{i["slug"]}/') for i in HARDWARE["items"][:6]]
    more += [("Ecosystem", "/ecosystem/"), ("Compare", "/compare/"), ("Guides", "/guides/"), ("Design system", "/design-system/"), ("Makerspace software worldwide", "/makerspace-software/"), ("Where it runs", "/tinkerspace/"), ("About Space Works", "/about/")]
    docs = [("All docs", "/docs/")] + [(d["name"].replace("Space Works for ", "").replace("Space Works ", "") if d["key"] != "space-works" else "Platform", f'/docs/{d["key"]}/') for d in DOCS["products"]]
    project = [("GitHub", SITE["org"]), ("Releases", gh(SITE["hub"]["repo"], "releases")),
               ("Changelog", gh(SITE["hub"]["repo"], "blob/main/CHANGELOG.md")),
               ("Design system", SITE["design"]), ("Licence (AGPL-3.0)", "https://www.gnu.org/licenses/agpl-3.0.html"),
               ("Made by " + SITE["founder"]["name"], SITE["founder"]["url"]), ("TinkerHub", SITE["tinkerhub"]["url"]),
               ("For AI tools: llms.txt", "/llms.txt")]
    # The landing page ends with its own closing scene (pages_landing.closing), so its footer starts at the links.
    closing = "" if page.path == "" else f'''
  <div class="wrap closing" data-reveal>
    <div><p class="accent-phrase">Let’s get making.</p><h2 class="closing-title">Your space, in working order.</h2></div>
    <div class="actions"><a class="btn btn-primary" href="/#install">Set up your space{icon("arrow-right")}</a>
      <a class="btn btn-neutral" href="/docs/">Read the docs</a></div>
  </div>'''
    return f'''<footer class="foot">{closing}
  <div class="wrap foot-grid">
    <div class="foot-brand"><a class="brand" href="/" aria-label="Space Works home">{lockup()}</a>
      <p class="foot-tagline">Run the space. Not the spreadsheets.</p>
      <p>Free, open-source software for makerspaces, fab labs, tool libraries and the communities around them.
        Made by a maker, <a href="{SITE["founder"]["url"]}" rel="author">{SITE["founder"]["name"]}</a>.</p>
      <p class="foot-meta">Space Works {e(VERSION)} · AGPL-3.0-or-later{gh_counts()}</p></div>
    {column("Platform", platform)}{column("Apps", apps)}{column("Explore", more)}{column("Docs", docs)}{column("Project", project)}
  </div>
  {lang_nav(page)}
</footer>'''


def breadcrumbs(page: Page):
    if not page.crumbs:
        return ""
    trail = [(page.ui.get("crumb", "Home"), page.ui.get("root", "/").lstrip("/"))] + page.crumbs
    items = "".join(
        f'<li><a href="/{p}">{e(n)}</a></li>' if i < len(trail) - 1 else f'<li><span aria-current="page">{e(n)}</span></li>'
        for i, (n, p) in enumerate(trail))
    return f'<nav class="crumbs wrap" aria-label="{e(page.ui.get("crumbs", "Breadcrumb"))}"><ol>{items}</ol></nav>'


def crumb_ld(page: Page):
    trail = [("Space Works", page.ui.get("root", "/").lstrip("/"))] + page.crumbs
    return {"@type": "BreadcrumbList", "@id": page.url + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": URL + p} for i, (n, p) in enumerate(trail, 1)]}


def splash(page: Page):
    """The cold-start splash (design/docs/motion.md): the box opens, flies into the header logo, then fades. Hidden
    unless the pre-paint script marks the first view of a session with html.sw-splash; site.js hands it over."""
    return (f'<div class="cold-splash" data-splash-screen aria-hidden="true"><div class="sw-box once">{box_markup()}</div></div>\n'
            if page.splash else "")


def render(page: Page):
    from .schema import base_graph
    graph = base_graph(page) + ([crumb_ld(page)] if page.crumbs else []) + page.graph
    scripts = "".join(f'<script src="{asset(s)}" defer></script>' for s in
                      ["/assets/scroll-reveal.js", "/assets/theme-reveal.js", *page.scripts, "/assets/site.js"])
    if SITE.get("cloudflare_web_analytics"):  # cookieless page views, visits and Core Web Vitals (product-rules §8)
        scripts += ('<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
                    f'data-cf-beacon=\'{{"token": "{e(SITE["cloudflare_web_analytics"])}"}}\'></script>')
    return f'''<!doctype html>
<html lang="{page.lang}" data-sw-vt="route" data-sw-nav="forward"{" data-cold-splash" if page.splash else ""}>
<head>
{head(page)}
{ld({"@context": "https://schema.org", "@graph": graph})}
</head>
<body class="{e(page.body_class)}">
{splash(page)}<a class="skip-link" href="#main">{e(page.ui.get("skip", "Skip to content"))}</a>
{header(page.path, page.ui)}
<main id="main" tabindex="-1" data-sw-main>
{breadcrumbs(page)}
{page.body}
</main>
{footer(page)}
<div class="page-loader" data-page-loader role="status" aria-live="polite" hidden><div class="sw-box loop" aria-hidden="true"></div><span>{e(page.ui.get("loading", "Loading"))}</span></div>
{scripts}
</body>
</html>
'''
