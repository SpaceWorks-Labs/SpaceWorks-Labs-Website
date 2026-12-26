"""The English home page: short, product first, one idea per section. Copy comes from content/landing.json, shared facts
from home_strings. The language home pages and country pages still use pages_home.sections."""
from . import blocks as b, schema
from .brand import box_markup
from .content import AREAS, PRODUCTS, HARDWARE, MOBILE, DEPLOYMENTS
from .core import SITE, e, gh, load, pill, Page
from .home_strings import strings
from .icons import icon
from .pages_compare import categories
from .pages_home import BUILT_IN, facts_rows, faq_items, members, picker, preview
from .pages_i18n import alternates
from .pages_platform import hub_node

HUB = SITE["hub"]
L = load("landing.json")
ORDER = ["hero", "deployed", "lending", "areas", "quote", "install", "yours", "ecosystem", "what", "faq", "closing"]
AREA_ICONS = {"inventory": "drill", "stocktake": "clipboard-check", "machines": "printer", "devices": "plug", "events": "ticket",
              "bookings": "calendar-days", "membership": "users", "shop": "shopping-bag", "payments": "receipt",
              "notifications": "bell", "reports": "chart-column", "operations": "server"}
APP_ICONS = {"inventory": "drill", "machines": "printer", "events": "ticket", "bookings": "calendar-days", "organization": "users",
             "workspace": "clipboard-check"}
PICKER_ICONS = {"inventory": "drill", "machines": "printer", "events": "ticket", "bookings": "calendar-days", "membership": "id-card",
                "payments": "receipt", "reports": "chart-column", "chat": "bell"}
TILES = [("drill", "orange"), ("qr-code", "ink"), ("printer", "sky"), ("ticket", "yellow"), ("calendar-days", "teal"), ("id-card", "citron")]


def heading(sid, t, tag="h2"):
    return f'<{tag} id="{sid}-title" class="lp-title">{e(t["title"])} <span>{e(t["title_b"])}</span></{tag}>'


def tiles():
    """The things a space runs on, as tiles: out of the box in the hero, back into it at the end of the page."""
    return "".join(f'<span class="lp-tile lp-tile-{i} lp-{tone}">{icon(name, 40)}</span>' for i, (name, tone) in enumerate(TILES, 1))


def box():
    return f'<div class="lp-box"><div class="sw-box once">{box_markup()}</div></div>'


def hero(T):
    h = L["hero"]
    picture = preview(T).replace(" data-preview", "")  # decorative here: site.js must not add tabs to an aria-hidden stage
    phone = f'''<div class="lp-phone"><div class="lp-phone-screen">
          <strong class="lp-phone-title">{e(h["scan_title"])}</strong>
          <div class="lp-scan">{icon("qr-code", 96)}<i></i><i></i><i></i><i></i><b></b></div>
          <div class="lp-scan-state"><span class="pill pill-info">{e(h["scan_wait"])}</span><span class="pill pill-success">{icon("check", 14)}{e(h["scan_done"])}</span></div>
          <div class="lp-scan-item"><span class="lp-chip lp-orange">{icon("drill", 22)}</span><span><strong>{e(h["scan_item"])}</strong><small>{e(h["scan_place"])}</small></span></div>
        </div></div>'''
    return f'''<section class="lp-hero" aria-labelledby="page-title">
  <div class="sw-land-pattern" aria-hidden="true"></div>
  <div class="wrap lp-hero-grid">
    <div class="lp-copy">
      <div class="lp-unbox" aria-hidden="true">{box()}{tiles()}</div>
      <p class="eyebrow">{e(h["eyebrow"])}</p>
      <h1 id="page-title">{e(h["h1"])} <span>{e(h["h1b"])}</span></h1>
      <p class="lead">{e(h["lead"])}</p>
      <div class="actions">{b.btn(h["cta"], "#install", "emphasis")}{b.btn(h["source"], gh(HUB["repo"]), "neutral", external=True)}</div>
      <div class="lp-command"><code>{e(HUB["install"])}</code><button class="copy" type="button" data-copy-text="{e(HUB["install"])}">{icon("copy", 16)}<span>{e(h["copy"])}</span></button></div>
    </div>
    <div class="lp-stage" data-lp-stage aria-hidden="true">
      <div class="lp-layer lp-layer-window">{picture}</div>
      <div class="lp-layer lp-layer-phone">{phone}</div>
    </div>
  </div>
</section>'''


def proof(T):
    d = T["deployments"]
    sites = "".join(f'<li><a href="{e(s["url"])}"><img src="/assets/deployments/tinkerspace.png" width="960" height="189" alt="{e(d["logo_alt"])}" loading="lazy">'
                    f'<span class="dep-name">{e(n)}</span><span class="dep-place">{icon("map-pin", 16)}{e(pl)}</span></a></li>'
                    for s, (n, pl) in zip(DEPLOYMENTS["sites"], d["sites"]))
    return f'''<section class="section lp-proof" aria-labelledby="deployed-title"><div class="wrap lp-proof-grid" data-reveal>
  <div>{heading("deployed", L["proof"])}<p class="more"><a class="text-link" href="/tinkerspace/">{e(d["link"])}{icon("arrow-right", 18)}</a></p></div>
  <p class="lp-metric"><strong>{e(members("en"))}</strong><span>{e(d["metric"])}</span></p>
  <ul class="dep-list">{sites}</ul>
</div></section>'''


def route(T):
    """One drill, three places, four handovers. The drill hops from step to step when the section comes into view (site.js);
    without JavaScript or with reduced motion every step is lit and the drill is back on the shelf."""
    R, led = L["route"], T["ledger"]
    lane_icons, step_icons = ["smartphone", "monitor", "archive"], ["hand", "check", "qr-code", "rotate-ccw"]
    lanes = "".join(f'<div class="lp-lane">{icon(i, 24)}<span>{e(n)}</span></div>' for i, n in zip(lane_icons, R["lanes"]))
    steps = "".join(
        f'<li class="lp-step lp-step-{i}" data-lp-step><span class="lp-slot" data-lp-slot aria-hidden="true">'
        + (f'<span class="lp-drill" data-lp-drill>{icon("drill", 28)}</span>' if i == 4 else "")
        + f'</span><p class="lp-state">{icon(ic, 18)}{e(st)}</p><h3>{e(t)}</h3><p>{e(d)}</p><p class="lp-when">{e(when)}</p></li>'
        for i, (ic, (st, t, d), when) in enumerate(zip(step_icons, R["steps"], led["when"]), 1))
    return f'''<section id="lending" class="section section-alt lp-route-section" aria-labelledby="lending-title"><div class="wrap">
  <div class="lp-head" data-reveal>{heading("lending", R)}<p class="lead">{e(R["intro"])}</p></div>
  <div class="lp-route" data-lp-route>
    <div class="lp-lanes" aria-hidden="true">{lanes}</div>
    <ol class="lp-steps">{steps}</ol>
  </div>
  <div class="lp-route-foot"><p>{icon("lock-keyhole", 18)}<strong>{e(led["loan"])}</strong> {e(led["footer"])}</p>
    <span><button type="button" class="btn btn-ghost" data-lp-replay hidden>{icon("rotate-ccw", 18)}{e(R["replay"])}</button>
    <a class="text-link" href="/platform/inventory/">{e(led["link"])}{icon("arrow-right", 18)}</a></span></div>
</div></section>'''


def module_links(area, T):
    """The area's modules, then the built-in features that live in it, each page once."""
    root = f'/platform/{area["slug"]}/'
    rows = [(f'{root}{m["slug"]}/', m["name"]) for m in area.get("modules", [])] if len(area.get("modules", [])) > 1 else []
    rows += [(h, t) for h, (t, _) in zip(BUILT_IN, T["built_in"]["cards"]) if h.startswith(root) and h != root]
    return list(dict(reversed(rows)).items())[::-1]


def areas(T):
    """Real screens, one area at a time; the tabs reuse the areas explorer behaviour in site.js."""
    A = L["areas"]
    names = {p["slug"]: p["name"] for p in PRODUCTS}
    tabs = "".join(f'<button type="button" role="tab" id="tab-{t["area"]}" aria-controls="panel-{t["area"]}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">'
                   f'<span class="lp-chip lp-{TILES[i][1]}">{icon(AREA_ICONS[t["area"]], 24)}</span>{e(t["name"])}</button>' for i, t in enumerate(A["tabs"]))
    area_names = {a["slug"]: a["name"] for a in AREAS}
    panels = "".join(
        f'<div class="sw-hub-area-panel lp-panel" role="tabpanel" id="panel-{t["area"]}" aria-labelledby="tab-{t["area"]}">'
        f'<div class="lp-panel-copy"><h3>{e(t["heading"])}</h3><p class="lead">{e(t["text"])}</p><a class="text-link" href="/platform/{t["area"]}/">{e(A["explore"].replace("{name}", area_names[t["area"]].lower()))}{icon("arrow-right", 18)}</a></div>'
        f'<figure><img src="/docs-assets/{t["image"]}" width="{t["size"][0]}" height="{t["size"][1]}" alt="{e(t["alt"])}" loading="lazy">'
        f'<figcaption>{e(A["caption"].replace("{app}", names[t["app"]]))}</figcaption></figure></div>' for t in A["tabs"])
    # Every module link stays in the HTML for search and answer engines, folded per area so the page stays short.
    folds = "".join(
        f'<details class="lp-fold"><summary>{icon(AREA_ICONS[a["slug"]], 24)}<h4>{e(a["name"])}</h4>{icon("chevron-down", 20, "icon chev")}</summary>'
        f'<div><p>{e(a["definition"])}</p><ul>' + "".join(f'<li><a href="{h}">{e(n)}</a></li>' for h, n in module_links(a, T))
        + f'<li><a href="/platform/{a["slug"]}/">{e(A["open"].replace("{name}", a["name"].lower()))}</a></li></ul></div></details>' for a in AREAS)
    return f'''<section id="areas" class="section" aria-labelledby="areas-title"><div class="wrap">
  <div class="lp-head" data-reveal>{heading("areas", A)}</div>
  <div class="explorer lp-explorer" data-explorer data-reveal><div class="explorer-tabs" role="tablist" aria-label="{e(A["title"])} {e(A["title_b"])}">{tabs}</div>{panels}</div>
  <div class="lp-inbox" data-reveal><h3>{e(A["more"])}</h3><div class="lp-folds">{folds}</div>
    <p class="more"><a class="text-link" href="/platform/">{e(A["platform"])}{icon("arrow-right", 18)}</a> <a class="text-link" href="/platform/modules/">{e(A["all"])}{icon("arrow-right", 18)}</a></p></div>
</div></section>'''


def quote():
    q = L["quote"]
    text = "".join(f"<strong>{e(t)}</strong>" if strong else e(t) for t, strong in q["parts"])
    return f'''<section class="section section-alt lp-quote" aria-label="{e(q["by"])}"><div class="wrap" data-reveal>
  <blockquote><p>“{text}”</p><footer><a class="text-link" href="/about/">{e(q["by"])}{icon("arrow-right", 18)}</a></footer></blockquote>
</div></section>'''


def yours():
    Y = L["yours"]
    points = "".join(f'<li>{icon(i, 28)}<h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, t, d in Y["points"])
    return f'''<section id="yours" class="ink-band lp-yours" aria-labelledby="yours-title"><div class="wrap" data-reveal>
  <div class="lp-yours-head">{heading("yours", Y)}<div><p class="lead">{e(Y["text"])}</p>
    <div class="actions">{b.btn(Y["cta"], gh(HUB["repo"]), "emphasis", external=True)}{b.btn(Y["docs"], "/docs/", "ink", arrow=False)}</div></div></div>
  <ul class="lp-points">{points}</ul>
</div></section>'''


def ecosystem(T):
    E = L["ecosystem"]
    pills = T["ui"]["pills"]
    apps = "".join(f'<li><a href="/{p["slug"]}/"><span class="lp-chip lp-{TILES[i][1]}">{icon(APP_ICONS[p["slug"]], 24)}</span>'
                   f'<span><strong>{e(p["short"])}</strong><small>{e(T["apps"]["version"].replace("{v}", p["version"]))}</small></span>{pill(p["status"], pills)}</a></li>' for i, p in enumerate(PRODUCTS))
    learn = "".join(f'<li><a href="{h}">{icon(i, 24)}<span>{e(t)}</span>{icon("arrow-right", 18)}</a></li>' for i, t, h in E["learn"])
    hw = "".join(f'<li><a href="/hardware/{i["slug"]}/">{e(i["name"])}</a></li>' for i in HARDWARE["items"][:6])
    mobile = "".join(f'<li><a href="/mobile/{f["slug"]}/">{e(f["name"])}</a></li>' for f in MOBILE["features"])
    compare = "".join(f'<li><a href="/compare/{c["slug"]}/">{e(c["name"])}</a></li>' for c in categories())
    return f'''<section id="ecosystem" class="section" aria-labelledby="ecosystem-title"><div class="wrap">
  <div class="lp-head" data-reveal>{heading("ecosystem", E)}</div>
  <div class="lp-bento" data-reveal>
    <div class="lp-cell lp-cell-apps"><h3>{e(E["apps_title"])}</h3><p>{e(E["apps_text"])}</p><ul class="lp-apps">{apps}</ul><p><a class="text-link" href="/apps/">{e(E["apps_link"])}{icon("arrow-right", 18)}</a> <a class="text-link" href="/ecosystem/">{e(E["link"])}{icon("arrow-right", 18)}</a></p></div>
    <div class="lp-cell lp-cell-hw"><span class="lp-cell-icons" aria-hidden="true">{icon("qr-code", 32)}{icon("printer", 32)}{icon("cpu", 32)}</span>
      <h3>{e(E["hw_title"])}</h3><p>{e(E["hw_text"])}</p><ul class="lp-hw">{hw}</ul><a class="text-link" href="/hardware/">{e(E["hw_link"])}{icon("arrow-right", 18)}</a></div>
    <div class="lp-cell lp-cell-mobile"><span class="lp-cell-icons" aria-hidden="true">{icon("smartphone", 32)}</span>{pill("in development", pills)}
      <h3>{e(E["mobile_title"])}</h3><p>{e(E["mobile_text"])}</p><ul class="lp-hw">{mobile}</ul><a class="text-link" href="/mobile/">{e(E["mobile_link"])}{icon("arrow-right", 18)}</a></div>
  </div>
  <ul class="lp-learn" data-reveal>{learn}</ul>
  <div class="lp-compare"><h3>{e(E["compare"])}</h3><ul class="lp-hw">{compare}</ul></div>
</div></section>'''


def what(T):
    """The answer-first definition and facts that search and answer engines quote."""
    return f'''<section id="what" class="section lp-what" aria-labelledby="what-title"><div class="wrap" data-reveal>
  <div class="lp-head">{heading("what", L["what"])}</div>
  <p class="lead">{e(T["summary"]["definition"])}</p>{b.facts(facts_rows(T, "en"))}
</div></section>'''


def faq(T):
    """The first questions open one by one; the rest wait behind one more fold, still in the HTML."""
    items, shown = faq_items(T), 7
    more = L["faq"]["more"].replace("{n}", str(len(items) - shown))
    return f'''<section id="faq" class="section section-alt section-split lp-faq" aria-labelledby="faq-title"><div class="wrap">
  <div class="section-head">{heading("faq", L["faq"])}</div>
  <div class="section-body">{b.faq(items[:shown])}<details class="lp-more"><summary>{e(more)}{icon("chevron-down", 20, "icon chev")}</summary>{b.faq(items[shown:])}</details></div>
</div></section>'''


def closing():
    C = L["closing"]
    return f'''<section class="lp-closing" aria-labelledby="closing-title"><div class="wrap">
  <div data-reveal>{heading("closing", C)}<div class="actions">{b.btn(C["cta"], "#install", "emphasis")}{b.btn(C["docs"], "/docs/", "neutral", arrow=False)}</div></div>
  <div class="lp-packing" data-lp-packing aria-hidden="true">{box().replace(" once", "")}{tiles()}</div>
</div></section>'''


def home():
    T = strings("en")
    s = {"hero": hero(T), "deployed": proof(T), "lending": route(T), "areas": areas(T), "quote": quote(), "install": picker(T, PICKER_ICONS),
         "yours": yours(), "ecosystem": ecosystem(T), "what": what(T), "faq": faq(T), "closing": closing()}
    page = Page(path="", title="Space Works: open-source makerspace management software",
                description="Free, open-source, self-hosted makerspace software: QR tool lending, machines and 3D printing, events, bookings, memberships, a shop and hardware.",
                body="\n".join(s[k] for k in ORDER), body_class="home landing", styles=["/assets/box-open.css"], splash=True, alternates=alternates(),
                lastmod=max("2026-12-26", SITE["updated"]))  # the day the home page last changed
    page.graph = [hub_node(), schema.item_list(page.url + "#apps", "Space Works apps", [(p["name"], f"{p['slug']}/") for p in PRODUCTS]),
                  schema.faq(faq_items(T), page.url)]
    return page
