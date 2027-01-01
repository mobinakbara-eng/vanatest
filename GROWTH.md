# DOP growth plan (SEO + leads)

**Goal:** first real enquiries (emails or form messages) by **2026-12-25**, then a steady flow.
**Owner:** the user (DOP). **Daily worker:** a Claude session started every day by a scheduled task.

The daily worker reads this file first. It takes the next open task it can do alone, does it, ticks it off and writes one line in the log at the bottom. It may reorder, add or change tasks when the data says so. Every change is recorded in the log with the reason.

## Orders from the supervisor (read first; newest on top)

**Standing step for every supervisor review:** `python3 tools/site_stats.py 4` (visits from 2026-12-23 on; the 12 views before that are mostly our own tests), and count reminders sent (`dop_inbox.ext_id like 'fu%'`) and answers to them.

Written by the supervisor review (now Tue + Fri, 19:41 Berlin). The employee runs at 09:23 and 15:23 Berlin (twice a day since 2026-12-12; owner wants LOW usage cost: work focused, read only what you need, no long research). Do these orders before the backlog, in order. When an order is done, tick it and write the result in the log.

### 2027-01-01 supervisor (Fri evening)

- All e-mail sending is still off (owner decision of 31 December); nothing left the mailbox since the stop. 29 cold mails had gone out between the last review and the stop, no interested reply.
- Kleinanzeigen bot runs and is logged in; 2 new answers sent, no reply yet. No new website form requests.
- The team's packages (site, replies, finder, referrals, control) are built but not installed: waiting for the owner's yes. The review task no longer covers e-mail outreach.

### 2026-12-29 supervisor (Tue evening)

Status: 162 companies contacted by cold mail (4 new since 25 Dec, brake and holidays), 0 interested replies, 1 polite no, 1 "stop", 4 bounces (2.5 %, brake off again). 54 leads ready, fit 70 to 82; the ones read again are specific and correct. Since the last review: 9 applications to agencies (1 answer: a friendly no, wants to come back to us), 1 proposal for a public tender, 7 Kleinanzeigen messages since 27 Dec. Kleinanzeigen conversations: one client asked for references again and was answered; no order yet. 4 reminders sent so far, one of them was followed by an answer within 16 minutes.
Site: 646 page views in 4 days, but only 1 came from Google; many of the rest are probably bots, so do not read them as interest.
**The goal "first real enquiries by 2026-12-25" was reached only in part:** people talk to us on published requests, nobody has ordered.

- Lesson: we told a client to search for the names of our reference sites, and a web search finds neither. The hint now stands in `dop_references.note`; three lessons are in `dop_learnings`.
- Volume stays at 50 a day at most (`dop_ramp`). DKIM for dop-agency.com is still missing: SPF names Google, DMARC is `p=none`, there is no `google._domainkey`. Mails sent through Gmail "send as" keep gmail.com as envelope sender and signature, so DMARC alignment fails ([one guide says the same](https://agentpedia.codes/blog/free-custom-domain-email-cloudflare-brevo-gmail)). A mailbox on our own domain is the owner's decision.

Orders (small steps, at most 20 tool calls, no subagents; the 25 Dec orders stay valid):

1. [ ] After 4 January: one table of the December applications (source, sent, answered, what they said). Accept: every row checked in `dop_inbox` or Gmail.
2. [ ] Agency partners before vacation rentals; vacation rental only with fit_score 74 or higher. Accept: no new row below that.
3. [ ] Before any new application, check `dop_projects` and `dop_inbox` for an earlier mail to the same address (one tender office was asked the same question twice). Accept: no address written to twice without an answer.

### 2026-12-26 (owner: 50 more applications)

- 2026-12-26 (owner: "send 50 more"): 7 more individual applications queued to agencies that invite freelancers on their own page (6 DE, 1 AT; best fit: an AI/n8n automation role). About 380 agency sites scanned in total, 1-2 % invite freelancers, so 50 honest ones do not exist in one day. No cold mail or mass text used to fill the number. Next: check replies from 4 January, then scan new domains only in small batches.

### 2026-12-26 (owner: keep looking for projects)
- Two AI agencies that invite freelancers on their own career page, both for n8n work: Netzhandwerker (their form, receipt confirmed) and Prozessmeister Hamburg (e-mail). Career pages of small AI agencies are a good source: remote, on invoice, no CV needed.
- Checked and dropped: Friends of the Saint Paul Public Library (only firms in Minnesota), Lund Vermont (three client references with phone, clinical data, due 4 January), Halian n8n project (over since September), machdudas n8n job (closed), n8n Community "junior automation engineer" (full since 25 December).
- Open lead: a US foundation merges two websites, budget 25,000 USD, proposals by e-mail until 8 January. Only a paid aggregator names it; the original page was not found in two searches.

### 2026-12-25 supervisor (Fri evening)

Status: 158 companies contacted by cold mail (113 since 22 Dec), 0 interested replies, 1 polite no, 4 bounces (2.5 %; over the last three days above 3 %, so the brake is on: US 19, GB 4, IE 2 a day). 27 leads ready, fit 70 to 82; five read again, all specific and correct. Kleinanzeigen: 14 messages since 21 Dec, 2 conversations open. 5 applications to agencies and jobs since the last review, no real answer yet (holidays).
**The goal "first real enquiries by 2026-12-25" is only half reached:** two people talk to us, nobody has ordered.

- Volume stays at 50 a day (`dop_ramp`); the steps to 65 and 80 are cancelled. 149 vacation-rental managers without one human reply is above our own test size of 135.
- Main suspect is still delivery: mails leave through Gmail send-as, there is no Google DKIM key for dop-agency.com, so they probably fail DMARC alignment. A mailbox on our own domain costs money: owner decides.

Orders (small steps, one per run, at most 20 tool calls, no subagents):

1. [ ] Agency partners first: 10 new leads in `agency_partner` with `company_reg` for GB/IE and one real detail from their site. Accept: every address stands on their current contact page.
2. [ ] Vacation rental: store only leads with fit_score 74 or higher. Accept: no new row below that.
3. [ ] After 4 January: read every reply to the December applications and write in this file which kind of request answered. Accept: one short table.

### 2026-12-25 (Kleinanzeigen: open ad was missed)

- An open, fitting ad (Berlin, scored 68) was skipped on 2026-12-22 with `modal_not_visible`. Cause: Kleinanzeigen shows one of two message windows, the new dialog (`[role=dialog]`) or the older form (`#viewad-contact-modal-form`). The bot knew only the new one. It now finds both; tested on one ad of each kind without sending.
- The other seven good ads that had been skipped were opened again: all really deleted, nothing else was lost.
- Technical trouble on an open ad is now tried up to three times. After that the row says so: `summary` starts with `Technik:`. **Supervisor, every review:** `select id,title,summary from dop_projects where platform='kleinanzeigen.de' and summary like 'Technik:%'`; a hit means a fault in the bot, not a dead ad: fix it, restore the summary and set the row back to `new`.

### 2026-12-23 (owner: go on, find new customers)

- Numbers so far: 0 human replies to cold mail; the real answers came from published requests. So the search went to places where people ask for help themselves.
- **New sources, read by Planner K from now on:** jobs.wordpress.net (RSS, applications by e-mail, every hour) and the Arbeitnow job feed (freelance entries, once a day; form only, so they go to the owner's digest).
- **Agencies that invite freelancers on their own careers page** may be written to, also in Germany, because they asked for it. Only with such a published invitation, and only to the address given there. They are rare: about 10 searches found one.
- Three applications queued. Forms on JOIN are never filled in for the owner: applying opens an account, and its terms forbid opening one for someone else. If the company publishes its own address, apply there and ask whether that is enough.
- Third search round (2026-12-23, midday): two agencies with a published e-mail invitation for freelancers got an individual application: E-SITE (web developers) and digitalagenten Berlin (pool for AI automation and frontend). Both texts say openly that WordPress/TYPO3 is not our focus or stay with what we do; a CV is offered on request.
- Tenders: tendigo.de lists public tenders with a summary (robots.txt allows reading, not `/api/` or `_rsc`). Best fit: website BUGA29.de (headless CMS, basic work capped at 80,000 EUR net, request to participate due 2027-01-15; needs Berufsgenossenschaft membership and liability cover of 1,000,000 / 250,000 EUR): owner decides. Not for us: Theater Dortmund and kuppelkucker.de (TYPO3), Staatstheater Nürnberg (proof of Contentful experience), Bamberg (due the same day), Kulturweg der Vögte (a study, not a build).
- BUGA29 (owner said go, 2026-12-23): four non-binding questions go to the public contact address (documents by mail, deadline hour, minimum references, when insurance and Berufsgenossenschaft must be proven); a German draft of the request to participate went to the owner in chat, not into this repo. Only the owner can log in at xvergabe.de, sign, and confirm insurance. No price before he decides.
- Kleinanzeigen bot fixed (2026-12-23 evening): with 70 send slots a day a send was almost always due, so the inbox was not read for over 90 minutes. The loop now reads replies first whenever the last check is 28 minutes old (node "Sitzung speichern", `inboxDue`); the send slot stays for the next round.
- freebeen.com has many small German website and n8n projects; reading the list is allowed, contact needs the owner's free account. Check it only after the owner has registered; dates there may be refreshed, so look for signs of an old post.
- Do not read automatically: xvergabe.de (robots.txt blocks everything), freelancer.com (blocks ClaudeBot; use the alert mails only). dexeg.de hides its address behind a bot protection: owner only.
- Client quotes are live (home DE+EN, webagentur-berlin, website-fuer-handwerker, both reference pages). Ali Erkan and Vahid Naseri approved exactly these texts; never change a word without a new approval. No note below them (owner, 2026-12-23). See `drafts/kundenstimmen.md`.
- Second search round, no new request that fits: 32 community forums (9 do not answer), Mastodon, Bluesky, RemoteOK, We Work Remotely, Remotive, Blume, charity tenders. ILRI website tender (due 15 Jan) needs Drupal and three years of audited accounts; IFST closed in August. ActiveLink blocks AI crawlers in robots.txt: do not read it automatically.
- The first try to send the three applications failed: the mailer refuses links outside dop-agency.com (on purpose). Link the reference pages instead. A database check (`dop_inbox_mail_guard`) now refuses such a text when it is written.
- Checked, nothing usable: Hacker News December thread, freelancermap (login needed), US website tenders (local firms only or behind a paid aggregator).

### 2026-12-22 night (owner: which automations help sales; study of 108 agencies)

Plan with numbers and limits: `drafts/agenten-plan.md`. **All ten items were built the same night** (owner: "do them"):

1. [x] Quick answer: form → n8n "DOP – Formular-Eingang" sends the confirmation with one question per ticked topic within seconds (before, no confirmation went out at all: `CONFIRM_URL` was missing). Planner K writes the personal answer at its next hourly run.
2. [x] Instant check: /website-check/ and /en/website-check/ (`tools/worker_check.js`, `docs/check.js`).
3. [x] Reference matcher: table `dop_references`, read by planners C, D and K. New proof goes there, not into the prompts.
4. [x] Reminders: view `dop_followups_due` + function `dop_followup_add` (`lead-finder/outreach/followups.sql`), after 3 and 7 days, only for people who wrote to us first. Planner K writes them.
5. [x] Offer draft: planner K puts it into the owner's alert mail, price left blank.
6. [x] Project of the week: Wednesdays, own session. First one: /referenz-vana-management/ and `drafts/social/2026-12-23-vana-management.md`.
7. [x] /llms.txt, guide linked from the home page, /automatisierung-fuer-agenturen/ and /en/white-label-automation/.
8. [x] Cookie-free counts: `python3 tools/site_stats.py 7`. Form starts are left out on purpose: they need a script event in the visitor's browser (§ 25 TDDDG).
9. [x] Quote requests ready in `drafts/kundenstimmen.md`; the owner sends them himself.
10. [x] Brand gate: BRAND.md and `tools/brand_check.py`, part of every build.

### 2026-12-22 supervisor (Tue evening)

Status: 82 companies contacted (37 today), 0 human replies to cold mail, 3 bounces (3.7 %), 0 stops. The brake is on, so the next days run at half volume (US 19, GB 4, IE 2) until the rate is below 3 %. All ready leads were re-checked: every mail server resolves. Published requests: 6 Kleinanzeigen messages plus 1 in the evening, 1 VPN job application, 2 Make community proposals; 1 real reply (Kleinanzeigen), answered within 15 minutes. 7 agency partners ready.
Fixed: a bounce was counted once per mention in the bounce mail, so the day report showed 6 instead of 2.
The employee trigger is still disabled (usage). Orders for its next run:

1. [x] **Proof first.** Add a short "Wer baut das?" block (owner leads personally, own business ImmoCare4U, named client sites) to /webagentur-berlin/ and /en/vacation-rental-automation/. Everyone who replied asked for references. Facts only. Accept: security check passes, Playwright 390/1366 clean, deployed with tools/worker-metadata.json, pushed.
2. [x] **Agency page.** One English page for agency partners (white label, fixed price, we stay in the background), linked from the English page. Accept: real content only, no client numbers, same checks as above.
3. [ ] Work small: one deliverable per run, no subagents, at most 20 tool calls.

### 2026-12-22, evening (owner: too few projects, find new ways, use the experience of others)
- **Kleinanzeigen filter fault fixed:** every ad with "(m/w/d)" was dropped, even paid freelance projects, and "freelancer" was not a search term. 25 extra terms were tested: real supply stays at about 1 to 4 fitting ads a day.
- **Typing fault fixed:** the browser sometimes lost a letter ("Hllo"). The bot now compares the typed text with the draft and does not send a damaged one.
- **Agency partners:** the segment had never been worked, because Planner B stopped on the stock of other segments. It now runs daily with its own stock limit.
- **Make community:** the right board is `hire-help/74`, not `hire-a-pro`. Planner K reads it every hour.
- **Tested and dropped:** Bubble, Ghost, Frappe, WeWeb, Shopify and Discourse job boards (almost only sellers), Contracts Finder (no open website tender), freelancermap (one fitting project in two weeks).
- **Experience of others:** in SparkToro's agency surveys referrals from clients are the top source, partner referrals come second, and only about 6 % name outbound sales first. So: past clients, partners and published requests before more cold mail.
- Texts for Hacker News and a postal letter test: `drafts/neue-wege.md`. Letters cost money: owner decides.

### 2026-12-22 (owner: audit the whole system, raise efficiency)
Bottlenecks found, and what changed:
- **Cold-mail supply was zero.** Planner A checked about 90 firms and stored 0: WebFetch was blocked, domains were guessed, runs stopped early. New `lead-finder/tools/scout.py` reads a named company's own site by plain HTTPS, lists the address it publishes, checks Companies House / CRO and shows real sentences about manual work. It is a reading aid for companies picked one by one, not a list builder; the planner still confirms every address on its page. Planners A and B were rewritten around it.
- airroi.com is off limits (its terms forbid automated access). findrentals.com, visitnorthnorfolk.com and the CRO open data are active sources.
- Christmas: the owner's rule "do not pause again without the owner" stands, so sending continues on weekdays. A pause from 24 December to 1 January is only a recommendation to him.
- **Published requests are the best channel.** Planner K now also reads new n8n Community jobs every hour and queues the application at once (about 20 minutes to sending, weekends too), without extra n8n executions.
- **Kleinanzeigen:** real demand is about 0 to 1 fitting request a day, so 70 a day is a ceiling, not a target. Requests up to 30 days old may be answered if the ad is still online; keyword "ki" replaced by "seo".
- **Brevo is not for cold mail** (its policy requires consent). This replaces the earlier "move sending to Brevo" order.
- Freelancer.com bids still wait for the official API token of the owner. No browser bot.
- Second order the same day (learn from companies with results): research, analysis and changes are in `lead-finder/outreach/RESEARCH_2026-12-22.md`. Shorter mails, follow-up after 3 days plus a last one, planners in rounds, example sketches on the English page. Judge the segment only after 135 contacted companies.
- Third order the same day (reach 135 contacted companies within two days, faster and more precise): 363 domains checked, 59 new US leads with a mail written from their own owner page. The daily total stays at 50 from one mailbox; unused GB/IE slots went to the US (38 / 8 / 4). Planner A now tests 50+ domains per round. The bounce brake (3 %) stays on.

### 2026-12-18 supervisor (Fri evening)

Status: 43 cold mails (US 16, GB 20, IE 7), 0 human replies, 0 bounces, 0 stops; follow-ups are due from 20 Dec. Ready leads: 9, but none with fit_score >= 70, so the Daily Run has nothing to send until Planer A/B run again on Monday. Projects: n8n Community 2 applied (1 real reply, answered automatically today), Kleinanzeigen 2 applied, 63 skipped (good ads are deleted within hours). The reply system (dop_inbox) works: first automatic answer sent 18 Dec from contact@ in the same thread. The employee trigger is still disabled (usage); these orders are for its next run when it is switched on.

1. [ ] **Work small** (usage cost): one deliverable per run, no subagents, at most 20 tool calls.
2. [ ] **Published requests first.** Improve Planer C's sources: find 3 public boards where people post paid website/automation requests with an e-mail or an apply-by-mail note (like the n8n Community "hiring" category). Add them to dop_sources as `proposed` with note '[PLATFORM] …'. Accept: 3 rows with a working URL and one example post each.
3. [x] **Proof page for the reply questions.** Founders ask "did you build it yourselves, which paying clients, who leads". Add a short "Wer baut das?" block (owner leads personally, own business ImmoCare4U, named client sites) to /webagentur-berlin/ and /en/vacation-rental-automation/. Facts only. Accept: security check passes, Playwright 390/1366 clean, deployed with tools/worker-metadata.json, pushed.

### 2026-12-18 (owner: the system runs without him; Claude decides)

The owner gave Claude full decision freedom. The system must run without his intervention.

**His only touchpoints:**
1. Brevo API key and DNS records for DKIM. He registered at Brevo on 2026-12-18.
2. Hot leads. Anyone who wants a price, a call or a contract triggers a mail "DOP: Interessent wartet". He decides on those and delivers the work.

**Business rules** (Planer K uses them in every answer):
- paid projects only;
- fixed price per project after a short scoping;
- 50 % at start, 50 % on delivery;
- no revenue-share-only, equity or unpaid trial work;
- no packages;
- Claude never names a price.

**Cold e-mail: paused in the morning, back on the same day (owner, 2026-12-18 afternoon: "restart my previous system and move your own system forward independently").**
- `send_window` restored: US `15:30-20:30`, GB `10:00-15:30`, IE `10:00-15:30`. The Daily Run sends again from its next start (07:40).
- Still true: mails go out via Gmail send-as, so DKIM is not aligned with dop-agency.com. Move sending to Brevo with DKIM as soon as the owner adds the key; do not pause again without the owner.

**Replies run end to end.** New table `dop_inbox` (channels email, form, kleinanzeigen).
- n8n "DOP – Antworten":
  - reads contact@ every 20 min, 06:31–22:30 Berlin;
  - sends approved answers from contact@ in the same thread;
  - mails the owner about hot leads.
- n8n "DOP – Kleinanzeigen Bot":
  - reads Kleinanzeigen messages every ~30 min inside its loop, over KA's own messagebox API with the logged-in session, so no extra executions;
  - sends approved answers, max 2 per round;
  - reads each answer back to confirm it arrived.
- Planer K (hourly 08:17–20:17) classifies each message as ignored, owner or answered, and writes the answer.

**Kleinanzeigen outreach (owner, 2026-12-21: never stop, up to 70 a day, random times, not only Berlin):**
- The KA bot sends at most 70 first messages a day, at random times between 08:00 and 21:30 Berlin, at least 6 minutes apart. It sends only to real Gesuche that Planer K or D scored as a fit (score >= 60). The real number depends on how many such ads exist: 70 is a ceiling, not a target. Never lower the fit bar or send template texts to reach it.
- Search covers all of Germany (Kleinanzeigen is Germany-only); other countries come through the other platforms in Planer D.
- Each loop round writes a heartbeat to `dop_heartbeat` (name 'ka'). Planer K restarts the loop over the Auffrischen webhook when the heartbeat is older than 45 minutes.
- On a captcha the bot stops for the day. No anti-detection, proxies or captcha solving.
- 2026-12-21: fixed the send flow for Kleinanzeigen's new contact dialog. Since 12-16 every attempt had failed with `no_contact_form`.

**Back on (owner, same day):** Planer A and B, the Freelancer.com alerts, and Planer D's full prompt (all platforms) run as before 2026-12-18. The reply system above runs in addition, independently.

**Supervisor:**
- The old system (cold e-mail, Planer A/B/C/D, Freelancer alerts) and the reply system both run; do not switch either off without the owner.
- Look at `dop_inbox` for rows in status `error`, and `answered` rows older than 2 hours.
- Keep n8n executions low: the DOP loops run inside one execution each per day.

### 2026-12-15 supervisor (Tue evening)

Status: 32 outreach e-mails sent on Mon 2026-12-14 (US 15, GB 12, IE 5), 0 human replies yet, 2 auto-replies (were wrongly counted as replies and stopped the follow-up; fixed in n8n "DOP – Daily Run" and the suppression rows removed). Kleinanzeigen bot: 2 replies sent so far; its daily loop stopped after the 06:04 check today (cause unknown, success executions now saved for one day to find it); missed send times are now dropped instead of sent in a burst, and at least 30 minutes lie between two sends. Freelancer.com alert mails are now read by n8n "DOP – Freelancer Alerts" (daily 07:47) into dop_projects; Planer D scores them. **On 2026-12-15 Planers A, B, C and D all failed with "usage limit reached"**: the account's Claude usage is the bottleneck, so no new leads were added since 2026-12-12 (only 6 ready leads with fit >= 70 left). Your runs are cut to ONE a day (15:23 Berlin) so the planners, which feed the outreach, get the usage.

1. [ ] **Work small.** One focused deliverable per run, no lead radar web searches on days when an order needs the budget, no subagents, read only the files you need. If a task would take more than about 20 tool calls, split it and log the rest as the next step.
2. [ ] **Lead radar only every second run** (cost). On the other runs, improve one existing page that gets impressions (Search Console data, if the owner connected it; otherwise the /smoobu-automatisierung/ and /en/vacation-rental-automation/ pages): clearer first screen, one real proof, one call to action. Accept: security check passes, Playwright 390/1366 clean, deployed with tools/worker-metadata.json, pushed.
3. [ ] Do not add new SEO pages this week unless orders 1–2 are done; the goal (first enquiries by 2026-12-25) now depends on the outreach and the platform replies, not on more pages.

### 2026-12-14 (owner, in chat with the employee)
- **No packages.** No "Starter", "Express" or package offers with fixed prices on the site, in ads, replies, planner texts or drafts. The entry offer box was removed from all landing pages on 2026-12-14. The package table in drafts/woche1-plan.md is rejected.
- **Do not ask the owner questions.** Solve problems yourself within the hard rules. When facts are missing, leave them out instead of asking. Reports say what was done, not what the owner must answer.

### 2026-12-13 (owner, read this before anything else)

- **The e-mail outreach is the owner's own plan, set up by the owner with the supervisor. It is NOT an uncoordinated system and it is not your job to stop, report or change it.** Supabase "Dop" + n8n "DOP – Daily Run" + planners A/B/C send to US/UK/IE businesses from contact@dop-agency.com: 35/day from Mon 2026-12-14, then 50/65/80, only where the recipient's law allows it (CAN-SPAM, PECR corporate subscribers, IE S.I. 336/2011), with full legal footer and stop line. No cold e-mail to DE/AT/CH/IT/ES/NL. Leave it alone; do not mention it as a risk in your reports.
- Hard rule 1 below ("no cold outreach") is about YOUR work (no messages from you to anyone). It does not apply to that system.
- The "max UK 4 + US 6 / MODE test" note in the 2026-12-12 evening block is outdated; the line under "2026-12-12 night" is current.

### 2026-12-12 night (owner: more projects from the e-mails, lower cost)

Outreach now (replaces the outreach notes below): Supabase "Dop" + n8n "DOP – Daily Run" in MODE live, from contact@dop-agency.com only. Ramp 35/day (from Mon 2026-12-14), then 50, 65, 80 (`dop_ramp`), brake at >3 % bounce/stop. Only leads with fit_score >= 70, best first. One planner-written follow-up per lead. Planners A/B/C run on Sonnet. US/UK/IE prospects who reply will look at dop-agency.com, which is German only: that loses them.

1. [x] English landing page for holiday-let / vacation-rental managers: `docs/pages/en/vacation-rental-automation/` (or the site's existing page pattern), `lang="en"`, hreflang pair with /smoobu-automatisierung/. Content: what we build (guest messages on WhatsApp/e-mail, cleaning handovers, owner reports, channel sync), the real ImmoCare4U setup as OUR OWN business, how a first small project runs, the free written sketch offer, contact form/e-mail. No invented numbers or clients. Accept: security check passes, Playwright 390/1366 clean, linked from the footer ("English") and from /smoobu-automatisierung/, deployed with tools/worker-metadata.json, pushed.
2. [x] Short English Impressum/privacy note on that page (link to datenschutz.html#… English summary) so UK/IE/US visitors find the legal info.
3. [x] drafts/sketch-template.md: a one-page English "workflow sketch" template (problem → trigger → steps → tools → first step), so a positive reply ("yes, send the sketch") can be answered the same day. No prices unless the owner set them.

### 2026-12-12 evening (owner: start US + UK-Ltd outreach today, email only)

- Telegram is not used anywhere; all results come by email.
- n8n Cloud workflow "DOP – Daily Run" (repo copy: lead-finder/n8n/dop-daily-run.json, guide DAILY-RUN.md) runs ONE execution a day (the account has 2000 executions in total, ImmoCare uses most). It does the project search 4x a day and the US short-term-rental managers / UK Ltd outreach at random times, (OUTDATED, see 2026-12-13) max UK 4 + US 6 per weekday, one follow-up, stop/bounce = whole domain suppressed. It starts in MODE 'test' (samples to the owner); 'live' only after the owner approves the samples.
- Do not build another n8n workflow with its own schedule without counting executions first.

### 2026-12-12 late (owner decisions on outreach)

- Postal letters are cancelled by the owner. Do not draft or plan any.
- ImmoCare4U is the owner's own company. Always say so ("our own short-term rental business"), never present it as an outside client (UWG § 5).
- No inbox or domain rotation to push cold-email volume past spam filters. Outreach email, if ever, is low-volume and targeted, only where the recipient's law allows it (see Datenschutz section 6).

### 2026-12-12 (owner: present the Smoobu work for ImmoCare4U much more strongly)

The owner says our strongest real proof is the Smoobu automation for ImmoCare4U (Booking.com, Airbnb, WhatsApp, email), and the site under-sold it. The supervisor has done: homepage section 02 now shows this flow with a link, project card relabelled, new page /smoobu-automatisierung/ (case + offer for holiday-rental hosts), links from hausverwaltung-digitalisieren, webagentur-berlin, n8n-agentur-berlin, ki-agentur-berlin.
- [x] Add the ImmoCare4U Smoobu questions to drafts/case-studies-questions.md (what exactly is sent when, how many flats, time saved, tool used, may we name numbers). Use NOTHING on the site until the owner answers; no invented numbers (UWG § 5).
- [x] Keyword research for the holiday-rental niche (Semrush DE): smoobu api (90), smoobu online check-in (90), smoobu alternativen (90), plus ferienwohnung automatisieren / airbnb nachrichten automatisieren / gästekommunikation automatisieren. Write the map into the Keyword map section; propose at most one more page, only if it adds real value beyond /smoobu-automatisierung/.
- [ ] When a new page mentions holiday rentals, WhatsApp or guest messages, link /smoobu-automatisierung/ once, naturally.

### 2026-12-11 evening (after research: conversion and proof first)
Three pages are being written in parallel right now (website-fuer-handwerker, n8n-agentur-berlin, ki-chatbot); the supervisor deploys them. Then:
1. [ ] **Case-study pages from DOP's own real projects** (1/4 live: /referenz-kanzlei-erkan/ on 2026-12-12; the other three wait for owner answers in drafts/case-studies-questions.md): ImmoCare4U, VANA, AORA, Kanzlei Erkan. Use only facts that are visible in the repo or confirmed by the owner. Put open facts as questions in the report; don't invent them. Slugs `referenz-<name>`. Link each from the matching landing page.
2. [x] **Lead magnet page `/automatisierungs-check/`**: "Kostenloser Automatisierungs-Check". The visitor describes 3 repetitive tasks in the existing contact form, and DOP replies within 2 business days with what can be automated. Reuse the existing form and add no new data fields. If a field is added, update the Datenschutz page.
3. [x] **Entry offer box** (REMOVED 2026-12-14 on owner instruction: no packages; was live 2026-12-12 in the shared CTA of every landing page via tools/pages.py; no prices yet): "Starter-Automatisierung" and "Landingpage in 10 Tagen". Without prices until the owner gives them. Ask for them in every report until answered.
4. [x] **Profile texts** (German, ready to paste) in `drafts/profiles.md` for the owner: Google Business Profile, werbeagentur.de, omt.de n8n list, LinkedIn company page.
5. [x] **Network messages** in `drafts/network.md`: 3 short, personal messages (WhatsApp / LinkedIn) the owner sends to people they know. Never sent by Claude.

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
2. [x] **Guide `/ratgeber/landingpage-kosten/`** (live 2026-12-14, no price ranges: none could be verified against a source) ("Was kostet eine Landingpage? Ablauf und Kostenfaktoren")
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

## Learnings (research log; the supervisor adds to it every day, with sources)

- **2026-12-11: Google timing for new sites.**
  - Google says discovering a new URL takes about 20 hours, and indexing takes roughly 1–3 weeks.
  - New domains can get many pages indexed and then dropped again.
  - **So SEO alone will not bring enquiries by 2026-12-25.** Pages written now pay off in January and February.
  - Sources: ppc.land/google-says-new-pages-take-about-20-hours-to-be-found-some-never-are ; seroundtable.com/google-new-sites-time-value-42489.html
- **2026-12-11: Google's "scaled content abuse" policy (March 2024, still enforced).**
  - Many keyword pages made mainly to rank, without real value, get demoted, either automatically or by a manual action.
  - **So no page factory:** at most ~2–3 strong pages a day, each genuinely different and useful.
  - Source: developers.google.com/search/blog/2024/03/core-update-spam-policies
- **2026-12-11: How new agencies win their first clients.**
  - What works:
    - proof (case studies and demos) instead of promises;
    - a narrow niche instead of "we do everything";
    - a low-risk first offer (a small fixed package);
    - a free lead magnet (check or audit).
  - Typical first n8n clients are companies that lose many hours a week to manual copy work, for example construction firms moving estimate data into accounting.
  - Sources: dev.to/datta_kharad_3fd1383b5036/how-to-launch-an-ai-automation-agency-with-n8n-in-2026-packaging-pricing-and-getting-your-first-3kem ; skool.com/ai-automation-society (win reports) ; kinsta.com/de/blog/wordpress-agenturen-neue-kunden-gewinnen/
- **Consequence for the 2-week goal:**
  - The fastest enquiries come from:
    - (1) the owner's network and existing clients;
    - (2) published requests (lead radar);
    - (3) Google Business Profile and directories that already rank;
    - (4) optionally paid search.
  - The site's job right now is to **convert** those visitors: proof, a clear entry offer and an easy way to contact DOP.

## Hard rules (law and safety come before growth)

- **Owner's rule (2026-12-12): nothing is ever sent from the owner's personal Gmail address.** Every e-mail for DOP goes out from contact@dop-agency.com (through the n8n Gmail credential with send-as), never through a connector that sends as the personal account.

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
cp tools/worker-metadata.json /tmp/dop-build/wmeta.json && cd /tmp/dop-build && \
curl -s -X PUT -H "Authorization: Bearer proxy-injected" \
  "https://api.cloudflare.com/client/v4/accounts/7c999ab495ee1da3ae7b4d3fce3e22e1/workers/scripts/dop-site" \
  -F "metadata=@wmeta.json;type=application/json" -F "worker.mjs=@worker.mjs;filename=worker.mjs;type=application/javascript+module"
```

- **Always deploy with `tools/worker-metadata.json`.** It keeps the mail binding and the `NOTIFY_TO` secret that the contact form needs. Without it, the form stops sending notification emails.

- **After every deploy with new or changed pages:** `python3 tools/indexnow.py /new-page/` tells Bing and the other IndexNow engines at once (no login). Google reads the sitemap.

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
| `/ferienwohnung-berlin/` | ferienwohnung berlin (Vermieter/Verwalter), ferienwohnungen automatisieren | live 2026-12-12 |
| `/hausverwaltung-berlin/` | hausverwaltung berlin digital, digitalisierung hausverwaltung berlin | live 2026-12-12 |
| `/ratgeber/n8n-workflow-beispiele/` | n8n workflow 1600 (KD 10), n8n deutsch 390 (KD 10) | todo |
| `/ratgeber/digitalpraemie-berlin/` | digitalprämie berlin 110 (prospects who have funding) | todo; check the programme's current status on the official IBB pages first |
| `/ratgeber/rechnungen-automatisieren/` | rechnungen automatisieren 110 (KD 14), workflow automatisierung 880 (KD 29) | todo |
| `/website-relaunch/` | website relaunch berlin 170 (KD 6) | maybe; only if `/webagentur-berlin/` doesn't rank for it |
| `/smoobu-automatisierung/` (Semrush DE, 2026-12-12) | smoobu api 90 (KD 16, CPC 10.6 €), smoobu online check-in 90 (KD 17, informational), smoobu whatsapp 20, airbnb automatische nachrichten 20, ferienwohnung automatisieren 20 (CPC 5.7 €) | live; add short sections "Smoobu API und Webhooks" and "Online-Check-in" only after the owner confirms what is really used |
| not for us | smoobu 8100 (brand/navigational), smoobu alternativen 90 (software comparison, CPC 17.8 €), channel manager ferienwohnung 260, ferienwohnung software 210 (KD 50): people searching these want software, not a service; DOP does not sell one | skip |
| no volume | smoobu automatisierung, airbnb automatisierung, gästekommunikation automatisieren, airbnb nachrichten automatisieren, ferienwohnung digitaler check-in, booking.com automatische nachrichten, ferienwohnung whatsapp: 0 or no data | — |
| later | webdesign berlin 2900 (KD 47), webdesign agentur 9900 (KD 48), ki automatisierung 1900 (KD 45), ki agentur 1300 (KD 55), ki telefonassistent 2400 (KD 28, CPC ~16 €, only if DOP offers it) | after the domain has links |

## Backlog for the daily worker (do in order, tick when live)

- [x] robots.txt, sitemap.xml, 404 page, /page → /page/ redirect
- [x] JSON-LD (ProfessionalService, WebSite, WebPage, Breadcrumb, Service, FAQPage), Open Graph image `assets/og-dop.png`
- [x] Home page title/description with keywords; footer links to all landing pages
- [x] Five landing pages (see the map)
- [ ] `/website-fuer-handwerker/`
- [ ] `/ki-chatbot/`
- [x] `/ratgeber/` index page plus guide: n8n Workflow Beispiele (live 2026-12-14; no screenshots, node chains described in text) (German, with 5 real workflow examples and screenshots built from our own workflows; no copied text)
- [ ] Guide: Rechnungen automatisieren
- [ ] Guide: Digitalprämie Berlin (only if the programme is open; cite the official source)
- [ ] English versions of the landing pages (only after the German ones rank)
- [x] IndexNow: `tools/indexnow.py` (2026-12-23)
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
- [x] **Backlinks from your own projects:** a small "Website: DOP" link to https://dop-agency.com in the footer of immocare4u.com, vana-management.com, kanzlei-erkan.com and aora-plattform.com (with the owners' OK). **Status 2026-12-23:** live on aora-plattform.com (home page), kanzlei-erkan.com (DE/EN/TR, Ali Erkan agreed), vana-management.com (home page, Vahid Naseri agreed) and immocare4u.com (home page).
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
- [ ] ~~**Brevo (needed before cold e-mail starts again):**~~ Dropped for cold mail on 2026-12-22: Brevo's anti-spam policy requires consent and suspends accounts for cold lists. The aligned option is a real mailbox on dop-agency.com with DKIM (costs money, owner decides).
  - finish the registration mail;
  - create an API key at https://app.brevo.com/settings/keys/api and save it in n8n (Overview → Credentials) as credential "Brevo DOP";
  - authenticate the domain at https://app.brevo.com/senders/domain/list (Claude adds the DNS records in Cloudflare).

## Log (newest first, one line per day: what was done, what's next)

- 2026-12-30 (project of the week): /referenz-immocare4u/ is live (our own business; facts checked and measured on the live site today), linked from the home footer, /webagentur-berlin/ and /hausverwaltung-digitalisieren/. LinkedIn text and video script: drafts/social/2026-12-30-immocare4u.md. No new customer quote; still missing: AORA, Maxim, Goodtime, Mouazzen. Next: AORA needs the owner's answers in drafts/case-studies-questions.md first.
- 2026-12-22 night (owner: do the ten items of the agent plan): built and deployed all ten, see the newest order block. Five new pages, website check, llms.txt, counts, brand gate, reminders, reference table. Next: read the counts after one week, customer quotes from the owner.
- 2026-12-21 (owner: Kleinanzeigen must never stop, up to 70 a day, random times, not only Berlin): fixed the KA send flow for the new contact dialog (every send since 12-16 had failed). Cap 15 -> 70, random slots 08:00–21:30, at least 6 min apart; only real fitting Gesuche. A heartbeat plus a Planer K watchdog restarts the loop. 8 KA ads ready.
- 2026-12-20 (owner: more and more precise cold e-mails): Planer A and B now run every day (were Mon–Fri) with higher targets (A 0.8 x total + 5, B 0.5 x total). New PRECISION rule in both: one visible pain from the company's site (stored as "pain: …" in facts) or no lead; the mail is built around that pain with one concrete workflow and a free sketch offer. Planer A re-checks ready leads below fit 70 (rewrite or block). Ramp unchanged: 50/day from 2026-12-21. Sending still via Gmail without DKIM until Brevo.

- 2026-12-18 (supervisor): 43 sent, 0 replies, 0 bounces; ready leads all below fit 70 (nothing to send until Monday). 3 lessons added to dop_learnings. First automatic reply sent (Synvora). Orders written. No site deploy needed.

- 2026-12-18 (owner chat): owner gave full autonomy.
  - Cold e-mail paused until DKIM works; Planer A/B and Freelancer stopped.
  - `dop_inbox` plus the "DOP – Antworten" loop answer e-mail and form messages from contact@; the KA bot now reads and answers Kleinanzeigen messages; Planer K writes the answers hourly.
  - KA bot fixed: out of memory on 12-17; the search now runs every 50 min inside the bot.
  - Next: Brevo with DKIM (owner key), then cold e-mail again; fix the Search Console 404/redirect report.
- 2026-12-16 (employee, catch-up for the missed 12-15 runs): first screen of /en/vacation-rental-automation/ (the outreach target) reworked: a clear benefit headline, ONE call to action ("Get your free workflow sketch" → /en/#kontakt) and one real proof line (our own ImmoCare4U). tools/pages.py supports optional `cta` / `cta_url` / `proof` meta. No lead radar this run (order 2: every second run). Next run: radar + the same treatment for /smoobu-automatisierung/.
- 2026-12-15 (supervisor): 32 outreach mails sent Mon, 0 human replies, 2 auto-replies (no longer stop the follow-up). Outreach footer now links /en/vacation-rental-automation/. Kleinanzeigen bot: loop died after 06:04, fixed burst risk, re-started; 2 replies sent. Freelancer alert ingestion live. All planners failed today on the usage limit: employee cut to one run a day (15:23).

- 2026-12-14 14:23 (employee): /ratgeber/ (index) and /ratgeber/n8n-workflow-beispiele/ are live: 5 workflows, 3 from our own practice (tender search with TED + RSS, alert-mail scoring, guest messages for ImmoCare4U) and 2 marked as typical patterns. Linked from /n8n-agentur/. Lead radar: see leads/radar-2026-12-14.md. Next: guide Rechnungen automatisieren.
- 2026-12-14 (employee, owner instruction): removed the package offer box from every landing page; package table in woche1-plan.md marked as rejected. Switched off Cloudflare Web Analytics auto-injection (RUM site for dop-agency.com: auto_install=false, enabled=false) through the API, which restores SECURITY.md §4.
- 2026-12-14 08:23 (employee): /ratgeber/landingpage-kosten/ is live (7 cost factors, process, how to spot a fair offer, FAQ; no price ranges and no DOP prices; linked from /landingpage-erstellen-lassen/). QA found that the live 404 page loads a Cloudflare Insights beacon (blocked by the CSP). SECURITY.md §4 says Web Analytics injection must stay off, so the owner or supervisor should switch it off in the Cloudflare dashboard. Lead radar: 0 new hits. Next: /ratgeber/ index + n8n Workflow Beispiele.
- 2026-12-13 14:23 (employee): drafts/profiles.md (Google Business Profile, werbeagentur.de, omt.de listing request, LinkedIn DE/EN) and drafts/network.md (3 personal messages) are ready for the owner. No site change, so no deploy. Lead radar: 0 hits. Next: the backlog (/ratgeber/ index + n8n Workflow Beispiele), unless new orders come.
- 2026-12-13 08:23 (employee): /en/vacation-rental-automation/ is live (lang=en, hreflang pair with /smoobu-automatisierung/, linked from every landing-page footer and from the Smoobu page). tools/pages.py now supports English pages (`lang: en`, `path: en/<slug>`, `alt_de: <slug>`). The Datenschutz page has an English summary at #english, linked from the EN page. drafts/sketch-template.md written. Lead radar: 0 new hits. Next: order 4 of 2026-12-11 (profile texts).
- 2026-12-12 17:23 (employee): Smoobu questions added to drafts/case-studies-questions.md. Holiday-rental keywords researched in Semrush DE and added to the keyword map. Proposal: **no extra page**; the niche is small (largest service-intent term: smoobu api 90), and a later section on /smoobu-automatisierung/ is enough. Entry offer box (Starter-Automatisierung, Landingpage in 10 Tagen, free 20-minute call) is live on every landing page. Lead radar: 2 more possible hits. Next: order 4 (profile texts).
- 2026-12-12 14:23 (employee): /referenz-kanzlei-erkan/ is live (about 900 words, facts only from kanzlei/README.md and git; linked from /webagentur-berlin/ and the home footer). Owner questions for ImmoCare4U, VANA and AORA are in drafts/case-studies-questions.md. Lead radar: 3 possible hits, dates unverified (leads/radar-2026-12-12.md). Next: order 3 (entry offer box).
- 2026-12-12 (supervisor): The employee runs of 12-12 could not push (repo not attached to those sessions). /automatisierungs-check/ (deployed 11:2x) was rebuilt into the repo from the live worker, byte-identical. The lead radar of that run (0 hits) and drafts/case-studies-questions.md were lost. The employee now runs in its own persistent session with the repo (trigger trig_01FdkHTwiD1k1mJQfk6zF88T).
- 2026-12-11 (supervisor, late): 3 parallel sessions wrote website-fuer-handwerker, n8n-agentur-berlin, ki-chatbot; footer links added; QA ok; deployed.
- 2026-12-11 (supervisor): Competitor research. Five orders written. Employee now runs twice a day. Supervisor review daily at 19:41.
- 2026-12-11: Plan created. Done: technical SEO, five landing pages, OG image, JSON-LD, sitemap, 404. Next: website-fuer-handwerker, the first lead radar, the user's Search Console and Business Profile.

### 2026-12-31 project search (night round)
- Read in the original: Lowestoft Town Hall (dropped: UK insurer with 5m cover, UK hosting, meetings in person), Choose Clean Water audit (dropped: needs nonprofit audits and Squarespace experience), Fayetteville WV and a Massachusetts nonprofit (questions queued by e-mail, no price).
- The Portland chamber call is gone from its own site (404). Aggregators keep dead calls: always open the original first.
- Lesson: public tenders mostly fail on insurance, references or location. Fresh small German requests on freebeen fit better, but need the owner's account.

## 2026-12-31 New strategy (four research reports, replaces the channel order above)

- Recount: 189 cold mails, 0 interested, 7 bounces; 25 answers to published requests, 2 conversations; 12 agency applications, 1 friendly no. Referrals never tried.
- Main niche (60-day test): small Berlin law firms with foreign-language clients. Backup: renovation firms. Offer: multilingual, cookie-free website, fixed written price.
- Channel order: 1 introductions, 2 published requests with a strict fit filter, 3 individual paper letters, 4 local partners. No cold e-mail, DM or cold call in Germany.
- Answer rule: answer the person's own question first, then ask one. Never write "genau das machen wir" when no matching reference exists. No WordPress, Shopify or PHP jobs without a real reference.
- Checks: 1 February (fewer than 3 law-firm conversations: move to renovation); 1 March (10 conversations without a deposit: change offer or price).
- Waiting for the owner: whether cold mail to rental managers stops, letter budget, phone number for the site.

## 2026-12-31 E-mail sending is OFF (owner decision)

- The owner stopped all DOP e-mail: the shared mailbox must not be put at risk. Off: n8n Daily Run, Antworten, Formular-Eingang; planners A, B, C; database trigger `dop_mail_lock` parks every mail row as `owner`.
- Do not switch any of it on again without the owner's word. Any later mail needs a separate mailbox first.
- Still on: Kleinanzeigen bot, planners K and D, community and freelancer readers. The website form still stores requests, but sends no confirmation.
