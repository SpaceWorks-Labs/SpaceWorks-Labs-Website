"""Standalone apps: the index, one page per app, one page per app feature, and the mobile apps."""
from . import blocks as b, schema
from .docs import related
from .content import PRODUCTS, MOBILE
from .core import e, gh, pill, Page, URL
from .icons import icon

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def date(iso):
    if not iso:
        return ""
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def app_node(p):
    feats = [f["name"] for f in p.get("features", [])] + [i for f in p.get("features", []) for i in f.get("items", [])[:1]]
    return schema.software(f"{URL}{p['slug']}/#software", p["name"], p["definition"], f"{URL}{p['slug']}/",
                           category=p["category"], version=p.get("version"), released=p.get("released"),
                           repo=p["repo"], features=feats, keywords=p.get("keywords", []))


def siblings(p):
    return [{"slug": f["slug"], "name": f["name"], "definition": f["definition"], "href": f"/{p['slug']}/{f['slug']}/"}
            for f in p.get("features", [])]


def install_section(name, repo, cmd, render=None, requirements=""):
    alt = f'<p class="install-alt">Prefer the cloud? {b.btn("Deploy to Render", render, "neutral", external=True)}</p>' if render else ""
    req = f'<p class="note">{e(requirements)}</p>' if requirements else ""
    inner = (f'<div class="install-grid"><div><p class="para">Free and open source under AGPL-3.0-or-later. '
             f'Your data stays in your own database. The installer asks every question first and changes nothing until you confirm.</p>'
             f'{req}<p><a class="text-link" href="{gh(repo, "blob/main/install.sh")}">Read install.sh first{icon("arrow-up-right", 16)}</a></p></div>'
             f'<div>{b.terminal(cmd)}{alt}</div></div>')
    return b.section("install", f"Install {name}", inner, eyebrow="Yours to run")


def product_page(p):
    path = f"{p['slug']}/"
    status = f'{pill(p["status"])}<span class="pill pill-neutral">Latest release {e(p["version"])}</span>'
    actions = (b.btn(f"Install {p['short']}", "#install") + b.btn("View on GitHub", gh(p["repo"]), "neutral", external=True)
               + b.btn("Docs", f"/docs/{p['slug']}/", "ghost", arrow=False))
    side = ('<p class="small-title">At a glance</p><dl class="mini">'
            f'<div><dt>Status</dt><dd>{pill(p["status"])}</dd></div><div><dt>Latest</dt><dd>{e(p["version"])}, {e(date(p.get("released")))}</dd></div>'
            f'<div><dt>Features</dt><dd>{len(p.get("features", []))} pages</dd></div><div><dt>Licence</dt><dd>AGPL-3.0-or-later</dd></div></dl>'
            f'<ul class="glance-links"><li><a href="{gh(p["repo"])}">Source on GitHub</a></li><li><a href="/docs/{p["slug"]}/">{e(p["short"])} docs</a></li>'
            f'<li><a href="{gh(p["repo"], "releases")}">Releases</a></li></ul>')
    body = [b.hero(p["h1"], p["definition"], eyebrow=p["category"], para=p["summary"], actions=actions, side=side)]
    rows = [("Status", e(p["status"])), ("Latest release", f'{e(p["version"])}, {e(date(p.get("released")))}'),
            ("For", e(", ".join(p.get("audience", [])))), ("Built with", e(p.get("stack", ""))),
            ("Licence", "AGPL-3.0-or-later"), ("Runs on", e(p.get("requirements", ""))),
            ("Source code", f'<a href="{gh(p["repo"])}">{e(p["repo"])}</a>')]
    body.append(f'<section class="section section-tight" aria-label="At a glance"><div class="wrap">{b.facts(rows)}</div></section>')
    body.append(b.section("features", f"{p['short']}, feature by feature",
                          b.cards([{"href": s["href"], "title": s["name"], "text": s["definition"]} for s in siblings(p)]),
                          eyebrow="Features", intro=f"Every part of {p['name']} has its own page with what it does, how it works and common questions."))
    if p.get("roles"):
        body.append(b.section("roles", "Roles and permissions", b.roles(p["roles"]), eyebrow="Who does what", alt=True))
    if p.get("public_urls"):
        trs = "".join(f"<tr><th scope=row><code>{e(u['path'])}</code></th><td>{e(u['what'])}</td></tr>" for u in p["public_urls"])
        body.append(b.section("pages", "Public pages", f'<div class="table-wrap"><table class="table"><thead><tr><th scope="col">Address</th><th scope="col">What visitors see</th></tr></thead><tbody>{trs}</tbody></table></div>', eyebrow="What the public sees"))
    if p.get("integrations"):
        groups = "".join(f'<div class="int-group"><h3>{e(g["group"])}</h3><ul class="chips">' + "".join(f"<li>{e(i)}</li>" for i in g["items"]) + "</ul></div>" for g in p["integrations"])
        body.append(b.section("integrations", "Integrations", f'<div class="int-grid">{groups}</div>', eyebrow="Works with", alt=True))
    api = p.get("api")
    if api:
        hooks = "".join(f"<li><code>{e(w)}</code></li>" for w in api.get("webhooks", []))
        res = b.checklist(api.get("resources", [])) if api.get("resources") else ""
        inner = (f'<div class="two-col"><div><p class="para">{e(api.get("summary", ""))}</p><p class="note">{e(api.get("auth", ""))}</p>{res}</div>'
                 f'<div>{f"<h3 class=small-title>Webhook events</h3><ul class=code-chips>{hooks}</ul>" if hooks else ""}</div></div>')
        body.append(b.section("api", "API and webhooks", inner, eyebrow="Connect it"))
    if p.get("hardware"):
        trs = "".join(f"<tr><th scope=row>{e(h['name'])}</th><td>{pill(h['status'])}</td><td>{e(h['detail'])}</td></tr>" for h in p["hardware"])
        body.append(b.section("hardware", "Hardware", f'<div class="table-wrap"><table class="table"><thead><tr><th scope="col">Device</th><th scope="col">Status</th><th scope="col">Detail</th></tr></thead><tbody>{trs}</tbody></table></div><p class="more"><a class="text-link" href="/hardware/">Every hardware integration across Space Works{icon("arrow-right", 18)}</a></p>', eyebrow="Devices", alt=True))
    if p.get("relationship"):
        body.append(b.section("ecosystem", "How it fits the Space Works ecosystem", f'<p class="para wide">{e(p["relationship"])}</p><p class="more"><a class="text-link" href="/ecosystem/">See the whole ecosystem{icon("arrow-right", 18)}</a></p>', eyebrow="Standalone, and connected"))
    body.append(install_section(p["name"], p["repo"], p["install"], p.get("render"), p.get("requirements", "")))
    if p.get("faqs"):
        body.append(b.section("faq", f"{p['short']}: questions and answers", b.faq(p["faqs"]), eyebrow="FAQ", alt=True))
    others = [o for o in PRODUCTS if o is not p]
    body.append(b.section("more", "More Space Works apps", b.cards([{"href": f"/{o['slug']}/", "title": o["name"], "text": o["card"]} for o in others]) +
                          f'<p class="more"><a class="text-link" href="/platform/">Or run everything in the Space Works platform{icon("arrow-right", 18)}</a></p>', eyebrow="Ecosystem"))
    body.append(b.ink_band(f"Install {p['name']}", f"Free under AGPL-3.0-or-later, on your own server with its own database. The installer asks every question first and changes nothing until you confirm.",
                           b.btn(f"Install {p['short']}", "#install", "emphasis") + b.btn("Source on GitHub", gh(p["repo"]), "ink", external=True)))
    page = Page(path=path, title=p["title"], description=p["description"], body="\n".join(body), crumbs=[("Apps", "apps/"), (p["short"], path)])
    node = app_node(p)
    page.graph = [node, schema.source_code(p["repo"], p.get("languages", ["TypeScript"]), node["@id"]),
                  schema.item_list(page.url + "#features", f"{p['name']} features", [(s["name"], s["href"].lstrip("/")) for s in siblings(p)])]
    if p.get("faqs"):
        page.graph.append(schema.faq(p["faqs"], page.url))
    return page


def feature_pages(p):
    sib, node = siblings(p), app_node(p)
    return [b.feature_page(f, path=f"{p['slug']}/{f['slug']}/", crumbs=[("Apps", "apps/"), (p["short"], f"{p['slug']}/"), (f["name"], f"{p['slug']}/{f['slug']}/")],
                           parent_name=p["name"], parent_path=f"{p['slug']}/", cta_label=f"Install {p['short']}",
                           siblings=sib, software_node=node, docs_href=f"/docs/{p['slug']}/", docs=related(p["slug"], f)) for f in p.get("features", [])]


def apps_index():
    rows = [{"href": f"/{p['slug']}/", "title": p["name"], "text": p["card"], "tag": pill(p["status"]), "meta": f"Version {p['version']}"} for p in PRODUCTS]
    if MOBILE:
        rows.append({"href": "/mobile/", "title": MOBILE["name"], "text": MOBILE["definition"], "tag": pill("in development"), "meta": f"Version {MOBILE['version']}"})
    table = "".join(f"<tr><th scope=row><a href='/{p['slug']}/'>{e(p['short'])}</a></th><td>{e(p['category'])}</td><td>{e(p['version'])}</td><td>{e(date(p.get('released')))}</td></tr>" for p in PRODUCTS)
    body = [b.hero("Standalone apps for makerspaces", "Six Space Works apps each do one job on their own install, with their own database, and connect to the rest through REST APIs and signed webhooks.",
                   eyebrow="Space Works apps", para="Inventory, Machines, Events, Bookings and Organization are focused standalone versions of the platform's main areas, in development with public releases you can try; until they are released, the Space Works platform covers all of these areas in one installation. Workspace is a separate internal tool for the team running a space. The standalone apps are web apps only.",
                   actions=b.btn("Compare with the platform", "/ecosystem/") + b.btn("Browse the docs", "/docs/", "neutral", arrow=False)),
            b.section("apps", "Choose an app", b.cards(rows), eyebrow="The apps"),
            b.section("compare", "Versions at a glance", f'<div class="table-wrap"><table class="table"><thead><tr><th scope="col">App</th><th scope="col">What it is</th><th scope="col">Version</th><th scope="col">Released</th></tr></thead><tbody>{table}</tbody></table></div>', eyebrow="Releases", alt=True)]
    page = Page(path="apps/", title="Standalone makerspace apps | Space Works",
                description="Six free, open-source Space Works apps for inventory, machines, events, bookings, memberships and team operations, each self-hosted on its own.",
                body="\n".join(body), crumbs=[("Apps", "apps/")])
    page.graph = [schema.item_list(page.url + "#apps", "Space Works standalone apps", [(p["name"], f"{p['slug']}/") for p in PRODUCTS])]
    return page


def mobile_pages():
    if not MOBILE:
        return []
    m = MOBILE
    nodes = [schema.software(f"{URL}mobile/#{a['repo'].lower()}", a["name"], m["definition"], f"{URL}mobile/", category="Makerspace member and staff app",
                             version=m["version"], repo=a["repo"], mobile=True, os=a["os"], features=[f["name"] for f in m["features"]]) for a in m["apps"]]
    sib = [{"slug": f["slug"], "name": f["name"], "definition": f["definition"], "href": f"/mobile/{f['slug']}/"} for f in m["features"]]
    apps = "".join(f'<div class="card card-static"><span class="card-top">{pill("in development")}<span class="card-meta">Version {e(m["version"])}</span></span><h3>{e(a["name"])}</h3><p>{e(a["os"])}. {e(a.get("stack", ""))}</p><a class="text-link" href="{gh(a["repo"])}">Source on GitHub{icon("arrow-up-right", 16)}</a></div>' for a in m["apps"])
    body = [b.hero(m["h1"], m["definition"], eyebrow="Mobile apps", para=m["summary"], pills=pill("in development"),
                   actions=b.btn("Follow on GitHub", gh("SpaceWorks-Android"), external=True) + b.btn("The Space Works platform", "/platform/", "neutral")),
            f'<div class="wrap">{b.callout("Both apps are in development. They have no releases yet and are not in the App Store or Google Play. They connect to your own Space Works server only.", "info")}</div>',
            b.section("apps", "Android and iOS", f'<div class="cards">{apps}</div>', eyebrow="Two native apps"),
            b.section("features", "What the apps do", b.cards([{"href": s["href"], "title": s["name"], "text": s["definition"]} for s in sib]), eyebrow="Features", alt=True)]
    if m.get("faqs"):
        body.append(b.section("faq", "Mobile apps: questions and answers", b.faq(m["faqs"]), eyebrow="FAQ"))
    page = Page(path="mobile/", title=m["title"], description=m["description"], body="\n".join(body), crumbs=[("Mobile apps", "mobile/")])
    page.graph = nodes + ([schema.faq(m["faqs"], page.url)] if m.get("faqs") else [])
    subs = [b.feature_page(f, path=f"mobile/{f['slug']}/", crumbs=[("Mobile apps", "mobile/"), (f["name"], f"mobile/{f['slug']}/")],
                           parent_name=m["name"], parent_path="mobile/", cta_label="Follow the apps", siblings=sib,
                           software_node=nodes[0], status="in development", docs_href="/docs/", docs=related("android", f, 2) + related("ios", f, 1)) for f in m["features"]]
    for s in subs:
        s.body = s.body.replace('href="/mobile/#install"', f'href="{gh("SpaceWorks-Android")}"')
    return [page] + subs
