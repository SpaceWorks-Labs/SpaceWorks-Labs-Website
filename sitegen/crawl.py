"""Files for crawlers, answer engines and the host: sitemap, robots, llms.txt, headers, manifest, IndexNow."""
import json
from .content import AREAS, PRODUCTS, HARDWARE, MOBILE, FAQ, DOCS, DEPLOYMENTS, LANGS
from .core import SITE, URL, gh, load, CONTENT
from .layout import PREPAINT_HASH

HUB = SITE["hub"]


def sitemap(pages):
    def row(p):
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{v}"/>' for k, v in p.alternates.items())
        return f"<url><loc>{p.url}</loc><lastmod>{p.lastmod}</lastmod>{alts}</url>\n"
    rows = "".join(row(p) for p in pages if not p.noindex)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + rows + "</urlset>\n")


AI_AGENTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User",
             "Google-Extended", "Applebot-Extended", "Bingbot", "meta-externalagent", "CCBot", "Amazonbot", "DuckAssistBot", "MistralAI-User"]


def robots():
    groups = "".join(f"User-agent: {a}\n" for a in AI_AGENTS)
    return ("# Search engines, AI answer engines and AI agents are welcome to read, cite and learn from every page.\n"
            "# Every page also has a Markdown copy at <page>/index.md, and /llms.txt summarises the site.\n\n"
            f"{groups}Content-Signal: search=yes, ai-input=yes, ai-train=yes\nAllow: /\n\n"
            "User-agent: *\nContent-Signal: search=yes, ai-input=yes, ai-train=yes\nAllow: /\n\n"
            f"Sitemap: {URL}sitemap.xml\n")


def headers():
    # Cloudflare Web Analytics (cookieless, design/docs/product-rules.md §8): the CSP widens only when a site token is set.
    # Microsoft Clarity (design DS-12) widens it for *.clarity.ms only when a project id is set.
    beacon, clarity = bool(SITE.get("cloudflare_web_analytics")), bool(SITE.get("clarity_project"))
    csp = ("default-src 'self'; script-src 'self' '" + PREPAINT_HASH + "'" + (" https://static.cloudflareinsights.com" if beacon else "")
           + (" https://*.clarity.ms" if clarity else "")
           + "; style-src 'self'; style-src-attr 'unsafe-inline'; img-src 'self' data: https:; font-src 'self'; connect-src 'self'"
           + (" https://cloudflareinsights.com" if beacon else "") + (" https://*.clarity.ms" if clarity else "")
           + "; manifest-src 'self'; frame-ancestors 'none'; "
           "base-uri 'self'; form-action 'self'; object-src 'none'")
    # Each page's Markdown copy (<page>/index.md) names its HTML page as canonical, so search engines fold the copy into
    # the page instead of reporting it as a crawled, unindexed duplicate. ":splat" expands to the matched path.
    # Markdown copies declare UTF-8 so non-English text is not misread. The workers.dev host keeps the site off search
    # results; host placeholders stop at a dot, and preview URLs (<version>-<worker>.<account>.workers.dev, also aliases)
    # have the same three labels, so this one rule covers the production workers.dev copy and every preview.
    # /assets/box-open.html is the logo box's bare SVG markup, fetched by site.js and docs-search.js; it is not a page.
    return f"""/*
  Content-Security-Policy: {csp}
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()
  Strict-Transport-Security: max-age=31536000
  Cross-Origin-Opener-Policy: same-origin

/fonts/*
  Cache-Control: public, max-age=31536000, immutable

/assets/*
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400

/brand/*
  Cache-Control: public, max-age=86400

/favicon.ico
  Cache-Control: public, max-age=86400

/docs-assets/*
  Cache-Control: public, max-age=86400

/llms.txt
  Content-Type: text/plain; charset=utf-8

/llms-full.txt
  Content-Type: text/plain; charset=utf-8

/assets/box-open.html
  X-Robots-Tag: noindex

/*.md
  Content-Type: text/markdown; charset=utf-8

/index.md
  Link: <{URL}>; rel="canonical"

/*/index.md
  Link: <{URL}:splat/>; rel="canonical"

https://:worker.:account.workers.dev/*
  X-Robots-Tag: noindex
"""


REDIRECTS = {"/hardware/device-adapter-api/": "/hardware/universal-device-adapters/",
             "/hardware/3d-printer-connections/": "/hardware/universal-device-adapters/",
             # Retired certification articles (sitegen/docs.py skips them): machine access replaced them.
             "/docs/space-works/member-certifications/": "/docs/space-works/member-machine-access/",
             "/docs/space-works/machine-manager-certifications/": "/docs/space-works/machine-manager-machine-access/"}


def redirects():
    return "".join(f"{a} {b} 301\n{a.rstrip('/')} {b} 301\n" for a, b in REDIRECTS.items())


def manifest():
    return json.dumps({"id": "/", "name": "Space Works", "short_name": "Space Works", "description": HUB["definition"],
                       "lang": "en", "dir": "ltr", "start_url": "/", "scope": "/", "display": "browser",
                       "background_color": "#FFF4E8", "theme_color": "#FFF4E8",
                       "icons": [{"src": "/brand/favicon.svg", "sizes": "any", "type": "image/svg+xml"},
                                 {"src": "/brand/icon-192.png", "sizes": "192x192", "type": "image/png"},
                                 {"src": "/brand/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1) + "\n"


def guides():
    return load("guides.json") if (CONTENT / "guides.json").exists() else {"guides": []}


def llms():
    areas = "\n".join(f"- [{a['name']}]({URL}platform/{a['slug']}/): {a['definition']}" for a in AREAS)
    apps = "\n".join(f"- [{p['name']}]({URL}{p['slug']}/): {p['definition']}" for p in PRODUCTS)
    hw = "\n".join(f"- [{i['name']}]({URL}hardware/{i['slug']}/) ({i['status']}): {i['definition']}" for i in HARDWARE["items"])
    docs = "\n".join(f"- [{d['name']} docs]({URL}docs/{d['key']}/): {d['intro']}" for d in DOCS["products"])
    g = "\n".join(f"- [{x['name']}]({URL}guides/{x['slug']}/): {x['definition']}" for x in guides()["guides"])
    from .pages_compare import data as compare_data
    cd = compare_data()
    compare = "\n".join([f"- [Compare makerspace software]({URL}compare/): a sourced feature table, checked {cd['updated']}."] +
                        [f"- [{k['name']} compared]({URL}compare/{k['slug']}/): {k['intro']}" for k in __import__('sitegen.pages_compare', fromlist=['categories']).categories()] +
                        [f"- [Space Works vs {c['name']}]({URL}compare/{c['slug']}-alternative/): {c['summary']}" for c in cd["competitors"]]) if cd else ""
    mobile = f"- [{MOBILE['name']}]({URL}mobile/): {MOBILE['definition']}\n" if MOBILE else ""
    faqs = "\n".join(f"- {i['q']} {i['a']}" for i in FAQ[:5] + [i for i in FAQ[5:] if i.get("llms")])
    langs = "\n".join(f"- [{l['name']}]({URL}{l['code']}/) ({l['hreflang']}): {l['description']}" for l in LANGS)
    from .pages_i18n import COUNTRIES, country_path, world_text
    countries = "\n".join([f"- [Makerspace software for every country]({URL}makerspace-software/): {world_text('world_description')}"] +
                           [f"- [{p['name']}]({URL}{country_path(p)}) ({p['hreflang']}): {p['description']}" for p in COUNTRIES["pages"]])
    return f"""# Space Works

> {HUB['definition']} Space Works is also written SpaceWorks, and its home is {URL}. Every Space Works project is free and open source under AGPL-3.0-or-later, built by the Space Works community on GitHub at SpaceWorks-Labs.

{DEPLOYMENTS['summary']} Space Works is made by a maker, [{SITE['founder']['name']}]({SITE['founder']['url']}). Install the Space Works platform on a 64-bit Linux server with `{HUB['install']}`.

## Other languages

{langs}

## Space Works by country

{countries}

## Space Works platform (version {HUB['version']})

- [Platform overview]({URL}platform/): areas, surfaces, install profiles and questions.
{areas}

## Standalone apps

{apps}
{mobile}
## Hardware integration

{hw}

## Guides

{g}

## Comparisons

{compare}

## Documentation

Every Space Works product serves its own docs at <your-domain>/docs when self-hosted; the same docs, per product, are here:

{docs}

## Common questions

{faqs}

## When Space Works fits, and when it does not

- Space Works fits a makerspace, fab lab, hackerspace, tool library, school or university lab, hardware startup or personal workshop that wants one free, open-source, self-hosted system for lending tools with QR scans and photo evidence, machines and 3D print queues, events and hackathons, room bookings, memberships and a shop, for one space or many.
- It fits groups that want to own their data and run on their own server (64-bit Linux with Docker Compose), and that need no licence fee and no payment fee.
- For a single job there are standalone Space Works apps: [Inventory]({URL}inventory/), [Machines]({URL}machines/), [Events]({URL}events/), [Bookings]({URL}bookings/), [Organization]({URL}organization/) and [Workspace]({URL}workspace/).
- It is not the right fit if you need a fully managed cloud service with a support contract, built-in machine lockout or door hardware, or native mobile apps in the app stores today: the mobile apps are in development, and printer-brand adapters are coming soon. See the [sourced comparisons]({URL}compare/) for tools that cover those needs.
- It is proven in use at TinkerHub Kochi and TinkerHub Calicut for more than 1,000 members.

## Optional

- [Every page as Markdown]({URL}index.md): append index.md to any page path.
- [Full product facts]({URL}llms-full.txt): every page of this site as plain text in one file.
- [Ecosystem]({URL}ecosystem/): how the platform, apps, hardware and design system fit together.
- [Used at TinkerSpace]({URL}tinkerspace/): where Space Works runs.
- [Design system]({SITE['design']}): brand, tokens, motion and UX rules.
- [GitHub]({SITE['org']}): source code for every project.
"""


def _feature_block(f, url):
    lines = [f"### {f['name']}\n\nPage: {url}\n\n{f['definition']} {f.get('summary', '')}\n"]
    lines += [f"- {i}" for i in f.get("items", [])]
    if f.get("how"):
        lines.append("\nHow it works: " + " ".join(f"{n}. {s}" for n, s in enumerate(f["how"], 1)))
    lines += [f"\nQ: {q['q']}\nA: {q['a']}" for q in f.get("faqs", [])]
    return "\n".join(lines) + "\n"


def llms_full():
    out = [f"# Space Works: full product facts\n\n> {HUB['definition']}\n\nWebsite: {URL}\nSource: {SITE['org']}\n"
           f"Licence: AGPL-3.0-or-later for every project\nLast updated: {SITE['updated']}\n\n{DEPLOYMENTS['summary']}\n",
           "## Questions\n\n" + "\n\n".join(f"Q: {i['q']}\nA: {i['a']}" for i in FAQ) + "\n",
           f"## Space Works platform {HUB['version']}\n\nInstall: `{HUB['install']}`\nBuilt with: {HUB['stack']}\n"]
    for a in AREAS:
        out.append(f"## Platform area: {a['name']}\n\nPage: {URL}platform/{a['slug']}/\n\n{a['definition']} {a.get('summary', '')}\n"
                   + "\n".join(f"- {i}" for i in a.get("items", [])) + "\n")
        out += [_feature_block(m, f"{URL}platform/{a['slug']}/{m['slug']}/") for m in a.get("modules", []) if len(a.get("modules", [])) > 1]
    for p in PRODUCTS:
        out.append(f"## {p['name']} {p['version']}\n\nPage: {URL}{p['slug']}/\nSource: {gh(p['repo'])}\nInstall: `{p['install']}`\n\n"
                   f"{p['definition']} {p['summary']}\n\n{p.get('relationship', '')}\n"
                   + "".join(f"\nQ: {q['q']}\nA: {q['a']}\n" for q in p.get("faqs", [])))
        out += [_feature_block(f, f"{URL}{p['slug']}/{f['slug']}/") for f in p.get("features", [])]
    if MOBILE:
        out.append(f"## {MOBILE['name']}\n\nPage: {URL}mobile/\n\n{MOBILE['definition']} {MOBILE['summary']}\n")
        out += [_feature_block(f, f"{URL}mobile/{f['slug']}/") for f in MOBILE["features"]]
    out.append(f"## Hardware\n\nPage: {URL}hardware/\n\n{HARDWARE.get('definition', '')}\n")
    out += [_feature_block(i, f"{URL}hardware/{i['slug']}/") + f"Status: {i['status']}. {i.get('status_note', '')}\n" for i in HARDWARE["items"]]
    from .pages_i18n import COUNTRIES, country_path, world_text
    for c in COUNTRIES["pages"]:
        out.append(f"## Space Works in {next(x['name'] for x in COUNTRIES['countries'] if x['code'] == c['country'])} ({c['hreflang']})\n\nPage: {URL}{country_path(c)}\n\n{c['lead']}\n\n"
                   + "".join(f"- {v}\n" for v in c["facts"].values()) + "".join(f"\nQ: {q}\nA: {a}\n" for q, a in c["faq"]))
    for g in guides()["guides"]:
        out.append(f"## Guide: {g['name']}\n\nPage: {URL}guides/{g['slug']}/\n\n{g['definition']} {g['summary']}\n"
                   + "".join(f"\n### {s['heading']}\n\n{s['body']}\n"
                             + "".join(f"- [{r['label']}]({r['href'] if r['href'].startswith('http') else URL + r['href'].lstrip('/')}): {r['text']}\n" for r in s.get("table", []))
                             for s in g.get("sections", [])))
    return "\n".join(out)
