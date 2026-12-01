/* Offline renderer for the DOP intro video (not loaded by the website).
   Only the O of the DOP mark is used. Every frame is a pure function of t, so
   tools/render-intro.js can render frames in parallel and encode a smooth 60 fps video.

   0.1 – 2.3 s  thin cables run in from all four sides, sprout capillaries and touch the O
   on contact   the O is revealed from each touch point, and a glossy black venom starts there too,
                covering part of the O with thin tendrils; the cables darken slightly from the O outwards
                and sprout more, darker capillaries
   2.2 – 3.6 s  the mist lifts: snowy landscape, soft shadow; cables and lines fade
   4.2 – 5.6 s  the O sinks back into the mist, the venom withdraws and the O is white again */
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const q = new URLSearchParams(location.search);
const W = +q.get('w') || 1920, H = +q.get('h') || 1080, PR = +q.get('pr') || 1;
const BG = q.get('bg') || 'bg-16x9.jpg';
const portrait = H > W;
export const DURATION = 5.8;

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

const MAXT = 18;
const reveal = {
  uShift: { value: new THREE.Vector3() },
  uTime: { value: 0 }, uSpeed: { value: 1.8 }, uLag: { value: 0.45 },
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
/* venom: a glossy black living layer that crawls over the solid O from a few seeds,
   sending thin tendrils ahead of itself until it covers the whole surface */
const VENOM_GLSL = `
vec3 mod289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;} vec4 mod289(vec4 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 permute(vec4 x){return mod289(((x*34.0)+1.0)*x);} vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-0.85373472095314*r;}
float snoise(vec3 v){ const vec2 C=vec2(1.0/6.0,1.0/3.0); const vec4 D=vec4(0.0,0.5,1.0,2.0);
  vec3 i=floor(v+dot(v,C.yyy)); vec3 x0=v-i+dot(i,C.xxx); vec3 g=step(x0.yzx,x0.xyz); vec3 l=1.0-g;
  vec3 i1=min(g.xyz,l.zxy); vec3 i2=max(g.xyz,l.zxy); vec3 x1=x0-i1+C.xxx; vec3 x2=x0-i2+C.yyy; vec3 x3=x0-D.yyy;
  i=mod289(i); vec4 p=permute(permute(permute(i.z+vec4(0.0,i1.z,i2.z,1.0))+i.y+vec4(0.0,i1.y,i2.y,1.0))+i.x+vec4(0.0,i1.x,i2.x,1.0));
  float n_=0.142857142857; vec3 ns=n_*D.wyz-D.xzx; vec4 j=p-49.0*floor(p*ns.z*ns.z); vec4 x_=floor(j*ns.z); vec4 y_=floor(j-7.0*x_);
  vec4 x=x_*ns.x+ns.yyyy; vec4 y=y_*ns.x+ns.yyyy; vec4 h=1.0-abs(x)-abs(y); vec4 b0=vec4(x.xy,y.xy); vec4 b1=vec4(x.zw,y.zw);
  vec4 s0=floor(b0)*2.0+1.0; vec4 s1=floor(b1)*2.0+1.0; vec4 sh=-step(h,vec4(0.0)); vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy; vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
  vec3 p0=vec3(a0.xy,h.x); vec3 p1=vec3(a0.zw,h.y); vec3 p2=vec3(a1.xy,h.z); vec3 p3=vec3(a1.zw,h.w);
  vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3))); p0*=norm.x; p1*=norm.y; p2*=norm.z; p3*=norm.w;
  vec4 m=max(0.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.0); m=m*m;
  return 42.0*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3))); }
float fbm3(vec3 p){ float s=0.0,a=0.5; for(int i=0;i<4;i++){ s+=a*snoise(p); p*=2.07; a*=0.5; } return s; }
uniform float uVenomK; uniform float uVenomMax; uniform float uVenomSpeed; uniform vec3 uOrigin; uniform float uScl;
// the venom starts at each cable's touch point the moment the cable arrives
float venomCover(vec3 wp){
  vec3 q = wp - uShift;                                   // rest position, world units
  vec3 p = (q - uOrigin) / uScl;                          // the O's own frame, unscaled
  float warp = fbm3(p * 1.6 + 3.1) * 0.5;
  float cover = 0.0, ahead = 0.0;
  for (int i = 0; i < ${MAXT}; i++) {
    if (uStart[i] > 90.0) continue;
    float tt = uTime - uStart[i]; if (tt <= 0.0) continue;
    float h = fract(sin(float(i) * 12.9898) * 43758.5453);
    float r = min(uVenomMax * (0.45 + 0.55 * h), tt * uVenomSpeed) * uVenomK;
    float d = distance(q, uTouch[i]) / uScl + warp - r;
    cover = max(cover, smoothstep(0.03, -0.03, d) * step(0.02, r));
    ahead = max(ahead, smoothstep(0.55, 0.0, d) * step(-0.05, d) * step(0.02, r));
  }
  float ridge = 1.0 - abs(snoise(p * vec3(2.6, 2.6, 1.6) + vec3(7.0, 1.0, 3.0)));
  float ridge2 = 1.0 - abs(snoise(p * 5.3 + vec3(1.7, 9.2, 4.4)));
  float vein = max(smoothstep(0.955, 0.985, ridge), smoothstep(0.965, 0.99, ridge2) * 0.9) * ahead;
  return clamp(max(cover, vein), 0.0, 1.0);
}`;
const venomU = { uVenomK: { value: 1 }, uVenomMax: { value: 1.0 }, uVenomSpeed: { value: 1.7 }, uOrigin: { value: new THREE.Vector3(0, 0.45, 0) }, uScl: { value: fitScale } };
objMat.onBeforeCompile = (s) => {
  Object.assign(s.uniforms, reveal, venomU);
  s.vertexShader = 'varying vec3 vWP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  s.fragmentShader = REVEAL_DECL + VENOM_GLSL + "\n" + s.fragmentShader
    .replace('void main() {', 'void main() {\n  float solidF = revealFront(vWP) + uLag;\n  if (solidF > 0.0) discard;\n  float venom = venomCover(vWP);')
    .replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.012, 0.013, 0.016), venom);')
    .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n  roughnessFactor = mix(roughnessFactor, 0.16, venom);')
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += vec3(0.9, 0.95, 1.0) * exp(-pow(solidF / 0.16, 2.0)) * 0.22 * (1.0 - venom);');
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
// the ring is one piece: no seams or lines on the hexagon
{
  const ring = new THREE.Shape(Array.from({ length: 6 }, (_, k) => corner(R, Math.PI / 2 + k * Math.PI / 3)));
  ring.holes.push(new THREE.Path(Array.from({ length: 6 }, (_, k) => corner(RIN, Math.PI / 2 + k * Math.PI / 3)).reverse()));
  const g = new THREE.ExtrudeGeometry(ring, ext); g.translate(0, 0, -DEPTH / 2);
  const m = addMesh(g);
  // only the outline of the ring is drawn during the reveal
  const flat = new THREE.ExtrudeGeometry(ring, { depth: DEPTH + 0.12, bevelEnabled: false }); flat.translate(0, 0, -(DEPTH + 0.12) / 2);
  addEdges(new THREE.EdgesGeometry(flat, 30), m.matrix);
}
const rc = 0.39 * R, len = 0.66 * R, w = 0.2 * R;
for (let k = 0; k < 3; k++) {
  const t = k * 2 * Math.PI / 3;
  const m = addMesh(new THREE.CapsuleGeometry(w / 2, len - w, 16, 48));
  m.position.set(rc * Math.cos(t), rc * Math.sin(t), 0); m.rotation.z = t; m.updateMatrix();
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

/* ---------- cables from every side, each sprouting thin capillaries ---------- */
const halfW = () => { const d = camera.position.z, h = d * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)); return { x: h * camera.aspect, y: h }; };
const hw = halfW();
const oy = O.position.y;
let cs = 4242; const crnd = () => (cs = cs * 16807 % 2147483647) / 2147483647;
const lerp = THREE.MathUtils.lerp;
const ease = x => x < 0.5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2;
const easeInv = y => y < 0.5 ? Math.sqrt(y / 2) : 1 - Math.sqrt((1 - y) / 2);
// point on the hexagon's outline in a given direction (pointy-top hexagon, flat sides facing 0°, 60°, …)
const hexEdge = (a) => { const n = Math.round(a / (Math.PI / 3)) * (Math.PI / 3), r = R * Math.cos(Math.PI / 6) / Math.cos(a - n); return new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r); };
const tubeMat = (alphaTip) => new THREE.ShaderMaterial({
  uniforms: { uProg: { value: 0 }, uFade: { value: 1 }, uHead: { value: 1 }, uDark: { value: 0 }, uDarkFrom: { value: 1 } }, transparent: true, depthWrite: false,
  vertexShader: 'varying vec2 vUv; varying vec3 vN; void main(){ vUv = uv; vN = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
  fragmentShader: `uniform float uProg; uniform float uFade; uniform float uHead; uniform float uDark; uniform float uDarkFrom; varying vec2 vUv; varying vec3 vN;
    void main(){ if (vUv.x > uProg) discard;
      float lit = 0.72 + 0.28 * max(dot(vN, normalize(vec3(-0.3, 0.8, 0.6))), 0.0);
      float head = exp(-pow((uProg - vUv.x) / 0.02, 2.0)) * step(uProg, 0.999) * uHead;
      vec3 col = mix(vec3(0.56, 0.61, 0.67) * lit, vec3(1.0), head);
      // once the venom starts, a darker tone runs back up the cable from the O
      col = mix(col, vec3(0.16, 0.17, 0.2) * lit, uDark * smoothstep(uDarkFrom - 0.04, uDarkFrom, vUv.x));
      float a = uFade * (${alphaTip ? '1.0 - 0.85 * smoothstep(0.35, 1.0, vUv.x)' : '1.0'});
      gl_FragColor = vec4(col, a);
#include <colorspace_fragment>
}`
});
const sides = portrait ? [['L', 3], ['R', 3], ['T', 4], ['B', 4]] : [['L', 5], ['R', 5], ['T', 3], ['B', 3]];
const aim = { L: Math.PI, R: 0, T: Math.PI / 2, B: -Math.PI / 2 };
const cables = [], twigs = [];
let ti = 0;
sides.forEach(([side, n]) => {
  for (let j = 0; j < n; j++) {
    const spread = (j + 0.5) / n - 0.5;                       // -0.5 … 0.5 across the side
    const a = aim[side] + spread * 1.5 + (crnd() - 0.5) * 0.12; // where on the O it lands
    const e2 = hexEdge(a).multiplyScalar(1.01 * fitScale);
    const end = new THREE.Vector3(e2.x, oy + e2.y, 0.05);
    const horiz = side === 'L' || side === 'R', dir = side === 'L' || side === 'B' ? -1 : 1;
    const lat = (spread * 1.7 + (crnd() - 0.5) * 0.35);
    const start = horiz
      ? new THREE.Vector3(dir * (hw.x * 1.2 + 1), oy + lat * hw.y * 1.3, (crnd() - 0.5) * 4)
      : new THREE.Vector3(lat * hw.x * 1.3, oy + dir * (hw.y * 1.2 + 1), (crnd() - 0.5) * 4);
    const wob = () => (crnd() - 0.5) * (horiz ? hw.y : hw.x) * 0.35;
    const p1 = start.clone().lerp(end, 0.33), p2 = start.clone().lerp(end, 0.68), p3 = start.clone().lerp(end, 0.9);
    if (horiz) { p1.y += wob(); p2.y += wob() * 0.6; p3.y = lerp(p3.y, end.y, 0.6); } else { p1.x += wob(); p2.x += wob() * 0.6; p3.x = lerp(p3.x, end.x, 0.6); }
    p1.z *= 0.8; p2.z *= 0.4; p3.z = 0.1;
    const curve = new THREE.CatmullRomCurve3([start, p1, p2, p3, end], false, 'centripetal');
    const mat = tubeMat(false);
    scene.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 600, portrait ? 0.018 : 0.014, 10, false), mat));
    const st = 0.1 + crnd() * 0.8, dur = 1.0 + crnd() * 0.35;
    const tip = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDot(), color: 0xffffff, transparent: true, depthWrite: false, opacity: 0, fog: false }));
    tip.scale.setScalar(0.3); scene.add(tip);
    if (ti < MAXT) { reveal.uTouch.value[ti].copy(end); reveal.uStart.value[ti] = st + dur; ti++; }
    cables.push({ u: mat.uniforms, curve, st, dur, tip, arr: st + dur });
    const arr = st + dur;

    // capillaries: thin offshoots that sprout once the tip has passed, and end in the air
    const nb = 3 + Math.floor(crnd() * 4);
    for (let b = 0; b < nb; b++) {
      const at = 0.12 + crnd() * 0.68, base = curve.getPointAt(at), tan = curve.getTangentAt(at);
      const side2 = crnd() < 0.5 ? -1 : 1, ang = side2 * (0.45 + crnd() * 0.7);
      const d = new THREE.Vector3(tan.x * Math.cos(ang) - tan.y * Math.sin(ang), tan.x * Math.sin(ang) + tan.y * Math.cos(ang), (crnd() - 0.5) * 0.6).normalize();
      const L = 0.35 + crnd() * 1.1;
      const q1 = base.clone().addScaledVector(d, L * 0.4).add(new THREE.Vector3((crnd() - 0.5) * 0.2, (crnd() - 0.5) * 0.2, 0));
      const q2 = base.clone().addScaledVector(d, L).add(new THREE.Vector3((crnd() - 0.5) * 0.35, (crnd() - 0.5) * 0.35, 0));
      const tc = new THREE.CatmullRomCurve3([base, q1, q2]);
      const tm = tubeMat(true); tm.uniforms.uHead.value = 0.5;
      scene.add(new THREE.Mesh(new THREE.TubeGeometry(tc, 90, (portrait ? 0.018 : 0.014) * (0.35 + crnd() * 0.2), 6, false), tm));
      const tst = st + dur * easeInv(at) + 0.05;
      twigs.push({ u: tm.uniforms, st: tst, dur: 0.35 + L * 0.25, arr });
      // sometimes a finer second split
      if (crnd() < 0.45) {
        const at2 = 0.45 + crnd() * 0.35, b2 = tc.getPointAt(at2), t2 = tc.getTangentAt(at2), ang2 = -side2 * (0.5 + crnd() * 0.6);
        const d2 = new THREE.Vector3(t2.x * Math.cos(ang2) - t2.y * Math.sin(ang2), t2.x * Math.sin(ang2) + t2.y * Math.cos(ang2), 0).normalize();
        const L2 = L * (0.3 + crnd() * 0.3);
        const tc2 = new THREE.CatmullRomCurve3([b2, b2.clone().addScaledVector(d2, L2 * 0.5).add(new THREE.Vector3(0, (crnd() - 0.5) * 0.1, 0)), b2.clone().addScaledVector(d2, L2)]);
        const tm2 = tubeMat(true); tm2.uniforms.uHead.value = 0.3;
        scene.add(new THREE.Mesh(new THREE.TubeGeometry(tc2, 50, (portrait ? 0.018 : 0.014) * 0.25, 5, false), tm2));
        twigs.push({ u: tm2.uniforms, st: tst + 0.5 * at2 * (0.5 + L * 0.35), dur: 0.4 + L2 * 0.4, arr });
      }
    }

    // when the venom starts, the cable sprouts more, darker capillaries, starting near the O and moving outwards
    const rad = portrait ? 0.018 : 0.014;
    const nv = 6 + Math.floor(crnd() * 4);
    for (let b = 0; b < nv; b++) {
      const at = 0.42 + crnd() * 0.55, base = curve.getPointAt(at), tan = curve.getTangentAt(at);
      const side2 = crnd() < 0.5 ? -1 : 1, ang = side2 * (0.5 + crnd() * 0.8);
      const d = new THREE.Vector3(tan.x * Math.cos(ang) - tan.y * Math.sin(ang), tan.x * Math.sin(ang) + tan.y * Math.cos(ang), (crnd() - 0.5) * 0.5).normalize();
      const L = 0.25 + crnd() * 0.75;
      const tc = new THREE.CatmullRomCurve3([base,
        base.clone().addScaledVector(d, L * 0.45).add(new THREE.Vector3((crnd() - 0.5) * 0.15, (crnd() - 0.5) * 0.15, 0)),
        base.clone().addScaledVector(d, L).add(new THREE.Vector3((crnd() - 0.5) * 0.3, (crnd() - 0.5) * 0.3, 0))]);
      const tm = tubeMat(true); tm.uniforms.uHead.value = 0; tm.uniforms.uDark.value = 0.75; tm.uniforms.uDarkFrom.value = 0;
      scene.add(new THREE.Mesh(new THREE.TubeGeometry(tc, 70, rad * (0.4 + crnd() * 0.2), 6, false), tm));
      const vst = arr + (1 - at) * 0.7 + crnd() * 0.25;
      twigs.push({ u: tm.uniforms, st: vst, dur: 0.3 + L * 0.3, venom: true });
      if (crnd() < 0.5) {
        const at2 = 0.4 + crnd() * 0.4, b2 = tc.getPointAt(at2), t2 = tc.getTangentAt(at2), ang2 = -side2 * (0.5 + crnd() * 0.7);
        const d2 = new THREE.Vector3(t2.x * Math.cos(ang2) - t2.y * Math.sin(ang2), t2.x * Math.sin(ang2) + t2.y * Math.cos(ang2), 0).normalize();
        const L2 = L * (0.35 + crnd() * 0.3);
        const tc2 = new THREE.CatmullRomCurve3([b2, b2.clone().addScaledVector(d2, L2 * 0.5), b2.clone().addScaledVector(d2, L2).add(new THREE.Vector3(0, (crnd() - 0.5) * 0.08, 0))]);
        const tm2 = tubeMat(true); tm2.uniforms.uHead.value = 0; tm2.uniforms.uDark.value = 0.75; tm2.uniforms.uDarkFrom.value = 0;
        scene.add(new THREE.Mesh(new THREE.TubeGeometry(tc2, 40, rad * 0.26, 5, false), tm2));
        twigs.push({ u: tm2.uniforms, st: vst + 0.2, dur: 0.25 + L2 * 0.4, venom: true });
      }
    }
  }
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
  const lineFade = 1 - sm(3.2, 4.0, t);
  cables.forEach(c => {
    const k = ease(clamp((t - c.st) / c.dur));
    c.u.uProg.value = k; c.u.uFade.value = lineFade;
    const dk = clamp((t - c.arr) / 0.8);
    c.u.uDark.value = 0.55 * sm(0, 0.3, dk); c.u.uDarkFrom.value = 1.02 - 0.9 * dk;
    c.tip.position.copy(c.curve.getPointAt(Math.max(0.0001, k)));
    c.tip.material.opacity = (k > 0 && k < 1 ? 0.85 : k >= 1 ? 0.85 * Math.exp(-(t - c.st - c.dur) * 4) : 0) * lineFade;
  });
  twigs.forEach(w => {
    const k = clamp((t - w.st) / w.dur); w.u.uProg.value = 1 - (1 - k) ** 2.2; w.u.uFade.value = lineFade;
    if (!w.venom) { w.u.uDark.value = 0.5 * sm(w.arr + 0.2, w.arr + 0.9, t); w.u.uDarkFrom.value = 0; }
  });
  lineUni.uFade.value = 1 - sm(2.6, 3.3, t);

  venomU.uVenomK.value = 1 - sm(4.2, 5.3, t); // the venom withdraws while the O sinks back
  const world = sm(2.2, 3.2, t), back = sm(4.2, 5.6, t);
  bgUniforms.uVeil.value = 1 - 0.92 * world + 0.3 * back;
  catcher.material.opacity = 0.2 * world * (1 - 0.6 * back);
  O.position.set(0, oy + 0.45 * back, -5 * back);
  reveal.uShift.value.set(0, 0.45 * back, -5 * back); // reveal is measured in the O's own frame
  scene.fog.density = 0.02 * back;
  camera.position.z = 14.2 - 0.5 * sm(0, 5, t);
  camera.lookAt(0, 0.35, 0);
  renderer.render(scene, camera);
};
// ?noO=1 renders the final backdrop without the O (the page swaps to it when the 3D O flies in)
if (q.get('noO')) { O.visible = false; catcher.visible = false; }
// screen position and radius of the O at the end, in fractions of the frame (used by the page to line up the 3D O)
window.__probe = () => {
  window.renderAt(DURATION);
  const c = O.getWorldPosition(new THREE.Vector3()).project(camera);
  const e = O.localToWorld(new THREE.Vector3(R, 0, 0)).project(camera);
  return { x: (c.x + 1) / 2, y: (1 - c.y) / 2, r: Math.abs(e.x - c.x) / 2 };
};
window.ready = loadBg().then(() => { const t = parseFloat(q.get('t')); window.renderAt(isNaN(t) ? 0 : t); return true; });
