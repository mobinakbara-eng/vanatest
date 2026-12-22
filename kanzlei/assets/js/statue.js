/* ==========================================================================
   Justitia – 3D-Statue (three.js), gesteuert durch die Scroll-Szene in main.js
   - Bronze-Material als vorab gerechnetes Matcap-Bild
   - Drehung folgt dem Scrollen, weich gedämpft
   - Lädt erst nach dem Seitenaufbau, rendert nur bei Bewegung
   Modell: "Lady Justice" von Kenny Maguire Studio, CC BY 4.0
   (vereinfacht, quantisiert und mit Meshopt komprimiert: 1,1 MB bzw. 0,56 MB fürs Handy)
   ========================================================================== */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const canvas = document.querySelector('[data-canvas]');
const poster = document.querySelector('[data-poster]');
// Leichteres Modell für Handys bzw. Geräte mit wenig Speicher
const SMALL = window.innerWidth < 760 || (navigator.deviceMemory && navigator.deviceMemory <= 4);
const MATCAP_URL = 'assets/img/bronze-matcap.webp';
const MODEL_URL = (SMALL ? 'assets/models/lady-justice-mobile.glb' : 'assets/models/lady-justice.glb');

// Bei „Datensparmodus“ oder sehr langsamer Verbindung bleibt es beim Standbild
const conn = navigator.connection || {};
const SKIP_3D = conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '');

function webglOK() {
  try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); }
  catch (e) { return false; }
}

// 3D erst laden, wenn die Seite fertig ist und der Browser Luft hat – das Standbild ist sofort da
function whenIdle(fn) {
  const go = () => ('requestIdleCallback' in window ? requestIdleCallback(fn, { timeout: 400 }) : setTimeout(fn, 50));
  if (document.readyState === 'complete') go(); else window.addEventListener('load', go, { once: true });
}
if (canvas && !SKIP_3D && webglOK()) {
  // Modell und Material gleichzeitig laden (nicht nacheinander)
  const model = fetch(MODEL_URL).then((r) => { if (!r.ok) throw new Error('model'); return r.arrayBuffer(); });
  const files = Promise.all([model, new THREE.TextureLoader().loadAsync(MATCAP_URL)]);
  files.catch(() => { /* Dateien nicht geladen: Standbild bleibt sichtbar */ });
  whenIdle(() => init(files));
}

function init(files) {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dpr = Math.min(window.devicePixelRatio || 1, SMALL ? 1.25 : 2);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: dpr < 2, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(dpr);
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();

  // nahezu orthografische Kamera: Statue wirkt ruhig, Größe exakt steuerbar
  const FOV = 14, DIST = 12;
  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 100);
  camera.position.set(0, 0, DIST);
  const VIS_H = 2 * DIST * Math.tan(THREE.MathUtils.degToRad(FOV / 2)); // sichtbare Höhe auf Ebene z=0

  const pivot = new THREE.Group();   // Position + Maßstab
  const spinner = new THREE.Group(); // Drehung
  pivot.add(spinner); scene.add(pivot);

  // Kamera und Licht sind fest, nur die Statue dreht sich. Darum steckt das komplette Bronze-Aussehen
  // (Licht, Reflexionen, Tonemapping) in einem vorab gerechneten Bild ("Matcap", assets/img/bronze-matcap.webp:
  // Kugel, Farbe 0x6a4527, metalness .85, roughness .5, RoomEnvironment, Exposure .95).
  // Gleiches Bild wie mit echter Beleuchtung, aber ohne jede Lichtberechnung auf dem Gerät.
  const surface = new THREE.MeshMatcapMaterial();
  surface.toneMapped = false;

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  files.then(([buffer, matcap]) => {
    matcap.colorSpace = THREE.SRGBColorSpace;
    surface.matcap = matcap;
    return loader.parseAsync(buffer, '');
  }).then((gltf) => {
    const model = gltf.scene;
    // Normalen werden hier berechnet (spart Dateigröße, kein WebAssembly-Decoder nötig)
    model.traverse((o) => { if (o.isMesh) { if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); o.material = surface; } });
    // auf Höhe 1 normieren, Fuß auf y = 0, mittig um die Drehachse
    // exakte Hülle (precise) – identisch zur Berechnung des Standbilds, damit beim Wechsel nichts springt
    const box = new THREE.Box3().setFromObject(model, true);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const s = 1 / size.y;
    model.scale.setScalar(s);
    model.position.set(-center.x * s, -box.min.y * s, -center.z * s);
    spinner.add(model);
    spinner.rotation.y = -0.38;
    resize();
    placePivot();
    // Shader vorab kompilieren, dann unsichtbar zwei Bilder rendern und erst danach einblenden
    if (renderer.compile) renderer.compile(scene, camera);
    renderer.render(scene, camera);
    requestAnimationFrame(() => {
      placePivot(); renderer.render(scene, camera);
      requestAnimationFrame(() => {
        canvas.classList.add('is-ready');
        if (poster) { poster.classList.add('is-hidden'); poster.style.opacity = '0'; }
        start();
      });
    });
  }).catch(() => { /* Modell nicht geladen: Poster bleibt sichtbar */ });

  // Layout-Anteile beziehen sich auf die feste Höhe (svh) – in Canvas-Pixel umrechnen,
  // damit die Statue nicht mitwackelt, wenn die Adressleiste im Handy-Browser ein-/ausfährt.
  function applyLayout(L) {
    const st = window.sceneState;
    const ch = canvas.clientHeight || window.innerHeight;
    const k = (st && st.vh ? st.vh : ch) / ch;
    pivot.scale.setScalar(L.h * k * VIS_H);
    pivot.position.y = (0.5 - (L.t + L.h) * k) * VIS_H;
  }

  function placePivot() {
    const st = window.sceneState;
    if (!st) return;
    const L = st.layout(st.p);
    applyLayout(L);
  }

  let w = 0, h = 0;
  function resize() {
    w = canvas.clientWidth; h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', () => { resize(); start(); });
  // Handy-Browser geben den Grafikspeicher im Hintergrund frei – nach der Rückkehr neu zeichnen, sonst fehlt die Statue
  canvas.addEventListener('webglcontextrestored', () => { settled = 0; start(); });

  // Die Ebene ist fest im Hintergrund; Rendern stoppt automatisch, wenn nichts mehr passiert.
  const visible = true;

  let rot = null, idle = 0, last = performance.now(), running = false, tiltX = 0, tiltTarget = 0;
  window.addEventListener('pointermove', (e) => { tiltTarget = ((e.clientY / window.innerHeight) - 0.5) * 0.06; }, { passive: true });
  window.addEventListener('scroll', () => start(), { passive: true });

  function start() { if (!running && spinner.children.length) { running = true; last = performance.now(); requestAnimationFrame(frame); } }

  let settled = 0, lastKey = '';
  function frame(now) {
    if (!visible) { running = false; return; }
    // rAF-Zeitstempel kann vor performance.now() aus start() liegen – negatives dt ließ die Drehung
    // aufschaukeln (Statue drehte sich nach schnellem Scrollen mehrfach um sich selbst)
    const dt = Math.min(0.05, Math.max(0, (now - last) / 1000)); last = Math.max(last, now);
    const st = window.sceneState;
    const p = st ? st.p : 0;
    const q = st ? st.q : 0;

    // Drehung: über die ganze Szene eine halbe Umdrehung, weich gedämpft
    const target = -0.38 + Math.min(1, p / 0.8) * Math.PI + idle;   // halbe Drehung bis ~80 % der Szene
    if (rot === null) rot = target;
    const before = rot;
    rot += (target - rot) * (1 - Math.pow(0.004, dt));   // weich, framerate-unabhängig
    if (!Number.isFinite(rot) || Math.abs(target - rot) > Math.PI * 1.5) rot = target;   // Sicherheitsnetz
    spinner.rotation.y = rot;
    tiltX += (tiltTarget - tiltX) * 0.05;
    spinner.rotation.x = tiltX * (1 - q);

    // Nur rendern, solange sich etwas bewegt – danach schläft die Schleife bis zum nächsten Scrollen
    const L0 = st ? st.layout(p) : null;
    const key = L0 ? L0.t.toFixed(4) + L0.h.toFixed(4) : '';
    if (Math.abs(rot - before) < 1e-5 && key === lastKey) {
      if (++settled > 2) { running = false; return; }
    } else settled = 0;
    lastKey = key;

    // Position/Größe aus dem Layout der Szene (Anteile der Viewporthöhe)
    if (st) {
      const L = st.layout(p);
      applyLayout(L);
    }
    // Unsichtbar (ausgeblendet hinter der unscharfen Version)? Dann gar nicht erst zeichnen.
    if (canvas.style.visibility === 'hidden' || parseFloat(canvas.style.opacity || '1') < 0.01) { rot = target; spinner.rotation.y = rot; running = false; return; }
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }
}
