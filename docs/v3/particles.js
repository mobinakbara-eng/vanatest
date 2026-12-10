// Particle sculptures that morph as the page scrolls.
// Shapes: 0 DOP logo · 1 laptop · 2 automation network · 3 AI orb · 4 Berlin TV tower
import * as THREE from './vendor/three.module.min.js';

const canvas = document.getElementById('gl');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = Math.min(innerWidth, innerHeight) < 700;
const N = small ? 9000 : 16000;

// seeded random so every visit draws the same sculptures
let seed = 7;
const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const gauss = () => (rnd() + rnd() + rnd() - 1.5) / 1.5;

/* ---------- shapes ---------- */
async function logoShape() {
  const img = new Image(); img.src = 'assets/dop-logo.svg';
  await img.decode();
  const W = 400, H = 196, c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d'); x.drawImage(img, 0, 0, W, H);
  const d = x.getImageData(0, 0, W, H).data, pts = [];
  for (let j = 0; j < H; j += 1) for (let i = 0; i < W; i += 1) if (d[(j * W + i) * 4 + 3] > 120) pts.push(i, j);
  const out = new Float32Array(N * 3), s = 5.2 / W;
  for (let k = 0; k < N; k++) {
    const q = Math.floor(rnd() * pts.length / 2) * 2;
    out[k * 3] = (pts[q] + rnd() - W / 2) * s;
    out[k * 3 + 1] = -(pts[q + 1] + rnd() - H / 2) * s;
    out[k * 3 + 2] = gauss() * 0.22;
  }
  return out;
}

function laptopShape() {
  const out = new Float32Array(N * 3), W = 3.6, Hs = 2.25, D = 2.3, tilt = -0.32;
  const ui = [ // [x0,y0,x1,y1] blocks on the screen, in 0..1 screen coords
    [.06, .86, .94, .9], [.06, .52, .55, .74], [.06, .44, .4, .48], [.06, .3, .26, .37], [.6, .34, .94, .76], [.06, .08, .3, .22], [.35, .08, .64, .22], [.69, .08, .94, .22]];
  const ct = Math.cos(tilt), st = Math.sin(tilt);
  for (let k = 0; k < N; k++) {
    let x, y, z; const r = rnd();
    if (r < 0.5) { // screen
      let u, v;
      if (rnd() < 0.55) { const b = ui[Math.floor(rnd() * ui.length)]; u = b[0] + rnd() * (b[2] - b[0]); v = b[1] + rnd() * (b[3] - b[1]); }
      else if (rnd() < 0.5) { const e = Math.floor(rnd() * 4); u = e < 2 ? rnd() : e - 2; v = e < 2 ? e : rnd(); }
      else { u = rnd(); v = rnd(); if (rnd() < .7) { k--; continue; } }
      const ly = v * Hs, lz = 0;
      x = (u - .5) * W; y = ly * ct - lz * st; z = ly * st + lz * ct;
    } else { // keyboard base
      let u = rnd(), v = rnd();
      if (r < 0.62) { const e = Math.floor(rnd() * 4); u = e < 2 ? rnd() : e - 2; v = e < 2 ? e : rnd(); }
      else if (r < 0.9) { u = .08 + Math.floor(rnd() * 14) / 14 * .84 + rnd() * .04; v = .12 + Math.floor(rnd() * 5) / 5 * .5 + rnd() * .06; }
      else { u = .35 + rnd() * .3; v = .72 + rnd() * .2; }
      x = (u - .5) * W * 1.04; y = 0; z = v * D;
    }
    out[k * 3] = x + gauss() * .012; out[k * 3 + 1] = y - 0.9 + gauss() * .012; out[k * 3 + 2] = z - 1.0 + gauss() * .012;
  }
  return out;
}

function networkShape() {
  const out = new Float32Array(N * 3), nodes = [];
  for (let i = 0; i < 16; i++) {
    const t = Math.acos(1 - 2 * (i + .5) / 16), p = Math.PI * (1 + Math.sqrt(5)) * i;
    const r = 1.6 + rnd() * .8;
    nodes.push([Math.sin(t) * Math.cos(p) * r * 1.25, Math.cos(t) * r * .85, Math.sin(t) * Math.sin(p) * r]);
  }
  nodes.push([0, 0, 0]);
  const edges = [];
  nodes.forEach((a, i) => nodes.forEach((b, j) => { if (j > i && Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 2.3) edges.push([a, b]); }));
  for (let k = 0; k < N; k++) {
    let x, y, z;
    if (rnd() < 0.42) {
      const n = nodes[Math.floor(rnd() * nodes.length)], big = n[0] === 0 && n[1] === 0 ? .42 : .17;
      const t = Math.acos(2 * rnd() - 1), p = rnd() * 6.283, r = big * (rnd() < .7 ? 1 : Math.cbrt(rnd()));
      x = n[0] + Math.sin(t) * Math.cos(p) * r; y = n[1] + Math.cos(t) * r; z = n[2] + Math.sin(t) * Math.sin(p) * r;
    } else {
      const [a, b] = edges[Math.floor(rnd() * edges.length)], t = rnd();
      x = a[0] + (b[0] - a[0]) * t + gauss() * .02; y = a[1] + (b[1] - a[1]) * t + gauss() * .02; z = a[2] + (b[2] - a[2]) * t + gauss() * .02;
    }
    out[k * 3] = x; out[k * 3 + 1] = y; out[k * 3 + 2] = z;
  }
  return out;
}

function orbShape() {
  const out = new Float32Array(N * 3);
  for (let k = 0; k < N; k++) {
    let x, y, z;
    if (rnd() < 0.72) {
      const i = k + .5, t = Math.acos(1 - 2 * (i / N)), p = Math.PI * (1 + Math.sqrt(5)) * i;
      const n = Math.sin(t * 5) * Math.cos(p * 3) * .12 + Math.sin(t * 11 + p) * .05;
      const r = 1.55 + n + (rnd() < .2 ? -rnd() * .6 : 0);
      x = Math.sin(t) * Math.cos(p) * r; y = Math.cos(t) * r; z = Math.sin(t) * Math.sin(p) * r;
    } else {
      const a = rnd() * 6.283, ring = rnd() < .5 ? 2.35 : 2.75, r = ring + gauss() * .06;
      const rx = Math.cos(a) * r, rz = Math.sin(a) * r, tilt = ring > 2.5 ? .45 : -.3;
      x = rx; y = rz * Math.sin(tilt); z = rz * Math.cos(tilt);
    }
    out[k * 3] = x; out[k * 3 + 1] = y; out[k * 3 + 2] = z;
  }
  return out;
}

function towerShape() {
  const out = new Float32Array(N * 3);
  for (let k = 0; k < N; k++) {
    let x, y, z; const r = rnd(), a = rnd() * 6.283;
    if (r < 0.34) { // shaft, slightly tapered
      y = -2.7 + rnd() * 3.45; const rad = .2 - (y + 2.7) * .025;
      x = Math.cos(a) * rad; z = Math.sin(a) * rad;
    } else if (r < 0.74) { // sphere
      const t = Math.acos(2 * rnd() - 1), rad = .62;
      x = Math.sin(t) * Math.cos(a) * rad; y = 1.25 + Math.cos(t) * rad; z = Math.sin(t) * Math.sin(a) * rad;
      if (Math.abs(Math.cos(t)) < .12 && rnd() < .5) { x *= 1.04; z *= 1.04; } // window band
    } else if (r < 0.84) { // upper shaft + antenna
      y = 1.85 + rnd() * 1.35; const rad = y < 2.2 ? .12 : .045;
      x = Math.cos(a) * rad; z = Math.sin(a) * rad;
    } else { // base building ring
      const rad = .55 + rnd() * .5; x = Math.cos(a) * rad; z = Math.sin(a) * rad; y = -2.7 + rnd() * .25;
    }
    out[k * 3] = x + gauss() * .015; out[k * 3 + 1] = y - .15; out[k * 3 + 2] = z + gauss() * .015;
  }
  return out;
}

/* ---------- scene ---------- */
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'high-performance' }); }
catch (e) { canvas.remove(); throw e; }
const dpr = Math.min(devicePixelRatio || 1, 2);
renderer.setPixelRatio(dpr);
renderer.setClearColor(0x04060a, 1);
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(40, 1, .1, 100); cam.position.z = 8.5;

const shapes = [await logoShape(), laptopShape(), networkShape(), orbShape(), towerShape()];
const geo = new THREE.BufferGeometry();
shapes.forEach((s, i) => geo.setAttribute('s' + i, new THREE.BufferAttribute(s, 3)));
geo.setAttribute('position', new THREE.BufferAttribute(shapes[0].slice(), 3));
const r1 = new Float32Array(N), col = new Float32Array(N * 3), dir = new Float32Array(N * 3);
const ice = new THREE.Color('#8cc3de'), white = new THREE.Color('#f2f7fb'), ember = new THREE.Color('#e9a46a'), deep = new THREE.Color('#3f6f9a');
for (let i = 0; i < N; i++) {
  r1[i] = rnd();
  const q = rnd(), c = q < .5 ? ice : q < .72 ? white : q < .9 ? deep : ember;
  col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  const t = Math.acos(2 * rnd() - 1), p = rnd() * 6.283;
  dir[i * 3] = Math.sin(t) * Math.cos(p); dir[i * 3 + 1] = Math.cos(t); dir[i * 3 + 2] = Math.sin(t) * Math.sin(p);
}
geo.setAttribute('rnd', new THREE.BufferAttribute(r1, 1));
geo.setAttribute('col', new THREE.BufferAttribute(col, 3));
geo.setAttribute('dir', new THREE.BufferAttribute(dir, 3));

const uni = { uT: { value: 0 }, uTime: { value: 0 }, uSize: { value: small ? 2.3 : 2.1 }, uDpr: { value: dpr }, uAlpha: { value: 1 }, uMouse: { value: new THREE.Vector3(99, 99, 0) }, uIntro: { value: 0 } };
const mat = new THREE.ShaderMaterial({
  uniforms: uni, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `
    attribute vec3 s0; attribute vec3 s1; attribute vec3 s2; attribute vec3 s3; attribute vec3 s4;
    attribute float rnd; attribute vec3 col; attribute vec3 dir;
    uniform float uT, uTime, uSize, uDpr, uIntro; uniform vec3 uMouse;
    varying vec3 vCol; varying float vA;
    vec3 shp(float i){ return i < .5 ? s0 : i < 1.5 ? s1 : i < 2.5 ? s2 : i < 3.5 ? s3 : s4; }
    void main(){
      float i = floor(uT), f = fract(uT);
      float e = f * f * (3. - 2. * f);
      // each particle leaves a little earlier or later: the shape dissolves instead of sliding
      float fe = clamp((e - rnd * .35) / .65, 0., 1.);
      vec3 p = mix(shp(i), shp(min(i + 1., 4.)), fe);
      float burst = sin(fe * 3.14159);
      p += dir * burst * (0.9 + rnd * 1.6);
      p += dir * (1. - uIntro) * (6. + rnd * 8.);
      p += vec3(sin(uTime * .6 + rnd * 40.), cos(uTime * .5 + rnd * 30.), sin(uTime * .4 + rnd * 20.)) * .018;
      vec4 wp = modelMatrix * vec4(p, 1.);
      vec2 d = wp.xy - uMouse.xy; float md = length(d);
      wp.xy += normalize(d + 1e-4) * smoothstep(1.3, 0., md) * .45;
      vec4 mv = viewMatrix * wp;
      gl_Position = projectionMatrix * mv;
      gl_PointSize = uSize * (.55 + rnd * .9) * uDpr * (9. / -mv.z) * (1. + burst * .6);
      vCol = col; vA = (.55 + rnd * .45) * (1. - burst * .35);
    }`,
  fragmentShader: `
    uniform float uAlpha; varying vec3 vCol; varying float vA;
    void main(){
      float d = length(gl_PointCoord - .5);
      float a = smoothstep(.5, .1, d) * vA * uAlpha;
      gl_FragColor = vec4(vCol * 1.15, a);
    }`
});
const pts = new THREE.Points(geo, mat);
pts.frustumCulled = false;
const group = new THREE.Group(); group.add(pts); scene.add(group);

// background stars
const SN = small ? 900 : 1800, sp = new Float32Array(SN * 3);
for (let i = 0; i < SN; i++) { sp[i * 3] = (rnd() - .5) * 60; sp[i * 3 + 1] = (rnd() - .5) * 40; sp[i * 3 + 2] = -10 - rnd() * 30; }
const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3));
const stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0x9fb7c9, size: 1.4 * dpr, sizeAttenuation: false, transparent: true, opacity: .55, depthWrite: false }));
scene.add(stars);

/* ---------- scroll anchors ---------- */
let anchors = [];
const measure = () => {
  anchors = [...document.querySelectorAll('[data-shape]')].map(el => {
    const r = el.getBoundingClientRect();
    return { y: r.top + scrollY + r.height / 2, s: +el.dataset.shape, x: +(el.dataset.x || 0), dim: +((portrait && el.dataset.mdim) || el.dataset.dim || 1) };
  });
};
const sample = y => {
  if (!anchors.length) return { s: 0, x: 0, dim: 1 };
  if (y <= anchors[0].y) return anchors[0];
  for (let i = 0; i < anchors.length - 1; i++) {
    const a = anchors[i], b = anchors[i + 1];
    if (y <= b.y) {
      let t = (y - a.y) / (b.y - a.y);
      t = Math.min(1, Math.max(0, (t - .2) / .6)); // hold each shape, then morph
      return { s: a.s + (b.s - a.s) * t, x: a.x + (b.x - a.x) * t, dim: a.dim + (b.dim - a.dim) * t };
    }
  }
  return anchors[anchors.length - 1];
};

/* ---------- size ---------- */
let viewW = 1, viewH = 1, portrait = false;
const resize = () => {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  cam.aspect = w / h; cam.updateProjectionMatrix();
  viewH = 2 * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) * cam.position.z; viewW = viewH * cam.aspect;
  portrait = w / h < .9;
  const sc = portrait ? Math.min(.8, viewW / 6.2) : Math.min(1.15, viewW / 12);
  group.scale.setScalar(sc);
  measure();
};
addEventListener('resize', resize); resize();
addEventListener('load', measure);
new ResizeObserver(measure).observe(document.body);

/* ---------- pointer ---------- */
const mouse = { x: 0, y: 0, wx: 99, wy: 99 };
addEventListener('pointermove', e => {
  mouse.x = e.clientX / innerWidth - .5; mouse.y = e.clientY / innerHeight - .5;
  mouse.wx = mouse.x * viewW; mouse.wy = -mouse.y * viewH;
}, { passive: true });
document.addEventListener('pointerleave', () => { mouse.wx = mouse.wy = 99; });

/* ---------- loop ---------- */
const cur = { s: 0, x: 0, dim: 1, rx: 0, ry: 0 };
let spinA = 0, last = performance.now(), running = true, intro = reduce ? 1 : 0;
document.addEventListener('visibilitychange', () => { running = !document.hidden; if (running) { last = performance.now(); requestAnimationFrame(loop); } });
function loop(now) {
  if (!running) return;
  const dt = Math.min(.05, (now - last) / 1000); last = now;
  const tgt = sample(scrollY + innerHeight / 2);
  const k = reduce ? 1 : 1 - Math.pow(.0025, dt);
  cur.s += (tgt.s - cur.s) * k; cur.x += (tgt.x - cur.x) * k; cur.dim += (tgt.dim - cur.dim) * k;
  if (!document.documentElement.classList.contains('loading')) intro = Math.min(1, intro + dt * .55);
  const ie = 1 - Math.pow(1 - intro, 3);
  uni.uT.value = cur.s; uni.uTime.value = now / 1000; uni.uIntro.value = ie;
  uni.uAlpha.value = (portrait ? .85 : 1) * cur.dim;
  group.position.x = portrait ? 0 : cur.x * viewW;
  group.position.y = portrait ? viewH * .3 : 0;
  const t = now / 1000;
  cur.ry += ((reduce ? 0 : Math.sin(t * .22) * .45) + mouse.x * .5 - cur.ry) * k;
  cur.rx += ((reduce ? 0 : Math.sin(t * .17) * .12) + mouse.y * .3 - cur.rx) * k;
  // the network and the orb also turn slowly on their own
  const w = reduce ? 0 : Math.max(0, 1 - Math.abs(cur.s - 2.5) / 1.2);
  spinA += dt * .22 * w;
  group.rotation.set(cur.rx + .12, cur.ry + spinA, 0);
  uni.uMouse.value.set(mouse.wx, mouse.wy, 0);
  stars.rotation.y = scrollY * .00008; stars.position.y = scrollY * .0012;
  renderer.render(scene, cam);
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
