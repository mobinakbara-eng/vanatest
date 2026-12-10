'use strict';
{
  // Contact address: change it here and it updates everywhere on the page.
  const CONTACT_EMAIL = 'kontakt@dop.example';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = s => document.querySelector(s);

  /* mail link */
  const mail = $('#mail-link');
  mail.textContent = CONTACT_EMAIL; mail.href = 'mailto:' + CONTACT_EMAIL;

  /* mobile menu */
  const menu = $('#menu'), sheet = $('#sheet');
  const setMenu = open => { menu.setAttribute('aria-expanded', open); menu.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen'); sheet.classList.toggle('open', open); };
  menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
  sheet.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

  /* reveal on scroll */
  const targets = document.querySelectorAll('.sec-head, .svc article, .check, .wg figure, .roi-copy, .roi-card, .proc>div, .why-head, .pts>div, .faq>div, .contact-copy, .glass-form, .auto-copy');
  if (!reduce && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
    targets.forEach((t, i) => { t.classList.add('rv'); t.style.transitionDelay = (i % 4) * 70 + 'ms'; io.observe(t); });
  }

  /* chat demo, plays when visible */
  const chat = $('#chat'), steps = [...document.querySelectorAll('#steps li')];
  const parts = [...chat.children];
  const showStep = n => {
    parts.forEach(p => { const s = +p.dataset.s; p.classList.toggle('show', s <= n); if (p.classList.contains('typing')) p.classList.toggle('gone', n >= 3); });
    steps.forEach((li, i) => li.classList.toggle('on', i < n));
  };
  let timer = null;
  const play = () => {
    if (timer) return;
    let n = 0; showStep(0);
    const tick = () => { n++; showStep(n); timer = setTimeout(n < 5 ? tick : () => { timer = null; setTimeout(() => chatVisible && play(), 4000); }, n === 2 ? 1400 : 1100); };
    timer = setTimeout(tick, 500);
  };
  let chatVisible = false;
  if (reduce || !('IntersectionObserver' in window)) showStep(5);
  else new IntersectionObserver(([e]) => { chatVisible = e.isIntersecting; if (chatVisible) play(); }, { threshold: .4 }).observe(chat);

  /* savings calculator */
  const h = $('#h'), r = $('#r');
  const eur = n => n.toLocaleString('de-DE') + ' €';
  const calc = () => {
    const hours = +h.value * 48, year = hours * +r.value;
    $('#hOut').textContent = h.value + ' Std.';
    $('#rOut').textContent = eur(+r.value);
    $('#yOut').textContent = eur(year);
    $('#tOut').textContent = hours.toLocaleString('de-DE') + ' Stunden, die Ihr Team zurückbekommt';
  };
  h.addEventListener('input', calc); r.addEventListener('input', calc); calc();

  /* form: opens the mail program with a prepared message */
  const form = $('#form'), err = $('#err'), ok = $('#ok');
  const fName = $('#f-name'), fMail = $('#f-mail');
  [fName, fMail].forEach(i => i.addEventListener('input', () => { err.textContent = ''; }));
  form.addEventListener('submit', e => {
    e.preventDefault();
    if (!fName.value.trim()) { err.textContent = 'Bitte tragen Sie Ihren Namen ein.'; fName.focus(); return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fMail.value.trim())) { err.textContent = 'Bitte prüfen Sie die E-Mail-Adresse, zum Beispiel name@firma.de.'; fMail.focus(); return; }
    const d = new FormData(form);
    const themen = d.getAll('thema').join(', ') || 'offen';
    const body = `Name: ${d.get('name')}\nE-Mail: ${d.get('email')}\nUnternehmen: ${d.get('firma') || '-'}\nThema: ${themen}\n\n${d.get('nachricht') || ''}`;
    ok.style.display = 'block';
    ok.textContent = `Ihr E-Mail-Programm öffnet sich mit der fertigen Nachricht. Falls nicht, schreiben Sie uns direkt an ${CONTACT_EMAIL}.`;
    location.href = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent('Anfrage über DOP – ' + themen)}&body=${encodeURIComponent(body)}`;
  });
}
