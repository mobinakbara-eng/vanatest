// Website check (/website-check/ and /en/website-check/): sends the typed address to /api/check on this site
// and writes the answer as plain text nodes. No storage, no other hosts (SECURITY.md 2).
const $ = s => document.querySelector(s);
const EN = document.documentElement.lang === 'en';
const t = (de, en) => EN ? en : de;
const form = $('#check'), input = $('#c-url'), btn = form.querySelector('button'), msg = $('#c-msg'), out = $('#c-out');
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };

const ERR = {
  url: t('Diese Adresse konnten wir nicht lesen. Bitte so eingeben: ihre-firma.de', 'We could not read this address. Please type it like this: your-company.com'),
  status: t('Die Website hat unsere Anfrage abgelehnt oder einen Fehler gemeldet. Viele Seiten sperren automatische Aufrufe; das ist kein Mangel. Wir sehen sie uns gern von Hand an.', 'The website refused our request or returned an error. Many sites block automated visits; that is not a fault. We are happy to look at it by hand.'),
  type: t('Unter dieser Adresse kam keine normale Webseite zurück.', 'This address did not return a normal web page.'),
  redirect: t('Die Adresse leitet an ein Ziel weiter, das wir nicht prüfen können.', 'The address redirects to a target we cannot check.'),
  slow: t('Die Startseite hat länger als 8 Sekunden gebraucht. Das ist auch für Besucher zu lang.', 'The home page took longer than 8 seconds. That is too long for visitors as well.'),
  down: t('Die Website war gerade nicht erreichbar. Stimmt die Adresse?', 'The website could not be reached just now. Is the address correct?'),
  busy: t('Das waren viele Prüfungen hintereinander. Bitte in einer Minute noch einmal versuchen.', 'That was a lot of checks in a row. Please try again in a minute.'),
};
const FAIL = t('Der Check klappt gerade nicht. Schreiben Sie uns kurz, dann prüfen wir die Seite von Hand.', 'The check is not working right now. Send us a short message and we will look at the site by hand.');

function rows(d) {                    // [state, title, explanation]; state: ok | tip | info
  const r = [], add = (ok, a, b, c) => r.push([ok ? 'ok' : 'tip', a, ok ? b : c]);
  const s = Math.max(0.1, d.ttfb / 1000).toLocaleString(EN ? 'en-GB' : 'de-DE', { maximumFractionDigits: 1 });
  add(d.ttfb < 1000, t('Antwortzeit', 'Response time'), t(`Der Server hat nach ${s} Sekunden geantwortet. Das ist zügig.`, `The server answered after ${s} seconds. That is quick.`),
    t(`Der Server hat erst nach ${s} Sekunden geantwortet. In dieser Zeit sieht der Besucher nichts.`, `The server took ${s} seconds to answer. Visitors see nothing during that time.`));
  add(d.https, t('Verschlüsselung', 'Encryption'), t('Die Seite läuft über https.', 'The site runs on https.'), t('Die Seite läuft ohne https. Browser zeigen dann „Nicht sicher“ an.', 'The site runs without https. Browsers then show “Not secure”.'));
  add(d.viewport, t('Handy', 'Mobile'), t('Die Seite ist für Handys eingerichtet.', 'The page is set up for phones.'), t('Die Angabe für Handy-Bildschirme fehlt. Die Seite erscheint dort meist winzig.', 'The setting for phone screens is missing. The page usually looks tiny there.'));
  add(d.title >= 15 && d.title <= 70 && d.desc, t('Google-Eintrag', 'Search listing'), t('Titel und Beschreibung sind da.', 'Title and description are in place.'),
    !d.desc ? t('Es fehlt eine Beschreibung. Google sucht sich dann selbst einen Text aus.', 'There is no description, so Google picks a text by itself.') : t(`Der Seitentitel hat ${d.title} Zeichen. Gut lesbar sind etwa 15 bis 70.`, `The page title has ${d.title} characters. About 15 to 70 read well.`));
  add(d.schema, t('Daten für Suchmaschinen und KI', 'Data for search engines and AI'), t('Strukturierte Daten sind vorhanden.', 'Structured data is present.'), t('Keine strukturierten Daten gefunden. Damit erklärt man Google und KI-Suchen eindeutig, wer Sie sind.', 'No structured data found. It tells Google and AI search clearly who you are.'));
  const ways = [d.tel && t('Telefon', 'phone'), d.mail && t('E-Mail', 'e-mail'), d.form && t('Formular', 'form'), d.whatsapp && 'WhatsApp', d.booking && t('Terminbuchung', 'online booking'), d.chat && 'Chat'].filter(Boolean);
  if (!d.cut || ways.length > 1) add(ways.length > 1, t('Kontaktwege auf der Startseite', 'Ways to get in touch on the home page'), t('Gefunden: ', 'Found: ') + ways.join(', ') + '.',
    ways.length ? t(`Nur ein direkter Weg gefunden: ${ways[0]}.`, `Only one direct way found: ${ways[0]}.`) : d.contactPage ? t('Nur ein Link zur Kontaktseite. Jeder zusätzliche Klick kostet Anfragen.', 'Only a link to the contact page. Every extra click costs enquiries.') : t('Kein direkter Kontaktweg gefunden.', 'No direct way to get in touch found.'));
  if (d.noAlt) r.push(['tip', t('Bilder', 'Images'), t(`${d.noAlt} von ${d.imgs} Bildern haben keine Beschreibung für Screenreader und Suchmaschinen.`, `${d.noAlt} of ${d.imgs} images have no description for screen readers and search engines.`)]);
  if (d.gfonts) r.push(['tip', 'Google Fonts', t('Schriften laden direkt von Google. Dabei geht die IP-Adresse der Besucher an Google. Besser vom eigenen Server laden.', 'Fonts load straight from Google, which passes visitors’ IP addresses to Google. Better to serve them from your own server.')]);
  if (d.extScripts > 3) r.push(['info', t('Fremde Skripte', 'Third-party scripts'), t(`Skripte von ${d.extScripts} fremden Adressen. Jedes kostet Ladezeit.`, `Scripts from ${d.extScripts} other addresses. Each one costs loading time.`)]);
  return r;
}
function ideas(d) {
  const r = [];
  if (d.form || d.mail || d.contactPage) r.push(t('Neue Anfragen automatisch bestätigen, nach Thema sortieren und als Antwortentwurf vorlegen.', 'Confirm new enquiries automatically, sort them by topic and prepare a draft reply.'));
  if (!d.booking && !d.cut) r.push(t('Termine direkt online buchen lassen, mit Erinnerung vor dem Termin.', 'Let people book appointments online, with a reminder before the date.'));
  if (d.tel && !d.chat) r.push(t('Häufige Fragen außerhalb der Bürozeiten beantworten und Rückrufwünsche sammeln.', 'Answer common questions outside office hours and collect call-back requests.'));
  if (d.whatsapp) r.push(t('WhatsApp-Nachrichten und E-Mails an einem Ort zusammenführen.', 'Bring WhatsApp messages and e-mails together in one place.'));
  return r.slice(0, 3);
}
function show(d) {
  const list = rows(d), good = list.filter(x => x[0] === 'ok').length;
  out.replaceChildren(el('h2', '', d.host), el('p', '', t(`${good} von ${list.length} Punkten sind in Ordnung.`, `${good} of ${list.length} points are fine.`)));
  if (d.textLen < 400) out.append(el('p', 'c-note', t('Hinweis: Diese Seite baut ihren Inhalt erst im Browser auf. Unser Check sieht davon nur einen Teil, einzelne Punkte können deshalb falsch sein.', 'Note: this page builds its content in the browser. Our check sees only part of it, so single points may be wrong.')));
  if (d.cut) out.append(el('p', 'c-note', t('Hinweis: Die Seite ist sehr groß, wir haben nur den ersten Teil gelesen.', 'Note: the page is very large, so we read only the first part.')));
  const ul = el('ul', 'c-list');
  for (const [state, a, b] of list) {
    const li = el('li', state); li.append(el('span', 'c-tag', state === 'ok' ? t('Gut', 'Good') : state === 'tip' ? t('Tipp', 'Tip') : 'Info'));
    const box = el('div'); box.append(el('b', '', a), el('span', '', b)); li.append(box); ul.append(li);
  }
  out.append(ul);
  const id = ideas(d);
  if (id.length) { const u2 = el('ul', 'check'); id.forEach(x => u2.append(el('li', '', x))); out.append(el('h3', '', t('Was sich automatisieren ließe', 'What could be automated')), u2); }
  const a = el('a', 'btn', t('Ergebnis mit uns besprechen →', 'Talk through the result with us →')); a.href = EN ? '/en/#kontakt' : '/#kontakt'; out.append(a);
  out.hidden = false; out.focus({ preventScroll: true }); out.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
form.addEventListener('submit', async e => {
  e.preventDefault(); if (btn.disabled) return;
  const v = input.value.trim(); if (!/\.[a-z]{2,}/i.test(v)) { msg.textContent = ERR.url; input.focus(); return; }
  btn.disabled = true; out.hidden = true; msg.textContent = t('Wir lesen Ihre Startseite …', 'Reading your home page …');
  try {
    const r = await fetch('/api/check', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url: v, lang: EN ? 'en' : 'de', website: form.elements.website.value }) });
    const d = await r.json(); if (d.ok) { msg.textContent = ''; show(d); } else msg.textContent = ERR[d.err] || FAIL;
  } catch { msg.textContent = FAIL; } finally { btn.disabled = false; }
});
