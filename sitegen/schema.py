"""Schema.org JSON-LD nodes. Every page carries Organization, WebSite and WebPage; builders add the rest."""
from .content import LANGS
from .core import SITE, URL, ORG_ID, LICENSE_URL, gh, Page

ORGANIZATION = {
    "@type": "Organization", "@id": ORG_ID, "name": "Space Works",
    "alternateName": ["SpaceWorks", "SpaceWorks Labs", "Space Works Labs"], "url": URL, "areaServed": "Worldwide",
    "logo": {"@type": "ImageObject", "url": URL + "brand/icon-512.png", "width": 512, "height": 512},
    "description": "Free, open-source, self-hosted software for makerspaces, fab labs, hackerspaces, tool libraries, school labs, hardware startups and personal workshops.",
    "sameAs": [SITE["org"], SITE["design"]],
    "knowsAbout": ["makerspace management", "fab lab software", "hackerspace software", "tool library software", "hardware lab inventory", "self-hosted software"],
    "founder": {"@id": URL + "#founder"},
    "foundingLocation": {"@id": URL + "#tinkerspace-kochi"},
}
FOUNDER = {"@type": "Person", "@id": URL + "#founder", "name": SITE["founder"]["name"], "url": SITE["founder"]["url"],
           "sameAs": [SITE["founder"]["url"], SITE["founder"]["github"]], "jobTitle": "Maker",
           "description": "The maker who made Space Works.",
           "knowsAbout": ["makerspace operations", "hardware inventory management", "self-hosted software"],
           "worksFor": {"@id": ORG_ID}, "homeLocation": {"@type": "Place", "name": "Kochi, Kerala, India"}}
TINKERHUB = {"@type": "NGO", "@id": URL + "#tinkerhub", "name": "TinkerHub", "url": SITE["tinkerhub"]["url"],
             "sameAs": [SITE["tinkerhub"]["github"]], "location": [{"@id": URL + "#tinkerspace-kochi"}, {"@id": URL + "#tinkerspace-calicut"}]}
TINKERSPACE = {"@type": "Place", "@id": URL + "#tinkerspace-kochi", "name": "TinkerSpace Kochi",
               "alternateName": ["TinkerSpace", "TinkerSpace Kalamassery"], "url": SITE["tinkerhub"]["tinkerspace"],
               "description": "TinkerHub's free, 24/7 open tech lab and hackerspace in Kalamassery, Kochi, described by The Hindu as Kerala's first "
                              "hackerspace. It uses Space Works for its inventory, tool lending and machine management.",
               "address": {"@type": "PostalAddress", "streetAddress": "Seaport-Airport Road, Thrikkakara", "addressLocality": "Kalamassery, Kochi",
                           "postalCode": "682022", "addressRegion": "Kerala", "addressCountry": "IN"},
               "containedInPlace": {"@type": "AdministrativeArea", "name": "Kerala, India"}}
WEBSITE = {"@type": "WebSite", "@id": URL + "#website", "url": URL, "name": "Space Works",
           "alternateName": ["SpaceWorks", "Space Works Labs", "spaceworkslabs.tech"], "inLanguage": ["en"] + [l["hreflang"] for l in LANGS],
           "publisher": {"@id": ORG_ID}}


def base_graph(page: Page):
    webpage = {"@type": "WebPage", "@id": page.url + "#webpage", "url": page.url, "name": page.title,
               "description": page.description, "isPartOf": {"@id": URL + "#website"}, "inLanguage": page.lang,
               "dateModified": page.lastmod, "publisher": {"@id": ORG_ID}}
    if page.crumbs:
        webpage["breadcrumb"] = {"@id": page.url + "#breadcrumb"}
    about = next((n["@id"] for n in page.graph if n.get("@type") in ("SoftwareApplication", "MobileApplication")), None)
    if about:
        webpage["about"] = {"@id": about}
    return [ORGANIZATION, FOUNDER, TINKERSPACE, WEBSITE, webpage]


def faq(items, page_url):
    return {"@type": "FAQPage", "@id": page_url + "#faq", "mainEntity": [
        {"@type": "Question", "name": i["q"], "acceptedAnswer": {"@type": "Answer", "text": i["a"]}} for i in items]}


def software(node_id, name, description, url, *, category, version=None, released=None, repo=None,
             features=(), mobile=False, os="Linux (Docker Compose)", keywords=()):
    app = {"@type": "MobileApplication" if mobile else "SoftwareApplication", "@id": node_id, "name": name,
           "description": description, "url": url, "applicationCategory": "BusinessApplication",
           "applicationSubCategory": category, "operatingSystem": os, "license": LICENSE_URL,
           "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
           "publisher": {"@id": ORG_ID}, "author": {"@id": ORG_ID}}
    if version:
        app["softwareVersion"] = version
    if released:
        app["datePublished"] = released
    if repo:
        app["downloadUrl"] = gh(repo, "releases")
        app["codeRepository"] = gh(repo)
    if features:
        app["featureList"] = list(features)[:20]
    if keywords:
        app["keywords"] = ", ".join(keywords)
    return app


def source_code(repo, languages, target_id):
    return {"@type": "SoftwareSourceCode", "@id": gh(repo) + "#source", "name": repo, "codeRepository": gh(repo),
            "license": LICENSE_URL, "programmingLanguage": languages, "targetProduct": {"@id": target_id},
            "author": {"@id": ORG_ID}}


def item_list(node_id, name, rows):
    return {"@type": "ItemList", "@id": node_id, "name": name, "itemListElement": [
        {"@type": "ListItem", "position": n, "name": t, "url": URL + p} for n, (t, p) in enumerate(rows, 1)]}


def article(page: Page, headline, section, repo_url, date):
    return {"@type": "TechArticle", "@id": page.url + "#article", "headline": headline[:110],
            "description": page.description, "url": page.url, "articleSection": section, "inLanguage": "en",
            "dateModified": date, "isBasedOn": repo_url, "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID},
            "mainEntityOfPage": {"@id": page.url + "#webpage"}}


def howto(page: Page, name, steps):
    return {"@type": "HowTo", "@id": page.url + "#howto", "name": name,
            "step": [{"@type": "HowToStep", "position": i, "text": s} for i, s in enumerate(steps, 1)]}
