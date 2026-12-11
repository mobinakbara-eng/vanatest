// DOP · scroll-driven particle site
// One smoothed scroll value drives everything: the pinned scenes, the text, the bridges and the particle sculptures.

const CONTACT_EMAIL = 'contact@dop-agency.com'; // change here, it updates everywhere

const root = document.documentElement;
const EN = root.lang === 'en';
const T = EN ? {
  menuClose: 'Close menu', menuOpen: 'Open menu', noName: 'Please enter your name.', badMail: 'Please check the email address, for example name@company.com.',
  thanks: 'Thank you! Your request has arrived.', sending: 'Sending …', thanks24: 'Thank you! Your request has arrived. We will get back to you within 24 hours.',
  fail: m => `Sending did not work. Your email program opens with the message ready. If not, write to us at ${m}.`, subject: 'Request via DOP – ', open: 'open',
  lName: 'Name', lMail: 'Email', lTopic: 'Topic', locale: 'en-GB', hrs: ' hrs', back: ' hours your team gets back', in5: 'In 5 years: ',
} : {
  menuClose: 'Menü schließen', menuOpen: 'Menü öffnen', noName: 'Bitte tragen Sie Ihren Namen ein.', badMail: 'Bitte prüfen Sie die E-Mail-Adresse, zum Beispiel name@firma.de.',
  thanks: 'Danke! Ihre Anfrage ist angekommen.', sending: 'Wird gesendet …', thanks24: 'Danke! Ihre Anfrage ist angekommen. Wir melden uns innerhalb von 24 Stunden.',
  fail: m => `Das Senden hat nicht geklappt. Ihr E-Mail-Programm öffnet sich mit der fertigen Nachricht. Falls nicht, schreiben Sie uns an ${m}.`, subject: 'Anfrage über DOP – ', open: 'offen',
  lName: 'Name', lMail: 'E-Mail', lTopic: 'Thema', locale: 'de-DE', hrs: ' Std.', back: ' Stunden, die Ihr Team zurückbekommt', in5: 'In 5 Jahren: ',
};
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
const $ = s => document.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
let portrait = false, vh = innerHeight, vw = innerWidth;

/* ================= text splitting ================= */
$$('.split').forEach(el => {
  const walk = node => {
    [...node.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(part => {
          if (!part) return;
          if (/^\s+$/.test(part)) { frag.append(' '); return; }
          const w = document.createElement('span'); w.className = 'w';
          [...part].forEach(ch => { const c = document.createElement('span'); c.className = 'c'; c.textContent = ch; w.append(c); });
          frag.append(w);
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1) walk(n);
    });
  };
  walk(el);
});

/* ================= small UI ================= */
const mail = $('#mail-link'); mail.textContent = CONTACT_EMAIL; mail.href = 'mailto:' + CONTACT_EMAIL;
const menu = $('#menu'), sheet = $('#sheet');
const setMenu = open => { menu.setAttribute('aria-expanded', open); menu.setAttribute('aria-label', open ? T.menuClose : T.menuOpen); sheet.classList.toggle('open', open); };
menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
sheet.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

const cursor = $('#cursor'); const cur = { x: vw / 2, y: vh / 2, tx: vw / 2, ty: vh / 2 };
addEventListener('pointermove', e => { cur.tx = e.clientX; cur.ty = e.clientY; }, { passive: true });
document.addEventListener('pointerover', e => cursor.classList.toggle('big', !!e.target.closest('a,button,summary,input,label,.card')));

// reveal for normal sections
if (!reduce && 'IntersectionObserver' in window) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  $$('.rv').forEach((el, i) => { el.style.transitionDelay = (i % 4) * 90 + 'ms'; io.observe(el); });
} else $$('.rv').forEach(el => el.classList.add('in'));

// form: saves the request in Supabase; falls back to the mail program if that fails
const SB_URL = 'https://jlonnylkrwrhpqihcxuu.supabase.co', SB_KEY = 'sb_publishable_w3HJcvf3XMi2Y2J0mMFu5A_QapvaL2G';
const form = $('#form'), err = $('#err'), ok = $('#ok'), fName = $('#f-name'), fMail = $('#f-mail'), sendBtn = form.querySelector('button[type=submit]');
[fName, fMail].forEach(i => i.addEventListener('input', () => { err.textContent = ''; }));
form.addEventListener('submit', async e => {
  e.preventDefault();
  if (sendBtn.disabled) return;
  if (!fName.value.trim()) { err.textContent = T.noName; fName.focus(); return; }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fMail.value.trim())) { err.textContent = T.badMail; fMail.focus(); return; }
  const d = new FormData(form), topics = d.getAll('thema'), themen = topics.join(', ') || T.open;
  if ((d.get('website') || '').trim()) { form.reset(); ok.style.display = 'block'; ok.textContent = T.thanks; return; }
  const row = { name: d.get('name').trim().slice(0, 120), email: d.get('email').trim().slice(0, 200), topics, message: (d.get('nachricht') || '').trim().slice(0, 4000) || null, source: (location.hostname || 'dop-agency.com') + (EN ? '/en' : '') };
  sendBtn.disabled = true; err.textContent = ''; ok.style.display = 'block'; ok.textContent = T.sending;
  try {
    const r = await fetch(SB_URL + '/rest/v1/contact_messages', { method: 'POST', headers: { apikey: SB_KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' }, body: JSON.stringify(row) });
    if (!r.ok) throw new Error(r.status);
    form.reset();
    ok.textContent = T.thanks24;
  } catch (x) {
    const body = `${T.lName}: ${row.name}\n${T.lMail}: ${row.email}\n${T.lTopic}: ${themen}\n\n${row.message || ''}`;
    ok.textContent = T.fail(CONTACT_EMAIL);
    location.href = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(T.subject + themen)}&body=${encodeURIComponent(body)}`;
  } finally { sendBtn.disabled = false; }
});

/* ================= calculator ================= */
const hIn = $('#h'), rIn = $('#r');
const eur = n => Math.round(n).toLocaleString(T.locale) + ' €';
let barScale = .45, barsDirty = true;
const calc = () => {
  const hours = +hIn.value * 48, year = hours * +rIn.value;
  $('#hOut').textContent = hIn.value + T.hrs;
  $('#rOut').textContent = eur(+rIn.value);
  $('#yOut').textContent = eur(year);
  $('#tOut').textContent = hours.toLocaleString(T.locale) + T.back;
  $('#fOut').textContent = T.in5 + eur(year * 5);
  [hIn, rIn].forEach(i => i.style.setProperty('--p', ((i.value - i.min) / (i.max - i.min) * 100) + '%'));
  barScale = clamp(Math.sqrt(year / 60000), .22, 1); barsDirty = true;
};
hIn.addEventListener('input', calc); rIn.addEventListener('input', calc); calc();

/* ================= scroll keys ================= */
const sections = $$('main > section');
const scenes = sections.filter(s => s.classList.contains('scene')).map(el => ({
  el, chars: $$('.split .c', el).map((c, i) => (c.style.setProperty('--i', i), c)), fx: $$('.fx', el).map((f, j) => (f.style.setProperty('--j', j), f)), hero: el.classList.contains('hero'), work: el.classList.contains('work'), exp: el.classList.contains('exp'), id: el.id
}));
const track = $('#track'), workSec = $('#projekte');
const bridges = $$('.bridge');
// projects and client logos run on their own as two endless belts, in opposite directions
[[track, 1], [$('#logos'), 3]].forEach(([row, n]) => { const orig = [...row.children]; for (let r = 0; r < n; r++) orig.forEach(c => { const d = c.cloneNode(true); d.setAttribute('aria-hidden', 'true'); d.querySelectorAll('a').forEach(a => a.tabIndex = -1); if (d.tagName === 'A') d.tabIndex = -1; row.append(d); }); });
// Project belt: drifts slowly on its own, and can be moved by hand with the arrow buttons or by dragging.
// A card that was dragged does not open; a plain click opens the project website.
{
  const belt = $('#workBelt'), prevB = $('#prevP'), nextB = $('#nextP');
  let pos = 0, target = null, last = 0, hold = 0, hover = false, drag = null, moved = false, visible = false;
  const half = () => track.scrollWidth / 2;
  const step = () => { const c = track.children[0]; return c ? c.getBoundingClientRect().width + parseFloat(getComputedStyle(c).marginRight) : 300; };
  const speed = () => reduce ? 0 : half() / 55; // px per second, one full round in 55 s
  const wrap = v => { const h = half(); return h ? ((v % h) + h) % h : 0; };
  const go = dir => { target = (target ?? pos) + dir * step(); hold = performance.now() + 4000; };
  prevB.addEventListener('click', () => go(-1));
  nextB.addEventListener('click', () => go(1));
  belt.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') hover = true; });
  belt.addEventListener('pointerleave', () => { hover = false; });
  track.addEventListener('pointerdown', e => { if (e.button) return; drag = { x: e.clientX, p: pos, id: e.pointerId }; moved = false; target = null; });
  addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x;
    if (!moved && Math.abs(dx) > 6) { moved = true; track.classList.add('drag'); try { track.setPointerCapture(drag.id); } catch (_) {} }
    if (moved) pos = drag.p - dx;
  });
  const end = () => { if (!drag) return; drag = null; track.classList.remove('drag'); hold = performance.now() + 4000; };
  addEventListener('pointerup', end); addEventListener('pointercancel', end);
  track.addEventListener('click', e => { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true);
  new IntersectionObserver(es => { visible = es[0].isIntersecting; }).observe(belt);
  const tick = now => {
    const dt = Math.min(.05, (now - (last || now)) / 1000); last = now;
    if (visible) {
      if (target !== null) { const d = target - pos; pos += d * Math.min(1, dt * 7); if (Math.abs(d) < .5) { pos = target; target = null; } }
      else if (!drag && !hover && now > hold) pos += speed() * dt;
      track.style.transform = `translate3d(${-wrap(pos)}px,0,0)`;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
const flowLis = $$('#flow li'), chatMs = $$('#chat .m'), mq = $('#mq');
let keys = [], docH = 1;

const measure = () => {
  vh = innerHeight; vw = innerWidth;
  if (vw !== measure.w) { measure.w = vw; root.style.setProperty('--vh', vh + 'px'); }
  portrait = vw / vh < .8 || vw <= 760;
  // projects: give the section enough height to scroll the whole track sideways
  workSec.style.height = (vh * (portrait ? 1.9 : 2.1)) + 'px';
  let prevShape = 0, rotBase = 0;
  keys = sections.map(el => {
    const top = el.offsetTop, H = el.offsetHeight, scene = el.classList.contains('scene');
    let hs, he;
    if (scene) { const len = H - vh; hs = el.classList.contains('hero') ? -1 : top + len * .26; he = top + len * .58; }
    else { hs = top - vh * .45; he = Math.max(hs + 1, top + H - vh * .8); }
    const dust = el.dataset.dust ? 1 : 0;
    const shape = el.dataset.shape !== undefined ? +el.dataset.shape : prevShape;
    prevShape = shape;
    const k = { el, top, H, hs, he, shape, dust, x0: +(el.dataset.x0 || 0), x1: +(el.dataset.x1 || el.dataset.x0 || 0), rot: +(el.dataset.rot || 0) * .5, rotBase, dim: +(el.dataset.dim || 1), label: el.dataset.label || '' };
    // phone: the shape gets the empty band between the nav and the top of this section's text
    const stg = el.querySelector('.stage'), first = stg && stg.firstElementChild;
    k.band = scene && first && !el.classList.contains('work') ? Math.max(first.offsetTop + 6, vh * .3) : vh * .52;
    rotBase += k.rot;
    return k;
  });
  // every change between sections gets at least ~1.1 screens of scroll, so the dust has time to drift and gather
  for (let i = 0; i < keys.length - 1; i++) {
    const k = keys[i], n = keys[i + 1], need = vh * 1.1;
    if (n.hs - k.he < need) {
      const mid = (k.he + n.hs) / 2;
      k.he = Math.max(k.hs + 1, Math.min(k.he, mid - need / 2));
      n.hs = Math.min(n.he - 1, Math.max(n.hs, mid + need / 2));
    }
  }
  scenes.forEach(sc => { sc.top = sc.el.offsetTop; sc.H = sc.el.offsetHeight; });
  docH = document.documentElement.scrollHeight - vh;
};

// particle state for a given scroll position.
// In a hold both ends are the same sculpture. Between two sections, A is how the old one left and B is how the new one arrives;
// f runs 0 to 1 and the shader lets every grain crumble off A, fall like sand and settle into B from the bottom up.
const stateAt = y => {
  const k0 = keys[0];
  const s = { a: k0.shape, b: k0.shape, f: 0, dA: k0.dust, dB: k0.dust, dust: k0.dust, xA: k0.x0, xB: k0.x0, rA: 0, rB: 0, kA: 0, kB: 0, dim: k0.dim, bridge: -1, bridgeT: 0, label: k0.label, idx: 0 };
  for (let i = 0; i < keys.length; i++) {
    const k = keys[i], n = keys[i + 1];
    if (y <= k.he || !n) {
      const t = k.he > k.hs ? clamp((y - k.hs) / (k.he - k.hs)) : 0, x = lerp(k.x0, k.x1, t), r = k.rot * (t - .5);
      Object.assign(s, { a: k.shape, b: k.shape, f: 0, dA: k.dust, dB: k.dust, dust: k.dust, xA: x, xB: x, rA: r, rB: r, dim: k.dim, label: k.label, idx: i, kA: i, kB: i });
      return s;
    }
    if (y < n.hs) {
      const f = clamp((y - k.he) / Math.max(1, n.hs - k.he));
      Object.assign(s, { a: k.shape, b: n.shape, f, dA: k.dust, dB: n.dust, dust: lerp(k.dust, n.dust, smooth(f)), xA: k.x1, xB: n.x0, rA: k.rot * .5, rB: -n.rot * .5,
        dim: lerp(k.dim, n.dim, smooth(f)), label: f < .5 ? k.label : n.label, idx: f < .5 ? i : i + 1, kA: i, kB: i + 1 });
      if (i < bridges.length) { s.bridge = i; s.bridgeT = f; }
      return s;
    }
  }
  return s;
};

/* ================= text choreography ================= */
let introT = -1; // seconds since the loader finished
const updateText = (y, now) => {
  const blur = !portrait && !reduce;
  scenes.forEach(sc => {
    const top = sc.top, len = sc.H - vh;
    if (y < top - vh * 1.2 || y > top + sc.H + vh * .2) return; // off screen
    const q = clamp((y - top) / Math.max(1, len));
    const out = sc.work ? .9 : .62;
    let shown = q > .03 && q < out;
    if (sc.hero) shown = introT > .4 && q < out;
    if (reduce) shown = true;
    const gone = !reduce && q >= out;
    if (shown !== sc.shown) { sc.shown = shown; sc.el.classList.toggle('show', shown); }
    if (gone !== sc.gone) { sc.gone = gone; sc.el.classList.toggle('gone', gone); }
    const b = smooth((q - .6) / .14);
    if (sc.id === 'automation') flowLis.forEach((li, i) => li.classList.toggle('on', q > .22 + i * .09));
    if (sc.id === 'ki') chatMs.forEach((m, i) => { const t = Math.round(smooth((q - .3 - i * .12) / .1) * (1 - b) * 100) / 100; if (m._t === t) return; m._t = t; m.style.opacity = t; m.style.transform = `translateY(${(1 - t) * 14}px)`; });
    if (sc.exp) {
      mq.style.transform = `translate3d(${lerp(15, -55, q)}%,0,0)`;
      mq.style.opacity = smooth(q / .12) * (1 - smooth((q - .86) / .12));
    }
  });
  // bridge sentences during the stardust moment
  const s = curState;
  bridges.forEach((br, i) => {
    let o = 0;
    if (s.bridge === i) o = smooth((s.bridgeT - .22) / .18) * (1 - smooth((s.bridgeT - .6) / .18));
    o = Math.round(o * 200) / 200; if (br._o === o) return; br._o = o;
    br.style.opacity = o;
    br.style.transform = `translate3d(0,${(1 - o) * 20}px,0) scale(${.96 + o * .04})`;
    br.style.filter = blur && o < 1 ? `blur(${(1 - o) * 10}px)` : 'none';
  });
};

/* ================= particles ================= */
const small = Math.min(innerWidth, innerHeight) < 700;
const N = small ? 12000 : 22000;
let seed = 11;
const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const gauss = () => (rnd() + rnd() + rnd() - 1.5) / 1.5;
// sorts a shape's grains from bottom to top (with a little noise), so grain i sits at about the same height in every shape
// Sort grains bottom-to-top (with a little jitter) so each grain sits at a similar height in every shape.
// Packs a quantised key and the grain index into one float, so the native numeric sort needs no comparator.
const byHeight = o => {
  const n = o.length / 3, keys = new Float64Array(n), c = o.slice();
  for (let k = 0; k < n; k++) keys[k] = Math.round((c[k * 3 + 1] + Math.sin(k * 12.9898) * .12 + 20) * 1e5) * 32768 + k;
  keys.sort();
  for (let k = 0; k < n; k++) { const j = keys[k] % 32768; o[k * 3] = c[j * 3]; o[k * 3 + 1] = c[j * 3 + 1]; o[k * 3 + 2] = c[j * 3 + 2]; }
  return o;
};
// let the browser paint and handle input between heavy steps
const yieldFrame = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)));
const fill = fn => { const o = new Float32Array(N * 3); for (let k = 0; k < N; k++) { const p = fn(k); o[k * 3] = p[0]; o[k * 3 + 1] = p[1]; o[k * 3 + 2] = p[2]; } return o; };

async function logoShape() {
  const img = new Image(); img.src = $('.brand img').src; // same (cached) file as the header logo await img.decode();
  const W = 400, H = 196, c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d'); x.drawImage(img, 0, 0, W, H);
  const d = x.getImageData(0, 0, W, H).data, pts = [];
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) if (d[(j * W + i) * 4 + 3] > 120) pts.push(i, j);
  const s = 4.7 / W;
  return fill(() => {
    const q = Math.floor(rnd() * pts.length / 2) * 2;
    const z = rnd() < .72 ? (rnd() < .5 ? -.3 : .3) : (rnd() - .5) * .6;
    return [(pts[q] + rnd() - W / 2) * s, -(pts[q + 1] + rnd() - H / 2) * s, z];
  });
}
function laptopShape() {
  const W = 3.9, Hs = 2.45, D = 2.4, tilt = -.3, ct = Math.cos(tilt), st = Math.sin(tilt);
  const ui = [[.05, .86, .95, .91], [.07, .5, .55, .76], [.07, .42, .4, .46], [.07, .28, .25, .36], [.6, .32, .93, .78], [.07, .07, .3, .22], [.35, .07, .64, .22], [.69, .07, .93, .22]];
  return fill(() => {
    const r = rnd();
    if (r < .55) {
      let u, v;
      if (rnd() < .5) { const b = ui[Math.floor(rnd() * ui.length)]; u = b[0] + rnd() * (b[2] - b[0]); v = b[1] + rnd() * (b[3] - b[1]); }
      else if (rnd() < .45) { const e = Math.floor(rnd() * 4); u = e < 2 ? rnd() : e - 2; v = e < 2 ? e : rnd(); }
      else { u = rnd(); v = rnd(); }
      const ly = v * Hs, lz = (rnd() < .85 ? 0 : -.08);
      return [(u - .5) * W + gauss() * .01, ly * ct - lz * st - 1.1, ly * st + lz * ct - 1.1];
    }
    let u = rnd(), v = rnd();
    if (r < .66) { const e = Math.floor(rnd() * 4); u = e < 2 ? rnd() : e - 2; v = e < 2 ? e : rnd(); }
    else if (r < .9) { u = .07 + Math.floor(rnd() * 14) / 14 * .86 + rnd() * .045; v = .1 + Math.floor(rnd() * 5) / 5 * .52 + rnd() * .07; }
    else { u = .36 + rnd() * .28; v = .72 + rnd() * .2; }
    return [(u - .5) * W * 1.04, -1.1 + (rnd() < .8 ? 0 : -.1), v * D - 1.1];
  });
}
function gearsShape() {
  const gears = [{ x: -.85, y: .35, R: 1.55, n: 12, ph: 0 }, { x: 1.5, y: -1.0, R: .95, n: 8, ph: .4 }, { x: 1.25, y: 1.45, R: .62, n: 6, ph: .2 }];
  const area = gears.map(g => g.R * g.R); const tot = area.reduce((a, b) => a + b);
  return fill(() => {
    let r0 = rnd() * tot, g = gears[0]; for (let i = 0; i < gears.length; i++) { if (r0 < area[i]) { g = gears[i]; break; } r0 -= area[i]; }
    const th = rnd() * 6.283, tooth = smooth((Math.sin(g.n * th + g.ph * 6.283) + .25) / .5), ro = g.R + .26 * tooth, ri = g.R * .3, t = .32;
    const k = rnd(); let r, z;
    if (k < .5) { r = Math.sqrt(lerp(ri * ri, ro * ro, rnd())); z = rnd() < .5 ? -t : t; if (r > ri * 1.6 && r < g.R * .72 && Math.sin(th * 5) > .55) { r = ro; } }
    else if (k < .85) { r = ro; z = (rnd() * 2 - 1) * t; }
    else { r = ri; z = (rnd() * 2 - 1) * t; }
    return [g.x + Math.cos(th) * r, g.y + Math.sin(th) * r, z];
  });
}
function bubbleShape() {
  const W = 4.0, H = 2.5, R = .6, t = .26;
  const inside = (x, y) => {
    const qx = Math.abs(x) - (W / 2 - R), qy = Math.abs(y) - (H / 2 - R);
    if (Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) <= R) return true;
    // tail: triangle under the left side
    const u = (x + 1.3) / .9, v = (-(H / 2) - y) / .8; return v >= 0 && v <= 1 && u >= v * .9 && u <= 1 - v * .1 && x < -.3;
  };
  const edge = () => { for (;;) { const x = (rnd() - .5) * W * 1.1, y = (rnd() - .5) * (H + 1.8) - .4; if (!inside(x, y)) continue; const e = .06; if (!inside(x + e, y) || !inside(x - e, y) || !inside(x, y + e) || !inside(x, y - e)) return [x, y]; } };
  const face = () => { for (;;) { const x = (rnd() - .5) * W, y = (rnd() - .5) * (H + 1.8) - .4; if (inside(x, y)) return [x, y]; } };
  return fill(() => {
    const k = rnd();
    if (k < .22) { const c = [-1, 0, 1][Math.floor(rnd() * 3)], th = Math.acos(2 * rnd() - 1), ph = rnd() * 6.283, r = .3 * Math.cbrt(rnd() * .3 + .7); return [c + Math.sin(th) * Math.cos(ph) * r, Math.cos(th) * r + .05, t + .25 + Math.sin(th) * Math.sin(ph) * r]; }
    if (k < .5) { const [x, y] = edge(); return [x, y, (rnd() * 2 - 1) * t]; }
    const [x, y] = face(); return [x, y, rnd() < .65 ? t : -t];
  });
}
function globeShape() {
  const R = 2.2;
  return fill(() => {
    const k = rnd();
    if (k < .18) { const a = rnd() * 6.283, r = 3.05 + gauss() * .07; const x = Math.cos(a) * r, z = Math.sin(a) * r; return [x, z * Math.sin(.35) - .1, z * Math.cos(.35)]; }
    for (;;) {
      const th = Math.acos(2 * rnd() - 1), ph = rnd() * 6.283;
      const land = Math.sin(th * 3.1 + 1) * Math.cos(ph * 2 + .5) + Math.sin(th * 5 + ph * 1.3) * .6 + Math.cos(ph * 3 - th * 2) * .4;
      const grid = Math.abs(Math.sin(ph * 6)) < .04 || Math.abs(Math.cos(th * 6)) < .04;
      if (land > .35 || (grid && rnd() < .5) || rnd() < .06) return [Math.sin(th) * Math.cos(ph) * R, Math.cos(th) * R, Math.sin(th) * Math.sin(ph) * R];
    }
  });
}
function barsArray(scale, out) {
  const xs = [-2, -1, 0, 1, 2], w = .62, d = .62, base = -1.9;
  const hs = xs.map((_, i) => .25 + (i + 1) / 5 * 3.9 * scale);
  const areas = hs.map(h => 2 * (w + d) * h + w * d * 2); const tot = areas.reduce((a, b) => a + b);
  seed = 99;
  for (let k = 0; k < N; k++) {
    let x, y, z;
    if (rnd() < .1) { x = (rnd() - .5) * 5.6; y = base; z = (rnd() - .5) * 1.4; if (rnd() < .5) z = Math.round(z * 2) / 2; }
    else {
      let r0 = rnd() * tot, i = 0; while (i < 4 && r0 > areas[i]) { r0 -= areas[i]; i++; }
      const h = hs[i], cx = xs[i] * 1.12, f = rnd();
      if (f < .16) { x = cx + (rnd() - .5) * w; z = (rnd() - .5) * d; y = base + h; }
      else { const side = Math.floor(rnd() * 4); const u = rnd() - .5; y = base + rnd() * h; if (side < 2) { x = cx + u * w; z = (side ? .5 : -.5) * d; } else { z = u * d; x = cx + (side === 2 ? .5 : -.5) * w; } }
    }
    out[k * 3] = x; out[k * 3 + 1] = y; out[k * 3 + 2] = z;
  }
  return byHeight(out);
}
function towerShape() {
  return fill(() => {
    const r = rnd(), a = rnd() * 6.283; let x, y, z;
    if (r < .32) { y = -3.1 + rnd() * 3.9; const rad = .24 - (y + 3.1) * .028; x = Math.cos(a) * rad; z = Math.sin(a) * rad; }
    else if (r < .74) { const th = Math.acos(2 * rnd() - 1), rad = .72; x = Math.sin(th) * Math.cos(a) * rad; y = 1.35 + Math.cos(th) * rad; z = Math.sin(th) * Math.sin(a) * rad; if (Math.abs(Math.cos(th)) < .1) { x *= 1.05; z *= 1.05; } }
    else if (r < .86) { y = 2.05 + rnd() * 1.5; const rad = y < 2.45 ? .14 : .05; x = Math.cos(a) * rad; z = Math.sin(a) * rad; }
    else { const rad = .6 + rnd() * .55; x = Math.cos(a) * rad; z = Math.sin(a) * rad; y = -3.1 + rnd() * .28; }
    return [x + gauss() * .015, y - .2, z + gauss() * .015];
  });
}

// Plain WebGL: one point cloud, no library. The grains are moved on the CPU (sandStep), the GPU only draws dots.
const canvas = $('#gl');
let gl = null;
try { gl = canvas.getContext('webgl', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' }); } catch (e) {}
if (!gl) canvas.remove();
const renderer = gl;
const dpr = Math.min(devicePixelRatio || 1, small ? 1.6 : 2);
const FOV = 40, CAMZ = 8.5;
let viewW = 1, viewH = 1, gScale = 1, prog = null, bufP = null, bufV = null, uProj, uSize, uDpr, uAlpha, maxPt = 64;
const proj = new Float32Array(16);

let shapesReady = false, shapes = [], box = [], P = null, V = null, R1, RK, DU, F7, F17, F91;
if (renderer) {
  await yieldFrame(); // first paint (loader, text) before the heavy shape work
  const bbox = a => { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (let i = 0; i < N; i++) { const x = a[i * 3], y = a[i * 3 + 1]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } return { w: x1 - x0, h: y1 - y0, cy: (y0 + y1) / 2 }; };
  // Only the logo is needed for the first screen. The other shapes are built afterwards, one per frame;
  // until a shape is ready its slot shows the logo.
  const logo = byHeight(await logoShape());
  shapes = Array(7).fill(logo); box = Array(7).fill(bbox(logo));
  const makers = [laptopShape, gearsShape, bubbleShape, globeShape, () => barsArray(barScale, new Float32Array(N * 3)), towerShape];
  (async () => {
    while (root.classList.contains('loading')) await yieldFrame(); // keep the loader smooth first
    for (let i = 0; i < makers.length; i++) { await yieldFrame(); const s = byHeight(makers[i]()); shapes[i + 1] = s; box[i + 1] = bbox(s); }
    shapesReady = true; barsDirty = true;
  })();
  seed = 5;
  R1 = new Float32Array(N); RK = new Float32Array(N); DU = new Float32Array(N * 3); F7 = new Float32Array(N); F17 = new Float32Array(N); F91 = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    R1[i] = rnd(); RK[i] = i / N; DU[i * 3] = rnd() * 2 - 1; DU[i * 3 + 1] = rnd() * 2 - 1; DU[i * 3 + 2] = rnd() * 2 - 1;
    F7[i] = rnd(); F17[i] = rnd(); F91[i] = rnd();
  }
  P = new Float32Array(N * 3); V = new Float32Array(N).fill(1);
  const vs = `
    attribute vec3 position; attribute float rnd; attribute float vis;
    uniform mat4 uProj; uniform float uSize, uDpr, uMax;
    varying vec3 vCol; varying float vA;
    void main(){
      vec4 mv = vec4(position.xy, position.z - ${CAMZ.toFixed(1)}, 1.);
      gl_Position = uProj * mv;
      gl_PointSize = min(uSize * (.6 + rnd * .8) * (.7 + .3 * vis) * uDpr * (9. / -mv.z), uMax);
      float c = fract(rnd * 53.);
      vCol = c > .9 ? vec3(.36, .6, .74) : c > .7 ? vec3(.3, .34, .4) : vec3(.05, .063, .078);
      vA = (.72 + rnd * .28) * vis * smoothstep(-.8, -3.2, mv.z);
    }`;
  const fs = `
    precision mediump float;
    uniform float uAlpha; varying vec3 vCol; varying float vA;
    void main(){
      float d = length(gl_PointCoord - .5);
      float a = smoothstep(.5, .3, d) * vA * uAlpha;
      if (a < .01) discard;
      gl_FragColor = vec4(mix(vec3(.97, .97, .96), vCol, .2 + .8 * uAlpha) * a, a);
    }`;
  const sh = (type, src) => { const o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  const setup = () => {
    prog = gl.createProgram();
    gl.attachShader(prog, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, fs));
    gl.bindAttribLocation(prog, 0, 'position'); gl.linkProgram(prog); gl.useProgram(prog);
    const buf = (data, name, size, usage) => { const b = gl.createBuffer(), loc = gl.getAttribLocation(prog, name); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, usage); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0); return b; };
    bufP = buf(P, 'position', 3, gl.DYNAMIC_DRAW); buf(R1, 'rnd', 1, gl.STATIC_DRAW); bufV = buf(V, 'vis', 1, gl.DYNAMIC_DRAW);
    uProj = gl.getUniformLocation(prog, 'uProj'); uSize = gl.getUniformLocation(prog, 'uSize'); uDpr = gl.getUniformLocation(prog, 'uDpr'); uAlpha = gl.getUniformLocation(prog, 'uAlpha');
    maxPt = Math.min(30 * dpr, gl.getParameter(gl.ALIASED_POINT_SIZE_RANGE)[1]);
    gl.uniform1f(gl.getUniformLocation(prog, 'uMax'), maxPt); gl.uniform1f(uSize, small ? 2.3 : 2.5); gl.uniform1f(uDpr, dpr);
    gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.clearColor(.969, .969, .961, 1);
  };
  setup();
  canvas.addEventListener('webglcontextlost', e => e.preventDefault());
  canvas.addEventListener('webglcontextrestored', () => { setup(); resize(); });
}

// One frame of sand. Between two sections every grain drifts off its shape into a calm dust field that fills the
// background, floats there for a moment and then gathers into the next shape. While a shape holds, it breathes:
// a slow wave runs through it and every grain shimmers a little. Dust sections simply keep the field.
const mA = { elements: new Float32Array(16) }, mB = { elements: new Float32Array(16) };
const ease = u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const field = (i, t, o) => {
  const hw = viewW / 2, hh = viewH / 2, r = R1[i];
  const x0 = DU[i * 3] * hw * 1.08, y0 = DU[i * 3 + 1] * hh * 1.08;
  o[0] = x0 + Math.sin(t * .13 + y0 * .5 + r * 6.3) * .35;
  o[1] = y0 + Math.cos(t * .11 + x0 * .4 + r * 4.1) * .28;
  o[2] = DU[i * 3 + 2] * 1.6;
};
const xf = (S, e, i, o) => {
  const x = S[i * 3], y = S[i * 3 + 1], z = S[i * 3 + 2];
  o[0] = e[0] * x + e[4] * y + e[8] * z + e[12]; o[1] = e[1] * x + e[5] * y + e[9] * z + e[13]; o[2] = e[2] * x + e[6] * y + e[10] * z + e[14];
};
const pa = [0, 0, 0], pb = [0, 0, 0], ps = [0, 0, 0];
const place = (shape, dust, S, e, i, t, o) => {
  if (dust) { field(i, t, o); return 0; }
  xf(S, e, i, o);
  const r = R1[i];
  o[0] += Math.sin(t * .9 + r * 40) * .012; o[1] += Math.sin(o[0] * 1.4 - t * 1.1) * .035 + Math.cos(t * .8 + r * 30) * .012;
  return 1;
};
function sandStep(o, t) {
  const SA = shapes[o.a], SB = shapes[o.b], eA = mA.elements, eB = mB.elements, F = o.f;
  const mx = mouse.wx, my = mouse.wy;
  for (let i = 0; i < N; i++) {
    let x, y, z, solid;
    const d = F7[i] * .15;
    const t1 = F <= 0 ? 0 : ease(clamp((F - d) / .42)), t2 = F <= 0 ? 0 : ease(clamp((F - .43 - d) / .42));
    if (t2 >= 1) { solid = place(o.b, o.dB, SB, eB, i, t, pb); x = pb[0]; y = pb[1]; z = pb[2]; }
    else if (t1 <= 0 && !o.sky) { solid = place(o.a, o.dA, SA, eA, i, t, pa); x = pa[0]; y = pa[1]; z = pa[2]; }
    else {
      field(i, t, ps);
      if (t2 > 0) {
        const sb = place(o.b, o.dB, SB, eB, i, t, pb);
        x = ps[0] + (pb[0] - ps[0]) * t2; y = ps[1] + (pb[1] - ps[1]) * t2; z = ps[2] + (pb[2] - ps[2]) * t2; solid = sb * t2;
      } else if (o.sky) { x = ps[0]; y = ps[1]; z = ps[2]; solid = 0; }
      else {
        const sa = place(o.a, o.dA, SA, eA, i, t, pa);
        x = pa[0] + (ps[0] - pa[0]) * t1; y = pa[1] + (ps[1] - pa[1]) * t1; z = pa[2] + (ps[2] - pa[2]) * t1; solid = sa * (1 - t1);
      }
    }
    const dx = x - mx, dy = y - my, md = Math.sqrt(dx * dx + dy * dy);
    if (md < 1.3 && md > 1e-4) { const k = (1 - smooth(md / 1.3)) * .45 / md; x += dx * k; y += dy * k; }
    P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z;
    V[i] = .38 + .62 * solid; // grains in the background field are lighter and smaller
  }
}

const resize = () => {
  measure();
  if (!renderer) return;
  canvas.width = Math.round(vw * dpr); canvas.height = Math.round(vh * dpr); gl.viewport(0, 0, canvas.width, canvas.height);
  const aspect = vw / vh, f = 1 / Math.tan(FOV * Math.PI / 360), near = .1, far = 100;
  proj.fill(0); proj[0] = f / aspect; proj[5] = f; proj[10] = (far + near) / (near - far); proj[11] = -1; proj[14] = 2 * far * near / (near - far);
  if (prog) gl.uniformMatrix4fv(uProj, false, proj);
  viewH = 2 * Math.tan(FOV * Math.PI / 360) * CAMZ; viewW = viewH * aspect;
  gScale = portrait ? Math.min(.9, viewW / 6.4) : Math.min(1.12, viewW / 10.5);
};
addEventListener('resize', resize);
addEventListener('load', measure);
new ResizeObserver(() => measure()).observe(document.body);
resize();

/* ================= loader ================= */
const pct = $('#pct'), ldbar = $('#ldbar'); let p = 0, loaded = false; const t0 = performance.now();
// The shapes are ready once we get here; wait only for the display fonts (not for images further down the page).
const fontsReady = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
Promise.race([fontsReady, new Promise(r => setTimeout(r, 2500))]).then(() => { loaded = true; });

/* ================= main loop ================= */
let lastW = innerWidth, lastH = innerHeight, sy = scrollY, curState = stateAt(sy), last = performance.now(), intro = reduce ? 1 : 0;
const cs = { rx: 0, ry: 0, dim: 1 };
// world matrix of a sculpture: where it sits, how far it has turned, plus a slow idle sway and the mouse tilt.
// On a phone it is centred in the free band above the text of its section and scaled to fit that band.
const buildM = (m, k, shape, x, rot, t) => {
  let sc = gScale, py = 0;
  if (portrait && box[shape]) {
    const b = box[shape];
    sc = Math.min(viewW * .96 / b.w, viewH * .5 / b.h, 1);
    py = -b.cy * sc;
  }
  // rotation X·Y·Z (Euler XYZ), uniform scale, then translation; column-major like WebGL expects
  const rx = .15 + Math.sin(t * .2) * .1 + cs.rx * .25, ry = (reduce ? 0 : rot) + Math.sin(t * .25) * .12 + cs.ry * .4, rz = Math.sin(t * .15) * .04;
  const a = Math.cos(rx), b = Math.sin(rx), c = Math.cos(ry), d = Math.sin(ry), e = Math.cos(rz), f = Math.sin(rz);
  const ae = a * e, af = a * f, be = b * e, bf = b * f, M = m.elements;
  M[0] = c * e * sc; M[4] = -c * f * sc; M[8] = d * sc;
  M[1] = (af + be * d) * sc; M[5] = (ae - bf * d) * sc; M[9] = -b * c * sc;
  M[2] = (bf - ae * d) * sc; M[6] = (be + af * d) * sc; M[10] = a * c * sc;
  M[12] = portrait ? 0 : x * viewW; M[13] = py; M[14] = 0; M[3] = M[7] = M[11] = 0; M[15] = 1;
  return m;
};
const mouse = { x: 0, y: 0, wx: 99, wy: 99 };
addEventListener('pointermove', e => { mouse.x = e.clientX / vw - .5; mouse.y = e.clientY / vh - .5; mouse.wx = mouse.x * viewW; mouse.wy = -mouse.y * viewH; }, { passive: true });
document.addEventListener('pointerleave', () => { mouse.wx = mouse.wy = 99; });

function frame(now) {
  const dt = Math.min(.05, (now - last) / 1000); last = now;
  // loader
  if (root.classList.contains('loading')) {
    const target = loaded ? 100 : Math.min(92, (now - t0) / 16);
    p += (target - p) * (loaded ? .35 : .12); pct.textContent = Math.round(p); ldbar.style.width = p + '%';
    if (loaded && p > 99) { pct.textContent = 100; root.classList.remove('loading'); introT = 0; }
  } else if (introT >= 0) introT += dt;

  // smoothed scroll gives the scrubbed, weighty feel
  const k = reduce ? 1 : 1 - Math.pow(.0009, dt);
  sy += (scrollY - sy) * k; if (Math.abs(scrollY - sy) < .1) sy = scrollY;
  curState = stateAt(sy);
  updateText(sy, now);

  if (finePointer && (Math.abs(cur.tx - cur.x) > .1 || Math.abs(cur.ty - cur.y) > .1)) { cur.x += (cur.tx - cur.x) * .2; cur.y += (cur.ty - cur.y) * .2; cursor.style.transform = `translate3d(${cur.x}px,${cur.y}px,0)`; }

  if (renderer) {
    if (innerWidth !== lastW || innerHeight !== lastH) { lastW = innerWidth; lastH = innerHeight; resize(); }
    const s = curState;
    if (introT >= 0) intro = Math.min(1, intro + dt * (reduce ? 10 : .34));
    if (s.f > 0) intro = 1; // someone scrolled during the intro: skip it
    if (barsDirty && shapesReady) { barsArray(barScale, shapes[5]); barsDirty = false; }
    const kk = 1 - Math.pow(.02, dt), t = now / 1000;
    cs.rx += (mouse.y - cs.rx) * kk; cs.ry += (mouse.x - cs.ry) * kk;
    const kA = keys[s.kA] || keys[0], kB = keys[s.kB] || keys[0];
    buildM(mA, kA, s.a, s.xA, s.rA, t); buildM(mB, kB, s.b, s.xB, s.rB, t);
    let o;
    if (intro < 1) { mB.elements.set(mA.elements); o = { a: s.a, b: s.a, dA: 0, dB: s.dA, sky: 1, f: introT < 0 ? .43 : .43 + intro * .57 }; }
    else o = { a: s.a, b: s.b, dA: s.dA, dB: s.dB, sky: 0, f: reduce ? (s.f < .5 ? 0 : 1) : s.f };
    sandStep(o, t);
    cs.dim += (s.dim * (portrait ? .3 : 1) - cs.dim) * kk;
    gl.uniform1f(uAlpha, cs.dim);
    gl.bindBuffer(gl.ARRAY_BUFFER, bufP); gl.bufferSubData(gl.ARRAY_BUFFER, 0, P);
    gl.bindBuffer(gl.ARRAY_BUFFER, bufV); gl.bufferSubData(gl.ARRAY_BUFFER, 0, V);
    gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.POINTS, 0, N);
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
