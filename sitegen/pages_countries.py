"""Country pages: Space Works for the makerspaces of one country, in that country's language (/de/oesterreich/,
/es/mexico/, /makerspace-software/united-states/), plus the worldwide page listing every country with makerspaces.
Each country page carries only its country's material plus one short overview linking to the language home page, and
all of them share one reciprocal hreflang cluster with the English home and the language landing pages
(pages_i18n.alternates). Copy lives in content/countries.json."""
from . import blocks as b, schema
from .content import AREAS, LANGS
from .core import SITE, URL, e, title_case, Page
from .icons import icon
from . import home_strings, pages_home as home, pages_i18n
from .pages_i18n import COUNTRIES, alternates, country_path, world_text
from .pages_platform import NODE_ID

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
    return pages_i18n.ui(BY_LANG[p["lang"]]) | {"crumb": "Space Works", "crumbs": strings(p["lang"])["crumbs"]}


def ext(name, url):
    return f'<a href="{e(url)}" rel="noopener">{e(name)}{icon("arrow-up-right", 16)}</a>'


def others(p):
    """Visible links to the other country pages in the same language, then to the worldwide page."""
    rows = sorted((q for q in COUNTRIES["pages"] if q is not p and q["lang"] == p["lang"]), key=lambda q: q["name"])
    links = "".join(f'<li><a href="/{country_path(q)}" hreflang="{q["hreflang"]}">{e(q["name"])}</a></li>' for q in rows)
    s = strings(p["lang"])
    return ((f'<ul class="area-chips">{links}</ul>' if links else "") + f'<p class="more"><a class="text-link" href="/{WORLD}"'
            f'{"" if p["lang"] == "en" else " hreflang=en"}>{e(s["world_link"])}{icon("arrow-right", 18)}</a></p>')


def overview(p, T, s):
    """The one short platform section on a country page: the definition, the areas as links and the way to the full
    tour. The full product story lives once, on the language home page and /platform/, not on every country page."""
    lang = p["lang"]
    en = "" if lang == "en" else " hreflang=en"
    chips = "".join(f'<li><a href="/platform/{a["slug"]}/"{en}><span class="dot {home.AREA_DOTS[i % len(home.AREA_DOTS)]}" aria-hidden="true"></span>{e(x["name"])}</a></li>'
                    for i, (a, x) in enumerate(zip(AREAS, T["explorer"]["areas"])))
    root = "/" if lang == "en" else f"/{lang}/"
    label = ui(p).get("home", "Space Works home")
    links = (f'<p class="more link-row"><a class="text-link" href="{root}">{e(label)}{icon("arrow-right", 18)}</a> '
             f'<a class="text-link" href="/platform/"{en}>{e(s["platform_link"])}{icon("arrow-right", 18)}</a></p>')
    return b.section("overview", s["features_title"], f'<p class="para wide answer">{e(home.definition(T))}</p><ul class="area-chips">{chips}</ul>' + links,
                     eyebrow=s["features_eyebrow"])


def country_page(p):
    """Only what is specific to the country (hero, local facts, maker scene, questions, sibling links) plus one short
    overview that links to the language home page and /platform/. Country pages used to repeat the whole home page and
    were 85–91 % the same text as it and as each other, so search engines crawled them and left them out of the index."""
    s, c, lang = strings(p["lang"]), country(p["country"]), p["lang"]
    labels = s["labels"]
    local = ('<ul class="chips">' + "".join(f"<li>{e(w)}</li>" for w in p["who"]) + "</ul>"
             + b.facts([(labels[k], e(p["facts"][k])) for k in ("currency", "tax", "online", "desk", "time", "data", "language")])
             + f'<p class="note"><time datetime="{COUNTRIES["updated"]}">{e(s["updated"])}</time></p>')
    eco = (f'<p class="para wide answer">{e(p["context"])}</p><ul class="checklist">'
           + "".join(f'<li>{icon("check", 20, "icon tick")}<span><strong>{ext(x["name"], x["url"])}</strong> {e(x["what"])}</span></li>' for x in p["ecosystem"])
           + "</ul>" + f'<p class="note">{e(s["eco_note"])}</p>')
    T = home_strings.strings(lang)
    faqs = [{"q": q, "a": a} for q, a in p["faq"]]
    t = None if lang == "en" else BY_LANG[lang]
    root = "/" if lang == "en" else f"/{lang}/"
    actions = (b.btn(s["cta"] if lang == "en" else t["cta"], f"{root}#install", "emphasis")
               + b.btn(s["platform_link"], "/platform/", "neutral"))
    body = [b.hero(p["h1"], p["lead"], eyebrow=p["eyebrow"], para=p["note"], actions=actions),
            b.section("local", s["facts_title"], local, eyebrow=p["name"], intro=p["facts_intro"]),
            overview(p, T, s),
            b.section("scene", p["eco_title"], eco, eyebrow=s["eco_eyebrow"], alt=True),
            b.section("faq", s["faq_title"], b.faq(faqs)),
            b.section("countries", s["others_title"], others(p), alt=True)]
    path = country_path(p)
    crumbs = ([(s["world_crumb"], WORLD)] if lang == "en" else []) + [(p["name"], path)]
    page = Page(path=path, title=title_case(p["title"]) if lang == "en" else p["title"], description=p["description"],
                body="\n".join(body), crumbs=crumbs, lang=p["hreflang"], locale=p["locale"], alternates=alternates(), ui=ui(p),
                lastmod=COUNTRIES["updated"])
    # One software entity site-wide: the localised description, offer and audience attach to the platform's @id.
    app = schema.software(NODE_ID, "Space Works", p["lead"], URL + "platform/", category=p["keywords"][0], version=HUB["version"],
                          repo=HUB["repo"], features=s["features"], keywords=p["keywords"])
    app |= {"alternateName": "SpaceWorks", "inLanguage": "en",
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
             f'<p class="note">Countries from the <a href="{e(src["url"])}" rel="noopener">{e(src["name"])}</a>, as of {e(COUNTRIES["directory_checked"])}. '
             f'Stripe availability from <a href="https://stripe.com/global" rel="noopener">stripe.com/global</a>, checked {e(COUNTRIES["stripe_checked"])}. '
             'Desk payments (cash, bank transfer, card terminal) work everywhere, with a numbered receipt for every payment.</p>')
    local = COUNTRIES["pages"]
    cards = b.cards([{"href": "/" + country_path(p), "title": p["name"], "text": p["description"], "meta": "English" if p["lang"] == "en" else BY_LANG[p["lang"]]["name"]}
                     for p in sorted(local, key=lambda p: (p["lang"] != "en", p["lang"], p["name"]))], "cards-3")
    faqs = [{"q": q, "a": a} for q, a in s["world_faq"]]
    body = [b.hero(s["world_h1"], world_text("world_lead"), eyebrow=s["world_eyebrow"], para=s["world_note"],
                   actions=b.btn("Set up your space", "#install", "emphasis") + b.btn("Read the docs", "/docs/", "neutral")),
            b.section("pages", "Space Works in your country and language", cards, eyebrow=f"{len(local)} local pages"),
            b.section("countries", f'Every country with makerspaces: {len(COUNTRIES["countries"])}', table, eyebrow="Worldwide", alt=True,
                      intro="Space Works is self-hosted, so it runs in any country: you choose the server, the currency, the tax and the time zone."),
            b.section("features", s["features_title"], b.tiles_list(s["features"]), eyebrow=s["features_eyebrow"]),
            b.section("install", s["install_title"], b.terminal(HUB["install"]), intro=s["install_intro"], alt=True),
            b.section("faq", s["faq_title"], b.faq(faqs))]
    page = Page(path=WORLD, title=s["world_title"], description=world_text("world_description"), body="\n".join(body),
                crumbs=[(s["world_crumb"], WORLD)], lastmod=COUNTRIES["updated"])
    listed = [(p["name"], country_path(p)) for p in local]
    app = schema.software(NODE_ID, "Space Works", world_text("world_lead"), URL + "platform/", category="Makerspace management software",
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
