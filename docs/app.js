// DOP · scroll-driven particle site
// One smoothed scroll value drives everything: the pinned scenes, the text, the bridges and the particle sculptures.
import * as THREE from './vendor/three.module.min.js';

const CONTACT_EMAIL = 'kontakt@dop.example'; // change here, it updates everywhere

const root = document.documentElement;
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
const setMenu = open => { menu.setAttribute('aria-expanded', open); menu.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen'); sheet.classList.toggle('open', open); };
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

// form: opens the mail program with a prepared message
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

/* ================= calculator ================= */
const hIn = $('#h'), rIn = $('#r');
const eur = n => Math.round(n).toLocaleString('de-DE') + ' €';
let barScale = .45, barsDirty = true;
const calc = () => {
  const hours = +hIn.value * 48, year = hours * +rIn.value;
  $('#hOut').textContent = hIn.value + ' Std.';
  $('#rOut').textContent = eur(+rIn.value);
  $('#yOut').textContent = eur(year);
  $('#tOut').textContent = hours.toLocaleString('de-DE') + ' Stunden, die Ihr Team zurückbekommt';
  $('#fOut').textContent = 'In 5 Jahren: ' + eur(year * 5);
  [hIn, rIn].forEach(i => i.style.setProperty('--p', ((i.value - i.min) / (i.max - i.min) * 100) + '%'));
  barScale = clamp(Math.sqrt(year / 60000), .22, 1); barsDirty = true;
};
hIn.addEventListener('input', calc); rIn.addEventListener('input', calc); calc();

/* ================= scroll keys ================= */
const sections = $$('main > section');
const scenes = sections.filter(s => s.classList.contains('scene')).map(el => ({
  el, chars: $$('.split .c', el), fx: $$('.fx', el), hero: el.classList.contains('hero'), work: el.classList.contains('work'), exp: el.classList.contains('exp'), id: el.id
}));
const track = $('#track'), workSec = $('#projekte');
const bridges = $$('.bridge');
const flowLis = $$('#flow li'), chatMs = $$('#chat .m'), mq = $('#mq');
const hudLabel = $('#hudLabel'), hudNum = $('#hudNum'), hudBar = $('#hudBar');
let keys = [], docH = 1;

const measure = () => {
  vh = innerHeight; vw = innerWidth;
  root.style.setProperty('--vh', vh + 'px');
  portrait = vw / vh < .8 || vw <= 760;
  // projects: give the section enough height to scroll the whole track sideways
  const over = Math.max(0, track.scrollWidth - vw);
  workSec.style.height = (vh * (portrait ? 1.6 : 1.5) + over * 1.1) + 'px';
  let prevShape = 0, rotBase = 0;
  keys = sections.map(el => {
    const top = el.offsetTop, H = el.offsetHeight, scene = el.classList.contains('scene');
    let hs, he;
    if (scene) { const len = H - vh; hs = el.classList.contains('hero') ? -1 : top + len * .26; he = top + len * .58; }
    else { hs = top - vh * .45; he = Math.max(hs + 1, top + H - vh * .8); }
    const dust = el.dataset.dust ? 1 : 0;
    const shape = el.dataset.shape !== undefined ? +el.dataset.shape : prevShape;
    prevShape = shape;
    const k = { el, top, H, hs, he, shape, dust, x0: +(el.dataset.x0 || 0), x1: +(el.dataset.x1 || el.dataset.x0 || 0), rot: +(el.dataset.rot || 0) * .5, rotBase, dim: +((portrait && el.dataset.mdim) || el.dataset.dim || 1), label: el.dataset.label || '' };
    rotBase += k.rot;
    return k;
  });
  docH = document.documentElement.scrollHeight - vh;
};

// particle state for a given scroll position.
// In a hold both ends are the same sculpture. Between two sections, A is how the old one left and B is how the new one arrives;
// f runs 0 to 1 and the shader lets every grain crumble off A, fall like sand and settle into B from the bottom up.
const stateAt = y => {
  const k0 = keys[0];
  const s = { a: k0.shape, b: k0.shape, f: 0, dA: k0.dust, dB: k0.dust, dust: k0.dust, xA: k0.x0, xB: k0.x0, rA: 0, rB: 0, dim: k0.dim, bridge: -1, bridgeT: 0, label: k0.label, idx: 0 };
  for (let i = 0; i < keys.length; i++) {
    const k = keys[i], n = keys[i + 1];
    if (y <= k.he || !n) {
      const t = k.he > k.hs ? clamp((y - k.hs) / (k.he - k.hs)) : 0, x = lerp(k.x0, k.x1, t), r = k.rot * (t - .5);
      Object.assign(s, { a: k.shape, b: k.shape, f: 0, dA: k.dust, dB: k.dust, dust: k.dust, xA: x, xB: x, rA: r, rB: r, dim: k.dim, label: k.label, idx: i });
      return s;
    }
    if (y < n.hs) {
      const f = clamp((y - k.he) / Math.max(1, n.hs - k.he));
      Object.assign(s, { a: k.shape, b: n.shape, f, dA: k.dust, dB: n.dust, dust: lerp(k.dust, n.dust, smooth(f)), xA: k.x1, xB: n.x0, rA: k.rot * .5, rB: -n.rot * .5,
        dim: lerp(k.dim, n.dim, smooth(f)), label: f < .5 ? k.label : n.label, idx: f < .5 ? i : i + 1 });
      if (i < bridges.length) { s.bridge = i; s.bridgeT = f; }
      return s;
    }
  }
  return s;
};

/* ================= text choreography ================= */
let introT = -1; // seconds since the loader finished
const setChars = (chars, a, b, blur) => {
  const n = chars.length || 1;
  for (let i = 0; i < chars.length; i++) {
    const o = i / n;
    const ai = smooth(a * 1.7 - o * .7), bi = smooth(b * 1.7 - o * .7);
    const c = chars[i].style;
    const y = (1 - ai) * 70 - bi * 50;
    c.transform = `translate3d(0,${y}%,0) rotate(${(1 - ai) * 8 - bi * 4}deg)`;
    c.opacity = ai * (1 - bi);
    if (blur) c.filter = (ai < 1 || bi > 0) ? `blur(${(1 - ai) * 12 + bi * 12}px)` : 'none';
  }
};
const setFx = (els, a, b, blur) => els.forEach((el, j) => {
  const ai = smooth(a * 1.6 - j * .14 - .1), bi = smooth(b * 1.6 - (els.length - 1 - j) * .1);
  el.style.transform = `translate3d(0,${(1 - ai) * 46 - bi * 36}px,0)`;
  el.style.opacity = ai * (1 - bi);
  if (blur) el.style.filter = (ai < 1 || bi > 0) ? `blur(${(1 - ai) * 10 + bi * 8}px)` : 'none';
});

const updateText = (y, now) => {
  const blur = !portrait && !reduce;
  scenes.forEach(sc => {
    const el = sc.el, top = el.offsetTop, len = el.offsetHeight - vh;
    if (y < top - vh * 1.2 || y > top + el.offsetHeight + vh * .2) return; // off screen
    const q = clamp((y - top) / Math.max(1, len));
    let a = smooth((q - .06) / .2), b = smooth((q - .6) / .14);
    if (sc.hero) a = introT < 0 ? 0 : clamp((introT - .5) / 1.3);
    if (sc.work) b = 0;
    if (reduce) { a = 1; b = 0; }
    setChars(sc.chars, a, b, blur);
    setFx(sc.fx, a, b, blur);
    if (sc.id === 'automation') flowLis.forEach((li, i) => li.classList.toggle('on', q > .22 + i * .09));
    if (sc.id === 'ki') chatMs.forEach((m, i) => { const t = smooth((q - .3 - i * .12) / .1) * (1 - b); m.style.opacity = t; m.style.transform = `translateY(${(1 - t) * 14}px)`; });
    if (sc.exp) {
      mq.style.transform = `translate3d(${lerp(15, -55, q)}%,0,0)`;
      mq.style.opacity = smooth(q / .12) * (1 - smooth((q - .86) / .12));
    }
    if (sc.work) {
      const over = Math.max(0, track.scrollWidth - vw);
      const t = smooth(clamp((q - .12) / .8));
      track.style.transform = `translate3d(${-over * t}px,0,0)`;
      [...track.children].forEach(c => {
        const r = c.getBoundingClientRect(), mid = (r.left + r.width / 2) / vw - .5;
        c.style.transform = reduce ? '' : `perspective(1200px) rotateY(${mid * -14}deg) scale(${1 - Math.abs(mid) * .08})`;
      });
    }
  });
  // bridge sentences during the stardust moment
  const s = curState;
  bridges.forEach((br, i) => {
    let o = 0;
    if (s.bridge === i) o = smooth((s.bridgeT - .22) / .18) * (1 - smooth((s.bridgeT - .6) / .18));
    br.style.opacity = o;
    br.style.transform = `translate3d(0,${(1 - o) * 20}px,0) scale(${.96 + o * .04})`;
    br.style.filter = blur && o < 1 ? `blur(${(1 - o) * 10}px)` : 'none';
  });
  hudLabel.textContent = s.label; hudNum.textContent = String(s.idx + 1).padStart(2, '0');
  hudBar.style.width = (clamp(y / docH) * 100) + '%';
};

/* ================= particles ================= */
const small = Math.min(innerWidth, innerHeight) < 700;
const N = small ? 12000 : 22000;
let seed = 11;
const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const gauss = () => (rnd() + rnd() + rnd() - 1.5) / 1.5;
// sorts a shape's grains from bottom to top (with a little noise), so grain i sits at about the same height in every shape
const byHeight = o => {
  const n = o.length / 3, idx = new Array(n);
  for (let k = 0; k < n; k++) idx[k] = [o[k * 3 + 1] + Math.sin(k * 12.9898) * .12, o[k * 3], o[k * 3 + 1], o[k * 3 + 2]];
  idx.sort((a, b) => a[0] - b[0]);
  for (let k = 0; k < n; k++) { o[k * 3] = idx[k][1]; o[k * 3 + 1] = idx[k][2]; o[k * 3 + 2] = idx[k][3]; }
  return o;
};
const fill = fn => { const o = new Float32Array(N * 3); for (let k = 0; k < N; k++) { const p = fn(k); o[k * 3] = p[0]; o[k * 3 + 1] = p[1]; o[k * 3 + 2] = p[2]; } return o; };

async function logoShape() {
  const img = new Image(); img.src = 'assets/dop-logo.svg'; await img.decode();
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

let renderer = null;
try { renderer = new THREE.WebGLRenderer({ canvas: $('#gl'), antialias: false, powerPreference: 'high-performance' }); }
catch (e) { $('#gl').remove(); }

const dpr = Math.min(devicePixelRatio || 1, small ? 1.6 : 2);
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(40, 1, .1, 100); cam.position.z = 8.5;
let geo = null, uni = null, viewW = 1, viewH = 1, gScale = 1;

if (renderer) {
  renderer.setPixelRatio(dpr); renderer.setClearColor(0xf7f7f5, 1);
  const shapes = [await logoShape(), laptopShape(), gearsShape(), bubbleShape(), globeShape(), barsArray(barScale, new Float32Array(N * 3)), towerShape()].map(byHeight);
  seed = 5;
  geo = new THREE.BufferGeometry();
  shapes.forEach((s, i) => geo.setAttribute('s' + i, new THREE.BufferAttribute(s, 3)));
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
  const r1 = new Float32Array(N), dust = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { r1[i] = rnd(); dust[i * 3] = rnd() * 2 - 1; dust[i * 3 + 1] = rnd() * 2 - 1; dust[i * 3 + 2] = rnd() * 2 - 1; }
  geo.setAttribute('rnd', new THREE.BufferAttribute(r1, 1));
  const rk = new Float32Array(N); for (let i = 0; i < N; i++) rk[i] = i / N;
  geo.setAttribute('rank', new THREE.BufferAttribute(rk, 1));
  geo.setAttribute('dust', new THREE.BufferAttribute(dust, 3));
  uni = {
    uA: { value: 0 }, uB: { value: 0 }, uF: { value: 0 }, uDA: { value: 0 }, uDB: { value: 0 }, uSky: { value: 1 },
    uMA: { value: new THREE.Matrix4() }, uMB: { value: new THREE.Matrix4() },
    uView: { value: new THREE.Vector2(5, 3) }, uTime: { value: 0 }, uSize: { value: small ? 2.7 : 2.5 }, uDpr: { value: dpr },
    uAlpha: { value: 1 }, uMouse: { value: new THREE.Vector2(99, 99) }
  };
  const mat = new THREE.ShaderMaterial({
    uniforms: uni, transparent: true, depthWrite: false, depthTest: false, blending: THREE.NormalBlending,
    vertexShader: `
      attribute vec3 s0; attribute vec3 s1; attribute vec3 s2; attribute vec3 s3; attribute vec3 s4; attribute vec3 s5; attribute vec3 s6;
      attribute float rnd; attribute float rank; attribute vec3 dust;
      uniform float uA, uB, uF, uDA, uDB, uSky, uTime, uSize, uDpr; uniform vec2 uView, uMouse; uniform mat4 uMA, uMB;
      varying vec3 vCol; varying float vA;
      vec3 sh(float i){ if(i<.5) return s0; if(i<1.5) return s1; if(i<2.5) return s2; if(i<3.5) return s3; if(i<4.5) return s4; if(i<5.5) return s5; return s6; }
      // the resting place between sculptures: a low dune of sand along the bottom edge, with a thin trickle still falling
      vec3 dune(){
        float x = dust.x * uView.x * 1.04;
        if (rnd > .93) {
          float span = uView.y * 2. + 1.4;
          float y = uView.y + .7 - mod(uTime * (.22 + fract(rnd * 37.) * .3) + (dust.y + 1.) * span, span);
          return vec3(x + sin(uTime * .6 + rnd * 40.) * .06, y, 0.);
        }
        float h = .55 + .3 * sin(x * .8 + 1.3) + .18 * sin(x * 2.1 + .4);
        return vec3(x, -uView.y + .04 + pow(rank, 1.6) * h * .95, dust.z * .25);
      }
      void main(){
        float top = uView.y + .8, bot = -uView.y - .8, span = top - bot;
        vec3 pA = uSky > .5 ? vec3(dust.x * uView.x * 1.1, top, 0.) : uDA > .5 ? dune() : (uMA * vec4(sh(uA), 1.)).xyz;
        vec3 pB = uDB > .5 ? dune() : (uMB * vec4(sh(uB), 1.)).xyz;
        if (uSky > .5) pA = vec3(pB.x + (fract(rnd * 17.) - .5) * .3, top, 0.);
        float nyB = clamp((pB.y + uView.y) / (2. * uView.y), 0., 1.);
        // every grain gets its own short slot: the next shape is filled from its base upwards,
        // so at any moment only a thin stream of grains is in the air and the old shape thins out grain by grain
        float slot = clamp(rank * .9 + fract(rnd * 7.) * .1, 0., 1.);
        float dur = .2;
        float u = clamp((uF - slot * (1. - dur)) / dur, 0., 1.);
        float fl = sin(u * 3.14159);
        vec3 p = pA;
        if (u > 0.) {
          // sand only ever falls straight down. If the grain has to move sideways or upwards,
          // it drops out of the bottom of the screen and rains back in from the top above its target.
          float wrap = (pB.y > pA.y - .05 || abs(pB.x - pA.x) > .5) ? 1. : 0.;
          float dOut = pA.y - bot, D = wrap > .5 ? dOut + (top - pB.y) : pA.y - pB.y;
          float e = u * u * (3. - 2. * u);
          float d = D * mix(e, u * u, .35);
          d = min(d, D);
          float y, x;
          if (wrap > .5) { if (d < dOut) { y = pA.y - d; x = pA.x; } else { y = top - (d - dOut); x = pB.x; } }
          else { y = pA.y - d; x = mix(pA.x, pB.x, e); }
          x += fl * (fract(rnd * 91.) - .5) * .12;
          p = vec3(x, y, mix(pA.z, pB.z, e) * (1. - fl));
          if (u >= 1.) p = pB;
        }
        p += vec3(sin(uTime * .7 + rnd * 50.), cos(uTime * .6 + rnd * 40.), 0.) * .008;
        vec2 d = p.xy - uMouse; float md = length(d);
        p.xy += normalize(d + 1e-4) * smoothstep(1.3, 0., md) * .45 * (1. - fl);
        vec4 mv = viewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mv;
        gl_PointSize = min(uSize * (.6 + rnd * .8) * uDpr * (9. / -mv.z), 30. * uDpr);
        // DOP colours: near-black ink, slate, and a few grains of the cool DOP blue
        float c = fract(rnd * 53.);
        vCol = c > .9 ? vec3(.36, .6, .74) : c > .7 ? vec3(.3, .34, .4) : vec3(.05, .063, .078);
        vA = (.72 + rnd * .28) * smoothstep(-.8, -3.2, mv.z) * (1. + fl * .3);
      }`,
    fragmentShader: `
      uniform float uAlpha; varying vec3 vCol; varying float vA;
      void main(){
        float d = length(gl_PointCoord - .5);
        float a = smoothstep(.5, .3, d) * vA * uAlpha;
        if (a < .01) discard;
        gl_FragColor = vec4(mix(vec3(.97, .97, .96), vCol, .2 + .8 * uAlpha), a);
      }`
  });
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; scene.add(pts);
}

const resize = () => {
  measure();
  if (!renderer) return;
  renderer.setSize(vw, vh, false);
  cam.aspect = vw / vh; cam.updateProjectionMatrix();
  viewH = 2 * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) * cam.position.z; viewW = viewH * cam.aspect;
  uni.uView.value.set(viewW / 2, viewH / 2);
  gScale = portrait ? Math.min(.9, viewW / 6.4) : Math.min(1.12, viewW / 10.5);
};
addEventListener('resize', resize);
addEventListener('load', measure);
new ResizeObserver(() => measure()).observe(document.body);
resize();

/* ================= loader ================= */
const pct = $('#pct'), ldbar = $('#ldbar'); let p = 0, loaded = false; const t0 = performance.now();
addEventListener('load', () => setTimeout(() => { loaded = true; }, reduce ? 0 : 300));
if (document.readyState === 'complete') setTimeout(() => { loaded = true; }, 300);
setTimeout(() => { loaded = true; }, 6000);

/* ================= main loop ================= */
let sy = scrollY, curState = stateAt(sy), last = performance.now(), intro = reduce ? 1 : 0;
const cs = { rx: 0, ry: 0, dim: 1 };
const _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _s = new THREE.Vector3();
// world matrix of a sculpture: where it sits, how far it has turned, plus a slow idle sway and the mouse tilt
const buildM = (m, x, rot, t) => {
  _p.set(portrait ? 0 : x * viewW, portrait ? viewH * .2 : 0, 0);
  _e.set(.15 + Math.sin(t * .2) * .1 + cs.rx * .25, (reduce ? 0 : rot) + Math.sin(t * .25) * .12 + cs.ry * .4, Math.sin(t * .15) * .04);
  _q.setFromEuler(_e); _s.setScalar(gScale);
  return m.compose(_p, _q, _s);
};
const mouse = { x: 0, y: 0, wx: 99, wy: 99 };
addEventListener('pointermove', e => { mouse.x = e.clientX / vw - .5; mouse.y = e.clientY / vh - .5; mouse.wx = mouse.x * viewW; mouse.wy = -mouse.y * viewH; }, { passive: true });
document.addEventListener('pointerleave', () => { mouse.wx = mouse.wy = 99; });

function frame(now) {
  const dt = Math.min(.05, (now - last) / 1000); last = now;
  // loader
  if (root.classList.contains('loading')) {
    const target = loaded ? 100 : Math.min(92, (now - t0) / 16);
    p += (target - p) * .1; pct.textContent = Math.round(p); ldbar.style.width = p + '%';
    if (loaded && p > 99.5) { pct.textContent = 100; root.classList.remove('loading'); introT = 0; }
  } else if (introT >= 0) introT += dt;

  // smoothed scroll gives the scrubbed, weighty feel
  const k = reduce ? 1 : 1 - Math.pow(.0009, dt);
  sy += (scrollY - sy) * k; if (Math.abs(scrollY - sy) < .1) sy = scrollY;
  curState = stateAt(sy);
  updateText(sy, now);

  if (finePointer) { cur.x += (cur.tx - cur.x) * .2; cur.y += (cur.ty - cur.y) * .2; cursor.style.transform = `translate3d(${cur.x}px,${cur.y}px,0)`; }

  if (renderer) {
    const s = curState;
    if (introT >= 0) intro = Math.min(1, intro + dt * (reduce ? 10 : .34));
    if (s.f > 0) intro = 1; // someone scrolled during the intro: skip it
    if (barsDirty) { barsArray(barScale, geo.attributes.s5.array); geo.attributes.s5.needsUpdate = true; barsDirty = false; }
    const kk = 1 - Math.pow(.02, dt), t = now / 1000;
    cs.rx += (mouse.y - cs.rx) * kk; cs.ry += (mouse.x - cs.ry) * kk;
    buildM(uni.uMA.value, s.xA, s.rA, t); buildM(uni.uMB.value, s.xB, s.rB, t);
    if (intro < 1) {
      // first visit: the sand rains in from above and settles into the logo
      uni.uSky.value = 1; uni.uB.value = s.a; uni.uDB.value = s.dA; uni.uMB.value.copy(uni.uMA.value);
      uni.uF.value = introT < 0 ? 0 : intro;
    } else {
      uni.uSky.value = 0; uni.uA.value = s.a; uni.uB.value = s.b; uni.uDA.value = s.dA; uni.uDB.value = s.dB;
      uni.uF.value = reduce ? (s.f < .5 ? 0 : 1) : s.f;
      if (uni.uF.value >= 1) { uni.uA.value = s.b; uni.uDA.value = s.dB; uni.uMA.value.copy(uni.uMB.value); uni.uF.value = 0; }
    }
    uni.uTime.value = t;
    cs.dim += (s.dim * (portrait ? 1 - s.dust * .35 : 1) - cs.dim) * kk;
    uni.uAlpha.value = cs.dim;
    uni.uMouse.value.set(mouse.wx, mouse.wy);
    renderer.render(scene, cam);
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
