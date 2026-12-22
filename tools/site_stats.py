#!/usr/bin/env python3
"""Page views, website checks and requests of dop-agency.com (cookie-free counts from the Worker, dataset dop_site).

usage: python3 tools/site_stats.py [days, default 7]     The proxy adds the Cloudflare login; no secret needed here.
Analytics Engine keeps 3 months. Bots that say so are not counted; bots that pretend to be a browser are.
"""
import json, subprocess, sys
ACC = '7c999ab495ee1da3ae7b4d3fce3e22e1'; days = int(sys.argv[1]) if len(sys.argv) > 1 else 7
def q(sql):
    r = subprocess.run(['curl', '-s', '-m', '30', '-X', 'POST', '-H', 'Authorization: Bearer proxy-injected', '--data-binary', sql,
                        f'https://api.cloudflare.com/client/v4/accounts/{ACC}/analytics_engine/sql'], capture_output=True, text=True).stdout
    try: return json.loads(r)['data']
    except Exception: sys.exit('no answer: ' + r[:300])
W = f"FROM dop_site WHERE timestamp > NOW() - INTERVAL '{days}' DAY"
for title, sql in [
    ('events', f"SELECT blob1 AS name, SUM(_sample_interval) AS n {W} GROUP BY name ORDER BY n DESC"),
    ('pages', f"SELECT blob2 AS name, SUM(_sample_interval) AS n {W} AND blob1 = 'view' GROUP BY name ORDER BY n DESC LIMIT 30"),
    ('coming from', f"SELECT blob4 AS name, SUM(_sample_interval) AS n {W} AND blob1 = 'view' AND blob4 != 'intern' GROUP BY name ORDER BY n DESC LIMIT 15"),
    ('device', f"SELECT blob5 AS name, SUM(_sample_interval) AS n {W} AND blob1 = 'view' GROUP BY name ORDER BY n DESC")]:
    print(f'== {title} (last {days} days)')
    for r in q(sql): print(f"{int(float(r['n'])):6}  {r['name'] or '(direct)'}")
