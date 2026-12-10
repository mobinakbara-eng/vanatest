'use strict';
{
  // Contact address: change it here and it updates everywhere on the page.
  const CONTACT_EMAIL = 'kontakt@dop.example';
  const root = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

  /* loader: counts up, ends when the page has loaded */
  const pct = $('#pct'); let p = 0, loaded = false;
  const t0 = performance.now();
  const count = () => {
    const target = loaded ? 100 : Math.min(90, (performance.now() - t0) / 14);
    p += (target - p) * 0.12;
    pct.textContent = String(Math.round(p)).padStart(3, '0') + '%';
    if (loaded && p > 99.4) { pct.textContent = '100%'; setTimeout(() => { root.classList.remove('loading'); $('.hero').classList.add('shown'); }, 220); return; }
    requestAnimationFrame(count);
  };
  addEventListener('load', () => setTimeout(() => { loaded = true; }, reduce ? 0 : 500));
  setTimeout(() => { loaded = true; }, 5000);
  count();

  /* mail link */
  const mail = $('#mail-link'); mail.textContent = CONTACT_EMAIL; mail.href = 'mailto:' + CONTACT_EMAIL;

  /* nav */
  const nav = $('.nav'), menu = $('#menu'), sheet = $('#sheet');
  const setMenu = open => { menu.setAttribute('aria-expanded', open); menu.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen'); sheet.classList.toggle('open', open); };
  menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
  sheet.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

  /* reveal */
  const rv = $$('.chap>*, .exp .cols4>div, .work-head, .card, .proc-head, .steps>div, .faq>div, .c-copy, form');
  if (!reduce && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
    rv.forEach((el, i) => { el.classList.add('rise'); el.style.transitionDelay = (i % 4) * 80 + 'ms'; io.observe(el); });
  }

  /* scroll-driven bits: nav, marquees, automation steps */
  const mq1 = $('#mq1'), mq2 = $('#mq2'), flow = $$('#flow li'), auto = $('#automation');
  const onScroll = () => {
    const y = scrollY;
    nav.classList.toggle('solid', y > 40);
    if (!reduce) {
      mq1.style.transform = `translateX(${-(y * 0.35) % (mq1.scrollWidth / 2)}px)`;
      const r = mq2.parentElement.getBoundingClientRect();
      mq2.style.transform = `translateX(${(r.top - innerHeight) * 0.5}px)`;
    }
    const a = auto.getBoundingClientRect();
    const k = Math.max(0, Math.min(1, (innerHeight * 0.75 - a.top) / (a.height * 0.6)));
    flow.forEach((li, i) => li.classList.toggle('on', k * flow.length > i));
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* project cards tilt */
  if (!reduce && matchMedia('(hover: hover)').matches) $$('.card').forEach(c => {
    c.addEventListener('pointermove', e => { const r = c.getBoundingClientRect(); const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5; c.style.transform = `perspective(900px) rotateY(${x * 6}deg) rotateX(${-y * 6}deg)`; });
    c.addEventListener('pointerleave', () => { c.style.transform = ''; });
  });

  /* form: opens the mail program with a prepared message */
  const form = $('#form'), err = $('#err'), ok = $('#ok'), fName = $('#f-name'), fMail = $('#f-mail');
  [fName, fMail].forEach(i => i.addEventListener('input', () => { err.textContent = ''; }));
  form.addEventListener('submit', e => {
    e.preventDefault();
    if (!fName.value.trim()) { err.textContent = 'Bitte tragen Sie Ihren Namen ein.'; fName.focus(); return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fMail.value.trim())) { err.textContent = 'Bitte prüfen Sie die E-Mail-Adresse, zum Beispiel name@firma.de.'; fMail.focus(); return; }
    const d = new FormData(form), themen = d.getAll('thema').join(', ') || 'offen';
    const body = `Name: ${d.get('name')}\nE-Mail: ${d.get('email')}\nThema: ${themen}\n\n${d.get('nachricht') || ''}`;
    ok.style.display = 'block';
    ok.textContent = `Ihr E-Mail-Programm öffnet sich mit der fertigen Nachricht. Falls nicht, schreiben Sie uns an ${CONTACT_EMAIL}.`;
    location.href = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent('Anfrage über DOP – ' + themen)}&body=${encodeURIComponent(body)}`;
  });
}
