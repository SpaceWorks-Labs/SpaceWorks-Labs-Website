"""Localised landing pages (/es/, /de/, /ja/ …): one complete page per language from content/i18n.json, written in that
language from header to footer, linked to the English home and to each other by reciprocal hreflang. The docs, guides
and module pages stay in English and the pages say so."""
from . import schema
from .content import LANGS
from .core import SITE, URL, load, Page

HUB = SITE["hub"]
COUNTRIES = load("countries.json")


def world_text(key):
    """World-page copy with the live counts, so "{pages} local pages in {languages} languages" never goes stale."""
    pages = COUNTRIES["pages"]
    return COUNTRIES["languages"]["en"][key].replace("{pages}", str(len(pages))).replace("{languages}", str(len({p["lang"] for p in pages})))


def country_path(p):
    return f'makerspace-software/{p["slug"]}/' if p["lang"] == "en" else f'{p["lang"]}/{p["slug"]}/'


def alternates():
    """One cluster: the English home, every language landing page and every country page (pages_countries)."""
    return {"en": URL, **{l["hreflang"]: f'{URL}{l["code"]}/' for l in LANGS},
            **{p["hreflang"]: URL + country_path(p) for p in COUNTRIES["pages"]}, "x-default": URL}


def ui(t):
    """The chrome of a localised page: header, footer and labels in the page's language."""
    return {**t["ui"], **{k: t[k] for k in ("closing_phrase", "closing_title", "cta", "cta2", "foot_tagline", "foot_about", "made_by")},
            "root": f'/{t["code"]}/'}


def landing(t):
    """The English home page, section for section, in the page's language (content/home/<code>.json)."""
    from . import pages_countries as countries, pages_home as home
    from .home_strings import strings
    T = strings(t["code"])
    sec = home.sections(T, t["code"])
    body = [sec[k] for k in home.ORDER] + [countries.landing_links(t["code"])]
    page = Page(path=f'{t["code"]}/', title=t["title"], description=t["description"], body="\n".join(body), lang=t["hreflang"],
                locale=t["locale"], alternates=alternates(), ui=ui(t), body_class="home intl", styles=["/assets/box-open.css"])
    from .pages_platform import NODE_ID
    # One software entity site-wide: the localised description and audience attach to the platform's @id.
    app = schema.software(NODE_ID, "Space Works", T["summary"]["definition"], URL + "platform/", category=t["keywords"][0],
                          version=HUB["version"], repo=HUB["repo"], features=[a["name"] for a in T["explorer"]["areas"]], keywords=t["keywords"])
    app |= {"alternateName": "SpaceWorks", "inLanguage": "en",
            "audience": [{"@type": "Audience", "audienceType": w} for w in t["who"]]}
    page.graph = [app, schema.faq(home.faq_items(T), page.url)]
    return page


def all_pages():
    return [landing(l) for l in LANGS]
