# SEO, AEO and GEO roadmap

The working plan for spaceworkslabs.tech search visibility: what was measured, what was built, what comes next and the
monthly routine that keeps it going. Started 1 December 2026. Rules: no invented metrics, every fact on a page has a
source, nothing is posted or submitted outside this repo without the owner's approval.

## Where we started (1 December 2026)

- **Technical:** all 569 sitemap URLs return 200; titles and descriptions within limits; one H1 per page; canonicals,
  hreflang, structured data (Organization, SoftwareApplication, FAQPage, BreadcrumbList, Article), `llms.txt`,
  Markdown copies and IndexNow all in place. Gaps: `www.spaceworkslabs.tech` does not resolve; about a dozen feature
  and comparison pages had only two in-content links (fixed, see below).
- **Lighthouse 12.6 (mobile lab run, live site, 1 December 2026):**

  | Page | Performance | Accessibility | Best practices | SEO | LCP | CLS | TBT |
  |---|---|---|---|---|---|---|---|
  | `/` | 77 | 100 | 75 | 92 | 4.5 s | 0 | 110 ms |
  | `/tinkerspace/` | 97 | 100 | 75 | 92 | 2.5 s | 0 | 90 ms |
  | `/compare/makerspace-management-software/` | 96 | 100 | 79 | 92 | 2.5 s | 0 | 90 ms |

  - Home LCP is 89% render delay (3.95 s): the cold-start splash (design/docs/motion.md) holds the hero copy back
    on a first visit, and `box-open.css` (27 KB) blocks rendering. Options for the owner: start the splash after the
    hero is painted, or inline only the splash's critical CSS. It is a design decision, so it was not changed here.
  - SEO 92 everywhere comes from Lighthouse not knowing the `Content-Signal` line in `robots.txt` (Cloudflare's
    content signals). Google ignores unknown lines, so it does not affect crawling; keep it unless the score matters.
  - Best practices loses points for Microsoft Clarity's third-party cookies (an owner decision) and a blocked
    `c.bing.com` request it makes.
  - Field data (Chrome UX Report) does not exist yet; re-check in Search Console once there is traffic.
- **Indexing:** Bing Webmaster Tools is verified (DNS) and crawled the sitemap on 29 November 2026 (567 URLs, no crawl
  issues), with no ranking data yet. Google Search Console is not verified (`content/site.json` `verification.google`
  is empty). Third-party search tools did not show the site for any query, including `site:spaceworkslabs.tech`.
- **Brand:** "SpaceWorks" searches are dominated by SpaceWorks Enterprises (aerospace) and others, so titles keep
  "Space Works" next to "makerspace".
- **Competitors seen in results:** Spacebring, Fabman, Zipper, Fab Manager, Cobot, Lend Engine, myTurn, plus GitHub
  projects and university pages. None runs real comparison pages; Space Works already has 23.

## Keyword data (Bing, 1 September to 30 November 2026, exact match, all markets)

Full data: `bing-seeds-2026-11-30.csv` (82 seeds x 4 markets) and `bing-related-maker-2026-11-30.csv` (related
keywords filtered to maker topics, one row per keyword with all-markets, US and India columns; it predates the
script's current one-row-per-market `relevant.csv`). Refresh with `npm run seo:keywords` (see the routine below).

| Keyword | Impressions | Page |
|---|---|---|
| makerspace | 8,791 | `/guides/what-is-a-makerspace/` |
| fablab / fab lab / fab labs / fab lab definition | 5,744 / 1,878 / 189 / 140 | `/guides/what-is-a-fab-lab/` |
| maker space / makerspaces | 1,951 / 251 | `/guides/what-is-a-makerspace/` |
| library of things | 1,623 | `/guides/how-to-start-a-library-of-things/` |
| tool library / lending library | 922 / 528 | `/guides/how-to-start-a-library-of-things/`, `/guides/tool-library-software/` |
| makerspace 3d printing | 721 | `/guides/3d-printer-queue-software/` (retitled) |
| lab equipment list | 706 | `/guides/makerspace-equipment-list/` |
| atal tinkering lab / atal innovation mission / tinkering lab | 422 / 372 / 348 | `/guides/atal-tinkering-lab-equipment/` |
| hackerspace | 357 | `/guides/hackerspace-software/` |
| makerspace software, fab lab software, tool checkout software and about 70 other software terms | 0 (below Bing's reporting threshold) | existing guides and comparisons |

Reading it: demand on Bing sits in the definition and how-to terms, not in software terms. Definition pages with
sourced facts are what answer engines cite, and each one leads to the software guides. "Maker lab" and "makerlab"
(13,788 and 31,088) are mostly Bambu Lab's MakerLab, so they are not targets. Bing's per-country split is unreliable
(India near zero for most terms), so use the all-markets figures. Google volumes need Search Console first.

## Topic clusters

| Cluster | Pillar | Supporting pages |
|---|---|---|
| Makerspaces | What is a makerspace? | equipment list, makerspace management software, membership, events, bookings, shop, 3D printing |
| Fab labs | What is a fab lab? | fab lab management software, fab lab software compared, machine registry, equipment list |
| Hackerspaces | Hackerspace software guide | hackerspace software compared, TinkerSpace, self-hosting |
| Lending | How to start a library of things | tool library software, tool library compared, evidence photos, paid lending, alternatives (myTurn, Lend Engine, Patio) |
| Schools and India | Atal Tinkering Lab equipment | university and school lab equipment tracking, makerspace software in India, stocktake |

## Done in this round (December 2026)

- New guides: what is a makerspace, what is a fab lab, how to start a library of things, makerspace equipment list
  (with a CSV checklist), Atal Tinkering Lab equipment.
- 3D printing guide retitled for "makerspace 3D printing".
- Contextual links added from guides to weakly linked pages (email campaigns, certificates, machine use for events,
  sign-in options, public pages, stock transfers, shelf pointer, display screens, events API, Zipper, MakerOps and
  Patio comparisons).
- `scripts/bing_keywords.py` and `npm run seo:keywords` for repeatable keyword pulls.
- Outreach drafts in `OUTREACH.md`.

## Owner actions

1. **www:** in Cloudflare, add a proxied DNS record for `www` and a redirect rule (Rules > Redirect rules, the
   "Redirect from WWW to root" template) to `https://spaceworkslabs.tech/` with status 301, keeping the path.
2. **Google Search Console:** add the domain property (DNS) or the URL prefix property (put the meta tag code in
   `content/site.json` `verification.google`), then submit `https://spaceworkslabs.tech/sitemap.xml`.
3. **Bing API key:** regenerate the key in Bing Webmaster Tools (Settings > API access) after it was shared in a chat,
   and keep it only in the `BING_WEBMASTER_API_KEY` environment variable.
4. **Home page speed:** decide whether the cold-start splash may start after the hero is painted (see Lighthouse
   above), then re-run https://pagespeed.web.dev/ for `/` and a guide on mobile.
5. **Outreach:** review and post the drafts in `OUTREACH.md` yourself.

## Content calendar

One page a week, each followed by its distribution posts (see `OUTREACH.md`). Publish means merge to `main`, which
deploys and pings IndexNow.

| Week of | Page or action | Distribution |
|---|---|---|
| 8 Dec 2026 | Owner actions 1 to 4; publish this round's guides | hackerspaces.org wiki row, GOSH forum reply |
| 15 Dec 2026 | Watch Bing and Google indexing of the new guides | FOSS United Project Showcase post |
| 22 Dec 2026 | Hackerspace vs makerspace vs fab lab comparison table on the makerspace guide, if Search Console shows demand | selfh.st submission, Hackaday tip |
| 5 Jan 2027 | awesome-selfhosted entry (owner-written), openalternative.co, opensourcealternative.to | LinkedIn and Mastodon posts for the makerspace guide |
| 12 Jan 2027 | Refresh keyword data (`npm run seo:keywords`) and the first Search Console review | Onmanorama pitch |
| 19 Jan 2027 | Next guide from the data (candidates: how to run a makerspace membership model, 3D print farm management, school makerspace equipment) | worldmetrics.org listing request, AlternativeTo entries |
| 26 Jan 2027 | Optimise any page ranking 5 to 20 | Make: article pitch |
| Feb 2027 | One guide every two weeks from the refreshed data; awesome-3d-printing once there is coverage or 100 stars | repurpose each guide |

## Backlink tracker

Status: `todo`, `drafted`, `posted`, `live`, `rejected`. Update this table when something changes.

| Target | Type | When | Status |
|---|---|---|---|
| wiki.hackerspaces.org/Hackerspace_Software | wiki table row | now | drafted |
| GOSH forum: InvenTree and other open source inventory systems | forum reply | now | drafted |
| FOSS United forum, Project Showcase | forum post | now | drafted |
| selfh.st/submit | newsletter | now | drafted |
| Hackaday tips line | tip | now | drafted |
| Onmanorama (Kerala) | press pitch | Jan 2027 | drafted |
| worldmetrics.org best makerspace software | listing request | now | drafted |
| AlternativeTo (Fab Manager, Fabman, Snipe-IT, myTurn) | listing | now | drafted |
| TinkerHub TinkerSpace page | partner link | now | drafted |
| datengraben list of Leihladen software | email | now | drafted |
| awesome-selfhosted (Inventory Management) | PR, owner-written | from 2 Jan 2027 | todo |
| openalternative.co | listing | Jan 2027 | todo |
| opensourcealternative.to | listing | Jan 2027 | todo |
| make.co article idea | guest article | Jan 2027 | todo |
| ad-si/awesome-3d-printing | PR | after coverage or 100 stars | todo |
| FOSS United grants | grant | when ready | todo |

## Monthly routine

1. `BING_WEBMASTER_API_KEY=... npm run seo:keywords` (writes `seo-data/`, which is git-ignored). Copy the dated CSVs
   here if they change the plan. Add new seeds to `keywords.txt` first.
2. In Bing Webmaster Tools and Google Search Console: indexed pages, crawl errors, top queries and pages.
3. Pages at positions 5 to 20: sharpen the title and description, answer the query in the first paragraph, add links
   from related guides.
4. Pages with impressions but low click-through: rewrite the title and description only.
5. Two pages competing for one query: merge them or give them clearly different intents.
6. Re-check facts and dates on any guide older than six months, and bump `updated` in `content/site.json`.
7. Update the backlink tracker and the calendar.

## Writing rules for new guides

Answer-first definition, British English, "Space Works" in prose, sentence-case titles of 30 to 60 characters,
descriptions of 120 to 160, every number and date from a source linked in that section, no claims of training or
certification features, honest statuses (mobile apps in development, printer adapters coming soon), and every guide
links to at least one software guide or comparison. Add the guide to `content/guides.json` (new sections at the end).
