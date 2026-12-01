/* Offline renderer for the DOP intro video (not loaded by the website).
   Only the O of the DOP mark is used. Every frame is a pure function of t, so
   tools/render-intro.js can render frames in parallel and encode a smooth 60 fps video.

   0.3 – 2.6 s  thin cables run in from the left and right edges and touch the O
   1.9 – 4.4 s  from each touch point a wireframe spreads slowly over the O
   2.6 – 5.0 s  behind the wireframe the O becomes solid
   4.0 – 5.6 s  the mist lifts: snowy landscape, soft shadow; cables and lines fade
   5.8 – 7.4 s  the O sinks back into the mist (the page text then comes in front) */
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const q = new URLSearchParams(location.search);
const W = +q.get('w') || 1920, H = +q.get('h') || 1080, PR = +q.get('pr') || 1;
const BG = q.get('bg') || 'bg-16x9.jpg';
const portrait = H > W;
export const DURATION = 7.6;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(PR);
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.VSMShadowMap;
document.body.appendChild(renderer.domElement);

const VEIL = new THREE.Color(0xd2d7dc);
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(VEIL.clone(), 0);
const camera = new THREE.PerspectiveCamera(portrait ? 44 : 30, W / H, 0.1, 400);
camera.position.set(0, 0.55, 14);
camera.lookAt(0, 0.35, 0);
scene.add(camera);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;

scene.add(new THREE.HemisphereLight(0xffffff, 0xc9d1d9, 0.9));
const sun = new THREE.DirectionalLight(0xffffff, 1.5);
sun.position.set(-4, 9, 7);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30 });
sun.shadow.radius = 14; sun.shadow.blurSamples = 25; sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------- backdrop photo, cover-fitted, with a mist veil over it ---------- */
const bgUniforms = { uMap: { value: null }, uVeil: { value: 1 }, uVeilCol: { value: VEIL } };
const bgPlane = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
  uniforms: bgUniforms, depthWrite: false, depthTest: false, toneMapped: false, fog: false,
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `uniform sampler2D uMap; uniform float uVeil; uniform vec3 uVeilCol; varying vec2 vUv;
    void main(){ vec3 c = texture2D(uMap, vUv).rgb; gl_FragColor = vec4(mix(c, uVeilCol, uVeil), 1.);
#include <colorspace_fragment>
}`
}));
bgPlane.renderOrder = -10; bgPlane.frustumCulled = false;
const BGD = 300, bgH = 2 * BGD * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
bgPlane.scale.set(bgH * camera.aspect, bgH, 1); bgPlane.position.z = -BGD;
camera.add(bgPlane);

const loadBg = () => new Promise((res, rej) => {
  const img = new Image();
  img.onload = () => {
    const c = document.createElement('canvas'); c.width = W * PR; c.height = H * PR;
    const s = Math.max(c.width / img.width, c.height / img.height) * (portrait ? 1 : 1.12), dw = img.width * s, dh = img.height * s;
    const x = c.getContext('2d'); x.imageSmoothingQuality = 'high';
    x.drawImage(img, (c.width - dw) / 2, (c.height - dh) / 2 + (portrait ? 0 : dh * 0.04), dw, dh);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    bgUniforms.uMap.value = tex; res();
  };
  img.onerror = rej; img.src = BG;
});

/* ---------- the O ---------- */
const R = 2, RIN = R * 0.68, DEPTH = 0.62;
const O = new THREE.Group(); scene.add(O);
const fitScale = portrait ? 0.78 : 1;
O.scale.setScalar(fitScale);
O.position.set(0, 0.45, 0);

const MAXT = 6;
const reveal = {
  uShift: { value: new THREE.Vector3() },
  uTime: { value: 0 }, uSpeed: { value: 1.05 }, uLag: { value: 0.75 },
  uTouch: { value: Array.from({ length: MAXT }, () => new THREE.Vector3()) },
  uStart: { value: new Array(MAXT).fill(99) }
};
const FRONT = `
  float revealFront(vec3 p){
    float f = 1e5;
    for (int i = 0; i < ${MAXT}; i++) {
      if (uStart[i] > 90.0) continue;
      float r = max(0.0, uTime - uStart[i]) * uSpeed;
      f = min(f, distance(p - uShift, uTouch[i]) - r + (uTime < uStart[i] ? 1e4 : 0.0));
    }
    return f;
  }`;
const REVEAL_DECL = `uniform vec3 uShift; uniform float uTime; uniform float uSpeed; uniform float uLag; uniform vec3 uTouch[${MAXT}]; uniform float uStart[${MAXT}]; varying vec3 vWP;\n${FRONT}\n`;

// fine frosted surface: a normal map from layered noise
const frost = (() => {
  const N = 512, c = document.createElement('canvas'); c.width = c.height = N;
  const x = c.getContext('2d'), img = x.createImageData(N, N);
  let s = 11; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  const h = new Float32Array(N * N);
  for (const [cell, amp] of [[64, 1], [24, 0.6], [8, 0.35]]) {
    const g = N / cell, grid = Array.from({ length: (g + 1) * (g + 1) }, rnd);
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const gx = i / cell, gy = j / cell, x0 = Math.floor(gx), y0 = Math.floor(gy), fx = gx - x0, fy = gy - y0;
      const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy), at = (a, b) => grid[(b % g) * (g + 1) + (a % g)];
      h[j * N + i] += amp * ((at(x0, y0) * (1 - u) + at(x0 + 1, y0) * u) * (1 - v) + (at(x0, y0 + 1) * (1 - u) + at(x0 + 1, y0 + 1) * u) * v);
    }
  }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const dx = h[j * N + (i + 1) % N] - h[j * N + (i + N - 1) % N], dy = h[((j + 1) % N) * N + i] - h[((j + N - 1) % N) * N + i];
    const k = (j * N + i) * 4; img.data[k] = 128 - dx * 90; img.data[k + 1] = 128 - dy * 90; img.data[k + 2] = 255; img.data[k + 3] = 255;
  }
  x.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(0.6, 0.6); return t;
})();

const objMat = new THREE.MeshPhysicalMaterial({
  color: 0xf3f5f8, roughness: 0.42, metalness: 0, clearcoat: 0.55, clearcoatRoughness: 0.35,
  sheen: 0.5, sheenRoughness: 0.6, sheenColor: new THREE.Color(0xdfe9f2), envMapIntensity: 0.85,
  normalMap: frost, normalScale: new THREE.Vector2(0.12, 0.12)
});
objMat.onBeforeCompile = (s) => {
  Object.assign(s.uniforms, reveal);
  s.vertexShader = 'varying vec3 vWP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  s.fragmentShader = REVEAL_DECL + s.fragmentShader
    .replace('void main() {', 'void main() {\n  float solidF = revealFront(vWP) + uLag;\n  if (solidF > 0.0) discard;')
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += vec3(0.9, 0.95, 1.0) * exp(-pow(solidF / 0.16, 2.0)) * 0.22;');
};
// the shadow must follow the reveal as well
const depthMat = new THREE.MeshDistanceMaterial();
const shadowDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
shadowDepth.onBeforeCompile = (s) => {
  Object.assign(s.uniforms, reveal);
  s.vertexShader = 'varying vec3 vWP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  s.fragmentShader = REVEAL_DECL + s.fragmentShader.replace('void main() {', 'void main() {\n  if (revealFront(vWP) + uLag > 0.0) discard;');
};

const edgePos = [];
const addEdges = (geo, m) => { const p = geo.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m); edgePos.push(v.x, v.y, v.z); } };
const addMesh = (geo) => { const m = new THREE.Mesh(geo, objMat); m.castShadow = true; m.receiveShadow = true; m.customDepthMaterial = shadowDepth; m.customDistanceMaterial = depthMat; O.add(m); return m; };
const corner = (r, a) => new THREE.Vector2(r * Math.cos(a), r * Math.sin(a));
const ext = { depth: DEPTH, bevelEnabled: true, bevelThickness: 0.07, bevelSize: 0.055, bevelSegments: 8, curveSegments: 12 };
for (let k = 0; k < 6; k++) {
  const a0 = Math.PI / 2 + k * Math.PI / 3, a1 = a0 + Math.PI / 3;
  for (const h of [0, 0.5]) {
    const at = (r, t) => corner(r, a0).lerp(corner(r, a1), t);
    let pts = [at(R, h), at(R, h + 0.5), at(RIN, h + 0.5), at(RIN, h)];
    const c = pts.reduce((s, p) => s.add(p), new THREE.Vector2()).multiplyScalar(0.25);
    pts = pts.map(p => p.clone().sub(c).multiplyScalar(0.94).add(c));
    const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts), ext); g.translate(0, 0, -DEPTH / 2);
    const m = addMesh(g);
    const flat = new THREE.ExtrudeGeometry(new THREE.Shape(pts), { depth: DEPTH + 0.12, bevelEnabled: false }); flat.translate(0, 0, -(DEPTH + 0.12) / 2);
    addEdges(new THREE.EdgesGeometry(flat, 30), m.matrix);
  }
}
const rc = 0.39 * R, len = 0.66 * R, w = 0.2 * R;
for (let k = 0; k < 3; k++) {
  const t = k * 2 * Math.PI / 3;
  const m = addMesh(new THREE.CapsuleGeometry(w / 2, len - w, 16, 48));
  m.position.set(rc * Math.cos(t), rc * Math.sin(t), 0); m.rotation.z = t; m.updateMatrix();
  addEdges(new THREE.WireframeGeometry(new THREE.CapsuleGeometry(w / 2, len - w, 3, 10)), m.matrix);
}

// wireframe lines that spread from the touch points
const lineUni = Object.assign({ uFade: { value: 1 } }, reveal);
const edgeGeo = new THREE.BufferGeometry(); edgeGeo.setAttribute('position', new THREE.Float32BufferAttribute(edgePos, 3));
const edges = new THREE.LineSegments(edgeGeo, new THREE.ShaderMaterial({
  uniforms: lineUni, transparent: true, depthWrite: false,
  vertexShader: 'varying vec3 vWP; void main(){ vec4 w = modelMatrix * vec4(position,1.); vWP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: REVEAL_DECL.replace('varying vec3 vWP;', 'varying vec3 vWP; uniform float uFade;') + `
    void main(){ float f = revealFront(vWP); if (f > 0.0) discard;
      float head = exp(-pow(f / 0.12, 2.0));
      vec3 col = mix(vec3(1.0), vec3(0.86, 0.95, 1.0), head);
      gl_FragColor = vec4(col, (0.8 + 0.2 * head) * uFade); }`
}));
O.add(edges);
O.updateMatrixWorld(true);

/* ---------- cables from the left and right edges ---------- */
const halfW = () => { const d = camera.position.z, h = d * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)); return { x: h * camera.aspect, y: h }; };
const hw = halfW();
const sx = R * Math.cos(Math.PI / 6) * fitScale, oy = O.position.y;
const cableDefs = [
  // side, touch y (local), start y (screen fraction), start z, start time, travel time
  [-1, 0.85, 0.55, -1.5, 0.30, 2.0], [-1, -0.05, -0.15, 1.2, 0.55, 1.95], [-1, -0.8, -0.75, -0.4, 0.75, 1.9],
  [1, 0.6, 0.35, 0.8, 0.40, 2.05], [1, -0.3, -0.45, -1.8, 0.65, 1.9], [1, 1.0, 0.9, 0.2, 0.85, 1.75]
];
const ease = x => x < 0.5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2;
const cables = cableDefs.map(([side, ty, sy, sz, st, dur], i) => {
  const end = new THREE.Vector3(side * sx * 1.005, oy + ty * fitScale, 0.05);
  const start = new THREE.Vector3(side * (hw.x * 1.25 + 1), sy * hw.y * 1.1 + oy, sz);
  const mid1 = new THREE.Vector3(side * hw.x * 0.72, THREE.MathUtils.lerp(start.y, end.y, 0.35) - 0.55 - i * 0.04, sz * 0.6);
  const mid2 = new THREE.Vector3(side * (sx + hw.x * 0.28), THREE.MathUtils.lerp(start.y, end.y, 0.8) - 0.2, sz * 0.2 + 0.05);
  const curve = new THREE.CatmullRomCurve3([start, mid1, mid2, end], false, 'centripetal');
  const u = { uProg: { value: 0 }, uFade: { value: 1 } };
  const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 700, portrait ? 0.02 : 0.015, 12, false), new THREE.ShaderMaterial({
    uniforms: u, transparent: true,
    vertexShader: 'varying vec2 vUv; varying vec3 vN; void main(){ vUv = uv; vN = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: `uniform float uProg; uniform float uFade; varying vec2 vUv; varying vec3 vN;
      void main(){ if (vUv.x > uProg) discard;
        float lit = 0.72 + 0.28 * max(dot(vN, normalize(vec3(-0.3, 0.8, 0.6))), 0.0);
        float head = exp(-pow((uProg - vUv.x) / 0.018, 2.0)) * step(uProg, 0.999);
        vec3 col = vec3(0.56, 0.61, 0.67) * lit;
        col = mix(col, vec3(1.0, 1.0, 1.0), head);
        gl_FragColor = vec4(col, uFade);
#include <colorspace_fragment>
}`
  }));
  scene.add(mesh);
  // a soft point of light rides on the tip while the cable travels
  const tip = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDot(), color: 0xffffff, transparent: true, depthWrite: false, opacity: 0, fog: false }));
  tip.scale.setScalar(0.35); scene.add(tip);
  reveal.uTouch.value[i].copy(end);
  reveal.uStart.value[i] = st + dur;
  return { u, curve, st, dur, tip };
});
function softDot() {
  if (softDot.t) return softDot.t;
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(0.3, 'rgba(235,246,255,.45)'); g.addColorStop(1, 'rgba(235,246,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return (softDot.t = new THREE.CanvasTexture(c));
}

/* ---------- soft shadow on the snow ---------- */
const catcher = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: 0, color: 0x50606f }));
catcher.rotation.x = -Math.PI / 2; catcher.position.y = oy - 2.35 * fitScale; catcher.receiveShadow = true;
scene.add(catcher);

/* ---------- timeline ---------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const sm = (a, b, t) => { const x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x); };

window.renderAt = (t) => {
  reveal.uTime.value = t;
  const lineFade = 1 - sm(4.6, 5.6, t);
  cables.forEach(c => {
    const k = ease(clamp((t - c.st) / c.dur));
    c.u.uProg.value = k; c.u.uFade.value = lineFade;
    const p = c.curve.getPointAt(Math.max(0.0001, k));
    c.tip.position.copy(p);
    c.tip.material.opacity = (k > 0 && k < 1 ? 0.85 : k >= 1 ? 0.85 * Math.exp(-(t - c.st - c.dur) * 4) : 0) * lineFade;
  });
  lineUni.uFade.value = 1 - sm(4.4, 5.4, t);

  const world = sm(4.0, 5.6, t), back = sm(5.8, 7.4, t);
  bgUniforms.uVeil.value = 1 - 0.92 * world + 0.3 * back;
  catcher.material.opacity = 0.2 * world * (1 - 0.6 * back);
  O.position.set(0, oy + 0.45 * back, -5 * back);
  reveal.uShift.value.set(0, 0.45 * back, -5 * back); // reveal is measured in the O's own frame
  scene.fog.density = 0.02 * back;
  camera.position.z = 14.2 - 0.5 * sm(0, 6, t);
  camera.lookAt(0, 0.35, 0);
  renderer.render(scene, camera);
};
window.ready = loadBg().then(() => { const t = parseFloat(q.get('t')); window.renderAt(isNaN(t) ? 0 : t); return true; });
