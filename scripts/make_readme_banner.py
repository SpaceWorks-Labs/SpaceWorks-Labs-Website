"""Rebuild docs/readme/banner-light.svg and banner-dark.svg, the README banner for this repository.

    python3 scripts/make_readme_banner.py      # needs: pip install fonttools brotli (only for this script)

It reuses the design system's own banner generator (design/brand/readme/make-banner.py): the same 1280 x 320 card,
the unmodified lockup from design/logo/, Gilroy ExtraBold and Outfit from design/fonts/ outlined to paths, and the
brand swatches. Only the words change, so the banner says what this repository is.
"""
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # never leave __pycache__ inside the design/ submodule

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("make_banner", ROOT / "design/brand/readme/make-banner.py")
mb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mb)

TITLE = "Website"
LINES = ("Run the space. Not the spreadsheets.", "The public site and docs for Space Works.")
DESC = "Space Works website. Run the space. Not the spreadsheets. The public site and docs for Space Works."


def build(dark, title_font, body_font):
    svg = mb.build(dark, title_font, body_font)
    old_t1 = mb.text_path(title_font, "Design system", 56, 80, 188, -1.5)
    old_t2 = mb.text_path(body_font, "Logo, colour, type, tokens, motion and UX", 20, 80, 236)
    old_t3 = mb.text_path(body_font, "for every Space Works product.", 20, 80, 262)
    new_t1 = mb.text_path(title_font, TITLE, 56, 80, 188, -1.5)
    new_t23 = mb.text_path(body_font, LINES[0], 20, 80, 236) + mb.text_path(body_font, LINES[1], 20, 80, 262)
    for old, new in ((old_t1, new_t1), (old_t2 + old_t3, new_t23)):
        assert old in svg
        svg = svg.replace(old, new)
    svg = svg.replace("<title id=\"t\">Space Works Design system</title>", "<title id=\"t\">Space Works website</title>")
    return svg.replace("Space Works Design system. Logo, colour, type, tokens, motion and UX for every Space Works product.", DESC)


if __name__ == "__main__":
    title_font = mb.load_font("Gilroy-ExtraBold.woff2")
    body_font = mb.load_font("Outfit-Variable.woff2", {"wght": 400})
    out_dir = ROOT / "docs" / "readme"
    out_dir.mkdir(parents=True, exist_ok=True)
    for dark, name in ((False, "light"), (True, "dark")):
        out = out_dir / f"banner-{name}.svg"
        out.write_text(build(dark, title_font, body_font), encoding="utf-8", newline="\n")
        print(out, out.stat().st_size, "bytes")
