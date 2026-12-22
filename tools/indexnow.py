#!/usr/bin/env python3
"""Tell Bing, Yandex, Seznam and others (IndexNow) about new or changed pages. Run after a deploy.

python3 tools/indexnow.py            all pages of the live sitemap
python3 tools/indexnow.py /a/ /b/    only these pages
The key is public by design: it is served at https://dop-agency.com/<KEY>.txt and only proves that the list comes from this site.
Google does not take part; it reads the sitemap (Search Console)."""
import json, re, sys, urllib.request
SITE, KEY = 'https://dop-agency.com', '8d5203fd5509a62af4bfe1fd48bd1af4'

def get(url, data=None):
    r = urllib.request.Request(url, data, {'content-type': 'application/json; charset=utf-8', 'user-agent': 'DOP-indexnow/1.0'})
    with urllib.request.urlopen(r, timeout=20) as a: return a.status, a.read().decode()

if __name__ == '__main__':
    urls = [SITE + p for p in sys.argv[1:]] or re.findall(r'<loc>([^<]+)</loc>', get(SITE + '/sitemap.xml')[1])
    if get(f'{SITE}/{KEY}.txt')[1].strip() != KEY: sys.exit('key file is not live: deploy first')
    bad = [u for u in urls if get(u)[0] != 200]          # a missing page raises HTTPError and stops here
    if bad: sys.exit(f'not live: {bad}')
    status, _ = get('https://api.indexnow.org/indexnow', json.dumps(
        {'host': 'dop-agency.com', 'key': KEY, 'keyLocation': f'{SITE}/{KEY}.txt', 'urlList': urls}).encode())
    print(f'IndexNow: {len(urls)} pages sent, status {status}')
