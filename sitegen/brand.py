"""The Space Works mark and every design-system asset the site serves, taken from the `design/` submodule."""
from pathlib import Path
import re
import shutil
import struct
from .core import DESIGN

SYMBOL_MAX_X = 62.0  # in the 360 x 58 lockup the symbol occupies x <= 61.7; the wordmark starts at 3.7 but spans to 343


def _split_lockup(name):
    svg = (DESIGN / "logo" / name).read_text(encoding="utf-8")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    paths = re.findall(r"<path\b[^>]*/>", inner)
    symbol, word = [], []
    for p in paths:
        xs = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", re.search(r' d="([^"]+)"', p).group(1))[::2]]
        (symbol if max(xs) <= SYMBOL_MAX_X else word).append(p)
    if len(symbol) < 6 or len(word) != 1:
        raise ValueError(f"Unexpected lockup geometry in {name}")
    return "".join(symbol), "".join(word)


SPRITE = "/brand/logo-sprite.svg"


def logo_sprite():
    """One cached sprite holding the symbol and wordmark of the light and reversed lockups as separate symbols."""
    symbols = []
    for name, key in (("lockup-horizontal.svg", "lt"), ("lockup-horizontal-reversed.svg", "dk")):
        sym, word = _split_lockup(name)
        symbols.append(f'<symbol id="{key}-sym" viewBox="0 0 360 58">{sym}</symbol>'
                       f'<symbol id="{key}-word" viewBox="0 0 360 58">{word}</symbol>')
    return f'<svg xmlns="http://www.w3.org/2000/svg">{"".join(symbols)}</svg>\n'


def lockup():
    """The horizontal lockup, light and reversed; CSS shows one per theme. The symbol is its own layer so the
    box-open hover (design/motion/box-open) can hide it while the animated box plays over it."""
    svgs = "".join(
        f'<svg class="logo-{key}" viewBox="0 0 360 58" aria-hidden="true" focusable="false">'
        f'<use class="sw-logo-sym" href="{SPRITE}#{key}-sym"/><use href="{SPRITE}#{key}-word"/></svg>'
        for key in ("lt", "dk"))
    return f'<span class="sw-logo" data-logo>{svgs}<span class="sw-logo-box" aria-hidden="true"></span></span>'


def box_markup():
    return (DESIGN / "motion/box-open/box-open-markup.html").read_text(encoding="utf-8").strip()


def tokens_css():
    """tokens.css with font URLs pointing at /fonts/, where the build copies the design-system fonts."""
    css = (DESIGN / "tokens/tokens.css").read_text(encoding="utf-8")
    return css.replace('url("../fonts/', 'url("/fonts/')


def motion_css():
    parts = [DESIGN / "motion/scroll-reveal/scroll-reveal.css", DESIGN / "motion/theme-reveal/theme-reveal.css",
             DESIGN / "motion/page-enter/page-enter.css", DESIGN / "motion/route-transition/route-transition.css",
             DESIGN / "motion/sidebar/sidebar.css"]
    return "\n".join(p.read_text(encoding="utf-8") for p in parts)


COPIES = {
    "fonts": ["Gilroy-ExtraBold.woff2", "Gilroy-Light.woff2", "Outfit-Variable.woff2", "Unbounded-Variable.woff2"],
    "icons": ["favicon.svg", "icon-32.png", "icon-180.png", "icon-192.png", "icon-512.png", "og-1200x630.png"],
    "logo": ["symbol.svg", "symbol-one-colour-ink.svg", "lockup-horizontal.svg", "lockup-horizontal-reversed.svg", "app-icon.png"],
}


def favicon_ico():
    """/favicon.ico for browsers and crawlers that only ask for it (Bing among them), packing the design-system
    16, 32 and 192 px PNGs as PNG entries, which every current browser and Windows reads."""
    images = [(size, (DESIGN / "icons" / f"icon-{size}.png").read_bytes()) for size in (16, 32, 192)]
    offset = 6 + 16 * len(images)
    entries = b""
    for size, data in images:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    return struct.pack("<HHH", 0, 1, len(images)) + entries + b"".join(d for _, d in images)


def copy_assets(out: Path):
    for folder, names in COPIES.items():
        target = out / ("fonts" if folder == "fonts" else "brand")
        target.mkdir(parents=True, exist_ok=True)
        for name in names:
            shutil.copy2(DESIGN / folder / name, target / name)
    shutil.copytree(DESIGN / "fonts/LICENSES", out / "fonts/LICENSES", dirs_exist_ok=True)
    assets = out / "assets"
    assets.mkdir(exist_ok=True)
    shutil.copy2(DESIGN / "motion/box-open/box-open.css", assets / "box-open.css")
    shutil.copy2(DESIGN / "motion/scroll-reveal/scroll-reveal.js", assets / "scroll-reveal.js")
    shutil.copy2(DESIGN / "motion/theme-reveal/theme-reveal.js", assets / "theme-reveal.js")
    (assets / "box-open.html").write_text(box_markup(), encoding="utf-8")
    (out / "brand/logo-sprite.svg").write_text(logo_sprite(), encoding="utf-8")
    (out / "favicon.ico").write_bytes(favicon_ico())
    for src, name in (("compressed/patch-animated.webp", "patch-loop.webp"), ("dark/compressed/patch-animated.webp", "patch-loop-dark.webp"),
                      ("original/frames/patch-01-idle.png", "patch-still.png"), ("dark/compressed/patch.webp", "patch-still-dark.webp")):
        shutil.copy2(DESIGN / "mascot" / src, out / "brand" / name)
