"""Reusable page sections, all drawn from design-system tokens in assets/site.css."""
from .core import e, pill, Page
from .icons import icon
from . import schema


def hero(h1, lead, *, eyebrow="", para="", actions="", pills="", cls="", side=""):
    if side:
        return f'''<section class="page-hero hero-split {cls}" aria-labelledby="page-title">
  <div class="sw-land-pattern" aria-hidden="true"></div>
  <div class="wrap hero-grid"><div class="hero-inner">
    {f'<p class="eyebrow">{e(eyebrow)}</p>' if eyebrow else ""}
    <h1 id="page-title">{e(h1)}</h1>
    {f'<div class="pills">{pills}</div>' if pills else ""}
    <p class="lead">{e(lead)}</p>
    {f'<p class="para">{e(para)}</p>' if para else ""}
    {f'<div class="actions">{actions}</div>' if actions else ""}
  </div><aside class="glance" aria-label="At a glance">{side}</aside></div>
</section>'''
    return f'''<section class="page-hero {cls}" aria-labelledby="page-title">
  <div class="sw-land-pattern" aria-hidden="true"></div>
  <div class="wrap hero-inner">
    {f'<p class="eyebrow">{e(eyebrow)}</p>' if eyebrow else ""}
    <h1 id="page-title">{e(h1)}</h1>
    {f'<div class="pills">{pills}</div>' if pills else ""}
    <p class="lead">{e(lead)}</p>
    {f'<p class="para">{e(para)}</p>' if para else ""}
    {f'<div class="actions">{actions}</div>' if actions else ""}
  </div>
</section>'''


def btn(label, href, kind="primary", arrow=True, external=False):
    ic = icon("arrow-up-right", 18) if external else (icon("arrow-right", 18) if arrow else "")
    return f'<a class="btn btn-{kind}" href="{e(href)}">{e(label)}{ic}</a>'


def section(sid, title, inner, *, eyebrow="", intro="", alt=False, reveal=True, split=False):
    head = (f'<div class="section-head">{f"<p class=eyebrow>{e(eyebrow)}</p>" if eyebrow else ""}'
            f'<h2 id="{sid}-title">{e(title)}</h2>{f"<p class=para>{e(intro)}</p>" if intro else ""}</div>')
    cls = "section" + (" section-alt" if alt else "") + (" section-split" if split else "")
    return (f'<section id="{sid}" class="{cls}" aria-labelledby="{sid}-title">'
            f'<div class="wrap"{" data-reveal" if reveal else ""}>{head}<div class="section-body">{inner}</div></div></section>')


def tiles_list(items):
    """Capabilities as a bento grid of tiles with brand-colour accents."""
    return '<ul class="cap-grid sw-stagger">' + "".join(
        f'<li class="cap" data-tone="{TONES[i % len(TONES)]}">{icon("check", 20, "icon tick")}<p>{e(t)}</p></li>' for i, t in enumerate(items)) + "</ul>"


def ink_band(title, text, actions):
    """The Deep Ink island from the design-system landing page: one dark band with the main action."""
    return (f'<section class="ink-band" aria-labelledby="ink-title"><div class="wrap ink-inner" data-reveal><div><p class="eyebrow">Free and open source</p>'
            f'<h2 id="ink-title">{e(title)}</h2><p class="para">{e(text)}</p></div><div class="actions">{actions}</div></div></section>')


def checklist(items):
    return '<ul class="checklist">' + "".join(f"<li>{icon('check', 20, 'icon tick')}<span>{e(i)}</span></li>" for i in items) + "</ul>"


def steps(items):
    return '<ol class="steps">' + "".join(f'<li><span class="step-n" aria-hidden="true">{n:02d}</span><p>{e(s)}</p></li>'
                                          for n, s in enumerate(items, 1)) + "</ol>"


def roles(rows):
    body = "".join(f"<tr><th scope=row>{e(r['name'])}</th><td>{e(r['can'])}</td></tr>" for r in rows)
    return f'<div class="table-wrap"><table class="table"><thead><tr><th scope="col">Role</th><th scope="col">What they can do</th></tr></thead><tbody>{body}</tbody></table></div>'


def faq(items):
    return '<div class="faq-list">' + "".join(
        f'<details class="faq"><summary><h3>{e(i["q"])}</h3>{icon("chevron-down", 20, "icon chev")}</summary>'
        f'<div class="faq-a"><p>{e(i["a"])}</p></div></details>' for i in items) + "</div>"


TONES = ["teal", "citron", "sky", "yellow", "orange"]


def cards(rows, cls="", more="Read more"):
    """rows: dicts with href, title, text and optional tag (html), meta and tone (a brand colour accent)."""
    out = []
    for i, r in enumerate(rows):
        tone = r.get("tone") or TONES[i % len(TONES)]
        meta = f'<span class="card-meta">{e(r["meta"])}</span>' if r.get("meta") else ""
        out.append(f'<a class="card" data-tone="{tone}" href="{e(r["href"])}"><span class="card-top">{r.get("tag", "")}{meta}</span>'
                   f'<h3>{e(r["title"])}</h3><p>{e(r["text"])}</p><span class="card-more">{e(more)}{icon("arrow-right", 18)}</span></a>')
    return f'<div class="cards sw-stagger {cls}">' + "".join(out) + "</div>"


def facts(rows):
    return '<dl class="facts">' + "".join(f"<div><dt>{e(k)}</dt><dd>{v}</dd></div>" for k, v in rows if v) + "</dl>"


def terminal(cmd, label="On a Linux server", copy="Copy command"):
    return f'''<div class="terminal">
  <div class="terminal-bar"><span>{e(label)}</span><button class="copy" type="button" data-copy-text="{e(cmd)}">{icon("copy", 16)}<span>{e(copy)}</span></button></div>
  <pre class="transcript"><code><span class="prompt" aria-hidden="true">$ </span>{e(cmd)}</code></pre>
</div>'''


def callout(text, tone="info"):
    ic = {"info": "info", "warn": "triangle-alert", "success": "circle-check"}[tone]
    return f'<div class="callout callout-{tone}">{icon(ic, 20)}<p>{text}</p></div>'


def feature_page(f, *, path, crumbs, parent_name, parent_path, cta_label, siblings, software_node,
                 status=None, note="", docs_href="/docs/", docs=()):
    """One indexable page per feature, module or hardware integration."""
    by_slug = {s["slug"]: s for s in siblings}
    related = [by_slug[r] for r in f.get("related", []) if r in by_slug and r != f["slug"]]
    related += [s for s in siblings if s not in related and s["slug"] != f["slug"]][: max(0, 3 - len(related))]
    rel_cards = cards([{"href": s["href"], "title": s["name"], "text": s.get("definition", "")} for s in related[:6]])
    pills = pill(status) if status else ""
    actions = btn(cta_label, f"/{parent_path}#install" if parent_path else "/#install") + btn("Read the docs", docs_href, "neutral", arrow=False)
    glance_rows = [("Part of", f'<a href="/{parent_path}">{e(parent_name)}</a>')] + ([("Status", pills)] if pills else [])
    glance_rows += [("Capabilities", str(len(f.get("items", []))))] + ([("Roles", ", ".join(e(r["name"]) for r in f["roles"][:3]))] if f.get("roles") else [])
    side = ('<p class="small-title">At a glance</p><dl class="mini">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in glance_rows) + "</dl>"
            + (f'<p class="small-title glance-docs">Docs for this</p><ul class="glance-links">' + "".join(f'<li><a href="{h}">{e(t)}</a></li>' for t, h in docs) + "</ul>" if docs else ""))
    body = [hero(f["h1"], f["definition"], eyebrow=parent_name, para=f.get("summary", ""), actions=actions, side=side)]
    if note:
        body.append(f'<div class="wrap note-wrap">{callout(e(note), "warn" if str(status).lower() == "planned" else "info")}</div>')
    body.append(section("what", f"What {f['name']} does", tiles_list(f.get("items", [])), eyebrow="01 · Capabilities"))
    if f.get("how"):
        body.append(section("how", f"How {f['name']} works", steps(f["how"]), eyebrow="02 · Step by step", alt=True))
    if f.get("roles"):
        body.append(section("roles", "Who uses it", roles(f["roles"]), eyebrow="03 · Roles", split=True))
    if f.get("faqs"):
        body.append(section("faq", f"{f['name']}: questions and answers", faq(f["faqs"]), eyebrow="FAQ", alt=True, split=True))
    body.append(section("related", f"More from {parent_name}", rel_cards + f'<p class="more"><a class="text-link" href="/{parent_path}">All of {e(parent_name)}{icon("arrow-right", 18)}</a></p>', eyebrow="Related"))
    body.append(ink_band("Run it on your own server", "Space Works is free under AGPL-3.0-or-later. One command installs it on a 64-bit Linux server, and every area can be switched on later.",
                         btn("Set up your space", "/platform/#install", "emphasis") + btn("Read the docs", docs_href, "ink", arrow=False)))
    page = Page(path=path, title=f["title"], description=f["description"], body="\n".join(body), crumbs=crumbs)
    page.graph = [software_node] + ([schema.faq(f["faqs"], page.url)] if f.get("faqs") else []) + \
                 ([schema.howto(page, f"How {f['name']} works", f["how"])] if f.get("how") else [])
    return page
