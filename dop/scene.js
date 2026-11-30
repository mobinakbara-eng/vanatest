/* DOP intro scene.
   Only the O of the logo is used: a hexagon of bevelled blocks with three capsules inside.
   Sequence (seconds from page start, synced with DOP.t0 from index.html):
   0.3  wireframe of the O is drawn, a thin network of lines appears around it
   1.2  a band of light runs over the O from top to bottom and leaves it solid
   2.3  fog, snowy ground and mist form around it, the lines fade
   3.3  one small star shines on a corner for one second
   4.2  the O sinks back into the fog; the page text comes in front of it */
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const DOP = window.DOP;
// ?t=3.2 freezes the intro at that second (for checking single moments)
const FREEZE = parseFloat(new URLSearchParams(location.search).get('t'));
const canvas = document.getElementById('scene');
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); }
catch (e) { throw e; }
const mobile = innerWidth < 760;
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, mobile ? 1.5 : 1.75));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.98;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const V = THREE.Vector3;
const BG0 = new THREE.Color(0xbcc4cc), BG1 = new THREE.Color(0xd3d9df);
const scene = new THREE.Scene();
scene.background = BG0.clone();
scene.fog = new THREE.FogExp2(BG0.clone(), 0.02);
const camera = new THREE.PerspectiveCamera(36, innerWidth / innerHeight, 0.1, 300);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

scene.add(new THREE.HemisphereLight(0xffffff, 0xaab5c0, 0.55));
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(-9, 4.5, 3);
sun.castShadow = true;
sun.shadow.mapSize.set(mobile ? 1024 : 2048, mobile ? 1024 : 2048);
Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02;
scene.add(sun);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth / 2, innerHeight / 2), 0.55, 0.5, 1.0);
composer.addPass(bloom);
composer.addPass(new OutputPass());

let seed = 7;
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;

/* ---------- ground: soft snow dunes, mountains far away in the fog ---------- */
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vnoise = (x, y) => {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};
const fbm = (x, y) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < 5; i++) { s += a * vnoise(x * f, y * f); f *= 2.03; a *= 0.5; } return s; };
const FLOOR_Y = -2.45;
const seg = mobile ? 170 : 240;
const fg = new THREE.PlaneGeometry(100, 100, seg, seg); fg.rotateX(-Math.PI / 2);
const fp = fg.attributes.position;
for (let i = 0; i < fp.count; i++) {
  const x = fp.getX(i), z = fp.getZ(i), r = Math.hypot(x, z);
  const dune = (fbm(x * 0.16, z * 0.16) - 0.5) * 2.0 * THREE.MathUtils.smoothstep(r, 2.5, 7);
  const mount = Math.pow(fbm(x * 0.035 + 3, z * 0.035), 2.2) * 26 * THREE.MathUtils.smoothstep(r, 14, 42) * (z < 4 ? 1 : 0.25);
  const grain = (vnoise(x * 1.7, z * 1.7) - 0.5) * 0.16 + (vnoise(x * 4.1, z * 4.1) - 0.5) * 0.06;
  fp.setY(i, dune + mount + grain);
}
fg.computeVertexNormals();
const floorMat = new THREE.MeshStandardMaterial({ color: 0xc4ccd4, roughness: 0.9, metalness: 0, transparent: true, opacity: 0 });
const floor = new THREE.Mesh(fg, floorMat);
floor.position.y = FLOOR_Y; floor.receiveShadow = true;
scene.add(floor);

/* ---------- the O ---------- */
const R = 2, RIN = R * 0.68, DEPTH = 0.62;
const O = new THREE.Group(), spin = new THREE.Group();
O.add(spin); scene.add(O);

const shared = { uCut: { value: 4 }, uGlow: { value: 1.4 }, uCol: { value: new THREE.Color(1.0, 1.0, 1.0) } };
const objMat = new THREE.MeshPhysicalMaterial({
  color: 0xf3f6f9, roughness: 0.32, metalness: 0, clearcoat: 0.75, clearcoatRoughness: 0.22,
  sheen: 0.6, sheenRoughness: 0.45, sheenColor: new THREE.Color(0xd9e7f2), envMapIntensity: 0.75
});
objMat.onBeforeCompile = (s) => {
  Object.assign(s.uniforms, shared);
  s.vertexShader = 'varying vec3 vWP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  s.fragmentShader = 'uniform float uCut; uniform float uGlow; uniform vec3 uCol; varying vec3 vWP;\n' + s.fragmentShader
    .replace('void main() {', 'void main() {\n  if (vWP.y < uCut) discard;')
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  float band = exp(-pow((vWP.y - uCut) / 0.22, 2.0));\n  totalEmissiveRadiance += uCol * band * uGlow;');
};

const wirePos = [];
const pushEdges = (geo, matrix) => {
  const p = geo.attributes.position, v = new V();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(matrix); wirePos.push(v.x, v.y, v.z); }
};
const ext = { depth: DEPTH, bevelEnabled: true, bevelThickness: 0.07, bevelSize: 0.055, bevelSegments: 5, curveSegments: 6 };
const corner = (r, a) => new THREE.Vector2(r * Math.cos(a), r * Math.sin(a));
for (let k = 0; k < 6; k++) {
  const a0 = Math.PI / 2 + k * Math.PI / 3, a1 = a0 + Math.PI / 3;
  for (const h of [0, 0.5]) {
    const at = (r, t) => corner(r, a0).lerp(corner(r, a1), t);
    let pts = [at(R, h), at(R, h + 0.5), at(RIN, h + 0.5), at(RIN, h)];
    const c = pts.reduce((s, p) => s.add(p), new THREE.Vector2()).multiplyScalar(0.25);
    pts = pts.map(p => p.clone().sub(c).multiplyScalar(0.93).add(c));
    const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts), ext);
    g.translate(0, 0, -DEPTH / 2);
    const m = new THREE.Mesh(g, objMat); m.castShadow = m.receiveShadow = true; spin.add(m);
    const flat = new THREE.ExtrudeGeometry(new THREE.Shape(pts), { depth: DEPTH + 0.1, bevelEnabled: false });
    flat.translate(0, 0, -(DEPTH + 0.1) / 2);
    pushEdges(new THREE.EdgesGeometry(flat, 30), m.matrix);
  }
}
const rc = 0.39 * R, len = 0.66 * R, w = 0.2 * R;
for (let k = 0; k < 3; k++) {
  const t = k * 2 * Math.PI / 3;
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(w / 2, len - w, 12, 28), objMat);
  m.position.set(rc * Math.cos(t), rc * Math.sin(t), 0); m.rotation.z = t; m.updateMatrix();
  m.castShadow = m.receiveShadow = true; spin.add(m);
  pushEdges(new THREE.WireframeGeometry(new THREE.CapsuleGeometry(w / 2, len - w, 2, 8)), m.matrix);
}
const wireGeo = new THREE.BufferGeometry(); wireGeo.setAttribute('position', new THREE.Float32BufferAttribute(wirePos, 3));
const wireMat = new THREE.LineBasicMaterial({ color: new THREE.Color(1.7, 1.8, 1.9), transparent: true, opacity: 0, fog: false, depthWrite: false });
const wire = new THREE.LineSegments(wireGeo, wireMat); spin.add(wire);
const WSEG = wirePos.length / 3;

/* ---------- thin network of lines around it, like a sketch of the space ---------- */
const netPts = [];
while (netPts.length < (mobile ? 90 : 150)) {
  const p = new V((rnd() * 2 - 1) * 11, (rnd() * 2 - 1) * 5.5, -8 + rnd() * 9);
  if (Math.hypot(p.x, p.y * 1.2) < 3 && p.z > -4) continue;
  netPts.push(p);
}
const netPos = [], seen = new Set();
netPts.forEach((p, i) => {
  netPts.map((q, j) => [j, p.distanceTo(q)]).filter(([j, d]) => j !== i && d < 3.2).sort((a, b) => a[1] - b[1]).slice(0, 3)
    .forEach(([j]) => { const key = i < j ? i + '-' + j : j + '-' + i; if (seen.has(key)) return; seen.add(key); netPos.push(p.x, p.y, p.z, netPts[j].x, netPts[j].y, netPts[j].z); });
});
const netGeo = new THREE.BufferGeometry(); netGeo.setAttribute('position', new THREE.Float32BufferAttribute(netPos, 3));
const netMat = new THREE.LineBasicMaterial({ color: new THREE.Color(1.5, 1.55, 1.6), transparent: true, opacity: 0, depthWrite: false });
scene.add(new THREE.LineSegments(netGeo, netMat));

/* ---------- mist at the base ---------- */
const soft = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.5, 'rgba(255,255,255,.45)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
})();
const mist = new THREE.Group(); scene.add(mist);
const mistMat = new THREE.SpriteMaterial({ map: soft, color: 0xffffff, transparent: true, opacity: 0, depthWrite: false });
for (let i = 0; i < (mobile ? 40 : 70); i++) {
  const s = new THREE.Sprite(mistMat), a = rnd() * Math.PI * 2, r = 1.6 + rnd() * 6;
  s.position.set(Math.cos(a) * r, FLOOR_Y + 0.1 + rnd() * 0.8, -1.5 - rnd() * 5);
  s.scale.setScalar(2 + rnd() * 3); s.userData = { a, r, sp: 0.02 + rnd() * 0.04 };
  mist.add(s);
}

/* ---------- the one small star ---------- */
const starTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  const halo = x.createRadialGradient(128, 128, 0, 128, 128, 90);
  halo.addColorStop(0, 'rgba(255,255,255,1)'); halo.addColorStop(0.12, 'rgba(210,240,255,.9)'); halo.addColorStop(0.4, 'rgba(120,200,240,.25)'); halo.addColorStop(1, 'rgba(120,200,240,0)');
  x.fillStyle = halo; x.fillRect(0, 0, 256, 256);
  x.translate(128, 128);
  for (const [rot, L] of [[0, 120], [Math.PI / 2, 120], [Math.PI / 4, 46], [-Math.PI / 4, 46]]) {
    x.save(); x.rotate(rot);
    const g = x.createLinearGradient(-L, 0, L, 0);
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g; x.beginPath(); x.moveTo(-L, 0); x.lineTo(0, -3.2); x.lineTo(L, 0); x.lineTo(0, 3.2); x.closePath(); x.fill();
    x.restore();
  }
  return new THREE.CanvasTexture(c);
})();
const star = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex, color: new THREE.Color(1.6, 1.75, 1.9), transparent: true, opacity: 0, depthTest: false, depthWrite: false, fog: false }));
star.position.set(R * Math.cos(Math.PI / 6) * 1.03, R * Math.sin(Math.PI / 6) * 1.03, DEPTH / 2 + 0.15);
spin.add(star);

/* ---------- timeline ---------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const sm = (a, b, t) => { const x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x); };
const inOut = x => x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2;
let mx = 0, my = 0, tmx = 0, tmy = 0;
addEventListener('pointermove', e => { tmx = e.clientX / innerWidth * 2 - 1; tmy = -(e.clientY / innerHeight * 2 - 1); }, { passive: true });

const fit = () => { const h = 2 * 11 * Math.tan(THREE.MathUtils.degToRad(18)), wv = h * camera.aspect; return Math.min(1, (wv * 0.72) / (2 * R)); };
let objScale = fit();

function frame(now) {
  const T = !isNaN(FREEZE) ? FREEZE : DOP.skipped ? Math.max(9, (now - DOP.t0) / 1000) : (now - DOP.t0) / 1000;
  const t = now / 1000;
  mx += (tmx - mx) * 0.04; my += (tmy - my) * 0.04;
  const p = clamp(scrollY / innerHeight);

  // wireframe and network
  const wireIn = sm(0.3, 0.9, T) * (1 - sm(2.5, 3.5, T));
  wireMat.opacity = wireIn;
  wireGeo.setDrawRange(0, Math.floor(WSEG * sm(0.3, 1.6, T) / 2) * 2);
  netMat.opacity = 0.55 * sm(0.6, 1.4, T) * (1 - sm(2.6, 3.8, T));

  // light band leaves the O solid, top to bottom
  shared.uCut.value = THREE.MathUtils.lerp(2.9, -2.9, inOut(clamp((T - 1.2) / 1.5))) + O.position.y;
  shared.uGlow.value = T < 2.7 ? 1.4 : 1.4 * Math.exp(-(T - 2.7) * 3);

  // the world forms around it
  const world = sm(2.2, 3.4, T);
  scene.background.copy(BG0).lerp(BG1, world);
  scene.fog.color.copy(scene.background);
  floorMat.opacity = sm(2.3, 3.4, T);
  floorMat.transparent = floorMat.opacity < 1;
  mistMat.opacity = 0.14 * sm(2.4, 3.3, T);
  mist.scale.setScalar(0.6 + 0.8 * sm(2.3, 4.6, T));
  mist.children.forEach(s => { s.userData.a += s.userData.sp * 0.016; s.position.x = Math.cos(s.userData.a) * s.userData.r; });

  // one small star, one second
  const g = clamp((T - 3.3) / 1.0), on = g > 0 && g < 1 ? Math.sin(Math.PI * g) : 0;
  star.material.opacity = on; star.material.rotation = g * 0.9;
  star.scale.setScalar(0.05 + 1.3 * on);

  // sink back into the fog
  const back = inOut(sm(4.2, 5.7, T));
  O.position.set(0, 0.15 + 0.9 * back + p * 1.5, -6 * back - p * 4);
  O.scale.setScalar(objScale * (0.97 + 0.03 * sm(1.2, 2.8, T)));
  scene.fog.density = 0.016 + 0.014 * back + 0.02 * p;
  spin.rotation.y = -0.38 + Math.sin(t * 0.32) * 0.18 * sm(3, 5, T) + mx * 0.18 + p * 1.2;
  spin.rotation.x = 0.06 + Math.sin(t * 0.27) * 0.04 - my * 0.08;

  camera.position.set(mx * 0.45, 1.9 + my * 0.25, 11.6 - 0.6 * sm(0, 3, T));
  camera.lookAt(0, -0.1, -2);
  bloom.strength = 0.25 + 0.3 * (1 - world);

  composer.render();
  requestAnimationFrame(frame);
}
function resize() {
  camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight, false); composer.setSize(innerWidth, innerHeight);
  bloom.resolution.set(innerWidth / 2, innerHeight / 2);
  objScale = fit();
}
addEventListener('resize', resize); resize();
requestAnimationFrame(frame);
