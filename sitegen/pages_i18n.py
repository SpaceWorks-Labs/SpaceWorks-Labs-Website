"""Localised landing pages (/es/, /de/, /ja/ …): one complete page per language from content/i18n.json, written in that
language from header to footer, linked to the English home and to each other by reciprocal hreflang. The docs, guides
and module pages stay in English and the pages say so."""
from . import blocks as b, schema
from .content import LANGS
from .core import SITE, URL, e, load, Page

HUB = SITE["hub"]
AREA_SLUGS = ["inventory", "machines", "events", "bookings", "membership", "shop"]
COUNTRIES = load("countries.json")


def country_path(p):
    return f'makerspace-software/{p["slug"]}/' if p["lang"] == "en" else f'{p["lang"]}/{p["slug"]}/'


def alternates():
    """One cluster: the English home, every language landing page and every country page (pages_countries)."""
    return {"en": URL, **{l["hreflang"]: f'{URL}{l["code"]}/' for l in LANGS},
            **{p["hreflang"]: URL + country_path(p) for p in COUNTRIES["pages"]}, "x-default": URL}


def landing(t):
    from . import pages_countries as countries
    areas = '<div class="cards sw-stagger cards-3">' + "".join(
        f'<a class="card" data-tone="{b.TONES[i % len(b.TONES)]}" href="/platform/{slug}/" hreflang="en"><h3>{e(name)}</h3><p>{e(text)}</p></a>'
        for i, (slug, (name, text)) in enumerate(zip(AREA_SLUGS, t["areas"]))) + "</div>"
    who = '<ul class="chips">' + "".join(f"<li>{e(w)}</li>" for w in t["who"]) + "</ul>"
    why = '<div class="tiles">' + "".join(f'<div class="tile"><h3>{e(h)}</h3><p>{e(d)}</p></div>' for h, d in t["why"]) + "</div>"
    install = b.terminal(HUB["install"], t["ui"]["terminal"], t["ui"]["copy"]) + f'<p class="note">{e(t["ui"]["docs_note"])}</p>'
    faqs = [{"q": q, "a": a} for q, a in t["faq"]]
    actions = b.btn(t["cta"], "#install", "emphasis") + b.btn(t["cta2"], "/docs/", "neutral")
    body = [b.hero(f'{t["h1"]} {t["h1b"]}', t["lead"], eyebrow=t["eyebrow"], para=t["note"], actions=actions),
            b.section("what", t["what_title"], f'<p class="lead answer">{e(t["definition"])}</p>', eyebrow=t["what_eyebrow"]),
            b.section("areas", t["areas_title"], areas, eyebrow=t["areas_eyebrow"], alt=True),
            b.section("who", t["who_title"], who),
            b.section("foundations", t["why_title"], why, alt=True),
            b.section("install", t["install_title"], install, intro=t["install_intro"]),
            b.section("faq", t["faq_title"], b.faq(faqs), alt=True),
            countries.landing_links(t["code"])]
    ui = {**t["ui"], **{k: t[k] for k in ("closing_phrase", "closing_title", "cta", "cta2", "foot_tagline", "foot_about", "made_by")},
          "root": f'/{t["code"]}/'}
    page = Page(path=f'{t["code"]}/', title=t["title"], description=t["description"], body="\n".join(body), lang=t["hreflang"],
                locale=t["locale"], alternates=alternates(), ui=ui, body_class="intl")
    app = schema.software(page.url + "#software", "Space Works", t["definition"], page.url, category=t["keywords"][0],
                          version=HUB["version"], repo=HUB["repo"], features=[n for n, _ in t["areas"]], keywords=t["keywords"])
    app |= {"alternateName": "SpaceWorks", "inLanguage": t["hreflang"], "sameAs": URL + "platform/",
            "audience": [{"@type": "Audience", "audienceType": w} for w in t["who"]]}
    page.graph = [app, schema.faq(faqs, page.url)]
    return page


def all_pages():
    return [landing(l) for l in LANGS]
