"""Product docs at /docs/<product>/<page>/, rendered from the Markdown vendored by scripts/sync_docs.py."""
from html import unescape
from pathlib import Path, PurePosixPath
import os
import re
import shutil
import markdown
from . import blocks as b, schema
from .content import DOCS, DOCS_LOCK
from .core import VENDOR, ORG, e, Page, title_case
from .icons import icon
from .sanitise import clean

PREFIXES = ("frontend/src/help-content/en/", "docs/")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
SHORT = {"space-works": "Space Works"}
IN_APP = "in-app:"


def image_size(path):
    """(width, height) of a vendored PNG, WebP or SVG from its header, so every docs image reserves its space (CLS)."""
    data = path.read_bytes()[:4096]
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if kind == b"VP8 ":
            return int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
    if path.suffix.lower() == ".svg":
        text = data.decode("utf-8", "ignore")
        w, h = re.search(r'\swidth="([\d.]+)', text), re.search(r'\sheight="([\d.]+)', text)
        if w and h:
            return round(float(w.group(1))), round(float(h.group(1)))
        box = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', text)
        if box:
            return round(float(box.group(1))), round(float(box.group(2)))
    return None


def sized_images(html):
    """Drop images whose source the sanitiser refused (in-app screenshot placeholders), and give the rest their real
    width and height plus lazy loading."""
    def fix(m):
        tag = m.group(0)
        src = re.search(r'src="/docs-assets/([^"]+)"', tag)
        if not src:
            return "" if 'src="' not in tag else tag
        size = image_size(VENDOR / src.group(1))
        extra = (f' width="{size[0]}" height="{size[1]}"' if size and "width=" not in tag else "") + ("" if "loading=" in tag else ' loading="lazy"')
        return tag[:-1] + extra + ">"
    return re.sub(r"<img [^>]*>", fix, html)



def matches(path, pattern):
    return len(PurePosixPath(path).parts) == len(PurePosixPath(pattern).parts) and PurePosixPath(path).match(pattern)


def front_matter(text):
    text = text.replace("\r\n", "\n")
    meta = {}
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            for line in text[4:end].splitlines():
                if ":" in line and not line.startswith(" "):
                    k, v = line.split(":", 1)
                    v = v.strip()
                    if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'":  # strip only a matched pair of quotes
                        v = v[1:-1]
                    meta[k.strip()] = v
            text = text[end + 4:].lstrip("\n")
    return meta, text


def slug_for(path):
    if path == "README.md":
        return "overview"
    p = path
    for prefix in PREFIXES:
        if p.startswith(prefix):
            p = p[len(prefix):]
            break
    p = re.sub(r"\.md$", "", p).replace("/README", "").replace("/index", "-overview")
    return re.sub(r"[^a-z0-9]+", "-", p.lower()).strip("-") or "overview"


def plain(html):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", html))).strip()


def clip(text, limit=158):
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


# Search snippets end on a sentence or clause, never on an ellipsis: an ellipsis reads as a truncated, low-effort snippet.
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"“‘(`])")
CLAUSE = re.compile(r"(?:[,;:]|\s[—–]|\s\()\s")
DANGLING = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "is", "of", "on", "or", "so", "that", "the",
            "their", "then", "to", "via", "which", "who", "with", "your", "its", "each", "every", "per", "are", "be", "can"}


def tidy(text):
    """One line, no space before punctuation, no Markdown leftovers."""
    text = re.sub(r"\s+", " ", text.replace("`", "")).strip()
    return re.sub(r"\s+([.,;:!?)])(?=\s|$)", r"\1", text).replace("( ", "(")


def balanced(text):
    return text.count("(") == text.count(")") and text.count("“") == text.count("”") and text.count('"') % 2 == 0


SUBORDINATE = ("if ", "when ", "after ", "before ", "because ", "although ", "unless ", "while ", "once ", "since ", "until ", "for ")


def shorten(text, limit, words=True):
    """`text` cut to at most `limit` characters at its last clause boundary that leaves a whole clause (not a list item
    or a lone 'if …' clause), ending with a full stop. With `words`, fall back to the last whole word that does not
    leave a dangling 'and', 'the' or 'with'. '' when nothing sensible fits."""
    text = text.rstrip(" .")
    if len(text) + 1 <= limit:
        return text + "."
    head, last = text[:limit - 1], 0
    cuts = []
    for m in CLAUSE.finditer(head):
        cuts.append((m.start(), head[last:m.start()]))
        last = m.end()
    for at, segment in reversed(cuts):
        cut = head[:at].rstrip(" ,;:—–")
        if len(segment.split()) < 4 or len(cut.split()) < 5 or not balanced(cut):
            continue
        if cut.lower().startswith(SUBORDINATE) and not CLAUSE.search(cut):
            continue
        if cut.split()[-1].lower() in DANGLING:
            continue
        return cut + "."
    if not words:
        return ""
    parts = head.rsplit(" ", 1)[0].split()
    while parts and (parts[-1].lower().strip(",;:") in DANGLING or not balanced(" ".join(parts))):
        parts.pop()
    return (" ".join(parts).rstrip(",;:—–(") + ".") if len(parts) >= 5 else ""


def describe(sources, tail, low=120, high=160):
    """A description of `low`–`high` characters from the page's own sentences (summary first, then the article's
    paragraphs): whole sentences in order, and the first sentence cut at a clause when it is too long on its own.
    `tail` holds short, page-specific closing sentences for an article whose opening is too short; later whole
    sentences that fit are the last resort."""
    pool = [x if x[-1] in ".!?" else x + "." for src in sources for x in SENTENCE.split(tidy(src))
            if len(x) >= 12 and not x.endswith(":") and not re.match(r"(Tip|Note|Warning|Important)\b", x)]
    out, rest = "", []
    for i, sentence in enumerate(pool):
        if sentence in out:
            continue
        joined = f"{out} {sentence}".strip()
        if len(joined) <= high:
            out = joined
        elif not out:
            out = shorten(sentence, high)
        else:
            rest = pool[i + 1:]
            break
        if len(out) >= low:
            return out
    for extra in tail + rest:
        joined = f"{out} {extra}".strip()
        if len(joined) <= high and extra not in out:
            out = joined
        if len(out) >= low:
            break
    return out


class Doc:
    def __init__(self, product, section, path):
        self.product, self.section, self.path = product, section, path
        raw = (VENDOR / product["key"] / path).read_text(encoding="utf-8", errors="replace")
        self.meta, body = front_matter(raw)
        h1 = re.search(r"^#\s+(.+?)\s*#*\s*$", body, re.M)
        self.title = self.meta.get("title") or (h1.group(1).strip() if h1 else PurePosixPath(path).stem.replace("-", " ").replace("_", " ").title())
        self.title = re.sub(r"[`*_]", "", self.title)
        if path == "README.md":
            self.title = "Overview"
        if h1 and h1.start() < 400:
            body = body[:h1.start()] + body[h1.end():]
        self.markdown = body
        self.slug = slug_for(path)
        self.order = int(self.meta["order"]) if self.meta.get("order", "").isdigit() else 10_000

    def description(self, html):
        """120–160 characters from the article's own summary and paragraphs, ending on a full sentence or clause."""
        if getattr(self, "_desc", None) is None:
            paras = [plain(x) for x in re.findall(r"<p>(.*?)</p>", html, re.S)]
            paras = [x for x in paras if len(x) >= 40 and x.count(" · ") < 2 and not x.lower().startswith(("documentation index", "from ", "see "))]
            name = self.product["name"]
            tail = [f"Part of {self.section} in the {name} docs.", f"{name} is free, open-source and self-hosted.", "Free and open source."]
            self._desc = describe([self.meta.get("summary", "")] + paras, tail)
        return self._desc

    @property
    def href(self):
        return f"/docs/{self.product['key']}/{self.slug}/"


def collect():
    out = {}
    for product in DOCS["products"]:
        base = VENDOR / product["key"]
        # Sources marked "<!-- Retired (decision N) ... hidden -->" are hidden in the product itself (for example the
        # retired certifications articles), so they are not published here either; links to them fall back to GitHub.
        files = sorted(str(p.relative_to(base)).replace(os.sep, "/") for p in base.rglob("*.md")
                       if "Retired (decision" not in p.read_text(encoding="utf-8", errors="replace"))
        docs, seen = [], set()
        for section in product["sections"]:
            picked = [f for f in files if any(matches(f, w) for w in section["files"]) and f not in seen]
            ordered = []
            for pattern in section["files"]:
                group = [Doc(product, section["title"], f) for f in picked if matches(f, pattern) and f not in seen]
                group.sort(key=lambda d: (d.order, d.title.lower()))
                for d in group:
                    seen.add(d.path)
                ordered += group
            docs += ordered
        slugs = set()
        for d in docs:
            base, n = d.slug, 2
            while d.slug in slugs:
                d.slug, n = f"{base}-{n}", n + 1
            slugs.add(d.slug)
        out[product["key"]] = docs
    return out


def rewrite_links(html, doc, by_path, lock):
    repo, sha = doc.product["repo"], lock["sha"]
    here = PurePosixPath(doc.path).parent

    def fix(match):
        attr, url = match.group(1), match.group(2)
        if url.startswith("/") and not url.startswith("//"):
            public = "public" + url.split("#")[0].split("?")[0]
            if (VENDOR / doc.product["key"] / public).exists():
                return f'{attr}="/docs-assets/{doc.product["key"]}/{public}"'
            return f'{attr}="{IN_APP}{url}"'
        if re.match(r"^(https?:|mailto:|#|//)", url):
            return match.group(0)
        target, _, frag = url.partition("#")
        target = target.split("?")[0]
        resolved = os.path.normpath(str(here / unescape(target))).replace(os.sep, "/")
        if resolved.startswith("../") or resolved == "..":
            return f'{attr}="{ORG}/{repo}"'
        frag = f"#{frag}" if frag else ""
        if resolved in by_path:
            return f'{attr}="{by_path[resolved].href}{frag}"'
        if PurePosixPath(resolved).suffix.lower() in IMAGE_EXT and (VENDOR / doc.product["key"] / resolved).exists():
            return f'{attr}="/docs-assets/{doc.product["key"]}/{resolved}"'
        kind = "blob" if PurePosixPath(resolved).suffix else "tree"
        return f'{attr}="{ORG}/{repo}/{kind}/{sha}/{resolved}{frag}"'
    # README banners use <picture> sources keyed to the OS theme with relative srcset paths that do not exist here;
    # drop the sources so the rewritten <img> always shows, whatever the OS or site theme.
    html = re.sub(r'<source [^>]*>\s*', '', html)
    html = re.sub(r'(href|src)="([^"]+)"', fix, html)
    # Code blocks scroll sideways; tabindex lets keyboard users scroll them too.
    html = html.replace('<pre>', '<pre tabindex="0">')
    # Root links inside a product's docs point at that product's own routes; they mean nothing on this site.
    html = re.sub(r'<a href="' + IN_APP + r'[^"]*"[^>]*>(.*?)</a>', r'<span class="in-app">\1</span>', html, flags=re.S)
    return re.sub(r'<img [^>]*src="' + IN_APP + r'[^"]*"[^>]*>', "", html)


def title_for(doc):
    short = SHORT.get(doc.product["key"], doc.product["name"].replace("Space Works ", ""))
    head = re.split(r" [—–-] |: ", doc.title)[0] if len(doc.title) > 44 else doc.title
    if len(f"{doc.title} | {doc.product['name']} docs") < 30:
        return f"{doc.title}: {doc.section} | {doc.product['name']} docs"[:60]
    for candidate in (f"{doc.title} | {doc.product['name']} docs", f"{doc.title} · {short} docs", f"{head} · {short} docs", doc.title, head):
        if len(candidate) <= 60:
            return candidate
    return clip(doc.title, 58)


def sidebar(product, docs, current=None):
    groups, out = {}, []
    for d in docs:
        groups.setdefault(d.section, []).append(d)
    for name, items in groups.items():
        links = "".join(f'<li><a href="{d.href}"{" aria-current=page" if d is current else ""}>{e(d.title)}</a></li>' for d in items)
        out.append(f'<details class="side-group"{" open" if current is None or current in items else ""}><summary>{e(name)}</summary><ul>{links}</ul></details>')
    return (f'<nav class="docs-side" aria-label="{e(product["name"])} docs"><a class="side-home" href="/docs/{product["key"]}/">{e(product["name"])}</a>'
            + "".join(out) + '<a class="side-all" href="/docs/">All docs</a></nav>')


MOVED = [(re.compile(r"github\.com/SpaceWorks-HQ/", re.I), "github.com/SpaceWorks-Labs/"),
         (re.compile(r"https?://spaceworks-labs\.github\.io/SpaceWorks-Design(?:-System)?/?"), "https://system.spaceworkslabs.tech/"),
         (re.compile(r"spaceworks-labs\.github\.io/SpaceWorks-Design(?:-System)?/?"), "system.spaceworkslabs.tech")]


LOCAL = re.compile(r"\[([^\]]*)\]\((https?://(?:localhost|127\.0\.0\.1)[^)\s]*)\)")


def moved(text):
    """The organisation moved from SpaceWorks-HQ and the design site to its own host; point old links at the new homes.
    Addresses on the reader's own machine (localhost, 127.0.0.1) are shown as code, not links that lead nowhere."""
    for pattern, new in MOVED:
        text = pattern.sub(new, text)
    return LOCAL.sub(lambda m: f"`{m[2]}`" if m[1].strip("`") in m[2] else f"{m[1]} (`{m[2]}`)", text)


def render(doc, by_path):
    """The article's HTML, its table of contents and its description, worked out once (siblings list the description)."""
    if getattr(doc, "_rendered", None) is None:
        lock = DOCS_LOCK[doc.product["key"]]
        md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists"],
                               extension_configs={"toc": {"toc_depth": "2-3"}})
        html = sized_images(rewrite_links(clean(md.convert(moved(doc.markdown))), doc, by_path, lock))
        html = html.replace("<table>", '<div class="table-wrap"><table class="table">').replace("</table>", "</table></div>")
        toc = "".join(f'<li><a href="#{t["id"]}">{e(plain(t["name"]))}</a></li>' for t in md.toc_tokens for t in [t] + t.get("children", []))
        doc._rendered = (html, toc, doc.description(html))
    return doc._rendered


def related_guides(doc, docs, by_path, n=6):
    """The other articles in the same section, nearest first in reading order, each with its own description, so a short
    article still leads readers to the guides around it."""
    same = [d for d in docs if d.section == doc.section and d is not doc]
    if not same:
        return ""
    here = docs.index(doc)
    near = sorted(same, key=lambda d: (abs(docs.index(d) - here), docs.index(d)))[:n]
    near.sort(key=docs.index)
    items = "".join(f'<li><a href="{d.href}">{e(d.title)}</a><p>{e(render(d, by_path)[2])}</p></li>' for d in near)
    count = len(same) + 1
    intro = (f'This article is one of {count} in {e(doc.section)}, part of the {e(doc.product["name"])} docs.'
             + (f' The {len(near)} nearest are listed here; the sidebar lists them all.' if len(same) > len(near) else ""))
    return (f'<section class="doc-related" aria-labelledby="related-title"><h2 id="related-title">Related guides in {e(doc.section)}</h2>'
            f'<p>{intro}</p><ul class="doc-related-list">{items}</ul></section>')


def doc_page(doc, docs, by_path):
    lock = DOCS_LOCK[doc.product["key"]]
    html, toc, desc = render(doc, by_path)
    source = f"{ORG}/{doc.product['repo']}/blob/{lock['sha']}/{doc.path}"
    idx = docs.index(doc)
    nav = "".join(f'<a class="pager-{k}" href="{d.href}"><span>{label}</span>{e(d.title)}</a>' for k, label, d in
                  (("prev", "Previous", docs[idx - 1] if idx else None), ("next", "Next", docs[idx + 1] if idx + 1 < len(docs) else None)) if d)
    body = f'''<div class="wrap docs-layout">
  {sidebar(doc.product, docs, doc)}
  <article class="docs-article">
    <p class="eyebrow">{e(doc.product["name"])} · {e(doc.section)}</p>
    <h1 id="page-title">{e(doc.title)}</h1>
    <div class="prose">{html}</div>
    <p class="doc-source">From <a href="{source}">{e(doc.product["repo"])}/{e(doc.path)}</a> at {lock["sha"][:7]}, updated {lock["date"]}. {f'<a href="{ORG}/{doc.product["repo"]}/edit/{lock["ref"]}/{doc.path}">Suggest a change{icon("arrow-up-right", 16)}</a>'}</p>
    {related_guides(doc, docs, by_path)}
    <nav class="pager" aria-label="Docs pages">{nav}</nav>
  </article>
  {f'<aside class="docs-toc" aria-label="On this page"><p class="small-title">On this page</p><ul>{toc}</ul></aside>' if toc else ""}
</div>'''
    page = Page(path=doc.href.lstrip("/"), title=title_for(doc), description=desc, body=body, lastmod=lock["date"],
                crumbs=[("Docs", "docs/"), (doc.product["name"], f"docs/{doc.product['key']}/"), (doc.title, doc.href.lstrip("/"))],
                body_class="docs", og_type="article")
    page.graph = [schema.article(page, doc.title, doc.section, source, lock["date"])]
    page.search = {"t": doc.title, "u": doc.href, "p": doc.product["name"], "s": doc.section, "d": desc}
    return page


PRODUCT_PAGES = {"space-works": "/platform/", "inventory": "/inventory/", "machines": "/machines/", "events": "/events/", "bookings": "/bookings/",
                 "organization": "/organization/", "workspace": "/workspace/", "android": "/mobile/", "ios": "/mobile/"}


def product_link(product):
    href = PRODUCT_PAGES.get(product["key"], "/")
    return (f'<p class="para">Every Space Works product serves its own docs: when you self-host {e(product["name"])}, these same pages are at <code>your-domain/docs</code> inside the product. '
            f'Here they are built from the {e(product["repo"])} repository, so they change with the code. For what {e(product["name"])} does and who it is for, '
            f'start with the <a href="{href}">{e(product["name"])} overview</a>; to install it, follow the install and run section below. Search every product’s docs at <a href="/docs/">all docs</a>.</p>')


def summary(d):
    return f"<p>{e(d.meta['summary'])}</p>" if d.meta.get("summary") else ""


def product_index(product, docs):
    groups = {}
    for d in docs:
        groups.setdefault(d.section, []).append(d)
    tones = ["teal", "citron", "sky", "yellow", "orange"]
    secs = '<div class="docs-sections sw-stagger">' + "".join(
        f'<section class="docs-group" data-tone="{tones[i % 5]}" aria-labelledby="g-{i}"><h2 id="g-{i}">{e(name)}</h2><p class="doc-count">{len(items)} {"page" if len(items) == 1 else "pages"}</p><ul class="doc-list">'
        + "".join(f'<li><a href="{d.href}">{e(d.title)}</a></li>' for d in items[:12])
        + (f'<li><a href="{items[12].href}">and {len(items) - 12} more in this section</a></li>' if len(items) > 12 else "")
        + "</ul></section>" for i, (name, items) in enumerate(groups.items())) + "</div>"
    lock = DOCS_LOCK[product["key"]]
    body = f'''<div class="wrap docs-layout docs-layout-index">{sidebar(product, docs)}
  <div class="docs-article"><p class="eyebrow">Documentation</p><h1 id="page-title">{e(product["name"])} docs</h1>
    <p class="lead">{e(product["intro"])}</p>{product_link(product)}<p class="note">{len(docs)} pages from <a href="{ORG}/{product["repo"]}">{e(product["repo"])}</a> at {lock["sha"][:7]}, updated {lock["date"]}.</p>{secs}</div></div>'''
    title = f"{product['name']} documentation"
    page = Page(path=f"docs/{product['key']}/", title=title if len(title) > 30 else f"{title} and guides", description=describe([product["intro"], f"{len(docs)} pages, updated {lock['date']}."],
                                                                                              [f"{len(docs)} pages, updated {lock['date']}."]),
                body=body, crumbs=[("Docs", "docs/"), (product["name"], f"docs/{product['key']}/")], body_class="docs", lastmod=lock["date"])
    page.graph = [schema.item_list(page.url + "#pages", f"{product['name']} docs", [(d.title, d.href.lstrip("/")) for d in docs])]
    return page


def hub_page(collected):
    cards = b.cards([{"href": f"/docs/{p['key']}/", "title": p["name"], "text": p["intro"], "meta": f"{len(collected[p['key']])} pages"} for p in DOCS["products"]], "cards-3")
    search = f'''<form class="docs-search" role="search" data-docs-search action="/docs/">
  <label for="docs-q" class="sr-only">Search the docs</label>{icon("search", 20)}<input id="docs-q" type="search" placeholder="Search every guide, for example shelf pointer" autocomplete="off" data-docs-input>
</form><ul class="search-results" data-docs-results aria-live="polite"></ul>'''
    total = sum(len(v) for v in collected.values())
    body = (b.hero("Space Works documentation", f"Every guide for the Space Works platform, the six standalone apps and the mobile apps, {total} pages in one place.",
                   eyebrow="Docs", para="Each product has its own docs, here and inside the product itself: a self-hosted install serves them at your-domain/docs. These pages are built from each repository at a pinned commit, so what you read matches the code.")
            + f'<section class="section section-tight"><div class="wrap">{search}</div></section>'
            + b.section("products", "Choose a product", cards, eyebrow="By product"))
    page = Page(path="docs/", title="Space Works docs: guides for every product",
                description=f"Search {total} Space Works guides: getting started, modules, how-to guides, role manuals, self-hosting and APIs for the platform and every app.",
                body=body, crumbs=[("Docs", "docs/")], scripts=["/assets/docs-search.js"], styles=["/assets/box-open.css"])
    return page


def all_pages():
    collected = collect()
    pages = [hub_page(collected)]
    for product in DOCS["products"]:
        docs = collected[product["key"]]
        by_path = {d.path: d for d in docs}
        pages.append(product_index(product, docs))
        pages += [doc_page(d, docs, by_path) for d in docs]
    counts = {}
    for page in pages:
        counts[page.title] = counts.get(page.title, 0) + 1
    for page in pages:
        if counts[page.title] > 1 and hasattr(page, "search"):
            s = page.search
            for candidate in (f"{s['t']}: {s['s']} | {s['p']}", f"{s['t']} · {s['s']}", f"{s['t']} ({s['s']})"):
                if len(candidate) <= 60:
                    page.title = title_case(candidate)
                    break
            else:
                page.title = title_case(clip(f"{s['t']} · {s['s']}", 58))
    for field in ("title", "description"):
        seen = {}
        for page in pages:
            value = getattr(page, field)
            if value in seen and hasattr(page, "search"):
                tail = page.path.rstrip("/").rsplit("/", 1)[-1].replace("-", " ")
                setattr(page, field, title_case(value[:44].rstrip() + f" ({tail})") if field == "title" else f"{shorten(value, 155 - len(page.search['p'] + tail))[:-1]} ({page.search['p']}: {tail}).")
            seen[getattr(page, field)] = page
    return pages


def copy_images(out: Path):
    for product in DOCS["products"]:
        base = VENDOR / product["key"]
        for f in base.rglob("*"):
            if f.suffix.lower() in IMAGE_EXT:
                target = out / "docs-assets" / product["key"] / f.relative_to(base)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, target)


_COLLECTED = None
STOP = {"and", "the", "for", "with", "your", "space", "works", "a", "of", "to", "in", "on", "it", "how", "what", "makerspace", "makerspaces", "set", "use", "up"}


def related(product_key, f, n=3):
    """The product's docs pages that best match a feature, by shared words in the slug, name and keywords."""
    global _COLLECTED
    if _COLLECTED is None:
        _COLLECTED = collect()
    words = set(re.findall(r"[a-z0-9]+", " ".join([f.get("slug", ""), f.get("name", ""), " ".join(f.get("keywords", [])), f.get("key", "")]).lower())) - STOP
    scored = []
    for d in _COLLECTED.get(product_key, []):
        hay = set(re.findall(r"[a-z0-9]+", f"{d.title} {d.slug} {d.meta.get('summary', '')} {d.meta.get('keywords', '')}".lower())) - STOP
        score = len(words & hay)
        if score:
            scored.append((score, d.order, d.title, d.href))
    scored.sort(key=lambda x: (-x[0], x[1], x[2]))
    return [(t, h) for _, _, t, h in scored[:n]]
