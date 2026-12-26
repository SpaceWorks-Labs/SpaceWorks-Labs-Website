"""Regression checks for the generated site: every page, its metadata and structured data, crawler files,
design-system use, docs link rewriting."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import unittest
import xml.etree.ElementTree as ET

import build
from sitegen.content import AREAS, LANGS, PRODUCTS, HARDWARE, MOBILE, area_modules
from sitegen.core import URL, e
from sitegen.layout import PREPAINT, PREPAINT_HASH

DIST = build.DIST


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.anchors, self.ld, self.meta, self.links, self.h1, self.lang = [], [], [], {}, {}, 0, None
        self._ld = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and a.get("href", "").startswith("#") and len(a["href"]) > 1:
            self.anchors.append(a["href"][1:])
        if tag == "script" and a.get("type") == "application/ld+json":
            self._ld = True
            self.ld.append("")
        if tag == "meta":
            self.meta[a.get("name") or a.get("property")] = a.get("content")
        if tag == "link" and a.get("rel") == "canonical":
            self.links["canonical"] = a.get("href")
        if tag == "h1":
            self.h1 += 1

    def handle_endtag(self, tag):
        if tag == "script":
            self._ld = False

    def handle_data(self, data):
        if self._ld:
            self.ld[-1] += data


def parse(html):
    page = PageParser()
    page.feed(html)
    return page


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = build.build()
        cls.html = {p.path: (DIST / p.file).read_text(encoding="utf-8") for p in cls.pages}

    def test_every_page_has_complete_metadata_and_valid_structured_data(self):
        for page in self.pages:
            html, parsed = self.html[page.path], parse(self.html[page.path])
            name = "/" + page.path
            self.assertEqual(parsed.lang, page.lang, name)
            self.assertIn('<link rel="icon" href="/favicon.ico"', html, name)
            self.assertIn('<link rel="icon" href="/brand/icon-192.png" sizes="192x192"', html, name)
            if not page.noindex:
                self.assertIn(f'<link rel="alternate" hreflang="x-default" href="{page.alternates.get("x-default", URL + page.path)}">', html, name)
                self.assertIn(f'<link rel="alternate" hreflang="{page.lang}" href="{URL + page.path}">', html, name)
            self.assertIn('class="foot-langs', html, name)
            self.assertEqual(parsed.h1, 1, name)
            self.assertEqual(parsed.links.get("canonical"), URL + page.path, name)
            self.assertEqual(parsed.meta.get("og:url"), URL + page.path, name)
            self.assertLessEqual(len(page.title), 65, f"{name}: {page.title}")
            self.assertTrue(50 <= len(page.description) <= 170, f"{name}: {page.description}")
            self.assertEqual(len(parsed.ids), len(set(parsed.ids)), name)
            self.assertTrue(set(parsed.anchors) <= set(parsed.ids), f"{name}: {set(parsed.anchors) - set(parsed.ids)}")
            self.assertEqual(len(parsed.ld), 1, name)
            types = {n["@type"] for n in json.loads(parsed.ld[0])["@graph"]}
            self.assertTrue({"Organization", "WebSite", "WebPage"} <= types, name)
            self.assertIn(f"<script>{PREPAINT}</script>", html, name)
            if not hasattr(page, "search"):  # vendored product docs may quote an app's own error text
                self.assertNotRegex(html, r"(?i)\boops\b|something went wrong", name)
            stale = re.findall(r"(?i)github\.com/spaceworks-hq|SpaceWorks-Docs|github\.io/SpaceWorks-(?:Website|Design)", html)
            self.assertEqual(stale, [], name)

    def test_titles_use_headline_capitals_and_the_site_answers_to_spaceworks(self):
        from sitegen.core import title_case
        self.assertEqual(title_case("Space Works: open-source makerspace management software"),
                         "Space Works: Open Source Makerspace Management Software")
        self.assertEqual(title_case("Front-desk point-of-sale and cash-up for 3D printers via the API | Space Works docs"),
                         "Front-Desk Point-of-Sale and Cash-Up for 3D Printers via the API | Space Works Docs")
        self.assertEqual(title_case("Space Works has moved to spaceworkslabs.tech"), "Space Works Has Moved to spaceworkslabs.tech")
        ico = (DIST / "favicon.ico").read_bytes()
        self.assertEqual(ico[:6], b"\x00\x00\x01\x00\x03\x00")
        graph = json.loads(parse(self.html[""]).ld[0])["@graph"]
        website = next(n for n in graph if n["@type"] == "WebSite")
        self.assertEqual(website["name"], "Space Works")
        self.assertIn("SpaceWorks", website["alternateName"])

    def test_every_language_has_a_reciprocally_linked_landing_page(self):
        from sitegen.content import LANGS
        versions = {"en": ""} | {l["hreflang"]: f'{l["code"]}/' for l in LANGS}
        for code, path in versions.items():
            html = self.html[path]
            self.assertIn(f'<html lang="{code}"', html, code)
            for other, other_path in versions.items():
                self.assertIn(f'<link rel="alternate" hreflang="{other}" href="{URL + other_path}">', html, code)
            self.assertIn(f'<link rel="alternate" hreflang="x-default" href="{URL}">', html, code)
        for l in LANGS:
            page = next(p for p in self.pages if p.path == f'{l["code"]}/')
            html = self.html[page.path]
            self.assertIn(f'<title>{l["title"]}</title>', html)
            self.assertIn(f'<meta property="og:locale" content="{l["locale"]}">', html)
            for english in ("Skip to content", "Get started", "Run the space", "Questions, answered", "Copy command"):
                self.assertNotIn(english, html, f'{l["code"]}: {english}')

    def test_country_pages_share_one_reciprocal_hreflang_cluster(self):
        from sitegen.pages_i18n import COUNTRIES, alternates, country_path
        cluster = alternates()
        self.assertEqual(len(cluster), 1 + 10 + len(COUNTRIES["pages"]) + 1)
        for url in cluster.values():
            html = self.html[url.removeprefix(URL)]
            for code, other in cluster.items():
                self.assertIn(f'<link rel="alternate" hreflang="{code}" href="{other}">', html, f"{url}: {code}")
        sitemap = (DIST / "sitemap.xml").read_text(encoding="utf-8")
        for p in COUNTRIES["pages"]:
            self.assertIn(f'hreflang="{p["hreflang"]}" href="{URL}{country_path(p)}"/>', sitemap)

    def test_country_pages_are_local_complete_and_honest(self):
        from sitegen.pages_i18n import COUNTRIES, country_path
        from sitegen.core import SITE
        countries = {c["code"]: c for c in COUNTRIES["countries"]}
        llms = (DIST / "llms.txt").read_text(encoding="utf-8")
        year, _, day = COUNTRIES["updated"].split("-")
        for code, words in COUNTRIES["languages"].items():  # the visible date must match the machine date
            self.assertEqual({int(n) for n in re.findall(r"\d+", words["updated"])} - {int(COUNTRIES["updated"][5:7])}, {int(year), int(day)}, code)
        for p in COUNTRIES["pages"]:
            path, html = country_path(p), self.html[country_path(p)]
            page = next(x for x in self.pages if x.path == path)
            self.assertIn(f'<html lang="{p["hreflang"]}"', html, path)
            self.assertIn(f'<meta property="og:locale" content="{p["locale"]}">', html, path)
            if p["lang"] != "zh":
                self.assertTrue(30 <= len(page.title) <= 60, f"{path}: {page.title}")
                self.assertTrue(120 <= len(page.description) <= 160, f"{path}: {page.description}")
            graph = json.loads(parse(html).ld[0])["@graph"]
            app = next(n for n in graph if n["@type"] == "SoftwareApplication")
            self.assertEqual(app["@id"], f"{URL}platform/#software", path)
            self.assertEqual(app["offers"]["priceCurrency"], countries[p["country"]]["currency"], path)
            self.assertEqual(app["areaServed"]["identifier"], p["country"], path)
            self.assertEqual(len(app["featureList"]), len(SITE["hub"]["features"]), path)
            self.assertIn("FAQPage", {n["@type"] for n in graph}, path)
            main = html.split("<main", 1)[1].split("</main>", 1)[0]
            root = "/" if p["lang"] == "en" else f'/{p["lang"]}/'
            self.assertIn(f'href="{root}#install"', main, path)
            self.assertIn(f'href="{root}"', main, path)
            self.assertIn('href="/platform/"', main, path)
            sections = [s for s in re.findall(r'aria-labelledby="([a-z-]+)-title"', main) if s != "page"]
            self.assertEqual(sections, ["local", "overview", "scene", "faq", "countries"], path)
            from sitegen.home_strings import strings
            for q, _ in strings(p["lang"])["faq"]["items"]:
                if q not in {x for x, _ in p["faq"]}:
                    self.assertNotIn(e(q), main, f"{path}: home question {q}")
            self.assertNotRegex(main, r"(?i)\b(training|induction|certification)\b", path)
            for x in p["ecosystem"]:
                self.assertIn(f'href="{x["url"]}" rel="noopener"', html, path)
            if p["lang"] != "en":
                for english in ("Skip to content", "Get started", "Questions, answered", "Copy command", "Everything in one install"):
                    self.assertNotIn(english, html, f"{path}: {english}")
            self.assertIn(f"{URL}{path}", llms)
        # Language landings and the worldwide page describe the same single software entity as the platform page.
        for path in [f'{l["code"]}/' for l in LANGS] + ["makerspace-software/"]:
            ids = {n["@id"] for n in json.loads(parse(self.html[path]).ld[0])["@graph"] if n["@type"] == "SoftwareApplication"}
            self.assertEqual(ids, {f"{URL}platform/#software"}, path)
        world = self.html["makerspace-software/"]
        self.assertEqual(world.count("<tr>") - 1, len(COUNTRIES["countries"]))
        self.assertEqual(len({c["code"] for c in COUNTRIES["countries"]}), len(COUNTRIES["countries"]))

    def test_every_language_page_is_the_home_page_in_order_and_fully_translated(self):
        import re
        from sitegen.content import LANGS
        from sitegen.home_strings import english, shape, strings
        from sitegen.pages_i18n import COUNTRIES, country_path
        en = english()
        def leaves(v):
            if isinstance(v, dict):
                for x in v.values(): yield from leaves(x)
            elif isinstance(v, list):
                for x in v: yield from leaves(x)
            else:
                yield v
        def order(path):
            main = self.html[path].split("<main", 1)[1].split("</main>", 1)[0]
            return [s for s in re.findall(r'aria-labelledby="([a-z-]+)-title"', main) if s not in ("ledger", "local", "scene", "countries")]
        home = order("")
        for l in LANGS:
            t = strings(l["code"])
            self.assertEqual(shape(t), shape(en), l["code"])
            for a, b in zip(leaves(en), leaves(t)):
                self.assertEqual(set(re.findall(r"\{\w+\}", a)), set(re.findall(r"\{\w+\}", b)), f'{l["code"]}: {a}')
            self.assertEqual(order(f'{l["code"]}/'), home, l["code"])

    def test_only_the_english_home_page_links_the_category_comparisons(self):
        from sitegen.content import LANGS
        from sitegen.pages_compare import categories
        def main(path):
            return self.html[path].split("<main", 1)[1].split("</main>", 1)[0]
        for c in categories():
            self.assertIn(f'href="/compare/{c["slug"]}/"', main(""))
            for l in LANGS:
                self.assertNotIn(f'href="/compare/{c["slug"]}/"', main(f'{l["code"]}/'), l["code"])

    def test_home_hero_preview_tabs_have_the_static_markup(self):
        class PreviewParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.nodes, self.stack = [], []
            def handle_starttag(self, tag, attrs):
                node = (tag, dict(attrs), tuple(self.stack), [])
                self.nodes.append(node)
                if tag not in {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}:
                    self.stack.append(node)
            def handle_endtag(self, tag):
                if self.stack and self.stack[-1][0] == tag:
                    self.stack.pop()
            def handle_data(self, data):
                for _, attrs, _, label in self.stack:
                    if "data-pv" in attrs or "data-pv-title" in attrs:
                        label.append(data)
        def inside(nodes, parent):
            return [n for n in nodes if any(a is parent for a in n[2])]
        ids = "inventory requests machines events bookings shop".split()
        # The landing page shows the preview as a picture in an aria-hidden stage, so site.js must not make it interactive.
        self.assertIn('class="preview"', self.html[""])
        self.assertNotIn("data-preview", self.html[""])
        for path in [f'{l["code"]}/' for l in LANGS]:
            with self.subTest(path="/" + path):
                parsed = PreviewParser()
                parsed.feed(self.html[path])
                figures = [n for n in parsed.nodes if n[0] == "figure" and "data-preview" in n[1]]
                self.assertEqual(len(figures), 1)
                nodes = inside(parsed.nodes, figures[0])
                for tag, attrs, _, _ in figures + nodes:
                    self.assertFalse({"aria-controls", "aria-labelledby"} & attrs.keys(), (tag, attrs))
                    self.assertNotIn(attrs.get("role"), {"tab", "tablist", "tabpanel"}, (tag, attrs))
                tabs = [n for n in nodes if "data-pv-tabs" in n[1]]
                self.assertEqual([n[1].get("aria-hidden") for n in tabs], ["true"])
                self.assertTrue((tabs[0][1].get("data-label") or "").strip())
                buttons = [n for n in nodes if n[0] == "button" and "data-pv" in n[1]]
                self.assertEqual([(a["data-pv"], a.get("tabindex")) for _, a, _, _ in buttons], [(i, "-1") for i in ids])
                self.assertEqual(len(inside(buttons, tabs[0])), len(ids))
                titles = [n for n in nodes if "data-pv-title" in n[1] and any(a[0] == "figcaption" for a in n[2])]
                self.assertEqual(["".join(n[3]).strip() for n in titles], ["".join(buttons[0][3]).strip()])
                panels = [n for n in nodes if "preview-panel" in n[1].get("class", "").split()]
                self.assertCountEqual([(tag, a.get("id"), a.get("data-pv-panel"), "hidden" in a) for tag, a, _, _ in panels],
                                      [("div", f"pv-{i}", i, i != "inventory") for i in ids])
                for panel in panels:
                    children, name = inside(nodes, panel), panel[1]["id"]
                    self.assertEqual(sum(n[0] == "tr" and n[2][-1][0] == "tbody" for n in children), 4, name)
                    lists = [n for n in children if n[0] == "ul" and "preview-features" in n[1].get("class", "").split()]
                    self.assertEqual([sum(n[0] == "li" for n in inside(children, ul)) for ul in lists], [3], name)

    def test_country_pages_are_not_near_duplicates_of_their_language_home(self):
        """Search engines leave near-duplicates out of the index, so each country page must say mostly its own thing:
        the 8-word shingle Jaccard similarity of its <main> text with its language home page stays below 0.5."""
        import html as H
        from sitegen.pages_i18n import COUNTRIES, country_path
        def shingles(path):
            main = self.html[path].split("<main", 1)[1].split("</main>", 1)[0]
            main = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", main)
            words = re.findall(r"\w+", H.unescape(re.sub(r"<[^>]+>", " ", main)).lower())
            return {tuple(words[i:i + 8]) for i in range(len(words) - 7)}
        for p in COUNTRIES["pages"]:
            a, b = shingles(country_path(p)), shingles("" if p["lang"] == "en" else f'{p["lang"]}/')
            similarity = len(a & b) / len(a | b)
            self.assertLess(similarity, 0.5, f"{country_path(p)}: {similarity:.2f}")

    def test_landing_page_keeps_what_search_and_answer_engines_read(self):
        """The short landing page still carries the definition, the facts, every FAQ and a link to every area."""
        import json, re
        from html import unescape
        from sitegen import pages_landing
        from sitegen.home_strings import english
        T, html = english(), self.html[""]
        main = html.split("<main", 1)[1].split("</main>", 1)[0]
        text = unescape(re.sub(r"<[^>]+>", " ", main))
        self.assertEqual(main.count("<h1"), 1)
        self.assertIn(T["summary"]["definition"], text)
        for fact in ("licence", "runs", "for", "covers"):
            self.assertIn(T["summary"][fact], text)
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))["@graph"]
        faq = next(n for n in graph if n["@type"] == "FAQPage")
        self.assertEqual([q["name"] for q in faq["mainEntity"]], [q for q, _ in T["faq"]["items"]])
        for q, a in T["faq"]["items"]:
            self.assertIn(q, text)
            self.assertIn(a, text)
        for a in AREAS:
            self.assertIn(f'href="/platform/{a["slug"]}/"', main)
            for m in a.get("modules", []) if len(a.get("modules", [])) > 1 else []:
                self.assertIn(f'href="/platform/{a["slug"]}/{m["slug"]}/"', main)
        from sitegen.pages_compare import categories
        for c in categories():
            self.assertIn(f'href="/compare/{c["slug"]}/"', main)
        for term in ("laser cutter", "cnc", "3d print", "fab lab software", "hackerspace", "tool librar", "self-hosted", "open-source"):
            self.assertIn(term, text.lower())
        for href in ("/platform/", "/apps/", "/ecosystem/", "/compare/", "/docs/", "/hardware/", "/mobile/", "/tinkerspace/", "/guides/makerspace-management-software/"):
            self.assertIn(f'href="{href}"', main)
        for t in pages_landing.L["areas"]["tabs"]:  # tabs are a layout: every panel is in the HTML
            self.assertIn(t["text"], text)
        self.assertIn(T["summary"]["definition"], (DIST / "index.md").read_text(encoding="utf-8"))

    def test_every_page_meets_the_search_snippet_and_image_rules(self):
        import re
        for page in self.pages:
            if page.noindex:
                continue
            if page.lang.split("-")[0] not in ("zh", "ja"):
                self.assertTrue(30 <= len(page.title) <= 60, f"/{page.path}: {page.title}")
                self.assertTrue(120 <= len(page.description) <= 160, f"/{page.path}: {page.description}")
            for img in re.findall(r"<img [^>]*>", self.html[page.path]):
                self.assertIn(" alt=", img, page.path)
                self.assertIn(' src="', img, f"/{page.path}: {img}")
                if 'src="/docs-assets/' in img and ".svg" not in img:
                    self.assertIn(" width=", img, f"/{page.path}: {img}")

    def test_no_description_ends_with_an_ellipsis(self):
        for page in self.pages:
            self.assertFalse(page.description.rstrip().endswith(("…", "...")), f"/{page.path}: {page.description}")

    def test_docs_articles_list_related_guides_from_their_section(self):
        for page in self.pages:
            if hasattr(page, "search") and page.path.startswith("docs/space-works/"):
                self.assertIn('id="related-title"', self.html[page.path], page.path)

    def test_home_pages_define_space_works_right_below_the_h1(self):
        from sitegen.content import LANGS
        from sitegen.home_strings import strings
        from sitegen.pages_home import definition
        # The English landing page has its own short lead; its definition is in #what (tested with the landing page).
        for code, path in [(l["code"], f'{l["code"]}/') for l in LANGS]:
            html = self.html[path]
            after_h1 = html.split("</h1>", 1)[1]
            first = re.search(r"<p[^>]*>(.*?)</p>", after_h1, re.S).group(1)
            self.assertEqual(first, e(definition(strings(code))), code)

    def test_every_product_area_module_hardware_and_doc_has_a_page(self):
        paths = {p.path for p in self.pages}
        expected = {"", "platform/", "apps/", "hardware/", "ecosystem/", "tinkerspace/", "docs/", "guides/", "design-system/", "about/", "platform/modules/"}
        for p in PRODUCTS:
            expected |= {f"{p['slug']}/"} | {f"{p['slug']}/{f['slug']}/" for f in p["features"]}
        for a in AREAS:
            expected |= {f"platform/{a['slug']}/"} | {f"platform/{a['slug']}/{m['slug']}/" for m in area_modules(a)}
        expected |= {f"hardware/{i['slug']}/" for i in HARDWARE["items"]}
        from sitegen.pages_compare import data as compare_data
        cd = compare_data()
        if cd:
            from sitegen.pages_compare import categories
            expected |= {"compare/"} | {f"compare/{c['slug']}-alternative/" for c in cd["competitors"]} | {f"compare/{k['slug']}/" for k in categories()}
        if MOBILE:
            expected |= {"mobile/"} | {f"mobile/{f['slug']}/" for f in MOBILE["features"]}
        self.assertEqual(expected - paths, set())
        # Retired sources (hidden in the product) are not published.
        vendored = sum(1 for f in (build.ROOT / "vendor/docs").rglob("*.md")
                       if "Retired (decision" not in f.read_text(encoding="utf-8", errors="replace"))
        self.assertEqual(sum(1 for p in self.pages if hasattr(p, "search")), vendored)

    def test_retired_certification_docs_are_not_published(self):
        # Space Works has no certification feature; the retired help articles must not become pages.
        self.assertEqual([p.path for p in self.pages if "certifications" in p.path], [])

    def test_product_pages_link_source_install_and_breadcrumbs(self):
        for p in PRODUCTS:
            html = self.html[f"{p['slug']}/"]
            self.assertIn(f"https://github.com/SpaceWorks-Labs/{p['repo']}", html)
            self.assertIn(f'data-copy-text="{p["install"]}"', html)
            self.assertIn('"BreadcrumbList"', html)
            self.assertIn('"SoftwareApplication"', html)

    def test_docs_links_are_rewritten(self):
        for page in self.pages:
            if page.path.startswith("docs/") and hasattr(page, "search"):
                for href in re.findall(r'href="([^"]+)"', self.html[page.path]):
                    own_markdown_copy = href == f"/{page.path}index.md"
                    self.assertFalse(href.endswith(".md") and not href.startswith("https://") and not own_markdown_copy, f"/{page.path}: {href}")
                    self.assertFalse(href.startswith("in-app:"), f"/{page.path}: {href}")

    def test_every_indexable_page_has_a_markdown_copy(self):
        for page in self.pages:
            if page.noindex:
                continue
            md = (DIST / page.path / "index.md").read_text(encoding="utf-8")
            self.assertTrue(md.startswith(f"---\ntitle: {page.title}\n"), page.path)
            self.assertIn(f'href="/{page.path}index.md"', self.html[page.path], page.path)
        robots = (DIST / "robots.txt").read_text(encoding="utf-8")
        for agent in ("GPTBot", "ClaudeBot", "PerplexityBot", "OAI-SearchBot"):
            self.assertIn(f"User-agent: {agent}", robots)

    def test_crawler_files(self):
        sitemap = (DIST / "sitemap.xml").read_text(encoding="utf-8")
        locs = [n.text for n in ET.fromstring(sitemap).iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertEqual(sorted(locs), sorted(URL + p.path for p in self.pages if not p.noindex))
        self.assertIn(f"Sitemap: {URL}sitemap.xml", (DIST / "robots.txt").read_text(encoding="utf-8"))
        self.assertIn("Content-Signal:", (DIST / "robots.txt").read_text(encoding="utf-8"))
        llms = (DIST / "llms.txt").read_text(encoding="utf-8")
        self.assertTrue(llms.startswith("# Space Works\n\n> "))
        for p in PRODUCTS:
            self.assertIn(f"{URL}{p['slug']}/", llms)
            self.assertIn(p["definition"], (DIST / "llms-full.txt").read_text(encoding="utf-8"))
        self.assertIn('content="noindex, follow"', (DIST / "404.html").read_text(encoding="utf-8"))
        index = json.loads((DIST / "docs/search-index.json").read_text(encoding="utf-8"))
        self.assertTrue(index and all(set(r) == {"t", "u", "p", "s", "d"} for r in index))

    def test_security_headers_allow_exactly_the_prepaint_script(self):
        headers = (DIST / "_headers").read_text(encoding="utf-8")
        self.assertIn(f"'{PREPAINT_HASH}'", headers)
        self.assertIn("frame-ancestors 'none'", headers)
        self.assertIn(f'/index.md\n  Link: <{URL}>; rel="canonical"\n', headers)
        self.assertIn(f'/*/index.md\n  Link: <{URL}:splat/>; rel="canonical"\n', headers)
        self.assertIn("/*.md\n  Content-Type: text/markdown; charset=utf-8\n", headers)
        self.assertIn("https://:worker.:account.workers.dev/*\n  X-Robots-Tag: noindex\n", headers)
        self.assertIn("/assets/box-open.html\n  X-Robots-Tag: noindex\n", headers)
        for page in self.pages:
            inline = re.findall(r"<script>(.*?)</script>", self.html[page.path], re.S)
            self.assertEqual(inline, [PREPAINT], page.path)

    def test_design_system_is_the_only_source_of_colour_type_and_motion(self):
        css = (DIST / "assets/site.css").read_text(encoding="utf-8")
        tokens = (build.ROOT / "design/tokens/tokens.css").read_text(encoding="utf-8").replace('url("../fonts/', 'url("/fonts/')
        self.assertTrue(css.startswith(tokens))
        for font in re.findall(r'url\("/fonts/([^"]+)"\)', css):
            self.assertTrue((DIST / "fonts" / font).is_file(), font)
        own = (build.ROOT / "src/site.css").read_text(encoding="utf-8")
        self.assertNotRegex(own, r"#[0-9a-fA-F]{3,8}\b", "src/site.css must take colours from design tokens")
        for asset in ("assets/box-open.css", "assets/scroll-reveal.js", "assets/theme-reveal.js", "brand/logo-sprite.svg", "brand/favicon.svg"):
            self.assertTrue((DIST / asset).is_file(), asset)
        self.assertIn('data-logo', self.html[""])
        self.assertIn('data-hero-seq', self.html["es/"])
        self.assertIn('data-lp-stage', self.html[""])

class SanitiseTest(unittest.TestCase):
    def test_vendored_docs_html_is_allowlisted(self):
        from sitegen.sanitise import clean
        cases = {'<img src=x onerror=alert(1)>': '<img src="x">', "<a href='javascript:alert(1)'>x</a>": "<a>x</a>",
                 '<a href="java&#9;script:alert(1)">x</a>': "<a>x</a>", '<a href="data:text/html,x">d</a>': "<a>d</a>",
                 '<p onclick="x">ok</p><script>bad()</script><style>p{}</style>': "<p>ok</p>",
                 '<a href="../guide.md#part">ok</a>': '<a href="../guide.md#part">ok</a>', "<div><b>open": "<div><b>open</b></div>"}
        for raw, expected in cases.items():
            self.assertEqual(clean(raw), expected, raw)


if __name__ == "__main__":
    unittest.main()
