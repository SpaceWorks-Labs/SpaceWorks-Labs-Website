"""Markdown copies of every page for AI agents (`/<path>/index.md`), content-equivalent to the HTML main region."""
import re
from html import unescape
from html.parser import HTMLParser
from .core import URL

SKIP = {"svg", "script", "style", "button", "form", "template", "noscript", "figure"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr", "path", "use", "polygon", "circle", "rect"}


class ToMarkdown(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.href, self.list_depth, self.row, self.rows, self.cell, self.in_li = [], 0, None, 0, None, None, None, 0

    def emit(self, text):
        (self.cell if self.cell is not None else self.out).append(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.skip:
            if tag not in VOID:
                self.skip += 1
            return
        if tag in SKIP or (tag == "nav" and "crumbs" in (a.get("class") or "")) or "sr-only" in (a.get("class") or "") or a.get("aria-hidden") == "true":
            if tag not in VOID:
                self.skip = 1
            return
        if tag in {"h1", "h2", "h3", "h4"}:
            self.emit("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in {"p", "blockquote", "dl", "section", "article", "div"} and self.cell is None and not self.in_li:
            self.emit("\n\n")
        elif tag in {"ul", "ol"}:
            self.list_depth += 1
        elif tag == "li":
            self.in_li += 1
            self.emit("\n" + "  " * (self.list_depth - 1) + "- ")
        elif tag in {"dt"}:
            self.emit("\n- **")
        elif tag == "dd":
            self.emit(": ")
        elif tag in {"strong", "b"}:
            self.emit("**")
        elif tag == "code":
            self.emit("`")
        elif tag == "br":
            self.emit("  \n")
        elif tag == "a" and a.get("href"):
            href = a["href"]
            self.href = URL + href.lstrip("/") if href.startswith("/") else href
            self.emit("[")
        elif tag == "table":
            self.rows = []
        elif tag == "tr":
            self.row = []
        elif tag in {"td", "th"} and self.row is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if self.skip:
            if tag not in VOID:
                self.skip -= 1
            return
        if tag in {"strong", "b"}:
            self.emit("**")
        elif tag == "dt":
            self.emit("**")
        elif tag == "code":
            self.emit("`")
        elif tag == "li":
            self.in_li = max(0, self.in_li - 1)
        elif tag == "a" and self.href:
            self.emit(f"]({self.href})")
            self.href = None
        elif tag in {"ul", "ol"}:
            self.list_depth = max(0, self.list_depth - 1)
            self.emit("\n")
        elif tag in {"td", "th"} and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()).replace("|", "/"))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        elif tag == "table" and self.rows:
            width = max(len(r) for r in self.rows)
            lines = ["| " + " | ".join(r + [""] * (width - len(r))) + " |" for r in self.rows]
            lines.insert(1, "|" + " --- |" * width)
            self.out.append("\n\n" + "\n".join(lines) + "\n")
            self.rows = None

    def handle_startendtag(self, tag, attrs):
        if not self.skip and tag == "br":
            self.emit("  \n")

    def handle_data(self, data):
        if not self.skip and data:
            # Collapse whitespace but keep one space at either edge, so "read the [docs](...) first" keeps its spaces.
            text = " ".join(data.split())
            self.emit((" " if data[0].isspace() else "") + text + (" " if data[-1].isspace() and text else ""))


def page_markdown(page):
    parser = ToMarkdown()
    parser.feed(page.body)
    # Adjacent links (button rows) get a separator; runs of spaces inside a line collapse to one.
    text = re.sub(r"(?<=\S) {2,}(?=\S)", " ", "".join(parser.out).replace(")[", ") · ["))
    lines, blank = [], 0
    for line in text.splitlines():
        line = line.rstrip()
        blank = blank + 1 if not line else 0
        if blank <= 1:
            lines.append(line)
    body = "\n".join(lines).strip()
    return f"---\ntitle: {page.title}\ndescription: {page.description}\nurl: {page.url}\nupdated: {page.lastmod}\n---\n\n{unescape(body)}\n"
