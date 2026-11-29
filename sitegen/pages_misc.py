"""Ecosystem overview, the TinkerSpace case study and the not-found page."""
from . import blocks as b, schema
from .content import AREAS, PRODUCTS, MOBILE, DEPLOYMENTS
from .core import SITE, e, gh, pill, Page, URL
from .icons import icon
from .pages_platform import hub_node


def ecosystem():
    area_for = {"inventory": ("inventory", "Inventory and lending"), "machines": ("machines", "Machines"), "events": ("events", "Events"),
                "bookings": ("bookings", "Bookings"), "organization": ("membership", "Members and accounts"), "workspace": ("operations", "Running Space Works")}
    rows = "".join(f"<tr><th scope=row><a href='/{p['slug']}/'>{e(p['short'])}</a></th><td>{e(p['card'])}</td>"
                   f"<td><a href='/platform/{area_for[p['slug']][0]}/'>{e(area_for[p['slug']][1])}</a></td></tr>" for p in PRODUCTS if p["slug"] in area_for)
    layers = [("Space Works platform", "/platform/", "The hub: one install for inventory and lending, machines, events, bookings, members, the shop, payments, notifications and reports, for one makerspace or many."),
              ("Surfaces", "/platform/", "Public pages, the member area, the staff console, front-desk handover, kiosk stations, display screens, the REST API and webhooks."),
              ("Native apps", "/mobile/", "Android and iOS apps for members and staff that connect to your own Space Works server. In development."),
              ("Standalone apps", "/apps/", "Six apps that each do one job on their own install and database, and connect through REST APIs and signed webhooks."),
              ("Hardware", "/hardware/", "Camera QR scanning, label sheets, card and badge printing, kiosks, display screens and the Device Adapter API."),
              ("Design system", SITE["design"], "One source for the brand, tokens, type, motion and UX rules, so every Space Works product looks and behaves the same.")]
    tiles = '<div class="tiles">' + "".join(f'<a class="tile tile-link" href="{h}"><h3>{e(t)}</h3><p>{e(d)}</p></a>' for t, h, d in layers) + "</div>"
    chooser = (f'<div class="table-wrap"><table class="table"><thead><tr><th scope="col">Standalone app</th><th scope="col">What it does</th>'
               f'<th scope="col">Same job in the platform</th></tr></thead><tbody>{rows}</tbody></table></div>')
    choose = [("Choose the Space Works platform when", ["You run a whole makerspace, fab lab or tool library.", "You want one member account across lending, machines, events, bookings and the shop.",
                                                       "You want the native apps, kiosks, display screens and device adapters.", "You host several spaces on one server."]),
              ("Choose a standalone app when", ["You need one job done, such as events or room bookings.", "You already run other systems and connect through an API and webhooks.",
                                                "You want a smaller install with its own database.", "You run a club or association (Organization) or a team (Workspace)."])]
    cols = '<div class="two-col">' + "".join(f'<div class="panel"><h3>{e(t)}</h3>{b.checklist(i)}</div>' for t, i in choose) + "</div>"
    body = [b.hero("The Space Works ecosystem", "Space Works is a family of free, open-source products for shared spaces: one platform, its apps and screens, six standalone apps, hardware integrations and one design system.",
                   eyebrow="How it fits together", actions=b.btn("The platform", "/platform/") + b.btn("Standalone apps", "/apps/", "neutral")),
            b.section("layers", "Every part of Space Works", tiles, eyebrow="The pieces"),
            b.section("choose", "Platform or standalone app?", cols, eyebrow="Choosing", alt=True),
            b.section("map", "Each standalone app and its platform area", chooser, eyebrow="Side by side",
                      intro="Standalone apps do not share accounts or data automatically. They connect to each other and to your own systems through REST APIs and signed webhooks where supported.")]
    faqs = [{"q": "Do the Space Works standalone apps share accounts with the platform?", "a": "No. Each Space Works standalone app has its own install, database and accounts. They connect to the platform and to each other through REST APIs and signed webhooks where supported."},
            {"q": "Which Space Works products have mobile apps?", "a": "The native Android and iOS apps connect to the Space Works platform only. The standalone apps are web apps that work in any phone browser."},
            {"q": "Is every Space Works product open source?", "a": "Yes. The Space Works platform, the six standalone apps, the mobile apps and the design system are all open source under AGPL-3.0-or-later on GitHub at SpaceWorks-Labs."}]
    body.append(b.section("faq", "Ecosystem: questions and answers", b.faq(faqs), eyebrow="FAQ"))
    page = Page(path="ecosystem/", title="The Space Works ecosystem: platform, apps and hardware",
                description="How the Space Works platform, its screens, native apps, six standalone apps, hardware integrations and design system fit together for makerspaces.",
                body="\n".join(body), crumbs=[("Ecosystem", "ecosystem/")])
    page.graph = [hub_node(), schema.faq(faqs, page.url)]
    return page


def tinkerspace():
    th = SITE["tinkerhub"]
    sites = "".join(f'<div class="panel"><p class="eyebrow">{e(s["place"])}</p><h3>{e(s["name"])}</h3><p>{e(s["note"])}</p>'
                    f'<a class="text-link" href="{e(s["url"])}">About TinkerSpace{icon("arrow-up-right", 16)}</a></div>' for s in DEPLOYMENTS["sites"])
    definition = ("TinkerSpace is TinkerHub’s free, 24/7 open tech lab and hackerspace in Kalamassery, Kochi, Kerala, and it runs its inventory, "
                  "tool lending and machine management on Space Works. Every loan is recorded with a QR scan, a photo and a remark, machines and "
                  "the 3D print queue are run with access granted per machine by staff, and consumables are recorded, across TinkerHub Kochi and "
                  "TinkerHub Calicut for more than 1,000 members.")
    about = ["TinkerSpace is TinkerHub’s open space, established in 2021, where anyone can walk in and learn about new technology. It sits off "
             "Seaport-Airport Road in Thrikkakara, Kalamassery, near the CUSAT campus, and The Hindu reports it has been open 24 hours a day, "
             "seven days a week since 2022, free of charge. The Hindu calls it Kerala’s first hackerspace and India’s first open tech lab.",
             "TinkerHub describes TinkerSpace as an evolution of Kerala’s library culture. It is not a coworking space: it is a place to learn "
             "and build with technology. The space and its activities are funded by donations from community members, startup founders and "
             "well-wishers, TinkerHub is a non-profit supported by grants and donors such as FOSS United, and Samagata Foundation backs the "
             "running of the space. YourStory reported in September 2025 that more than 120 people visit every day and around 100 community "
             "organisations use the space for developer meetups and hackathons."]
    facilities = ["Maker Station: tools and components for hands-on building and experiments.",
                  "3D printing, from prototypes to detailed models.",
                  "A GPU station that anyone can use free of charge for AI and graphics-heavy work.",
                  "A VR zone for immersive learning, games and 3D design.",
                  "A learning space, also called the Hacker Space, for workshops, hackathons and self-learning.",
                  "An event hall for up to 120 people with a sound and microphone system."]
    programmes = ["AI Wednesday: an open session on artificial intelligence every Wednesday from 6 pm to 8 pm.",
                  "Maker Thursday: a weekly hands-on making session for beginners and experienced builders.",
                  "Kutty Makers: workshops for ages 8 to 18 in electronics, robotics, programming, 3D modelling, CAD and 3D printing.",
                  "Gramasabha: guided visits with live demonstrations of the technology in the space."]
    uses = ["Members browse the public catalogue and request tools, and staff issue and take back every loan with a QR scan, a photo and a remark.",
            "Machines and the 3D print queue run through Machine service, with access granted per machine by staff and consumables recorded.",
            "Events, workshops and hackathons use registration, QR check-in that works offline, badges and certificates.",
            "Each TinkerSpace runs as its own space with its own staff roles, settings and audit trail on Space Works."]
    sources = [("TinkerHub: TinkerSpace", "https://tinkerhub.org/tinkerspace"),
               ("The Hindu, 4 October 2025", "https://www.thehindu.com/sci-tech/tinkerspace-kochi-a-free-247-open-tech-lab-for-young-innovators-fostering-community-self-learning-and-peer-mentoring-in-kerala/article70116411.ece"),
               ("YourStory, 26 September 2025", "https://yourstory.com/socialstory/2025/09/tinkerhub-students-tech-campuses-kerala-education"),
               ("Samagata Foundation projects", "https://samagata.org/projects/")]
    src = "; ".join(f'<a href="{e(h)}" rel="noopener">{e(t)}</a>' for t, h in sources)
    body = [b.hero("Space Works at TinkerSpace", "Space Works was built at TinkerSpace Kochi, the community makerspace run by TinkerHub, and now runs across TinkerSpace at TinkerHub Kochi and TinkerHub Calicut for more than 1,000 members.",
                   eyebrow="Used across TinkerSpace", para=definition,
                   actions=b.btn("Visit TinkerSpace", th["tinkerspace"], external=True) + b.btn("Install Space Works", "/platform/#install", "neutral")),
            f'<section class="section section-tight" aria-label="At a glance"><div class="wrap">{b.facts([("Locations", "TinkerHub Kochi and TinkerHub Calicut, Kerala, India"), ("Address", "Seaport-Airport Road, Thrikkakara, Kalamassery, Kochi 682022"), ("Opening hours", "Free and open 24/7"), ("Members", e(DEPLOYMENTS["members"])), ("Running", "The Space Works platform, self-hosted"), ("Founded by", f'<a href="{SITE["founder"]["url"]}" rel="author">Shaan Shoukath</a>'), ("Deployment source", f'<a href="https://github.com/tinkerhub/SpaceWorks">tinkerhub/SpaceWorks</a>')])}</div></section>',
            b.section("about", "Kerala’s first hackerspace", "".join(f'<p class="para wide">{e(t)}</p>' for t in about), eyebrow="What TinkerSpace is"),
            b.section("facilities", "What is inside TinkerSpace", b.checklist(facilities), eyebrow="Facilities", alt=True),
            b.section("programmes", "Recurring programmes", b.checklist(programmes), eyebrow="Every week"),
            b.section("sites", "Two TinkerSpaces, one platform", f'<div class="two-col">{sites}</div>', eyebrow="Where it runs", alt=True),
            b.section("use", "How TinkerSpace uses Space Works", b.checklist(uses), eyebrow="In practice"),
            b.section("story", "Built in a makerspace, shared with everyone",
                      f'<p class="para wide">Space Works started as the tool that TinkerSpace Kochi needed to lend its shared hardware with proof at every handover. It grew into a full platform for machines, events, bookings and members, and every part of it is open source so any makerspace or hackerspace can run it. It was founded by <a href="{SITE["founder"]["url"]}">Shaan Shoukath</a> (<a href="{SITE["founder"]["github"]}">GitHub</a>), a core organiser of Maker Faire Kochi, and is built in the open at <a href="{SITE["org"]}">SpaceWorks-Labs on GitHub</a>. Read about <a href="{SITE["design"]}tinkerspace/">TinkerSpace on the design-system site</a>, or see <a href="/compare/hackerspace-software/">hackerspace software compared</a>.</p>', eyebrow="The story", alt=True),
            f'<section class="section section-tight" aria-label="Sources"><div class="wrap"><p class="para wide">Sources: {src}.</p></div></section>']
    faqs = [{"q": "Where is Space Works used?", "a": "Space Works runs across TinkerSpace at TinkerHub Kochi and TinkerHub Calicut in Kerala, India, for more than 1,000 members. It was first built and deployed at TinkerSpace Kochi."},
            {"q": "What is TinkerSpace?", "a": "TinkerSpace is TinkerHub's free, 24/7 open tech lab and hackerspace in Kalamassery, Kochi, established in 2021, where anyone can walk in and learn about new technology. The Hindu calls it Kerala's first hackerspace and India's first open tech lab. Its activities are funded by community members, founders and well-wishers."},
            {"q": "Does TinkerSpace use Space Works?", "a": "Yes. TinkerSpace runs its inventory, tool lending and machine management on Space Works: every loan has a QR scan, a photo and a remark, machines and the 3D print queue have access granted per machine by staff, and consumables are recorded. It runs across TinkerHub Kochi and TinkerHub Calicut for more than 1,000 members."},
            {"q": "What facilities does TinkerSpace have?", "a": "TinkerSpace has a Maker Station with tools and components, 3D printers, a GPU station that is free to use, a VR zone, a learning space for workshops, hackathons and self-learning, and an event hall for up to 120 people."},
            {"q": "Is TinkerSpace a coworking space?", "a": "No. TinkerHub says TinkerSpace is not a coworking space but a free space for people to learn and build with new technology. Around 100 community organisations use it for developer meetups and hackathons, according to YourStory."},
            {"q": "Who built Space Works?", "a": "Space Works was made by a maker, Shaan Shoukath, at TinkerSpace Kochi and is built in the open by the Space Works community on GitHub at SpaceWorks-Labs."}]
    body.append(b.section("faq", "TinkerSpace and Space Works: questions and answers", b.faq(faqs), eyebrow="FAQ"))
    page = Page(path="tinkerspace/", title="TinkerSpace Kochi hackerspace runs on Space Works",
                description="TinkerSpace, TinkerHub's free 24/7 hackerspace in Kochi, runs inventory, tool lending and machines on Space Works in Kochi and Calicut for 1,000+ members.",
                body="\n".join(body), crumbs=[("Used at TinkerSpace", "tinkerspace/")])
    from .schema import TINKERHUB
    calicut = {"@type": "Place", "@id": URL + "#tinkerspace-calicut", "name": "TinkerSpace Calicut", "url": SITE["tinkerhub"]["tinkerspace"],
               "address": {"@type": "PostalAddress", "addressLocality": "Kozhikode", "addressRegion": "Kerala", "addressCountry": "IN"}}
    page.graph = [hub_node(), TINKERHUB, calicut, schema.faq(faqs, page.url)]
    return page


def not_found():
    # Patch's sneeze loop from design/mascot (compressed, about 150 KB), the dark/ sticker cut on dark surfaces, and a
    # still frame under reduced motion.
    patch = "".join(
        f'<picture class="only-{k}"><source media="(prefers-reduced-motion: reduce)" srcset="/brand/{still}">'
        f'<img class="patch" src="/brand/{loop}" width="200" height="200" alt="" decoding="async"></picture>'
        for k, loop, still in (("lt", "patch-loop.webp", "patch-still.png"), ("dk", "patch-loop-dark.webp", "patch-still-dark.webp")))
    places = [{"href": "/platform/", "title": "The platform", "text": "Every area of Space Works: lending, machines, events, bookings, members, the shop and payments."},
              {"href": "/docs/", "title": "Documentation", "text": "Search the guides for the platform, the apps and the mobile apps, from install to role manuals."},
              {"href": "/guides/", "title": "Guides", "text": "Answer-first guides to makerspace, fab lab and tool library software."},
              {"href": "/compare/", "title": "Compare", "text": "Space Works side by side with other makerspace software, with sources and dates."},
              {"href": "/hardware/", "title": "Hardware", "text": "Scanners, labels, ID cards, kiosks, screens and the Device Adapter API."},
              {"href": "/#install", "title": "Install Space Works", "text": "One command on a 64-bit Linux server, with every question asked before anything changes."}]
    body = f'''<section class="page-hero not-found"><div class="wrap hero-inner">
  {patch}
  <p class="eyebrow">Error 404</p><h1 id="page-title">This shelf is empty.</h1>
  <p class="lead">Nothing is stored at this address. The page may have moved, or the link may have a typo. Patch looked everywhere.</p>
  <div class="actions">{b.btn("Go to the home page", "/")}{b.btn("Search the docs", "/docs/", "neutral", arrow=False)}</div></div></section>
{b.section("elsewhere", "Try one of these shelves", b.cards(places, "cards-3"), eyebrow="Popular pages", alt=True)}
<section class="section not-found-report"><div class="wrap"><p>Followed a broken link on this site?
  <a class="text-link" href="{gh("SpaceWorks-Labs-Website", "issues/new")}">Tell us on GitHub{icon("arrow-up-right", 16)}</a></p></div></section>'''
    return Page(path="404.html", title="Page not found | Space Works", description="This page is not on the Space Works website. Try the home page, the platform, the apps or the docs.",
                body=body, noindex=True)


def about():
    from .core import load
    a = load("about.json")
    story = "".join(f"<p>{e(p)}</p>" for p in a["story"])
    team = "".join(f'<div class="panel"><h3>{e(t["name"])}</h3><p>{e(t["role"])}</p><p class="link-row">'
                   + "".join(f'<a class="text-link" href="{e(l["href"])}">{e(l["label"])}{icon("arrow-up-right", 16)}</a>' for l in t["links"])
                   + "</p></div>" for t in a["team"])
    links = '<p class="link-row">' + "".join(f'<a class="text-link" href="{e(l["href"])}">{e(l["label"])}{icon("arrow-up-right", 16)}</a>' for l in a["links"]) + "</p>"
    body = [b.hero(a["h1"], a["definition"], eyebrow=a["tagline"], para=a["summary"],
                   actions=b.btn("Explore the platform", "/platform/") + b.btn("Space Works on GitHub", SITE["org"], "neutral", external=True)),
            b.section("why", "Why Space Works exists", f'<blockquote class="story">{story}<footer>— {e(a["story_by"])}</footer></blockquote>', eyebrow="In Shaan’s words"),
            b.section("team", "The people behind it", f'<div class="two-col">{team}</div>', eyebrow="Team", alt=True),
            b.section("open", "Open source, under the AGPL",
                      '<p class="para wide">Every public Space Works project is open source under the GNU Affero General Public License v3. Use, study, modify and share it, '
                      'including for commercial work. If you modify an AGPL application and let people use it over a network, offer those users the source of your version. '
                      'Run it on your own infrastructure and send improvements back to the ecosystem.</p>', eyebrow="Licence"),
            b.section("contribute", "Build with us", b.steps(a["contribute"]) + links, eyebrow="Contribute", alt=True),
            b.section("faq", "About Space Works: questions and answers", b.faq(a["faqs"]), eyebrow="FAQ")]
    page = Page(path="about/", title=a["title"], description=a["description"], body="\n".join(body), crumbs=[("About", "about/")])
    suraj = {"@type": "Person", "@id": URL + "#suraj-sunil", "name": "Suraj Sunil", "url": "https://github.com/thisisonebit",
             "description": "Designed the first Space Works brand guidelines."}
    page.graph = [{"@type": "AboutPage", "@id": page.url + "#about", "url": page.url, "name": a["h1"], "about": {"@id": URL + "#organization"},
                   "author": {"@id": URL + "#founder"}}, suraj, schema.faq(a["faqs"], page.url)]
    return page
