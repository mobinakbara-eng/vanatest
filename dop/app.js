'use strict';
{
  // Contact address: change it here and it updates everywhere on the page.
  const CONTACT_EMAIL = 'kontakt@dop.example';
  const root = document.documentElement;
  const mail = document.getElementById('mail-link');
  mail.textContent = CONTACT_EMAIL; mail.href = 'mailto:' + CONTACT_EMAIL;

  /* ---------- intro: a pre-rendered 60 fps video (intro/render.html makes it), then its last frame stays as the backdrop ---------- */
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const TEXT = 4.9, NAV = 5.4; // seconds into the video
  const stage = document.getElementById('stage'), video = document.getElementById('intro'), still = document.getElementById('still');
  const kind = innerHeight > innerWidth ? 'mobile' : 'desktop';
  video.poster = `intro/start-${kind}.jpg`;
  still.src = `intro/end-${kind}.jpg`;
  document.getElementById('stillEmpty').src = `intro/end-${kind}-empty.jpg`;
  let done = false;
  const showText = () => root.classList.add('show-text');
  const showNav = () => { root.classList.add('show-nav'); root.classList.remove('intro'); };
  const finish = () => { if (done) return; done = true; stage.classList.add('done'); video.pause(); showText(); showNav(); setTimeout(() => { video.removeAttribute('src'); video.load(); video.remove(); }, 600); };
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  if (reduce || location.hash.length > 1) finish();
  else {
    scrollTo(0, 0);
    video.src = `intro/intro-${kind}.mp4`;
    const watch = () => {
      if (done) return;
      if (video.currentTime >= TEXT) showText();
      if (video.currentTime >= NAV) showNav();
      requestAnimationFrame(watch);
    };
    video.addEventListener('ended', finish);
    video.addEventListener('error', finish);
    const start = video.play();
    if (start) start.then(() => requestAnimationFrame(watch)).catch(finish);
    // never leave the page hidden: if the video has not started after a few seconds, show everything
    setTimeout(() => { if (!done && video.currentTime < 0.1) finish(); }, 4000);
  }
  document.getElementById('skip').addEventListener('click', finish);
  addEventListener('keydown', e => { if (e.key === 'Escape' && root.classList.contains('intro')) finish(); });

  const nav = document.getElementById('nav');
  let scrollQueued = false;
  const onScrollNow = () => {
    nav.classList.toggle('solid', scrollY > 40);
    const p = Math.min(1, scrollY / innerHeight);
    stage.style.setProperty('--veil', Math.min(1, Math.max(0, (scrollY - innerHeight * 0.35) / (innerHeight * 0.5))).toFixed(3));
  };
  const onScroll = () => { if (scrollQueued) return; scrollQueued = true; requestAnimationFrame(() => { scrollQueued = false; onScrollNow(); }); };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  const menu = document.getElementById('menu'), sheet = document.getElementById('sheet');
  menu.addEventListener('click', () => { const o = sheet.classList.toggle('open'); menu.setAttribute('aria-expanded', o); });
  sheet.addEventListener('click', e => { if (e.target.tagName === 'A') { sheet.classList.remove('open'); menu.setAttribute('aria-expanded', false); } });

  /* ---------- services: the O as a 3D vessel; turning it projects the next service ---------- */
  {
    const SV = [
      { t: 'Immersive Websites', p: '3D, Animation und klare Struktur. Schnell, responsiv und sauber für Google gebaut.', tags: ['3D', 'SEO', 'CMS'],
        c: [{ name: 'Ali Erkan Rechtsanwalt', kind: 'Website mit 3D', img: 'assets/work-erkan.jpg', url: '', did: 'Kanzlei-Website für Straf- und Verkehrsrecht in Berlin: eine 3D-Justitia begleitet den Besucher beim Scrollen, klare Rechtsgebiete und ein direkter Weg zum Erstgespräch.', res: [] },
            { name: 'VANA Management', kind: 'Website', img: 'assets/work-vana.jpg', url: 'https://vana-management.com', did: 'Website für Sanierung und Innenausbau in Berlin: ruhiges Design, klare Leistungen und ein direkter Weg zur Besichtigung.', res: [] }] },
      { t: 'KI-Automatisierung', p: 'E-Mail, CRM, Kalender und Formulare, verbunden mit n8n. Routinearbeit läuft von allein.', tags: ['n8n', 'APIs', 'Reporting'],
        c: { name: 'ImmoCare4U', kind: 'Automatisierung', img: 'assets/work-immocare.jpg', url: 'https://immocare4u.com', did: 'Anfragen, Objektsuche (Objekt-Finder) und Instagram-Nachrichten (Smart Direct) laufen über n8n-Workflows statt per Hand.', res: [['+60 %', 'mehr Rückmeldungen'], ['Weniger', 'laufende Kosten']] } },
      { t: 'Smart Direct', p: 'Ein KI-Assistent beantwortet Instagram-Nachrichten in Ihrem Ton und übergibt echte Interessenten.', tags: ['Instagram', 'Leads'], demo: true,
        c: null },
      { t: 'Objekt-Finder', p: 'Ein Agent durchsucht Portale nach Ihren Kriterien und meldet passende Angebote sofort.', tags: ['Monitoring', 'Alerts'],
        c: null },
      { t: 'Web-Apps & Plattformen', p: 'Dashboards, Kundenportale und eigene SaaS-Produkte, von der Skizze bis zum Login.', tags: ['SaaS', 'Dashboards'],
        c: { name: 'AORA', kind: 'SaaS-Plattform', img: 'assets/work-aora.jpg', url: 'https://aora-plattform.com', did: 'Eigene Plattform für Dienstplanung, Zeiterfassung, Aufgaben und Bestellungen in Gastronomie, Einzelhandel und Hotellerie.', res: [] } },
      { t: 'KI-Agenten', p: 'Website-Chat, Telefon-Assistent oder Wissens-Bot, angebunden an Ihre Daten.', tags: ['Chat', 'Voice'], c: null }
    ];
    const N = SV.length, esc = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const stage = document.getElementById('hpStage'), count = document.getElementById('hCount');
    stage.innerHTML = SV.map((s, i) => `<article class="hp" data-i="${i}" aria-roledescription="Folie" aria-label="${i + 1} von ${N}"><div class="hp-in"><h3>${esc(s.t)}</h3><p>${esc(s.p)}</p><div class="tg">${s.tags.map(t => `<span>${esc(t)}</span>`).join('')}</div><div class="acts">${s.c ? `<button class="btn primary" type="button" data-case="${i}">Projekt &amp; Ergebnis <span class="ar">→</span></button>` : ''}${s.demo ? '<a class="btn" href="#automation">Live-Demo ↓</a>' : ''}</div></div></article>`).join('');
    const cards = [...stage.children];
    let cur = 0;
    const listeners = [];
    const place = (anim) => {
      cards.forEach((el, i) => {
        let d = ((i - cur) % N + N) % N; if (d > N / 2) d -= N;
        el.dataset.pos = Math.abs(d) <= 2 ? d : 'x';
        el.setAttribute('aria-hidden', d !== 0);
        el.classList.toggle('proj', d === 0 && anim && !reduce);
      });
      count.textContent = `${String(cur + 1).padStart(2, '0')} / ${String(N).padStart(2, '0')}`;
    };
    const go = (i) => { const prev = cur; cur = ((i % N) + N) % N; if (cur === prev) return; const active = cards[cur]; active.classList.remove('proj'); void active.offsetWidth; place(true); listeners.forEach(f => f(cur, prev)); };
    place(false);
    document.getElementById('hPrev').addEventListener('click', () => go(cur - 1));
    document.getElementById('hNext').addEventListener('click', () => go(cur + 1));
    cards.forEach((el, i) => el.addEventListener('click', e => { if (i !== cur && !e.target.closest('a,button')) go(i); }));
    const holo = document.getElementById('holo');
    holo.tabIndex = 0;
    holo.addEventListener('keydown', e => { if (e.key === 'ArrowRight') { e.preventDefault(); go(cur + 1); } if (e.key === 'ArrowLeft') { e.preventDefault(); go(cur - 1); } });
    let sx = null;
    holo.addEventListener('pointerdown', e => { if (e.target.closest('a,button')) return; sx = e.clientX; });
    addEventListener('pointerup', e => { if (sx === null) return; const dx = e.clientX - sx; sx = null; if (Math.abs(dx) > 40) go(cur + (dx < 0 ? 1 : -1)); });

    // project and result
    const dlg = document.getElementById('caseDlg');
    stage.addEventListener('click', e => {
      const b = e.target.closest('[data-case]'); if (!b) return;
      const list = [].concat(SV[+b.dataset.case].c);
      document.getElementById('caseBody').innerHTML = list.map(c => `<img src="${c.img}" alt="Startseite von ${esc(c.name)}"><div class="case-in"><span class="kind">${esc(c.kind)}</span><h3>${esc(c.name)}</h3><p>${esc(c.did)}</p>${c.res.length ? `<div class="res">${c.res.map(([v, l]) => `<div><b>${esc(v)}</b><span>${esc(l)}</span></div>`).join('')}</div>` : ''}${c.url ? `<div class="case-foot"><a class="btn" href="${c.url}" target="_blank" rel="noopener">Website ansehen <span class="ar">↗</span></a></div>` : ''}</div>`).join('');
      dlg.showModal ? dlg.showModal() : dlg.setAttribute('open', '');
    });
    document.getElementById('caseX').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });

    // the 3D vessel, loaded only when the section comes near the screen
    const canvas = document.getElementById('holoCanvas');
    let started = false;
    const startVessel = () => { if (started) return; started = true; import('./vendor/three.module.min.js').then(T => vessel(T)).catch(() => {}); };
    addEventListener('scroll', startVessel, { passive: true, once: true });
    new IntersectionObserver(es => { if (es[0].isIntersecting) startVessel(); }, { rootMargin: '600px' }).observe(holo);

    /* The O lives in a fixed full-screen layer. At the top it sits exactly where the O of the backdrop is;
       scrolling down it dives into the services section, turning, and settles as the tilted tray under the panels.
       Scrolling further it sinks back into the mist. Everything is a function of the scroll position. */
    function vessel(THREE) {
      let renderer;
      try { renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: true, powerPreference: 'high-performance' }); } catch (e) { return; }
      renderer.setPixelRatio(Math.min(devicePixelRatio || 1, innerWidth < 700 ? 1.5 : 1));
      renderer.setClearColor(0, 0);
      renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
      const stageEl = document.getElementById('stage');
      const scene = new THREE.Scene();
      const cam = new THREE.PerspectiveCamera(30, 1, 0.1, 200);
      const CD = 24; cam.position.set(0, 0, CD); cam.lookAt(0, 0, 0);
      scene.add(new THREE.HemisphereLight(0xffffff, 0xbfc7cf, 1.05));
      const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(-4, 5, 6); scene.add(sun);
      // the O exactly as in the intro: one bevelled hexagon ring (no seams) and three capsules, same frosted white material
      const Rt = 2, Ri = Rt * 0.68, DEPTH = 0.62, yT = DEPTH / 2;
      const corner = (r, a) => new THREE.Vector2(r * Math.cos(a), r * Math.sin(a));
      const hexPts = r => Array.from({ length: 6 }, (_, k) => corner(r, Math.PI / 2 + k * Math.PI / 3));
      const ringShape = new THREE.Shape(hexPts(Rt)); ringShape.holes.push(new THREE.Path(hexPts(Ri).reverse()));
      const g = new THREE.ExtrudeGeometry(ringShape, { depth: DEPTH, bevelEnabled: true, bevelThickness: 0.07, bevelSize: 0.055, bevelSegments: 8, curveSegments: 12 });
      g.translate(0, 0, -DEPTH / 2);
      const place = new THREE.Group(), tilt = new THREE.Group(), spin = new THREE.Group(), body = new THREE.Group();
      place.add(tilt); tilt.add(spin); spin.add(body); scene.add(place);
      body.rotation.x = -Math.PI / 2;            // the O's face looks along the tray axis
      const frost = (() => {
        const M = 256, c = document.createElement('canvas'); c.width = c.height = M;
        const x = c.getContext('2d'), img = x.createImageData(M, M), h = new Float32Array(M * M);
        let sd = 11; const rr = () => (sd = sd * 16807 % 2147483647) / 2147483647;
        for (const [cell, amp] of [[32, 1], [12, 0.6], [4, 0.35]]) {
          const gn = M / cell, grid = Array.from({ length: (gn + 1) * (gn + 1) }, rr), at = (a, b) => grid[(b % gn) * (gn + 1) + (a % gn)];
          for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const gx = i / cell, gy = j / cell, x0 = Math.floor(gx), y0 = Math.floor(gy), fx = gx - x0, fy = gy - y0, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
            h[j * M + i] += amp * ((at(x0, y0) * (1 - u) + at(x0 + 1, y0) * u) * (1 - v) + (at(x0, y0 + 1) * (1 - u) + at(x0 + 1, y0 + 1) * u) * v); }
        }
        for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const dx = h[j * M + (i + 1) % M] - h[j * M + (i + M - 1) % M], dy = h[((j + 1) % M) * M + i] - h[((j + M - 1) % M) * M + i], k = (j * M + i) * 4;
          img.data[k] = 128 - dx * 90; img.data[k + 1] = 128 - dy * 90; img.data[k + 2] = 255; img.data[k + 3] = 255; }
        x.putImageData(img, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(0.6, 0.6); return t;
      })();
      const bodyMat = new THREE.MeshStandardMaterial({ color: 0xf3f5f8, roughness: 0.4, metalness: 0, normalMap: frost, normalScale: new THREE.Vector2(0.12, 0.12), envMapIntensity: 0.4, transparent: true });
      const capMat = bodyMat;
      body.add(new THREE.Mesh(g, bodyMat));
      const rc = 0.39 * Rt, clen = 0.66 * Rt, cw = 0.2 * Rt;
      for (let k = 0; k < 3; k++) {
        const t = k * 2 * Math.PI / 3, m = new THREE.Mesh(new THREE.CapsuleGeometry(cw / 2, clen - cw, 16, 48), bodyMat);
        m.position.set(rc * Math.cos(t), rc * Math.sin(t), 0); m.rotation.z = t; body.add(m);
      }
      // a soft room light like the intro's, so the O reads the same
      scene.environment = new THREE.PMREMGenerator(renderer).fromScene((() => { const r = new THREE.Scene(); r.background = new THREE.Color(0xe9edf1); const l = new THREE.Mesh(new THREE.SphereGeometry(5, 16, 8), new THREE.MeshBasicMaterial({ color: 0xb8c0c8, side: THREE.BackSide })); r.add(l); const k = new THREE.Mesh(new THREE.PlaneGeometry(4, 2), new THREE.MeshBasicMaterial({ color: 0xffffff })); k.position.set(-2, 3, 2); k.lookAt(0, 0, 0); r.add(k); return r; })(), 0.04).texture;
      const V = (r, y, k) => { const a = Math.PI / 2 + k * Math.PI / 3; return new THREE.Vector3(r * Math.cos(a), y, -r * Math.sin(a)); };
      // the light: from the rim edge nearest the panel straight up; built in the tray's frame for the resting tilt
      const TH = 0.45;
      // the light rises from the whole hexagon: one soft wall from each of the six rim edges, widening up to the panel
      const up = new THREE.Vector3(0, Math.cos(TH), -Math.sin(TH)), Hb = 3.9, Rm = (Rt + Ri) / 2;
      const bot = Array.from({ length: 6 }, (_, k) => V(Rm, yT, k));
      const top = bot.map(p => { const q = p.clone().addScaledVector(up, Hb); q.x *= 1.75; q.z = q.z * 0.55; return q; });
      const bu = { uI: { value: 0 } };
      const bp = [], bv = [];
      for (let k = 0; k < 6; k++) { const j = (k + 1) % 6; bp.push(...bot[k].toArray(), ...bot[j].toArray(), ...top[j].toArray(), ...bot[k].toArray(), ...top[j].toArray(), ...top[k].toArray()); bv.push(0, 0, 1, 0, 1, 1); }
      const beamG = new THREE.BufferGeometry();
      beamG.setAttribute('position', new THREE.Float32BufferAttribute(bp, 3));
      beamG.setAttribute('v', new THREE.Float32BufferAttribute(bv, 1));
      const beam = new THREE.Mesh(beamG, new THREE.ShaderMaterial({ uniforms: bu, transparent: true, depthWrite: false, side: THREE.DoubleSide,
        vertexShader: 'attribute float v; varying float vV; void main(){ vV = v; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
        fragmentShader: 'uniform float uI; varying float vV; void main(){ float a = uI * 0.16 * pow(1.0 - vV, 1.3) * (0.4 + 0.6 * smoothstep(0.0, 0.08, vV)); gl_FragColor = vec4(0.55, 0.78, 0.94, a); }' }));
      tilt.add(beam);
      const edge = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(bot.map(p => p.clone().setY(yT + 0.02))), new THREE.LineBasicMaterial({ color: 0x8cc9ee, transparent: true, opacity: 0 }));
      tilt.add(edge);

      // where the O of the backdrop is (measured from the intro render), as fractions of the frame
      const BG = kind === 'mobile' ? { x: 0.5, y: 0.459, r: 0.184 } : { x: 0.5, y: 0.438, r: 0.112 };
      let W = 0, H = 0, halfH = 0, cover = { s: 1, ox: 0, oy: 0 };
      const size = () => {
        W = innerWidth; H = innerHeight; renderer.setSize(W, H, false);
        cam.aspect = W / H; cam.updateProjectionMatrix(); halfH = CD * Math.tan(THREE.MathUtils.degToRad(15));
        const fw = kind === 'mobile' ? 1080 : 1920, fh = kind === 'mobile' ? 1920 : 1080, sc = Math.max(W / fw, H / fh);
        cover = { s: sc, ox: (W - fw * sc) / 2, oy: (H - fh * sc) / 2, fw, fh };   // object-fit: cover of the backdrop
      };
      addEventListener('resize', size); size();
      // screen point (px) and radius (px) -> world position and scale on the z = 0 plane
      const toWorld = (px, py, pr) => ({ x: (px / W * 2 - 1) * halfH * cam.aspect, y: (1 - py / H * 2) * halfH, s: pr / (H / 2) * halfH / Rt });
      const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
      const ease = x => x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2;
      const lerp = (a, b, t) => a + (b - a) * t;

      let rot = 0, target = 0, pulse = 0, last = performance.now(), wasOn = false;
      listeners.push((i, prev) => { let d = i - prev; if (d > N / 2) d -= N; if (d < -N / 2) d += N; target -= d * Math.PI / 3; pulse = 1; });

      let lastY = -1, lastW = 0, lastH = 0, forceFrame = true;
      addEventListener('resize', () => { forceFrame = true; });
      const frame = now => {
        const dt = Math.min(0.05, (now - last) / 1000); last = now;
        // nothing moves: skip the frame entirely (no layout read, no GPU work)
        const moving = Math.abs(target - rot) > 0.0005 || pulse > 0.004;
        if (!moving && scrollY === lastY && W === lastW && H === lastH && !forceFrame) { requestAnimationFrame(frame); return; }
        lastY = scrollY; lastW = W; lastH = H; forceFrame = false;
        const r = holo.getBoundingClientRect();
        // resting spot: centred in the area under the panels, above the controls
        const restX = r.left + r.width / 2, restY = r.top + (r.height - 72) * (W < 700 ? 0.8 : 0.76);
        const restR = clamp(Math.min(W * 0.1, (r.height - 72) * 0.17), 52, 140);
        // start: the backdrop's O, exactly
        const bgX = cover.ox + BG.x * cover.fw * cover.s, bgY = cover.oy + BG.y * cover.fh * cover.s, bgR = BG.r * cover.fw * cover.s;
        // progress in: from the top of the page until the tray is at its spot; progress out: as the section scrolls away
        const restDocY = restY + scrollY, inEnd = Math.max(1, restDocY - H * 0.62);
        const qi = ease(clamp(scrollY / inEnd)), qo = ease(clamp((scrollY - inEnd - H * 0.45) / (H * 0.55)));
        const on = scrollY > 2 && qo < 1 && !document.documentElement.classList.contains('intro');
        stageEl.style.setProperty('--swap', on ? 1 : 0);
        if (on || wasOn) {
          rot += (target - rot) * (1 - Math.exp(-dt * 5));
          pulse *= Math.exp(-dt * 1.4);
          // dive in: position, size and angle go from the backdrop O to the tray; it turns once on the way
          let x = lerp(bgX, restX, qi), y = lerp(bgY, restY, qi), rad = lerp(bgR, restR, qi);
          // sink back: smaller, up and away into the mist
          x = lerp(x, W / 2, qo); y = lerp(y, H * 0.32, qo); rad = lerp(rad, rad * 0.35, qo);
          const wp = toWorld(x, y, rad);
          place.position.set(wp.x, wp.y, 0); place.scale.setScalar(wp.s);
          tilt.rotation.x = lerp(Math.PI / 2, TH, qi) + (Math.PI / 2 - TH) * qo * 0.8;
          spin.rotation.y = rot + (1 - qi) * Math.PI * 2 + qo * Math.PI;
          const vis = (0.35 + 0.65 * clamp(qi / 0.5)) * (1 - qo);   // starts as faint as the backdrop O
          bodyMat.opacity = vis;
          const settle = clamp(1 - Math.abs(target - rot) / 0.4);
          const lit = Math.pow(qi, 4) * (1 - clamp(qo * 3));
          bu.uI.value = (0.55 + 0.45 * pulse) * (0.25 + 0.75 * settle) * lit;
          edge.material.opacity = (0.3 + 0.5 * settle) * lit;
          renderer.render(scene, cam);
          wasOn = on;
          if (!on) renderer.clear();
        }
        requestAnimationFrame(frame);
      };
      requestAnimationFrame(frame);
    }
  }

  /* ---------- live chat demo: steps light up while the conversation plays ---------- */
  const stepEls = [...document.querySelectorAll('#steps li')];
  const chatEls = [...document.querySelectorAll('#chat [data-s]')];
  const showStep = k => {
    stepEls.forEach((li, i) => { li.classList.toggle('on', i === k - 1); li.classList.toggle('done', i < k - 1); });
    chatEls.forEach(el => { const s = +el.dataset.s; el.classList.toggle('show', el.classList.contains('typing') ? s === k : s <= k); });
  };
  showStep(5); // the full conversation is readable before it starts to play
  if (!reduce) {
    let k = 5, chatVisible = false;
    new IntersectionObserver(es => { chatVisible = es[0].isIntersecting; }, { threshold: .3 }).observe(document.getElementById('automation'));
    setInterval(() => { if (!chatVisible || document.hidden) return; k = k >= 7 ? 0 : k + 1; showStep(Math.min(k, 5)); }, 1500);
  }

  /* ---------- scroll motion for everything below the hero ---------- */
  if (!reduce && 'IntersectionObserver' in window) {
    const groups = [
      ['#leistungen .head', '.label, h2, p'],
      ['#automation', '.label, h2, .sub, .steps li, .note, .phone'],
      ['#ablauf .head', '.label, h2, p'], ['#ablauf .proc', '.ph'],
      ['#warum', '.label, h2, .sub, .pt'],
      ['#faq', '.label, h2, details'],
      ['#kontakt', '.label, h2, .sub, .direct, .f, .pick, button[type=submit]'],
      ['footer', '.foot > *']
    ];
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
    groups.forEach(([scope, sel]) => document.querySelectorAll(scope).forEach(box => {
      box.querySelectorAll(sel).forEach((el, k) => {
        el.style.setProperty('--md', Math.min(k * 0.07, 0.6).toFixed(2) + 's');
        if (el.tagName === 'H2') {
          // split the heading into words that rise out of a mask
          const words = el.textContent.trim().split(/\s+/);
          el.setAttribute('aria-label', el.textContent.trim());
          el.innerHTML = words.map((w, i) => `<span class="sw" aria-hidden="true" style="--wd:${(i * 0.045).toFixed(3)}s"><i>${w.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</i></span>`).join(' ');
          el.classList.add('split', 'mv');
        } else el.classList.add('mv');
        io.observe(el);
      });
    }));
    // at the very end of the page nothing may stay hidden
    addEventListener('scroll', () => { if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) document.querySelectorAll('.mv:not(.in)').forEach(el => el.classList.add('in')); }, { passive: true });
    // the services carousel and its arrows come up as one piece
    const holoEl = document.getElementById('holo');
    if (holoEl) { holoEl.querySelectorAll('.hp-stage, .holo-ctrl .arrow').forEach((el, k) => { el.classList.add('mv'); el.style.setProperty('--md', (0.15 + k * 0.08).toFixed(2) + 's'); io.observe(el); }); }
  }

  /* ---------- form ---------- */
  const form = document.getElementById('form'), err = document.getElementById('err'), ok = document.getElementById('ok');
  const fName = document.getElementById('f-name'), fMail = document.getElementById('f-mail');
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
