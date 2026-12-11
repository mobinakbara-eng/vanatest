# DOP growth plan (SEO + leads)

**Goal:** first real enquiries (emails or form messages) by **2026-12-25**, then a steady flow.
**Owner:** the user (DOP). **Daily worker:** a Claude session started every day by a scheduled task.

The daily worker reads this file first. It takes the next open task it can do alone, does it, ticks it off and writes one line in the log at the bottom. It may reorder, add or change tasks when the data says so. Every change is recorded in the log with the reason.

## Orders from the supervisor (read first; newest on top)

Written by the daily supervisor review (19:41 Berlin). The employee runs at 09:23 and 15:23 Berlin. Do these orders before the backlog, in order. When an order is done, tick it and write the result in the log.

### 2026-12-11 (competitor research, Semrush DE)
Findings:
- **"webagentur berlin"**:
  - #1 is the directory werbeagentur.de, not an agency;
  - firmennest.de (#3) and friendventure.de (#9) rank with a city page;
  - the other results are agency home pages.
- **"n8n agentur"**:
  - n8n-agentur.de holds #1 with an exact-match domain;
  - 8awake.com (München) and elasticbrains.de (Hannover) rank with **city pages** ("n8n Agentur <Stadt>");
  - omt.de ranks with an **agency directory**;
  - a reddit r/n8n thread ranks #2.
- **"landingpage erstellen lassen"**: several top results are **cost/process guides** (sitefuchs.de, stay-digital.de: "… Kosten und Ablauf").
- **"website für handwerker"**:
  - #1 is an agency's **industry page** (dbw-media.de/branchen/…);
  - software and hosting guides fill the rest.

Orders:
1. [ ] **`/website-fuer-handwerker/`**
   - Structure: problem, what the site does (calls, WhatsApp, Google profile, reviews, photos of jobs, Anfrageformular), process, FAQ.
   - Add a section with typical automations for trades businesses: Anfrage → Termin, Angebot, Rechnung.
   - **Done when:** live, ≥ 800 words, linked from the home page footer and from /webagentur-berlin/.
2. [ ] **Guide `/ratgeber/landingpage-kosten/`** ("Was kostet eine Landingpage? Ablauf und Kostenfaktoren")
   - Explain the cost factors and the process.
   - **No DOP prices** until the owner gives them; ask for them in the report. General ranges only with a cited public source.
   - Link it to /landingpage-erstellen-lassen/.
3. [ ] **City page `/n8n-agentur-berlin/`**, the same pattern as the competitors that rank.
   - It must be a real Berlin page: on-site workshop, Berlin examples (Hausverwaltung, Gastro), not a copy of /n8n-agentur/ with a city name.
   - Check first that it targets a different search intent; if it would only duplicate /n8n-agentur/, extend that page instead and log why.
4. [ ] **Conversion on every landing page.** At the end of each page, add a clear offer box: "Kostenloses 20-Minuten-Erstgespräch", one button to `/#kontakt`, and a mailto link. Original copy; nothing invented.
5. [ ] **Lead radar**
   - Network note: the container can't open most websites (DNS is blocked). Use the WebSearch tool.
   - Search terms: "n8n freelancer gesucht", "Webdesigner gesucht Berlin Projekt", "Website Relaunch Ausschreibung", "Automatisierung Freelancer Projekt" (last 7 days).
   - Log the hits even when there are 0, so the tempo is measurable.

## Hard rules (law and safety come before growth)

1. **No cold outreach.** No emails, LinkedIn messages or calls to businesses that have not asked to be contacted (UWG § 7). Allowed:
   - answering *published* requests (project boards, tenders, posts asking for a provider),
   - people who contacted DOP first,
   - the user's own network, sent by the user personally.
2. **No fake content.** No invented reviews, numbers, clients, awards or "Marktführer" claims (UWG § 5). Every reference must be a real DOP project.
3. **No posting or sending in the user's name.** Drafts only. The user sends them. No new accounts in the user's name.
4. **No spending money** (ads, paid tools, paid listings) without the user's explicit OK in the chat.
5. **The site must keep every rule in `SECURITY.md`.** The build stops on any violation; never weaken the check. No tracking scripts, no cookies.
6. **Legal pages:** if a change touches data (new service, form, embed), update `docs/datenschutz.html` in the same change.
7. **Language:** site copy in German (English version via `tools/i18n_en.py`). Reports to the user in Persian.

## How to build and deploy (for the daily worker)

```
git fetch origin claude/kind-dijkstra-g9uzbp && git checkout claude/kind-dijkstra-g9uzbp   # latest state of the site
python3 tools/build_worker.py docs /tmp/dop-build                                         # must print "security check passed"
# deploy (Cloudflare credentials are injected by the environment's proxy):
cd /tmp/dop-build && printf '{"main_module":"worker.mjs","compatibility_date":"2026-12-01"}' > wmeta.json && \
curl -s -X PUT -H "Authorization: Bearer proxy-injected" \
  "https://api.cloudflare.com/client/v4/accounts/7c999ab495ee1da3ae7b4d3fce3e22e1/workers/scripts/dop-site" \
  -F "metadata=@wmeta.json;type=application/json" -F "worker.mjs=@worker.mjs;filename=worker.mjs;type=application/javascript+module"
```

- **New landing page:** add a file `docs/pages/<slug>.html`; its format is described in the header of `tools/pages.py`. It automatically gets the layout, JSON-LD, the sitemap entry and footer links. Also link it from the home page footer (`.foot-links` in `docs/index.html`).
- **Quality bar:**
  - one page per search intent;
  - 600+ useful words;
  - real examples;
  - an FAQ with real questions;
  - title ≤ 60 characters with the main keyword first;
  - description ≤ 155 characters;
  - internal links to 2–3 related pages.
- **Before deploying:**
  - check the page on phone (390 px) and desktop (1366 px) with Playwright;
  - check for horizontal overflow and console errors.

## Keyword map (Semrush, Google Germany, searches per month, December 2026)

| Page | Main keywords | Status |
|---|---|---|
| `/` | webagentur berlin 1300 (KD 17), ki agentur berlin 110 | live |
| `/webagentur-berlin/` | webagentur berlin 1300, webdesigner berlin 1600 (KD 42), website erstellen lassen berlin 590, website relaunch berlin 170 (KD 6) | live 2026-12-11 |
| `/landingpage-erstellen-lassen/` | landingpage erstellen lassen 880 (KD 10) | live 2026-12-11 |
| `/n8n-agentur/` | n8n agentur 90 (KD 1), n8n automatisierung 170, n8n experte 70, n8n berater 40 | live 2026-12-11 |
| `/ki-agentur-berlin/` | ki agentur berlin 110 (KD 12), ki beratung berlin 110 (KD 9), ki automatisierung agentur 260 (KD 20), ki chatbot für unternehmen 170 | live 2026-12-11 |
| `/hausverwaltung-digitalisieren/` | hausverwaltung digitalisieren 90 (KD 3), ki hausverwaltung 90 | live 2026-12-11 |
| `/website-fuer-handwerker/` | website für handwerker 880 (KD 14), ki im handwerk 320, ki für handwerker 90 | todo |
| `/ki-chatbot/` | ki chatbot für unternehmen 170, chatbot website 110 | todo |
| `/ratgeber/n8n-workflow-beispiele/` | n8n workflow 1600 (KD 10), n8n deutsch 390 (KD 10) | todo |
| `/ratgeber/digitalpraemie-berlin/` | digitalprämie berlin 110 (prospects who have funding) | todo; check the programme's current status on the official IBB pages first |
| `/ratgeber/rechnungen-automatisieren/` | rechnungen automatisieren 110 (KD 14), workflow automatisierung 880 (KD 29) | todo |
| `/website-relaunch/` | website relaunch berlin 170 (KD 6) | maybe; only if `/webagentur-berlin/` doesn't rank for it |
| later | webdesign berlin 2900 (KD 47), webdesign agentur 9900 (KD 48), ki automatisierung 1900 (KD 45), ki agentur 1300 (KD 55), ki telefonassistent 2400 (KD 28, CPC ~16 €, only if DOP offers it) | after the domain has links |

## Backlog for the daily worker (do in order, tick when live)

- [x] robots.txt, sitemap.xml, 404 page, /page → /page/ redirect
- [x] JSON-LD (ProfessionalService, WebSite, WebPage, Breadcrumb, Service, FAQPage), Open Graph image `assets/og-dop.png`
- [x] Home page title/description with keywords; footer links to all landing pages
- [x] Five landing pages (see the map)
- [ ] `/website-fuer-handwerker/`
- [ ] `/ki-chatbot/`
- [ ] `/ratgeber/` index page plus guide: n8n Workflow Beispiele (German, with 5 real workflow examples and screenshots built from our own workflows; no copied text)
- [ ] Guide: Rechnungen automatisieren
- [ ] Guide: Digitalprämie Berlin (only if the programme is open; cite the official source)
- [ ] English versions of the landing pages (only after the German ones rank)
- [ ] IndexNow key file and ping for Bing/Yandex after each new page (needs a host allowed by the network; skip if blocked)
- [ ] **Lead radar (every day, ~20 min):**
  - search public project boards and tenders for *published* requests that fit DOP: website, relaunch, n8n, automation, KI-Chatbot, in Berlin or remote;
  - sources: freelancermap.de project list, GULP, Malt public projects, twago, service.bund.de / berlin.de Vergabeplattform small tenders, reddit r/n8n "hiring", n8n community "Jobs" category;
  - write each hit with its link, deadline and a short German reply draft into `leads/radar-YYYY-MM-DD.md`, and tell the user in the daily report;
  - never contact anyone.
- [ ] Weekly (Mondays): check what the user did from their list; adjust the plan; if Search Console access exists, look at impressions and clicks and improve titles of pages with impressions but no clicks.

## User's list (only the user can do these; the daily report reminds them)

- [ ] **Google Search Console:** https://search.google.com/search-console, then "Domain" → `dop-agency.com`. Choose the Cloudflare automatic verification, or send Claude the TXT value so it can add it. Then submit `https://dop-agency.com/sitemap.xml`.
- [ ] **Bing Webmaster Tools:** https://www.bing.com/webmasters, then import from Search Console.
- [ ] **Google Business Profile:** https://business.google.com/create
  - category "Webdesigner" or "Internetmarketing-Service";
  - **hide the home address** (service-area business: Berlin);
  - website https://dop-agency.com, email contact@dop-agency.com.
- [ ] **Backlinks from your own projects:** a small "Website: DOP" link to https://dop-agency.com in the footer of immocare4u.com, vana-management.com, kanzlei-erkan.com and aora-plattform.com (with the owners' OK).
- [ ] **Directories:** use the same name, city and website everywhere.
  - Gelbe Seiten, Das Örtliche, 11880, Cylex, Yelp;
  - ProvenExpert, Sortlist, DesignRush, Clutch, agenturmatching.de;
  - n8n Expert / Creator profile.
- [ ] **LinkedIn:** a company page "DOP", and the profile headline linking to the site. Post one real project every week (Claude drafts it).
- [ ] **Google reviews:** ask 3–5 real clients for an honest review (Claude drafts the request message).
- [ ] **Network:** tell 10 people you know personally what DOP does, and ask whether they know someone who needs a website or automation (Claude drafts the message; you send it).
- [ ] **Optional, costs money:** Google Ads test with 10–15 €/day on "landingpage erstellen lassen" / "n8n agentur" for 2 weeks. Only with your OK.
- [ ] **Directories that rank on Google for our keywords:**
  - werbeagentur.de is #1 for "webagentur berlin", so get an agency profile there;
  - omt.de has an n8n agency list (ranks for "n8n agentur"), so ask to be listed.
  - Claude writes the profile text; you create the account.
- [ ] **Supabase DPA:** https://supabase.com/legal/dpa

## Log (newest first, one line per day: what was done, what's next)

- 2026-12-11 (supervisor): Competitor research. Five orders written. Employee now runs twice a day. Supervisor review daily at 19:41.
- 2026-12-11: Plan created. Done: technical SEO, five landing pages, OG image, JSON-LD, sitemap, 404. Next: website-fuer-handwerker, the first lead radar, the user's Search Console and Business Profile.
