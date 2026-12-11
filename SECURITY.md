# DOP website: security rules

The site is https://dop-agency.com (German) and https://dop-agency.com/en/ (English).
Source files are in `docs/`. `tools/build_worker.py` builds them into one Cloudflare Worker, `dop-site`.

**Every change has to keep these rules.** The build runs `tools/security_check.mjs`. If any rule in sections 1–3 is broken, the build stops and nothing can be deployed. Section 4 is not in the repository, so the build cannot check it. Check it by hand, with the commands in section 6, after any change in the Cloudflare or Supabase dashboard.

Reporting a security problem: contact@dop-agency.com (see `/.well-known/security.txt`).

---

## 1. Pages (HTML)

| Rule | Why |
|---|---|
| **No inline JavaScript.** No `<script>…</script>` without `src`, no `onclick=` or other `on…=` attributes, no `javascript:` links. All code goes in `app.js`. | The CSP allows only scripts from our own server. This is what blocks XSS. |
| **No inline `style="…"` attributes.** CSS goes in `style.css`. The build inlines it and allows it by its SHA-256 hash. | A hash only covers whole `<style>` blocks, not attributes. |
| **Everything loads from our own server.** Fonts, images, icons and scripts come from `docs/`. No Google Fonts, no CDNs, no YouTube/Maps embeds, no `<iframe>`. | Privacy: no data goes to third parties, so no cookie banner is needed (§ 25 TDDDG). Security: a hacked CDN cannot reach us. |
| **External links** use `target="_blank" rel="noopener"`, and always `https://`. | Stops the opened page from controlling ours (reverse tabnabbing). |
| **The contact form keeps its honeypot field** (`name="website"`, `tabindex="-1"`, class `.hp`). | Catches simple spam bots. |
| **No secrets in any file.** The only key allowed in the page is the Supabase *publishable* key. Never put a `service_role`/`sb_secret_` key, a Cloudflare token (`cfat_…`) or a Supabase token (`sbp_…`) in the code. | The repository and the page are public. |

## 2. JavaScript (`docs/app.js`)

- **Never use:** `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `new Function`, or `setTimeout`/`setInterval` with a string. Use `textContent` and `createElement`. The CSP enforces Trusted Types (`require-trusted-types-for 'script'; trusted-types 'none'`), so these would also fail in the browser.
- **No storage on the visitor's device:** no cookies, no `localStorage`/`sessionStorage`/IndexedDB. If you ever need storage, it needs a consent banner (§ 25 TDDDG) and new text in the Datenschutz page first.
- **Only one outside address:** `https://jlonnylkrwrhpqihcxuu.supabase.co`, for the contact form. A new service needs three changes first:
  1. its host in `ALLOWED_CONNECT` (security_check.mjs) and in the CSP `connect-src` (build_worker.py),
  2. a section in the Datenschutz page,
  3. a data processing agreement (AVV/DPA) with the provider.

## 3. Response headers (set by the Worker in `tools/build_worker.py`)

| Header | Value |
|---|---|
| Content-Security-Policy | `default-src 'none'; script-src 'self'; style-src 'self' <hashes>; img-src 'self' data:; font-src 'self'; connect-src 'self' <supabase>; base-uri 'none'; form-action 'self' mailto:; frame-ancestors 'none'; object-src 'none'; worker-src 'none'; require-trusted-types-for 'script'; trusted-types 'none'; upgrade-insecure-requests` |
| Strict-Transport-Security | `max-age=63072000; includeSubDomains; preload` |
| X-Frame-Options | `DENY` |
| X-Content-Type-Options | `nosniff` |
| Referrer-Policy | `strict-origin-when-cross-origin` |
| Cross-Origin-Opener-Policy / -Embedder-Policy / -Resource-Policy | `same-origin` / `require-corp` / `same-origin` |
| Origin-Agent-Cluster | `?1` |
| Permissions-Policy | every powerful feature off (camera, microphone, geolocation, payment, USB, …); fullscreen only for our own page |

Worker behaviour:
- Only GET and HEAD are allowed; anything else gets 405.
- Malformed URLs get 400. Unknown files get 404. These error responses still carry the security headers.
- `www.` redirects with 301 to the domain without `www`.
- `mta-sts.dop-agency.com` serves only the MTA-STS policy.
- **Renew `security.txt` before it expires.** Its `Expires:` date is set in build_worker.py. The check fails 30 days before that date.

## 4. Settings outside the repository (check by hand)

**Cloudflare (zone dop-agency.com):**
- **TLS:** SSL mode `strict`, minimum TLS 1.2, TLS 1.3 on, always HTTPS.
- **DNSSEC:** on.
- **CAA:** only letsencrypt.org, pki.goog, digicert.com, ssl.com and sectigo.com may issue certificates.
- **Must stay off:** email obfuscation, Rocket Loader, Zaraz, Web Analytics injection, Bot Fight Mode JS. They inject scripts, which the CSP would block, and they could set cookies.
- **Email:**
  - Email Routing forwards `contact@` and catch-all to the owner's Gmail.
  - SPF is `include:_spf.mx.cloudflare.net include:_spf.google.com ~all`.
  - DKIM is Cloudflare's.
  - DMARC is `p=none`. It stays at `none` while replies go out via Gmail "Send mail as", because those mails are not aligned. Change it only after moving to Google Workspace or another real mailbox for the domain.
  - MTA-STS is `enforce` (served by the Worker), with TLS-RPT reports to contact@.

**Supabase (project "Dop"):**
- **Table `contact_messages`:**
  - RLS on.
  - `anon` may only INSERT the columns name, email, topics, message, source. Policy check: `status = 'neu'`.
  - No SELECT, UPDATE or DELETE for anon or authenticated users.
  - Column limits are CHECK constraints: name ≤ 120, email ≤ 200, message ≤ 4000, topics ≤ 6.
- **Rate limit:** trigger `private.contact_rate_limit`, max 3 requests per email per hour and 20 in total per 10 minutes.
- **Retention:** pg_cron job `delete-old-contact-messages` deletes rows older than 12 months. The Datenschutz page promises this.
- **Auth:** sign-ups disabled, because we don't use logins. Only the `public` schema is exposed over REST. SSL enforced for direct database connections.
- **Open point:** database network restrictions are still open to all IPs. Close them once it's clear how n8n connects.

**Accounts:**
- Two-factor login on Cloudflare, Supabase, GitHub and Google.
- API tokens get only the rights they need.
- A token that was ever pasted into a chat or a file must be rolled.

## 5. Legal (Germany)

- **Impressum (§ 5 DDG):** keep owner, address and email current. Do not link the EU OS platform; it was shut down on 20 July 2025.
- **Datenschutz:** must describe every service that receives data (now: Cloudflare, Supabase, Google Gmail). **New service, analytics, embed or cookie → update `datenschutz.html` first.**
- **Cookie banner:** none needed while there are no cookies or device storage (§ 25 TDDDG). It becomes mandatory the moment any non-essential tracking is added.

## 6. Checklist for every change

1. Edit in `docs/` (and `tools/i18n_en.py` for the English text).
2. Build:
   ```
   python3 tools/build_worker.py docs <work dir>
   ```
   It must print `security check passed`.
3. Test both languages on phone, tablet and desktop. The QA scripts used so far check layout, the form and console errors.
4. Deploy `worker.mjs` (PUT to `/accounts/{id}/workers/scripts/dop-site`).
5. Changed Cloudflare or Supabase settings? Compare them with section 4:
   ```
   curl -s -H "Authorization: Bearer $TOKEN" https://api.cloudflare.com/client/v4/zones/<zone>/settings
   ```
   For Supabase: `/v1/projects/<ref>/config/auth` and `pg_policies`.
6. Once a year: renew the `security.txt` Expires date, re-read the Datenschutz page, and check that the Cloudflare/Supabase/Google DPAs and transfer mechanisms are still valid.
