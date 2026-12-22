#!/usr/bin/env python3
"""Build the DOP site for production and pack it into one Cloudflare Worker.

Steps (following web.dev / Chrome / Cloudflare guidance):
  * minify JS and CSS (esbuild), inline the CSS into the HTML (saves a round trip before first paint)
  * subset fonts were made beforehand into build/*.woff2
  * every asset URL gets ?v=<content hash>, so the Worker can mark it immutable for a year
  * text files are pre-compressed with Brotli (q11) and gzip (9); the Worker picks one per request
  * HTML gets a strong ETag (304 on revisit), Link preload headers, security headers
"""
import base64, gzip, hashlib, json, os, re, shutil, subprocess, sys
try:
    import brotli
except ImportError:                            # fresh machine: install the one Python dependency
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', 'brotli'], check=True)
    import brotli

# usage: python3 tools/build_worker.py <site dir, e.g. docs> <work dir>
#   work dir: any empty folder; esbuild is installed there on first use, subset fonts come from tools/fonts-subset/ (made with FONT_SUBSET below)
# FONT_SUBSET: pyftsubset <font> --flavor=woff2 --layout-features='*' \
#   --unicodes="U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2190-2193,U+2212,U+2215"
# Output: <work dir>/worker.mjs, uploaded as the Cloudflare Worker "dop-site" (routes: dop-agency.com, www.dop-agency.com)
SRC, S = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
OUT = f'{S}/deploy'
ESB = f'{S}/esb/node_modules/.bin/esbuild'
TOOLS = os.path.dirname(os.path.abspath(__file__))
FONTS = f'{TOOLS}/fonts-subset'                # subset fonts are kept in the repo, so any fresh session can build
if not os.path.exists(ESB):                    # esbuild is installed on first use into the work dir
    subprocess.run(['npm', 'install', '--silent', '--prefix', f'{S}/esb', 'esbuild@0.24.2'], check=True)

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
shutil.copytree(f'{SRC}/assets', f'{OUT}/assets')
os.makedirs(f'{OUT}/fonts')
for f in os.listdir(FONTS):
    if f.endswith('.woff2'):
        shutil.copy(f'{FONTS}/{f}', f'{OUT}/fonts/{f}')

h8 = lambda b: hashlib.sha256(b).hexdigest()[:10]
ver = {}
for dp, _, fs in os.walk(OUT):
    for f in fs:
        p = os.path.join(dp, f)
        ver[os.path.relpath(p, OUT)] = h8(open(p, 'rb').read())

def versioned(text):
    # assets/... and fonts/... references -> add ?v=hash
    return re.sub(r'(?<![\w/.-])((?:assets|fonts)/[\w./-]+\.(?:webp|svg|woff2|png|jpg))',
                  lambda m: f'{m.group(1)}?v={ver[m.group(1)]}' if m.group(1) in ver else m.group(1), text)

run = lambda src, *a: subprocess.run((ESB,) + a, input=open(src).read(), check=True, capture_output=True, text=True).stdout
css = run(f'{SRC}/style.css', '--minify', '--loader=css', '--log-level=error')
css = versioned(css)
js = run(f'{SRC}/app.js', '--minify', '--format=esm', '--target=es2022', '--loader=js', '--log-level=error')
open(f'{OUT}/app.js', 'w').write(js)
ver['app.js'] = h8(js.encode())
cjs = run(f'{SRC}/check.js', '--minify', '--format=esm', '--target=es2022', '--loader=js', '--log-level=error')   # website check page
open(f'{OUT}/check.js', 'w').write(cjs)
ver['check.js'] = h8(cjs.encode())

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i18n_en

def page(html):
    html = versioned(html)
    html = html.replace('<link rel="stylesheet" href="style.css">', f'<style>{css}</style>')
    html = html.replace('href="app.js"', f'href="app.js?v={ver["app.js"]}"').replace('src="app.js"', f'src="app.js?v={ver["app.js"]}"')
    html = re.sub(r'>\s+<', '><', html)          # drop whitespace between tags
    return re.sub(r'<!--(?!\[).*?-->', '', html, flags=re.S)

if subprocess.run([sys.executable, f'{TOOLS}/brand_check.py']).returncode:   # brand gate (BRAND.md): no prices, no invented facts, own colours and logo
    sys.exit('build stopped: brand check failed')
import pages as P, datetime                   # landing pages (docs/pages/*.html), sitemap, robots.txt, 404 page
de_src = open(f'{SRC}/index.html').read().replace('</head>', P.ld(P.home_schema()) + '\n</head>', 1)
html = page(de_src)
open(f'{OUT}/index.html', 'w').write(html)
os.makedirs(f'{OUT}/en')                      # English page: same build, translated, paths from the site root
open(f'{OUT}/en/index.html', 'w').write(i18n_en.absolute_paths(page(i18n_en.translate(de_src))))
os.makedirs(f'{OUT}/.well-known')              # RFC 9116: where to report a security problem
open(f'{OUT}/.well-known/security.txt', 'w').write(
    'Contact: mailto:contact@dop-agency.com\nExpires: 2027-12-31T23:00:00.000Z\nPreferred-Languages: de, en\n'
    'Canonical: https://dop-agency.com/.well-known/security.txt\n')
lp = P.load(SRC)
for pg in lp:
    os.makedirs(f'{OUT}/{pg["path"]}')
    open(f'{OUT}/{pg["path"]}/index.html', 'w').write(re.sub(r'>\s+<', '><', P.render_page(pg, lp)).replace('src="/check.js"', f'src="/check.js?v={ver["check.js"]}"'))
open(f'{OUT}/404.html', 'w').write(re.sub(r'>\s+<', '><', P.render_404(lp)))
open(f'{OUT}/sitemap.xml', 'w').write(P.sitemap(lp, datetime.date.today().isoformat()))
open(f'{OUT}/robots.txt', 'w').write(P.ROBOTS)
open(f'{OUT}/llms.txt', 'w').write(P.llms_txt(lp))
import indexnow                               # public key file for tools/indexnow.py
open(f'{OUT}/{indexnow.KEY}.txt', 'w').write(indexnow.KEY)
for f in ('impressum.html', 'datenschutz.html'):   # legal pages (German), standalone
    open(f'{OUT}/{f}', 'w').write(re.sub(r'>\s+<', '><', open(f'{SRC}/{f}').read()))

preloads = re.findall(r'<link rel="(preload|modulepreload)" href="([^"]+)"([^>]*)>', html)
link_hdr = ', '.join(
    f'</{h}>; rel={r}' + ('; as=font; type="font/woff2"; crossorigin' if 'as="font"' in rest else '')
    for r, h, rest in preloads)

MT = {'.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
      '.svg': 'image/svg+xml', '.webp': 'image/webp', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg',
      '.txt': 'text/plain; charset=utf-8', '.xml': 'application/xml'}
TEXT = ('.html', '.css', '.js', '.svg', '.txt', '.xml')
# Content-Security-Policy: everything from this site (the form posts to /api/contact on this site), nothing may frame the page
CSP = ("default-src 'none'; script-src 'self'; style-src 'self' %s; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self' mailto:; "
       "frame-ancestors 'none'; object-src 'none'; worker-src 'none'; require-trusted-types-for 'script'; trusted-types 'none'; upgrade-insecure-requests")
files, total = {}, {'raw': 0, 'br': 0}
for dp, _, fs in os.walk(OUT):
    for f in fs:
        p = os.path.join(dp, f); rel = '/' + os.path.relpath(p, OUT); ext = os.path.splitext(f)[1]
        raw = open(p, 'rb').read()
        e = {'t': MT.get(ext, 'application/octet-stream'), 'e': '"' + h8(raw) + '"', 'raw': base64.b64encode(raw).decode()}
        if ext == '.html':                   # CSP for this page: only its own inline <style> blocks, by hash; no inline script at all
            hs = ' '.join("'sha256-%s'" % base64.b64encode(hashlib.sha256(m.encode()).digest()).decode()
                          for m in re.findall(r'<style>(.*?)</style>', raw.decode(), re.S))
            assert not re.search(r'<script(?![^>]*\b(?:src=|type="application/ld\+json"))', raw.decode()), f'inline script in {rel}'
            e['c'] = CSP % hs
        if ext in TEXT:
            e['br'] = base64.b64encode(brotli.compress(raw, quality=11)).decode()
            e['gz'] = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()
            total['br'] += len(base64.b64decode(e['br']))
        else:
            total['br'] += len(raw)
        total['raw'] += len(raw)
        files[rel] = e

worker = '''const F = %s;
const LINK = %s;
const MTA_STS = 'version: STSv1\\nmode: enforce\\nmx: route1.mx.cloudflare.net\\nmx: route2.mx.cloudflare.net\\nmx: route3.mx.cloudflare.net\\nmax_age: 604800\\n';
const cache = new Map();
const bytes = s => { let b = cache.get(s); if (!b) { const d = atob(s); b = new Uint8Array(d.length); for (let i = 0; i < d.length; i++) b[i] = d.charCodeAt(i); cache.set(s, b); } return b; };
const SEC = {
  'strict-transport-security': 'max-age=63072000; includeSubDomains; preload',
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'permissions-policy': 'accelerometer=(), autoplay=(), browsing-topics=(), camera=(), display-capture=(), encrypted-media=(), fullscreen=(self), geolocation=(), gyroscope=(), hid=(), identity-credentials-get=(), idle-detection=(), magnetometer=(), microphone=(), midi=(), payment=(), picture-in-picture=(), publickey-credentials-get=(), screen-wake-lock=(), serial=(), usb=(), xr-spatial-tracking=()',
  'cross-origin-embedder-policy': 'require-corp',
  'origin-agent-cluster': '?1',
  'x-frame-options': 'DENY',
  'cross-origin-opener-policy': 'same-origin',
  'cross-origin-resource-policy': 'same-origin',
  'x-permitted-cross-domain-policies': 'none',
};
/*CONTACT*/
export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (url.hostname.startsWith('mta-sts.')) {   // MTA-STS (RFC 8461): mail to this domain must arrive over TLS at the Cloudflare MX hosts
      if (url.pathname !== '/.well-known/mta-sts.txt') return new Response('Not found', { status: 404, headers: SEC });
      return new Response(MTA_STS, { headers: { ...SEC, 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'public, max-age=86400' } });
    }
    const go = to => new Response(null, { status: 301, headers: { ...SEC, location: to } });
    if (url.hostname.startsWith('www.')) { url.hostname = url.hostname.slice(4); return go(url.toString()); }
    if (url.pathname === '/api/contact') return contact(req, env, url, ctx);
    if (url.pathname === '/api/check') return check(req, env, url);
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method not allowed', { status: 405, headers: { ...SEC, allow: 'GET, HEAD' } });
    let p; try { p = decodeURIComponent(url.pathname); } catch { return new Response('Bad request', { status: 400, headers: SEC }); }
    if (p.endsWith('/')) p += 'index.html';
    if (p === '/en') { url.pathname = '/en/'; return go(url.toString()); }
    if (p.includes('..') || p.includes('\\0')) return new Response('Bad request', { status: 400, headers: SEC });
    let f = F[p], status = 200;
    if (!f && !p.endsWith('/index.html') && F[p + '/index.html']) { url.pathname = p + '/'; return go(url.toString()); }  // /seite -> /seite/
    if (!f) { p = '/404.html'; f = F[p]; status = 404; }   // real 404 (no soft-404s for search engines)
    const html = p.endsWith('.html');
    const h = new Headers(SEC);
    h.set('content-type', f.t);
    if (status === 200) h.set('etag', f.e);
    h.set('vary', 'accept-encoding');
    h.set('cache-control', html ? 'public, max-age=0, must-revalidate' : (url.searchParams.has('v') ? 'public, max-age=31536000, immutable' : 'public, max-age=86400'));
    if (html) { h.set('link', LINK); h.set('content-security-policy', f.c); }
    const inm = req.headers.get('if-none-match');
    if (status === 200 && inm && inm.split(/,\\s*/).some(x => x.replace(/^W\\//, '') === f.e)) return new Response(null, { status: 304, headers: h });
    const ae = (req.cf && req.cf.clientAcceptEncoding) || req.headers.get('accept-encoding') || '';
    let body = f.raw, enc = null;
    if (f.br && /\\bbr\\b/.test(ae)) { body = f.br; enc = 'br'; } else if (f.gz && /\\bgzip\\b/.test(ae)) { body = f.gz; enc = 'gzip'; }
    if (enc) h.set('content-encoding', enc);
    if (html && status === 200 && req.method === 'GET') count(req, env, 'view', url.pathname);
    return new Response(req.method === 'HEAD' ? null : bytes(body), { status, headers: h, encodeBody: enc ? 'manual' : 'automatic' });
  },
};
''' % (json.dumps(files, separators=(',', ':')), json.dumps(link_hdr))
CONTACT_JS = r'''// Contact form (SECURITY.md 3): same-origin JSON POST -> validated -> stored in Supabase (RLS + rate limit there)
// -> notification mail through Cloudflare Email Routing (binding MAIL, recipient in secret NOTIFY_TO, never in the repo)
const SB_URL = 'https://jlonnylkrwrhpqihcxuu.supabase.co', SB_KEY = 'sb_publishable_w3HJcvf3XMi2Y2J0mMFu5A_QapvaL2G';
const FORM_TOPICS = ['Website', 'Automatisierung', 'KI-Agent'];
const MAIL_RE = /^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/;
const b64 = s => { const u = new TextEncoder().encode(s); let t = ''; for (let i = 0; i < u.length; i += 0x8000) t += String.fromCharCode(...u.subarray(i, i + 0x8000)); return btoa(t); };
const oneLine = s => String(s).replace(/[\r\n\t\0]+/g, ' ').trim();
async function contact(req, env, url, ctx) {
  const j = (o, status) => new Response(JSON.stringify(o), { status, headers: { ...SEC, 'content-type': 'application/json', 'cache-control': 'no-store' } });
  if (req.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { ...SEC, allow: 'POST' } });
  if (req.headers.get('origin') !== url.origin) return j({ ok: false }, 403);
  if (!(req.headers.get('content-type') || '').startsWith('application/json')) return j({ ok: false }, 415);
  const raw = await req.text();
  if (raw.length > 12000) return j({ ok: false }, 413);
  let d; try { d = JSON.parse(raw); } catch { return j({ ok: false }, 400); }
  if (!d || typeof d !== 'object') return j({ ok: false }, 400);
  if (typeof d.website === 'string' && d.website.trim()) return j({ ok: true }, 200);     // honeypot: pretend success
  const str = (v, max) => typeof v === 'string' ? v.trim().slice(0, max) : '';
  const name = oneLine(str(d.name, 120)), email = str(d.email, 200), message = str(d.message, 4000) || null;
  const topics = Array.isArray(d.topics) ? d.topics.filter(t => typeof t === 'string').slice(0, 6).map(t => oneLine(t.slice(0, 60))) : [];
  const source = oneLine(str(d.source, 100)) || url.hostname;
  if (!name || !MAIL_RE.test(email)) return j({ ok: false }, 400);
  const row = { name, email, topics, message, source };
  let r;
  try {
    r = await fetch(SB_URL + '/rest/v1/contact_messages', { method: 'POST', headers: { apikey: SB_KEY, 'content-type': 'application/json', prefer: 'return=minimal' }, body: JSON.stringify(row) });
  } catch { return j({ ok: false }, 502); }
  if (!r.ok) return j({ ok: false }, r.status === 400 || r.status === 429 ? 429 : 502);  // 400 = rate limit / check failed in the database
  count(req, env, 'request', source.endsWith('/en') ? '/en/' : '/');
  const jobs = [];
  if (env && env.MAIL && env.NOTIFY_TO) jobs.push((async () => {
    try {
      const { EmailMessage } = await import('cloudflare:email');
      const from = 'formular@dop-agency.com', subj = 'Neue Anfrage: ' + name + (topics.length ? ' (' + topics.join(', ') + ')' : '');
      const text = 'Name: ' + name + '\nE-Mail: ' + email + '\nThemen: ' + (topics.join(', ') || '-') + '\nSeite: ' + source + '\n\n' + (message || '') + '\n\n-- \nGespeichert in Supabase (contact_messages). \nDas System schreibt dem Absender sofort eine Eingangsbestaetigung und zwischen 8 und 21 Uhr innerhalb etwa einer Stunde eine persoenliche Antwort. Wenn du selbst antworten willst: einfach auf diese Mail antworten.\n';
      const mime = ['From: DOP Website <' + from + '>', 'To: <' + env.NOTIFY_TO + '>', 'Reply-To: ' + '<' + email + '>',
        'Subject: =?UTF-8?B?' + b64(subj) + '?=', 'Date: ' + new Date().toUTCString(), 'Message-ID: <' + crypto.randomUUID() + '@dop-agency.com>',
        'MIME-Version: 1.0', 'Content-Type: text/plain; charset=utf-8', 'Content-Transfer-Encoding: base64', '', b64(text).replace(/.{76}/g, '$&\r\n')].join('\r\n');
      await env.MAIL.send(new EmailMessage(from, env.NOTIFY_TO, mime));
    } catch (e) { console.error('notify mail failed', String(e)); }   // the request is stored anyway
  })());
  // confirmation to the sender: the n8n workflow "DOP – Formular-Eingang" sends fixed text blocks from contact@
  // (only the address, the language and the ticked topics go there; no user text, so the form can't be abused to mail arbitrary content)
  if (env && env.CONFIRM_URL && env.CONFIRM_TOKEN) jobs.push(fetch(env.CONFIRM_URL, { method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ token: env.CONFIRM_TOKEN, to: email, lang: source.endsWith('/en') ? 'en' : 'de', topics: topics.filter(t => FORM_TOPICS.includes(t)) }) })
    .then(r => { if (!r.ok) console.error('confirmation failed', r.status); }, e => console.error('confirmation failed', String(e))));
  const all = Promise.all(jobs);
  if (ctx && ctx.waitUntil) ctx.waitUntil(all); else await all;
  return j({ ok: true }, 200);
}
'''
CONTACT_JS += open(f'{TOOLS}/worker_check.js').read()
worker = worker.replace('/*CONTACT*/', CONTACT_JS, 1)
open(f'{S}/worker.mjs', 'w').write(worker)
# security gate (SECURITY.md): a build that breaks a security rule must not be deployed
if subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'security_check.mjs'), f'{S}/worker.mjs', f'{SRC}/app.js', f'{SRC}/check.js']).returncode:
    os.remove(f'{S}/worker.mjs')
    sys.exit('build stopped: security check failed, worker.mjs removed')
print(f"files {len(files)}  raw {total['raw']//1024} KB  over the wire (br) {total['br']//1024} KB  worker {len(worker)//1024} KB")
print('html', len(html), 'br', len(brotli.compress(html.encode(), quality=11)), '| js', len(js), 'br', len(brotli.compress(js.encode(), quality=11)))
print('link:', link_hdr)
