"""Comparison pages: a hub with a feature matrix and one fair, sourced page per competitor."""
from . import blocks as b, schema
from .core import CONTENT, SITE, URL, e, load, Page
from .icons import icon
from .pages_platform import hub_node

MARK = {"yes": ("Yes", "pill-success"), "no": ("No", "pill-neutral"), "partial": ("Partly", "pill-warn"), "unknown": ("Not stated", "pill-neutral")}


def data():
    if not (CONTENT / "compare.json").exists():
        return None
    d = load("compare.json")
    if (CONTENT / "compare-extra.json").exists():
        extra = load("compare-extra.json")["competitors"]
        known = {c["slug"] for c in d["competitors"]}
        for c in extra:
            if c["slug"] not in known:
                d["competitors"].append(c)
                d["hub"]["matrix"]["values"][c["name"]] = c.get("matrix", ["unknown"] * len(d["hub"]["matrix"]["features"]))
    return d


def cell(value):
    key, _, note = str(value).partition("|")
    label, cls = MARK.get(key.strip().lower(), (key.strip() or "Not stated", "pill-neutral"))
    return f'<span class="pill {cls}">{e(label)}</span>' + (f'<small class="cell-note">{e(note.strip())}</small>' if note.strip() else "")


def path(c):
    return f"compare/{c['slug']}-alternative/"


def matrix(d, names):
    feats, values = d["hub"]["matrix"]["features"], d["hub"]["matrix"]["values"]
    head = "".join(f'<th scope="col">{e(n)}</th>' for n in names)
    rows = "".join(f'<tr><th scope="row">{e(f)}</th>' + "".join(f"<td>{cell((values.get(n) or ['unknown'] * len(feats))[i])}</td>" for n in names) + "</tr>"
                   for i, f in enumerate(feats))
    return f'<div class="table-wrap"><table class="table table-matrix"><thead><tr><th scope="col">Feature</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'


def hub_page(d):
    h, cs = d["hub"], d["competitors"]
    names = ["Space Works"] + [c["name"] for c in cs]
    cards = b.cards([{"href": f"/{path(c)}", "title": f"Space Works vs {c['name']}", "text": c["summary"], "meta": c["category"]} for c in cs], "cards-3")
    body = [b.hero(h["h1"], h["definition"], eyebrow="Compare makerspace software", para=h.get("summary", ""),
                   actions=b.btn("Install Space Works", "/platform/#install") + b.btn("See every module", "/platform/modules/", "neutral")),
            f'<div class="wrap note-wrap">{b.callout(e(h["method"]) + f" Last checked {e(d["updated"])}.", "info")}</div>',
            b.section("matrix", "Makerspace software, feature by feature", matrix(d, names), eyebrow="Comparison table",
                      intro="Taken from each product's own website. Not stated means the official site does not make it clear."),
            b.section("pages", "Read each comparison", cards, eyebrow="Side by side", alt=True),
            b.section("faq", "Comparing makerspace software: questions and answers", b.faq(h["faqs"]), eyebrow="FAQ")]
    page = Page(path="compare/", title=h["title"], description=h["description"], body="\n".join(body), crumbs=[("Compare", "compare/")])
    page.graph = [hub_node(), schema.item_list(page.url + "#comparisons", "Makerspace software comparisons", [(f"Space Works vs {c['name']}", path(c)) for c in cs]),
                  schema.faq(h["faqs"], page.url)]
    return page


def competitor_page(d, c):
    p = c["page"]
    title = p["title"] if len(p["title"]) > 44 or len(p["title"] + " | Space Works") > 60 else p["title"] + " | Space Works"
    glance = b.facts([("What it is", e(c["category"])), ("Pricing", f'{e(c["pricing"])} <a href="{e(c["pricing_source"])}">(source, {e(d["updated"])})</a>' if c.get("pricing_source") else e(c["pricing"])),
                      ("Open source", "Yes" if c.get("open_source") else "No"), ("Self-hosted", "Yes" if c.get("self_hosted") else "No"),
                      ("Best for", e(c["best_for"])), ("Website", f'<a href="{e(c["url"])}" rel="nofollow">{e(c["url"])}</a>')])
    secs = "".join(f'<section class="guide-sec" aria-labelledby="s-{i}"><h2 id="s-{i}">{e(s["heading"])}</h2><p class="para">{e(s["body"])}</p></section>'
                   for i, s in enumerate(p["sections"]))
    lists = (f'<div class="two-col"><div class="panel"><h3>Where {e(c["name"])} is strong</h3>{b.checklist(c["strengths"])}</div>'
             f'<div class="panel"><h3>How Space Works differs</h3>{b.checklist(c["differences"])}</div></div>')
    others = [o for o in d["competitors"] if o is not c][:6]
    sources = "".join(f'<li><a href="{e(u)}" rel="nofollow">{e(u)}</a></li>' for u in c.get("sources", []))
    body = [b.hero(p["h1"], p["definition"], eyebrow=f"Space Works vs {c['name']}",
                   actions=b.btn("Install Space Works", "/platform/#install") + b.btn("Full comparison table", "/compare/#matrix", "neutral")),
            f'<section class="section section-tight" aria-label="{e(c["name"])} at a glance"><div class="wrap">{glance}</div></section>',
            b.section("glance", f"Space Works and {c['name']} side by side", matrix(d, ["Space Works", c["name"]]), eyebrow="Feature table"),
            f'<div class="wrap guide-body" data-reveal>{secs}</div>',
            b.section("honest", "Strengths and differences", lists, eyebrow="A fair view", alt=True),
            b.section("verdict", "The verdict", f'<p class="lead">{e(p["verdict"])}</p><p class="note">Written by the Space Works team about our own product; checked against {e(c["name"])}’s website on {e(d["updated"])}.</p>'
                      f'<ul class="source-list">{sources}</ul>', eyebrow="Our view"),
            b.section("faq", f"Space Works vs {c['name']}: questions and answers", b.faq(p["faqs"]), eyebrow="FAQ", alt=True),
            b.section("more", "Other comparisons", b.cards([{"href": f"/{path(o)}", "title": f"Space Works vs {o['name']}", "text": o["summary"]} for o in others]), eyebrow="Compare")]
    page = Page(path=path(c), title=title, description=p["description"], body="\n".join(body), lastmod=d["updated"],
                crumbs=[("Compare", "compare/"), (c["name"], path(c))])
    page.graph = [hub_node(), schema.faq(p["faqs"], page.url),
                  {"@type": "SoftwareApplication", "@id": page.url + "#competitor", "name": c["name"], "url": c["url"], "applicationCategory": "BusinessApplication",
                   "applicationSubCategory": c["category"]}]
    return page


def all_pages():
    d = data()
    return [] if not d else [hub_page(d)] + [competitor_page(d, c) for c in d["competitors"]]
