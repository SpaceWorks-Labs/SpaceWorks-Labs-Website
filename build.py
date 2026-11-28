"""Build the Space Works website into dist/ for Cloudflare Workers Static Assets.

    .venv/bin/python build.py          # writes dist/ and the GitHub Pages redirect stubs at the repo root

Content lives in content/, docs Markdown in vendor/docs/ (scripts/sync_docs.py), and every colour, font, logo and
animation comes from the design system submodule in design/.
"""
from pathlib import Path
import json
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent
if not (ROOT / "design/tokens/tokens.css").exists():
    sys.exit("The design system submodule is missing. Run: git submodule update --init design")

from sitegen import brand, crawl, docs, pages_compare, pages_apps, pages_guides, pages_countries, pages_hardware, pages_home, pages_i18n, pages_misc, pages_platform
from sitegen.content import PRODUCTS
from sitegen.core import SITE
from sitegen.layout import render
from sitegen.markdown_out import page_markdown

DIST = ROOT / "dist"


def pages():
    out = [pages_home.home()] + pages_i18n.all_pages() + pages_countries.all_pages() + pages_platform.all_pages() + [pages_apps.apps_index()]
    for p in PRODUCTS:
        out += [pages_apps.product_page(p)] + pages_apps.feature_pages(p)
    out += pages_apps.mobile_pages() + pages_hardware.all_pages() + [pages_misc.ecosystem(), pages_misc.tinkerspace(), pages_misc.about()]
    out += pages_guides.all_pages() + pages_compare.all_pages() + docs.all_pages() + [pages_misc.not_found()]
    return out


def check(all_pages, out):
    """Every page has a unique path, title and description, and every local link and asset resolves."""
    for field in ("path", "title", "description"):
        seen = {}
        for p in all_pages:
            value = getattr(p, field)
            if value in seen:
                raise ValueError(f"Duplicate {field}: {value!r} on /{p.path} and /{seen[value].path}")
            seen[value] = p
    missing = []
    for p in all_pages:
        html = (out / p.file).read_text(encoding="utf-8")
        for ref in re.findall(r'(?:href|src)="(/[^"#?]*)', html):
            target = out / ref.lstrip("/")
            if not (target.is_file() or (target / "index.html").is_file()):
                missing.append(f"/{p.path} -> {ref}")
    if missing:
        raise FileNotFoundError("Broken local links:\n  " + "\n  ".join(sorted(set(missing))[:60]))


def build(out=DIST):
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    brand.copy_assets(out)
    docs.copy_images(out)
    shutil.copytree(ROOT / "assets/deployments", out / "assets/deployments", ignore=shutil.ignore_patterns("*.md"))
    (out / "assets/site.css").write_text(brand.tokens_css() + "\n" + brand.motion_css() + "\n" + (ROOT / "src/site.css").read_text(encoding="utf-8"), encoding="utf-8")
    for name in ("site.js", "docs-search.js"):
        shutil.copy2(ROOT / "src" / name, out / "assets" / name)
    import hashlib
    from sitegen import layout
    for f in ("site.css", "site.js", "docs-search.js", "box-open.css", "scroll-reveal.js", "theme-reveal.js"):
        layout.ASSET_VERSION[f"/assets/{f}"] = hashlib.sha256((out / "assets" / f).read_bytes()).hexdigest()[:10]
    all_pages = pages()
    for p in all_pages:
        target = out / p.file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(p), encoding="utf-8")
        if not p.noindex:
            (out / p.path / "index.md").write_text(page_markdown(p), encoding="utf-8")
    search = [p.search for p in all_pages if hasattr(p, "search")]
    files = {"sitemap.xml": crawl.sitemap(all_pages), "robots.txt": crawl.robots(), "llms.txt": crawl.llms(),
             "llms-full.txt": crawl.llms_full(), "_headers": crawl.headers(), "_redirects": crawl.redirects(), "site.webmanifest": crawl.manifest(),
             "docs/search-index.json": json.dumps(search, ensure_ascii=False, separators=(",", ":"))}
    if SITE.get("indexnow_key"):
        files[f"{SITE['indexnow_key']}.txt"] = SITE["indexnow_key"]
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")
    check(all_pages, out)
    for name, text in crawl.legacy_stubs().items():
        target = ROOT / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    return all_pages


if __name__ == "__main__":
    built = build()
    print(f"Built {len(built)} pages into {DIST.relative_to(ROOT)}/ and verified every local link.")
