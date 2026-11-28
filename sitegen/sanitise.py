"""An allowlist HTML sanitiser for rendered docs Markdown: known tags and attributes only, safe URL schemes only."""
from html import escape
from html.parser import HTMLParser

TAGS = {"a", "abbr", "b", "blockquote", "br", "caption", "code", "dd", "del", "details", "div", "dl", "dt", "em", "figcaption",
        "figure", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "i", "img", "ins", "kbd", "li", "mark", "ol", "p", "picture", "pre",
        "s", "samp", "small", "source", "span", "strong", "sub", "summary", "sup", "table", "tbody", "td", "tfoot", "th",
        "thead", "tr", "u", "ul", "var"}
VOID = {"br", "hr", "img", "source"}
DROP_CONTENT = {"script", "style", "iframe", "object", "embed", "template", "noscript", "svg", "math", "form", "textarea", "select"}
ATTRS = {"*": {"id", "class", "title", "lang", "dir"}, "a": {"href", "name"}, "img": {"src", "alt", "width", "height", "loading"},
         "source": {"srcset", "media", "type"}, "td": {"colspan", "rowspan", "align"}, "th": {"colspan", "rowspan", "align", "scope"},
         "ol": {"start", "type"}, "details": {"open"}, "code": {"class"}}
URL_ATTRS = {"href", "src", "srcset"}
SAFE_SCHEMES = ("http:", "https:", "mailto:", "in-app:")


def safe_url(value):
    v = "".join(value.split()).lower()  # browsers drop tabs and newlines inside a scheme
    if ":" not in v.split("/")[0].split("?")[0].split("#")[0]:
        return True  # relative, root-relative, fragment or query
    return v.startswith(SAFE_SCHEMES)


class Cleaner(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.drop, self.open = [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag in DROP_CONTENT:
            self.drop += tag not in VOID
            return
        if self.drop or tag not in TAGS:
            return
        allowed = ATTRS["*"] | ATTRS.get(tag, set())
        kept = []
        for name, value in attrs:
            if name not in allowed or value is None and name not in {"open"}:
                continue
            urls = [part.strip().split(" ")[0] for part in (value or "").split(",")] if name == "srcset" else [value or ""]
            if name in URL_ATTRS and not all(safe_url(u) for u in urls):
                continue
            kept.append(f' {name}="{escape(value or "", quote=True)}"' if value is not None else f" {name}")
        self.out.append(f"<{tag}{''.join(kept)}>")
        if tag not in VOID:
            self.open.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag in self.open and tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in DROP_CONTENT:
            self.drop = max(0, self.drop - 1)
            return
        if self.drop or tag not in TAGS or tag in VOID or tag not in self.open:
            return
        while self.open:
            last = self.open.pop()
            self.out.append(f"</{last}>")
            if last == tag:
                break

    def handle_data(self, data):
        if not self.drop:
            self.out.append(escape(data, quote=False))


def clean(html):
    cleaner = Cleaner()
    cleaner.feed(html)
    cleaner.close()
    return "".join(cleaner.out) + "".join(f"</{t}>" for t in reversed(cleaner.open))
