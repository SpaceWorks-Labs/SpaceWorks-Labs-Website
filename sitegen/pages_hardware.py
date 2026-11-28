"""Hardware integration: a status matrix across products and one page per integration."""
from . import blocks as b, schema
from .docs import related
from .content import HARDWARE, PRODUCTS
from .core import e, pill, Page
from .pages_platform import hub_node

NAMES = {"hub": ("Space Works platform", "/platform/"), "mobile": ("Mobile apps", "/mobile/")}
NAMES.update({p["slug"]: (p["short"], f"/{p['slug']}/") for p in PRODUCTS})


def product_links(keys):
    return ", ".join(f'<a href="{NAMES[k][1]}">{e(NAMES[k][0])}</a>' for k in keys if k in NAMES)


def sib():
    return [{"slug": i["slug"], "name": i["name"], "definition": i["definition"], "href": f"/hardware/{i['slug']}/"} for i in HARDWARE["items"]]


def index_page():
    h = HARDWARE
    rows = "".join(f"<tr><th scope=row><a href='/hardware/{i['slug']}/'>{e(i['name'])}</a></th><td>{pill(i['status'])}</td>"
                   f"<td>{product_links(i.get('products', []))}</td><td>{e(i.get('status_note', ''))}</td></tr>" for i in h["items"])
    matrix = (f'<div class="table-wrap"><table class="table table-matrix"><thead><tr><th scope="col">Integration</th><th scope="col">Status</th>'
              f'<th scope="col">Products</th><th scope="col">What ships today</th></tr></thead><tbody>{rows}</tbody></table></div>')
    u = h["items"][0]
    feature = (f'<section class="section section-tight" aria-labelledby="universal-title"><div class="wrap"><div class="feature-band">'
               f'<div><p class="eyebrow">Universal device adapters</p><h2 id="universal-title">Connect your own machines</h2><p class="para">{e(u["definition"])}</p>'
               f'<p class="more">{b.btn("How adapters work", "/hardware/universal-device-adapters/")}</p></div>{b.checklist(u["items"][:4])}</div></div></section>')
    body = [b.hero(h["h1"], h["definition"], eyebrow="Hardware integration", para=h.get("summary", ""),
                   actions=b.btn("Universal device adapters", "/hardware/universal-device-adapters/") + b.btn("Build an adapter", "/docs/space-works/device-adapters-build-an-adapter/", "neutral", arrow=False)),
            feature,
            b.section("matrix", "Every integration and its status", matrix, eyebrow="Shipped and coming soon",
                      intro="Each status says exactly what ships today. Coming soon means the contract or stub exists but you cannot switch it on yet."),
            b.section("pages", "Read about each integration", b.cards([{"href": s["href"], "title": s["name"], "text": s["definition"],
                      "tag": pill(i["status"])} for s, i in zip(sib(), h["items"])]), eyebrow="In detail", alt=True)]
    if h.get("faqs"):
        body.append(b.section("faq", "Hardware: questions and answers", b.faq(h["faqs"]), eyebrow="FAQ"))
    page = Page(path="hardware/", title=h["title"], description=h["description"], body="\n".join(body), crumbs=[("Hardware", "hardware/")])
    page.graph = [hub_node(), schema.item_list(page.url + "#integrations", "Space Works hardware integrations",
                                               [(i["name"], f"hardware/{i['slug']}/") for i in h["items"]])] + \
                 ([schema.faq(h["faqs"], page.url)] if h.get("faqs") else [])
    return page


def item_pages():
    out = []
    for i in HARDWARE["items"]:
        page = b.feature_page(i, path=f"hardware/{i['slug']}/", crumbs=[("Hardware", "hardware/"), (i["name"], f"hardware/{i['slug']}/")],
                              parent_name="Space Works hardware", parent_path="hardware/", cta_label="Install Space Works",
                              siblings=sib(), software_node=hub_node(), status=i["status"], note=i.get("status_note", ""),
                              docs_href="/docs/space-works/", docs=related("space-works", i))
        page.body = page.body.replace('href="/hardware/#install"', 'href="/platform/#install"')
        if i.get("products"):
            page.body = page.body.replace('<section id="what"', f'<div class="wrap"><p class="works-in">Works in: {product_links(i["products"])}</p></div><section id="what"', 1)
        out.append(page)
    return out


def all_pages():
    return [index_page()] + item_pages() if HARDWARE["items"] else []
