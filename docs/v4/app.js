// DOP · scroll-driven particle site
// One smoothed scroll value drives everything: the pinned scenes, the text, the bridges and the particle sculptures.
import * as THREE from './vendor/three.module.min.js';

const CONTACT_EMAIL = 'kontakt@dop.example'; // change here, it updates everywhere

const root = document.documentElement;
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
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
    if (scene) { const len = H - vh; hs = el.classList.contains('hero') ? -1 : top + len * .14; he = top + len * .8; }
    else { hs = top - vh * .45; he = Math.max(hs + 1, top + H - vh * .8); }
    const dust = el.dataset.dust ? 1 : 0;
    const shape = el.dataset.shape !== undefined ? +el.dataset.shape : prevShape;
    prevShape = shape;
    const k = { el, top, H, hs, he, shape, dust, x0: +(el.dataset.x0 || 0), x1: +(el.dataset.x1 || el.dataset.x0 || 0), rot: +(el.dataset.rot || 0), rotBase, dim: +(el.dataset.dim || 1), label: el.dataset.label || '' };
    rotBase += k.rot;
    return k;
  });
  docH = document.documentElement.scrollHeight - vh;
};

// particle state for a given scroll position
const stateAt = y => {
  const s = { a: keys[0].shape, b: keys[0].shape, f: 0, burst: 0, dust: keys[0].dust, x: keys[0].x0, rot: 0, dim: keys[0].dim, bridge: -1, bridgeT: 0, label: keys[0].label, idx: 0 };
  for (let i = 0; i < keys.length; i++) {
    const k = keys[i], n = keys[i + 1];
    if (y <= k.he || !n) {
      const t = k.he > k.hs ? clamp((y - k.hs) / (k.he - k.hs)) : 0;
      Object.assign(s, { a: k.shape, b: k.shape, f: 0, burst: 0, dust: k.dust, x: lerp(k.x0, k.x1, t), rot: k.rot * (t - .5), dim: k.dim, label: k.label, idx: i });
      return s;
    }
    if (y < n.hs) {
      const f = clamp((y - k.he) / Math.max(1, n.hs - k.he));
      Object.assign(s, { a: k.shape, b: n.shape, f, burst: k.shape !== n.shape ? 1 : 0, dust: lerp(k.dust, n.dust, smooth(f)), x: lerp(k.x1, n.x0, smooth(f)), rot: lerp(k.rot * .5, -n.rot * .5, smooth(f)), dim: lerp(k.dim, n.dim, f), label: f < .5 ? k.label : n.label, idx: f < .5 ? i : i + 1 });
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
    let a = smooth((q - .02) / .22), b = smooth((q - .74) / .17);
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
  return out;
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
const group = new THREE.Group(); scene.add(group);
let geo = null, uni = null, stars = null, viewW = 1, viewH = 1;

if (renderer) {
  renderer.setPixelRatio(dpr); renderer.setClearColor(0x030408, 1);
  const shapes = [await logoShape(), laptopShape(), gearsShape(), bubbleShape(), globeShape(), barsArray(barScale, new Float32Array(N * 3)), towerShape()];
  seed = 5;
  geo = new THREE.BufferGeometry();
  shapes.forEach((s, i) => geo.setAttribute('s' + i, new THREE.BufferAttribute(s, 3)));
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
  const r1 = new Float32Array(N), dust = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { r1[i] = rnd(); dust[i * 3] = rnd() * 2 - 1; dust[i * 3 + 1] = rnd() * 2 - 1; dust[i * 3 + 2] = -6 + Math.pow(rnd(), .8) * 12; }
  geo.setAttribute('rnd', new THREE.BufferAttribute(r1, 1));
  geo.setAttribute('dust', new THREE.BufferAttribute(dust, 3));
  uni = {
    uA: { value: 0 }, uB: { value: 0 }, uF: { value: 0 }, uBurst: { value: 0 }, uDust: { value: 1 }, uIntro: { value: 0 },
    uView: { value: new THREE.Vector2(5, 3) }, uTime: { value: 0 }, uSize: { value: small ? 3.2 : 3.0 }, uDpr: { value: dpr },
    uAlpha: { value: 1 }, uMouse: { value: new THREE.Vector2(99, 99) }
  };
  const mat = new THREE.ShaderMaterial({
    uniforms: uni, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `
      attribute vec3 s0; attribute vec3 s1; attribute vec3 s2; attribute vec3 s3; attribute vec3 s4; attribute vec3 s5; attribute vec3 s6;
      attribute float rnd; attribute vec3 dust;
      uniform float uA, uB, uF, uBurst, uDust, uIntro, uTime, uSize, uDpr; uniform vec2 uView, uMouse;
      varying vec3 vCol; varying float vA;
      vec3 sh(float i){ if(i<.5) return s0; if(i<1.5) return s1; if(i<2.5) return s2; if(i<3.5) return s3; if(i<4.5) return s4; if(i<5.5) return s5; return s6; }
      void main(){
        float fe = clamp((uF - rnd * .3) / .7, 0., 1.); fe = fe * fe * (3. - 2. * fe);
        vec3 p = mix(sh(uA), sh(uB), fe);
        // two-tone colour bands across the sculpture: gold, DOP blue, white sparks
        float band = sin(p.x * 1.05 + p.y * .85 + p.z * .9 + rnd * 1.4 + 1.2);
        vec3 gold = vec3(.95,.66,.27), blue = vec3(.27,.52,.92), ice = vec3(.62,.82,.95), white = vec3(1.);
        vec3 c = band > .18 ? mix(gold, vec3(1.,.82,.5), rnd) : band < -.18 ? mix(blue, ice, rnd) : mix(ice, white, .6);
        if (rnd > .955) c = white;
        vec4 wp = modelMatrix * vec4(p, 1.);
        float burst = uBurst * pow(sin(fe * 3.14159), .65);
        float dl = max(max(burst, uDust), 1. - uIntro);
        vec3 dw = vec3(dust.x * uView.x * 1.15, dust.y * uView.y * 1.1, dust.z);
        dw.x += sin(uTime * .07 + rnd * 40.) * .35; dw.y += cos(uTime * .09 + rnd * 30.) * .25;
        wp.xyz = mix(wp.xyz, dw, dl);
        wp.xyz += vec3(sin(uTime * .7 + rnd * 50.), cos(uTime * .6 + rnd * 40.), 0.) * .012;
        vec2 d = wp.xy - uMouse; float md = length(d);
        wp.xy += normalize(d + 1e-4) * smoothstep(1.4, 0., md) * .5 * (1. - dl);
        vec4 mv = viewMatrix * wp;
        gl_Position = projectionMatrix * mv;
        float sz = uSize * (.5 + rnd * .9) * uDpr * (9. / -mv.z);
        gl_PointSize = min(sz * (1. + burst * .5), 46. * uDpr);
        vCol = c;
        vA = (.75 + rnd * .5) * (1. - dl * .4) * smoothstep(-.8, -3.2, mv.z);
      }`,
    fragmentShader: `
      uniform float uAlpha; varying vec3 vCol; varying float vA;
      void main(){
        float d = length(gl_PointCoord - .5);
        float a = smoothstep(.5, .05, d);
        a = a * a * vA * uAlpha;
        gl_FragColor = vec4(vCol * (1. + smoothstep(.2, 0., d) * .6), a);
      }`
  });
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; group.add(pts);
  const SN = small ? 900 : 1800, sp = new Float32Array(SN * 3);
  for (let i = 0; i < SN; i++) { sp[i * 3] = (rnd() - .5) * 70; sp[i * 3 + 1] = (rnd() - .5) * 46; sp[i * 3 + 2] = -12 - rnd() * 30; }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3));
  stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xaebfd0, size: 1.3 * dpr, sizeAttenuation: false, transparent: true, opacity: .5, depthWrite: false }));
  scene.add(stars);
}

const resize = () => {
  measure();
  if (!renderer) return;
  renderer.setSize(vw, vh, false);
  cam.aspect = vw / vh; cam.updateProjectionMatrix();
  viewH = 2 * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) * cam.position.z; viewW = viewH * cam.aspect;
  uni.uView.value.set(viewW / 2, viewH / 2);
  group.scale.setScalar(portrait ? Math.min(.9, viewW / 6.4) : Math.min(1.12, viewW / 10.5));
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
let sy = scrollY, curState = stateAt(sy), last = performance.now(), intro = reduce ? 1 : 0, spin = 0;
const cs = { x: 0, rot: 0, rx: 0, ry: 0, dim: 1 };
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
    if (introT >= 0) intro = Math.min(1, intro + dt * (reduce ? 10 : .42));
    if (barsDirty) { barsArray(barScale, geo.attributes.s5.array); geo.attributes.s5.needsUpdate = true; barsDirty = false; }
    uni.uA.value = s.a; uni.uB.value = s.b; uni.uF.value = s.f;
    uni.uBurst.value = reduce ? 0 : s.burst; uni.uDust.value = s.dust;
    uni.uIntro.value = 1 - Math.pow(1 - intro, 3);
    uni.uTime.value = now / 1000;
    const kk = 1 - Math.pow(.02, dt);
    cs.dim += (s.dim * (portrait ? 1 - s.dust * .45 : 1) - cs.dim) * kk;
    uni.uAlpha.value = cs.dim;
    const tx = portrait ? 0 : s.x * viewW;
    group.position.x = tx; group.position.y = portrait ? viewH * .2 : 0;
    const t = now / 1000;
    spin = 0;
    cs.ry += ((reduce ? 0 : s.rot) + Math.sin(t * .25) * .12 + mouse.x * .4 - cs.ry) * kk;
    cs.rx += (Math.sin(t * .2) * .1 + mouse.y * .25 - cs.rx) * kk;
    group.rotation.set(cs.rx + .15, cs.ry + spin, Math.sin(t * .15) * .04);
    uni.uMouse.value.set(mouse.wx, mouse.wy);
    stars.rotation.z = sy * .00004; stars.position.y = sy * .0009;
    renderer.render(scene, cam);
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
