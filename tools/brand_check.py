#!/usr/bin/env python3
"""Brand gate for DOP: runs in every site build and by hand on any draft before it is published.

usage: python3 tools/brand_check.py <file or folder> [...]      (html, md, txt; no argument = the whole site in docs/)
Exit code 1 = do not publish. The rules in words are in BRAND.md.
"""
import hashlib, html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = 'b80465379cbddc9e'   # sha256 of docs/assets/dop-logo.svg
# (name, pattern, why) – checked in the visible text
TEXT_RULES = [
    ('price', r'(?:\d[\d.,]*\s?(?:€|EUR\b|Euro\b|\$|£|USD\b|GBP\b))|(?:[€$£]\s?\d)', 'no prices: the owner sets them after scoping'),
    ('invented proof', r'\b(?:über|mehr als|more than|over)\s+\d[\d.]*\+?\s+(?:zufriedene\w*\s+)?(?:Kunden|Projekte|clients|customers|projects)\b|\d+\+\s*(?:Kunden|Projekte|clients|projects)', 'no client or project counts'),
    ('superlative', r'\b(?:Marktführer|marktführend|führende\w* Agentur|Nr\. ?1|Nummer 1|beste\w* Agentur|market leader|leading agency|best agency|world[- ]class|award[- ]winning|preisgekrönt)\b', 'no superlatives (§ 5 UWG)'),
    ('guarantee', r'\b(?:garantier(?:t|en)|Garantie auf|guaranteed?|100 ?% (?:sicher|DSGVO|GDPR|secure))\b', 'no guarantees'),
    ('team size', r'\b(?:unser|our) (?:Team aus|team of) \d+|\d+ (?:Entwickler|Mitarbeiter:?innen|developers) (?:bei|at) (?:uns|DOP)', 'no invented team size'),
    ('package', r'\b(?:Basic|Starter|Premium|Pro)[- ](?:Paket|Package|Plan)\b', 'no packages (owner decision)'),
    ('ImmoCare as client', r'(?:unser(?:en|em)? Kunden? ImmoCare|our client ImmoCare|Kundenprojekt ImmoCare)', 'ImmoCare4U is the owner\'s own business; say so'),
    ('placeholder', r'\b(?:lorem ipsum|TODO|FIXME|XXX)\b|\[(?:Name|Preis|Price|Firma|Company|Zitat|Quote)\]', 'unfinished text'),
    ('tone', r'!{2,}|\b(?:revolutionär|Gamechanger|game[- ]changer|disrupt\w*|skyrocket|next level|unlock the power|Synergie\w*)\b', 'plain and calm, no hype'),
    ('emoji', r'[\U0001F300-\U0001FAFF]', 'no emojis in brand texts'),
]
# lines that may break a rule on purpose: (file name, rule)
ALLOW = {
    ('index.html', 'price'): r'9 Std|30 €|12\.960 €|64\.800 €',       # the calculator's own example numbers
}
PALETTE = {'#f7f7f5', '#0d1014', '#5d6672', '#2f78a3', '#fff', '#2b3138', '#c9ced5'}   # tools/pages.py


def visible(raw, name):
    if not name.endswith('.html'):
        return raw
    raw = re.sub(r'<(script|style)\b[\s\S]*?</\1>', ' ', raw)
    return html.unescape(re.sub(r'<[^>]+>', ' ', raw))


def check(path):
    raw = open(path, encoding='utf-8').read(); name = os.path.basename(path); out = []
    text = visible(raw, name)
    for rule, pat, why in TEXT_RULES:
        for m in re.finditer(pat, text, re.I if rule not in ('placeholder',) else 0):
            ok = ALLOW.get((name, rule))
            if ok and re.search(ok, m.group(0)):
                continue
            ctx = re.sub(r'\s+', ' ', text[max(0, m.start() - 40):m.end() + 30]).strip()
            out.append(f'{os.path.relpath(path, ROOT)}: {rule}: "{ctx}" ({why})')
    return out


def site_rules():
    out = []
    css = re.search(r"CSS = '''(.*?)'''", open(f'{ROOT}/tools/pages.py').read(), re.S).group(1)
    for c in sorted(set(x.lower() for x in re.findall(r'#[0-9a-fA-F]{3,6}\b', css)) - PALETTE):
        out.append(f'tools/pages.py: colour {c} is not in the DOP palette')
    logo = hashlib.sha256(open(f'{ROOT}/docs/assets/dop-logo.svg', 'rb').read()).hexdigest()[:16]
    if logo != LOGO:
        out.append(f'docs/assets/dop-logo.svg changed ({logo}); only with the owner\'s decision')
    return out


def main(args):
    files = []
    for a in args or [f'{ROOT}/docs/index.html', f'{ROOT}/docs/pages']:
        if os.path.isdir(a):
            files += [os.path.join(d, f) for d, _, fs in os.walk(a) for f in sorted(fs) if f.endswith(('.html', '.md', '.txt'))]
        else:
            files.append(a)
    bad = [x for f in files for x in check(f)] + ([] if args else site_rules())
    if bad:
        print(f'BRAND CHECK FAILED ({len(bad)}):\n - ' + '\n - '.join(bad)); return 1
    print(f'brand check passed: {len(files)} files'); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
