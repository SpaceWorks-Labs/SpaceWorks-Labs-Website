# Outreach drafts

Drafts for the backlink tracker in `ROADMAP.md`. The owner reviews, edits into their own voice and posts every one;
nothing here has been sent. Each post says plainly that the author makes Space Works. Use one link per post, pointing at
the page that answers the reader's question, not the home page. Facts were checked on 1 December 2026; re-check star
counts, versions and dates before posting.

## 1. hackerspaces.org wiki: Hackerspace Software

Page: https://wiki.hackerspaces.org/Hackerspace_Software (sign in, then edit the "Hackerspace-specific Software"
table). Match the existing row format exactly; read the current wikitext first. Values for the new row:

- Name: Space Works
- Members: yes. RFID: no (no access hardware; a Device Adapter API for hardware you build). Billing: yes (Stripe or
  Razorpay, or none). Inventory: yes (QR lending with photo evidence). Events: yes (events and hackathons).
  Meetings: no. Email: yes (notifications and campaigns).
- URL: https://spaceworkslabs.tech/ and https://github.com/SpaceWorks-Labs/SpaceWorks
- Contributors and last updated: take them from GitHub on the day.
- Used by: [[TinkerSpace]] (the wiki already has a TinkerSpace page).

## 2. GOSH forum reply: open-source inventory systems

Thread: https://forum.openhardware.science/t/inventree-and-other-open-source-inventory-management-systems/4041

> Adding one for the shared-workshop side of this thread. I make Space Works, an AGPL-licensed, self-hosted system we
> built at TinkerSpace, a hackerspace in Kochi. It covers what came up here about lab equipment: a public catalogue,
> QR check-out and return with a photo at each handover, bookable rooms and machines, and a 3D print and laser job
> queue. It is not a parts database like InvenTree or Part-DB, so for component stock those are still the better fit.
> How we handle lending: https://spaceworkslabs.tech/guides/how-to-start-a-library-of-things/

## 3. FOSS United forum: Project Showcase

Category: https://forum.fossunited.org/ (Project Showcase, which asks for a short description and the repo link).

> **Space Works: open-source software to run a makerspace, built at TinkerSpace Kochi**
>
> Space Works is free, self-hosted (AGPL-3.0-or-later) software for makerspaces, fab labs, hackerspaces and tool libraries:
> members and memberships, QR tool lending with photo evidence, machines and a 3D print queue, events and hackathons,
> bookings and a shop, in one Docker Compose install. It started because TinkerSpace had systems for most things but
> not for inventory and machines, and it runs TinkerSpace's tool lending today. Built in Kochi with Django, React and
> PostgreSQL; contributions, issues and testers are welcome.
>
> Repo: https://github.com/SpaceWorks-Labs/SpaceWorks · Site: https://spaceworkslabs.tech/

## 4. selfh.st submission

Form: https://selfh.st/submit. Category: new software. One-line description:

> Space Works: self-hosted software for makerspaces, fab labs and tool libraries, with QR tool lending and photo
> evidence, machine and 3D print queues, events, bookings and memberships (AGPL-3.0-or-later, Docker Compose).

## 5. Hackaday tips line

Address: tips@hackaday.com. Hackaday asks for a short note on what readers will find interesting, not a press release.

> Subject: Makerspace tool lending that takes a photo at every handover
>
> Hi Hackaday, I make Space Works, an open-source system for running makerspaces that started at TinkerSpace, a
> hackerspace in Kochi. The bit your readers may like is the hardware side: a vendor-neutral Device Adapter API, so
> makers can build their own adapters on a Raspberry Pi or ESP32 for things like kiosks or a shelf pointer that lights
> up the right bin. Space Works ships the API and the staff screens, not firmware or printer drivers, so this is an
> invitation to hack on it. It also has a QR check-out flow that photographs each tool going out and coming back.
> Details: https://spaceworkslabs.tech/hardware/universal-device-adapters/ . Happy to answer questions.

Ideally write it up on hackaday.io first and send that link.

## 6. Onmanorama pitch (Kerala)

To the reporter who wrote about TinkerSpace's hardware residency on 7 October 2026. Send in January with a news hook
(a release, a new space adopting it, or a talk).

> Subject: Kochi-built open-source software now running makerspaces, born at TinkerSpace
>
> Hello, I enjoyed your October piece on TinkerSpace's hardware residency. I was TinkerSpace's hardware and inventory
> manager and started Space Works there: free, open-source software that runs a makerspace's tool lending, machines,
> events and members.
> [News hook.] I would be glad to show you how TinkerSpace uses it. https://spaceworkslabs.tech/tinkerspace/

## 7. worldmetrics.org listing request

Page: https://worldmetrics.org/best/makerspace-software/ ("Request to be listed").

> Space Works, free and open-source (AGPL-3.0-or-later) makerspace software: memberships, QR tool lending with photo
> evidence, machine access and a 3D print queue, events and hackathons, bookings and a shop. Self-hosted with Docker
> Compose. https://spaceworkslabs.tech/

## 8. AlternativeTo

Add Space Works once at https://alternativeto.net/ (category: business and commerce or education), then suggest it as
an alternative on the Fab Manager, Fabman, Snipe-IT and myTurn pages. Licence: open source (AGPL-3.0-or-later). Platforms:
self-hosted, web. Use the definition from `content/site.json` `hub.definition`.

## 9. TinkerHub

Ask TinkerHub to link https://spaceworkslabs.tech/tinkerspace/ from its TinkerSpace page (https://tinkerhub.org/tinkerspace)
as the tool that runs its inventory and lending. Personal ask, not a template.

## 10. datengraben list of Leihladen software

Email datengraben (at) gmx.de, which keeps https://datengraben.com/notes/list-of-leihladen/ (open-source lending
tools).

> Hello, thank you for keeping the list of Leihladen software. Could you consider Space Works? It is open source
> (AGPL-3.0-or-later), self-hosted, and lends items from a public catalogue with QR check-out, a photo at each handover,
> deposits and late fees. The interface is in English. https://spaceworkslabs.tech/guides/how-to-start-a-library-of-things/

## Later (see the calendar)

- **awesome-selfhosted** (from 2 January 2027, when the first release is four months old): the owner writes the entry
  by hand, because the project bans machine-written contributions. Rules: `software/space-works.yml` in
  awesome-selfhosted-data, tag Inventory Management, no "open-source" or "self-hosted" in the description.
- **openalternative.co** and **opensourcealternative.to**: free queues are months long; submit early in January.
- **make.co article idea**: a how-to on running tool lending in a makerspace, by the founder, marked as promotional.
- **ad-si/awesome-3d-printing**: needs 100 stars or independent coverage linked in the PR.

## Repurposing each new guide

For every guide published, the owner posts:

- **LinkedIn:** three or four lines on the one question the guide answers, one fact from it, and the link.
- **Mastodon (#makerspace #hackerspace #fablab #opensource):** one fact and the link.
- **FOSS United forum or TinkerHub community:** only when the guide is useful to that audience (for example the ATL
  guide for school mentors).
- **Reddit (r/makerspaces, r/hackerspaces, r/selfhosted):** only as an answer to a thread that asks the question, with
  disclosure, never a link drop.
