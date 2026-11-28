"""The landing page: the design-system scroll story, then one section per part of the ecosystem."""
import xml.etree.ElementTree as ET
from . import blocks as b, schema
from .brand import box_markup
from .content import AREAS, PRODUCTS, HARDWARE, MOBILE, FAQ, DEPLOYMENTS
from .core import ROOT, SITE, e, gh, pill, Page
from .layout import gh_count_text
from .icons import icon
from .pages_i18n import alternates
from .pages_platform import hub_node

HUB = SITE["hub"]
AREA_DOTS = ["c-sky", "c-citron", "c-yellow", "c-orange", "c-teal"]


def qr_path():
    root = ET.parse(ROOT / "assets/qr.svg").getroot()
    paths = [n.attrib["d"] for n in root if n.tag.endswith("path") and n.get("stroke") == "#000000"]
    return root.attrib["viewBox"], paths[0]


def preview():
    rows = [("01", "item-teal", "Arduino Uno", "ARD-001 · Electronics", "A-03", "pill-success", "12 available"),
            ("02", "item-orange", "Raspberry Pi 4", "RPI-004 · Electronics", "A-04", "pill-warn", "2 left"),
            ("03", "item-sky", "Breadboard", "BRD-001 · Components", "B-01", "pill-info", "24 available"),
            ("04", "item-teal", "Cordless drill 07", "DRL-007 · Tools", "C-12", "pill-neutral", "On loan")]
    trs = "".join(f'<tr><td><span class="item-icon {c}" aria-hidden="true">{n}</span><span><strong>{e(t)}</strong><small>{e(s)}</small></span></td>'
                  f'<td>{e(loc)}</td><td><span class="pill {pc}">{e(st)}</span></td></tr>' for n, c, t, s, loc, pc, st in rows)
    return f'''<figure class="preview" aria-label="Example inventory screen with sample data">
  <figcaption><span>Space Works / Inventory</span><span>Sample data</span></figcaption>
  <div class="preview-window">
    <aside class="preview-side" aria-hidden="true"><span class="active">Inventory</span><span>Requests</span><span>Machines</span><span>Events</span><span>Bookings</span><span>Shop</span></aside>
    <div class="preview-main"><div class="preview-head"><strong>Inventory</strong><span class="preview-search">{icon("search", 16)} Parts, tools, materials</span></div>
      <table><thead><tr><th scope="col">Item</th><th scope="col">Shelf</th><th scope="col">Status</th></tr></thead><tbody>{trs}</tbody></table></div>
  </div>
</figure>'''


def hero():
    return f'''<div class="sw-hub-seq" data-hero-seq>
  <div class="sw-hub-seq-scene" data-seq="scene">
    <div class="sw-hub-seq-backdrop" data-seq="backdrop"></div>
    <div class="sw-hub-seq-copy" data-seq="copy">
      <div class="sw-land-pattern" aria-hidden="true"></div>
      <div class="wrap home-hero">
        <div class="splash" data-splash aria-hidden="true"><div class="sw-box once">{box_markup()}</div></div>
        <p class="eyebrow">Free, open-source makerspace software</p>
        <h1 id="page-title">Run the space.<br><span>Not the spreadsheets.</span></h1>
        <p class="lead">Lend tools with a scan and a photo, run machines and print queues, host events, take bookings, keep members, sell kits and take donations with a receipt for every payment, all on a server you control.</p>
        <div class="actions">{b.btn("Set up your space", "#install", "emphasis")}{b.btn("Explore the platform", "/platform/", "neutral")}{b.btn("Compare", "/compare/", "ghost")}</div>
        <p class="hero-note">Free. Self-hosted. Built in a makerspace and used by {e(DEPLOYMENTS["members"])} members.{f' <a href="{gh(HUB["repo"])}">{gh_count_text()} on GitHub</a>.' if gh_count_text() else ""}</p>
        <div class="tone-band" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
      </div>
    </div>
    <div class="sw-hub-seq-stage" data-seq="stage"><div class="wrap"><div class="sw-hub-seq-frame" data-seq="frame"><div data-seq="figure">{preview()}</div></div></div></div>
    <div class="sw-hub-seq-reveal" data-seq="reveal">
      <div class="wrap sw-hub-intro"><p class="eyebrow">One install, every area</p>
        <h2 class="reveal-title">Inventory, machines, events, bookings, members and a shop. Switch on what you use.</h2>
        <ul class="area-chips">{"".join(f'<li><a href="/platform/{a["slug"]}/"><span class="dot {AREA_DOTS[i % len(AREA_DOTS)]}" aria-hidden="true"></span>{e(a["name"])}</a></li>' for i, a in enumerate(AREAS))}</ul>
        <div class="actions">{b.btn("See every area", "/platform/")}{b.btn("Choose a standalone app", "/apps/", "neutral")}</div></div>
    </div>
  </div>
</div>'''


def deployments():
    sites = "".join(f'<li><a href="{e(s["url"])}"><img src="/assets/deployments/tinkerspace.png" width="960" height="189" alt="TinkerSpace by TinkerHub" loading="lazy">'
                    f'<span class="dep-name">{e(s["name"])}</span><span class="dep-place">{e(s["place"])}</span></a></li>' for s in DEPLOYMENTS["sites"])
    return f'''<section class="section deployments" aria-labelledby="deployed-title"><div class="wrap dep-inner" data-reveal>
  <div><p class="eyebrow">Where it runs</p><h2 id="deployed-title">Built in a makerspace. Running in two.</h2>
    <p class="para">{e(DEPLOYMENTS["home"])}</p><p><a class="text-link" href="/tinkerspace/">How Kochi and Calicut run on Space Works{icon("arrow-right", 18)}</a></p></div>
  <ul class="dep-list">{sites}</ul>
  <p class="dep-metric"><strong>{e(DEPLOYMENTS["members"])}</strong><span>members using Space Works</span></p>
</div></section>'''


def ledger():
    """The handover story beside a pinned record (design/motion/scroll-reveal `sw-hub-scrolly`): each step that reaches
    the middle of the screen adds its row to the record. Phones, reduced motion and no-JS get the full record at once."""
    vb, d = qr_path()
    steps = [("Requested", "A member asks for the drill", "From the public catalogue, signed in with their own account. Staff see the request and its history."),
             ("Accepted", "Staff decide at the console", "Accepting reserves the drill, so nobody else can borrow the same unit before the handover."),
             ("Issued", "No scan, no handover", "Staff scan the box QR label and take an issue photo. Without both, the drill cannot leave the desk."),
             ("Returned", "Back where it belongs", "A return photo and a remark close the loan. Every row is append-only, so the story cannot be edited later.")]
    step_html = "".join(f'<li class="sw-hub-scrolly-step" data-step="{i}"><span class="sw-hub-scrolly-index">{i:02d}</span>'
                        f'<span class="sw-hub-scrolly-state">{e(st)}</span><h3 class="sw-hub-scrolly-title">{e(t)}</h3>'
                        f'<p class="sw-hub-scrolly-body">{e(body)}</p></li>' for i, (st, t, body) in enumerate(steps, 1))
    return f'''<section class="section section-alt" aria-labelledby="lending-title"><div class="wrap">
  <div class="section-head" data-reveal><p class="eyebrow">Shared tools. Clear handovers.</p><h2 id="lending-title">Out into the world. Back where it belongs.</h2>
    <p class="para">A tool can change hands without losing its story. Requests, QR scans, photos and return notes stay together in one record that nobody can edit after the fact.</p></div>
  <div class="sw-hub-scrolly" data-scrolly>
    <ol class="sw-hub-scrolly-steps">{step_html}</ol>
    <div class="sw-hub-scrolly-pin">
  <article class="ledger" aria-labelledby="ledger-title" data-ledger>
    <header><h3 id="ledger-title">Loan 2391 · Drill 07</h3><span>Borrower <b>A. Okafor</b></span></header>
    <ol>
      <li data-row="1"><span class="rid">#18340</span><div><strong>Requested</strong><p>Signed-in member, public catalogue</p></div><span class="rwhen">Mon 10:14</span></li>
      <li data-row="2"><span class="rid">#18352</span><div><strong>Accepted</strong><p>Decided at the staff console</p></div><span class="rwhen">Mon 11:30</span></li>
      <li data-row="3"><span class="rid">#18371</span><div><strong>Issued</strong><p class="evidence"><svg viewBox="{vb}" shape-rendering="crispEdges" aria-hidden="true"><path d="{d}" stroke="currentColor" fill="none"/></svg>Box 3B scanned, issue photo on file</p></div><span class="rwhen">Mon 14:02</span></li>
      <li data-row="4"><span class="rid">#18455</span><div><strong>Returned</strong><p>“Chuck sticks a little.” Photo and note on file</p></div><span class="rwhen">Fri 17:41</span></li>
    </ol>
    <footer><span class="pill pill-success">Closed</span> Four rows, added in order and never edited.</footer>
  </article>
  <p class="more"><a class="text-link" href="/platform/inventory/">How lending works{icon("arrow-right", 18)}</a></p>
    </div>
  </div>
</div></section>'''


def explorer():
    """Areas explorer: a tab per area, its panel wipes in (design/motion/page-enter `sw-hub-area-panel`)."""
    tabs = "".join(f'<button type="button" role="tab" id="tab-{a["slug"]}" aria-controls="panel-{a["slug"]}" aria-selected="{str(i == 0).lower()}"'
                   f' tabindex="{0 if i == 0 else -1}"><span class="dot {AREA_DOTS[i % len(AREA_DOTS)]}" aria-hidden="true"></span>{e(a["name"])}</button>'
                   for i, a in enumerate(AREAS))
    panels = []
    for a in AREAS:
        mods = [m for m in a.get("modules", [])][:6]
        links = "".join(f'<li><a href="/platform/{a["slug"]}/{m["slug"]}/">{e(m["name"])}</a></li>' for m in mods if len(a.get("modules", [])) > 1)
        panels.append(f'<div class="sw-hub-area-panel area-panel" role="tabpanel" id="panel-{a["slug"]}" aria-labelledby="tab-{a["slug"]}">'
                      f'<div><h3>{e(a["name"])}</h3><p class="para">{e(a["definition"])}</p>{b.checklist(a.get("items", [])[:4])}'
                      f'<p class="more"><a class="btn btn-primary" href="/platform/{a["slug"]}/">Explore {e(a["name"])}{icon("arrow-right", 18)}</a></p></div>'
                      f'{f"<div><p class=small-title>Modules and features</p><ul class=panel-links>{links}</ul></div>" if links else ""}</div>')
    return f'''<section id="areas" class="section" aria-labelledby="areas-title"><div class="wrap" data-reveal>
  <div class="section-head"><p class="eyebrow">The platform</p><h2 id="areas-title">Every area of a shared space</h2>
    <p class="para">Pick an area to see what it covers. Each one has its own page, and every module inside it has one too.</p></div>
  <div class="explorer" data-explorer><div class="explorer-tabs" role="tablist" aria-label="Platform areas">{tabs}</div>{"".join(panels)}</div>
  <p class="more"><a class="text-link" href="/platform/modules/">See every module in one table{icon("arrow-right", 18)}</a></p>
</div></section>'''


def picker():
    areas = [("inventory", "Inventory and lending", "Catalogue, requests, handouts and returns, QR labels, stocktake", True),
             ("machines", "Machines", "Registry, machine access, service and 3D print queues", True),
             ("events", "Events", "Tickets, hackathons, offline QR check-in, badges", False),
             ("bookings", "Bookings", "Rooms and resources, recurring slots, calendar feeds", False)]
    addons = [("membership", "Membership", "Plans, renewals, guest passes and member cards", True),
              ("payments", "Online payments", "Stripe or Razorpay; without it, debts are settled at the desk", False),
              ("reports", "Reports and analytics", "A report for every module, plus finance", True),
              ("chat", "Chat alerts", "Telegram, Slack, Discord, Mattermost, webhooks", False)]
    later = [("/platform/shop/", "Shop", "Kits, consumables and merch at the desk and online for pickup"),
             ("/platform/membership/presence-check-in/", "Presence", "Time-limited check-in and who is here now"),
             ("/platform/payments/donations-and-sponsors/", "Donations", "A donation page, campaigns, sponsors and receipts")]
    def box(key, label, small, on, cls="area"):
        return (f'<label class="{cls}"><span class="aname">{e(label)}<small>{e(small)}</small></span>'
                f'<input type="checkbox" data-area="{key}" data-label="{e(label)}"{" checked" if on else ""}></label>')
    presets = [("Tool library", "inventory,membership,reports"), ("Makerspace", "inventory,machines,events,membership,reports"),
               ("Events", "events,reports"), ("Bookings", "bookings,reports")]
    return f'''<section id="install" class="section" aria-labelledby="install-title"><div class="wrap" data-reveal>
  <div class="section-head"><p class="eyebrow">Your space. Your setup.</p><h2 id="install-title">Pick your areas. Run one command.</h2>
    <p class="para">Lend tools, run a whole makerspace, host events or take bookings: it is the same install, and what you leave out simply is not there.</p></div>
  <div class="picker-grid">
    <div class="picker">
      <div class="segmented" role="group" aria-label="Start from">{"".join(f'<button type="button" data-preset="{v}">{e(t)}</button>' for t, v in presets)}</div>
      <fieldset class="areas"><legend class="small-title">Areas</legend>{"".join(box(*a) for a in areas)}</fieldset>
      <fieldset class="areas"><legend class="small-title">Add to any setup</legend>{"".join(box(*a, cls="area addon") for a in addons)}</fieldset>
      <div class="areas"><h3 class="small-title" id="after-install">Switch on after install</h3>
        <ul class="area-links" aria-labelledby="after-install">{"".join(f'<li><a class="area" href="{h}"><span class="aname">{e(t)}<small>{e(s)}</small></span>{icon("arrow-right", 18)}</a></li>' for h, t, s in later)}</ul></div>
      <p class="note">Personal accounts, backups, notifications and email are always on. The shop, presence and donations are switched on in Areas &amp; add-ons once your space is running, and any area can be changed later.</p>
    </div>
    <div class="stage">
      <div class="terminal">
        <div class="terminal-bar"><span>Terminal preview</span><button class="copy" type="button" data-copy-text="{e(HUB["install"])}">{icon("copy", 16)}<span>Copy command</span></button></div>
        <pre class="transcript"><code><span class="prompt" aria-hidden="true">$ </span>curl -fsSL \\
    https://raw.githubusercontent.com/SpaceWorks-Labs/SpaceWorks/main/install.sh \\
    | bash</code>
<span class="out">Deployment summary</span>
<span class="out" data-summary>  Areas: inventory,machines,membership,reports; edition: makerspace</span></pre>
        <form class="terminal-prompt" data-terminal-form hidden><label class="sr-only" for="terminal-command">Terminal command</label>
          <span class="prompt" aria-hidden="true">$</span><input id="terminal-command" type="text" autocomplete="off" autocapitalize="none" spellcheck="false" enterkeyhint="send"></form>
        <p class="terminal-response" data-terminal-response role="status"></p>
      </div>
      <p class="note">On a 64-bit Linux server, as a user with sudo. The installer asks every question first and changes nothing until you confirm. <a href="{gh(HUB["repo"], "blob/main/install.sh")}">Read install.sh</a></p>
    </div>
  </div>
</div></section>'''


def home():
    app_rows = [{"href": f"/{p['slug']}/", "title": p["name"], "text": p["card"], "tag": pill(p["status"]), "meta": f"Version {p['version']}"} for p in PRODUCTS]
    if MOBILE:
        app_rows.append({"href": "/mobile/", "title": MOBILE["name"], "text": MOBILE["definition"], "tag": pill("in development"), "meta": "Android and iOS"})
    hw = b.cards([{"href": f"/hardware/{i['slug']}/", "title": i["name"], "text": i["definition"], "tag": pill(i["status"])} for i in HARDWARE["items"][:6]], "cards-3")
    eco = '''<div class="eco-map" aria-label="How the Space Works ecosystem fits together">
  <div class="eco-core"><p class="eyebrow">Your server</p><h3>Space Works platform</h3><p>Inventory, machines, events and hackathons, bookings, members and ID cards, shop, payments, notifications and reports in one install.</p>
    <ul class="chips"><li>Public pages</li><li>Member area</li><li>Staff console</li><li>Kiosk stations</li><li>Display screens</li><li>Android and iOS apps</li></ul></div>
  <div class="eco-side"><p class="eyebrow">Or one job at a time</p><h3>Standalone apps</h3><p>Inventory, Machines, Events, Bookings, Organization and Workspace, each with its own install and database, connected by REST APIs and signed webhooks.</p></div>
  <div class="eco-side"><p class="eyebrow">Your devices</p><h3>Hardware</h3><p>Camera QR scanning, label sheets, card printing, kiosks and the Device Adapter API for printers, label printers and shelf pointers.</p></div>
</div>'''
    foundations = [("Encrypted, signed backups", "Each space is sealed to its own keys, the archive is signed, and restore checks the signature before it decrypts anything."),
                   ("Safe updates", "Updates come from GitHub releases with a backup first and a rollback if the new version fails its health check."),
                   ("Move a space between servers", "Export one makerspace with its records, photos and money, and import it on another server."),
                   ("Private by design", "Personal data is encrypted per space, secrets are encrypted at rest, and evidence and the audit log cannot be edited.")]
    found = '<div class="tiles">' + "".join(f'<div class="tile"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in foundations) + "</div>"
    facts_rows = [("What it is", "Free, open-source, self-hosted makerspace management software"),
                  ("Made for", "Makerspaces, fab labs, hackerspaces, tool libraries, school and university labs, hardware startups and personal workshops"),
                  ("Covers", "Inventory and QR tool lending, machines and 3D printing, free and paid events and hackathons, bookings, memberships, ID cards, badges and certificates, presence check-in, a shop, donations, notifications by email, SMS, WhatsApp and chat, and payments with a numbered receipt for every one"),
                  ("Runs on", "Your own 64-bit Linux server with Docker Compose, for one makerspace or many"),
                  ("Licence", "AGPL-3.0-or-later, no licence fee and no payment fee"),
                  ("Made by", f'A maker, <a href="{e(SITE["founder"]["url"])}" rel="author">{e(SITE["founder"]["name"])}</a>'),
                  ("Used at", f'<a href="/tinkerspace/">TinkerHub Kochi and TinkerHub Calicut</a>, {e(DEPLOYMENTS["members"])} members'),
                  ("Source", f'<a href="{gh(HUB["repo"])}">github.com/SpaceWorks-Labs/SpaceWorks</a>' + (f", {gh_count_text()}" if gh_count_text() else ""))]
    summary = b.section("what", "Space Works in one paragraph", f'<p class="lead answer">{e(HUB["definition"])}</p>' + b.facts(facts_rows), eyebrow="What is Space Works?")
    mobile = b.section("mobile", "Take it to the workshop floor", (
        f'<div class="mobile-one"><div><span class="pill pill-info">In development</span><h3>Space Works for Android and iOS</h3>'
        f'<p class="para">{e(MOBILE["definition"])}</p><p class="more">{b.btn("About the mobile app", "/mobile/")}</p></div>'
        f'<ul class="mobile-feats">' + "".join(f'<li><a href="/mobile/{f["slug"]}/"><strong>{e(f["name"])}</strong><span>{e(f["definition"])}</span></a></li>' for f in MOBILE["features"]) + "</ul></div>"),
        eyebrow="One mobile app", alt=True) if MOBILE else ""
    built_in = b.section("built-in", "Built in, not bolted on", b.cards([
        {"href": "/platform/events/ticketing/", "title": "Free and paid events", "text": "Free or paid tickets with tiers, seats, add-ons, series passes and transfers, approvals, waitlists and QR, offline or PIN check-in."},
        {"href": "/platform/events/hackathons/", "title": "Hackathons", "text": "Applications with review stages, teams, mentors, volunteers, judging, finalists, prize payouts and travel reimbursements."},
        {"href": "/platform/events/certificates-and-badges/", "title": "Certificates and badges", "text": "Attendance and award certificates with a public verification page, event ID cards and role badges printed at the desk."},
        {"href": "/platform/membership/member-cards/", "title": "ID cards", "text": "Member and staff ID cards from the Card Studio designer, with a QR code that opens a public validity check."},
        {"href": "/platform/membership/wallet-passes/", "title": "Wallet passes", "text": "Member, programme and event cards in Apple Wallet and Google Wallet, updated when the card changes."},
        {"href": "/platform/notifications/", "title": "Notifications everywhere", "text": "An in-app inbox, email, SMS, WhatsApp, Telegram, Slack, Mattermost, Discord, app push and signed webhooks, each its own switch."},
        {"href": "/platform/operations/sign-in-and-security/", "title": "Sign-in and security", "text": "Passwords, passkeys, Google, Apple, OpenID Connect single sign-on and SMS codes, with two-step sign-in for every staff role."},
        {"href": "/platform/membership/member-profiles/", "title": "Maker profiles", "text": "One profile per member across every space, with projects, skills and verified hackathon results, shown publicly only with consent."},
        {"href": "/platform/payments/donations-and-sponsors/", "title": "Donations and sponsors", "text": "Campaigns, recurring pledges, a sponsor wall and tax-exempt receipts such as India 80G."}], "cards-3"),
        eyebrow="Also in every install", intro="Space Works covers the work around the tools too: events and hackathons, cards and certificates, notifications and sign-in, all in the same install.")
    learn = b.section("learn", "Learn it, then run it", b.cards([
        {"href": "/docs/", "title": "Documentation", "text": "Every guide for the platform, the six apps and the mobile apps: getting started, modules, role manuals, self-hosting and APIs.", "tone": "teal"},
        {"href": "/guides/makerspace-management-software/", "title": "What makerspace software should do", "text": "An answer-first guide to makerspace management: what it covers, who it is for and why self-host it.", "tone": "sky"},
        {"href": "/compare/", "title": "Compare makerspace software", "text": "Space Works side by side with other makerspace, fab lab and tool library tools, with sources and dates.", "tone": "orange"},
        {"href": "/design-system/", "title": "The Space Works design system", "text": "One brand, one set of tokens, one box that opens: the system every Space Works product is built from.", "tone": "citron"}], "cards-3"), eyebrow="Docs, guides and comparisons")
    story = b.section("story", "Built in a makerspace. Shared with everyone.",
                      '<blockquote class="story story-short"><p>I never had to buy every component and tool to learn hardware. I learned on shared equipment, by borrowing parts, breaking things and fixing them.</p>'
                      '<p>If Space Works helps one more space open its doors, someone else gets the start I got.</p><footer>— Shaan, who started Space Works</footer></blockquote>'
                      f'<p class="more"><a class="text-link" href="/about/">Why Space Works exists{icon("arrow-right", 18)}</a></p>', eyebrow="The story", alt=True)
    body = [hero(), summary, deployments(), ledger(),
            explorer(),
            built_in,
            picker(),
            b.section("ecosystem", "One ecosystem, every screen", eco + f'<p class="more"><a class="text-link" href="/ecosystem/">How it all fits together{icon("arrow-right", 18)}</a></p>', eyebrow="Ecosystem", alt=True),
            b.section("apps", "Need one part? Take just that.", b.cards(app_rows, "cards-3"), eyebrow="Standalone apps",
                      intro="Focused standalone apps for single jobs are in development, each with its own install and database; until they are released, the Space Works platform covers all of these areas in one installation. Workspace is a separate internal tool for your team."),
            b.section("hardware", "Works with the hardware you have", hw + f'<p class="more"><a class="text-link" href="/hardware/universal-device-adapters/">Connect your own machines with universal device adapters{icon("arrow-right", 18)}</a> <a class="text-link" href="/hardware/">Every hardware integration and its status{icon("arrow-right", 18)}</a></p>', eyebrow="Hardware", alt=True,
                      intro="One universal Device Adapter API lets a small signed bridge connect any 3D printer, laser cutter, CNC router, door, scanner or sensor you have to Space Works."),
            mobile,
            b.section("foundations", "Made to run. Built to stay yours.", found, eyebrow="With every install"),
            learn, story,
            b.section("faq", "Questions, answered", b.faq(FAQ), eyebrow="FAQ", alt=True)]
    page = Page(path="", title="Space Works: open-source makerspace management software",
                description="Free, open-source, self-hosted makerspace software: QR tool lending, machines and 3D printing, events, bookings, memberships, a shop and hardware.",
                body="\n".join(body), body_class="home", styles=["/assets/box-open.css"], splash=True, alternates=alternates())
    page.graph = [hub_node(), schema.item_list(page.url + "#apps", "Space Works apps", [(p["name"], f"{p['slug']}/") for p in PRODUCTS]),
                  schema.faq(FAQ, page.url)]
    return page
