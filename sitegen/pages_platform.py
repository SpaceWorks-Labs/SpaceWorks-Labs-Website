"""The Space Works platform (the hub): an overview, one page per area and one page per module or feature."""
from . import blocks as b, schema
from .docs import related
from .content import AREAS, area_modules
from .core import SITE, URL, e, gh, pill, load, Page
from .icons import icon

PLATFORM = load("platform.json")
HUB = SITE["hub"]
NODE_ID = URL + "platform/#software"
# Module keys from the hub's module registry (docs/MODULES.md) and feature switches documented in docs/modules/.
MODULE_KEYS = {"public_inventory", "request_workflow", "staff_admin", "evidence_uploads", "qr_management", "scanner",
               "guest_handover", "asset_units", "containers", "bulk_import", "stock_transfers", "qr_print_batches", "stocktake",
               "machines", "machine_service", "devices", "events", "event_reimbursements", "bookings", "membership",
               "member_accounts", "presence", "notifications", "email", "sms", "whatsapp", "telegram", "slack", "mattermost",
               "discord", "webhook", "reports", "analytics", "payments", "mobile", "shop"}
FEATURE_KEYS = {"membership.groupings", "membership.guest_passes", "membership.minors", "membership.wallet_passes", "membership.id_programmes",
                "presence.public_display", "shop.online", "charges.enabled", "finance.donations"}


def module_status(m):
    return m.get("default") if m.get("key") in MODULE_KEYS else None


def module_note(m):
    key, deps = m.get("key", ""), [d for d in m.get("depends", []) if d in MODULE_KEYS]
    needs = f" Needs {', '.join(deps)}." if deps else ""
    if key in MODULE_KEYS:
        return f"Module key: {key}.{needs}"
    if key in FEATURE_KEYS:
        return f"Feature switch: {key}.{needs}"
    return ""


def hub_node():
    node = schema.software(NODE_ID, "Space Works", HUB["definition"], URL + "platform/", category="Makerspace management software",
                           version=HUB["version"], repo=HUB["repo"], features=HUB["features"],
                           keywords=["makerspace management software", "tool library software", "fab lab software", "hackerspace software"])
    node["audience"] = [{"@type": "Audience", "audienceType": t} for t in
                        ("Makerspaces", "Fab labs", "Hackerspaces", "Tool libraries", "School and university labs", "Hardware startups", "Personal workshops")]
    return node


def mod_href(area, m):
    return f"/platform/{area['slug']}/{m['slug']}/"


def platform_page():
    area_cards = b.cards([{"href": f"/platform/{a['slug']}/", "title": a["name"], "text": a["definition"],
                           "meta": f"{len(a.get('modules', []))} {'page' if len(a.get('modules', [])) == 1 else 'pages'}"} for a in AREAS])
    surfaces = "".join(f'<div class="tile"><h3>{e(s["name"])}</h3><p>{e(s["what"])}</p></div>' for s in PLATFORM["surfaces"])
    profiles = "".join(f"<tr><th scope=row>{e(p['name'])}</th><td>{e(p['what'])}</td></tr>" for p in PLATFORM["profiles"])
    actions = (b.btn("Install Space Works", "#install") + b.btn("View on GitHub", gh(HUB["repo"]), "neutral", external=True)
               + b.btn("Docs", "/docs/space-works/", "ghost", arrow=False))
    body = [b.hero(PLATFORM["h1"], HUB["definition"], eyebrow="The Space Works platform", para=PLATFORM["summary"], actions=actions,
                   pills=f'<span class="pill pill-success">Space Works {e(HUB["version"])}</span>'),
            b.section("areas", "Every area of the platform", area_cards + f'<p class="more"><a class="text-link" href="/platform/modules/">See every module in one table{icon("arrow-right", 18)}</a></p>', eyebrow="Areas and modules",
                      intro="Each area has its own page, and every module and feature inside it has a page of its own."),
            b.section("surfaces", "Every screen, one server", f'<div class="tiles">{surfaces}</div>', eyebrow="Surfaces", alt=True),
            b.section("profiles", "Start from a setup that fits", f'<div class="table-wrap"><table class="table"><thead><tr><th scope="col">Install profile</th><th scope="col">What it sets up</th></tr></thead><tbody>{profiles}</tbody></table></div>'
                      f'<p class="more"><a class="text-link" href="/platform/operations/editions-and-install-profiles/">Editions and install profiles in detail{icon("arrow-right", 18)}</a></p>', eyebrow="Install profiles"),
            install_block(),
            b.section("faq", "Space Works platform: questions and answers", b.faq(PLATFORM["faqs"]), eyebrow="FAQ", alt=True)]
    page = Page(path="platform/", title=PLATFORM["title"], description=PLATFORM["description"], body="\n".join(body), crumbs=[("Platform", "platform/")])
    page.graph = [hub_node(), schema.source_code(HUB["repo"], ["Python", "TypeScript"], NODE_ID),
                  schema.item_list(page.url + "#areas", "Space Works platform areas", [(a["name"], f"platform/{a['slug']}/") for a in AREAS]),
                  schema.faq(PLATFORM["faqs"], page.url)]
    return page


def install_block():
    inner = (f'<div class="install-grid"><div><p class="para">On a 64-bit Linux server, as a user with sudo. The installer asks every question first, '
             f'changes nothing until you confirm, and runs Space Works with Docker Compose.</p>'
             f'<p><a class="text-link" href="{gh(HUB["repo"], "blob/main/install.sh")}">Read install.sh first{icon("arrow-up-right", 16)}</a></p></div>'
             f'<div>{b.terminal(HUB["install"])}</div></div>')
    return b.section("install", "Install Space Works", inner, eyebrow="Yours to run")


def area_page(a):
    mods = area_modules(a)
    single = a.get("modules", [None])[0] if not mods else None
    path = f"platform/{a['slug']}/"
    body = [b.hero(a["h1"], a["definition"], eyebrow="Space Works platform", para=a.get("summary", ""),
                   actions=b.btn("Install Space Works", "#install") + b.btn("Docs", "/docs/space-works/", "neutral", arrow=False))]
    body.append(b.section("what", f"What {a['name']} covers", b.tiles_list(a.get("items", [])), eyebrow="01 · Capabilities"))
    if mods:
        body.append(b.section("modules", f"{a['name']} modules and features", b.cards([
            {"href": mod_href(a, m), "title": m["name"], "text": m["definition"], "tag": pill(module_status(m)) if module_status(m) else ""} for m in mods]),
            eyebrow="Modules", alt=True))
    elif single:
        if single.get("how"):
            body.append(b.section("how", f"How {single['name']} works", b.steps(single["how"]), eyebrow="Step by step", alt=True))
        if single.get("items"):
            body.append(b.section("details", f"{single['name']} in detail", b.checklist(single["items"]), eyebrow=f"Module · {single.get('key', '')}"))
        if single.get("roles"):
            body.append(b.section("roles", "Who uses it", b.roles(single["roles"]), eyebrow="Roles"))
    faqs = a.get("faqs", []) + ((single or {}).get("faqs", []) if single else [])
    if faqs:
        body.append(b.section("faq", f"{a['name']}: questions and answers", b.faq(faqs), eyebrow="FAQ", alt=True))
    others = [o for o in AREAS if o is not a]
    body.append(b.section("more", "Other platform areas", b.cards([{"href": f"/platform/{o['slug']}/", "title": o["name"], "text": o["definition"]} for o in others[:6]])
                          + f'<p class="more"><a class="text-link" href="/platform/">The whole platform{icon("arrow-right", 18)}</a></p>', eyebrow="Explore"))
    body.append(install_block())
    body.append(b.ink_band("One install, every area", "Space Works is free under AGPL-3.0-or-later. Turn on the areas you use and leave the rest off; nothing you leave out is there.",
                           b.btn("Set up your space", "#install", "emphasis") + b.btn("See every module", "/platform/modules/", "ink")))
    page = Page(path=path, title=a["title"], description=a["description"], body="\n".join(body), crumbs=[("Platform", "platform/"), (a["name"], path)])
    page.graph = [hub_node()] + ([schema.faq(faqs, page.url)] if faqs else []) + \
                 ([schema.item_list(page.url + "#modules", f"{a['name']} modules", [(m["name"], mod_href(a, m).lstrip("/")) for m in mods])] if mods else [])
    return page


def module_pages(a):
    mods = area_modules(a)
    sib = [{"slug": m["slug"], "name": m["name"], "definition": m["definition"], "href": mod_href(a, m)} for m in mods]
    pages = []
    for m in mods:
        page = b.feature_page(m, path=f"platform/{a['slug']}/{m['slug']}/",
                              crumbs=[("Platform", "platform/"), (a["name"], f"platform/{a['slug']}/"), (m["name"], f"platform/{a['slug']}/{m['slug']}/")],
                              parent_name=f"Space Works platform: {a['name']}", parent_path=f"platform/{a['slug']}/", cta_label="Install Space Works",
                              siblings=sib, software_node=hub_node(), status=module_status(m), note=module_note(m), docs_href="/docs/space-works/", docs=related("space-works", m))
        page.body = page.body.replace(f'href="/platform/{a["slug"]}/#install"', 'href="/platform/#install"')
        pages.append(page)
    return pages


def all_pages():
    return [platform_page(), modules_page()] + [p for a in AREAS for p in [area_page(a)] + module_pages(a)]


def modules_page():
    """Every module of the platform in one table: key, area, default and what it needs, linked to its own page."""
    rows, count = [], 0
    for a in AREAS:
        for m in a.get("modules", []):
            if m.get("key") not in MODULE_KEYS:
                continue
            count += 1
            href = mod_href(a, m) if area_modules(a) else f"/platform/{a['slug']}/"
            deps = ", ".join(f"<code>{e(d)}</code>" for d in m.get("depends", []) if d in MODULE_KEYS) or "Nothing"
            rows.append(f"<tr><th scope=row><a href='{href}'>{e(m['name'])}</a></th><td><code>{e(m['key'])}</code></td>"
                        f"<td><a href='/platform/{a['slug']}/'>{e(a['name'])}</a></td><td>{pill(m.get('default', 'off'))}</td><td>{deps}</td></tr>")
    table = ('<div class="table-wrap"><table class="table"><thead><tr><th scope="col">Module</th><th scope="col">Key</th><th scope="col">Area</th>'
             '<th scope="col">Default</th><th scope="col">Needs</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")
    body = [b.hero("Every Space Works module", f"Space Works is built from {count} modules: six core modules that every space has, and optional modules you switch on per makerspace.",
                   eyebrow="Module catalogue", para="Switching a module off hides its pages and keeps its data. Each module has its own page with what it does, how it works, who uses it and common questions.",
                   actions=b.btn("Install Space Works", "/platform/#install") + b.btn("Choosing modules", "/docs/space-works/choosing-modules/", "neutral", arrow=False)),
            b.section("catalogue", "All modules at a glance", table, eyebrow="Catalogue"),
            b.section("areas", "Browse by area", b.cards([{"href": f"/platform/{a['slug']}/", "title": a["name"], "text": a["definition"]} for a in AREAS]), eyebrow="Areas", alt=True)]
    page = Page(path="platform/modules/", title="Every Space Works module: the full catalogue",
                description="All Space Works modules in one table: what each does, its key, its area, whether it is on by default and what it needs, with a page for each.",
                body="\n".join(body), crumbs=[("Platform", "platform/"), ("Modules", "platform/modules/")])
    page.graph = [hub_node()]
    return page
