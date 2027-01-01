/* نسخهٔ نمایشی: همان window.API قرارداد، کاملاً داخل مرورگر. داده‌ها در IndexedDB می‌ماند و اگر بسته باشد در حافظه. */
(function () {
  'use strict';
  var DELAY = 80, DB = 'shab-shirin-demo', VERSION = 1, DAY = 86400, TEHRAN = 12600;
  var STATUSES = ['new', 'confirmed', 'packing', 'sent', 'delivered', 'canceled', 'returned'];
  var NEXT = {
    new: ['confirmed', 'packing', 'canceled'], confirmed: ['packing', 'sent', 'canceled'], packing: ['confirmed', 'sent', 'canceled'],
    sent: ['delivered', 'returned'], delivered: ['returned'], canceled: [], returned: []
  };
  var S = null, db = null, queue = Promise.resolve(), ready = null, hits = {};

  /* ---------- ابزار ---------- */
  var now = function () { return Math.floor(Date.now() / 1000); };
  var clone = function (x) { return x === undefined ? undefined : JSON.parse(JSON.stringify(x)); };
  var fa = function (n) { return Number(n).toLocaleString('fa-IR'); };
  function digits(v) {
    return String(v == null ? '' : v).replace(/[۰-۹]/g, function (d) { return d.charCodeAt(0) - 1776; })
      .replace(/[٠-٩]/g, function (d) { return d.charCodeAt(0) - 1632; });
  }
  function text(v, max) {
    return String(v == null ? '' : v).replace(/ي/g, 'ی').replace(/ك/g, 'ک').replace(/\r\n?/g, '\n')
      .replace(/[\u0000-\u0008\u000b-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g, '').trim().slice(0, max || 200);
  }
  function int(v) {
    if (typeof v === 'number') return Number.isInteger(v) ? v : NaN;
    var s = digits(v).replace(/[,،٬\s]/g, '');
    return /^-?\d+$/.test(s) ? parseInt(s, 10) : NaN;
  }
  function phone(v) {
    var s = digits(v).replace(/[^\d]/g, '').replace(/^(0098|98)/, '');
    if (/^9\d{9}$/.test(s)) s = '0' + s;
    return /^09\d{9}$/.test(s) ? s : '';
  }
  function rand(len, abc) {
    var out = '', b = new Uint8Array(len);
    crypto.getRandomValues(b);
    for (var i = 0; i < len; i++) out += abc[b[i] % abc.length];
    return out;
  }
  var hex32 = function () { return rand(32, '0123456789abcdef'); };
  var isHex = function (v) { return /^#[0-9a-f]{6}$/i.test(v || ''); };
  function fail(status, code, message, fields) {
    var e = { status: status, code: code, message: message };
    if (fields) e.fields = fields;
    throw e;
  }
  function invalid(fields, message) { fail(422, 'validation', message || 'چند مورد را کامل یا درست کنید.', fields); }
  function missing(what) { fail(404, 'not_found', (what || 'این مورد') + ' پیدا نشد.'); }
  function limit(key, max, seconds) {
    var t = now();
    hits[key] = (hits[key] || []).filter(function (x) { return x > t - seconds; });
    if (hits[key].length >= max) fail(429, 'rate', 'چند بار پشت سر هم تلاش شد. چند دقیقه صبر کنید و دوباره امتحان کنید.');
    hits[key].push(t);
  }
  var id = function () { return ++S.seq; };
  var find = function (list, i) { return list.find(function (x) { return x.id === Number(i); }); };

  /* ---------- نگه‌داری ---------- */
  function openDb() {
    return new Promise(function (ok) {
      var done = function (v) { clearTimeout(t); ok(v); };
      var t = setTimeout(function () { ok(null); }, 1500);
      try {
        var r = indexedDB.open(DB, 1);
        r.onupgradeneeded = function () { r.result.createObjectStore('kv'); };
        r.onsuccess = function () { done(r.result); };
        r.onerror = r.onblocked = function () { done(null); };
      } catch (e) { done(null); }
    });
  }
  function kv(mode, fn) {
    return new Promise(function (ok) {
      if (!db) return ok(null);
      try {
        var tx = db.transaction('kv', mode), r = fn(tx.objectStore('kv'));
        tx.oncomplete = function () { ok(r.result); };
        tx.onerror = tx.onabort = function (e) { if (e && e.preventDefault) e.preventDefault(); ok(null); };
      } catch (e) { ok(null); }
    });
  }
  var save = function () { return kv('readwrite', function (s) { return s.put(S, 'state'); }); };
  function load() {
    return ready || (ready = openDb().then(function (d) {
      db = d;
      return kv('readonly', function (s) { return s.get('state'); });
    }).then(function (v) {
      if (v && v.version === VERSION) { S = v; return; }
      S = fresh();
      return save();
    }));
  }

  /* ---------- دادهٔ نمونه ---------- */
  function fresh() {
    var seed = clone(window.SEED || { settings: {}, categories: [], products: [] });
    var old = S, set = seed.settings;
    S = { version: VERSION, seq: 100, user: 'admin', pass: '1405', session: null, categories: [], products: [], orders: [], coupons: [], settings: null };
    set.shop = Object.assign({ name: '', tagline: '', phone: '', whatsapp: '', instagram: '', address: '', hours: '', map_url: '', enamad_id: '', enamad_code: '' }, set.shop);
    set.pay = Object.assign({ online: true, card: true, cod: false }, set.pay);
    set.pages = Object.assign({ about: '', returns: '', privacy: '', sizeguide: '' }, set.pages);
    if (!set.card || !set.card.number) set.card = { number: '0000000000000000', holder: 'صاحب کارت (نمونه)', bank: 'بانک نمونه' };
    set.gateway = { driver: 'zarinpal', sandbox: true, merchant: '' };
    set.sms = { enabled: false, key: '', sender: '' };
    S.settings = set;
    var bySlug = {}, t = now();
    seed.categories.forEach(function (c, i) { var o = { id: i + 1, slug: c.slug, name: c.name, sort: i }; bySlug[c.slug] = o.id; S.categories.push(o); });
    seed.products.forEach(function (p, i) {
      S.products.push({
        id: i + 1, slug: p.slug, name: p.name, cat_id: bySlug[p.cat], desc: p.desc || '', fabric: p.fabric || '', care: p.care || '',
        size_note: p.size_note || '', price: p.price, old_price: p.old_price || null, tone: p.tone, photos: [], colors: p.colors,
        variants: p.variants.map(function (v) { return { id: id(), color: v.color, size: v.size, stock: v.stock }; }),
        created: t - (seed.products.length - i) * DAY, active: p.active !== false, featured: !!p.featured, sort: i, deleted: false
      });
    });
    S.coupons = (seed.coupons || []).map(function (c) {
      return Object.assign({ min: 0, max_uses: 0, uses: 0, expires: null, active: true }, c, { id: id() });
    });
    if (!S.coupons.length) S.coupons.push({ id: id(), code: 'SHIRIN10', type: 'percent', value: 10, min: 1000000, max_uses: 50, uses: 1, expires: t + 30 * DAY, active: true });
    sampleOrders(t);
    var out = S; S = old;
    return out;
  }
  function sampleOrders(t) {
    if (!S.products.length) return;
    var H = 3600, list = [
      { ago: 2 * H, who: ['سارا نمونه', '09120000001'], where: ['تهران', 'تهران', 'خیابان نمونه، کوچهٔ اول، پلاک ۱۲، واحد ۳', '1234567890'], items: [[0, 0, 1], [4, 1, 1]], ship: 0, pay: 'online', status: 'new', paid: 'paid', note: 'لطفاً بعد از ساعت ۴ بفرستید.' },
      { ago: 5 * H, who: ['مریم آزمایشی', '09120000002'], where: ['مازندران', 'چالوس', 'خیابان نمونه، ساختمان دوم', '1234567891'], items: [[1, 1, 1]], ship: 1, pay: 'card', status: 'new', paid: 'review', ref: '482913', last4: '4417' },
      { ago: 1.2 * DAY, who: ['نگار نمونه', '09120000003'], where: ['گیلان', 'رشت', 'بلوار آزمایشی، پلاک ۸', '1234567892'], items: [[2, 2, 2]], ship: 0, pay: 'online', status: 'confirmed', paid: 'paid' },
      { ago: 3.3 * DAY, who: ['لیلا آزمایشی', '09120000004'], where: ['اصفهان', 'اصفهان', 'خیابان نمونه، پلاک ۴۰، طبقهٔ دوم', '1234567893'], items: [[3, 1, 1]], ship: 0, pay: 'online', status: 'sent', paid: 'paid', tracking: '100200300400500600700800' },
      { ago: 7.1 * DAY, who: ['هدیه نمونه', '09120000005'], where: ['', '', '', ''], items: [[5, 1, 1], [4, 0, 1]], ship: 2, pay: 'card', status: 'delivered', paid: 'paid', ref: '771204', last4: '9021' },
      { ago: 11.4 * DAY, who: ['الهام آزمایشی', '09120000006'], where: ['تهران', 'کرج', 'خیابان نمونه، پلاک ۵', '1234567894'], items: [[0, 2, 1]], ship: 0, pay: 'online', status: 'canceled', paid: 'unpaid' }
    ];
    list.forEach(function (o) {
      var ship = S.settings.shipping[Math.min(o.ship, S.settings.shipping.length - 1)], at = Math.round(t - o.ago), sub = 0;
      var items = o.items.map(function (x) {
        var p = S.products[x[0] % S.products.length], v = p.variants[x[1] % p.variants.length];
        sub += p.price * x[2];
        return { variant_id: v.id, product_id: p.id, name: p.name, color: v.color, size: v.size, price: p.price, qty: x[2] };
      });
      var cost = shipCost(ship, sub), hist = [{ at: at, status: 'new' }];
      if (o.status === 'canceled') hist.push({ at: at + 1800, status: 'canceled' });
      else STATUSES.slice(1, STATUSES.indexOf(o.status) + 1).forEach(function (s, i) { hist.push({ at: Math.round(at + (i + 1) * Math.min(o.ago / 6, 20 * H)), status: s }); });
      S.orders.push({
        id: id(), code: code(), token: hex32(), idem: '', status: o.status, pay_status: o.paid, pay_method: o.pay, created: at, expires: null,
        items: items, subtotal: sub, discount: 0, coupon: null, ship_id: ship.id, ship_name: ship.name, ship_cost: cost, total: sub + cost,
        name: o.who[0], phone: o.who[1], province: o.where[0], city: o.where[1], address: o.where[2], postal: o.where[3], note: o.note || '',
        tracking: o.tracking || '', ref_id: o.pay === 'online' && o.paid === 'paid' ? rand(9, '123456789') : '', card_ref: o.ref || '', card_last4: o.last4 || '',
        history: hist, admin_note: '', attention: null, held: o.status !== 'canceled'
      });
    });
  }

  /* ---------- قیمت، موجودی، سفارش ---------- */
  function code() {
    for (;;) {
      var c = 'SH' + rand(5, 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789');
      if (!S.orders.some(function (o) { return o.code === c; })) return c;
    }
  }
  function variant(i) {
    for (var k = 0; k < S.products.length; k++) {
      var v = find(S.products[k].variants, i);
      if (v) return { p: S.products[k], v: v };
    }
    return null;
  }
  function shipCost(ship, after) {
    if (!ship || ship.pay_on_delivery) return 0;
    var f = S.settings.free_ship_over;
    return f && after >= f ? 0 : ship.price;
  }
  function couponFor(raw, sub) {
    var c = digits(text(raw, 40)).toUpperCase().replace(/\s/g, '');
    if (!c) return null;
    var k = S.coupons.find(function (x) { return x.code === c; }), no = function (m) { return { ok: false, code: c, message: m, discount: 0 }; };
    if (!k || !k.active) return no('این کد تخفیف پیدا نشد.');
    if (k.expires && k.expires < now()) return no('مهلت این کد تخفیف تمام شده است.');
    if (k.max_uses && k.uses >= k.max_uses) return no('ظرفیت این کد تخفیف پر شده است.');
    if (sub < k.min) return no('این کد برای خرید بالای ' + fa(k.min) + ' تومان است.');
    var d = k.type === 'percent' ? Math.floor(sub * k.value / 100) : k.value;
    return { ok: true, code: c, message: 'کد تخفیف اعمال شد.', discount: Math.min(d, sub), ref: k };
  }
  function quote(b) {
    var merged = {}, order = [];
    (Array.isArray(b.items) ? b.items : []).slice(0, 50).forEach(function (x) {
      var i = Number(x && x.variant_id), q = int(x && x.qty);
      if (!i || !(q > 0)) return;
      if (!merged[i]) { merged[i] = 0; order.push(i); }
      merged[i] += q;
    });
    var sub = 0, lines = order.map(function (i) {
      var f = variant(i), q = merged[i];
      if (!f || f.p.deleted || !f.p.active) return { variant_id: i, qty: q, ok: false, available: 0, price: f ? f.p.price : 0, name: f ? f.p.name : '', f: null };
      var ok = q <= f.v.stock;
      sub += f.p.price * (ok ? q : Math.min(q, f.v.stock));
      return { variant_id: i, qty: q, ok: ok, available: Math.min(f.v.stock, Math.max(5, q)), price: f.p.price, name: f.p.name, f: f };
    });
    var c = couponFor(b.coupon, sub), disc = c ? c.discount : 0;
    var ship = S.settings.shipping.find(function (s) { return s.id === b.shipping_id; });
    var cost = shipCost(ship, sub - disc);
    return { lines: lines, subtotal: sub, discount: disc, coupon: c, ship: ship, ship_cost: cost, total: sub - disc + cost };
  }
  function restock(o) {
    if (!o.held) return;
    o.held = false;
    o.items.forEach(function (i) { var f = variant(i.variant_id); if (f) f.v.stock += i.qty; });
    if (o.coupon) { var c = S.coupons.find(function (x) { return x.code === o.coupon; }); if (c && c.uses > 0) c.uses--; }
  }
  function hold(o) {
    var ok = o.items.every(function (i) { var f = variant(i.variant_id); return f && f.v.stock >= i.qty; });
    if (!ok) return false;
    o.items.forEach(function (i) { variant(i.variant_id).v.stock -= i.qty; });
    o.held = true;
    return true;
  }
  function setStatus(o, s) { if (o.status !== s) { o.status = s; o.history.push({ at: now(), status: s }); } }
  function sweep() {
    var t = now(), dirty = false;
    S.orders.forEach(function (o) {
      if (o.status === 'new' && o.pay_status === 'unpaid' && o.expires && o.expires <= t) { restock(o); setStatus(o, 'canceled'); dirty = true; }
    });
    return dirty;
  }
  function photoOf(o, i) { var p = find(S.products, i.product_id); return p && p.photos[0] ? p.photos[0].thumb : ''; }
  function slugOf(i) { var p = find(S.products, i.product_id); return p ? p.slug : ''; }
  function orderOut(o, admin) {
    var out = {
      code: o.code, status: o.status, pay_status: o.pay_status, pay_method: o.pay_method, created: o.created,
      expires: o.status === 'new' && o.pay_status === 'unpaid' ? o.expires : null,
      items: o.items.map(function (i) { return { name: i.name, color: i.color, size: i.size, price: i.price, qty: i.qty, slug: slugOf(i), thumb: photoOf(o, i) }; }),
      subtotal: o.subtotal, discount: o.discount, ship_name: o.ship_name, ship_cost: o.ship_cost, total: o.total, name: o.name,
      phone_masked: o.phone.slice(0, 4) + '***' + o.phone.slice(-4), city: o.city, address: o.address, postal: o.postal, tracking: o.tracking, ref_id: o.ref_id,
      card: o.pay_method === 'card' ? clone(S.settings.card) : null, history: clone(o.history),
      can_pay: o.pay_method === 'online' && o.status === 'new' && o.pay_status === 'unpaid'
    };
    if (admin) ['id', 'phone', 'province', 'note', 'coupon', 'admin_note', 'card_ref', 'card_last4', 'attention'].forEach(function (k) { out[k] = o[k]; });
    return out;
  }
  function byToken(c, token) {
    var o = S.orders.find(function (x) { return x.code === digits(c).toUpperCase(); });
    if (!o || !token || o.token !== token) missing('سفارش');
    return o;
  }
  function productOut(p, admin) {
    var out = {
      id: p.id, slug: p.slug, name: p.name, cat_id: p.cat_id, desc: p.desc, fabric: p.fabric, care: p.care, size_note: p.size_note, price: p.price,
      old_price: p.old_price, tone: p.tone, photos: clone(p.photos), colors: clone(p.colors),
      variants: p.variants.map(function (v) { return { id: v.id, color: v.color, size: v.size, stock: admin ? v.stock : Math.min(5, v.stock) }; }),
      sold_out: !p.variants.some(function (v) { return v.stock > 0; }), created: p.created, featured: p.featured, sort: p.sort
    };
    if (admin) out.active = p.active;
    return out;
  }
  var bySort = function (a, b) { return a.sort - b.sort || a.id - b.id; };
  var live = function () { return S.products.filter(function (p) { return !p.deleted; }).sort(bySort); };
  function cats(admin) {
    return S.categories.slice().sort(bySort).map(function (c) {
      return { id: c.id, slug: c.slug, name: c.name, count: live().filter(function (p) { return p.cat_id === c.id && (admin || p.active); }).length };
    });
  }
  function publicSettings() {
    var s = S.settings, P = [
      { id: 'online', name: 'پرداخت آنلاین', note: 'با همهٔ کارت‌های بانکی' },
      { id: 'card', name: 'کارت به کارت', note: 'بعد از واریز، شمارهٔ پیگیری را ثبت می‌کنید' },
      { id: 'cod', name: 'پرداخت هنگام تحویل', note: 'مبلغ را موقع گرفتن بسته می‌پردازید' }];
    return clone({ shop: s.shop, shipping: s.shipping, free_ship_over: s.free_ship_over || null, pay: P.filter(function (x) { return s.pay[x.id]; }), card: null, return_days: s.return_days, pages: s.pages });
  }
  function adminSettings() {
    var s = clone(S.settings);
    s.gateway = { driver: s.gateway.driver, sandbox: s.gateway.sandbox, merchant_set: !!s.gateway.merchant };
    s.sms = { enabled: s.sms.enabled, key_set: !!s.sms.key, sender: s.sms.sender };
    return s;
  }

  /* ---------- مسیرهای فروشگاه ---------- */
  var routes = [];
  function on(m, pattern, fn, open) { routes.push({ m: m, re: new RegExp('^' + pattern.replace(/\{id\}/g, '(\\d+)').replace(/\{code\}/g, '([A-Za-z0-9۰-۹]+)') + '$'), fn: fn, admin: /^\/api\/admin/.test(pattern) && !open }); }

  on('GET', '/api/boot', function () {
    return { settings: publicSettings(), categories: cats(false), products: live().filter(function (p) { return p.active; }).map(function (p) { return productOut(p, false); }) };
  });
  on('POST', '/api/cart/quote', function (b) {
    var q = quote(b);
    return {
      items: q.lines.map(function (l) { return { variant_id: l.variant_id, ok: l.ok, available: l.available, price: l.price, name: l.name }; }),
      subtotal: q.subtotal, discount: q.discount, coupon: q.coupon ? { code: q.coupon.code, message: q.coupon.message, ok: q.coupon.ok } : null, ship_cost: q.ship_cost, total: q.total
    };
  });
  on('POST', '/api/orders', function (b) {
    var idem = text(b.idem, 64);
    var same = idem && S.orders.find(function (o) { return o.idem === idem; });
    var reply = function (o) { return { order: orderOut(o), token: o.token, pay_url: orderOut(o).can_pay ? '#bank-' + o.code + '-' + o.token : null }; };
    if (same) return reply(same);
    limit('order', 20, 600);
    var q = quote(b), f = {}, ship = q.ship, ph = phone(b.phone), postal = digits(b.postal).replace(/\D/g, '');
    if (!q.lines.length) invalid({ items: 'سبد خرید خالی است.' }, 'سبد خرید خالی است.');
    if (text(b.name).length < 3) f.name = 'نام و نام خانوادگی را بنویسید.';
    if (!ph) f.phone = 'شمارهٔ موبایل را کامل بنویسید، مثل ۰۹۱۲۳۴۵۶۷۸۹.';
    if (!ship) f.shipping_id = 'روش ارسال را انتخاب کنید.';
    if (!b.pay_method || !S.settings.pay[b.pay_method]) f.pay_method = 'روش پرداخت را انتخاب کنید.';
    if (ship && ship.needs_address) {
      if (!text(b.province)) f.province = 'استان را انتخاب کنید.';
      if (!text(b.city)) f.city = 'شهر را بنویسید.';
      if (text(b.address, 500).length < 8) f.address = 'نشانی کامل را بنویسید.';
    }
    if (postal && postal.length !== 10) f.postal = 'کد پستی ۱۰ رقم است.';
    if (q.coupon && !q.coupon.ok) f.coupon = q.coupon.message;
    if (Object.keys(f).length) invalid(f);
    var short = {};
    q.lines.forEach(function (l) {
      if (!l.ok) short[l.variant_id] = l.available ? 'از این لباس فقط ' + fa(l.available) + ' عدد مانده است.' : 'این لباس تمام شده است.';
    });
    if (Object.keys(short).length) fail(409, 'stock', 'موجودی یکی از لباس‌ها تغییر کرده است. سبد خرید را ببینید.', short);
    var t = now(), o = {
      id: id(), code: code(), token: hex32(), idem: idem, status: 'new', pay_status: 'unpaid', pay_method: b.pay_method, created: t,
      expires: b.pay_method === 'online' ? t + 1800 : b.pay_method === 'card' ? t + DAY : null,
      items: q.lines.map(function (l) { return { variant_id: l.variant_id, product_id: l.f.p.id, name: l.f.p.name, color: l.f.v.color, size: l.f.v.size, price: l.price, qty: l.qty }; }),
      subtotal: q.subtotal, discount: q.discount, coupon: q.coupon ? q.coupon.code : null, ship_id: ship.id, ship_name: ship.name, ship_cost: q.ship_cost, total: q.total,
      name: text(b.name, 80), phone: ph, province: text(b.province, 40), city: text(b.city, 60), address: text(b.address, 500), postal: postal, note: text(b.note, 500),
      tracking: '', ref_id: '', card_ref: '', card_last4: '', history: [{ at: t, status: 'new' }], admin_note: '', attention: null, held: false
    };
    if (!o.total) { o.pay_status = 'paid'; o.expires = null; }
    hold(o);
    if (q.coupon) q.coupon.ref.uses++;
    S.orders.push(o);
    return reply(o);
  });
  on('POST', '/api/orders/track', function (b) {
    limit('track', 12, 300);
    var c = digits(text(b.code)).toUpperCase(), ph = phone(b.phone), f = {};
    if (!c) f.code = 'کد سفارش را بنویسید.';
    if (!ph) f.phone = 'شمارهٔ موبایل را کامل بنویسید.';
    if (Object.keys(f).length) invalid(f);
    var o = S.orders.find(function (x) { return x.code === c && x.phone === ph; });
    if (!o) fail(404, 'not_found', 'سفارشی با این کد و شماره پیدا نشد. هر دو را دوباره ببینید.');
    return { order: orderOut(o), token: o.token };
  });
  on('GET', '/api/orders/{code}', function (b, c, q) { return { order: orderOut(byToken(c, q.get('token'))) }; });
  on('POST', '/api/orders/{code}/pay', function (b, c) {
    var o = byToken(c, b.token);
    if (!orderOut(o).can_pay) fail(403, 'closed', o.pay_status === 'paid' ? 'این سفارش قبلاً پرداخت شده است.' : 'مهلت پرداخت این سفارش تمام شده است. دوباره سفارش بدهید.');
    return { pay_url: '#bank-' + o.code + '-' + o.token };
  });
  on('POST', '/api/orders/{code}/card', function (b, c) {
    var o = byToken(c, b.token), ref = digits(b.ref).replace(/\s/g, '').slice(0, 30), last = digits(b.last4).replace(/\D/g, ''), f = {};
    if (o.pay_method !== 'card' || o.status !== 'new' || o.pay_status === 'paid') fail(403, 'closed', 'برای این سفارش دیگر نمی‌شود واریز ثبت کرد.');
    if (!/^[0-9A-Za-z-]{4,}$/.test(ref)) f.ref = 'شمارهٔ پیگیری را از رسید بانک بنویسید.';
    if (last.length !== 4) f.last4 = 'چهار رقم آخر کارت خودتان را بنویسید.';
    if (Object.keys(f).length) invalid(f);
    o.card_ref = ref; o.card_last4 = last; o.pay_status = 'review';
    return { order: orderOut(o) };
  });
  on('POST', '/api/orders/{code}/cancel', function (b, c) {
    var o = byToken(c, b.token);
    if (o.status !== 'new' || o.pay_status === 'paid') fail(403, 'closed', 'این سفارش را از اینجا نمی‌شود لغو کرد. لطفاً به مزون پیام بدهید.');
    if (o.pay_status === 'review') o.attention = 'مشتری بعد از ثبت واریز، سفارش را لغو کرد. اگر پول رسیده است آن را برگردانید.';
    restock(o); setStatus(o, 'canceled');
    return { order: orderOut(o) };
  });
  on('POST', '/api/demo/pay', function (b) {
    var o = byToken(b.code, b.token);
    if (b.ok && o.pay_method === 'online' && o.pay_status === 'unpaid') {
      o.pay_status = 'paid'; o.ref_id = rand(9, '123456789');
      if (o.status === 'canceled') {
        if (hold(o)) setStatus(o, 'new');
        else o.attention = 'پرداخت بعد از پایان مهلت انجام شد و لباس دیگر موجود نیست. پول را برگردانید.';
      }
    }
    return { order: orderOut(o), paid: o.pay_status === 'paid' };
  });
  on('POST', '/api/demo/reset', function () { S = fresh(); return { ok: true }; });

  /* ---------- پرتال ---------- */
  on('POST', '/api/admin/login', function (b) {
    limit('login', 10, 600);
    if (digits(text(b.user)).toLowerCase() !== S.user || digits(b.pass) !== digits(S.pass)) fail(401, 'auth', 'نام کاربری یا رمز درست نیست.');
    hits.login = [];
    S.session = hex32();
    return { csrf: S.session, user: S.user };
  }, true);
  on('GET', '/api/admin/me', function () { return { csrf: S.session, user: S.user }; });
  on('POST', '/api/admin/logout', function () { S.session = null; return { ok: true }; }, true);
  on('POST', '/api/admin/password', function (b) {
    if (digits(b.old) !== digits(S.pass)) invalid({ old: 'رمز فعلی درست نیست.' });
    if (String(b.new || '').length < 8) invalid({ new: 'رمز تازه دست‌کم ۸ نویسه داشته باشد.' });
    S.pass = String(b.new);
    return { ok: true };
  });
  on('GET', '/api/admin/summary', function () {
    var t = now(), dayOf = function (x) { return Math.floor((x + TEHRAN) / DAY); }, today = dayOf(t);
    var counted = S.orders.filter(function (o) { return o.status !== 'canceled' && o.status !== 'returned' && (o.pay_status === 'paid' || o.pay_method === 'cod'); });
    var dom = parseInt(digits(new Intl.DateTimeFormat('en-US-u-ca-persian', { day: 'numeric', timeZone: 'Asia/Tehran' }).format(new Date(t * 1000))), 10) || 30;
    var sum = function (from, to) {
      var l = counted.filter(function (o) { var d = dayOf(o.created); return d >= from && d <= to; });
      return { orders: l.length, total: l.reduce(function (a, o) { return a + o.total; }, 0) };
    };
    var days = [], low = [];
    for (var i = 13; i >= 0; i--) { var s = sum(today - i, today - i); days.push({ date: new Date((today - i) * DAY * 1000).toISOString().slice(0, 10), total: s.total, orders: s.orders }); }
    live().filter(function (p) { return p.active; }).forEach(function (p) {
      p.variants.forEach(function (v) { if (v.stock <= 1) low.push({ product_id: p.id, name: p.name, color: v.color, size: v.size, stock: v.stock }); });
    });
    low.sort(function (a, b) { return a.stock - b.stock; });
    return {
      today: sum(today, today), month: sum(today - dom + 1, today),
      to_confirm: S.orders.filter(function (o) { return o.status === 'new' && (o.pay_status !== 'unpaid' || o.pay_method === 'cod'); }).length,
      to_pack: S.orders.filter(function (o) { return o.status === 'confirmed'; }).length, low_stock: low, days: days
    };
  });

  function readProduct(b, p) {
    var f = {}, out = {}, has = function (k) { return !p || b[k] !== undefined; };
    if (has('name')) { out.name = text(b.name, 120); if (out.name.length < 2) f.name = 'نام لباس را بنویسید.'; }
    if (has('cat_id')) { out.cat_id = Number(b.cat_id); if (!find(S.categories, out.cat_id)) f.cat_id = 'دسته را انتخاب کنید.'; }
    if (has('price')) { out.price = int(b.price); if (!(out.price >= 1000 && out.price <= 2e9)) f.price = 'قیمت را به تومان بنویسید.'; }
    if (has('old_price')) {
      var none = b.old_price == null || b.old_price === '' || b.old_price === 0;
      out.old_price = none ? null : int(b.old_price);
      var price = out.price || (p && p.price) || 0;
      if (!none && !(out.old_price > price)) f.old_price = 'قیمت قبلی باید از قیمت فروش بیشتر باشد.';
    }
    [['desc', 3000], ['fabric', 200], ['care', 500], ['size_note', 300]].forEach(function (k) { if (has(k[0])) out[k[0]] = text(b[k[0]], k[1]); });
    if (b.active !== undefined) out.active = !!b.active;
    if (b.featured !== undefined) out.featured = !!b.featured;
    if (b.tone !== undefined) { out.tone = String(b.tone).toLowerCase(); if (!isHex(out.tone)) f.tone = 'رنگ طرح درست نیست.'; }
    if (has('colors')) {
      var seen = {};
      out.colors = (Array.isArray(b.colors) ? b.colors : []).slice(0, 20).map(function (c) { return { name: text(c.name, 40), hex: String(c.hex || '').toLowerCase() }; });
      if (!out.colors.length) f.colors = 'دست‌کم یک رنگ انتخاب کنید.';
      out.colors.forEach(function (c) {
        if (!c.name || !isHex(c.hex)) f.colors = 'برای هر رنگ، نام بنویسید و رنگ را انتخاب کنید.';
        else if (seen[c.name]) f.colors = 'رنگ «' + c.name + '» دو بار آمده است.';
        seen[c.name] = 1;
      });
    }
    if (has('variants')) {
      var names = (out.colors || p.colors).map(function (c) { return c.name; }), keys = {};
      out.variants = (Array.isArray(b.variants) ? b.variants : []).slice(0, 300).map(function (v) { return { id: Number(v.id) || 0, color: text(v.color, 40), size: text(v.size, 30), stock: int(v.stock) }; });
      if (!out.variants.length) f.variants = 'دست‌کم یک سایز انتخاب کنید.';
      out.variants.forEach(function (v) {
        var k = v.color + '|' + digits(v.size);
        if (!v.size) f.variants = 'سایز خالی است.';
        else if (names.indexOf(v.color) < 0) f.variants = 'رنگ «' + v.color + '» در فهرست رنگ‌ها نیست.';
        else if (!(v.stock >= 0 && v.stock <= 9999)) f.variants = 'موجودی باید عددی از صفر به بالا باشد.';
        else if (keys[k]) f.variants = 'سایز ' + v.size + ' برای رنگ ' + v.color + ' دو بار آمده است.';
        keys[k] = 1;
      });
    }
    if (Object.keys(f).length) invalid(f);
    if (out.variants) {
      var old = p ? p.variants : [];
      out.variants.forEach(function (v) {
        var m = old.find(function (x) { return x.id === v.id; }) || old.find(function (x) { return x.color === v.color && x.size === v.size; });
        v.id = m ? m.id : id();
      });
    }
    return out;
  }
  function product(i, deleted) { var p = find(S.products, i); if (!p || (p.deleted && !deleted)) missing('این لباس'); return p; }
  function slugify(s, pre, list) {
    var base = digits(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 50);
    if (!/[a-z]/.test(base)) base = pre + '-' + rand(5, 'abcdefghjkmnpqrstuvwxyz23456789');
    var out = base, n = 2;
    while (list.some(function (x) { return x.slug === out; })) out = base + '-' + n++;
    return out;
  }
  function reorder(list, ids) {
    ids = (Array.isArray(ids) ? ids : []).map(Number);
    var rest = list.slice().sort(bySort).filter(function (x) { return ids.indexOf(x.id) < 0; });
    ids.map(function (i) { return find(list, i); }).filter(Boolean).concat(rest).forEach(function (x, i) { x.sort = i; });
  }
  on('GET', '/api/admin/products', function () { return { products: live().map(function (p) { return productOut(p, true); }) }; });
  on('POST', '/api/admin/products', function (b) {
    var d = readProduct(b, null), first = live()[0];
    var p = Object.assign({ active: true, featured: false, tone: d.colors[0].hex }, d, {
      id: id(), slug: slugify(d.name, 'p', S.products), photos: [], created: now(), sort: first ? first.sort - 1 : 0, deleted: false
    });
    S.products.push(p);
    return { product: productOut(p, true) };
  });
  on('PUT', '/api/admin/products/order', function (b) { reorder(live(), b.ids); return { ok: true }; });
  on('PUT', '/api/admin/products/{id}', function (b, i) { var p = product(i); Object.assign(p, readProduct(b, p)); return { product: productOut(p, true) }; });
  on('DELETE', '/api/admin/products/{id}', function (b, i) { product(i).deleted = true; return { ok: true }; });
  on('POST', '/api/admin/products/{id}/restore', function (b, i) {
    var p = product(i, true);
    if (!find(S.categories, p.cat_id)) { if (!S.categories.length) missing('دستهٔ این لباس'); p.cat_id = S.categories[0].id; }
    p.deleted = false;
    return { product: productOut(p, true) };
  });
  on('PUT', '/api/admin/products/{id}/photos', function (b, i) {
    var p = product(i), ids = (b.order || []).map(Number);
    p.photos.sort(function (a, c) { var x = ids.indexOf(a.id), y = ids.indexOf(c.id); return (x < 0 ? 999 : x) - (y < 0 ? 999 : y); });
    return { product: productOut(p, true), photos: clone(p.photos) };
  });
  on('DELETE', '/api/admin/photos/{id}', function (b, i) {
    var p = S.products.find(function (x) { return find(x.photos, i); });
    if (!p) missing('این عکس');
    p.photos = p.photos.filter(function (x) { return x.id !== Number(i); });
    return { ok: true };
  });

  on('GET', '/api/admin/categories', function () { return { categories: cats(true) }; });
  function catName(b, me) {
    var n = text(b.name, 60);
    if (!n) invalid({ name: 'نام دسته را بنویسید.' });
    if (S.categories.some(function (c) { return c.name === n && c !== me; })) invalid({ name: 'دسته‌ای با همین نام دارید.' });
    return n;
  }
  function category(i) { return find(S.categories, i) || missing('این دسته'); }
  var catOut = function (c) { return { category: cats(true).find(function (x) { return x.id === c.id; }) }; };
  on('POST', '/api/admin/categories', function (b) {
    var n = catName(b), c = { id: id(), slug: slugify(b.slug || n, 'cat', S.categories), name: n, sort: S.categories.reduce(function (m, x) { return Math.max(m, x.sort + 1); }, 0) };
    S.categories.push(c);
    return catOut(c);
  });
  on('PUT', '/api/admin/categories/order', function (b) { reorder(S.categories, b.ids); return { ok: true }; });
  on('PUT', '/api/admin/categories/{id}', function (b, i) { var c = category(i); c.name = catName(b, c); return catOut(c); });
  on('DELETE', '/api/admin/categories/{id}', function (b, i) {
    var c = category(i), n = live().filter(function (p) { return p.cat_id === c.id; }).length;
    if (n) invalid({ id: 'دسته خالی نیست.' }, 'در دستهٔ «' + c.name + '» ' + fa(n) + ' لباس هست. اول آن‌ها را به دستهٔ دیگری ببرید، بعد دسته را حذف کنید.');
    S.categories = S.categories.filter(function (x) { return x !== c; });
    return { ok: true };
  });

  function order(i) { return find(S.orders, i) || missing('سفارش'); }
  on('GET', '/api/admin/orders', function (b, q) {
    var PER = 20, st = q.get('status') || '', s = digits(text(q.get('q'), 60)).toLowerCase(), page = Math.max(1, int(q.get('page') || 1) || 1), counts = {};
    STATUSES.forEach(function (x) { counts[x] = 0; });
    S.orders.forEach(function (o) { counts[o.status]++; });
    var list = S.orders.filter(function (o) {
      return (!st || o.status === st) && (!s || o.code.toLowerCase().indexOf(s) >= 0 || o.phone.indexOf(s) >= 0 || digits(o.name).toLowerCase().indexOf(s) >= 0);
    }).sort(function (a, c) { return c.created - a.created || c.id - a.id; });
    return { orders: list.slice((page - 1) * PER, page * PER).map(function (o) { return orderOut(o, true); }), counts: counts, pages: Math.max(1, Math.ceil(list.length / PER)) };
  });
  on('GET', '/api/admin/orders/{id}', function (b, i) { return { order: orderOut(order(i), true) }; });
  on('PUT', '/api/admin/orders/{id}', function (b, i) {
    var o = order(i), pay = b.pay_status, st = b.status;
    if (pay !== undefined && ['unpaid', 'review', 'paid', 'refunded'].indexOf(pay) < 0) invalid({ pay_status: 'وضعیت پرداخت درست نیست.' });
    if (st !== undefined && st !== o.status) {
      if (STATUSES.indexOf(st) < 0 || NEXT[o.status].indexOf(st) < 0) invalid({ status: 'از این مرحله نمی‌شود به آن مرحله رفت.' }, 'وضعیت سفارش عوض شده است. صفحه را تازه کنید.');
      if (['confirmed', 'packing', 'sent'].indexOf(st) >= 0 && (pay || o.pay_status) !== 'paid' && o.pay_method !== 'cod') invalid({ status: 'اول پرداخت را تأیید کنید.' }, 'اول پرداخت این سفارش را تأیید کنید.');
    }
    if (pay !== undefined && pay !== o.pay_status) {
      o.pay_status = pay;
      if (pay === 'unpaid' && o.status === 'new' && o.pay_method !== 'cod') o.expires = now() + DAY;
      if (pay === 'refunded') o.attention = null;
    }
    if (b.tracking !== undefined) o.tracking = digits(text(b.tracking, 60));
    if (b.admin_note !== undefined) o.admin_note = text(b.admin_note, 1000);
    if (st !== undefined && st !== o.status) {
      if (st === 'canceled' || st === 'returned') {
        restock(o);
        if (o.pay_status === 'paid') o.attention = 'پول این سفارش گرفته شده است. آن را برگردانید و بعد ثبت کنید.';
      }
      if (st === 'delivered' && o.pay_method === 'cod') o.pay_status = 'paid';
      setStatus(o, st);
    }
    return { order: orderOut(o, true) };
  });

  function readCoupon(b, k) {
    var f = {}, c = Object.assign({ code: '', type: 'percent', value: 0, min: 0, max_uses: 0, expires: null, active: true }, k, b);
    var n = function (v) { return v == null || v === '' ? 0 : int(v); };
    c = { code: digits(text(c.code, 30)).toUpperCase().replace(/\s/g, ''), type: c.type === 'fixed' ? 'fixed' : 'percent', value: int(c.value), min: n(c.min), max_uses: n(c.max_uses), expires: c.expires ? int(c.expires) : null, active: !!c.active };
    if (!/^[A-Z0-9-]{3,30}$/.test(c.code)) f.code = 'کد را با حروف انگلیسی و عدد بنویسید، دست‌کم ۳ نویسه.';
    else if (S.coupons.some(function (x) { return x.code === c.code && x !== k; })) f.code = 'این کد را قبلاً ساخته‌اید.';
    if (c.type === 'percent' ? !(c.value >= 1 && c.value <= 90) : !(c.value >= 1000)) f.value = c.type === 'percent' ? 'درصد تخفیف بین ۱ تا ۹۰ باشد.' : 'مبلغ تخفیف را به تومان بنویسید.';
    if (!(c.min >= 0)) f.min = 'عدد درست نیست.';
    if (!(c.max_uses >= 0)) f.max_uses = 'عدد درست نیست.';
    if (Object.keys(f).length) invalid(f);
    return c;
  }
  on('GET', '/api/admin/coupons', function () { return { coupons: S.coupons.slice().reverse() }; });
  on('POST', '/api/admin/coupons', function (b) { var c = Object.assign({ id: 0, uses: 0 }, readCoupon(b)); c.id = id(); S.coupons.push(c); return { coupon: c }; });
  on('PUT', '/api/admin/coupons/{id}', function (b, i) { var c = find(S.coupons, i) || missing('این کد'); return { coupon: Object.assign(c, readCoupon(b, c)) }; });
  on('DELETE', '/api/admin/coupons/{id}', function (b, i) { var c = find(S.coupons, i) || missing('این کد'); S.coupons = S.coupons.filter(function (x) { return x !== c; }); return { ok: true }; });

  on('GET', '/api/admin/settings', function () { return adminSettings(); });
  on('PUT', '/api/admin/settings', function (b) {
    var s = clone(S.settings), f = {}, str = function (src, dst, keys) { keys.forEach(function (k) { if (src[k] !== undefined) dst[k[0] === '#' ? k.slice(1) : k] = text(src[k], 5000); }); };
    if (b.shop) {
      str(b.shop, s.shop, ['name', 'tagline', 'phone', 'whatsapp', 'instagram', 'address', 'hours', 'map_url', 'enamad_id', 'enamad_code']);
      s.shop.phone = digits(s.shop.phone); s.shop.enamad_id = digits(s.shop.enamad_id);
      if (!s.shop.name) f['shop.name'] = 'نام مزون را بنویسید.';
      if (s.shop.whatsapp) { var w = phone(s.shop.whatsapp); if (w) s.shop.whatsapp = w; else f['shop.whatsapp'] = 'شمارهٔ واتساپ را مثل ۰۹۱۲۳۴۵۶۷۸۹ بنویسید.'; }
      if (s.shop.map_url && !/^https:\/\//.test(s.shop.map_url)) f['shop.map_url'] = 'لینک نقشه باید با https:// شروع شود.';
      if (s.shop.enamad_id && !/^\d+$/.test(s.shop.enamad_id)) f['shop.enamad_id'] = 'شناسهٔ اینماد فقط عدد است.';
      s.shop.instagram = s.shop.instagram.replace(/^https?:\/\/(www\.)?instagram\.com\//, '').replace(/^@/, '').replace(/[/?].*$/, '');
    }
    if (b.shipping) {
      s.shipping = b.shipping.slice(0, 10).map(function (x, i) {
        var price = x.pay_on_delivery ? 0 : (x.price === '' || x.price == null ? 0 : int(x.price));
        if (!text(x.name)) f['shipping.' + i + '.name'] = 'نام روش ارسال را بنویسید.';
        if (!(price >= 0)) f['shipping.' + i + '.price'] = 'هزینه را به تومان بنویسید.';
        return { id: /^[a-z0-9-]+$/.test(x.id || '') ? x.id : 'ship-' + rand(5, 'abcdefghjkmnpqrstuvwxyz'), name: text(x.name, 60), note: text(x.note, 120), price: price, pay_on_delivery: !!x.pay_on_delivery, needs_address: !!x.needs_address };
      });
      if (!s.shipping.length) f.shipping = 'دست‌کم یک روش ارسال لازم است.';
    }
    if (b.free_ship_over !== undefined) { s.free_ship_over = b.free_ship_over ? int(b.free_ship_over) : null; if (s.free_ship_over !== null && !(s.free_ship_over > 0)) f.free_ship_over = 'مبلغ را به تومان بنویسید.'; }
    if (b.pay) { ['online', 'card', 'cod'].forEach(function (k) { if (b.pay[k] !== undefined) s.pay[k] = !!b.pay[k]; }); if (!s.pay.online && !s.pay.card && !s.pay.cod) f.pay = 'دست‌کم یک روش پرداخت را روشن بگذارید.'; }
    if (b.card) { str(b.card, s.card, ['number', 'holder', 'bank']); s.card.number = digits(s.card.number).replace(/\D/g, ''); }
    if ((b.card || b.pay) && s.pay.card) {
      if (!/^\d{16}$/.test(s.card.number)) f['card.number'] = 'شمارهٔ کارت ۱۶ رقم است.';
      if (!s.card.holder) f['card.holder'] = 'نام صاحب کارت را بنویسید.';
    }
    if (b.return_days !== undefined) { s.return_days = int(b.return_days); if (!(s.return_days >= 0 && s.return_days <= 60)) f.return_days = 'عددی بین ۰ تا ۶۰ بنویسید.'; }
    if (b.pages) str(b.pages, s.pages, ['about', 'returns', 'privacy', 'sizeguide']);
    if (b.gateway) {
      if (b.gateway.driver) s.gateway.driver = b.gateway.driver === 'zibal' ? 'zibal' : 'zarinpal';
      if (b.gateway.sandbox !== undefined) s.gateway.sandbox = !!b.gateway.sandbox;
      if (b.gateway.merchant) {
        s.gateway.merchant = digits(text(b.gateway.merchant, 60));
        if (s.gateway.driver === 'zarinpal' && !/^[0-9a-f-]{36}$/i.test(s.gateway.merchant)) f['gateway.merchant'] = 'کد پذیرندهٔ زرین‌پال ۳۶ نویسه است. آن را کامل کپی کنید.';
      }
    }
    if (b.sms) {
      if (b.sms.enabled !== undefined) s.sms.enabled = !!b.sms.enabled;
      if (b.sms.key) s.sms.key = text(b.sms.key, 200);
      if (b.sms.sender !== undefined) s.sms.sender = digits(text(b.sms.sender, 30));
      if (s.sms.enabled && !s.sms.key) f['sms.key'] = 'کلید پنل پیامک را بنویسید.';
    }
    if (Object.keys(f).length) invalid(f);
    S.settings = s;
    return adminSettings();
  });

  /* ---------- عکس ---------- */
  function decode(blob) {
    var viaImage = function () {
      return new Promise(function (ok, no) {
        var r = new FileReader(), im = new Image();
        r.onload = function () { im.src = r.result; }; r.onerror = no; im.onload = function () { ok(im); }; im.onerror = no;
        r.readAsDataURL(blob);
      });
    };
    return (window.createImageBitmap ? createImageBitmap(blob).catch(viaImage) : viaImage());
  }
  function shrink(im, max) {
    var w = im.naturalWidth || im.width, h = im.naturalHeight || im.height, k = Math.min(1, max / Math.max(w, h)), c = document.createElement('canvas'), x;
    c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k));
    x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height);
    var out = c.toDataURL('image/webp', 0.82);
    return out.indexOf('data:image/webp') === 0 ? out : c.toDataURL('image/jpeg', 0.82);
  }
  function upload(path, blob) {
    return run(function () {
      var m = /^\/api\/admin\/products\/(\d+)\/photos$/.exec(path);
      if (!m) missing('این نشانی');
      auth();
      var p = product(m[1]);
      if (p.photos.length >= 12) fail(422, 'validation', 'برای هر لباس تا ۱۲ عکس می‌شود گذاشت.');
      return decode(blob).catch(function () { fail(422, 'validation', 'این فایل به شکل عکس باز نشد. عکس JPG یا PNG بفرستید.'); }).then(function (im) {
        var photo = { id: id(), url: shrink(im, 1200), thumb: shrink(im, 480) };
        p.photos.push(photo);
        return { photo: photo };
      });
    }, true);
  }

  /* ---------- اجرا ---------- */
  function auth() { if (!S.session) fail(401, 'auth', 'دوباره وارد پرتال شوید.'); }
  function run(fn, write) {
    var job = queue.then(load).then(function () {
      var before = write ? clone(S) : null, dirty = sweep();
      return Promise.resolve().then(fn).then(function (r) {
        var out = clone(r);
        return write || dirty ? save().then(function () { return out; }) : out;
      }, function (e) {
        if (before) { S = before; if (dirty) sweep(); }
        if (e && e.code && e.status) throw e;
        if (window.console) console.error(e);
        throw { status: 500, code: 'server', message: 'کاری انجام نشد. یک بار دیگر امتحان کنید.' };
      });
    });
    queue = job.catch(function () {});
    return new Promise(function (ok) { setTimeout(ok, DELAY); }).then(function () { return job; });
  }
  function call(method, path, body) {
    method = String(method).toUpperCase();
    return run(function () {
      var u = new URL(path, 'http://demo.local'), p = decodeURIComponent(u.pathname), b = body === undefined || body === null ? {} : clone(body);
      for (var i = 0; i < routes.length; i++) {
        var r = routes[i], m = r.m === method && r.re.exec(p);
        if (m) {
          if (r.admin) auth();
          return r.fn.apply(null, [b].concat(m.slice(1), [u.searchParams]));
        }
      }
      missing('این نشانی');
    }, method !== 'GET');
  }

  window.API = { demo: true, call: call, upload: upload };
})();
