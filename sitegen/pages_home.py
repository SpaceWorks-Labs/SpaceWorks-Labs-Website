"""The landing page: the design-system scroll story, then one section per part of the ecosystem. Every string comes from
home_strings (English from the content files, other languages from content/home/<code>.json), so the language home
pages and the country pages share this exact order and layout."""
import re
import xml.etree.ElementTree as ET
from . import blocks as b, schema
from .brand import box_markup
from .content import AREAS, PRODUCTS, HARDWARE, MOBILE, DEPLOYMENTS, GITHUB
from .core import ROOT, SITE, e, gh, load, pill, Page
from .home_strings import strings
from .layout import gh_count_text
from .icons import icon
from .pages_i18n import alternates
from .pages_platform import hub_node

HUB = SITE["hub"]
AREA_DOTS = ["c-sky", "c-citron", "c-yellow", "c-orange", "c-teal"]
MEMBERS = {"de": "1.000+", "es": "1000+", "pt": "1.000+", "it": "1.000+", "fr": "1 000+", "id": "1.000+"}
ORDER = ["hero", "what", "deployed", "lending", "areas", "built-in", "install", "ecosystem", "apps", "hardware", "mobile",
         "foundations", "learn", "story", "faq"]
PREVIEW_IDS = ["inventory", "requests", "machines", "events", "bookings", "shop"]
# Category comparisons linked from the English home page; the pages are English only, so language home pages skip them.
HOME_COMPARISONS = ["makerspace-management-software", "open-source-makerspace-software", "fab-lab-software",
                    "equipment-checkout-software", "booking-software-for-makerspaces", "membership-software-for-makerspaces"]
# Tile number, tile colour class, sample code and status pill class, in each view's row order.
PREVIEW_META = {
    "inventory": [
        ("01", "item-teal", "ARD-001", "pill-success"),
        ("02", "item-orange", "RPI-004", "pill-warn"),
        ("03", "item-sky", "BRD-001", "pill-success"),
        ("04", "item-teal", "DRL-007", "pill-neutral"),
    ],
    "requests": [
        ("01", "item-teal", "REQ-2391", "pill-warn"),
        ("02", "item-orange", "REQ-2392", "pill-success"),
        ("03", "item-sky", "REQ-2393", "pill-info"),
        ("04", "item-teal", "REQ-2394", "pill-neutral"),
    ],
    "machines": [
        ("01", "item-teal", "MCH-01", "pill-info"),
        ("02", "item-orange", "MCH-02", "pill-info"),
        ("03", "item-sky", "MCH-03", "pill-warn"),
        ("04", "item-teal", "MCH-04", "pill-success"),
    ],
    "events": [
        ("01", "item-teal", "EVT-101", "pill-success"),
        ("02", "item-orange", "EVT-102", "pill-info"),
        ("03", "item-sky", "EVT-103", "pill-warn"),
        ("04", "item-teal", "EVT-104", "pill-success"),
    ],
    "bookings": [
        ("01", "item-teal", "BKG-201", "pill-success"),
        ("02", "item-orange", "BKG-202", "pill-warn"),
        ("03", "item-sky", "BKG-203", "pill-info"),
        ("04", "item-teal", "BKG-204", "pill-neutral"),
    ],
    "shop": [
        ("01", "item-teal", "SKU-301", "pill-success"),
        ("02", "item-orange", "SKU-302", "pill-warn"),
        ("03", "item-sky", "SKU-303", "pill-info"),
        ("04", "item-teal", "SKU-304", "pill-neutral"),
    ],
}


def qr_path():
    root = ET.parse(ROOT / "assets/qr.svg").getroot()
    paths = [n.attrib["d"] for n in root if n.tag.endswith("path") and n.get("stroke") == "#000000"]
    return root.attrib["viewBox"], paths[0]


def members(lang):
    return MEMBERS.get(lang, DEPLOYMENTS["members"])


def counts(lang):
    """'16 stars and 2 forks' in English; elsewhere the star count alone, which reads the same in every language."""
    return gh_count_text() if lang == "en" or not gh_count_text() else f'★ {GITHUB["stars"]:,}'


def preview(T):
    p = T["preview"]
    tabs, panels = [], []
    for i, (view_id, label, view) in enumerate(zip(PREVIEW_IDS, p["side"], p["views"], strict=True)):
        title = e(label)
        active = ' class="active"' if i == 0 else ""
        hidden = " hidden" if i else ""
        tabs.append(f'<button type="button" tabindex="-1" data-pv="{view_id}"{active}>{title}</button>')
        cols = "".join(f'<th scope="col">{e(col)}</th>' for col in view["cols"])
        rows = "".join(
            f'<tr><td><span class="preview-item"><span class="item-icon {colour}" aria-hidden="true">{number}</span>'
            f'<span><strong>{e(name)}</strong><small>{code} · {e(detail)}</small></span></span></td>'
            f'<td>{e(middle)}</td><td><span class="pill {pill_class}">{e(status)}</span></td></tr>'
            for (number, colour, code, pill_class), (name, detail, middle, status)
            in zip(PREVIEW_META[view_id], view["rows"], strict=True)
        )
        features = "".join(f'<li>{icon("check", 16)}{e(feature)}</li>' for feature in view["features"])
        panels.append(f'''<div class="preview-panel" id="pv-{view_id}" data-pv-panel="{view_id}"{hidden}>
        <div class="preview-head"><strong class="preview-title">{title}</strong><span class="preview-search">{icon("search", 16)} {e(view["search"])}</span></div>
        <table><thead><tr>{cols}</tr></thead><tbody>{rows}</tbody></table>
        <ul class="preview-features" role="list">{features}</ul>
      </div>''')
    return f'''<figure class="preview" data-preview aria-label="{e(p["aria"])}">
  <figcaption><span>{e(p["caption"])} / <span data-pv-title>{e(p["side"][0])}</span></span><span>{e(p["sample"])}</span></figcaption>
  <div class="preview-window">
    <div class="preview-side" data-pv-tabs aria-hidden="true" inert data-label="{e(p["tabs"])}">
      <span class="sw-indicator" aria-hidden="true"></span>{"".join(tabs)}
    </div>
    <div class="preview-main"><div class="preview-panels">
      {"".join(panels)}
    </div></div>
  </div>
</figure>'''


def definition(T):
    """The first sentence of the answer-first definition (T["summary"]["definition"]), shown right below the H1 so the page
    says what Space Works is before anything else."""
    d = T["summary"]["definition"]
    m = re.search(r"(?<=[.。।])\s*(?=\S)", d)
    return d[:m.start()].strip() if m else d


def hero(T, lang, over=None):
    h = {**T["hero"], "lead": definition(T), **(over or {})}
    note = e(h["note"].replace("{members}", members(lang)))
    gh_txt = counts(lang)
    if gh_txt and not (over or {}).get("note"):
        note += f' <a href="{gh(HUB["repo"])}">{e(h["github"].replace("{counts}", gh_txt))}</a>.'
    chips = "".join(f'<li><a href="/platform/{a["slug"]}/"><span class="dot {AREA_DOTS[i % len(AREA_DOTS)]}" aria-hidden="true"></span>{e(x["name"])}</a></li>'
                    for i, (a, x) in enumerate(zip(AREAS, T["explorer"]["areas"])))
    h1 = e(h["h1"]) + (f'<br><span>{e(h["h1b"])}</span>' if h.get("h1b") else "")
    return f'''<div class="sw-hub-seq" data-hero-seq>
  <div class="sw-hub-seq-scene" data-seq="scene">
    <div class="sw-land-pattern" aria-hidden="true"></div>
    <div class="sw-hub-seq-backdrop" data-seq="backdrop"></div>
    <div class="sw-hub-seq-copy" data-seq="copy">
      <div class="wrap home-hero">
        <div class="splash" data-splash aria-hidden="true"><div class="sw-box once">{box_markup()}</div></div>
        <p class="eyebrow">{e(h["eyebrow"])}</p>
        <h1 id="page-title">{h1}</h1>
        <p class="lead answer">{e(h["lead"])}</p>
        <div class="actions">{b.btn(h["cta_setup"], "#install", "emphasis")}{b.btn(h["cta_platform"], "/platform/", "neutral")}{b.btn(h["cta_compare"], "/compare/", "ghost")}</div>
        <p class="hero-note">{note}</p>
        <div class="tone-band" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
      </div>
    </div>
    <div class="sw-hub-seq-stage" data-seq="stage"><div class="wrap"><div class="sw-hub-seq-frame" data-seq="frame"><div data-seq="figure">{preview(T)}</div></div></div></div>
    <div class="sw-hub-seq-reveal" data-seq="reveal">
      <div class="wrap sw-hub-intro"><p class="eyebrow">{e(h["reveal_eyebrow"])}</p>
        <h2 class="reveal-title">{e(h["reveal_title"])}</h2>
        <ul class="area-chips">{chips}</ul>
        <div class="actions">{b.btn(h["see_areas"], "/platform/")}{b.btn(h["choose_app"], "/apps/", "neutral")}</div></div>
    </div>
  </div>
</div>'''


def summary(T, lang):
    s = T["summary"]
    founder = f'<a href="{e(SITE["founder"]["url"])}" rel="author">{e(SITE["founder"]["name"])}</a>'
    sites = f'<a href="/tinkerspace/">{e(s["sites"])}</a>'
    source = f'<a href="{gh(HUB["repo"])}">github.com/SpaceWorks-Labs/SpaceWorks</a>' + (f", {e(counts(lang))}" if counts(lang) else "")
    values = [e(s["what"]), e(s["for"]), e(s["covers"]), e(s["runs"]), e(s["licence"]), e(s["made_by"]).replace("{founder}", founder),
              e(s["used_at"]).replace("{sites}", sites).replace("{members}", e(members(lang))), source]
    # The definition leads the hero; this section opens with what a day in the space looks like, then the facts.
    return b.section("what", s["title"], f'<p class="lead">{e(T["hero"]["lead"])}</p>' + b.facts(list(zip(s["labels"], values))), eyebrow=s["eyebrow"])


def deployments(T, lang):
    d = T["deployments"]
    sites = "".join(f'<li><a href="{e(s["url"])}"><img src="/assets/deployments/tinkerspace.png" width="960" height="189" alt="{e(d["logo_alt"])}" loading="lazy">'
                    f'<span class="dep-name">{e(n)}</span><span class="dep-place">{e(pl)}</span></a></li>' for s, (n, pl) in zip(DEPLOYMENTS["sites"], d["sites"]))
    return f'''<section class="section deployments" aria-labelledby="deployed-title"><div class="wrap dep-inner" data-reveal>
  <div><p class="eyebrow">{e(d["eyebrow"])}</p><h2 id="deployed-title">{e(d["title"])}</h2>
    <p class="para">{e(d["text"])}</p><p><a class="text-link" href="/tinkerspace/">{e(d["link"])}{icon("arrow-right", 18)}</a></p></div>
  <ul class="dep-list">{sites}</ul>
  <p class="dep-metric"><strong>{e(members(lang))}</strong><span>{e(d["metric"])}</span></p>
</div></section>'''


def ledger(T):
    """The handover story beside a pinned record (design/motion/scroll-reveal `sw-hub-scrolly`): each step that reaches
    the middle of the screen adds its row to the record. Phones, reduced motion and no-JS get the full record at once."""
    L = T["ledger"]
    vb, d = qr_path()
    step_html = "".join(f'<li class="sw-hub-scrolly-step" data-step="{i}"><span class="sw-hub-scrolly-index">{i:02d}</span>'
                        f'<span class="sw-hub-scrolly-state">{e(st)}</span><h3 class="sw-hub-scrolly-title">{e(t)}</h3>'
                        f'<p class="sw-hub-scrolly-body">{e(body)}</p></li>' for i, (st, t, body) in enumerate(L["steps"], 1))
    ids = ["#18340", "#18352", "#18371", "#18455"]
    qr = f'<svg viewBox="{vb}" shape-rendering="crispEdges" aria-hidden="true"><path d="{d}" stroke="currentColor" fill="none"/></svg>'
    rows = "\n      ".join(f'<li data-row="{i}"><span class="rid">{rid}</span><div><strong>{e(lab)}</strong><p{" class=\"evidence\"" if i == 3 else ""}>'
                   f'{qr if i == 3 else ""}{e(txt)}</p></div><span class="rwhen">{e(w)}</span></li>'
                   for i, (rid, (lab, txt), w) in enumerate(zip(ids, L["rows"], L["when"]), 1))
    return f'''<section class="section section-alt" aria-labelledby="lending-title"><div class="wrap">
  <div class="section-head" data-reveal><p class="eyebrow">{e(L["eyebrow"])}</p><h2 id="lending-title">{e(L["title"])}</h2>
    <p class="para">{e(L["intro"])}</p></div>
  <div class="sw-hub-scrolly" data-scrolly>
    <ol class="sw-hub-scrolly-steps">{step_html}</ol>
    <div class="sw-hub-scrolly-pin">
  <article class="ledger" aria-labelledby="ledger-title" data-ledger>
    <header><h3 id="ledger-title">{e(L["loan"])}</h3><span>{e(L["borrower"])} <b>A. Okafor</b></span></header>
    <ol>
      {rows}
    </ol>
    <footer><span class="pill pill-success">{e(L["closed"])}</span> {e(L["footer"])}</footer>
  </article>
  <p class="more"><a class="text-link" href="/platform/inventory/">{e(L["link"])}{icon("arrow-right", 18)}</a></p>
    </div>
  </div>
</div></section>'''


def explorer(T):
    """Areas explorer: a tab per area, its panel wipes in (design/motion/page-enter `sw-hub-area-panel`)."""
    X = T["explorer"]
    tabs = "".join(f'<button type="button" role="tab" id="tab-{a["slug"]}" aria-controls="panel-{a["slug"]}" aria-selected="{str(i == 0).lower()}"'
                   f' tabindex="{0 if i == 0 else -1}"><span class="dot {AREA_DOTS[i % len(AREA_DOTS)]}" aria-hidden="true"></span>{e(x["name"])}</button>'
                   for i, (a, x) in enumerate(zip(AREAS, X["areas"])))
    panels = []
    for a, x in zip(AREAS, X["areas"]):
        mods = a.get("modules", [])[:6]
        links = "".join(f'<li><a href="/platform/{a["slug"]}/{m["slug"]}/">{e(n)}</a></li>' for m, n in zip(mods, x["modules"]))
        panels.append(f'<div class="sw-hub-area-panel area-panel" role="tabpanel" id="panel-{a["slug"]}" aria-labelledby="tab-{a["slug"]}">'
                      f'<div><h3>{e(x["name"])}</h3><p class="para">{e(x["definition"])}</p>{b.checklist(x["items"])}'
                      f'<p class="more"><a class="btn btn-primary" href="/platform/{a["slug"]}/">{e(X["explore"].replace("{name}", x["name"]))}{icon("arrow-right", 18)}</a></p></div>'
                      + (f'<div><p class=small-title>{e(X["modules"])}</p><ul class=panel-links>{links}</ul></div>' if links else "") + '</div>')
    return f'''<section id="areas" class="section" aria-labelledby="areas-title"><div class="wrap" data-reveal>
  <div class="section-head"><p class="eyebrow">{e(X["eyebrow"])}</p><h2 id="areas-title">{e(X["title"])}</h2>
    <p class="para">{e(X["intro"])}</p></div>
  <div class="explorer" data-explorer><div class="explorer-tabs" role="tablist" aria-label="{e(X["tabs"])}">{tabs}</div>{"".join(panels)}</div>
  <p class="more"><a class="text-link" href="/platform/modules/">{e(X["all"])}{icon("arrow-right", 18)}</a></p>
</div></section>'''


def picker(T):
    P = T["picker"]
    areas = [("inventory", True), ("machines", True), ("events", False), ("bookings", False)]
    addons = [("membership", True), ("payments", False), ("reports", True), ("chat", False)]
    later = ["/platform/shop/", "/platform/membership/presence-check-in/", "/platform/payments/donations-and-sponsors/"]
    def box(key, label, small, on, cls="area"):
        return (f'<label class="{cls}"><span class="aname">{e(label)}<small>{e(small)}</small></span>'
                f'<input type="checkbox" data-area="{key}" data-label="{e(label)}"{" checked" if on else ""}></label>')
    presets = ["inventory,membership,reports", "inventory,machines,events,membership,reports", "events,reports", "bookings,reports"]
    return f'''<section id="install" class="section" aria-labelledby="install-title"><div class="wrap" data-reveal>
  <div class="section-head"><p class="eyebrow">{e(P["eyebrow"])}</p><h2 id="install-title">{e(P["title"])}</h2>
    <p class="para">{e(P["intro"])}</p></div>
  <div class="picker-grid">
    <div class="picker">
      <div class="segmented" role="group" aria-label="{e(P["start_from"])}">{"".join(f'<button type="button" data-preset="{v}">{e(t)}</button>' for t, v in zip(P["presets"], presets))}</div>
      <fieldset class="areas"><legend class="small-title">{e(P["areas_legend"])}</legend>{"".join(box(k, l, s, on) for (k, on), (l, s) in zip(areas, P["areas"]))}</fieldset>
      <fieldset class="areas"><legend class="small-title">{e(P["addons_legend"])}</legend>{"".join(box(k, l, s, on, cls="area addon") for (k, on), (l, s) in zip(addons, P["addons"]))}</fieldset>
      <div class="areas"><h3 class="small-title" id="after-install">{e(P["after"])}</h3>
        <ul class="area-links" aria-labelledby="after-install">{"".join(f'<li><a class="area" href="{h}"><span class="aname">{e(t)}<small>{e(s)}</small></span>{icon("arrow-right", 18)}</a></li>' for h, (t, s) in zip(later, P["later"]))}</ul></div>
      <p class="note">{e(P["note"])}</p>
    </div>
    <div class="stage">
      <div class="terminal">
        <div class="terminal-bar"><span>{e(P["terminal"])}</span><button class="copy" type="button" data-copy-text="{e(HUB["install"])}">{icon("copy", 16)}<span>{e(P["copy"])}</span></button></div>
        <pre class="transcript"><code><span class="prompt" aria-hidden="true">$ </span>curl -fsSL \\
    https://raw.githubusercontent.com/SpaceWorks-Labs/SpaceWorks/main/install.sh \\
    | bash</code>
<span class="out">Deployment summary</span>
<span class="out" data-summary>  Areas: inventory,machines,membership,reports; edition: makerspace</span></pre>
        <form class="terminal-prompt" data-terminal-form hidden><label class="sr-only" for="terminal-command">{e(P["command_label"])}</label>
          <span class="prompt" aria-hidden="true">$</span><input id="terminal-command" type="text" autocomplete="off" autocapitalize="none" spellcheck="false" enterkeyhint="send"></form>
        <p class="terminal-response" data-terminal-response role="status"></p>
      </div>
      <p class="note">{e(P["server"])} <a href="{gh(HUB["repo"], "blob/main/install.sh")}">{e(P["read"])}</a></p>
    </div>
  </div>
</div></section>'''


def sections(T, lang="en", hero_over=None, faq_items=None):
    """Every landing section in order, keyed by id, so country pages can slot their own sections between them."""
    ui, more = T["ui"], T["ui"]["read_more"]
    pl = lambda s: pill(s, ui["pills"])
    A = T["apps"]
    app_rows = [{"href": f"/{p['slug']}/", "title": p["name"], "text": t, "tag": pl(p["status"]), "meta": A["version"].replace("{v}", p["version"])}
                for p, t in zip(PRODUCTS, A["cards"])]
    if MOBILE:
        app_rows.append({"href": "/mobile/", "title": MOBILE["name"] if lang == "en" else T["mobile"]["name"], "text": T["mobile"]["definition"],
                         "tag": pl("in development"), "meta": A["mobile_meta"]})
    H = T["hardware"]
    hw = b.cards([{"href": f"/hardware/{i['slug']}/", "title": n, "text": t, "tag": pl(i["status"])} for i, (n, t) in zip(HARDWARE["items"][:6], H["cards"])], "cards-3", more)
    E = T["ecosystem"]
    eco = f'''<div class="eco-map" aria-label="{e(E["aria"])}">
  <div class="eco-core"><p class="eyebrow">{e(E["core_eyebrow"])}</p><h3>{e(E["core_title"])}</h3><p>{e(E["core_text"])}</p>
    <ul class="chips">{"".join(f"<li>{e(c)}</li>" for c in E["chips"])}</ul></div>
  <div class="eco-side"><p class="eyebrow">{e(E["apps_eyebrow"])}</p><h3>{e(E["apps_title"])}</h3><p>{e(E["apps_text"])}</p></div>
  <div class="eco-side"><p class="eyebrow">{e(E["hw_eyebrow"])}</p><h3>{e(E["hw_title"])}</h3><p>{e(E["hw_text"])}</p></div>
</div>'''
    F = T["foundations"]
    found = '<div class="tiles">' + "".join(f'<div class="tile"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in F["tiles"]) + "</div>"
    M = T["mobile"]
    mobile = b.section("mobile", M["title"], (
        f'<div class="mobile-one"><div><span class="pill pill-info">{e(ui["pills"]["in development"])}</span><h3>{e(M["name"])}</h3>'
        f'<p class="para">{e(M["definition"])}</p><p class="more">{b.btn(M["about"], "/mobile/")}</p></div>'
        f'<ul class="mobile-feats">' + "".join(f'<li><a href="/mobile/{f["slug"]}/"><strong>{e(n)}</strong><span>{e(d)}</span></a></li>' for f, (n, d) in zip(MOBILE["features"], M["features"])) + "</ul></div>"),
        eyebrow=M["eyebrow"], alt=True) if MOBILE else ""
    B = T["built_in"]
    built_hrefs = ["/platform/events/ticketing/", "/platform/events/hackathons/", "/platform/events/certificates-and-badges/", "/platform/membership/member-cards/",
                   "/platform/membership/wallet-passes/", "/platform/notifications/", "/platform/operations/sign-in-and-security/",
                   "/platform/membership/member-profiles/", "/platform/payments/donations-and-sponsors/"]
    built_in = b.section("built-in", B["title"], b.cards([{"href": h, "title": t, "text": d} for h, (t, d) in zip(built_hrefs, B["cards"])], "cards-3", more),
                         eyebrow=B["eyebrow"], intro=B["intro"])
    Ln = T["learn"]
    learn_meta = [("/docs/", "teal"), ("/guides/makerspace-management-software/", "sky"), ("/compare/", "orange"), ("/design-system/", "citron")]
    names = {c["slug"]: c["name"] for c in load("categories.json")["categories"]}
    compared = "".join(f'<a class="text-link" href="/compare/{s}/">{e(names[s])} compared{icon("arrow-right", 18)}</a>' for s in HOME_COMPARISONS)
    compared = f'<p class="more link-row">{compared}</p>' if lang == "en" else ""
    learn = b.section("learn", Ln["title"], b.cards([{"href": h, "title": t, "text": d, "tone": tone} for (h, tone), (t, d) in zip(learn_meta, Ln["cards"])], "cards-3", more) + compared,
                      eyebrow=Ln["eyebrow"])
    S = T["story"]
    story = b.section("story", S["title"],
                      '<blockquote class="story story-short">' + "".join(f"<p>{e(q)}</p>" for q in S["quote"]) + f'<footer>{e(S["by"])}</footer></blockquote>'
                      f'<p class="more"><a class="text-link" href="/about/">{e(S["link"])}{icon("arrow-right", 18)}</a></p>', eyebrow=S["eyebrow"], alt=True)
    Q = T["faq"]
    faqs = faq_items if faq_items is not None else [{"q": q, "a": a} for q, a in Q["items"]]
    return {"hero": hero(T, lang, hero_over), "what": summary(T, lang), "deployed": deployments(T, lang), "lending": ledger(T), "areas": explorer(T),
            "built-in": built_in, "install": picker(T),
            "ecosystem": b.section("ecosystem", E["title"], eco + f'<p class="more"><a class="text-link" href="/ecosystem/">{e(E["link"])}{icon("arrow-right", 18)}</a></p>', eyebrow=E["eyebrow"], alt=True),
            "apps": b.section("apps", A["title"], b.cards(app_rows, "cards-3", more), eyebrow=A["eyebrow"], intro=A["intro"]),
            "hardware": b.section("hardware", H["title"], hw + f'<p class="more"><a class="text-link" href="/hardware/universal-device-adapters/">{e(H["adapters"])}{icon("arrow-right", 18)}</a> <a class="text-link" href="/hardware/">{e(H["all"])}{icon("arrow-right", 18)}</a></p>', eyebrow=H["eyebrow"], alt=True,
                                  intro=H["intro"]),
            "mobile": mobile, "foundations": b.section("foundations", F["title"], found, eyebrow=F["eyebrow"]), "learn": learn, "story": story,
            "faq": b.section("faq", Q["title"], b.faq(faqs), eyebrow=Q["eyebrow"], alt=True)}


def faq_items(T):
    return [{"q": q, "a": a} for q, a in T["faq"]["items"]]


def home():
    T = strings("en")
    s = sections(T)
    page = Page(path="", title="Space Works: open-source makerspace management software",
                description="Free, open-source, self-hosted makerspace software: QR tool lending, machines and 3D printing, events, bookings, memberships, a shop and hardware.",
                body="\n".join(s[k] for k in ORDER), body_class="home", styles=["/assets/box-open.css"], splash=True, alternates=alternates(),
                lastmod=max("2026-12-24", SITE["updated"]))  # the day the home page last changed
    page.graph = [hub_node(), schema.item_list(page.url + "#apps", "Space Works apps", [(p["name"], f"{p['slug']}/") for p in PRODUCTS]),
                  schema.faq(faq_items(T), page.url)]
    return page
