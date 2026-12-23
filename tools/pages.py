#!/usr/bin/env python3
"""Landing pages, sitemap, robots.txt and the 404 page for dop-agency.com.

Each page is one file in docs/pages/<slug>.html:

    title: <title tag, ~55 chars, main keyword first>
    description: <meta description, ~150 chars>
    kicker: <small line above the h1>
    h1: <h1, may contain <span class="out">…</span>>
    lead: <intro paragraph>
    script: <optional file in docs/, e.g. check.js>   hero_html: <optional HTML in place of the buttons>
    ---
    <body HTML: <section>…</section> blocks, FAQ as <details><summary>Q</summary><p>A</p></details>>

The page is served at /<slug>/. Rules from SECURITY.md apply: no inline script (JSON-LD is data, built here),
no style="" attributes, nothing loaded from other sites.
"""
import html as H, json, os, re

SITE = 'https://dop-agency.com'
ORG = {
    '@type': 'ProfessionalService', '@id': SITE + '/#org', 'name': 'DOP', 'url': SITE + '/',
    'logo': SITE + '/assets/dop-logo.svg', 'image': SITE + '/assets/og-dop.png', 'email': 'contact@dop-agency.com',
    'description': 'Berliner Studio für Websites, n8n-Automatisierung und KI-Agenten.',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Berlin', 'addressCountry': 'DE'},
    'areaServed': [{'@type': 'City', 'name': 'Berlin'}, {'@type': 'Country', 'name': 'Deutschland'}],
    'knowsLanguage': ['de', 'en', 'fa'],
}

CSS = '''
@font-face{font-family:"Chakra";src:url(/fonts/chakra-500.woff2) format("woff2");font-weight:500;font-display:swap}
@font-face{font-family:"Chakra";src:url(/fonts/chakra-600.woff2) format("woff2");font-weight:600 700;font-display:swap}
:root{color-scheme:light;--bg:#f7f7f5;--ink:#0d1014;--mute:#5d6672;--blue:#2f78a3;--line:rgba(13,16,20,.14);--card:#fff;
--pad:clamp(20px,4.2vw,64px);--disp:"Chakra","Arial",sans-serif;--ui:"Chakra",system-ui,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:17px/1.7 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit}img{display:block;max-width:100%;height:auto}
.out{color:transparent;-webkit-text-stroke:1.4px var(--ink)}
header{position:sticky;top:0;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:20px;padding:16px var(--pad);background:rgba(247,247,245,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
header nav{display:flex;gap:clamp(14px,2vw,30px);font:500 14px var(--ui)}
header nav a{text-decoration:none;opacity:.7}header nav a:hover,header nav a[aria-current]{opacity:1}
.btn{display:inline-flex;align-items:center;gap:10px;font:600 15px var(--ui);padding:14px 26px;border-radius:99px;background:var(--ink);color:var(--bg);text-decoration:none;border:1px solid var(--ink)}
.btn.ghost{background:none;color:var(--ink)}
.btn.sm{padding:9px 18px;font-size:14px}
main{max-width:1120px;margin:0 auto;padding:0 var(--pad)}
.hero{padding:clamp(56px,10vh,120px) 0 clamp(40px,6vh,70px)}
.kick{font:500 13px var(--ui);color:var(--blue);letter-spacing:.14em;text-transform:uppercase;margin-bottom:18px}
h1{font:600 clamp(34px,5.6vw,80px)/1.04 var(--disp);letter-spacing:-.01em;max-width:18ch}
.lead{font-size:clamp(18px,1.6vw,21px);color:#2b3138;max-width:62ch;margin:26px 0 32px}
.ctas{display:flex;flex-wrap:wrap;gap:12px}
.proof{margin-top:18px;font:500 14px var(--ui);color:var(--mute);max-width:62ch}.proof a{color:var(--ink)}
section{padding:clamp(44px,7vh,80px) 0;border-top:1px solid var(--line)}
h2{font:600 clamp(26px,3.4vw,44px)/1.1 var(--disp);margin-bottom:22px;max-width:26ch}
h3{font:600 21px/1.25 var(--disp);text-transform:uppercase;letter-spacing:.02em;margin-bottom:8px}
section>p,.prose p{max-width:68ch;color:#2b3138;margin-bottom:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:26px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:24px}
a.card{display:block;text-decoration:none}a.card:hover{border-color:var(--ink)}
.card p{color:var(--mute);font-size:16px}
.steps{counter-reset:s;list-style:none;display:grid;gap:12px;margin-top:22px;max-width:760px}
.steps li{counter-increment:s;display:grid;grid-template-columns:52px 1fr;gap:12px;padding:16px 0;border-bottom:1px solid var(--line)}
.steps li:before{content:"0" counter(s);font:600 26px/1 var(--disp);color:var(--blue)}
.steps b{display:block;font-family:var(--ui)}
.quote{margin:22px 0 0;padding:26px 28px;max-width:760px;background:var(--card);border:1px solid var(--line);border-radius:18px;display:flex;flex-direction:column;justify-content:space-between;gap:16px}.grid .quote{margin:0}.quote p{margin:0;font-size:19px;line-height:1.55;color:var(--ink)}.quote figcaption{font-size:15px;color:var(--mute)}.quote b{color:var(--ink)}p.qnote{margin-top:14px;font-size:14px;color:var(--mute)}
ul.check{list-style:none;margin:18px 0;max-width:68ch}ul.check li{padding:6px 0 6px 30px;position:relative}
ul.check li:before{content:"→";position:absolute;left:0;color:var(--blue);font-weight:600}
.case{display:grid;grid-template-columns:1.1fr 1fr;gap:28px;align-items:center;margin-top:24px}
.case img{border-radius:18px;border:1px solid var(--line)}
details{border-bottom:1px solid var(--line);max-width:820px}
summary{cursor:pointer;list-style:none;padding:20px 40px 20px 0;font:600 18px/1.4 var(--ui);position:relative}
summary::-webkit-details-marker{display:none}
summary:after{content:"+";position:absolute;right:6px;top:16px;font-size:24px;color:var(--blue)}
details[open] summary:after{content:"–"}
details p{padding:0 0 20px;color:#2b3138;max-width:70ch}
.cta{margin:clamp(40px,7vh,80px) 0;padding:clamp(32px,5vw,60px);background:var(--ink);color:var(--bg);border-radius:26px}
.cta h2{color:var(--bg)}.cta .out{-webkit-text-stroke-color:var(--bg)}.cta p{color:#c9ced5;max-width:60ch;margin-bottom:24px}
.cta .btn{background:var(--bg);color:var(--ink);border-color:var(--bg)}.cta .btn.ghost{background:none;color:var(--bg)}
.crumbs{font:500 13px var(--ui);color:var(--mute);padding-top:22px}.crumbs a{text-decoration:none}
footer{border-top:1px solid var(--line);padding:40px var(--pad) 50px;font:500 14px var(--ui);color:var(--mute)}
footer .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:24px;max-width:1120px;margin:0 auto}
footer b{display:block;color:var(--ink);margin-bottom:8px}footer a{display:block;text-decoration:none;padding:3px 0}footer a:hover{color:var(--ink)}
[hidden]{display:none!important}
.cform label{display:block;font:600 15px var(--ui);margin-bottom:8px}.crow{display:flex;flex-wrap:wrap;gap:10px;max-width:640px}
.crow input{flex:1 1 240px;min-width:0;font:500 17px var(--ui);padding:14px 20px;border:1px solid var(--ink);border-radius:99px;background:var(--card);color:var(--ink)}
.crow input:focus-visible{outline:3px solid var(--blue);outline-offset:2px}.crow .btn{cursor:pointer}.crow .btn:disabled{opacity:.5;cursor:default}
.hp{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
.cout{scroll-margin-top:70px;outline:none}.cout h2{overflow-wrap:anywhere}.cout h3{margin-top:28px}.c-note{font-size:16px;color:var(--mute)}
.c-list{list-style:none;margin:20px 0;max-width:820px}.c-list li{display:grid;grid-template-columns:64px 1fr;gap:14px;padding:14px 0;border-bottom:1px solid var(--line)}
.c-list b{display:block;font-family:var(--ui)}.c-tag{font:600 13px/1 var(--ui);align-self:start;margin-top:5px;padding:6px 0;text-align:center;border-radius:99px;border:1px solid var(--line)}
.ok .c-tag{background:var(--ink);color:var(--bg)}.tip .c-tag{border-color:var(--blue);color:var(--blue)}
@media (max-width:820px){header nav{display:none}.case{grid-template-columns:1fr}}
'''


def parse(path):
    raw = open(path, encoding='utf-8').read()
    head, body = raw.split('\n---\n', 1)
    meta = dict(l.split(': ', 1) for l in head.strip().splitlines())
    meta['slug'] = os.path.splitext(os.path.basename(path))[0]
    meta['body'] = body
    return meta


def load(src):
    d = os.path.join(src, 'pages')
    ps = sorted((parse(os.path.join(d, f)) for f in os.listdir(d) if f.endswith('.html')), key=lambda p: int(p.get('order', 99))) if os.path.isdir(d) else []
    for p in ps:                       # optional "lang: en" and "path: en/<slug>"; "alt_de: <slug>" pairs an English page with its German one
        p.setdefault('lang', 'de'); p.setdefault('path', p['slug'])
    by_slug = {p['slug']: p for p in ps}
    for p in ps:
        if p['lang'] == 'en' and p.get('alt_de') in by_slug:
            by_slug[p['alt_de']]['alt_en'] = p['path']
    return ps


UI = {
    'de': dict(home='Startseite', start='Start', contact='Kontakt', contact_url='/#kontakt', projects='Projekte', projects_url='/#projekte',
               services='Leistungen', legal='Rechtliches', locale='de_DE', logo='DOP Startseite', other='<a href="/en/">English</a>',
               btn1='Erstgespräch anfragen', btn2='Projekte ansehen'),
    'en': dict(home='Home', start='Home', contact='Contact', contact_url='/en/#kontakt', projects='Projects', projects_url='/en/#projekte',
               services='Services', legal='Legal', locale='en_GB', logo='DOP home', other='<a href="/">Deutsch</a>',
               btn1='Book a free call', btn2='See our work'),
}


def alternates(p):
    """hreflang pairs (de, en) for a page, or [] when it has no translation."""
    if p['lang'] == 'en' and p.get('alt_de'):
        return [('de', '/' + p['alt_de'] + '/'), ('en', '/' + p['path'] + '/')]
    if p.get('alt_en'):
        return [('de', '/' + p['path'] + '/'), ('en', '/' + p['alt_en'] + '/')]
    return []


def text(s):
    return H.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def ld(obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    return '<script type="application/ld+json">' + s.replace('</', '<\\/') + '</script>'


def layout(pages, *, title, description, path, body, schema, current=None, robots='index,follow', lang='de', alts=(), script=None):
    u = UI[lang]
    same = [p for p in pages if p.get('lang', 'de') == lang]
    nav = ''.join(f'<a href="/{p["path"]}/"{" aria-current=page" if p["slug"] == current else ""}>{p["nav"]}</a>' for p in same if p.get('nav'))
    foot = ''.join(f'<a href="/{p["path"]}/">{p["nav_long"]}</a>' for p in same)
    other = u['other'] + ''.join(f'<a href="/{p["path"]}/" lang="en">{p["nav_long"]}</a>' for p in pages if lang == 'de' and p.get('lang') == 'en')
    hl = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{h}">' for l, h in alts)
    url = SITE + path
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H.escape(title)}</title>
<meta name="description" content="{H.escape(description)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">{hl}
<link rel="icon" href="/assets/dop-logo.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="DOP"><meta property="og:locale" content="{u['locale']}">
<meta property="og:title" content="{H.escape(title)}"><meta property="og:description" content="{H.escape(description)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/og-dop.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style>
{ld(schema)}
</head>
<body>
<header><a href="{"/en/" if lang == "en" else "/"}" aria-label="{u['logo']}"><img src="/assets/dop-logo.svg" alt="DOP" width="58" height="28"></a><nav aria-label="{u['services']}">{nav}</nav><a class="btn sm" href="{u['contact_url']}">{u['contact']}</a></header>
<main>
{body}
</main>
<footer><div class="cols">
<div><b>DOP · Berlin</b><a href="{"/en/" if lang == "en" else "/"}">{u['home']}</a><a href="{u['projects_url']}">{u['projects']}</a><a href="{u['contact_url']}">{u['contact']}</a><a href="mailto:contact@dop-agency.com">contact@dop-agency.com</a></div>
<div><b>{u['services']}</b>{foot}</div>
<div><b>{u['legal']}</b><a href="/impressum.html" lang="de">Impressum</a><a href="/datenschutz.html" lang="de">Datenschutz</a>{other}</div>
</div></footer>
{f'<script type="module" src="/{script}"></script>' if script else ''}
</body>
</html>
'''


def render_page(p, pages):
    path = f'/{p["path"]}/'
    lang = p['lang']; u = UI[lang]
    faqs = re.findall(r'<details><summary>(.*?)</summary>\s*<p>(.*?)</p></details>', p['body'], re.S)
    graph = [ORG,
             {'@type': 'WebPage', '@id': SITE + path, 'url': SITE + path, 'name': p['title'], 'description': p['description'],
              'inLanguage': lang, 'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/#org'}},
             {'@type': 'BreadcrumbList', 'itemListElement': [
                 {'@type': 'ListItem', 'position': 1, 'name': u['start'], 'item': SITE + ('/en/' if lang == 'en' else '/')},
                 {'@type': 'ListItem', 'position': 2, 'name': text(p['nav_long']), 'item': SITE + path}]}]
    if p.get('service'):
        graph.append({'@type': 'Service', 'name': p['service'], 'serviceType': p['service'], 'provider': {'@id': SITE + '/#org'},
                      'areaServed': ORG['areaServed'], 'url': SITE + path})
    if faqs:
        graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': text(q), 'acceptedAnswer': {'@type': 'Answer', 'text': text(a)}} for q, a in faqs]})
    if p.get('hero_html'):
        ctas = p['hero_html']
    elif p.get('cta'):                 # optional: one focused call to action plus a proof line under it
        ctas = f'<div class="ctas"><a class="btn" href="{p.get("cta_url", u["contact_url"])}">{p["cta"]} <span>→</span></a></div>'
        if p.get('proof'):
            ctas += f'<p class="proof">{p["proof"]}</p>'
    else:
        ctas = f'<div class="ctas"><a class="btn" href="{u["contact_url"]}">{u["btn1"]} <span>→</span></a><a class="btn ghost" href="{u["projects_url"]}">{u["btn2"]}</a></div>'
    hero = f'''<p class="crumbs"><a href="{"/en/" if lang == "en" else "/"}">{u['start']}</a> / {p["nav_long"]}</p>
<div class="hero"><p class="kick">{p["kicker"]}</p><h1>{p["h1"]}</h1><p class="lead">{p["lead"]}</p>
{ctas}</div>'''
    cta = '''<div class="cta"><h2>Reden wir <span class="out">kurz.</span></h2><p>Erzählen Sie uns, was Ihnen Zeit kostet. Im kostenlosen Erstgespräch zeigen wir, was sich lohnt, und was nicht.</p>
<div class="ctas"><a class="btn" href="/#kontakt">Erstgespräch anfragen <span>→</span></a><a class="btn ghost" href="mailto:contact@dop-agency.com?subject=Erstgespr%C3%A4ch">contact@dop-agency.com</a></div></div>'''
    if lang == 'en':
        cta = '''<div class="cta"><h2>Start small. <span class="out">See it work.</span></h2><p>You don't have to commit to a big project to find out whether we fit. Tell us which task eats your week, and we send you a short written sketch of how we would automate it. Free, no obligation.</p>
<div class="ctas"><a class="btn" href="/en/#kontakt">Send a message <span>→</span></a><a class="btn ghost" href="mailto:contact@dop-agency.com?subject=Workflow%20sketch">contact@dop-agency.com</a></div></div>'''
    return layout(pages, title=p['title'], description=p['description'], path=path, body=hero + p['body'] + cta,
                  schema={'@context': 'https://schema.org', '@graph': graph}, current=p['slug'], lang=lang, alts=alternates(p), script=p.get('script'))


def render_404(pages):
    body = '''<div class="hero"><p class="kick">Fehler 404</p><h1>Seite nicht <span class="out">gefunden.</span></h1>
<p class="lead">Diese Adresse gibt es nicht (mehr). Hier geht es weiter:</p>
<div class="ctas"><a class="btn" href="/">Zur Startseite <span>→</span></a><a class="btn ghost" href="/#kontakt">Kontakt</a></div></div>'''
    return layout(pages, title='Seite nicht gefunden · DOP', description='Diese Seite gibt es nicht.', path='/404',
                  body=body, schema={'@context': 'https://schema.org', '@graph': [ORG]}, robots='noindex')


def home_schema():
    return {'@context': 'https://schema.org', '@graph': [ORG, {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'DOP',
            'inLanguage': ['de', 'en'], 'publisher': {'@id': SITE + '/#org'}}]}


def sitemap(pages, lastmod):
    home = [('de', '/'), ('en', '/en/')]
    urls = [('/', '1.0', home), ('/en/', '0.8', home)] + [(f'/{p["path"]}/', '0.9', alternates(p)) for p in pages]
    alt = lambda a: ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{h}"/>' for l, h in a)
    items = ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{lastmod}</lastmod><priority>{pr}</priority>{alt(a)}</url>' for u, pr, a in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{items}</urlset>\n'


ROBOTS = f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n'


def llms_txt(pages):
    """/llms.txt (llmstxt.org): a short, plain map of the site for AI assistants. Facts only, taken from the pages."""
    def items(ps): return '\n'.join(f'- [{text(p["nav_long"])}]({SITE}/{p["path"]}/): {p["description"]}' for p in ps)
    de = [p for p in pages if p['lang'] == 'de']; en = [p for p in pages if p['lang'] == 'en']
    guides = [p for p in de if p['slug'].startswith('ratgeber')]; refs = [p for p in de if p['slug'].startswith('referenz')]
    rest = [p for p in de if p not in guides and p not in refs]
    return f"""# DOP

> DOP is a small studio in Berlin, Germany, for websites, n8n automation and AI agents. It is led by A. Adi (Aminhassan Akbarabadi), who also runs ImmoCare4U, his own short-term rental business in Berlin. Languages: German, English, Persian.

- Work: websites and web apps, n8n workflows, AI chatbots and agents, Smoobu automation for holiday lets, white-label work for other agencies
- Terms: fixed price per project after a free first call, half at the start and half on delivery
- Contact: contact@dop-agency.com or the form at {SITE}/#kontakt (German) and {SITE}/en/#kontakt (English)
- Projects: ImmoCare4U (own business), AORA (web app), VANA Management (website), lawyer Ali Erkan (website in three languages), Maxim Café Bar (packaging), Goodtime Coffee (branding), Omid Mouazzen (personal branding)

## English pages

- [Home]({SITE}/en/): what DOP does, projects, contact
{items(en)}

## Leistungen (German)

- [Startseite]({SITE}/): Überblick, Projekte, Rechner, Kontakt
{items(rest)}

## Referenzen (German)

{items(refs)}

## Ratgeber (German)

{items(guides)}

## Optional

- [Impressum]({SITE}/impressum.html)
- [Datenschutz]({SITE}/datenschutz.html)
"""
