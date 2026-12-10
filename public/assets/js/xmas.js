/* Weihnachts-Dekoration – temporär bis einschließlich 4. Januar 2027.
   Schaltet sich danach von selbst ab; zum endgültigen Entfernen diese Datei,
   ihr <script>-Tag und den Block "Weihnachten" in style.css löschen. */
(function () {
  'use strict';
  var END = Date.UTC(2027, 0, 4, 23, 0, 0); // 5.1.2027 00:00 Berlin
  var q = new URLSearchParams(location.search);
  if (Date.now() >= END && !q.has('xmas')) return;

  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var KEY = 'vana-snow-off';
  var store = {
    get: function () { try { return localStorage.getItem(KEY) === '1'; } catch (e) { return false; } },
    set: function (v) { try { v ? localStorage.setItem(KEY, '1') : localStorage.removeItem(KEY); } catch (e) {} }
  };
  document.documentElement.classList.add('xmas');

  /* ---------- Schnee ---------- */
  var canvas = document.createElement('canvas');
  canvas.className = 'xmas-snow';
  canvas.setAttribute('aria-hidden', 'true');
  document.body.appendChild(canvas);
  var ctx = canvas.getContext('2d');
  var flakes = [], W = 0, H = 0, dpr = 1, raf = 0, last = 0, on = false;

  function size() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.round(Math.min(110, Math.max(35, W * H / 14000)));
    while (flakes.length < n) flakes.push(flake(true));
    flakes.length = n;
  }
  function flake(anywhere) {
    var r = 1 + Math.random() * 2.6;
    return {
      x: Math.random() * W, y: anywhere ? Math.random() * H : -10,
      r: r, v: 18 + r * 14 + Math.random() * 12, // px/s, größere fallen schneller
      a: Math.random() * Math.PI * 2, s: .4 + Math.random() * .9, // Schaukeln
      o: .45 + Math.random() * .45
    };
  }
  function draw(t) {
    var dt = last ? Math.min(.05, (t - last) / 1000) : 0; last = t;
    ctx.clearRect(0, 0, W, H);
    for (var i = 0; i < flakes.length; i++) {
      var f = flakes[i];
      f.y += f.v * dt; f.a += f.s * dt;
      f.x += Math.sin(f.a) * 14 * dt;
      if (f.y > H + 6) { flakes[i] = f = flake(false); }
      if (f.x < -6) f.x = W + 6; else if (f.x > W + 6) f.x = -6;
      ctx.globalAlpha = f.o;
      ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.2832); ctx.fill();
    }
    raf = requestAnimationFrame(draw);
  }
  function start() {
    if (on || still || document.hidden) return;
    on = true; canvas.hidden = false; size();
    ctx.fillStyle = '#9fb3cc';
    last = 0; raf = requestAnimationFrame(draw);
  }
  function stop() { on = false; cancelAnimationFrame(raf); ctx.clearRect(0, 0, W, H); canvas.hidden = true; }
  window.addEventListener('resize', function () { if (on) { size(); ctx.fillStyle = '#9fb3cc'; } });
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { if (on) { cancelAnimationFrame(raf); on = false; } }
    else if (!store.get()) start();
  });

  /* Schalter unten links */
  if (!still) {
    var btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'xmas-toggle';
    btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2v20M3.3 7l17.4 10M3.3 17L20.7 7M9 3.5l3 2.5 3-2.5M9 20.5l3-2.5 3 2.5M3.6 10.6l3.7-.6-1.3-3.5M20.4 13.4l-3.7.6 1.3 3.5M3.6 13.4l3.7.6-1.3 3.5M20.4 10.6l-3.7-.6 1.3-3.5"/></svg>';
    var label = function () {
      var off = store.get();
      btn.setAttribute('aria-pressed', String(!off));
      btn.setAttribute('aria-label', off ? 'Schneefall einschalten' : 'Schneefall ausschalten');
      btn.title = btn.getAttribute('aria-label');
      btn.classList.toggle('off', off);
    };
    btn.addEventListener('click', function () {
      var off = !store.get(); store.set(off); label();
      off ? stop() : start();
    });
    label();
    document.body.appendChild(btn);
  }
  if (!store.get()) start(); else canvas.hidden = true;

  /* ---------- Weihnachtsmann mit Schlitten ---------- */
  var SLEIGH =
    '<svg viewBox="0 0 260 90" aria-hidden="true">' +
    // Zügel
    '<path d="M92 50 Q120 40 150 46 M92 52 Q150 60 205 44" fill="none" stroke="#8a6a3e" stroke-width="1.4"/>' +
    // Rentier hinten
    '<g class="xd-deer">' + deer(150, 34) + '</g>' +
    // Rentier vorn (mit roter Nase)
    '<g class="xd-deer xd-deer2">' + deer(205, 28) + '<circle cx="243" cy="33" r="2.6" fill="#d23b2f"/></g>' +
    // Schlitten
    '<g class="xd-sleigh">' +
    '<path d="M18 70 H86 Q98 70 100 60" fill="none" stroke="#17202e" stroke-width="2.4" stroke-linecap="round"/>' +
    '<path d="M30 70 V62 M76 70 V62" stroke="#17202e" stroke-width="2"/>' +
    '<path d="M14 40 Q12 62 30 62 H80 Q94 62 94 48 L88 46 Q84 54 74 54 H40 Q32 54 30 40 Z" fill="#b8312a"/>' +
    '<path d="M30 56 H76" stroke="#e7c56b" stroke-width="2"/>' +
    // Geschenkesack
    '<path d="M16 42 Q12 24 24 20 Q34 18 36 30 Q38 40 34 44 Z" fill="#8a6a3e"/>' +
    '<path d="M22 20 L28 14" stroke="#8a6a3e" stroke-width="2"/>' +
    // Weihnachtsmann
    '<circle cx="54" cy="28" r="7" fill="#f2d2b6"/>' +
    '<circle cx="51.5" cy="27.5" r=".9" fill="#17202e"/><circle cx="56.5" cy="27.5" r=".9" fill="#17202e"/>' +
    '<path d="M44 46 Q44 34 54 34 Q64 34 64 46 Z" fill="#d23b2f"/>' +
    '<path d="M47 30 Q54 44 61 30 Q57 34 54 34 Q51 34 47 30Z" fill="#fff" stroke="#d9d6cf" stroke-width=".6"/>' +
    '<path d="M46 25 Q50 12 62 14 L68 22 Q60 20 62 25 Z" fill="#d23b2f"/>' +
    '<rect x="45" y="23" width="18" height="4" rx="2" fill="#fff"/>' +
    '<circle cx="69" cy="23" r="2.6" fill="#fff"/>' +
    '<path class="xd-wave" d="M62 38 L72 28" stroke="#d23b2f" stroke-width="4" stroke-linecap="round"/>' +
    '<circle class="xd-wave" cx="73" cy="27" r="2.4" fill="#17202e"/>' +
    '</g></svg>';
  function deer(x, y) {
    return '<g transform="translate(' + x + ' ' + y + ')" fill="#7a5532">' +
      '<ellipse cx="16" cy="14" rx="16" ry="7"/>' +
      '<path d="M28 10 L34 2 L40 4 L36 10 Z"/>' +
      '<path d="M4 18 L-2 28 M10 19 L8 30 M24 19 L30 28 M28 18 L34 26" stroke="#7a5532" stroke-width="2.2" stroke-linecap="round" class="xd-legs"/>' +
      '<path d="M34 3 L30 -6 M32 -2 L27 -3 M37 3 L40 -6 M39 -2 L43 -3" stroke="#5a3e24" stroke-width="1.5" stroke-linecap="round" fill="none"/>' +
      '<circle cx="37" cy="5" r=".9" fill="#17202e"/>' +
      '</g>';
  }

  var santa = document.createElement('button');
  santa.type = 'button';
  santa.className = 'xmas-santa';
  santa.setAttribute('aria-label', 'Weihnachtsgruß von VANA anzeigen');
  santa.innerHTML = SLEIGH;
  document.body.appendChild(santa);

  var toast = document.createElement('div');
  toast.className = 'xmas-toast';
  toast.setAttribute('role', 'status');
  document.body.appendChild(toast);
  var toastTimer = 0;
  function greet() {
    toast.innerHTML = '<strong>Frohe Weihnachten!</strong><span>…und einen guten Start ins neue Jahr. Ihr&nbsp;VANA&#8209;Team</span>';
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('show'); }, 5200);
  }
  santa.addEventListener('click', greet);

  var flights = 0;
  function fly() {
    if (document.hidden) { setTimeout(fly, 5000); return; }
    var ltr = flights % 2 === 0; // abwechselnd von links und rechts
    santa.classList.toggle('rtl', !ltr);
    santa.classList.remove('go'); void santa.offsetWidth; santa.classList.add('go');
    flights++;
  }
  santa.addEventListener('animationend', function (e) {
    if (e.target !== santa) return;
    santa.classList.remove('go');
    if (flights < 6) setTimeout(fly, 38000 + Math.random() * 20000);
  });
  if (still) {
    // Ohne Bewegung: Weihnachtsmann sitzt still unten links und grüßt beim Antippen
    santa.classList.add('parked');
  } else {
    setTimeout(fly, 4500);
  }
})();
