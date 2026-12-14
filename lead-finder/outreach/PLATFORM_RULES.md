# Platform rules for DOP replies (read 2026-12-14)

Sources: Kleinanzeigen Nutzungsbedingungen and Grundsätze (themen.kleinanzeigen.de/nutzungsbedingungen/, /policy/),
Freelancer.com User Agreement and Code of Conduct (freelancer.com/about/terms, /info/codeofconduct.php).

## What the platforms say
- Both: automated access (bots, scrapers, scripts) needs the platform's written consent. Freelancer names the API as part
  of the site. Kleinanzeigen bans spam, chain letters, pure advertising and disposable e-mail addresses.
- Kleinanzeigen: a business must use a COMMERCIAL (gewerblich) account with a legal provider marking (Impressum).
  A private account used for business is forbidden. Commercial accounts get 30 days notice before a block (exceptions apply).
- Freelancer: no contact details, e-mail or website addresses in bids. No talks or payment outside the site. Only bid on
  projects you can and will complete. No underbidding to avoid fees. No spam. One account per person, no shared logins.

## Our rules (bot and Planer D)
1. Answer only real requests that fit our work (websites, shops, automation, AI chatbots, digitalisation). Never offers or job seekers.
2. Every reply is written for that one request: their need first, one real proof, one concrete step, one question.
   No identical texts, no advertising tone.
3. No links, website addresses, e-mail addresses or phone numbers in Kleinanzeigen messages or Freelancer bids.
   The n8n bot checks this and skips any text that breaks it (status 'skipped').
4. One message per ad or project. No follow-ups to people who did not answer.
5. Kleinanzeigen: at most 15 messages a day at random times, 09:00–20:30, at least 30 minutes apart. Stop for the day on a
   captcha or the login page and mail the owner. Never solve or bypass a captcha.
6. Freelancer: no browser bot (the terms forbid automated access without consent). Bids are sent by the owner from the
   digest, or later through the official API once the account is verified.
7. Prices only inside the platform. No talk about paying outside the platform.

## n8n Community jobs (community.n8n.io/c/jobs/13, rules in topic 941)
- Only hiring posts are allowed there. A post must give an e-mail address or application form, or invite DMs.
- Applicants should name the role, introduce themselves briefly and include a relevant work sample or link.
- Our flow: n8n workflow "DOP – n8n Community Jobs" reads the public JSON feed daily at 05:51 (no login).
  Posts with an e-mail address get an application from contact@dop-agency.com through "DOP – Daily Run" (weekdays).
  Posts without e-mail go to the owner digest; the owner sends the forum DM himself (new accounts must first read
  the forum for 10–15 minutes before DMs unlock).

## Upwork
- An official Upwork connector for Claude exists (claude.ai connectors). It is the allowed automated route; no browser bot.
  Proposals cost Connects (money), so nothing is spent without the owner's approval.
