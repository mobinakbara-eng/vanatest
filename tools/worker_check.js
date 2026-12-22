// Website check + cookie-free counting (SECURITY.md 3). Pasted into the Worker by build_worker.py.
//
// count(): one anonymous data point per page view in Cloudflare Analytics Engine (binding AE).
//   Nothing is stored in or read from the visitor's browser, and no IP address or browser string is written:
//   only event, page path, language, the host name of the referring site and "mobile"/"desktop".
const BOT = /bot|crawl|spider|slurp|preview|monitor|curl|wget|python|java\/|go-http|headless|lighthouse|scan|fetch|facebookexternalhit|whatsapp|telegram|gptbot|claude|perplexity|^$/i;
function count(req, env, event, path) {
  try {
    if (!env || !env.AE) return;
    const ua = req.headers.get('user-agent') || '';
    if (BOT.test(ua) || /prefetch|prerender/i.test(req.headers.get('sec-purpose') || req.headers.get('purpose') || '')) return;
    let ref = ''; try { ref = new URL(req.headers.get('referer') || '').hostname.slice(0, 80); } catch { /* no referrer */ }
    if (ref.endsWith('dop-agency.com')) ref = 'intern';
    env.AE.writeDataPoint({ indexes: [event], blobs: [event, path.slice(0, 120), path.startsWith('/en/') ? 'en' : 'de', ref, /mobi|android|iphone/i.test(ua) ? 'mobile' : 'desktop'], doubles: [1] });
  } catch (e) { console.error('count failed', String(e)); }
}

// /api/check: reads the public home page of ONE site that the visitor typed in and returns simple facts about it.
// Abuse limits: same-origin POST, rate limit per visitor (binding CHECK_RL; without it the check is off),
// only http(s) on the default port to a real public host name, every redirect checked again, 8 s, 400 KB, HTML only.
// Nothing of the address or the result is stored, and the page text itself is never returned.
// second brake next to CHECK_RL (which counts loosely): exact count per minute in the memory of this Worker instance, never stored
const recent = new Map();
function tooMany(key, max) {
  const now = Date.now(); if (recent.size > 2000) recent.clear();
  const l = (recent.get(key) || []).filter(t => now - t < 60000); l.push(now); recent.set(key, l.slice(-100));
  return l.length > max;
}
const HOST_RE = /^(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,24}|xn--[a-z0-9-]{2,59})$/;
const HOST_NO = /(^|\.)(localhost|local|internal|intranet|lan|home|corp|arpa|onion|test|example|invalid|workers\.dev|dop-agency\.com)$|(^|\.)(nip|sslip|xip)\.io$|^(metadata|instance-data)\./;
const CHECK_UA = 'Mozilla/5.0 (compatible; DOP-Website-Check/1.0; +https://dop-agency.com/website-check/)';
function safeUrl(s, base) {
  let u; try { u = new URL(s, base); } catch { return null; }
  if (u.protocol !== 'https:' && u.protocol !== 'http:') return null;
  const h = u.hostname.toLowerCase().replace(/\.$/, '');
  if (u.port || u.username || u.password || !HOST_RE.test(h) || HOST_NO.test(h)) return null;
  u.hash = ''; return u;
}
async function load(u) {                       // follows at most 4 redirects by hand, so that each target is checked
  const signal = AbortSignal.timeout(8000), t0 = Date.now();
  for (let i = 0; i < 5; i++) {
    const r = await fetch(u.href, { redirect: 'manual', signal, headers: { 'user-agent': CHECK_UA, accept: 'text/html,application/xhtml+xml', 'accept-language': 'de,en;q=0.8' } });
    if (r.status >= 300 && r.status < 400 && r.headers.get('location')) {
      if (r.body) await r.body.cancel();
      u = safeUrl(r.headers.get('location'), u.href); if (!u) return { err: 'redirect' };
      continue;
    }
    const ttfb = Date.now() - t0, type = r.headers.get('content-type') || '';
    if (r.status >= 400 || !/html/i.test(type)) { if (r.body) await r.body.cancel(); return { err: r.status >= 520 && r.status < 540 ? 'down' : r.status >= 400 ? 'status' : 'type', status: r.status }; }
    const parts = []; let size = 0, cut = false; const rd = r.body.getReader();
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); size += value.length; if (size > 400000) { cut = true; await rd.cancel(); break; } }
    const all = new Uint8Array(size); let o = 0; for (const p of parts) { all.set(p, o); o += p.length; }
    return { u, ttfb, size, cut, html: new TextDecoder().decode(all) };
  }
  return { err: 'redirect' };
}
function facts(html, u) {
  const has = re => re.test(html), n = re => (html.match(re) || []).length;
  const tx = html.replace(/<(script|style|noscript|svg)\b[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ');
  const imgs = html.match(/<img\b[^>]*>/gi) || [], own = u.hostname.replace(/^www\./, '');
  const hosts = new Set(); for (const m of html.matchAll(/<script\b[^>]*\bsrc=["']?(?:https?:)?\/\/([^"'\/\s>]+)/gi)) if (!m[1].toLowerCase().endsWith(own)) hosts.add(m[1].toLowerCase());
  const title = ((html.match(/<title[^>]*>([^<]*)/i) || [])[1] || '').trim().length;
  return {
    https: u.protocol === 'https:', textLen: tx.length,
    viewport: has(/<meta\b[^>]*name=["']?viewport/i), title, desc: has(/<meta\b[^>]*name=["']?description["']?[^>]*content=["'][^"']{20,}/i) || has(/<meta\b[^>]*content=["'][^"']{20,}["'][^>]*name=["']?description/i),
    h1: n(/<h1\b/gi), schema: has(/application\/ld\+json|itemtype=["']https?:\/\/schema\.org/i),
    tel: has(/href=["']?tel:/i), mail: has(/href=["']?mailto:/i), form: has(/<form\b/i) && has(/<textarea\b|type=["']?email/i),
    contactPage: has(/href=["'][^"']*(kontakt|contact|anfrage|enquir|inquir)/i),
    booking: has(/calendly\.com|cal\.com\/|tidycal|doctolib|treatwell|simplybook|shore\.com|timify|opentable|thefork|resmio|quandoo|acuityscheduling|\/\/book(ing)?s?\.[a-z]|termin-?(buchen|buchung|vereinbaren)|online-?termin|book-?(now|online)/i),
    chat: has(/tawk\.to|intercom|crisp\.chat|tidio|userlike|livechatinc|zendesk|usercentrics-chat|botpress|voiceflow|landbot/i), whatsapp: has(/wa\.me\/|api\.whatsapp\.com|whatsapp:\/\//i),
    gfonts: has(/fonts\.(googleapis|gstatic)\.com/i), extScripts: hosts.size,
    imgs: imgs.length, noAlt: imgs.filter(i => !/\salt(?=[\s=>\/])/i.test(i)).length,
    imprint: has(/impressum|imprint/i), privacy: has(/datenschutz|privacy/i),
  };
}
async function check(req, env, url) {
  const j = (o, status) => new Response(JSON.stringify(o), { status, headers: { ...SEC, 'content-type': 'application/json', 'cache-control': 'no-store' } });
  if (req.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { ...SEC, allow: 'POST' } });
  if (req.headers.get('origin') !== url.origin) return j({ ok: false }, 403);
  if (!(req.headers.get('content-type') || '').startsWith('application/json')) return j({ ok: false }, 415);
  const raw = await req.text(); if (raw.length > 1000) return j({ ok: false }, 413);
  let d; try { d = JSON.parse(raw); } catch { return j({ ok: false }, 400); }
  if (!d || typeof d.url !== 'string') return j({ ok: false, err: 'url' }, 400);
  if (typeof d.website === 'string' && d.website.trim()) return j({ ok: false, err: 'url' }, 400);   // honeypot
  let s = d.url.trim(); const typed = /^[a-z][a-z0-9+.-]*:/i.test(s); if (!typed) s = 'https://' + s;
  const u = safeUrl(s); if (!u) return j({ ok: false, err: 'url' }, 400);
  if (!env || !env.CHECK_RL) return j({ ok: false, err: 'off' }, 503);
  const ip = req.headers.get('cf-connecting-ip') || 'x', who = ip.includes(':') ? ip.split(':').slice(0, 4).join(':') : ip;   // IPv6: one network = one visitor
  if (tooMany(who, 6) || tooMany('host:' + u.hostname.replace(/^www\./, ''), 8) || tooMany('all', 60) || !(await env.CHECK_RL.limit({ key: who })).success || !(await env.CHECK_RL.limit({ key: 'host:' + u.hostname })).success) return j({ ok: false, err: 'busy' }, 429);
  u.protocol = 'https:'; u.pathname = '/'; u.search = '';          // always the home page
  let p, plain = false;
  try { p = await load(u); } catch (e) { p = { err: /timeout|abort/i.test(String(e && e.name)) ? 'slow' : 'down' }; }
  if (p.err === 'down') { const h = new URL(u); h.protocol = 'http:'; try { p = await load(h); plain = !p.err; } catch { /* stays down */ } }
  if (p.err) return j({ ok: false, err: p.err, status: p.status }, 200);
  count(req, env, 'website_check', d.lang === 'en' ? '/en/website-check/' : '/website-check/');
  return j({ ok: true, host: p.u.hostname, ttfb: p.ttfb, kb: Math.round(p.size / 1024), cut: p.cut, plain, ...facts(p.html, p.u) }, 200);
}
