# Instagram Reels to qualified leads: legal funnels for a small Berlin renovation + financing-advice company (Germany/EU, 2025–2026)

Research date: 2026-12-07. Method: web search + page reads only (no code run). Note: source quality is uneven. Meta's developer docs, statute texts and law-firm/IHK pages are primary or close to it. Almost all conversion numbers come from vendors that sell DM automation.

## 1. CTA patterns that work in reels (comment-keyword to DM, link in bio, lead magnets, stories, broadcast channels; spoken vs on-screen placement; German examples)

### Takeaway
The main pattern in 2025–2026 is "comment KEYWORD" → automated private-reply DM (ManyChat or similar, running on Meta's official API) → one short message with one button/link to a lead magnet or booking page. Meta's rules shape this funnel: one private reply per comment, sent within 7 days, and further messages only after the user replies. For a financing/renovation firm the natural lead magnets are checklists, Förder (subsidy) guides and calculators. I found little hard, sourced evidence on German Immobilien/Finanzierung creators' exact CTA scripts, or on spoken vs on-screen timing.

### Cited Findings
- How the mechanism works: each new comment with the keyword can trigger a personalised public comment reply plus a DM from the business account. ManyChat frames this as its core Instagram automation. — [ManyChat: Get started with Instagram DM automation](https://manychat.com/blog/how-to-get-started-with-instagram-dm-automation)
- These tools run on Meta's official Graph/Messaging API with OAuth account linking. Scraping/unofficial tools break Instagram's terms. — [CreatorFlow: How DM automation works](https://creatorflow.so/de/guides/how-dm-automation-works); [basicthinking ManyChat Test (2025)](https://www.basicthinking.de/blog/2025/06/09/manychat-test-erfahrungen/)
- Meta Private Replies: "The message must be sent within 7 days from when the comment was created" (posts, ad posts, reels). For Instagram Live, replies are possible only during the broadcast. "Only one message can be sent to the Instagram user who commented." The conversation can continue in the 24-hour window only after the user replies. — [Meta for Developers: Private Replies](https://developers.facebook.com/documentation/business-messaging/instagram-messaging/features/private-replies.md)
- Delivery: the private reply goes to the user's main inbox if they follow the account, or to their Requests folder if they don't. — [Meta: Private Replies](https://developers.facebook.com/documentation/business-messaging/instagram-messaging/features/private-replies.md); [Planoly](https://www.planoly.com/blog/do-automated-instagram-dms-work.md)
- Message design data from Inrō (vendor; 798,041 conversations, 753 automations, 90 days):
  - Link in the 2nd message converted at 42%, vs 29% in the 1st message.
  - First message under 120 characters: 39%, vs 22% for over 320 characters.
  - 1 button: 32%, vs 2% for 3 buttons.
  - Median conversion came 65 s after the trigger.
  — [Planoly summarising Inrō](https://www.planoly.com/blog/do-automated-instagram-dms-work.md); [Inrō best practices](https://www.inro.social/guides/instagram-dm-automation-best-practices)
- Vendor case claim: a creator got 118% more leads via comment-to-DM than via landing-page opt-ins (ManyChat marketing). — [Planoly citing ManyChat/Candace Junée](https://www.planoly.com/blog/do-automated-instagram-dms-work.md)
- Vendor framing that comment-to-DM replaces "link in bio": it removes the profile-visit step. This is a vendor opinion, not data. — [Chatfuel blog](https://chatfuel.com/blog/instagram-dm-automation-whatsapp-lead-qualification)
- Lead-magnet → newsletter is a recognised two-step pattern in German practice guides: content forms (whitepaper, webinar) generate leads, who then opt in to the newsletter separately. — [windweiss Ratgeber Newsletter-Datenschutz 2026](https://www.windweiss.de/ratgeber/newsletter-datenschutz/)
- German financing creators exist at scale. Ricardo Tunnissen (Baufi Deutschland) built a personal brand of about 100k followers on Instagram/TikTok to drive Baufinanzierung business. The article gives no lead numbers. — [Cash-Online: Ricardo Tunnissen](https://www.cash-online.de/a/ricardo-tunnissen-so-geht-markenaufbau-auf-social-media-670132/)
- ING's partner podcast presents TikTok as a sales booster for Baufinanzierung advisers, because customers research online and trust social recommendations. — [ING Partner Blog, 30.01.2025](https://www.ing.de/partner/blog/sonstiges/30-01-2025-neuer-ing-podcast-tiktok-als-vertriebs-booster/)
- Trust headwind: Verbraucherzentrale Hamburg publicly warns "Hören Sie nicht auf Immobilien-Influencer". It criticises:
  - overpriced properties
  - "all-inclusive" networks (selection, financing, renting, renovation) that don't deliver
  - opaque high commissions
  - risky Bauspar-based full financing
  — [VZHH](https://www.vzhh.de/themen/bauen-immobilien-energie/immobilienfinanzierung/hoeren-sie-nicht-auf-immobilien-influencer)
- Meta's Click-to-Direct ads: the first message after such an ad can have a standard window of up to 7 days instead of 24 h. — [Meta Messenger/IG Messaging policy](https://developers.facebook.com/documentation/business-messaging/messenger-platform/policy.md)

### Inferences
- For a talking-head reel, a workable sequence is:
  1. Spoken CTA plus an on-screen keyword card ("Kommentiere FÖRDERUNG").
  2. A short first DM (under 120 chars), with a disclosure line that this is an automated reply.
  3. One question or button ("Soll ich dir die Checkliste schicken?"). The user's reply opens the 24 h window.
  4. Second message with the link (lead magnet or booking page).
  This follows Inrō's "link in 2nd message, 1 button" finding and Meta's one-message rule.
- The 7-day private-reply limit means automation (or daily manual replies) must be live when a reel is posted. Late commenters on an evergreen reel cannot be DM'd via private reply after 7 days.
- The VZHH warning suggests a renovation + financing firm should avoid "all-in-one investment" framing and stress independence and transparency. That is also a differentiator.
- Good lead-magnet fits for renovation + financing: a "Sanierungs-Checkliste", a "KfW/BAFA-Förder-Überblick" (no binding promises), and a simple Förder-/Budget-Rechner on the company's own site.

### Gaps
- I found no sourced data on the best timing of spoken vs on-screen CTAs (first 3 s vs end) in reels. Advice online is anecdotal.
- I found no documented German Immobilien/Finanzierung/Sanierung accounts with published CTA keyword examples and results.
- I found no reliable data on Instagram broadcast channels or Stories follow-ups as lead drivers for this niche.
- Whether Instagram's algorithm penalises comment-bait ("Kommentiere X") is unverified. A t3n mention says Instagram punishes bot-like engagement, but nothing specific to keyword comments.

## 2. Legal requirements (DSGVO for DM automation and forms, double opt-in, §7 UWG, Meta messaging policies, §34i GewO / PAngV credit advertising, "Werbung" labelling)

### Takeaway
A DM sent in reply to a user's own comment request is a requested reply, so the user's own request is the basis for it. Sending unrequested promotional DMs, or later follow-ups, falls under §7 UWG and needs prior express consent. Newsletters need documented double opt-in. "Freebie for newsletter" is generally allowed if transparent and voluntary. ManyChat (or any tool) needs an AVV/DPA and must be named in the Datenschutzerklärung. Meta requires disclosing that the user is talking to automation, with special attention to German users. For financing content, any ad that names interest rates or cost figures triggers the §17 PAngV mandatory-information catalogue. The firm needs a §34i GewO licence and the matching imprint details. The pre-contract information duties are in Art. 247 §13/13b EGBGB, not in the ImmVermV.

### Cited Findings
**Meta platform rules**
- Standard messaging window: "For most user actions, it lasts 24 hours." "Messages sent within the standard messaging window may contain promotional content." — [Meta Messenger Platform & IG Messaging API policy](https://developers.facebook.com/documentation/business-messaging/messenger-platform/policy.md)
- Human Agent tag: lets a human (not automation) reply up to 7 days after a user's message, only for support cases the 24 h window can't resolve. Misuse can restrict messaging. — [Meta policy](https://developers.facebook.com/documentation/business-messaging/messenger-platform/policy.md); [Meta search summary of IG Messaging docs](https://developers.facebook.com/docs/instagram-messaging/overview)
- Bot disclosure: "automated chat experiences must disclose that a person is interacting with an automated service". Where required by law, this applies at the start of a thread, after a significant lapse, and on human→bot handover. Meta recommends it as best practice elsewhere and flags California and Germany for extra attention. — [Meta policy](https://developers.facebook.com/documentation/business-messaging/messenger-platform/policy.md)
- One-Time Notifications and Sponsored Messages are not available for the IG Messaging API. — [Meta IG Messaging overview](https://developers.facebook.com/documentation/business-messaging/instagram-messaging/overview)
- Private replies require the `instagram_manage_comments` and `pages_messaging` permissions, the Human Agent feature and Advanced Access. Tools like ManyChat handle this. — [Meta: Private Replies](https://developers.facebook.com/documentation/business-messaging/instagram-messaging/features/private-replies.md)

**DSGVO / tool contracts**
- ManyChat DPA (24 Apr 2025): ManyChat is a processor for end-user chat content and an independent controller for customer account data. The customer must inform subscribers that ManyChat is used as a processor. — [ManyChat DPA](https://manychat.com/legal/dpa)
- ManyChat says it is certified under the EU-US Data Privacy Framework. This is a vendor claim, not verified against the DPF list. — [ManyChat privacy milestones](https://manychat.com/blog/manychats-privacy-and-security-milestones/)
- eRecht24 provides a Datenschutzerklärung module for ManyChat. Per its summary, ManyChat must be named in the privacy policy, and a missing AVV can lead to fines. — [eRecht24: Datenschutzerklärung für Manychat](https://www.e-recht24.de/dsg/12697-manychat.html)
- Competitor meetergo argues that ManyChat, as a US company, is subject to the CLOUD Act. This is a risk view from a competitor. — [meetergo vendor scan](https://scan.meetergo.com/en/vendors/manychat)

**Newsletter, lead magnets, double opt-in, coupling**
- eRecht24: "Leistung gegen Daten" (e-book/whitepaper/Gewinnspiel for email + newsletter consent) is common and allowed if consent is voluntary. "Ein generelles Kopplungsverbot laut DSGVO für Newsletter gibt es … nicht."
  - It cites OLG Frankfurt, 27.06.2019, 6 U 6/19 (data for a service is allowed; the provider lost over missing double opt-in).
  - Consent must name who receives it and the purpose ("Partnerunternehmen" is too vague) and must be provable, e.g. via DOI logs.
  - Text in the Datenschutzerklärung alone is not enough.
  — [eRecht24: Kopplungsverbot DSGVO](https://www.e-recht24.de/datenschutz/11551-kopplungsverbot-dsgvo-newsletter-gewinnspiele.html)
- Double opt-in is not named in the DSGVO, but is de facto required under UWG/DSGVO to prove consent. Brevo and Shopify say it is not explicitly mandated by statute. eRecht24 calls DOI "zwingend". — [Brevo](https://www.brevo.com/de/blog/double-opt-in-newsletter/); [Shopify](https://www.shopify.com/de/blog/opt-in-dsgvo); [eRecht24 Newsletter](https://e-recht24.de/artikel/ecommerce/6534-newsletter-rechtssicher-erstellen-und-versenden.html)
- If phone numbers are collected for calls, eRecht24 recommends separately confirming the number (e.g. via SMS/WhatsApp). — [eRecht24 Kopplungsverbot](https://www.e-recht24.de/datenschutz/11551-kopplungsverbot-dsgvo-newsletter-gewinnspiele.html)

**§7 UWG for DMs**
- Promotional DMs on social networks are treated like email advertising: they are allowed only with the recipient's prior express consent, and the advertiser bears the burden of proof. Being "connected" or following is not consent (AG Düsseldorf 20.11.2025, 23 C 120/25, as cited by the blog and not independently verified). "Elektronische Post" is read broadly (EuGH C-102/20, BGH I ZR 25/19 "Inbox-Werbung"). Competitors can sue under the UWG. — [Kanzlei Plutte: Werbenachrichten via Social Media](https://www.ra-plutte.de/zulaessigkeit-von-werbenachrichten-via-social-media/)

**"Werbung" labelling**
- BGH (Influencer II, I ZR 125/20, 2021): people who sell goods, offer services or market their image on Instagram run a business. Posts promoting third parties must be labelled when there is any consideration. Tap tags alone don't make a post advertising. — [IHK Chemnitz](https://www.ihk.de/chemnitz/recht-und-steuern/rechtsinformationen/wettbewerbsrecht/influencer-iii-bgh-konkretisiert-5435244); [WBS](https://www.wbs.legal/wettbewerbsrecht/bgh-zu-influencern-kennzeichnungspflichte-werbung-auch-bei-geschenktem-produkt-59419/); [it-recht-kanzlei](https://www.it-recht-kanzlei.de/bgh-werbung-influencer-kennzeichnung-hummels.html)
- I found no source that directly says a company posting about its own services on its own clearly commercial account must add "Werbung". The case law is mainly about third-party promotion.

**Financing: §34i GewO, imprint, information duties**
- §34i GewO: a licence is needed for commercially arranging Immobiliar-Verbraucherdarlehen (§491 Abs. 3 BGB), or comparable paid financing aids, and for advising on them. — [gesetze-im-internet §34i GewO](https://www.gesetze-im-internet.de/gewo/__34i.html); [IHK Köln](https://www.ihk.de/koeln/hauptnavigation/recht-steuern/erl-und-reg-pflicht-fuer-immobiliardarlehensverm-5234672); [Berlin service page](https://service.berlin.de/dienstleistung/327968/pdf/)
- Imprint for §34c/d/f/h/i businesses now follows §5 DDG (since 14.05.2024, replacing the TMG). It includes the permit/register details. Fee-based advisers under §34i Abs. 5 should state "Honorar-Immobiliardarlehensberater". — [IHK Impressum-Merkblatt §34c/d/f/h/i](https://www.ihk.de/blueprint/servlet/resource/blob/4217916/96c4f692f8591e288d3179598dbe51b9/internet-impressum-34-c-d-f-h-i-gewo-data.pdf); [IHK München Merkblatt](https://www.ihk-muenchen.de/ihk/documents/Gewerbeerlaubnisse-Internet/Immobiliardarlehensvermittler/merkblatt_impressum_34cdfhi.pdf)
- Whether the service is brokerage or fee-based advice must be decided before each transaction and told to the customer. — [IHK search summary (IHK Hannover/Frankfurt pages)](https://www.frankfurt-main.ihk.de/standortpolitik/finanzplatz-frankfurt/finanzdienstleister-am-finanzplatz-frankfurt/brancheninformationen/wohnimmobilienkreditvermittler2/grundlagen-zum-berufszugang-und-zur-berufsausuebung-5248156)
- Pre-contract information duties for Immobiliar loan intermediaries are in Art. 247 §13 and §13b EGBGB. They cover:
  - identity and address
  - register entry
  - whether the intermediary is tied to specific lenders
  - whether it offers advice
  - how the fee is calculated
  - complaint procedures
  - third-party commissions
  If brokering starts before the brokerage contract, this information must be given in good time beforehand. §655b BGB requires the brokerage contract in text form. (ImmVermV §13 is the ban on accepting money, not an information duty.) — [Art. 247 §13b EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_247__13b.html); [§655b BGB](https://www.gesetze-im-internet.de/bgb/__655b.html); [ImmVermV](https://www.gesetze-im-internet.de/immvermv/BJNR104610016.html)

**Credit advertising: §17 PAngV**
- Abs. 1 applies to all consumer-credit marketing: it must be "redlich", clear ("eindeutig") and not misleading. — [§17 PAngV](https://www.gesetze-im-internet.de/pangv_2022/__17.html); [omsels.info commentary](https://www.omsels.info/die-verbote-oder-was-darf-ich-nicht/%C2%A7%C2%A7-5a-5b-uwg-informationspflichten/%C2%A7-5a-abs-1-uwg-wesentliche-informationspflichten/preisangabenverordnung-pangv/werbung-fuer-verbraucherdarlehen)
- Trigger: advertising to consumers "mit Zinssätzen oder sonstigen Zahlen, die die Kosten betreffen". Pure image advertising without figures is not covered. The effective annual rate counts as an interest rate. — [omsels.info](https://www.omsels.info/die-verbote-oder-was-darf-ich-nicht/%C2%A7%C2%A7-5a-5b-uwg-informationspflichten/%C2%A7-5a-abs-1-uwg-wesentliche-informationspflichten/preisangabenverordnung-pangv/werbung-fuer-verbraucherdarlehen)
- Once triggered (Abs. 2–4), the ad must give, "klar, eindeutig und auffallend":
  - lender/intermediary identity and address
  - net loan amount
  - Sollzins (fixed/variable)
  - effective annual rate, at least as prominent as any other rate
  - if rates or a term are given, also the total amount, term, and number and size of instalments
  - a representative example (two-thirds rule)
  - tie-ins such as required insurance
  On mobile, hover solutions don't count. The details must appear where the financing is first advertised. — [IT-Recht Kanzlei: Werbung mit Finanzierungen (updated 2026)](https://www.it-recht-kanzlei.de/werbung-kreditvertraege-finanzierungen.html)
- Immobiliar-specific items in Abs. 3: Nr. 5 requires a notice that the loan is secured by a Grundpfandrecht/Reallast. Nr. 6 requires an exchange-rate warning for foreign-currency loans. — [omsels.info](https://www.omsels.info/die-verbote-oder-was-darf-ich-nicht/%C2%A7%C2%A7-5a-5b-uwg-informationspflichten/%C2%A7-5a-abs-1-uwg-wesentliche-informationspflichten/preisangabenverordnung-pangv/werbung-fuer-verbraucherdarlehen)
- CONFLICT / caution on §17 Abs. 7: it says Abs. 2–6 do not apply to Immobiliar-Verbraucherdarlehen "nach §491 Abs. 2 Satz 2 Nr. 5 BGB". One search summary read this as "mortgage loans are largely exempt". But Abs. 3 Nr. 5 (the Grundpfandrecht notice) only makes sense if ordinary mortgage loans are covered. Abs. 7 therefore most likely exempts only a narrow sub-category of loans. — [§17 PAngV text via search](https://www.gesetze-im-internet.de/pangv_2022/__17.html); [omsels.info](https://www.omsels.info/die-verbote-oder-was-darf-ich-nicht/%C2%A7%C2%A7-5a-5b-uwg-informationspflichten/%C2%A7-5a-abs-1-uwg-wesentliche-informationspflichten/preisangabenverordnung-pangv/werbung-fuer-verbraucherdarlehen)

### Inferences
- Safe reel practice for financing content: talk about processes, Förderung (subsidies) and checklists without concrete rates or monthly instalments ("ab 3,2 %", "nur 900 €/Monat"). Concrete figures in the video or caption likely trigger the full §17 PAngV catalogue, which is hard to show legibly in a reel.
- DM flow compliance checklist:
  - First message discloses automation ("Automatische Antwort von [Firma]").
  - Link to the Datenschutzerklärung, which names ManyChat/Meta.
  - AVV/DPA signed with the tool.
  - Email capture separated from newsletter consent (separate checkbox or button), with DOI.
  - No promotional follow-ups outside the 24 h window or without consent.
  - Log consent with a timestamp in the CRM.
- Before any concrete financing talk, give the Art. 247 §13b EGBGB information in text form. In practice, send an "Erstinformation" PDF in the DM or by email before the first consultation.
- Imprint: the Instagram bio should link to an imprint ("Impressum" reachable within two clicks is the common standard) that includes the §34i licence and register details.

### Gaps
- §17 Abs. 7 PAngV / §491 Abs. 2 S. 2 Nr. 5 BGB: I could not load the statute text (503 error), so the exact scope of the exemption is unverified. A lawyer or the IHK should confirm this before any ad with rates.
- I found no German court decision specifically on comment-triggered automated Instagram DMs (whether the comment counts as consent or a request under §7 UWG / Art. 6 DSGVO).
- I found no authoritative source on whether a company's own-service posts on its own account must be labelled "Werbung". The trend in case law suggests that clear commercial intent from context is enough, but this is not confirmed.
- No WBS or Händlerbund pages were read directly. Coverage relied on eRecht24, IT-Recht Kanzlei, Plutte, IHK and omsels.
- I did not check whether §34c GewO (renovation is not covered) or the Handwerksordnung adds anything for renovation advertising.

## 3. Qualifying leads (short DM question flows, GDPR-friendly booking tools in Germany, CRM logging)

### Takeaway
Keep the DM flow to 1–3 tap questions, for example:
- project type (Sanierung / Kauf+Sanierung / Anschlussfinanzierung)
- timeline
- rough budget or Eigenkapital (equity)
Then send a booking link. German-hosted schedulers (Zeeg, meetergo) are easier to defend under the DSGVO than Calendly, which processes EEA data in the US. Whatever the tool, sign an AVV, list it in the Datenschutzerklärung, and log the consent source in the CRM.

### Cited Findings
- Inrō data favours short messages and a single button: 1 button converts at 32% vs 2% with 3 buttons, and first messages under 120 characters convert at 39%. This suggests sequential single questions rather than multi-choice menus. — [Planoly/Inrō](https://www.planoly.com/blog/do-automated-instagram-dms-work.md)
- Zeeg (German vendor) says it hosts scheduling data in Germany on all plans with an AVV, and starts at about €10 per user per month. — [Zeeg: DSGVO-konforme Calendly-Alternative](https://zeeg.me/de/blog/content/dsgvo-konforme-calendly-alternative-aus-deutschland)
- meetergo (vendor) says it stores data on Frankfurt servers and has a free single-user plan. — [meetergo: Calendly-Alternativen](https://meetergo.com/blog/calendly-alternativen)
- Zeeg (a competitor) says Calendly processes EEA users' data in the US per its privacy policy. Verify this against Calendly's own policy. — [Zeeg: Calendly DSGVO](https://zeeg.me/content/calendly-dsgvo)
- Consent must be provable. DOI logging is the standard way to prove it. — [eRecht24](https://www.e-recht24.de/datenschutz/11551-kopplungsverbot-dsgvo-newsletter-gewinnspiele.html)
- Under the ManyChat DPA, the customer must inform subscribers about ManyChat's processing. — [ManyChat DPA](https://manychat.com/legal/dpa)

### Inferences
- Suggested flow:
  1. Comment keyword.
  2. DM 1 (automation disclosed): "Klar! Geht's um Sanierung, Finanzierung oder beides?" with buttons.
  3. DM 2: timeline (under 3 months / 3–12 months / later).
  4. DM 3: lead-magnet link plus booking link (Zeeg/meetergo) with the privacy policy linked.
  5. Optional: ask for email for the PDF, with a separate newsletter opt-in.
  6. Push the lead to the CRM via the tool's integration, tagged with reel ID, keyword, answers and consent timestamp.
- Cal.com: I found no source in this research. It is open source and can be self-hosted in the EU, but that is from background knowledge, not verified here.
- The financing side should make sure the Art. 247 §13b EGBGB information goes out before the booked consultation, e.g. auto-attached to the booking confirmation.

### Gaps
- I found no German-specific sources on CRM choice (HubSpot EU hosting, Pipedrive, German CRMs) for this use case.
- I found no data on the best number of qualifying questions before drop-off in DM flows.

## 4. Benchmarks (DM-to-call conversion, comment-keyword uplift, typical costs)

### Takeaway
No independent benchmarks exist. All figures come from vendors and define "conversion" differently. Indicative vendor numbers: about 90%+ delivery, about 80–90% open, link CTR about 12–30%, and "conversion" of 5–8% for warm audiences and under 0.5% for cold ones. I found no source for DM-to-booked-call rates in German financing or renovation. The only financing data point found is a portal ad quote of at most about 10% lead-to-deal success for Baufinanzierung leads.

### Cited Findings
- ManyChat claims automated DM conversion of 12–20%, which it calls the highest of the channels it compared (vendor). — [ManyChat: conversion rates by channel](https://manychat.com/blog/conversion-rates-by-marketing-channel/)
- Inrō (vendor, 2024–25 customer data): about 90% open rate, 60% reply rate, 28% link CTR. Conversion is 5–8% for warm audiences and under 0.5% for cold. — [Inrō via search](https://www.inro.social/blog/what-is-instagram-comment-automation); [Inrō ROI calculator](https://www.inro.social/tools/instagram-dm-roi-calculator)
- Creator Lane: 57,052 delivery attempts, 92.25% delivered, rising to 97.54% in the latest 30 days. 99.23% of attempts came from comment triggers. CTR was not published. — [Planoly summary](https://www.planoly.com/blog/do-automated-instagram-dms-work.md)
- Sources say there is no standard benchmark and advise comparing against your own link-in-bio baseline. — [InstantDM: measuring effectiveness](https://instantdm.com/blog/measure-instagram-dm-automation-effectiveness)
- Sprout Social Index 2025: 73% of consumers expect a brand response within 24 h, and 73% would switch to a competitor if a brand doesn't respond. — [Sprout Social](https://sproutsocial.com/insights/social-media-customer-service/)
- ImmoScout24 adviser testimonials (portal marketing): Baufinanzierung lead success of "max. 10%", and 10–15 leads per month for one adviser. — [ImmoScout24 Kundenmeinungen](https://www.immobilienscout24.de/baufinanzierung/lp/kundenmeinungen.html)
- Tool cost: Zeeg from about €10 per user per month, meetergo has a free single-user tier (vendor). — [Zeeg](https://zeeg.me/de/blog/content/dsgvo-konforme-calendly-alternative-aus-deutschland); [meetergo](https://meetergo.com/blog/calendly-alternativen)

### Inferences
- Rough planning model (illustrative, from vendor ranges only): 100 keyword comments → about 92 delivered → about 25–40 link clicks → a few bookings for a warm local audience. Track your own numbers from the first 2–3 reels.
- A Berlin firm can compare cost per booked consultation against portal leads (e.g. ImmoScout24 Baufi leads) as its internal benchmark.

### Gaps
- I found no independent or German data on DM-to-call conversion, or on comment-keyword reach uplift vs plain CTAs.
- ManyChat's current EUR pricing was not verified in this research.
- I found no cost-per-lead figures for Instagram leads in German real estate, renovation or financing.
