#!/usr/bin/env python3
"""
Dope Lead Finder
----------------
Finds new potential customers for web design & automation every day.

1. Picks today's city × niche combinations (rotates through config.yaml).
2. Pulls local businesses from OpenStreetMap (Overpass API, free, worldwide).
3. Checks each business's website: no site, no HTTPS, not mobile-friendly,
   outdated, no online booking / chat → each is a sales opportunity.
4. Scores the leads, drops ones already seen, keeps the best N.
5. Writes CSV + HTML report with a ready-to-send personal message per lead,
   and optionally emails the report (SMTP).

Usage:
    python finder.py                 # normal daily run
    python finder.py --offset 5      # use a different rotation slot (testing)
    python finder.py --no-email
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html
import json
import os
import re
import smtplib
import ssl
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
import yaml
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("LEADS_DATA_DIR", HERE / "data"))
OUT = Path(os.environ.get("LEADS_OUT_DIR", HERE / "output"))
SEEN_FILE = DATA / "seen.json"

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
UA = "Mozilla/5.0 (compatible; LeadFinder/1.0)"
TODAY = dt.date.today()

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
YEAR_RE = re.compile(r"(?:©|&copy;|copyright)\s*(?:\d{4}\s*[-–]\s*)?(\d{4})", re.I)
BAD_EMAIL_PARTS = ("example.", "sentry", "wixpress", "@2x", ".png", ".jpg", ".webp", "domain.")
BOOKING_HINTS = ("calendly", "booking", "termin", "reserv", "doctolib", "treatwell",
                 "opentable", "booksy", "randevu", "shore.com", "fresha", "appointment")
CHAT_HINTS = ("wa.me", "whatsapp", "tawk.to", "intercom", "crisp.chat", "livechat",
              "chatbot", "zendesk", "hubspot", "tidio", "manychat")
OLD_BUILDERS = ("jimdo", "webnode", "weebly", "homepage-baukasten", "page4", "frontpage",
                "dreamweaver", "joomla! 1", "wordpress 4", "wordpress 3")


# ───────────────────────── helpers ─────────────────────────
def load_config() -> dict:
    with open(HERE / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_seen() -> set[str]:
    if SEEN_FILE.exists():
        return set(json.loads(SEEN_FILE.read_text()))
    return set()


def save_seen(seen: set[str]) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    SEEN_FILE.write_text(json.dumps(sorted(seen)))


def todays_combos(cfg: dict, offset: int = 0) -> list[tuple[dict, dict]]:
    """Rotate through every city × niche pair, a few per day, never repeating
    until the whole grid has been covered."""
    cities, niches = cfg["cities"], cfg["niches"]
    grid = [(c, n) for n in niches for c in cities]          # city changes fastest
    per_day = cfg.get("combos_per_day", 3)
    start = ((TODAY.toordinal() + offset) * per_day) % len(grid)
    return [grid[(start + i) % len(grid)] for i in range(per_day)]


def norm_url(u: str | None) -> str | None:
    if not u:
        return None
    u = u.strip().split(";")[0].strip()
    if not u:
        return None
    if not re.match(r"^https?://", u, re.I):
        u = "http://" + u
    return u


def lead_key(name: str, lat: float, lon: float) -> str:
    return f"{name.lower().strip()}|{round(lat, 3)}|{round(lon, 3)}"


# ───────────────────────── 1. find businesses ─────────────────────────
def overpass(tag: str, lat: float, lon: float, radius: int) -> list[dict]:
    k, v = tag.split("=", 1)
    q = f"""
    [out:json][timeout:120];
    nwr["{k}"="{v}"]["name"](around:{radius},{lat},{lon});
    out center tags;
    """
    last_err = None
    for url in OVERPASS_URLS:
        for attempt in range(3):
            try:
                r = requests.post(url, data={"data": q}, headers={"User-Agent": UA}, timeout=150)
                if r.status_code == 200:
                    return r.json().get("elements", [])
                last_err = f"HTTP {r.status_code}"
            except requests.RequestException as e:
                last_err = str(e)
            time.sleep(5 * (attempt + 1))
    print(f"  ! Overpass failed for {tag}: {last_err}", file=sys.stderr)
    return []


def to_business(el: dict, city: dict, niche: dict) -> dict | None:
    t = el.get("tags", {})
    name = t.get("name")
    lat = el.get("lat") or el.get("center", {}).get("lat")
    lon = el.get("lon") or el.get("center", {}).get("lon")
    if not name or lat is None:
        return None
    # skip big chains – they don't buy from small agencies
    if t.get("brand") or t.get("brand:wikidata"):
        return None
    addr = " ".join(x for x in [t.get("addr:street", ""), t.get("addr:housenumber", ""),
                                t.get("addr:postcode", ""), t.get("addr:city", "")] if x).strip()
    return {
        "name": name,
        "niche": niche["label"],
        "city": city["name"],
        "country": city["country"],
        "lang": city.get("lang", "en"),
        "address": addr,
        "phone": t.get("phone") or t.get("contact:phone") or t.get("contact:mobile") or "",
        "email": t.get("email") or t.get("contact:email") or "",
        "website": norm_url(t.get("website") or t.get("contact:website") or t.get("url")),
        "instagram": t.get("contact:instagram") or "",
        "facebook": t.get("contact:facebook") or "",
        "lat": lat, "lon": lon,
        "maps": f"https://www.google.com/maps/search/?api=1&query={requests.utils.quote(name)}%20{lat},{lon}",
    }


# ───────────────────────── 2. audit website ─────────────────────────
def audit(biz: dict) -> dict:
    biz.update(issues=[], opportunities=[], score=0, site_status="")
    url = biz["website"]
    if not url:
        biz["site_status"] = "no website"
        biz["issues"].append("no website")
        biz["opportunities"].append("web")
        biz["score"] += 50
        if biz["phone"] or biz["email"]:
            biz["score"] += 10
        return biz

    try:
        t0 = time.time()
        r = requests.get(url, headers={"User-Agent": UA}, timeout=15, allow_redirects=True)
        load = time.time() - t0
    except requests.exceptions.SSLError:
        biz["site_status"] = "SSL error"
        biz["issues"].append("broken SSL certificate (browser shows 'not secure')")
        biz["opportunities"].append("web")
        biz["score"] += 40
        return biz
    except requests.RequestException:
        biz["site_status"] = "offline"
        biz["issues"].append("website does not load")
        biz["opportunities"].append("web")
        biz["score"] += 45
        return biz

    if r.status_code >= 400:
        biz["site_status"] = f"HTTP {r.status_code}"
        biz["issues"].append(f"website returns an error ({r.status_code})")
        biz["opportunities"].append("web")
        biz["score"] += 40
        return biz

    biz["site_status"] = "online"
    final = r.url
    text = r.text[:600_000]
    low = text.lower()
    soup = BeautifulSoup(text, "html.parser")

    if not final.startswith("https://"):
        biz["issues"].append("no HTTPS")
        biz["score"] += 15
    if not soup.find("meta", attrs={"name": re.compile("viewport", re.I)}):
        biz["issues"].append("not mobile-friendly")
        biz["score"] += 20
    years = [int(y) for y in YEAR_RE.findall(text) if 1995 < int(y) <= TODAY.year]
    if years and max(years) <= TODAY.year - 3:
        biz["issues"].append(f"outdated (© {max(years)})")
        biz["score"] += 15
    gen = soup.find("meta", attrs={"name": re.compile("generator", re.I)})
    gen_s = (gen.get("content", "") if gen else "").lower()
    if any(b in gen_s or b in low[:20000] for b in OLD_BUILDERS):
        biz["issues"].append("old website builder")
        biz["score"] += 10
    if load > 4:
        biz["issues"].append(f"slow ({load:.1f}s)")
        biz["score"] += 10
    if len(soup.get_text(" ", strip=True)) < 300:
        biz["issues"].append("almost no content")
        biz["score"] += 10
    if biz["issues"]:
        biz["opportunities"].append("web")

    if not any(h in low for h in BOOKING_HINTS):
        biz["issues"].append("no online booking")
        biz["score"] += 10
        biz["opportunities"].append("automation")
    if not any(h in low for h in CHAT_HINTS):
        biz["issues"].append("no chat / WhatsApp")
        biz["score"] += 5
        if "automation" not in biz["opportunities"]:
            biz["opportunities"].append("automation")

    if not biz["email"]:
        biz["email"] = find_email(text, final)
    if not biz["instagram"]:
        m = re.search(r"https?://(?:www\.)?instagram\.com/[A-Za-z0-9_.]+", text)
        biz["instagram"] = m.group(0) if m else ""
    if biz["email"] or biz["phone"]:
        biz["score"] += 10
    return biz


def clean_emails(text: str, domain: str) -> list[str]:
    found = []
    for e in EMAIL_RE.findall(text):
        e = e.lower().strip(".")
        if any(b in e for b in BAD_EMAIL_PARTS) or e in found:
            continue
        found.append(e)
    # prefer addresses on the company's own domain
    found.sort(key=lambda e: (domain not in e, len(e)))
    return found


def find_email(text: str, base: str) -> str:
    domain = urlparse(base).netloc.replace("www.", "")
    emails = clean_emails(text, domain)
    if emails:
        return emails[0]
    for path in ("kontakt", "contact", "impressum", "iletisim", "about"):
        try:
            r = requests.get(urljoin(base + "/", path), headers={"User-Agent": UA}, timeout=10)
            if r.ok:
                emails = clean_emails(r.text[:300_000], domain)
                if emails:
                    return emails[0]
        except requests.RequestException:
            pass
    return ""


# ───────────────────────── 3. outreach message ─────────────────────────
TEMPLATES = {
    "en": {
        "web_none": "Hi {name} team,\n\nI was looking for {niche_l} in {city} and found you on the map — but there is no website I could visit. Most customers today check a business online before they call or walk in.\n\nAt {company} we build {offer_web}, usually live within 2 weeks. {auto_line}\n\nWould a short 10-minute call this week work for you? I can show you a free draft of what your site could look like.\n\nBest regards,\n{sender}\n{company} · {site}",
        "web_fix": "Hi {name} team,\n\nI took a quick look at your website and noticed a few things that probably cost you customers: {issues}.\n\nAt {company} we build {offer_web}. {auto_line}\n\nWould you be open to a free 10-minute review where I show you what I'd improve?\n\nBest regards,\n{sender}\n{company} · {site}",
        "auto": "We also set up {offer_automation} so you spend less time on the phone and lose fewer bookings.",
    },
    "de": {
        "web_none": "Hallo liebes Team von {name},\n\nich habe nach {niche_l} in {city} gesucht und Sie auf der Karte gefunden – aber keine Website. Die meisten Kunden informieren sich heute online, bevor sie anrufen oder vorbeikommen.\n\nBei {company} erstellen wir moderne, schnelle Websites, die Kunden gewinnen – meist in 2 Wochen online. {auto_line}\n\nHätten Sie diese Woche 10 Minuten für ein kurzes Gespräch? Ich zeige Ihnen gern einen kostenlosen Entwurf.\n\nViele Grüße\n{sender}\n{company} · {site}",
        "web_fix": "Hallo liebes Team von {name},\n\nich habe mir kurz Ihre Website angesehen und ein paar Punkte bemerkt, die Sie wahrscheinlich Kunden kosten: {issues}.\n\nBei {company} erstellen wir moderne, schnelle Websites. {auto_line}\n\nHätten Sie Interesse an einem kostenlosen 10-Minuten-Check, bei dem ich Ihnen zeige, was ich verbessern würde?\n\nViele Grüße\n{sender}\n{company} · {site}",
        "auto": "Außerdem automatisieren wir Abläufe wie Online-Terminbuchung, WhatsApp-/Chat-Bot und automatische Antworten – weniger Telefon, weniger verlorene Anfragen.",
    },
    "tr": {
        "web_none": "Merhaba {name} ekibi,\n\n{city} bölgesinde {niche_l} ararken sizi haritada buldum, ancak bir web siteniz yok. Müşterilerin çoğu bugün aramadan veya gelmeden önce işletmeyi internetten kontrol ediyor.\n\n{company} olarak müşteri kazandıran modern ve hızlı web siteleri yapıyoruz – genelde 2 hafta içinde yayında. {auto_line}\n\nBu hafta 10 dakikalık kısa bir görüşme yapabilir miyiz? Size ücretsiz bir taslak gösterebilirim.\n\nSaygılarımla,\n{sender}\n{company} · {site}",
        "web_fix": "Merhaba {name} ekibi,\n\nWeb sitenize kısaca baktım ve muhtemelen size müşteri kaybettiren birkaç nokta fark ettim: {issues}.\n\n{company} olarak modern ve hızlı web siteleri yapıyoruz. {auto_line}\n\nNeleri iyileştirebileceğimi göstereceğim ücretsiz 10 dakikalık bir incelemeye ne dersiniz?\n\nSaygılarımla,\n{sender}\n{company} · {site}",
        "auto": "Ayrıca online randevu, WhatsApp/chat bot ve otomatik yanıt gibi süreçleri otomatikleştiriyoruz – daha az telefon, daha az kaçan müşteri.",
    },
}


def write_message(biz: dict, cfg: dict) -> str:
    t = TEMPLATES.get(biz["lang"], TEMPLATES["en"])
    c = cfg["company"]
    key = "web_none" if biz["site_status"] == "no website" else "web_fix"
    issues = [i for i in biz["issues"] if not i.startswith("no online") and not i.startswith("no chat")]
    if not issues:          # site is fine → pitch automation only
        issues = [i for i in biz["issues"]] or ["no online booking"]
    return t[key].format(
        name=biz["name"], city=biz["city"], niche_l=biz["niche"].lower(),
        issues=", ".join(issues), company=c["name"], site=c["website"], sender=c["sender_name"],
        offer_web=c["offer_web"], auto_line=t["auto"].format(offer_automation=c["offer_automation"]),
    )


# ───────────────────────── 4. output ─────────────────────────
FIELDS = ["score", "name", "niche", "city", "country", "phone", "email", "website", "site_status",
          "issues", "opportunities", "instagram", "facebook", "address", "maps", "message"]


def write_csv(leads: list[dict], path: Path) -> None:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for l in leads:
            w.writerow({**l, "issues": "; ".join(l["issues"]), "opportunities": ", ".join(l["opportunities"])})


def write_html(leads: list[dict], combos, path: Path, cfg: dict) -> str:
    e = html.escape
    rows = []
    for i, l in enumerate(leads, 1):
        contact = "<br>".join(x for x in [
            f'📞 <a href="tel:{e(l["phone"])}">{e(l["phone"])}</a>' if l["phone"] else "",
            f'✉️ <a href="mailto:{e(l["email"])}">{e(l["email"])}</a>' if l["email"] else "",
            f'🌐 <a href="{e(l["website"])}">{e(urlparse(l["website"]).netloc)}</a>' if l["website"] else "",
            f'📷 <a href="{e(l["instagram"])}">Instagram</a>' if l["instagram"] else "",
            f'📍 <a href="{e(l["maps"])}">Maps</a>',
        ] if x)
        rows.append(f"""
        <tr><td><b>{i}</b><br><span class="s">{l['score']}</span></td>
        <td><b>{e(l['name'])}</b><br><small>{e(l['niche'])} · {e(l['city'])}, {e(l['country'])}</small></td>
        <td>{contact}</td>
        <td>{''.join(f'<span class="tag">{e(x)}</span>' for x in l['issues'])}</td>
        <td><details><summary>Show message</summary><pre>{e(l['message'])}</pre></details></td></tr>""")
    searched = ", ".join(f"{n['label']} in {c['name']}" for c, n in combos)
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{e(cfg['company']['name'])} leads {TODAY}</title>
<style>body{{font-family:system-ui,sans-serif;margin:24px;color:#111}}table{{border-collapse:collapse;width:100%}}
td{{border-bottom:1px solid #ddd;padding:10px;vertical-align:top;font-size:14px}}
.s{{background:#111;color:#fff;border-radius:10px;padding:1px 7px;font-size:12px}}
.tag{{display:inline-block;background:#fde8e8;color:#9b1c1c;border-radius:6px;padding:2px 6px;margin:2px;font-size:12px}}
pre{{white-space:pre-wrap;font-family:inherit;background:#f6f6f6;padding:10px;border-radius:8px}}</style></head>
<body><h2>🎯 {len(leads)} new leads · {TODAY}</h2><p>Searched today: {e(searched)}</p>
<table>{''.join(rows) or '<tr><td>No new leads today.</td></tr>'}</table></body></html>"""
    path.write_text(doc, encoding="utf-8")
    return doc


def send_email(html_doc: str, csv_path: Path, n: int, cfg: dict) -> None:
    host, user, pw, to = (os.environ.get(k) for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASS", "REPORT_TO"))
    if not (host and user and pw and to):
        print("  (email not configured – skipping)")
        return
    msg = EmailMessage()
    msg["Subject"] = f"🎯 {n} new leads for {cfg['company']['name']} – {TODAY}"
    msg["From"] = user
    msg["To"] = to
    msg.set_content(f"{n} new leads. Open the HTML part or the attached CSV.")
    msg.add_alternative(html_doc, subtype="html")
    msg.add_attachment(csv_path.read_bytes(), maintype="text", subtype="csv", filename=csv_path.name)
    port = int(os.environ.get("SMTP_PORT", "465"))
    ctx = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=ctx) as s:
            s.login(user, pw)
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, port) as s:
            s.starttls(context=ctx)
            s.login(user, pw)
            s.send_message(msg)
    print(f"  ✉ report sent to {to}")


# ───────────────────────── main ─────────────────────────
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offset", type=int, default=0, help="shift the daily rotation")
    ap.add_argument("--no-email", action="store_true")
    args = ap.parse_args()

    cfg = load_config()
    seen = load_seen()
    combos = todays_combos(cfg, args.offset)
    print(f"Lead Finder {TODAY} – {len(seen)} leads seen before")

    candidates: dict[str, dict] = {}
    for city, niche in combos:
        print(f"→ {niche['label']} in {city['name']}")
        for el in overpass(niche["tag"], city["lat"], city["lon"], cfg.get("radius_m", 7000)):
            b = to_business(el, city, niche)
            if not b:
                continue
            k = lead_key(b["name"], b["lat"], b["lon"])
            if k not in seen and k not in candidates:
                b["key"] = k
                candidates[k] = b
        time.sleep(2)   # be polite to the free API
    print(f"  {len(candidates)} new businesses found, auditing websites…")

    with ThreadPoolExecutor(max_workers=12) as ex:
        audited = list(ex.map(audit, candidates.values()))

    # keep only real opportunities that we can actually contact
    leads = [b for b in audited if b["score"] >= 25 and (b["phone"] or b["email"] or b["website"] or b["instagram"])]
    leads.sort(key=lambda b: b["score"], reverse=True)
    leads = leads[: cfg.get("daily_limit", 25)]
    for b in leads:
        b["message"] = write_message(b, cfg)

    if not leads:
        print("No new leads in today's markets – nothing to report.")
        return

    OUT.mkdir(parents=True, exist_ok=True)
    csv_path = OUT / f"leads-{TODAY}.csv"
    write_csv(leads, csv_path)
    doc = write_html(leads, combos, OUT / f"leads-{TODAY}.html", cfg)

    # only mark the leads we delivered as seen – the rest can show up another day
    seen.update(b["key"] for b in leads)
    save_seen(seen)
    print(f"✓ {len(leads)} leads → {csv_path}")

    if not args.no_email:
        send_email(doc, csv_path, len(leads), cfg)


if __name__ == "__main__":
    main()
