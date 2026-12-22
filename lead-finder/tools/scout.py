#!/usr/bin/env python3
"""scout.py - checks candidate companies on their OWN public website, for the DOP planners.

Usage:  python3 scout.py domain1 domain2 ...      (or one domain per line on stdin)
Prints one JSON line per company: published addresses (with the page), legal name and company
number (checked at Companies House / CRO), and real sentences from the site that show manual work.

Rules built in: only the domains you name, at most 8 pages each, robots.txt respected, no guessed
addresses, no free-mail, sites that refuse marketing mail are flagged. It stores and sends nothing.
It is a reading aid for companies a planner picked one by one, not a list builder: before storing, the planner
opens the page in `emails` and confirms that the address is published there for contact. Do not feed it sites whose terms forbid automated access.
"""
import concurrent.futures as cf, html, json, re, sys, time, urllib.parse as up, urllib.request as ur
import urllib.robotparser as rp

UA = 'Mozilla/5.0 (compatible; dop-scout/1.0)'
PAGES = 8
FREE = re.compile(r'@(gmail|googlemail|yahoo|hotmail|outlook|live|icloud|aol|msn|btinternet|proton|gmx|web)\.', re.I)
LINK = re.compile(r'(contact|about|owner|landlord|let-|list-|letting|manage|homeowner|partner|join|terms|privacy|team|service|legal|faq)', re.I)
PAIN = {
    'owner reports': r'(owner|landlord)[^.]{0,80}(statement|report)|(monthly|quarterly|itemi[sz]ed|detailed)[^.]{0,30}(statement|report)',
    'enquiry form': r'(fill (in|out)|complete)[^.]{0,40}(form)|rental (estimate|projection|appraisal)|free (valuation|appraisal|estimate)|income (estimate|projection)',
    'housekeeping': r'(housekeep|clean(er|ing)|changeover|turnover|linen|laundry|inspect)[^.]{0,90}(team|every|each|between|coordinate|arrange|manage|check)',
    'maintenance': r'(maintenance|repair|contractor|trades)[^.]{0,80}(arrange|coordinate|team|request|report|manage|24)',
    'manual replies': r'(within|in) (24|48|one|two|\d+) (hours|business|working)|(get back to you|be in touch|call you back)',
    'channels': r'(airbnb)[^.]{0,80}(booking\.com|vrbo|expedia)|(vrbo)[^.]{0,80}(airbnb|booking\.com)',
    'recruiting owners': r'(list|let) your (property|home|cottage|holiday)|(property|home) ?owners?[^.]{0,40}(join|partner|looking)',
    'hiring': r'(we.re|we are|now) hiring|join our team|current vacancies',
}
PMS = ['guesty', 'hostaway', 'lodgify', 'smoobu', 'escapia', 'streamline', 'ownerrez', 'hostfully', 'supercontrol', 'avantio', 'rentals united',
       'bookster', 'anytime booking', 'liverez', 'barefoot', 'ciirus', 'hospitable', 'beyond pricing', 'pricelabs', 'track pulse', 'propertyware', 'appfolio', 'buildium']
CHAIN = re.compile(r'(franchise|awaze|sykes|vacasa|casago|evolve vacation|part of the [A-Z]\w+ (group|family)|member of the travel chapter|travel chapter|forge holiday)', re.I)
NOMARK = re.compile(r'(no|not)[^.]{0,40}(unsolicited|marketing|sales)[^.]{0,30}(e-?mail|enquir|call|approach)|do not (send|contact)[^.]{0,40}(marketing|sales)|will not (give|sell|transfer)[^.]{0,50}addresses[^.]{0,40}(maintained|this (web)?site)', re.I)


def get(url, limit=1500000, timeout=9):
    r = ur.urlopen(ur.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en'}), timeout=timeout)
    if 'html' not in (r.headers.get('content-type') or 'html') and 'json' not in (r.headers.get('content-type') or ''):
        return r.geturl(), ''
    return r.geturl(), r.read(limit).decode('utf8', 'ignore')


def cf_mail(h):
    b = bytes.fromhex(h)
    return ''.join(chr(c ^ b[0]) for c in b[1:])


def text(h):
    h = re.sub(r'<(script|style|svg|noscript)[\s\S]*?</\1>', ' ', h)
    h = re.sub(r'</(p|div|li|h\d|td|section|span|a|br)>|<br ?/?>', ' . ', h)
    return re.sub(r'\s+', ' ', re.sub(r'(\s*\.\s*){2,}', '. ', html.unescape(re.sub(r'<[^>]+>', ' ', h))))


def base(host):
    p = host.lower().split(':')[0].removeprefix('www.').split('.')
    return '.'.join(p[-3:] if len(p) > 2 and p[-2] in ('co', 'com', 'org', 'ltd') else p[-2:])


def companies_house(num):
    try:
        _, h = get('https://find-and-update.company-information.service.gov.uk/company/' + num)
        n = re.search(r'class="heading-xlarge"[^>]*>([^<]+)', h); s = re.search(r'id="company-status"[^>]*>\s*([^<]+)', h)
        t = re.search(r'id="company-type"[^>]*>\s*([^<]+)', h)
        return {'number': num, 'name': html.unescape(n.group(1)).strip() if n else None, 'status': s.group(1).strip() if s else None, 'type': t.group(1).strip() if t else None}
    except Exception as e:
        return {'number': num, 'error': str(e)[:60]}


def ch_search(name):
    """Finds the register entry by the exact legal name printed on the site."""
    try:
        _, h = get('https://find-and-update.company-information.service.gov.uk/search/companies?q=' + up.quote(name))
        norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower().replace('limited', 'ltd'))
        for num, t in re.findall(r'href="/company/([A-Z0-9]{8})"[^>]*>([\s\S]*?)</a>', h)[:8]:
            if norm(html.unescape(re.sub(r'<[^>]+>', '', t))) == norm(name):
                return companies_house(num)
    except Exception:
        pass
    return None


def cro(name=None, num=None):
    """Irish register (CRO open data). By number, or by the exact legal name printed on the site."""
    norm = lambda x: re.sub(r'[^a-z0-9]', '', (x or '').lower().replace('limited', 'ltd'))
    u = 'https://opendata.cro.ie/api/3/action/datastore_search?limit=20&resource_id=3fef41bc-b8f4-4b10-8434-ce51c29b1bba'
    qs = ['&filters=' + up.quote(json.dumps({'company_num': int(num)}))] if num else ['&q=' + up.quote(q) for q in dict.fromkeys((name, re.sub(r'\b([A-Z])\.? ([A-Z])\b', r'\1\2', name).replace('Ltd', 'Limited')))]
    for q in qs:
        try:
            for r in json.loads(get(u + q)[1])['result']['records']:
                if num or norm(r.get('company_name')) == norm(name):
                    return {'number': r.get('company_num'), 'name': r.get('company_name'), 'status': (r.get('company_status') or '').strip(), 'type': r.get('company_type')}
        except Exception:
            pass
    return None


def has_mx(dom):
    """False only if DNS says clearly that the domain takes no mail (these bounce)."""
    try:
        d = json.loads(get('https://dns.google/resolve?type=MX&name=' + dom, 20000)[1])
        return bool(d.get('Answer')) if d.get('Status') in (0, 3) else None
    except Exception:
        return None


def scout(dom):
    dom = re.sub(r'^https?://', '', dom.strip()).split('/')[0]
    out = {'domain': base(dom)}
    robots = rp.RobotFileParser(); robots.parse([])
    try:
        robots.parse(get('https://%s/robots.txt' % dom, 100000)[1].splitlines())
    except Exception:
        pass
    home = None
    for u in ('https://' + dom + '/', 'https://www.' + dom.removeprefix('www.') + '/', 'http://' + dom + '/'):
        try:
            if not robots.can_fetch(UA, u):
                return {**out, 'skip': 'robots.txt'}
            home = get(u); break
        except Exception as e:
            err = str(e)[:80]
    if not home or not home[1]:
        return {**out, 'skip': 'unreachable: ' + (err if not home else 'empty')}
    root = home[0]; own = base(up.urlparse(root).netloc); out['domain'] = own
    links = []
    for l in re.findall(r'href=["\']([^"\'#]+)', home[1]):
        l = up.urljoin(root, html.unescape(l)).split('?')[0]
        if base(up.urlparse(l).netloc) == own and LINK.search(up.urlparse(l).path) and not re.search(r'\.(pdf|jpe?g|png|css|js|webp|svg|xml|json|ico)$|/(feed|wp-json|blog|news)', l) and l not in links:
            links.append(l)
    rank = lambda l: (0 if re.search('contact', l) else 1 if re.search('owner|landlord|let-|list-|manag|homeowner', l) else 2 if re.search('about|team', l) else 3 if re.search('privacy|terms|legal', l) else 4, len(l))
    cand = sorted(links, key=rank); chosen = []
    for r, n in ((0, 1), (1, 3), (2, 1), (3, 2), (4, 1)):
        chosen += [l for l in cand if rank(l)[0] == r][:n]
    pages = [home]
    for l in chosen[:PAGES - 1]:
        if robots.can_fetch(UA, l):
            try:
                pages.append(get(l))
            except Exception:
                pass
            time.sleep(0.3)
    mails, pains, nums, names, alltext = {}, {}, [], {}, ''
    for u, h in pages:
        raw = html.unescape(h)
        found = re.findall(r'mailto:([^"\'?>\s]+)', raw) + [cf_mail(x) for x in re.findall(r'data-cfemail="([0-9a-f]+)"', h)]
        t = text(h); alltext += ' ' + t
        found += re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', t)
        for m in found:
            m = up.unquote(m).lower().strip(' .')
            if re.fullmatch(r'[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}', m) and base(m.split('@')[1]) == own and not FREE.search(m):
                mails.setdefault(m, u)
        for s in re.split(r'(?<=[.!?])\s+', t):
            if 30 < len(s) < 330:
                for k, rx in PAIN.items():
                    if len(pains.get(k, [])) < 2 and re.search(rx, s, re.I) and s not in [p[0] for v in pains.values() for p in v]:
                        pains.setdefault(k, []).append((s[:300], up.urlparse(u).path))
        nums += re.findall(r'(?:compan(?:y|ies)|registered|registration|reg)[^.<>\d]{0,60}?(?:no|number|nr|num|in england|in scotland|wales|ireland|:)[^\d]{0,25}((?:SC|NI|OC|SO)?\d{5,8})\b', t, re.I)
        for n in re.findall(r"\b((?:[A-Z][\w&'’-]*\.? ){1,6}(?:Ltd|Limited|LLP|LLC|L\.L\.C\.|Inc|Incorporated|DAC))\b", t):
            n = re.sub(r'^(?:(?:The|Copyright|By|At|With|And|To|Of|For|From|Our|We|In|All Rights Reserved|Privacy|Policy|Terms|Contact|Us|About) )+(?=[A-Z]\w+ )', '', n)
            names[n] = names.get(n, 0) + 1
    names = sorted(names, key=lambda n: -names[n])[:4]
    ie = own.endswith('.ie') or bool(re.search(r'\bCo\.? (Kerry|Galway|Cork|Donegal|Clare|Wicklow|Dublin|Mayo|Sligo|Waterford|Wexford)\b|\+353', alltext))
    gb = own.endswith('.uk') or bool(re.search(r'companies house|England (and|&) Wales|registered in Scotland|\+44|\b[A-Z]{1,2}\d{1,2}[A-Z]? \d[A-Z]{2}\b', alltext, re.I))
    reg = None
    if ie and not own.endswith('.uk'):
        out['country'] = 'IE'
        reg = next((r for r in [cro(num=n) for n in dict.fromkeys(nums[:2]) if n.isdigit()] + [cro(name=n) for n in names[:3] if re.search(r'(Ltd|Limited|DAC)$', n)] if r), None)
    elif gb:
        out['country'] = 'GB'
        for n in list(dict.fromkeys(x.upper().zfill(8) if x.isdigit() else x.upper() for x in nums))[:3]:
            r = companies_house(n)
            if r.get('name'):
                reg = r; break
        if not reg:
            for n in [n for n in names if re.search(r'(Ltd|Limited|LLP)$', n)][:2]:
                reg = ch_search(n)
                if reg:
                    break
    else:
        out['country'] = 'US?'
        st = re.search(r'\b(A[KLRZ]|C[AOT]|DE|FL|GA|HI|I[ADLN]|K[SY]|LA|M[ADEINOST]|N[CDEHJMVY]|O[HKR]|PA|RI|S[CD]|T[NX]|UT|V[AT]|W[AIVY]) \d{5}\b', alltext)
        out['state'] = st.group(1) if st else None
    t0 = re.search(r'<title[^>]*>([^<]*)', home[1])
    units = re.findall(r'\b(\d[\d,]{0,5}\+?) (?:\w+ ){0,3}(?:propert|cottages|homes|rentals|apartments|condos|units|villas|cabins)', alltext)
    out.update(title=html.unescape(t0.group(1)).strip()[:90] if t0 else None, emails=mails, names=names, register=reg,
               units=list(dict.fromkeys(units))[:6], pms=[p for p in PMS if p in alltext.lower()], pains=pains,
               chain=(CHAIN.search(alltext) or [None])[0], no_marketing=(lambda m: alltext[max(0, m.start() - 60):m.end() + 60] if m else None)(NOMARK.search(alltext)), pages=len(pages))
    if not mails:
        out['skip'] = 'no address on own domain'
    else:
        out['mx'] = has_mx(next(iter(mails)).split('@')[1])
        if out['mx'] is False:
            out['skip'] = 'domain takes no mail (no MX)'
    return out


if __name__ == '__main__':
    doms = list(dict.fromkeys(sys.argv[1:] or [l.strip() for l in sys.stdin if l.strip()]))
    ex = cf.ThreadPoolExecutor(12)
    fs = {ex.submit(scout, d): d for d in doms}
    try:
        for f in cf.as_completed(fs, timeout=110):
            try:
                print(json.dumps(f.result(), ensure_ascii=False), flush=True)
            except Exception as e:
                print(json.dumps({'domain': fs[f], 'skip': 'error ' + str(e)[:80]}), flush=True)
    except cf.TimeoutError:
        print(json.dumps({'timeout': [fs[f] for f in fs if not f.done()]}), flush=True)
    sys.stdout.flush()
    import os; os._exit(0)
