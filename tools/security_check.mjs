// Security gate for the DOP site. Runs the built Worker locally and checks every rule in SECURITY.md (repo root).
// usage: node tools/security_check.mjs <path to worker.mjs> <path to app.js source>
// build_worker.py runs it after every build; any failure stops the build (exit code 1).
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const [workerPath, appPath] = process.argv.slice(2);
const w = (await import(pathToFileURL(workerPath).href + '?' + Date.now())).default;
const SITE = 'https://dop-agency.com';
const ALLOWED_CONNECT = [];   // the page talks only to its own origin (form -> /api/contact)
const fails = [];
const fail = (where, msg) => fails.push(`${where}: ${msg}`);
const get = (u, init) => w.fetch(new Request(u, init));

const HEADERS = {
  'strict-transport-security': v => /max-age=(\d+)/.test(v) && +v.match(/max-age=(\d+)/)[1] >= 31536000 && /includeSubDomains/.test(v),
  'x-content-type-options': v => v === 'nosniff',
  'x-frame-options': v => v === 'DENY',
  'referrer-policy': v => v === 'strict-origin-when-cross-origin' || v === 'no-referrer',
  'cross-origin-opener-policy': v => v === 'same-origin',
  'cross-origin-embedder-policy': v => v === 'require-corp',
  'cross-origin-resource-policy': v => v === 'same-origin',
  'permissions-policy': v => ['camera=()', 'microphone=()', 'geolocation=()', 'payment=()', 'usb=()', 'browsing-topics=()'].every(x => v.includes(x)),
};
const checkHeaders = (where, r) => {
  for (const [k, ok] of Object.entries(HEADERS)) { const v = r.headers.get(k); if (!v || !ok(v)) fail(where, `header ${k} missing or weak (${v})`); }
  if (r.headers.get('set-cookie')) fail(where, 'sets a cookie (rule: no cookies, see SECURITY.md)');
  if (r.headers.get('access-control-allow-origin')) fail(where, 'CORS opened');
};

const CSP_MUST = ["default-src 'none'", "script-src 'self'", "base-uri 'none'", "frame-ancestors 'none'", "object-src 'none'",
  "require-trusted-types-for 'script'", "trusted-types 'none'", 'upgrade-insecure-requests'];
const checkCsp = (where, csp, html) => {
  if (!csp) return fail(where, 'no Content-Security-Policy');
  for (const d of CSP_MUST) if (!csp.includes(d)) fail(where, `CSP lacks ${d}`);
  if (/'unsafe-inline'|'unsafe-eval'|'unsafe-hashes'|\*|data:\s*;?\s*script|http:/.test(csp.replace(/img-src[^;]*/, ''))) fail(where, 'CSP has unsafe-*, wildcard or http:');
  const connect = (csp.match(/connect-src ([^;]*)/) || [, ''])[1].split(/\s+/).filter(x => x && x !== "'self'");
  for (const c of connect) if (!ALLOWED_CONNECT.includes(c)) fail(where, `CSP connect-src allows unknown host ${c}`);
  const hashes = (csp.match(/style-src ([^;]*)/) || [, ''])[1].match(/'sha256-[^']+'/g) || [];
  const styles = (html.match(/<style>/g) || []).length;
  if (hashes.length !== styles) fail(where, `${styles} inline <style> blocks but ${hashes.length} CSP hashes`);
};

const checkHtml = (where, html) => {
  if (/<script(?![^>]*\b(?:src=|type="application\/ld\+json"))[^>]*>/i.test(html)) fail(where, 'inline <script>');
  for (const m of html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {   // structured data: must be pure JSON
    try { JSON.parse(m[1]); } catch { fail(where, 'JSON-LD block is not valid JSON'); }
  }
  if (/\son[a-z]+\s*=\s*["']/i.test(html)) fail(where, 'inline event handler (onclick=...)');
  if (/\sstyle\s*=\s*["']/i.test(html)) fail(where, 'inline style="" attribute');
  if (/<iframe|<object|<embed/i.test(html)) fail(where, 'iframe/object/embed');
  for (const m of html.matchAll(/<(script|link|img|source|video|audio)\b[^>]*\b(?:src|href)="([^"]+)"/gi)) {
    const [, tag, u] = m;
    if (tag.toLowerCase() === 'link' && /rel="(canonical|alternate)"/.test(m[0])) continue;
    if (/^(https?:)?\/\//i.test(u) && !u.startsWith(SITE)) fail(where, `loads a resource from another site: ${u}`);
  }
  for (const m of html.matchAll(/<a\b[^>]*>/gi)) {
    const a = m[0];
    if (/target="_blank"/.test(a) && !/rel="[^"]*noopener/.test(a)) fail(where, `target=_blank without rel=noopener: ${a.slice(0, 80)}`);
    const href = (a.match(/href="([^"]*)"/) || [, ''])[1];
    if (/^(javascript|data|vbscript):/i.test(href)) fail(where, `dangerous link ${href}`);
    if (/^http:\/\//i.test(href)) fail(where, `plain http link ${href}`);
  }
  if (/<form/i.test(html) && !/name="website"[^>]*tabindex="-1"/.test(html)) fail(where, 'contact form lost its honeypot field');
  if (/sb_secret|service_role|cfat_|sbp_[a-f0-9]{20}/.test(html)) fail(where, 'secret key in page');
};

// 1. every page and file
const sm = await (await get(SITE + '/sitemap.xml')).text();
const pages = [...new Set([...sm.matchAll(/<loc>https:\/\/dop-agency\.com([^<]*)<\/loc>/g)].map(m => m[1]).concat(['/impressum.html', '/datenschutz.html']))];
if (pages.length < 4) fail('sitemap.xml', 'missing or empty');
if (!/Sitemap: https:\/\/dop-agency\.com\/sitemap\.xml/.test(await (await get(SITE + '/robots.txt')).text())) fail('robots.txt', 'missing sitemap line');
for (const p of pages) {
  const r = await get(SITE + p);
  if (r.status !== 200) { fail(p, `status ${r.status}`); continue; }
  const html = await r.text();
  checkHeaders(p, r); checkCsp(p, r.headers.get('content-security-policy'), html); checkHtml(p, html);
}
for (const p of ['/app.js', '/assets/dop-logo.svg', '/.well-known/security.txt']) {
  const r = await get(SITE + p); if (r.status !== 200) fail(p, `status ${r.status}`); else checkHeaders(p, r);
}

// 2. the JavaScript: no dangerous sinks, no storage, no third-party calls except the form endpoint
const js = readFileSync(appPath, 'utf8');
const BAD_JS = { 'innerHTML/outerHTML': /\.(inner|outer)HTML\s*=/, insertAdjacentHTML: /insertAdjacentHTML/, 'document.write': /document\.write/,
  eval: /\beval\s*\(/, 'new Function': /new\s+Function\s*\(/, 'string timer': /set(Timeout|Interval)\(\s*['"`]/, cookies: /document\.cookie/,
  localStorage: /localStorage/, sessionStorage: /sessionStorage/, indexedDB: /indexedDB/, 'secret key': /sb_secret|service_role|cfat_|sbp_[a-f0-9]{20}/ };
for (const [k, re] of Object.entries(BAD_JS)) if (re.test(js)) fail('app.js', `uses ${k}`);
for (const u of js.match(/https?:\/\/[\w.-]+/g) || []) if (!ALLOWED_CONNECT.includes(u)) fail('app.js', `talks to ${u} (add it to SECURITY.md + CSP first)`);

// 3. Worker behaviour
const expect = async (label, req, status, extra) => {
  const r = await w.fetch(req); if (r.status !== status) fail(label, `expected ${status}, got ${r.status}`);
  else { checkHeaders(label, r); if (extra) await extra(r); }
};
await expect('POST /', new Request(SITE + '/', { method: 'POST', body: 'x' }), 405);
await expect('DELETE /', new Request(SITE + '/', { method: 'DELETE' }), 405);
const api = (body, headers) => new Request(SITE + '/api/contact', { method: 'POST', body, headers: { 'content-type': 'application/json', origin: SITE, ...headers } });
await expect('GET /api/contact', new Request(SITE + '/api/contact'), 405);
await expect('api: foreign origin', api('{}', { origin: 'https://evil.example' }), 403);
await expect('api: no origin', new Request(SITE + '/api/contact', { method: 'POST', body: '{}', headers: { 'content-type': 'application/json' } }), 403);
await expect('api: wrong type', api('{}', { 'content-type': 'text/plain' }), 415);
await expect('api: too big', api('{"m":"' + 'x'.repeat(13000) + '"}'), 413);
await expect('api: bad json', api('{nope'), 400);
await expect('api: missing name', api(JSON.stringify({ email: 'a@b.de' })), 400);
await expect('api: header injection mail', api(JSON.stringify({ name: 'x', email: 'a@b.de\r\nBcc: c@d.de' })), 400);
await expect('api: honeypot', api(JSON.stringify({ name: 'x', email: 'a@b.de', website: 'spam' })), 200);
await expect('bad %-encoding', new Request(SITE + '/%E0%A4%A'), 400);
await expect('missing file', new Request(SITE + '/wp-login.php'), 404);
await expect('missing page', new Request(SITE + '/gibt-es-nicht'), 404, async r => { const t = await r.clone().text(); checkCsp('404 page', r.headers.get('content-security-policy'), t); checkHtml('404 page', t); });
for (const p of pages.filter(p => p.length > 1 && p.endsWith('/') && p !== '/en/'))
  await expect(p.slice(0, -1) + ' redirect', new Request(SITE + p.slice(0, -1)), 301);
await expect('www redirect', new Request('https://www.dop-agency.com/x'), 301, r => { if (r.headers.get('location') !== SITE + '/x') fail('www redirect', 'wrong target'); });
const mta = await (await get('https://mta-sts.dop-agency.com/.well-known/mta-sts.txt')).text();
if (!/mode: enforce/.test(mta) || !/mx: route1\.mx\.cloudflare\.net/.test(mta)) fail('mta-sts', 'policy missing or not enforce');
const sec = await (await get(SITE + '/.well-known/security.txt')).text();
const exp = (sec.match(/Expires: (\S+)/) || [])[1];
if (!exp || new Date(exp) - Date.now() < 30 * 864e5) fail('security.txt', `Expires ${exp} is past or within 30 days: renew it in build_worker.py`);

if (fails.length) { console.error('SECURITY CHECK FAILED (' + fails.length + '):\n - ' + fails.join('\n - ')); process.exit(1); }
console.log('security check passed: ' + pages.length + ' pages, headers, CSP, HTML, app.js, worker behaviour, MTA-STS, security.txt');
