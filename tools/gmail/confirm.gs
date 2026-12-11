// DOP: confirmation mail to people who use the contact form on dop-agency.com.
// Runs as a Google Apps Script web app in the DOP Gmail account (the one with the "contact@dop-agency.com" send-as address).
// The Cloudflare Worker calls it after a request was stored; it sends only this fixed text (no user text, no advertising).
// TOKEN must equal the Worker secret CONFIRM_TOKEN. Never commit the real token.
const TOKEN = 'PUT-TOKEN-HERE';
const FROM = 'contact@dop-agency.com';
const SIG = '\n\nViele Grüße / Best regards\nDOP · Berlin\nhttps://dop-agency.com\nImpressum: https://dop-agency.com/impressum.html\nDatenschutz: https://dop-agency.com/datenschutz.html';
const TEXT = {
  de: { subject: 'Ihre Anfrage bei DOP ist angekommen',
        body: 'Guten Tag,\n\nvielen Dank für Ihre Nachricht über dop-agency.com. Wir haben Ihre Anfrage erhalten und melden uns so schnell wie möglich, in der Regel innerhalb von 24 Stunden an Werktagen.\n\nWenn Sie noch etwas ergänzen möchten, antworten Sie einfach auf diese E-Mail.\n\nFalls Sie keine Anfrage gesendet haben, können Sie diese E-Mail ignorieren.' + SIG },
  en: { subject: 'We have received your request – DOP',
        body: 'Hello,\n\nthank you for your message via dop-agency.com. We have received your request and will get back to you as soon as possible, usually within 24 hours on working days.\n\nIf you would like to add anything, simply reply to this email.\n\nIf you did not send a request, you can ignore this email.' + SIG },
};
const MAIL_RE = /^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/;
function doPost(e) {
  let d; try { d = JSON.parse(e.postData.contents); } catch (x) { return out('bad'); }
  if (!d || d.token !== TOKEN || TOKEN === 'PUT-TOKEN-HERE') return out('denied');
  const to = String(d.to || '').trim();
  if (to.length > 200 || !MAIL_RE.test(to)) return out('bad');
  const cache = CacheService.getScriptCache(), key = 'sent:' + to.toLowerCase();
  if (cache.get(key)) return out('dup');                       // at most one confirmation per address per hour
  const t = TEXT[d.lang === 'en' ? 'en' : 'de'];
  GmailApp.sendEmail(to, t.subject, t.body, { from: FROM, name: 'DOP', replyTo: FROM });
  cache.put(key, '1', 3600);
  return out('ok');
}
function out(s) { return ContentService.createTextOutput(s); }
// Run once by hand: asks for permission and sends a test confirmation to yourself from contact@.
function test() { const t = TEXT.de; GmailApp.sendEmail(Session.getActiveUser().getEmail(), '[Test] ' + t.subject, t.body, { from: FROM, name: 'DOP', replyTo: FROM }); }
