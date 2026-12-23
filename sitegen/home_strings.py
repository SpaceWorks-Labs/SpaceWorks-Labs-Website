"""Every visible string of the landing page. English is read from the content files so it never drifts; each other
language is a translation with the same shape in content/home/<code>.json (lists in the same order as the English)."""
from .content import AREAS, PRODUCTS, HARDWARE, MOBILE, FAQ, DEPLOYMENTS, LANGS
from .core import CONTENT, SITE, load


def english():
    return {
        "hero": {"eyebrow": "Free, open-source makerspace software", "h1": "Run the space.", "h1b": "Not the spreadsheets.",
                 "lead": "Lend tools with a scan and a photo, run machines and print queues, host events, take bookings, keep members, sell kits and take donations with a receipt for every payment, all on a server you control.",
                 "cta_setup": "Set up your space", "cta_platform": "Explore the platform", "cta_compare": "Compare",
                 "note": "Free. Self-hosted. Built in a makerspace and used by {members} members.", "github": "{counts} on GitHub",
                 "reveal_eyebrow": "One install, every area", "reveal_title": "Inventory, machines, events, bookings, members and a shop. Switch on what you use.",
                 "see_areas": "See every area", "choose_app": "Choose a standalone app"},
        "preview": {"aria": "Example inventory screen with sample data", "caption": "Space Works / Inventory", "sample": "Sample data",
                    "side": ["Inventory", "Requests", "Machines", "Events", "Bookings", "Shop"], "title": "Inventory", "search": "Parts, tools, materials",
                    "cols": ["Item", "Shelf", "Status"],
                    "rows": [["Arduino Uno", "Electronics", "12 available"], ["Raspberry Pi 4", "Electronics", "2 left"],
                             ["Breadboard", "Components", "24 available"], ["Cordless drill 07", "Tools", "On loan"]]},
        "summary": {"eyebrow": "What is Space Works?", "title": "Space Works in one paragraph", "definition": SITE["hub"]["definition"],
                    "labels": ["What it is", "Made for", "Covers", "Runs on", "Licence", "Made by", "Used at", "Source"],
                    "what": "Free, open-source, self-hosted makerspace management software",
                    "for": "Makerspaces, fab labs, hackerspaces, tool libraries, school and university labs, hardware startups and personal workshops",
                    "covers": "Inventory and QR tool lending, machines and 3D printing, free and paid events and hackathons, bookings, memberships, ID cards, badges and certificates, presence check-in, a shop, donations, notifications by email, SMS, WhatsApp and chat, and payments with a numbered receipt for every one",
                    "runs": "Your own 64-bit Linux server with Docker Compose, for one makerspace or many",
                    "licence": "AGPL-3.0-or-later, no licence fee and no payment fee",
                    "made_by": "A maker, {founder}", "used_at": "{sites}, {members} members", "sites": "TinkerHub Kochi and TinkerHub Calicut"},
        "deployments": {"eyebrow": "Where it runs", "title": "Built in a makerspace. Running in two.", "text": DEPLOYMENTS["home"],
                        "link": "How Kochi and Calicut run on Space Works", "metric": "members using Space Works", "logo_alt": "TinkerSpace by TinkerHub",
                        "sites": [[s["name"], s["place"]] for s in DEPLOYMENTS["sites"]]},
        "ledger": {"eyebrow": "Shared tools. Clear handovers.", "title": "Out into the world. Back where it belongs.",
                   "intro": "A tool can change hands without losing its story. Requests, QR scans, photos and return notes stay together in one record that nobody can edit after the fact.",
                   "steps": [["Requested", "A member asks for the drill", "From the public catalogue, signed in with their own account. Staff see the request and its history."],
                             ["Accepted", "Staff decide at the console", "Accepting reserves the drill, so nobody else can borrow the same unit before the handover."],
                             ["Issued", "No scan, no handover", "Staff scan the box QR label and take an issue photo. Without both, the drill cannot leave the desk."],
                             ["Returned", "Back where it belongs", "A return photo and a remark close the loan. Every row is append-only, so the story cannot be edited later."]],
                   "loan": "Loan 2391 · Drill 07", "borrower": "Borrower",
                   "rows": [["Requested", "Signed-in member, public catalogue"], ["Accepted", "Decided at the staff console"],
                            ["Issued", "Box 3B scanned, issue photo on file"], ["Returned", "“Chuck sticks a little.” Photo and note on file"]],
                   "when": ["Mon 10:14", "Mon 11:30", "Mon 14:02", "Fri 17:41"], "closed": "Closed",
                   "footer": "Four rows, added in order and never edited.", "link": "How lending works"},
        "explorer": {"eyebrow": "The platform", "title": "Every area of a shared space",
                     "intro": "Pick an area to see what it covers. Each one has its own page, and every module inside it has one too.",
                     "tabs": "Platform areas", "explore": "Explore {name}", "modules": "Modules and features", "all": "See every module in one table",
                     "areas": [{"name": a["name"], "definition": a["definition"], "items": a.get("items", [])[:4],
                                "modules": [m["name"] for m in a.get("modules", [])[:6]] if len(a.get("modules", [])) > 1 else []} for a in AREAS]},
        "built_in": {"eyebrow": "Also in every install", "title": "Built in, not bolted on",
                     "intro": "Space Works covers the work around the tools too: events and hackathons, cards and certificates, notifications and sign-in, all in the same install.",
                     "cards": [["Free and paid events", "Free or paid tickets with tiers, seats, add-ons, series passes and transfers, approvals, waitlists and QR, offline or PIN check-in."],
                               ["Hackathons", "Applications with review stages, teams, mentors, volunteers, judging, finalists, prize payouts and travel reimbursements."],
                               ["Certificates and badges", "Attendance and award certificates with a public verification page, event ID cards and role badges printed at the desk."],
                               ["ID cards", "Member and staff ID cards from the Card Studio designer, with a QR code that opens a public validity check."],
                               ["Wallet passes", "Member, programme and event cards in Apple Wallet and Google Wallet, updated when the card changes."],
                               ["Notifications everywhere", "An in-app inbox, email, SMS, WhatsApp, Telegram, Slack, Mattermost, Discord, app push and signed webhooks, each its own switch."],
                               ["Sign-in and security", "Passwords, passkeys, Google, Apple, OpenID Connect single sign-on and SMS codes, with two-step sign-in for every staff role."],
                               ["Maker profiles", "One profile per member across every space, with projects, skills and verified hackathon results, shown publicly only with consent."],
                               ["Donations and sponsors", "Campaigns, recurring pledges, a sponsor wall and tax-exempt receipts such as India 80G."]]},
        "picker": {"eyebrow": "Your space. Your setup.", "title": "Pick your areas. Run one command.",
                   "intro": "Lend tools, run a whole makerspace, host events or take bookings: it is the same install, and what you leave out simply is not there.",
                   "start_from": "Start from", "presets": ["Tool library", "Makerspace", "Events", "Bookings"], "areas_legend": "Areas",
                   "addons_legend": "Add to any setup", "after": "Switch on after install",
                   "areas": [["Inventory and lending", "Catalogue, requests, handouts and returns, QR labels, stocktake"],
                             ["Machines", "Registry, machine access, service and 3D print queues"],
                             ["Events", "Tickets, hackathons, offline QR check-in, badges"],
                             ["Bookings", "Rooms and resources, recurring slots, calendar feeds"]],
                   "addons": [["Membership", "Plans, renewals, guest passes and member cards"],
                              ["Online payments", "Stripe or Razorpay; without it, debts are settled at the desk"],
                              ["Reports and analytics", "A report for every module, plus finance"],
                              ["Chat alerts", "Telegram, Slack, Discord, Mattermost, webhooks"]],
                   "later": [["Shop", "Kits, consumables and merch at the desk and online for pickup"],
                             ["Presence", "Time-limited check-in and who is here now"],
                             ["Donations", "A donation page, campaigns, sponsors and receipts"]],
                   "note": "Personal accounts, backups, notifications and email are always on. The shop, presence and donations are switched on in Areas & add-ons once your space is running, and any area can be changed later.",
                   "terminal": "Terminal preview", "copy": "Copy command", "command_label": "Terminal command",
                   "server": "On a 64-bit Linux server, as a user with sudo. The installer asks every question first and changes nothing until you confirm.",
                   "read": "Read install.sh"},
        "ecosystem": {"eyebrow": "Ecosystem", "title": "One ecosystem, every screen", "aria": "How the Space Works ecosystem fits together",
                      "core_eyebrow": "Your server", "core_title": "Space Works platform",
                      "core_text": "Inventory, machines, events and hackathons, bookings, members and ID cards, shop, payments, notifications and reports in one install.",
                      "chips": ["Public pages", "Member area", "Staff console", "Kiosk stations", "Display screens", "Android and iOS apps"],
                      "apps_eyebrow": "Or one job at a time", "apps_title": "Standalone apps",
                      "apps_text": "Inventory, Machines, Events, Bookings, Organization and Workspace, each with its own install and database, connected by REST APIs and signed webhooks.",
                      "hw_eyebrow": "Your devices", "hw_title": "Hardware",
                      "hw_text": "Camera QR scanning, label sheets, card printing, kiosks and the Device Adapter API for printers, label printers and shelf pointers.",
                      "link": "How it all fits together"},
        "apps": {"eyebrow": "Standalone apps", "title": "Need one part? Take just that.",
                 "intro": "Focused standalone apps do single jobs, each with its own install and database. They are still in development, with public versions you can try today; the Space Works platform covers all of these areas in one installation. Workspace is a separate internal tool for your team.",
                 "version": "Version {v}", "cards": [p["card"] for p in PRODUCTS], "mobile_meta": "Android and iOS"},
        "hardware": {"eyebrow": "Hardware", "title": "Works with the hardware you have",
                     "intro": "One universal Device Adapter API lets a small signed bridge connect any 3D printer, laser cutter, CNC router, door, scanner or sensor you have to Space Works.",
                     "cards": [[i["name"], i["definition"]] for i in HARDWARE["items"][:6]],
                     "adapters": "Connect your own machines with universal device adapters", "all": "Every hardware integration and its status"},
        "mobile": {"eyebrow": "One mobile app", "title": "Take it to the workshop floor", "name": "Space Works for Android and iOS",
                   "definition": MOBILE["definition"] if MOBILE else "", "about": "About the mobile app",
                   "features": [[f["name"], f["definition"]] for f in MOBILE["features"]] if MOBILE else []},
        "foundations": {"eyebrow": "With every install", "title": "Made to run. Built to stay yours.",
                        "tiles": [["Encrypted, signed backups", "Each space is sealed to its own keys, the archive is signed, and restore checks the signature before it decrypts anything."],
                                  ["Safe updates", "Updates come from GitHub releases with a backup first and a rollback if the new version fails its health check."],
                                  ["Move a space between servers", "Export one makerspace with its records, photos and money, and import it on another server."],
                                  ["Private by design", "Personal data is encrypted per space, secrets are encrypted at rest, and evidence and the audit log cannot be edited."]]},
        "learn": {"eyebrow": "Docs, guides and comparisons", "title": "Learn it, then run it",
                  "cards": [["Documentation", "Every guide for the platform, the six apps and the mobile apps: getting started, modules, role manuals, self-hosting and APIs."],
                            ["What makerspace software should do", "An answer-first guide to makerspace management: what it covers, who it is for and why self-host it."],
                            ["Compare makerspace software", "Space Works side by side with other makerspace, fab lab and tool library tools, with sources and dates."],
                            ["The Space Works design system", "One brand, one set of tokens, one box that opens: the system every Space Works product is built from."]]},
        "story": {"eyebrow": "The story", "title": "Built in a makerspace. Shared with everyone.",
                  "quote": ["I never had to buy every component and tool to learn hardware. I learned on shared equipment, by borrowing parts, breaking things and fixing them.",
                            "If Space Works helps one more space open its doors, someone else gets the start I got."],
                  "by": "— Shaan, who started Space Works", "link": "Why Space Works exists"},
        "faq": {"eyebrow": "FAQ", "title": "Questions, answered", "items": [[i["q"], i["a"]] for i in FAQ]},
        "ui": {"read_more": "Read more", "pills": {"shipped": "Shipped", "released": "Released", "planned": "Coming soon",
                                                   "in development": "In development", "early": "Early access"}},
    }


def strings(code):
    """The landing-page strings for a language code ("en" or a content/i18n.json code)."""
    return english() if code == "en" else load(f"home/{code}.json")


def shape(value):
    """The structure of a strings tree (keys and list lengths), used to check that a translation matches the English."""
    if isinstance(value, dict):
        return {k: shape(v) for k, v in value.items()}
    if isinstance(value, list):
        return [shape(v) for v in value]
    return "s"


HOME_LANGS = [l["code"] for l in LANGS if (CONTENT / f"home/{l['code']}.json").exists()]
