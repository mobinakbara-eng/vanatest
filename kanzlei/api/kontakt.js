// Kontaktformular (Vercel-Serverless-Funktion) → Cloudflare-Worker „kanzlei-kontakt“ → E-Mail an die Kanzlei.
// Umgebungsvariablen in Vercel:
//   FORM_MAIL_URL – https://formular.kanzlei-erkan.com
//   FORM_SECRET   – gemeinsames Geheimnis (identisch im Worker hinterlegt)
//
// Sicherheit:
// - nur POST, nur von den eigenen Domains (Origin-/Referer-Prüfung), Größenlimit
// - Bot-Schutz: Honeypot-Feld + Mindest-Ausfüllzeit; Ratenbegrenzung pro IP im Worker
// - alle Felder gekürzt, Steuerzeichen entfernt; einzeilige Felder ohne Zeilenumbrüche (keine Header-Injection)
// - Inhalte der Anfragen werden NICHT geloggt (anwaltliche Verschwiegenheit)

const ALLOWED_HOSTS = new Set(['kanzlei-erkan.com', 'www.kanzlei-erkan.com', 'ali-erkan.vercel.app']);
const MAX_BODY = 20_000;

// eine Zeile: keine Steuerzeichen, keine Zeilenumbrüche, keine Unicode-Zeilentrenner
const line = (v, max) => String(v ?? '').replace(/[\u0000-\u001f\u007f\u2028\u2029]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
// Fließtext: Zeilenumbrüche erlaubt, sonstige Steuerzeichen raus
const block = (v, max) => String(v ?? '').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, max);
const pick = (v, list) => (list.includes(v) ? v : '');

const send = (res, status, obj) => { res.statusCode = status; res.end(JSON.stringify(obj)); };

function sameOrigin(req) {
  const src = req.headers.origin || req.headers.referer || '';
  try { return ALLOWED_HOSTS.has(new URL(src).hostname); } catch { return false; }
}

module.exports = async (req, res) => {
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Content-Type-Options', 'nosniff');

  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return send(res, 405, { ok: false }); }
  if (!sameOrigin(req)) return send(res, 403, { ok: false });
  const ct = String(req.headers['content-type'] || '');
  if (!/^application\/(x-www-form-urlencoded|json)\b/.test(ct)) return send(res, 415, { ok: false });
  if (Number(req.headers['content-length'] || 0) > MAX_BODY) return send(res, 413, { ok: false });

  let body = req.body;
  if (typeof body === 'string') {
    if (body.length > MAX_BODY) return send(res, 413, { ok: false });
    try { body = Object.fromEntries(new URLSearchParams(body)); } catch { body = {}; }
  }
  if (!body || typeof body !== 'object' || Array.isArray(body)) body = {};

  // Bots: Honeypot ausgefüllt oder Formular unrealistisch schnell abgeschickt → still „ok“, nichts senden
  const t = Number(body.t);
  if (body.website || (Number.isFinite(t) && t < 3000)) return send(res, 200, { ok: true });

  const d = {
    name: line(body.name, 120),
    email: line(body.email, 200),
    phone: line(body.phone, 40).replace(/[^\d+()\/\s.-]/g, ''),
    area: pick(line(body.area, 30), ['Strafrecht', 'Verkehrsrecht', 'Sonstiges']),
    reply: pick(line(body.reply, 20), ['E-Mail', 'Telefon', 'Video']),
    lang: pick(line(body.lang, 20), ['Deutsch', 'Englisch', 'Türkisch']) || 'Deutsch',
    message: block(body.message, 5000),
  };
  const emailOk = d.email.length <= 200 && /^[^\s@<>"(),;:]+@[^\s@<>"(),;:]+\.[^\s@<>"(),;:]{2,}$/.test(d.email);
  const valid = d.name.length >= 2 && emailOk && d.message.length >= 10 && (body.privacy === 'on' || body.privacy === true || body.privacy === 'true');
  if (!valid) return send(res, 422, { ok: false, error: 'validation' });

  const text = `Neue Anfrage über die Website\n\nName: ${d.name}\nE-Mail: ${d.email}\nTelefon: ${d.phone || '–'}\n` +
    `Rechtsgebiet: ${d.area || '–'}\nRückweg: ${d.reply || '–'}\nSprache der Website: ${d.lang}\n\nNachricht:\n${d.message}\n`;
  const subject = `Anfrage: ${d.area || 'Website'} – ${d.name}`;

  const { FORM_MAIL_URL, FORM_SECRET } = process.env;
  if (!FORM_MAIL_URL || !FORM_SECRET) { console.error('Kontaktformular: FORM_MAIL_URL/FORM_SECRET fehlen'); return send(res, 503, { ok: false }); }

  const ip = String(req.headers['x-real-ip'] || req.headers['x-forwarded-for'] || '').split(',')[0].trim();
  try {
    const r = await fetch(FORM_MAIL_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-form-secret': FORM_SECRET, 'x-client-ip': ip },
      body: JSON.stringify({ subject, text, replyTo: d.email }),
      signal: AbortSignal.timeout(10_000),
    });
    if (r.status === 429) return send(res, 429, { ok: false, error: 'rate' });
    if (!r.ok) throw new Error('worker ' + r.status);
    return send(res, 200, { ok: true });
  } catch (e) {
    console.error('Kontaktformular: Versand fehlgeschlagen –', e.message);   // ohne Inhalte
    return send(res, 502, { ok: false });
  }
};
