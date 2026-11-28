"""Country pages: Space Works for the makerspaces of one country, in that country's language (/de/oesterreich/,
/es/mexico/, /makerspace-software/united-states/), plus the worldwide page listing every country with makerspaces.
Each country page is a regional version of the landing page, so all of them share one reciprocal hreflang cluster
with the English home and the language landing pages (pages_i18n.alternates). Copy lives in content/countries.json."""
from . import blocks as b, schema
from .content import LANGS
from .core import SITE, e, title_case, Page
from .icons import icon
from .pages_i18n import COUNTRIES, alternates, country_path

HUB = SITE["hub"]
BY_LANG = {l["code"]: l for l in LANGS}
WORLD = "makerspace-software/"


def strings(lang):
    s = COUNTRIES["languages"][lang]
    return s | {"features": HUB["features"]} if lang == "en" else s


def country(code):
    return next(c for c in COUNTRIES["countries"] if c["code"] == code)


def ui(p):
    """English pages keep the English chrome; localised pages reuse their language's landing-page chrome."""
    if p["lang"] == "en":
        return {}
    t = BY_LANG[p["lang"]]
    return {**t["ui"], **{k: t[k] for k in ("closing_phrase", "closing_title", "cta", "cta2", "foot_tagline", "foot_about", "made_by")},
            "root": f'/{t["code"]}/', "crumb": "Space Works", "crumbs": strings(p["lang"])["crumbs"]}


def ext(name, url):
    return f'<a href="{e(url)}" rel="noopener">{e(name)}{icon("arrow-up-right", 16)}</a>'


def more_link(s, lang):
    return (f'<p class="more"><a class="text-link" href="/platform/"{"" if lang == "en" else " hreflang=en"}>'
            f'{e(s["platform_link"])}{icon("arrow-right", 18)}</a></p>')


def others(p):
    """Visible links to the other country pages in the same language, then to the worldwide page."""
    rows = sorted((q for q in COUNTRIES["pages"] if q is not p and q["lang"] == p["lang"]), key=lambda q: q["name"])
    links = "".join(f'<li><a href="/{country_path(q)}" hreflang="{q["hreflang"]}">{e(q["name"])}</a></li>' for q in rows)
    s = strings(p["lang"])
    return ((f'<ul class="area-chips">{links}</ul>' if links else "") + f'<p class="more"><a class="text-link" href="/{WORLD}"'
            f'{"" if p["lang"] == "en" else " hreflang=en"}>{e(s["world_link"])}{icon("arrow-right", 18)}</a></p>')


def country_page(p):
    s, c, lang = strings(p["lang"]), country(p["country"]), p["lang"]
    t = None if lang == "en" else BY_LANG[lang]
    labels = s["labels"]
    facts = (b.facts([(labels[k], e(p["facts"][k])) for k in ("currency", "tax", "online", "desk", "time", "data", "language")])
             + f'<p class="note"><time datetime="{COUNTRIES["updated"]}">{e(s["updated"])}</time></p>')
    eco = (f'<p class="para wide answer">{e(p["context"])}</p><ul class="checklist">' + "".join(f'<li>{icon("check", 20, "icon tick")}<span><strong>{ext(x["name"], x["url"])}</strong> {e(x["what"])}</span></li>'
                                              for x in p["ecosystem"]) + "</ul>" + f'<p class="note">{e(s["eco_note"])}</p>')
    who = '<ul class="chips">' + "".join(f"<li>{e(w)}</li>" for w in p["who"]) + "</ul>"
    install = (b.terminal(HUB["install"]) if lang == "en" else
               b.terminal(HUB["install"], t["ui"]["terminal"], t["ui"]["copy"]) + f'<p class="note">{e(t["ui"]["docs_note"])}</p>')
    faqs = [{"q": q, "a": a} for q, a in p["faq"]]
    cta, cta2 = (s["cta"], s["cta2"]) if lang == "en" else (t["cta"], t["cta2"])
    actions = b.btn(cta, "#install", "emphasis") + b.btn(cta2, "/docs/", "neutral")
    body = [b.hero(p["h1"], p["lead"], eyebrow=p["eyebrow"], para=p["note"], actions=actions),
            b.section("local", s["facts_title"], facts, eyebrow=p["name"], intro=p["facts_intro"]),
            b.section("features", s["features_title"], b.tiles_list(s["features"]) + more_link(s, lang), eyebrow=s["features_eyebrow"], alt=True),
            b.section("scene", p["eco_title"], eco, eyebrow=s["eco_eyebrow"]),
            b.section("who", s["who_title"], who, alt=True),
            b.section("install", s["install_title"] if lang == "en" else t["install_title"], install,
                      intro=s["install_intro"] if lang == "en" else t["install_intro"]),
            b.section("faq", s["faq_title"], b.faq(faqs), alt=True),
            b.section("countries", s["others_title"], others(p))]
    path = country_path(p)
    crumbs = ([(s["world_crumb"], WORLD)] if lang == "en" else []) + [(p["name"], path)]
    page = Page(path=path, title=title_case(p["title"]) if lang == "en" else p["title"], description=p["description"],
                body="\n".join(body), crumbs=crumbs, lang=p["hreflang"], locale=p["locale"], alternates=alternates(), ui=ui(p),
                lastmod=COUNTRIES["updated"])
    app = schema.software(page.url + "#software", "Space Works", p["lead"], page.url, category=p["keywords"][0], version=HUB["version"],
                          repo=HUB["repo"], features=s["features"], keywords=p["keywords"])
    app |= {"alternateName": "SpaceWorks", "inLanguage": p["hreflang"],
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": c["currency"], "eligibleRegion": {"@type": "Country", "name": c["name"]}},
            "areaServed": {"@type": "Country", "name": c["name"], "identifier": c["code"]},
            "audience": [{"@type": "Audience", "audienceType": w, "geographicArea": {"@type": "Country", "name": c["name"]}} for w in p["who"]]}
    page.graph = [app, schema.faq(faqs, page.url)]
    return page


def world():
    s, src = strings("en"), COUNTRIES["source"]
    pages_for = {}
    for p in COUNTRIES["pages"]:
        pages_for.setdefault(p["country"], []).append(p)
    stripe = {"yes": "Stripe and desk payments", "preview": "Stripe (preview) and desk payments", "extended": "Stripe (extended network) and desk payments",
              "check": "Desk payments; check Stripe for this territory", "no": "Desk payments (Stripe not available)"}
    regions = sorted({c["region"] for c in COUNTRIES["countries"]})
    rows = []
    for region in regions:
        for c in sorted((c for c in COUNTRIES["countries"] if c["region"] == region), key=lambda c: c["name"]):
            links = ", ".join(f'<a href="/{country_path(p)}" hreflang="{p["hreflang"]}">{e(p["name"])}</a>' for p in pages_for.get(c["code"], []))
            rows.append(f'<tr><th scope="row">{e(c["name"])}</th><td>{e(region)}</td><td>{e(c["currency"])}</td><td>{e(stripe[c["stripe"]])}</td><td>{links or "Worldwide page"}</td></tr>')
    table = ('<div class="table-wrap"><table class="table"><thead><tr><th scope="col">Country</th><th scope="col">Region</th>'
             '<th scope="col">Currency</th><th scope="col">Payments in Space Works</th><th scope="col">Local page</th></tr></thead>'
             f'<tbody>{"".join(rows)}</tbody></table></div>'
             f'<p class="note">Countries from the <a href="{e(src["url"])}" rel="noopener">{e(src["name"])}</a>, as of {e(COUNTRIES["updated"])}. '
             f'Stripe availability from <a href="https://stripe.com/global" rel="noopener">stripe.com/global</a>, checked {e(COUNTRIES["stripe_checked"])}. '
             'Desk payments (cash, bank transfer, card terminal) work everywhere, with a numbered receipt for every payment.</p>')
    local = COUNTRIES["pages"]
    cards = b.cards([{"href": "/" + country_path(p), "title": p["name"], "text": p["description"], "meta": "English" if p["lang"] == "en" else BY_LANG[p["lang"]]["name"]}
                     for p in sorted(local, key=lambda p: (p["lang"] != "en", p["lang"], p["name"]))], "cards-3")
    faqs = [{"q": q, "a": a} for q, a in s["world_faq"]]
    body = [b.hero(s["world_h1"], s["world_lead"], eyebrow=s["world_eyebrow"], para=s["world_note"],
                   actions=b.btn("Set up your space", "#install", "emphasis") + b.btn("Read the docs", "/docs/", "neutral")),
            b.section("pages", "Space Works in your country and language", cards, eyebrow=f"{len(local)} local pages"),
            b.section("countries", f'Every country with makerspaces: {len(COUNTRIES["countries"])}', table, eyebrow="Worldwide", alt=True,
                      intro="Space Works is self-hosted, so it runs in any country: you choose the server, the currency, the tax and the time zone."),
            b.section("features", s["features_title"], b.tiles_list(s["features"]), eyebrow=s["features_eyebrow"]),
            b.section("install", s["install_title"], b.terminal(HUB["install"]), intro=s["install_intro"], alt=True),
            b.section("faq", s["faq_title"], b.faq(faqs))]
    page = Page(path=WORLD, title=s["world_title"], description=s["world_description"], body="\n".join(body),
                crumbs=[(s["world_crumb"], WORLD)], lastmod=COUNTRIES["updated"])
    listed = [(p["name"], country_path(p)) for p in local]
    app = schema.software(page.url + "#software", "Space Works", s["world_lead"], page.url, category="Makerspace management software",
                          version=HUB["version"], repo=HUB["repo"], features=s["features"])
    app |= {"alternateName": "SpaceWorks", "areaServed": [{"@type": "Country", "name": c["name"], "identifier": c["code"]} for c in COUNTRIES["countries"]]}
    page.graph = [app, schema.item_list(page.url + "#countries", "Space Works country pages", listed), schema.faq(faqs, page.url)]
    return page


def landing_links(code):
    """The block a language landing page shows for its own country pages; empty when the language has none."""
    rows = [p for p in COUNTRIES["pages"] if p["lang"] == code]
    if not rows:
        return ""
    s = strings(code)
    links = "".join(f'<li><a href="/{country_path(p)}">{e(p["name"])}</a></li>' for p in rows)
    return b.section("countries", s["landing_title"], f'<ul class="area-chips">{links}</ul>', eyebrow=s["landing_eyebrow"])


def all_pages():
    return [world()] + [country_page(p) for p in COUNTRIES["pages"]]
