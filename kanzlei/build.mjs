// Erzeugt die optimierten Dateien in assets/dist/ (werden mit eingecheckt,
// damit die Seite auch ohne Build-Schritt hochgeladen werden kann).
// Aufruf: npm install && npm run build
import { build, transform } from 'esbuild';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { LANGS, translate } from './i18n.mjs';

mkdirSync('assets/dist', { recursive: true });

// 1) 3D-Statue: three.js wird gebündelt, ungenutzte Teile fallen weg
await build({
  entryPoints: ['assets/js/statue.js'], outfile: 'assets/dist/statue.js',
  bundle: true, format: 'esm', minify: true, target: 'es2020', legalComments: 'eof',
});

// 2) Seiten-Skript: Lenis + main.js in einer Datei
const main = await transform(readFileSync('assets/js/main.js', 'utf8'), { minify: true, target: 'es2019' });
const lenis = readFileSync('assets/vendor/lenis/lenis.min.js', 'utf8').replace(/\/\/# sourceMappingURL=.*$/m, '');
writeFileSync('assets/dist/main.js', lenis + '\n' + main.code);

// 3) CSS minifizieren (Pfade zu ../fonts bleiben gültig, da dist/ neben css/ liegt)
const css = await transform(readFileSync('assets/css/style.css', 'utf8'), { loader: 'css', minify: true });
writeFileSync('assets/dist/style.css', css.code);

// 4) CSS direkt in index.html einbetten (spart eine Anfrage vor dem ersten Bild).
//    Schriftpfade relativ zu index.html umschreiben.
const inline = css.code.replace(/url\(\.\.\/fonts\//g, 'url(assets/fonts/');
const html = readFileSync('index.html', 'utf8');
const re = /(<!-- CSS:START[^>]*-->)[\s\S]*?(<!-- CSS:END -->)/;
if (!re.test(html)) throw new Error('CSS-Marker in index.html fehlen');
const de = html.replace(re, `$1\n  <style>${inline}</style>\n  $2`);
writeFileSync('index.html', de);

// 5) Englische und türkische Fassung aus der deutschen Seite erzeugen (Texte: i18n.mjs)
for (const [lang, { file }] of Object.entries(LANGS)) writeFileSync(file, translate(de, lang));

// 6) Sicherheits-Header für Vercel (vercel.json) erzeugen.
//    Content-Security-Policy ohne 'unsafe-inline': eingebettete <script>/<style>-Blöcke werden per SHA-256 freigegeben,
//    die Hashes stammen aus genau den Dateien dieses Builds.
const PAGES = ['index.html', ...Object.values(LANGS).map((l) => l.file), 'impressum.html', 'datenschutz.html'];
const hashes = { script: new Set(), style: new Set() };
const sha = (t) => `'sha256-${createHash('sha256').update(t, 'utf8').digest('base64')}'`;
for (const f of PAGES) {
  const h = readFileSync(f, 'utf8');
  if (/\son[a-z]+\s*=\s*["']/i.test(h.replace(/<script[\s\S]*?<\/script>/gi, ''))) throw new Error(`${f}: Inline-Event-Handler (on…=) sind mit der CSP nicht erlaubt`);
  if (/<[a-z][^>]*\sstyle\s*=\s*["']/i.test(h)) throw new Error(`${f}: style="…"-Attribute sind mit der CSP nicht erlaubt – Klasse verwenden`);
  for (const [, attrs, body] of h.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/gi)) {
    if (/\ssrc=/.test(attrs) || /type="application\/ld\+json"/.test(attrs)) continue;
    hashes.script.add(sha(body));
  }
  for (const [, body] of h.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/gi)) hashes.style.add(sha(body));
}
const csp = [
  "default-src 'none'",
  `script-src 'self' 'wasm-unsafe-eval' ${[...hashes.script].join(' ')}`,   // wasm: Meshopt-Decoder der 3D-Statue
  `style-src 'self' ${[...hashes.style].join(' ')}`,
  "img-src 'self' data: blob:",
  "font-src 'self'",
  "connect-src 'self'",
  "manifest-src 'self'",
  "base-uri 'none'",
  "form-action 'self'",
  "frame-ancestors 'none'",
  "object-src 'none'",
  "worker-src 'none'",
  "require-trusted-types-for 'script'",   // DOM-XSS: kein innerHTML & Co. mit Zeichenketten
  "trusted-types 'none'",
  'upgrade-insecure-requests',
].join('; ');
const securityHeaders = {
  'Content-Security-Policy': csp,
  'Strict-Transport-Security': 'max-age=63072000; includeSubDomains; preload',
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'accelerometer=(), autoplay=(), camera=(), display-capture=(), encrypted-media=(), fullscreen=(self), geolocation=(), gyroscope=(), hid=(), magnetometer=(), microphone=(), midi=(), payment=(), publickey-credentials-get=(), screen-wake-lock=(), serial=(), usb=(), xr-spatial-tracking=(), browsing-topics=()',
  'Cross-Origin-Opener-Policy': 'same-origin',
  'Cross-Origin-Resource-Policy': 'same-origin',
  'Cross-Origin-Embedder-Policy': 'require-corp',
  'Origin-Agent-Cluster': '?1',
  'X-Permitted-Cross-Domain-Policies': 'none',
  'X-DNS-Prefetch-Control': 'off',
  'Access-Control-Allow-Origin': 'https://kanzlei-erkan.com',
};
// Nur die fertige Website ist öffentlich – Quellcode, Build-Dateien und Notizen liefern 404.
const BLOCK = '^/(?:build\\.mjs|i18n\\.mjs|package(?:-lock)?\\.json|README\\.md|\\.git.*|\\.vercel.*|node_modules/.*|assets/(?:js|css|vendor)/.*)$';
const vercel = {
  $schema: 'https://openapi.vercel.sh/vercel.json',
  routes: [
    { src: '/(.*)', headers: securityHeaders, continue: true },
    // nur eine öffentliche Adresse: vercel.app-Adresse dauerhaft auf die eigene Domain umleiten (kein doppelter Inhalt)
    { src: '/(.*)', has: [{ type: 'host', value: 'ali-erkan.vercel.app' }], status: 308, headers: { Location: 'https://kanzlei-erkan.com/$1' } },
    { src: '^/api/(.*)$', headers: { 'Cache-Control': 'no-store' }, continue: true },
    { src: BLOCK, status: 404, dest: '/404.html' },
    // saubere Adressen ohne .html: alte .html-Adressen und Schrägstrich am Ende dauerhaft umleiten
    { src: '^/index(?:\\.html)?/?$', status: 308, headers: { Location: '/' } },
    { src: '^/(en|tr|impressum|datenschutz)(?:\\.html|/)$', status: 308, headers: { Location: '/$1' } },
    { handle: 'filesystem' },
    { src: '^/(en|tr|impressum|datenschutz)$', dest: '/$1.html' },
    { src: '/(.*)', status: 404, dest: '/404.html' },
  ],
};
writeFileSync('vercel.json', JSON.stringify(vercel, null, 2) + '\n');

console.log('Build fertig: assets/dist/ + vercel.json');
