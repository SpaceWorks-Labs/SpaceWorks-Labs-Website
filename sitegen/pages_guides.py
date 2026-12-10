"""Answer-first guides (pillar and use-case pages) and the design-system page."""
from . import blocks as b, schema
from .core import SITE, e, Page
from .crawl import guides
from .icons import icon
from .pages_platform import hub_node


def links(rows):
    if not rows:
        return ""
    return '<p class="link-row">' + "".join(
        f'<a class="text-link" href="{e(l["href"])}">{e(l["label"])}{icon("arrow-up-right" if l["href"].startswith("http") else "arrow-right", 16)}</a>'
        for l in rows) + "</p>"


def section_table(section):
    if "table" not in section:
        return ""
    head = "".join(f'<th scope="col">{e(label)}</th>' for label in section["table_head"])
    rows = "".join(
        f'<tr><th scope="row"><a class="text-link" href="{e(row["href"])}">{e(row["label"])}</a></th>'
        f'<td>{e(row["text"])}</td></tr>' for row in section["table"])
    return (f'<div class="table-wrap" tabindex="0" role="region" aria-label="{e(section["heading"])}">'
            f'<table class="table"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')


def guide_page(g, all_guides):
    by = {x["slug"]: x for x in all_guides}
    secs = "".join(
        f'<section class="guide-sec" aria-labelledby="s-{i}"><h2 id="s-{i}">{e(s["heading"])}</h2>'
        f'<p class="para">{e(s["body"])}</p>{section_table(s)}{links(s.get("links"))}</section>'
        for i, s in enumerate(g.get("sections", [])))
    rel = [by[r] for r in g.get("related", []) if r in by][:9]
    body = [b.hero(g["h1"], g["definition"], eyebrow="Guide", para=g.get("summary", ""),
                   actions=b.btn("Install Space Works", "/platform/#install") + b.btn("Explore the platform", "/platform/", "neutral")),
            f'<div class="wrap guide-body" data-reveal>{secs}</div>']
    if g.get("faqs"):
        body.append(b.section("faq", f"{g['name'].rstrip('?')}: questions and answers", b.faq(g["faqs"]), eyebrow="FAQ", alt=True))
    from .pages_compare import categories
    cat = next((k for k in categories() if k["guide"] == f"/guides/{g['slug']}/"), None)
    if cat:
        body.append(b.section("compare", f"{cat['name']}, side by side", f'<p class="para">{e(cat["intro"])}</p><p class="more"><a class="btn btn-primary" href="/compare/{cat["slug"]}/">{e(cat.get("compare_label", "See the comparison"))}{icon("arrow-right", 18)}</a></p>', eyebrow="Compare"))
    if rel:
        body.append(b.section("related", "Related guides", b.cards([{"href": f"/guides/{r['slug']}/", "title": r["name"], "text": r["definition"]} for r in rel]), eyebrow="Keep reading"))
    page = Page(path=f"guides/{g['slug']}/", title=g["title"], description=g["description"], body="\n".join(body), og_type="article", lastmod=max(g.get("updated", ""), SITE["updated"]),
                crumbs=[("Guides", "guides/"), (g["name"], f"guides/{g['slug']}/")])
    page.graph = [hub_node(), {"@type": "Article", "@id": page.url + "#article", "headline": g["h1"], "description": g["description"],
                               "about": {"@id": hub_node()["@id"]}, "author": {"@id": SITE["url"] + "#founder"},
                               "publisher": {"@id": SITE["url"] + "#organization"}, "dateModified": page.lastmod,
                               "keywords": ", ".join(g.get("keywords", [])), "mainEntityOfPage": {"@id": page.url + "#webpage"}}]
    if g.get("faqs"):
        page.graph.append(schema.faq(g["faqs"], page.url))
    return page


def guides_index(all_guides):
    body = [b.hero("Guides to running a shared space", "Practical guides to makerspace, fab lab and tool library software: what it should do, how Space Works does it, and where to start.",
                   eyebrow="Guides", actions=b.btn("Start with makerspace management", "/guides/makerspace-management-software/")),
            b.section("all", "Every guide", b.cards([{"href": f"/guides/{g['slug']}/", "title": g["name"], "text": g["definition"]} for g in all_guides], "cards-3"), eyebrow="Guides")]
    page = Page(path="guides/", title="Makerspace software guides | Space Works",
                description="Guides to makerspace management, tool libraries, fab labs, 3D print queues, events, bookings, memberships, shops and hardware with Space Works.",
                body="\n".join(body), crumbs=[("Guides", "guides/")])
    page.graph = [schema.item_list(page.url + "#guides", "Space Works guides", [(g["name"], f"guides/{g['slug']}/") for g in all_guides])]
    return page


def design_page(d):
    secs = "".join(f'<div class="panel"><h3>{e(s["name"])}</h3><p>{e(s["text"])}</p>{links(s.get("links"))}</div>' for s in d["sections"])
    box = '<div class="ds-motion" aria-hidden="true"><div class="sw-box loop" data-box-demo></div></div>'
    body = [b.hero(d["h1"], d["definition"], eyebrow=f"Design system {d.get('version', '')}".strip(), para=d.get("summary", ""),
                   actions=b.btn("Open the design system", SITE["design"], external=True) + b.btn("Source on GitHub", SITE["org"] + "/SpaceWorks-Design-System", "neutral", external=True)),
            b.section("motion", "The box that opens", box + '<p class="para">The Space Works mark folds shut and opens back when you hover or focus it, everywhere it appears, and the same box loops as the one loader in every product. Hover the logo at the top of this page to see it. Reduced motion shows the still mark.</p>', eyebrow="Motion"),
            b.section("sections", "What the design system covers", f'<div class="panels">{secs}</div>', eyebrow="Inside", alt=True)]
    if d.get("faqs"):
        body.append(b.section("faq", "Design system: questions and answers", b.faq(d["faqs"]), eyebrow="FAQ"))
    page = Page(path="design-system/", title=d["title"], description=d["description"], body="\n".join(body),
                crumbs=[("Design system", "design-system/")], styles=["/assets/box-open.css"])
    page.graph = [{"@type": "CreativeWork", "@id": page.url + "#design-system", "name": "Space Works Design System", "url": SITE["design"],
                   "version": d.get("version", ""), "license": "https://www.gnu.org/licenses/agpl-3.0.html", "creator": {"@id": SITE["url"] + "#organization"}}]
    if d.get("faqs"):
        page.graph.append(schema.faq(d["faqs"], page.url))
    return page


def all_pages():
    data = guides()
    pages = []
    if data.get("guides"):
        pages += [guides_index(data["guides"])] + [guide_page(g, data["guides"]) for g in data["guides"]]
    if data.get("design_system"):
        pages.append(design_page(data["design_system"]))
    return pages
