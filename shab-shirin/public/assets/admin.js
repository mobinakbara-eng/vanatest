/* پرتال شب شیرین. فقط با window.API حرف می‌زند؛ همهٔ متن‌ها با textContent نوشته می‌شوند. */
(function () {
  'use strict';
  var root = null, main = null, state = null, gen = 0, uid = 0;
  var Portal = window.Portal = { shopHref: '/', mount: mount, unmount: unmount };

  /* ---------- ابزار متن و عدد ---------- */
  var nf = new Intl.NumberFormat('fa-IR');
  var fa = function (n) { return nf.format(Number(n) || 0); };
  var faDigits = function (s) { return String(s == null ? '' : s).replace(/\d/g, function (d) { return '۰۱۲۳۴۵۶۷۸۹'[d]; }); };
  var latin = function (s) {
    return String(s == null ? '' : s).replace(/[۰-۹]/g, function (d) { return d.charCodeAt(0) - 1776; }).replace(/[٠-٩]/g, function (d) { return d.charCodeAt(0) - 1632; });
  };
  var onlyNum = function (s) { return latin(s).replace(/\D/g, ''); };
  var toInt = function (s) { var d = onlyNum(s); return d ? parseInt(d, 10) : null; };
  var toman = function (n) { return fa(n) + ' تومان'; };
  var plain = function (s) { return latin(s).replace(/ي/g, 'ی').replace(/ك/g, 'ک').toLowerCase().trim(); };
  function dateFmt(opt) {
    var f = new Intl.DateTimeFormat('fa-IR-u-ca-persian', Object.assign({ timeZone: 'Asia/Tehran' }, opt));
    return function (sec) { return f.format(new Date(sec * 1000)); };
  }
  var dDay = dateFmt({ day: 'numeric', month: 'long' }), dFull = dateFmt({ day: 'numeric', month: 'long', year: 'numeric' }),
    dWeek = dateFmt({ weekday: 'long', day: 'numeric', month: 'long' }), dTime = dateFmt({ hour: '2-digit', minute: '2-digit' }), dNum = dateFmt({ day: 'numeric' });
  function when(sec) {
    var now = Date.now() / 1000, same = dFull(sec) === dFull(now), yest = dFull(sec) === dFull(now - 86400);
    return (same ? 'امروز' : yest ? 'دیروز' : dDay(sec)) + '، ساعت ' + dTime(sec);
  }

  /* ---------- ساخت عنصر ---------- */
  function add(el, kids) {
    kids.forEach(function (k) {
      if (k == null || k === false) return;
      if (Array.isArray(k)) add(el, k);
      else el.append(k.nodeType ? k : document.createTextNode(String(k)));
    });
    return el;
  }
  function h(tag, props) {
    var bits = tag.split('.'), el = document.createElement(bits[0] || 'div');
    if (bits.length > 1) el.className = bits.slice(1).join(' ');
    var p = props || {};
    Object.keys(p).forEach(function (k) {
      var v = p[k];
      if (v == null || v === false) return;
      if (k.slice(0, 2) === 'on') el.addEventListener(k.slice(2), v);
      else if (k === 'class') el.className += ' ' + v;
      else if (k === 'vars') Object.keys(v).forEach(function (n) { el.style.setProperty(n, v[n]); });
      else if (k === 'value' || k === 'checked' || k === 'disabled' || k === 'htmlFor') el[k] = v;
      else el.setAttribute(k, v === true ? '' : v);
    });
    return add(el, Array.prototype.slice.call(arguments, 2));
  }
  var ICON = {
    today: 'M12 7.5a4.5 4.5 0 1 0 0 9 4.5 4.5 0 0 0 0-9ZM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6 19 19M5 19l1.4-1.4M17.6 6.4 19 5',
    orders: 'M5 8h14l1 13H4L5 8ZM9 11V6a3 3 0 0 1 6 0v5', products: 'M12 9V7.6c1.3-.4 2-1.2 2-2.4a2 2 0 0 0-4 0M12 9 3.4 15.6c-1 .8-.5 2.4.8 2.4h15.6c1.3 0 1.8-1.6.8-2.4L12 9Z',
    cats: 'M4 5h7v6H4zM13 5h7v6h-7zM4 13h7v6H4zM13 13h7v6h-7z', coupons: 'M4 6h16v4a2 2 0 0 0 0 4v4H4v-4a2 2 0 0 0 0-4V6ZM10 14l4-4M10 10h.01M14 14h.01',
    settings: 'M4 7h9M17 7h3M4 17h3M11 17h9M15 4.800a2.200 2.200 0 1 0 0 4.400 2.200 2.200 0 0 0 0-4.400ZM9 14.800a2.200 2.200 0 1 0 0 4.400 2.200 2.200 0 0 0 0-4.400Z', more: 'M5 7h14M5 12h14M5 17h14',
    out: 'M10 4H5v16h5M14 8l4 4-4 4M18 12H9', shop: 'M4 10v10h16V10M3 10l2-6h14l2 6a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0ZM10 20v-5h4v5', back: 'M9 5l7 7-7 7', go: 'M15 5l-7 7 7 7',
    plus: 'M12 5v14M5 12h14', minus: 'M5 12h14', up: 'M12 19V5M6 11l6-6 6 6', down: 'M12 5v14M6 13l6 6 6-6', x: 'M6 6l12 12M18 6 6 18', search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14ZM16.500 16.500 21 21',
    camera: 'M4 8h4l1.500-3h5L16 8h4v11H4V8ZM12 10a3.300 3.300 0 1 0 0 6.600 3.300 3.300 0 0 0 0-6.600Z', copy: 'M9 9h11v11H9zM5 15H4V4h11v1', phone: 'M6 3h4l1.500 5L9 10a12 12 0 0 0 5 5l2-2.500 5 1.500v4a2 2 0 0 1-2 2A16 16 0 0 1 4 5a2 2 0 0 1 2-2Z', check: 'M5 12.500 10 17 19 7', pack: 'M4 8l8-4 8 4v9l-8 4-8-4V8ZM4 8l8 4 8-4M12 12v9'
  };
  function icon(n) {
    var s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('class', 'p-ico'); p.setAttribute('d', ICON[n]); s.append(p);
    return s;
  }
  function btn(label, fn, cls, ic) { return h('button', { type: 'button', class: cls || 'btn', onclick: fn }, ic && icon(ic), h('span', null, label)); }
  function iconBtn(ic, label, fn, off) { return h('button.p-ib', { type: 'button', 'aria-label': label, title: label, onclick: fn, disabled: !!off }, icon(ic)); }
  function tile(src, tone, seed, cls) {
    if (src) return h('img.p-tile', { src: src, alt: '', loading: 'lazy', class: cls });
    return h('span.p-tile.p-cloth', { class: cls, 'data-pat': (Number(seed) || 0) % 4, vars: { '--tone': /^#[0-9a-f]{6}$/i.test(tone || '') ? tone : '#ffc2ce' }, 'aria-hidden': 'true' });
  }
  function swatch(hex) { return h('i.p-dot', { vars: { '--tone': hex } }); }

  /* ---------- ارتباط با سرور ---------- */
  function norm(e) {
    if (e && e.message && e.status) return e;
    return { status: 0, code: 'network', message: 'ارتباط برقرار نشد. اینترنت را ببینید و دوباره امتحان کنید.' };
  }
  function guard(fn, own) {
    return fn().catch(function (e) {
      e = norm(e);
      if (e.status === 401 && !own) return relogin(e).then(fn);
      if (e.code === 'csrf') return API.call('GET', '/api/admin/me').then(fn);
      throw e;
    }).catch(function (e) { throw norm(e); });
  }
  function call(m, p, b) { return guard(function () { return API.call(m, p, b); }, /\/(login|logout|me|password)$/.test(p)); }
  var asking = null;
  function relogin(err) {
    if (!asking) asking = new Promise(function (ok, no) {
      var done = false, s = sheet('دوباره وارد شوید', function (close) {
        return [h('p', null, 'مدتی گذشته و پرتال بسته شده است. هرچه نوشته‌اید سر جایش هست.'), loginForm(function () { done = true; close(); ok(); })];
      });
      s.addEventListener('close', function () { asking = null; if (!done) no(err); });
    });
    return asking;
  }

  /* ---------- پنجره، پیام، خطا ---------- */
  function sheet(title, build, cls) {
    var id = 'p-sheet-' + (++uid), d = h('dialog.p-sheet', { 'aria-labelledby': id, class: cls });
    var close = function () { if (!d.dataset.busy) { d.close(); } };
    var body = h('div.p-sheet-body');
    add(d, [h('div.p-sheet-head', null, h('h2', { id: id, tabindex: '-1', autofocus: true }, title), iconBtn('x', 'بستن', close)), body]);
    d.addEventListener('cancel', function (e) { if (d.dataset.busy) e.preventDefault(); });
    d.addEventListener('click', function (e) { if (e.target === d) close(); });
    d.addEventListener('close', function () { d.remove(); });
    d.hide = function () { delete d.dataset.busy; d.close(); };
    add(body, [build(d.hide, d)]);
    root.append(d);
    d.showModal();
    return d;
  }
  function confirmSheet(title, text, yes, fn) {
    sheet(title, function (close, d) {
      var msg = h('p.p-msg', { role: 'alert', hidden: true });
      return [h('p', null, text), msg, h('div.p-actions', null,
        btn(yes, function (e) { busy(e.currentTarget, d, function () { return Promise.resolve(fn()).then(close); }, msg); }),
        btn('نه، برگرد', close, 'btn soft'))];
    });
  }
  /* دکمه را تا پایان کار می‌بندد و خطا را همان‌جا نشان می‌دهد */
  function busy(b, scope, fn, msg, wait) {
    var label = b.querySelector('span'), old = label ? label.textContent : '';
    if (b.disabled) return Promise.resolve();
    b.disabled = true; b.setAttribute('aria-busy', 'true');
    if (label) label.textContent = wait || 'کمی صبر کنید…';
    if (scope) scope.dataset.busy = '1';
    if (msg) { msg.hidden = true; }
    var done = function () { b.disabled = false; b.removeAttribute('aria-busy'); if (label) label.textContent = old; if (scope) delete scope.dataset.busy; };
    return Promise.resolve().then(fn).then(function (r) { done(); return r; }, function (e) {
      done(); e = norm2(e);
      if (msg) { msg.textContent = e.message; msg.hidden = false; } else toast(e.message, { bad: true });
    });
  }
  function norm2(e) { if (!(e && e.message && e.status !== undefined) && window.console) console.error(e); return norm(e); }
  var toastTimer;
  function toast(text, o) {
    o = o || {};
    var box = root.querySelector('.p-toasts'), t = h('div.p-toast', { class: o.bad ? 'bad' : '' }, h('p', null, text));
    if (o.action) t.append(btn(o.action, function () { t.remove(); o.fn(); }, 'p-link'));
    box.replaceChildren(t);
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.remove(); }, o.action ? 9000 : o.bad ? 7000 : 3500);
  }
  function copy(text, host) {
    var ok = function () { toast('کپی شد.'); }, old = function () {
      var t = h('textarea.p-off', { value: text, readonly: true });
      (host || root).append(t); t.select();
      var done = false; try { done = document.execCommand('copy'); } catch (e) { /* مرورگر اجازه نداد */ }
      t.remove();
      if (done) ok(); else toast('کپی نشد. متن را با انگشت انتخاب و کپی کنید.', { bad: true });
    };
    try { navigator.clipboard.writeText(text).then(ok, old); } catch (e) { old(); }
  }

  /* ---------- فرم ---------- */
  function field(label, input, o) {
    o = o || {};
    var id = input.id || (input.id = 'p-f' + (++uid)), err = h('span.err', { id: id + 'e' });
    input.setAttribute('aria-describedby', id + 'e' + (o.hint ? ' ' + id + 'h' : ''));
    return h('div.field', { 'data-f': o.name, class: o.cls }, h('label', { htmlFor: id }, label), input, o.hint && h('span.p-hint', { id: id + 'h' }, o.hint), err);
  }
  function input(name, value, o) { return h('input', Object.assign({ name: name, type: 'text', value: value == null ? '' : value, autocomplete: 'off' }, o)); }
  function area(name, value, rows, o) { return h('textarea', Object.assign({ name: name, rows: rows || 3, value: value || '' }, o)); }
  function numInput(name, value, o) {
    var el = input(name, value == null || value === '' ? '' : fa(value), Object.assign({ inputmode: 'numeric' }, o));
    el.addEventListener('input', function () {
      var right = onlyNum(el.value.slice(el.selectionStart)).length, d = onlyNum(el.value).slice(0, 12);
      el.value = d ? fa(d) : '';
      var pos = el.value.length, n = 0;
      while (pos > 0 && n < right) { pos--; if (/[۰-۹]/.test(el.value[pos])) n++; }
      try { el.setSelectionRange(pos, pos); } catch (e) { /* مهم نیست */ }
    });
    return el;
  }
  function toggle(name, label, on, hint, fn) {
    var i = h('input', { type: 'checkbox', role: 'switch', name: name, checked: !!on, onchange: fn && function () { fn(i.checked); } });
    return h('label.p-switch', { 'data-f': name }, h('span', null, label, hint && h('small', null, hint)), i);
  }
  function select(name, options, value) {
    var s = h('select', { name: name }, options.map(function (o) { return h('option', { value: o[0] }, o[1]); }));
    s.value = value == null ? '' : value;
    return s;
  }
  function clearErrors(form) {
    form.querySelectorAll('[aria-invalid]').forEach(function (x) { x.removeAttribute('aria-invalid'); });
    form.querySelectorAll('.err').forEach(function (x) { x.textContent = ''; });
  }
  function showErrors(form, msg, e) {
    var rest = [], first = null, f = e.fields || {};
    Object.keys(f).forEach(function (k) {
      var slot = form.querySelector('[data-f="' + k.replace(/["\\]/g, '') + '"]');
      var err = slot && slot.querySelector('.err');
      if (!err) { rest.push(f[k]); return; }
      err.textContent = f[k];
      var c = slot.querySelector('input,select,textarea');
      if (c) c.setAttribute('aria-invalid', 'true');
      if (!first || (slot.compareDocumentPosition(first) & 4)) first = slot;
    });
    msg.textContent = rest.length ? rest.join(' ') : e.message;
    msg.hidden = !!(first && !rest.length && form.closest('dialog'));
    if (first) { var c = first.querySelector('input,select,textarea'); if (c) c.focus({ preventScroll: true }); first.scrollIntoView({ block: 'center' }); }
  }
  /* خانه‌ای که درست می‌شود، خطایش همان لحظه می‌رود */
  function fixed(form, slot, msg) {
    var err = slot && slot.querySelector('.err');
    if (!err || !err.textContent) return;
    err.textContent = '';
    slot.querySelectorAll('[aria-invalid]').forEach(function (x) { x.removeAttribute('aria-invalid'); });
    if (!form.querySelector('.err:not(:empty)')) msg.hidden = true;
  }
  /* دکمهٔ ذخیره: خطای هر خانه کنار همان خانه، و متن نوشته‌شده هیچ‌وقت پاک نمی‌شود */
  function submitter(form, msg, button, fn) {
    form.noValidate = true;
    form.addEventListener('input', function (ev) { fixed(form, ev.target.closest('[data-f]'), msg); });
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (button.disabled) return;
      clearErrors(form);
      busy(button, form.closest('dialog'), function () {
        return Promise.resolve().then(fn).catch(function (e) {
          e = norm2(e);
          setTimeout(function () { showErrors(form, msg, e); }, 0);
        });
      }, msg, 'در حال ذخیره…');
    });
    return form;
  }
  function saveBtn(label) { return h('button.btn', { type: 'submit' }, h('span', null, label || 'ذخیره')); }
  function fieldError(fields) { return { status: 422, code: 'validation', message: 'چند مورد را کامل یا درست کنید.', fields: fields }; }

  /* ---------- ورود ---------- */
  function loginForm(done) {
    var pass = input('pass', '', { type: 'password', autocomplete: 'current-password', dir: 'ltr', autocapitalize: 'off' });
    var user = input('user', '', { autocomplete: 'username', dir: 'ltr', autocapitalize: 'off', spellcheck: 'false' }), b = saveBtn('ورود'), msg = h('p.p-msg', { role: 'alert', hidden: true });
    var see = btn('نشان بده', function () { var on = pass.type === 'password'; pass.type = on ? 'text' : 'password'; see.firstChild.textContent = on ? 'پنهان کن' : 'نشان بده'; }, 'p-link');
    var f = h('form.p-form', null, field('نام کاربری', user, { name: 'user' }), h('div.p-pass', null, field('رمز', pass, { name: 'pass' }), see), msg, b,
      API.demo && h('p.p-hint', null, 'این نسخه نمونه است. نام کاربری admin و رمز ۱۴۰۵ را بزنید.'));
    return submitter(f, msg, b, function () {
      var fe = {};
      if (!user.value.trim()) fe.user = 'نام کاربری را بنویسید.';
      if (!pass.value) fe.pass = 'رمز را بنویسید.';
      if (fe.user || fe.pass) throw fieldError(fe);
      return API.call('POST', '/api/admin/login', { user: latin(user.value.trim()), pass: pass.value }).then(done);
    });
  }
  function showLogin() {
    root.replaceChildren(h('div.p-login', null, h('div.p-login-box', null, h('h1', null, 'پرتال شب شیرین'), h('p', null, 'سفارش‌ها، عکس لباس‌ها و موجودی را از اینجا مرتب کنید.'), loginForm(start)),
      shopLink('p-link')), h('div.p-toasts', { role: 'status' }));
  }
  function shopLink(cls) { return h('a', { class: cls, href: Portal.shopHref }, icon('shop'), h('span', null, 'دیدن فروشگاه')); }

  /* ---------- چارچوب ---------- */
  var TABS = [['today', 'امروز'], ['orders', 'سفارش‌ها'], ['products', 'لباس‌ها'], ['cats', 'دسته‌ها'], ['coupons', 'تخفیف‌ها'], ['settings', 'تنظیمات']];
  function remember() { try { sessionStorage.setItem('sh-portal', JSON.stringify({ tab: state.tab, arg: state.arg })); } catch (e) { /* حافظه بسته است */ } }
  function start() {
    var saved = null;
    try { saved = JSON.parse(sessionStorage.getItem('sh-portal')); } catch (e) { /* حافظه بسته است */ }
    state = { tab: 'today', arg: null, dirty: false, orders: { status: '', q: '' }, products: { q: '', cat: '' }, scroll: {}, all: null, cats: null };
    if (saved && VIEWS[saved.tab]) { state.tab = saved.tab; state.arg = saved.arg === 'new' ? null : saved.arg; }
    var side = h('nav.p-side', { 'aria-label': 'بخش‌های پرتال' }, h('p.p-brand', null, 'شب شیرین'),
      TABS.map(function (t) { return navBtn(t[0], t[1]); }), h('div.p-side-end', null, shopLink('p-nav'), btn('خروج', logout, 'p-nav', 'out')));
    var bar = h('nav.p-bar', { 'aria-label': 'بخش‌های پرتال' }, [TABS[0], TABS[1], TABS[2], ['more', 'بیشتر']].map(function (t) { return navBtn(t[0], t[1]); }));
    main = h('main.p-main');
    root.replaceChildren(side, main, bar, h('div.p-toasts', { role: 'status' }));
    render();
  }
  function navBtn(t, label) { var b = btn(label, function () { go(t); }, 'p-nav', t); b.dataset.tab = t; return b; }
  function logout() {
    leave(function () { API.call('POST', '/api/admin/logout').catch(function () {}).then(function () { state = null; try { sessionStorage.removeItem('sh-portal'); } catch (e) { /* */ } showLogin(); }); });
  }
  function leave(fn) {
    if (!state.dirty) return fn();
    confirmSheet('ذخیره نکرده‌اید', 'اگر از این صفحه بروید، تغییرهایی که ذخیره نشده پاک می‌شود.', 'بدون ذخیره برو', function () { state.dirty = false; fn(); });
  }
  function go(tab, arg, back) {
    leave(function () {
      if (!state.arg) state.scroll[state.tab] = window.scrollY;
      state.tab = tab; state.arg = arg == null ? null : arg;
      remember(); render(back);
    });
  }
  function render(back) {
    var g = ++gen, t = state.tab, under = ['cats', 'coupons', 'settings', 'more'].indexOf(t) >= 0;
    root.querySelectorAll('[data-tab]').forEach(function (b) {
      var on = b.dataset.tab === t || (b.dataset.tab === 'more' && under);
      if (on) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current');
    });
    root.classList.remove('p-editing');
    state.dirty = false;
    main.replaceChildren(h('div.p-load', { role: 'status' }, h('span', null, 'در حال آماده کردن…'), h('i'), h('i'), h('i')));
    window.scrollTo(0, 0);
    return Promise.resolve().then(function () { return VIEWS[t](state.arg); }).then(function (nodes) {
      if (g !== gen || !root) return;
      main.replaceChildren(add(h('div.p-page'), [nodes]));
      var h1 = main.querySelector('h1');
      if (h1) { h1.tabIndex = -1; h1.focus({ preventScroll: true }); }
      if (back) window.scrollTo(0, state.scroll[t] || 0);
    }).catch(function (e) {
      if (g !== gen || !root) return;
      e = norm2(e);
      main.replaceChildren(h('div.p-page', null, h('div.p-empty', { role: 'alert' }, h('h1', null, 'این صفحه باز نشد'), h('p', null, e.message), btn('دوباره امتحان کن', function () { render(); }))));
    });
  }
  function head(title, o) {
    o = o || {};
    return h('header.p-head', null, o.back && btn(o.back[0], o.back[1], 'p-back', 'back'), h('div.p-head-row', null, h('h1', null, title), o.action));
  }
  function sub(title) { return h('h2.p-h2', null, title); }
  function empty(title, text, action) { return h('div.p-empty', null, h('h2', null, title), text && h('p', null, text), action); }
  function loadProducts() { return call('GET', '/api/admin/products').then(function (r) { return (state.all = r.products); }); }
  function loadCats() { return call('GET', '/api/admin/categories').then(function (r) { return (state.cats = r.categories || r); }); }

  var VIEWS = {};
  VIEWS.more = function () {
    var row = function (t, label, note) { return h('button.p-row', { type: 'button', onclick: function () { go(t); } }, icon(t), h('span.p-grow', null, h('strong', null, label), h('span.p-soft', null, note)), icon('go')); };
    return [head('بیشتر'), h('div.p-list', null, row('cats', 'دسته‌ها', 'مانتو، پیراهن و بقیهٔ دسته‌های فروشگاه'), row('coupons', 'تخفیف‌ها', 'کد تخفیف برای مشتری‌ها'),
      row('settings', 'تنظیمات', 'اطلاعات مزون، ارسال، پرداخت و رمز')), h('div.p-actions', null, shopLink('btn soft'), btn('خروج از پرتال', logout, 'btn soft', 'out'))];
  };

  /* ---------- امروز ---------- */
  VIEWS.today = function () {
    return Promise.all([call('GET', '/api/admin/summary'), call('GET', '/api/admin/orders?status=new')]).then(function (r) {
      var s = r[0], fresh = r[1].orders, counts = r[1].counts || {};
      var review = fresh.filter(function (o) { return o.pay_status === 'review'; }), ready = fresh.filter(function (o) { return o.pay_status === 'paid' || o.pay_method === 'cod'; });
      var nReady = r[1].pages > 1 ? s.to_confirm : ready.length;
      var job = function (n, title, text, cls, ic, fn) {
        return n ? h('li', null, h('button.p-job', { type: 'button', class: cls, onclick: fn }, h('b', null, fa(n)), h('span.p-grow', null, h('strong', null, title), h('span', null, text)), icon('go'))) : null;
      };
      var to = function (st, list) { return function () { if (list && list.length === 1) return go('orders', list[0].id); state.orders = { status: st, q: '' }; go('orders'); }; };
      var who = function (l) { return l.slice(0, 2).map(function (o) { return o.name; }).join('، ') + (l.length > 2 ? ' و دیگران' : ''); };
      var jobs = [job(review.length, 'واریز کارت به کارت را ببینید', who(review), 'warm', null, to('new', review)),
        job(nReady, 'سفارش تازه را تأیید کنید', who(ready), 'pink', null, to('new', ready)),
        job(s.to_pack, 'سفارش را بسته‌بندی کنید', 'تأیید شده و آمادهٔ بستن', 'green', null, to('confirmed')),
        job(counts.packing, 'بسته را بفرستید', 'بسته‌بندی شده و منتظر ارسال', 'green', null, to('packing'))].filter(Boolean);
      return [h('header.p-hero', null, h('div.p-hero-in', null, h('h1', null, 'فروش امروز'), h('p.p-big', null, fa(s.today.total), h('small', null, 'تومان')),
        h('p', null, s.today.orders ? fa(s.today.orders) + ' سفارش امروز' : 'امروز هنوز سفارش پرداخت‌شده‌ای نیست', h('br'), 'این ماه: ' + toman(s.month.total) + ' از ' + fa(s.month.orders) + ' سفارش')), chart(s.days || [])),
      sub('کارهای امروز'), jobs.length ? h('ul.p-jobs', null, jobs) : h('p.p-calm', null, 'همه‌چیز رسیدگی شده است. سفارش تازه که بیاید، اینجا می‌بینید.'), lowStock(s.low_stock || [])];
    });
  };
  function chart(days) {
    if (!days.length) return null;
    var max = Math.max.apply(null, days.map(function (d) { return d.total; })) || 1, at = days.length - 1;
    var sec = function (d) { return typeof d.date === 'number' ? d.date : Date.parse(d.date + 'T12:00:00Z') / 1000; };
    var say = function (d) { return dWeek(sec(d)) + ': ' + (d.orders ? toman(d.total) + '، ' + fa(d.orders) + ' سفارش' : 'بدون فروش'); };
    var cap = h('p.p-chart-cap', { 'aria-live': 'polite' }), bars = days.map(function (d) { return h('span.p-barcol', null, h('i', { vars: { '--v': d.total / max } }), h('em', null, faDigits(latin(dNum(sec(d)))))); });
    var pick = function (i) { at = Math.max(0, Math.min(days.length - 1, i)); bars.forEach(function (b, k) { b.classList.toggle('on', k === at); }); cap.textContent = say(days[at]); };
    var move = function (e) { var r = plot.getBoundingClientRect(); pick(Math.floor((r.right - e.clientX) / r.width * days.length)); };
    var plot = h('div.p-plot', { tabindex: '0', role: 'group', 'aria-label': 'فروش ۱۴ روز گذشته. با کلیدهای چپ و راست روزها را ببینید.', onpointermove: move, onpointerdown: move, onkeydown: function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); pick(at + 1); } if (e.key === 'ArrowRight') { e.preventDefault(); pick(at - 1); }
    } }, bars);
    pick(at);
    return h('div.p-chart', null, h('p.p-chart-title', null, '۱۴ روز گذشته'), plot, cap);
  }
  function lowStock(list) {
    if (!list.length) return null;
    var by = {}, ids = [];
    list.forEach(function (x) { if (!by[x.product_id]) { by[x.product_id] = { name: x.name, out: [], one: [] }; ids.push(x.product_id); } by[x.product_id][x.stock ? 'one' : 'out'].push(x.color + ' ' + faDigits(x.size)); });
    var row = function (id) {
      var p = by[id], txt = [p.out.length && 'تمام شده: ' + p.out.join('، '), p.one.length && 'رو به اتمام: ' + p.one.join('، ')].filter(Boolean);
      return h('button.p-row', { type: 'button', onclick: function () { stockSheet(Number(id), function () { render(); }); } }, h('span.p-grow', null, h('strong', null, p.name), txt.map(function (t) { return h('span.p-soft', null, t); })), h('span.p-do', null, 'موجودی'));
    };
    var box = h('div.p-list', null, ids.slice(0, 4).map(row));
    var more = ids.length > 4 && btn('دیدن ' + fa(ids.length - 4) + ' لباس دیگر', function () { add(box, [ids.slice(4).map(row)]); more.remove(); }, 'btn soft');
    return [sub('موجودی کم'), box, more];
  }

  /* ---------- سفارش‌ها ---------- */
  var STATUS = { new: 'جدید', confirmed: 'تأیید شده', packing: 'بسته‌بندی', sent: 'ارسال شده', delivered: 'تحویل شده', canceled: 'لغو شده', returned: 'مرجوعی' };
  var PAY = { unpaid: 'پرداخت نشده', review: 'واریز منتظر بررسی', paid: 'پرداخت شده', refunded: 'پول برگشته' };
  var METHOD = { online: 'پرداخت آنلاین', card: 'کارت به کارت', cod: 'هنگام تحویل' };
  function payText(o) { return o.pay_method === 'cod' && o.pay_status === 'unpaid' ? 'پرداخت هنگام تحویل' : PAY[o.pay_status] || ''; }
  function chip(o) { return h('span.p-chip', { 'data-s': o.status }, STATUS[o.status] || o.status); }

  VIEWS.orders = function (id) {
    if (id) return orderView(id);
    var f = state.orders, box = h('div'), chips = h('div.p-chips', { role: 'group', 'aria-label': 'وضعیت سفارش' }), seq = 0, timer;
    var q = h('input', { type: 'search', placeholder: 'کد، نام یا شماره', 'aria-label': 'جست‌وجوی سفارش', value: f.q, oninput: function () { clearTimeout(timer); timer = setTimeout(function () { f.q = q.value; load(1); }, 300); } });
    var drawChips = function (counts) {
      var sum = Object.keys(STATUS).reduce(function (a, k) { return a + (counts[k] || 0); }, 0);
      chips.replaceChildren.apply(chips, [['', 'همه', sum]].concat(Object.keys(STATUS).map(function (k) { return [k, STATUS[k], counts[k] || 0]; })).map(function (c) {
        return h('button', { type: 'button', 'aria-pressed': String(f.status === c[0]), onclick: function () { f.status = c[0]; drawChips(counts); load(1); } }, c[1] + ' ', h('b', null, fa(c[2])));
      }));
    };
    var load = function (page) {
      var me = ++seq;
      box.setAttribute('aria-busy', 'true');
      return call('GET', '/api/admin/orders?status=' + f.status + '&q=' + encodeURIComponent(f.q.trim()) + '&page=' + page).then(function (r) {
        if (me !== seq) return;
        box.removeAttribute('aria-busy');
        drawChips(r.counts || {});
        if (page === 1) box.replaceChildren();
        var old = box.querySelector('.p-more'); if (old) old.remove();
        if (!r.orders.length) box.append(empty(f.q || f.status ? 'سفارشی پیدا نشد' : 'هنوز سفارشی نیست', f.q ? 'کد، نام یا شمارهٔ دیگری را امتحان کنید.' : f.status ? 'در این وضعیت سفارشی نیست.' : 'اولین سفارش که ثبت شود، اینجا می‌آید.'));
        else {
          box.append(h('div.p-list', null, r.orders.map(orderRow)));
          if (page < r.pages) { var b = btn('سفارش‌های قدیمی‌تر', function () { busy(b, null, function () { return load(page + 1); }); }, 'btn soft p-more'); box.append(b); }
        }
      }, function (e) {
        if (me !== seq) return;
        box.removeAttribute('aria-busy');
        if (!box.childNodes.length) throw e;
        box.replaceChildren(h('div.p-empty', { role: 'alert' }, h('p', null, e.message), btn('دوباره امتحان کن', function () { load(1); })));
      });
    };
    return load(1).then(function () { return [head('سفارش‌ها'), h('div.p-search', null, icon('search'), q), chips, box]; });
  };
  function orderRow(o) {
    var n = o.items.reduce(function (a, i) { return a + i.qty; }, 0), first = o.items[0];
    return h('button.p-row.p-order', { type: 'button', onclick: function () { go('orders', o.id); } },
      h('span.p-grow', null, h('strong', null, o.name), h('span.p-soft', null, (first ? first.name : '') + (n > 1 ? ' و ' + fa(n - 1) + ' مورد دیگر' : '')), h('span.p-soft', null, when(o.created), ' ', h('bdi.p-code', null, o.code)), o.attention && h('span.p-flag', null, 'نیاز به رسیدگی')),
      h('span.p-order-end', null, chip(o), h('b', null, toman(o.total)), h('span.p-soft', { class: o.pay_status === 'review' ? 'hot' : '' }, payText(o))));
  }
  function addressText(o) { return [o.name, faDigits(o.phone), [o.province, o.city, o.address].filter(Boolean).join('، '), o.postal && 'کد پستی: ' + faDigits(o.postal)].filter(Boolean).join('\n'); }

  function orderView(id) {
    return Promise.all([call('GET', '/api/admin/orders/' + id), state.all ? null : loadProducts().catch(function () {})]).then(function (r) {
      var box = h('div'), typed = null;
      var put = function (body, done) { return call('PUT', '/api/admin/orders/' + id, body).then(function (x) { draw(x.order); if (done) toast(done); }); };
      var draw = function (o) {
        var pickup = !o.address, msg = h('p.p-msg', { role: 'alert', hidden: true });
        var act = function (label, body, done, cls, ic) { return btn(label, function (e) { busy(e.currentTarget, null, function () { return put(body, done); }, msg); }, cls, ic); };
        var ask = function (label, title, text, yes, body, done) { return btn(label, function () { confirmSheet(title, text, yes, function () { return put(body, done); }); }, 'btn soft'); };
        var next = [], note = '';
        if (o.status === 'new') {
          if (o.pay_status === 'paid' || o.pay_method === 'cod') next.push(act('سفارش را تأیید کن', { status: 'confirmed' }, 'سفارش تأیید شد.'));
          else if (o.pay_method === 'card') {
            note = o.pay_status === 'review' ? 'مشتری می‌گوید واریز کرده است. حساب بانکی را نگاه کنید؛ اگر ' + toman(o.total) + ' رسیده، تأیید کنید.' : 'مشتری هنوز واریز را ثبت نکرده است.' + (o.expires ? ' مهلت تا ' + when(o.expires) + '.' : '');
            next.push(act('پول رسیده است', { pay_status: 'paid' }, 'پرداخت تأیید شد.', o.pay_status === 'review' ? 'btn' : 'btn soft'));
            if (o.pay_status === 'review') next.push(ask('پولی نرسیده', 'واریز پیدا نشد؟', 'سفارش به «پرداخت نشده» برمی‌گردد و مشتری می‌تواند دوباره رسید ثبت کند.', 'بله، پولی نرسیده', { pay_status: 'unpaid' }, 'به پرداخت نشده برگشت.'));
          } else note = 'منتظر پرداخت مشتری است.' + (o.expires ? ' اگر تا ' + when(o.expires) + ' پرداخت نکند، خودش لغو می‌شود.' : '');
        }
        if (o.status === 'confirmed') next.push(act('بسته‌بندی را شروع کن', { status: 'packing' }, 'سفارش رفت به بسته‌بندی.'));
        if (o.status === 'packing') next.push(pickup ? act('آمادهٔ تحویل در مزون است', { status: 'sent' }, 'ثبت شد.') : btn('بسته را فرستادم', function () { trackingSheet(o, put, true); }));
        if (o.status === 'sent') next.push(act('به دست مشتری رسید', { status: 'delivered' }, 'سفارش تحویل شد.'));
        if (o.status === 'sent' && !pickup) next.push(btn('تغییر کد رهگیری', function () { trackingSheet(o, put, false); }, 'btn soft'));
        if ((o.status === 'canceled' || o.status === 'returned') && o.pay_status === 'paid') next.push(act('پول را برگرداندم', { pay_status: 'refunded' }, 'برگشت پول ثبت شد.'));

        var steps = ['new', 'confirmed', 'packing', 'sent', 'delivered'], at = steps.indexOf(o.status), names = ['ثبت', 'تأیید', 'بسته‌بندی', pickup ? 'آماده' : 'ارسال', 'تحویل'];
        var hist = h('ul.p-hist', null, (o.history || []).map(function (x) { return h('li', null, h('span', null, x.status === 'new' ? 'ثبت سفارش' : STATUS[x.status] || x.status), h('span.p-soft', null, when(x.at))); }));
        var memo = area('admin_note', typed !== null ? typed : o.admin_note, 3, { oninput: function () { typed = memo.value; state.dirty = typed !== (o.admin_note || ''); } });
        var sum = function (a, b, cls) { return h('div', { class: cls }, h('dt', null, a), h('dd', null, b)); };
        box.replaceChildren(
          h('header.p-head', null, btn('همهٔ سفارش‌ها', function () { go('orders', null, true); }, 'p-back', 'back'), h('div.p-head-row', null, h('h1', null, o.name), chip(o)),
            h('p.p-soft', null, 'سفارش ', h('bdi.p-code', null, o.code), '، ' + when(o.created))),
          at >= 0 ? h('ol.p-steps', null, names.map(function (n, i) { return h('li', { class: i <= at ? 'done' : '', 'aria-current': i === at ? 'step' : null }, n); })) : '',
          h('section.p-now', { 'data-s': o.pay_status === 'review' ? 'review' : o.status }, o.attention && h('p.p-flag-long', null, o.attention),
            h('p', null, h('strong', null, toman(o.total)), ' ', h('span', null, METHOD[o.pay_method] + '، ' + payText(o))),
            (o.card_ref || o.card_last4) && h('p', null, 'شمارهٔ پیگیری ', h('bdi.p-num', null, faDigits(o.card_ref)), '، چهار رقم آخر کارت ', h('bdi.p-num', null, faDigits(o.card_last4))),
            o.ref_id && h('p', null, 'کد پیگیری بانک ', h('bdi.p-num', null, faDigits(o.ref_id))),
            o.tracking && h('p', null, 'کد رهگیری ', h('bdi.p-num', null, faDigits(o.tracking)), ' ', btn('کپی', function () { copy(o.tracking); }, 'p-link')), note && h('p', null, note), msg, next.length ? h('div.p-actions', null, next) : ''),
          h('div.p-cols', null, h('section', null, sub('لباس‌ها'), h('ul.p-items', null, o.items.map(function (i) {
            var p = (state.all || []).find(function (x) { return x.slug === i.slug; }) || {};
            return h('li', null, tile(i.thumb, p.tone, p.id, 'sm'), h('span.p-grow', null, h('strong', null, i.name), h('span.p-soft', null, [i.color, i.size && 'سایز ' + faDigits(i.size)].filter(Boolean).join('، '))), h('span.p-qty', null, fa(i.qty) + ' عدد', h('b', null, toman(i.price * i.qty))));
          })), h('dl.p-sum', null, sum('جمع لباس‌ها', toman(o.subtotal)), o.discount ? sum('تخفیف' + (o.coupon ? ' با کد ' + o.coupon : ''), toman(o.discount) + ' کمتر') : '', sum(o.ship_name || 'ارسال', o.ship_cost ? toman(o.ship_cost) : 'بدون هزینه'), sum('جمع کل', toman(o.total), 'total'))),
          h('section', null, sub('گیرنده'), h('address.p-addr', null, h('strong', null, o.name), pickup ? h('span', null, 'تحویل در مزون') : h('span', null, [o.province, o.city, o.address].filter(Boolean).join('، ')), o.postal && h('span', null, 'کد پستی ', h('bdi.p-num', null, faDigits(o.postal)))),
            h('div.p-actions', null, h('a.btn.soft', { href: 'tel:' + o.phone }, icon('phone'), h('bdi.p-num', null, faDigits(o.phone))), btn(pickup ? 'کپی نام و شماره' : 'کپی نشانی', function () { copy(addressText(o)); }, 'btn soft', 'copy'), btn('برگهٔ بسته‌بندی', function () { packSheet(o, pickup); }, 'btn soft', 'pack')),
            o.note && h('div.p-quote', null, h('strong', null, 'یادداشت مشتری'), h('p', null, o.note)))),
          sub('یادداشت خودتان'), h('div.p-memo', null, field('فقط شما این را می‌بینید', memo, { name: 'admin_note' }), btn('ذخیرهٔ یادداشت', function (e) { busy(e.currentTarget, null, function () { var v = memo.value; return call('PUT', '/api/admin/orders/' + id, { admin_note: v }).then(function (x) { o.admin_note = x.order.admin_note; if (memo.value === v) { typed = null; state.dirty = false; } toast('یادداشت ذخیره شد.'); }); }); }, 'btn soft')),
          sub('سیر سفارش'), hist,
          ['new', 'confirmed', 'packing'].indexOf(o.status) >= 0 ? h('div.p-danger', null, ask('لغو سفارش', 'این سفارش لغو شود؟', 'لباس‌ها به موجودی برمی‌گردد.' + (o.pay_status === 'paid' ? ' مشتری ' + toman(o.total) + ' پرداخت کرده است و باید خودتان پول را برگردانید.' : ''), 'بله، لغو کن', { status: 'canceled' }, 'سفارش لغو شد.')) : '',
          o.status === 'sent' || o.status === 'delivered' ? h('div.p-danger', null, ask('ثبت مرجوعی', 'لباس‌ها پس فرستاده شد؟', 'لباس‌ها به موجودی برمی‌گردد. اگر پولی باید برگردد، بعد از آن ثبتش کنید.', 'بله، برگشت خورد', { status: 'returned' }, 'مرجوعی ثبت شد.')) : '');
      };
      draw(r[0].order);
      return box;
    });
  }
  function trackingSheet(o, put, send) {
    sheet(send ? 'بسته را فرستادید؟' : 'کد رهگیری', function (close) {
      var t = input('tracking', o.tracking ? faDigits(o.tracking) : '', { inputmode: 'numeric', dir: 'ltr' }), b = saveBtn(send ? 'ثبت ارسال' : 'ذخیره'), msg = h('p.p-msg', { role: 'alert', hidden: true });
      var f = h('form.p-form', null, field('کد رهگیری', t, { name: 'tracking', hint: 'روی رسید پست یا تیپاکس نوشته شده است. مشتری با آن بسته را دنبال می‌کند.' }), msg, b);
      var go2 = function (v) { return put(send ? { status: 'sent', tracking: v } : { tracking: v }, send ? 'ارسال ثبت شد.' : 'کد رهگیری ذخیره شد.').then(close); };
      if (send) f.append(btn('کد رهگیری ندارد', function (e) { busy(e.currentTarget, null, function () { return go2(''); }, msg); }, 'btn soft'));
      return submitter(f, msg, b, function () { var v = latin(t.value).trim(); if (!v && send) throw fieldError({ tracking: 'کد رهگیری را بنویسید، یا «کد رهگیری ندارد» را بزنید.' }); return go2(v); });
    });
  }
  function packSheet(o, pickup) {
    sheet('برگهٔ بسته‌بندی', function (close, d) {
      var lines = o.items.map(function (i) { return fa(i.qty) + ' عدد ' + i.name + '، ' + [i.color, i.size && 'سایز ' + faDigits(i.size)].filter(Boolean).join('، '); });
      return [h('div.p-slip', null, h('p.p-slip-top', null, h('b', null, 'شب شیرین'), h('bdi.p-code', null, o.code)), h('h3', null, 'گیرنده'), h('p.p-slip-who', null, o.name), h('p', null, h('bdi.p-num', null, faDigits(o.phone))),
        h('p', null, pickup ? 'تحویل در مزون' : [o.province, o.city, o.address].filter(Boolean).join('، ')), o.postal && h('p', null, 'کد پستی ', h('bdi.p-num', null, faDigits(o.postal))), h('h3', null, 'داخل بسته'),
        h('ul', null, lines.map(function (l) { return h('li', null, l); })), h('p', null, o.ship_name + (o.pay_method === 'cod' && o.pay_status !== 'paid' ? '. مبلغ دریافتی از مشتری: ' + toman(o.total) : '')), o.note && h('p', null, 'یادداشت مشتری: ' + o.note)),
      h('div.p-actions', null, !API.demo && btn('چاپ', function () { window.print(); }), btn('کپی متن', function () { copy(addressText(o) + '\n\n' + lines.join('\n') + '\n' + o.ship_name + '، سفارش ' + o.code, d); }, 'btn soft', 'copy'))];
    }, 'p-print');
  }

  /* ---------- لباس‌ها ---------- */
  function total(p) { return p.variants.reduce(function (a, v) { return a + v.stock; }, 0); }
  function cover(p, cls) { return tile(p.photos[0] && (p.photos[0].thumb || p.photos[0].url), p.tone, p.id, cls); }
  VIEWS.products = function (id) {
    if (id) return editor(id);
    return Promise.all([loadProducts(), loadCats()]).then(function () {
      var f = state.products, box = h('div'), all = state.all, cats = state.cats;
      var catName = function (i) { var c = cats.find(function (x) { return x.id === i; }); return c ? c.name : 'بدون دسته'; };
      var q = h('input', { type: 'search', placeholder: 'نام لباس', 'aria-label': 'جست‌وجوی لباس', value: f.q, oninput: function () { f.q = q.value; draw(); } });
      var cat = select('cat', [['', 'همهٔ دسته‌ها']].concat(cats.map(function (c) { return [c.id, c.name]; })), f.cat);
      cat.setAttribute('aria-label', 'دسته');
      cat.addEventListener('change', function () { f.cat = cat.value; draw(); });
      var patch = function (p, body, b, done) { return busy(b, null, function () { return call('PUT', '/api/admin/products/' + p.id, body).then(function (r) { all[all.indexOf(p)] = r.product; draw(); toast(done); }); }); };
      var row = function (p) {
        var n = total(p);
        return h('li.p-prod', { class: p.active ? '' : 'off', 'data-id': p.id }, h('button.p-prod-main', { type: 'button', onclick: function () { go('products', p.id); }, 'aria-label': 'ویرایش ' + p.name }, cover(p),
          h('span.p-grow', null, h('strong', null, p.name), h('span.p-soft', null, catName(p.cat_id)), h('span', null, toman(p.price), p.old_price && h('s', null, fa(p.old_price))), h('span', { class: n ? 'p-soft' : 'hot' }, n ? 'موجودی ' + fa(n) + ' عدد' : 'تمام شده'), !p.active && h('span.p-flag', null, 'پنهان از فروشگاه'))),
        h('div.p-prod-act', null, btn('موجودی', function () { stockSheet(p.id, function (np) { all[all.indexOf(p)] = np; draw(); }); }, 'p-mini'), btn(p.active ? 'پنهان کن' : 'نمایش بده', function (e) { patch(p, { active: !p.active }, e.currentTarget, p.active ? 'از فروشگاه پنهان شد.' : 'در فروشگاه دیده می‌شود.'); }, 'p-mini'),
          btn('حذف', function (e) { busy(e.currentTarget, null, function () { return removeProduct(p, function () { if (state.tab === 'products' && !state.arg) render(); }).then(function () { state.all = all = all.filter(function (x) { return x !== p; }); draw(); }); }); }, 'p-mini')));
      };
      var draw = function () {
        var s = plain(f.q), list = all.filter(function (p) { return (!f.cat || String(p.cat_id) === String(f.cat)) && (!s || plain(p.name).indexOf(s) >= 0); });
        if (!all.length) box.replaceChildren(empty('هنوز لباسی نگذاشته‌اید', 'عکس و قیمت اولین لباس را اضافه کنید تا در فروشگاه دیده شود.', btn('لباس تازه', function () { go('products', 'new'); }, 'btn', 'plus')));
        else if (!list.length) box.replaceChildren(empty('لباسی پیدا نشد', 'نام یا دستهٔ دیگری را امتحان کنید.'));
        else box.replaceChildren(h('ul.p-prods', null, list.map(row)));
        order.hidden = all.length < 2;
      };
      var order = btn('چیدن ترتیب', function () { arrange(all, catName); }, 'btn soft');
      var page = [head('لباس‌ها', { action: btn('لباس تازه', function () { go('products', 'new'); }, 'btn', 'plus') }), h('div.p-tools', null, h('div.p-search', null, icon('search'), q), cat, order), box];
      draw();
      return page;
    });
  };
  function removeProduct(p, refresh) {
    return call('DELETE', '/api/admin/products/' + p.id).then(function () {
      toast('«' + p.name + '» حذف شد.', { action: 'برگردان', fn: function () {
        call('POST', '/api/admin/products/' + p.id + '/restore').then(function () { toast('«' + p.name + '» برگشت.'); refresh(); }, function (e) { toast(e.message, { bad: true }); });
      } });
    });
  }
  function arrange(all, catName) {
    var list = all.slice(), ul = h('ul.p-list'), save = btn('ذخیرهٔ ترتیب', function (e) {
      busy(e.currentTarget, null, function () { return call('PUT', '/api/admin/products/order', { ids: list.map(function (p) { return p.id; }) }).then(function () { state.dirty = false; render(); toast('ترتیب تازه ذخیره شد.'); }); });
    });
    var draw = function (focus, dir) {
      ul.replaceChildren.apply(ul, list.map(function (p, i) {
        var mv = function (to, d) { return function () { list.splice(to, 0, list.splice(i, 1)[0]); state.dirty = true; draw(p.id, d); }; };
        return h('li.p-sort', { 'data-id': p.id }, cover(p, 'sm'), h('span.p-grow', null, h('strong', null, p.name), h('span.p-soft', null, catName(p.cat_id))), iconBtn('up', 'بالا بردن ' + p.name, mv(i - 1, 0), i === 0), iconBtn('down', 'پایین بردن ' + p.name, mv(i + 1, 1), i === list.length - 1));
      }));
      if (focus) { var b = ul.querySelector('[data-id="' + focus + '"]').querySelectorAll('.p-ib'); (b[dir].disabled ? b[1 - dir] : b[dir]).focus({ preventScroll: true }); }
    };
    draw();
    root.classList.add('p-editing');
    window.scrollTo(0, 0);
    main.replaceChildren(h('div.p-page', null, head('ترتیب لباس‌ها', { back: ['لباس‌ها', function () { go('products'); }] }), h('p', null, 'لباسی که بالاتر است، در فروشگاه زودتر دیده می‌شود.'), ul, h('div.p-savebar', null, save, btn('انصراف', function () { go('products'); }, 'btn soft'))));
  }

  /* ---------- رنگ × سایز ---------- */
  var COLORS = [['سفید', '#f7f3ee'], ['شیری', '#f3e6d8'], ['کرم', '#e6d3b8'], ['نسکافه‌ای', '#b08d6e'], ['مشکی', '#2b2629'], ['طوسی', '#a8a5ab'], ['صورتی', '#f2a7b5'], ['گلی', '#d9527c'], ['قرمز', '#c9303e'], ['زرشکی', '#8f2440'], ['زردآلویی', '#e9b98f'], ['خردلی', '#e0ae3c'], ['پسته‌ای', '#b9cf95'], ['سبز', '#4f8f5b'], ['زمردی', '#3f8f74'], ['آبی روشن', '#a9c8e6'], ['آبی', '#5b8fc9'], ['سرمه‌ای', '#2f3f6b'], ['یاسی', '#cdb6e3'], ['بنفش', '#7d5a9e']];
  var SIZES = ['۳۶', '۳۸', '۴۰', '۴۲', '۴۴', '۴۶', '۴۸', 'تک‌سایز'];
  function model(p) {
    var m = { colors: [], sizes: [], stock: {}, ids: {}, was: {} };
    p.colors.forEach(function (c) { m.colors.push({ uid: ++uid, name: c.name, hex: c.hex }); });
    p.variants.forEach(function (v) {
      if (m.sizes.indexOf(v.size) < 0) m.sizes.push(v.size);
      var c = m.colors.find(function (x) { return x.name === v.color; });
      if (!c) { c = { uid: ++uid, name: v.color, hex: p.tone || '#ffc2ce' }; m.colors.push(c); }
      m.stock[c.uid + '|' + v.size] = m.was[c.uid + '|' + v.size] = v.stock; m.ids[c.uid + '|' + v.size] = v.id;
    });
    return m;
  }
  function variantsOf(m, onlyKnown) {
    var out = [];
    m.colors.forEach(function (c) { m.sizes.forEach(function (s) { var k = c.uid + '|' + s; if (onlyKnown && !m.ids[k]) return; var v = { color: c.name.trim(), size: s, stock: m.stock[k] || 0 }; if (m.ids[k]) { v.id = m.ids[k]; if (m.was[k] !== undefined) v.stock_was = m.was[k]; } out.push(v); }); });
    return out;
  }
  function stockGrid(m, onlyKnown, changed) {
    return m.colors.map(function (c) {
      return h('div.p-stock', { role: 'group', 'aria-label': 'موجودی رنگ ' + c.name }, h('p.p-stock-name', null, swatch(c.hex), h('strong', null, c.name || 'رنگ بی‌نام')), h('div.p-stock-grid', null, m.sizes.map(function (s) {
        var k = c.uid + '|' + s;
        if (onlyKnown && !m.ids[k]) return null;
        var name = 'سایز ' + faDigits(s) + '، ' + c.name;
        var set = function (v) { m.stock[k] = Math.max(0, Math.min(9999, v)); i.value = fa(m.stock[k]).replace(/٬/g, ''); box.classList.toggle('zero', !m.stock[k]); less.disabled = !m.stock[k]; if (changed) changed(); };
        var less = iconBtn('minus', 'یکی کمتر، ' + name, function () { set((m.stock[k] || 0) - 1); }, !m.stock[k]);
        var i = h('input', { type: 'text', inputmode: 'numeric', value: fa(m.stock[k] || 0).replace(/٬/g, ''), 'aria-label': 'موجودی ' + name, onfocus: function () { i.select(); }, oninput: function () { m.stock[k] = Math.min(9999, toInt(i.value) || 0); i.value = faDigits(onlyNum(i.value).slice(0, 4)); box.classList.toggle('zero', !m.stock[k]); less.disabled = !m.stock[k]; if (changed) changed(); }, onblur: function () { set(m.stock[k] || 0); } });
        var box = h('div.p-cell', { class: m.stock[k] ? '' : 'zero' }, h('span', null, faDigits(s)), h('div', null, iconBtn('plus', 'یکی بیشتر، ' + name, function () { set((m.stock[k] || 0) + 1); }), i, less));
        return box;
      })));
    });
  }
  function stockSheet(id, done) {
    var open = function (p) {
      var m = model(p);
      sheet('موجودی ' + p.name, function (close) {
        var b = saveBtn('ذخیرهٔ موجودی'), msg = h('p.p-msg', { role: 'alert', hidden: true });
        return submitter(h('form.p-form', null, stockGrid(m, true), msg, h('div.p-sheet-foot', null, b)), msg, b, function () {
          return call('PUT', '/api/admin/products/' + p.id, { variants: variantsOf(m, true) }).then(function (r) { close(); toast('موجودی ذخیره شد.'); done(r.product); });
        });
      }, 'wide');
    };
    var have = (state.tab === 'products' && state.all || []).find(function (p) { return p.id === id; });
    if (have) return open(have);
    loadProducts().then(function (l) { var p = l.find(function (x) { return x.id === id; }); if (p) open(p); else toast('این لباس پیدا نشد.', { bad: true }); }, function (e) { toast(e.message, { bad: true }); });
  }

  /* ---------- آماده کردن عکس در گوشی ---------- */
  function decode(file) {
    var viaImage = function () {
      return new Promise(function (ok, no) {
        var r = new FileReader(), im = new Image();
        r.onload = function () { im.src = r.result; }; r.onerror = no; im.onload = function () { ok(im); }; im.onerror = no; r.readAsDataURL(file);
      });
    };
    return window.createImageBitmap ? createImageBitmap(file).catch(viaImage) : viaImage();
  }
  function paint(im, max) {
    var w = im.naturalWidth || im.width, hh = im.naturalHeight || im.height, k = Math.min(1, max / Math.max(w, hh)), c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(hh * k));
    x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, c.width, c.height);
    return c;
  }
  function prepare(file) {
    return decode(file).then(function (im) {
      var big = paint(im, 1600), view = paint(big, 420);
      if (im.close) im.close();
      var blob = function (type) { return new Promise(function (ok) { big.toBlob(ok, type, 0.84); }); };
      return blob('image/webp').then(function (b) { return b && b.type === 'image/webp' ? b : blob('image/jpeg'); }).then(function (b) {
        if (!b) throw new Error('blob');
        view.className = 'p-tile';
        return { blob: b, view: view, name: 'photo-' + (++uid) + (b.type === 'image/webp' ? '.webp' : '.jpg') };
      });
    });
  }

  /* ---------- ویرایش لباس ---------- */
  function editor(arg) {
    var fresh = arg === 'new';
    return Promise.all([loadCats(), fresh ? null : loadProducts()]).then(function (r) {
      var cats = r[0], p = fresh ? null : r[1].find(function (x) { return x.id === Number(arg); });
      if (!fresh && !p) { state.arg = null; remember(); throw { status: 404, code: 'not_found', message: 'این لباس پیدا نشد. شاید حذف شده باشد.' }; }
      if (!cats.length) return [head('لباس تازه', { back: ['لباس‌ها', function () { go('products', null, true); }] }), empty('اول یک دسته بسازید', 'هر لباس باید در یک دسته باشد، مثلاً مانتو یا پیراهن.', btn('رفتن به دسته‌ها', function () { go('cats'); }))];
      var base = p || { name: '', cat_id: '', desc: '', fabric: '', care: '', size_note: '', price: '', old_price: '', photos: [], colors: [], variants: [], tone: '', active: true, featured: false };
      var m = model(base), pid = p ? p.id : null, touch = function () { state.dirty = true; };
      if (fresh) m.sizes = ['۳۸', '۴۰', '۴۲', '۴۴'];
      if (fresh && state.products.cat) base.cat_id = Number(state.products.cat);

      /* عکس‌ها */
      var photos = base.photos.map(function (x) { return { id: x.id, src: x.thumb || x.url }; }), removed = [], grid = h('div.p-photos'), photoMsg = h('p.p-msg', { role: 'alert', hidden: true }), prog = h('div.p-prog', { hidden: true, role: 'status' });
      var file = h('input.p-off', { type: 'file', accept: 'image/*', multiple: true, 'aria-label': 'انتخاب عکس', tabindex: '-1', onchange: function () { take(Array.prototype.slice.call(file.files)); file.value = ''; } });
      var drag = null;
      var drawPhotos = function (focus, which) {
        grid.replaceChildren.apply(grid, photos.map(function (x, i) {
          var mv = function (to, w) { return function () { photos.splice(to, 0, photos.splice(i, 1)[0]); touch(); drawPhotos(x, w); }; }, n = 'عکس ' + fa(i + 1);
          var el = h('figure.p-photo', { draggable: 'true', ondragstart: function (e) { drag = x; e.dataTransfer.effectAllowed = 'move'; try { e.dataTransfer.setData('text/plain', ''); } catch (er) { /* */ } }, ondragover: function (e) { if (drag) e.preventDefault(); }, ondrop: function (e) {
            if (!drag) return; e.preventDefault(); var from = photos.indexOf(drag); photos.splice(i, 0, photos.splice(from, 1)[0]); drag = null; touch(); drawPhotos();
          } }, x.view || h('img.p-tile', { src: x.src, alt: n, draggable: 'false' }), i === 0 && h('b', null, 'عکس اصلی'), x.state && h('span.p-photo-state', { class: x.state === 'bad' ? 'bad' : '' }, x.state === 'bad' ? 'فرستاده نشد' : 'در حال فرستادن…'),
          h('figcaption', null, iconBtn('back', 'جلوتر بردن ' + n, mv(i - 1, 0), i === 0), iconBtn('x', 'برداشتن ' + n, function () { photos.splice(i, 1); if (x.id) removed.push(x.id); touch(); drawPhotos(); }), iconBtn('go', 'عقب‌تر بردن ' + n, mv(i + 1, 2), i === photos.length - 1)));
          x.el = el;
          return el;
        }).concat([btn(photos.length ? 'عکس بیشتر' : 'انتخاب عکس', function () { file.click(); }, 'p-addphoto', 'camera')]));
        if (focus) { var b = focus.el.querySelectorAll('.p-ib'); (b[which].disabled ? b[2 - which] : b[which]).focus({ preventScroll: true }); }
      };
      var take = function (files) {
        var bad = [], i = 0, room = 12 - photos.length, over = files.length > room;
        files = files.slice(0, Math.max(0, room));
        photoMsg.hidden = true; b.disabled = true; prog.hidden = false;
        var next = function () {
          if (i >= files.length) return;
          prog.textContent = 'آماده کردن عکس ' + fa(i + 1) + ' از ' + fa(files.length) + '…';
          var f = files[i++];
          return prepare(f).then(function (x) { photos.push(x); touch(); drawPhotos(); }, function () { bad.push(f.name); }).then(next);
        };
        return Promise.resolve().then(next).then(function () {
          prog.hidden = true; b.disabled = false;
          var t = [];
          if (bad.length) t.push('این فایل‌ها به شکل عکس باز نشد: ' + bad.join('، ') + '. عکس JPG یا PNG انتخاب کنید. اگر با آیفون گرفته‌اید، در تنظیمات دوربین، قالب «Most Compatible\u200f» را انتخاب کنید.');
          if (over) t.push('برای هر لباس تا ۱۲ عکس می‌شود گذاشت.');
          if (t.length) { photoMsg.textContent = t.join(' '); photoMsg.hidden = false; }
        });
      };
      grid.addEventListener('dragover', function (e) { if (!drag && e.dataTransfer.types.indexOf('Files') >= 0) e.preventDefault(); });
      grid.addEventListener('drop', function (e) { if (!drag && e.dataTransfer.files.length) { e.preventDefault(); take(Array.prototype.slice.call(e.dataTransfer.files)); } });

      /* رنگ و سایز */
      var chosen = h('div.p-chosen'), presets = h('div.p-presets', { role: 'group', 'aria-label': 'رنگ‌های آماده' }), sizes = h('div.p-presets', { role: 'group', 'aria-label': 'سایزها' }), cells = h('div.p-stocks');
      var drawCells = function () { ['colors', 'variants'].forEach(function (k) { if ((k === 'colors' ? m.colors : m.sizes).length && form) fixed(form, form.querySelector('[data-f=' + k + ']'), msg); }); cells.replaceChildren.apply(cells, m.colors.length && m.sizes.length ? stockGrid(m, false, touch) : [h('p.p-soft', null, 'رنگ و سایز را که انتخاب کنید، جای نوشتن موجودی اینجا می‌آید.')]); };
      var drawColors = function () {
        presets.replaceChildren.apply(presets, COLORS.map(function (c) {
          var on = m.colors.find(function (x) { return x.name === c[0]; });
          return h('button', { type: 'button', 'aria-pressed': String(!!on), onclick: function (e) { if (on) m.colors.splice(m.colors.indexOf(on), 1); else m.colors.push({ uid: ++uid, name: c[0], hex: c[1] }); touch(); drawColors(); drawCells(); var n = presets.children[COLORS.indexOf(c)]; if (n) n.focus({ preventScroll: true }); } }, swatch(c[1]), c[0]);
        }));
        var own = m.colors.filter(function (x) { return !COLORS.some(function (c) { return c[0] === x.name; }) || x.own; });
        chosen.replaceChildren.apply(chosen, own.map(function (c) {
          c.own = true;
          return h('div.p-own', null, h('input', { type: 'color', value: c.hex, 'aria-label': 'رنگ ' + c.name, oninput: function (e) { c.hex = e.target.value; touch(); drawCells(); } }), h('input', { type: 'text', value: c.name, placeholder: 'نام رنگ', 'aria-label': 'نام رنگ', maxlength: '40', oninput: function (e) { c.name = e.target.value; touch(); drawCells(); } }), iconBtn('x', 'برداشتن رنگ ' + c.name, function () { m.colors.splice(m.colors.indexOf(c), 1); touch(); drawColors(); drawCells(); }));
        }));
      };
      var drawSizes = function () {
        var list = SIZES.concat(m.sizes.filter(function (s) { return SIZES.indexOf(s) < 0; }));
        sizes.replaceChildren.apply(sizes, list.map(function (s, k) {
          var on = m.sizes.indexOf(s) >= 0;
          return h('button', { type: 'button', 'aria-pressed': String(on), onclick: function () { if (on) m.sizes.splice(m.sizes.indexOf(s), 1); else { m.sizes.push(s); m.sizes.sort(function (a, c) { var x = SIZES.indexOf(a), y = SIZES.indexOf(c); return (x < 0 ? 99 : x) - (y < 0 ? 99 : y); }); } touch(); drawSizes(); drawCells(); if (sizes.children[k]) sizes.children[k].focus({ preventScroll: true }); } }, faDigits(s));
        }));
      };
      var otherSize = h('input', { type: 'text', placeholder: 'مثلاً ۵۰ یا XL', 'aria-label': 'سایز دیگر', maxlength: '20' });
      var addSize = function () { var s = faDigits(latin(otherSize.value).trim()); if (!s) return otherSize.focus(); if (m.sizes.indexOf(s) < 0) m.sizes.push(s); otherSize.value = ''; touch(); drawSizes(); drawCells(); };
      otherSize.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); addSize(); } });

      var name = input('name', base.name, { maxlength: '120' }), cat = select('cat_id', [['', 'انتخاب کنید']].concat(cats.map(function (c) { return [c.id, c.name]; })), base.cat_id),
        price = numInput('price', base.price), old = numInput('old_price', base.old_price), desc = area('desc', base.desc, 4), fabric = input('fabric', base.fabric), care = area('care', base.care, 2), snote = input('size_note', base.size_note);
      var active = toggle('active', 'در فروشگاه دیده شود', base.active, 'خاموش که باشد فقط شما آن را می‌بینید.'), feat = toggle('featured', 'در صفحهٔ اول بیاید', base.featured), msg = h('p.p-msg', { role: 'alert', hidden: true }), b = saveBtn(fresh ? 'ذخیره و افزودن' : 'ذخیره');
      var err = function (n) { return h('div', { 'data-f': n }, h('span.err')); };
      var sec = function (title) { return h('section.p-sec', null, sub(title), Array.prototype.slice.call(arguments, 1)); };
      var form = h('form.p-form.p-editor', { oninput: touch }, sec('عکس‌ها', h('p.p-soft', null, 'عکس اول، عکس اصلی لباس است. با فلش‌ها جابه‌جا کنید.'), grid, file, prog, photoMsg),
        sec('مشخصات', field('نام لباس', name, { name: 'name' }), field('دسته', cat, { name: 'cat_id' }), h('div.p-two', null, field('قیمت به تومان', price, { name: 'price' }), field('قیمت قبل از تخفیف', old, { name: 'old_price', hint: 'اگر تخفیف ندارد خالی بگذارید.' }))),
        sec('رنگ‌ها', presets, chosen, err('colors'), btn('رنگ دیگر', function () { m.colors.push({ uid: ++uid, name: '', hex: '#e9a0b4', own: true }); touch(); drawColors(); drawCells(); var i = chosen.querySelectorAll('input[type=text]'); i[i.length - 1].focus(); }, 'btn soft', 'plus')),
        sec('سایزها', sizes, h('div.p-inline', null, otherSize, btn('افزودن سایز', addSize, 'btn soft'))),
        sec('موجودی', h('p.p-soft', null, 'از هر رنگ و سایز چند عدد دارید؟'), cells, err('variants')),
        sec('توضیح برای مشتری', field('توضیح', desc, { name: 'desc' }), field('جنس پارچه', fabric, { name: 'fabric' }), field('شست‌وشو و نگه‌داری', care, { name: 'care' }), field('راهنمای سایز این لباس', snote, { name: 'size_note' })),
        sec('نمایش', active, feat, !fresh && btn('حذف این لباس', function (e) { busy(e.currentTarget, null, function () { return removeProduct(p, function () { if (state.tab === 'products' && !state.arg) render(); }).then(function () { state.dirty = false; go('products'); }); }); }, 'btn soft')),
        h('div.p-savebar', null, msg, b, btn('انصراف', function () { go('products', null, true); }, 'btn soft')));

      var sendPhotos = function () {
        var wait = photos.filter(function (x) { return x.blob; }), i = 0, failed = null;
        var next = function () {
          if (i >= wait.length) return;
          var x = wait[i++];
          prog.hidden = false; prog.replaceChildren('فرستادن عکس ' + fa(i) + ' از ' + fa(wait.length), h('progress', { max: wait.length, value: i - 1, 'aria-label': 'پیشرفت فرستادن عکس' }));
          b.firstChild.textContent = 'عکس ' + fa(i) + ' از ' + fa(wait.length) + '…';
          x.state = 'up'; drawPhotos();
          return guard(function () { return API.upload('/api/admin/products/' + pid + '/photos', x.blob, x.name); }).then(function (r) { x.id = (r.photo || r).id; delete x.blob; delete x.state; }, function (e) { x.state = 'bad'; failed = e; }).then(function () { drawPhotos(); return next(); });
        };
        return Promise.resolve().then(next).then(function () { prog.hidden = true; return failed; });
      };
      submitter(form, msg, b, function () {
        var fe = {}, colors = m.colors.map(function (c) { return { name: c.name.trim(), hex: c.hex }; });
        if (name.value.trim().length < 2) fe.name = 'نام لباس را بنویسید.';
        if (!cat.value) fe.cat_id = 'دسته را انتخاب کنید.';
        if (!toInt(price.value)) fe.price = 'قیمت را به تومان بنویسید.';
        else if (toInt(old.value) && toInt(old.value) <= toInt(price.value)) fe.old_price = 'قیمت قبلی باید از قیمت فروش بیشتر باشد.';
        if (!colors.length) fe.colors = 'دست‌کم یک رنگ انتخاب کنید.';
        else if (colors.some(function (c) { return !c.name; })) fe.colors = 'برای هر رنگ یک نام بنویسید.';
        if (!m.sizes.length) fe.variants = 'دست‌کم یک سایز انتخاب کنید.';
        if (Object.keys(fe).length) throw fieldError(fe);
        var tone = colors.some(function (c) { return c.hex === base.tone; }) ? base.tone : colors[0].hex;
        var body = { name: name.value.trim(), cat_id: Number(cat.value), price: toInt(price.value), old_price: toInt(old.value), desc: desc.value.trim(), fabric: fabric.value.trim(), care: care.value.trim(), size_note: snote.value.trim(), tone: tone, colors: colors, variants: variantsOf(m), active: active.querySelector('input').checked, featured: feat.querySelector('input').checked };
        return (pid ? call('PUT', '/api/admin/products/' + pid, body) : call('POST', '/api/admin/products', body)).then(function (r) {
          pid = r.product.id;
          /* شناسهٔ سایزها برای ذخیرهٔ بعدی، اگر فرستادن عکس ناتمام بماند */
          r.product.variants.forEach(function (v) { var c = m.colors.find(function (x) { return x.name.trim() === v.color; }); if (c) { var k = c.uid + '|' + v.size; m.ids[k] = v.id; m.was[k] = m.stock[k] || 0; } });
          return removed.reduce(function (a, i) { return a.then(function () { return call('DELETE', '/api/admin/photos/' + i).catch(function (e) { if (e.status !== 404) throw e; }); }); }, Promise.resolve());
        }).then(function () { removed = []; return sendPhotos(); }).then(function (failed) {
          var ids = photos.filter(function (x) { return x.id; }).map(function (x) { return x.id; });
          return (ids.length > 1 ? call('PUT', '/api/admin/products/' + pid + '/photos', { order: ids }) : Promise.resolve()).then(function () {
            if (failed) throw { status: failed.status, code: failed.code, message: 'نوشته‌ها ذخیره شد ولی بعضی عکس‌ها فرستاده نشد. ' + failed.message + ' دوباره «ذخیره» را بزنید.' };
            state.dirty = false; go('products', null, true); toast(fresh ? 'لباس تازه اضافه شد.' : 'تغییرها ذخیره شد.');
          });
        });
      });
      drawPhotos(); drawColors(); drawSizes(); drawCells();
      root.classList.add('p-editing');
      return [head(fresh ? 'لباس تازه' : 'ویرایش لباس', { back: ['لباس‌ها', function () { go('products', null, true); }] }), form];
    });
  }

  /* ---------- دسته‌ها ---------- */
  VIEWS.cats = function () {
    return loadCats().then(function (cats) {
      var ul = h('ul.p-list'), name = input('name', '', { maxlength: '60' }), b = saveBtn('افزودن'), msg = h('p.p-msg', { role: 'alert', hidden: true });
      var draw = function (focus, dir) {
        ul.replaceChildren.apply(ul, cats.map(function (c, i) {
          var mv = function (to, d) { return function () { var was = cats.slice(); cats.splice(to, 0, cats.splice(i, 1)[0]); draw(c.id, d); call('PUT', '/api/admin/categories/order', { ids: cats.map(function (x) { return x.id; }) }).catch(function (e) { cats.splice.apply(cats, [0, cats.length].concat(was)); draw(); toast(e.message, { bad: true }); }); }; };
          return h('li.p-sort', { 'data-id': c.id }, h('button.p-grow.p-plain', { type: 'button', 'aria-label': 'ویرایش دستهٔ ' + c.name, onclick: function () { edit(c); } }, h('strong', null, c.name), h('span.p-soft', null, c.count ? fa(c.count) + ' لباس' : 'بدون لباس')), iconBtn('up', 'بالا بردن ' + c.name, mv(i - 1, 0), i === 0), iconBtn('down', 'پایین بردن ' + c.name, mv(i + 1, 1), i === cats.length - 1));
        }));
        none.hidden = !!cats.length;
        if (focus) { var x = ul.querySelector('[data-id="' + focus + '"]').querySelectorAll('.p-ib'); (x[dir].disabled ? x[1 - dir] : x[dir]).focus({ preventScroll: true }); }
      };
      var edit = function (c) {
        sheet('دستهٔ ' + c.name, function (close) {
          var n = input('name', c.name, { maxlength: '60' }), sb = saveBtn(), m = h('p.p-msg', { role: 'alert', hidden: true });
          var f = h('form.p-form', null, field('نام دسته', n, { name: 'name' }), m, h('div.p-actions', null, sb, btn('حذف دسته', function (e) {
            busy(e.currentTarget, null, function () {
              if (c.count) throw { status: 422, code: 'validation', message: 'در این دسته ' + fa(c.count) + ' لباس هست. اول دستهٔ آن لباس‌ها را عوض کنید، بعد این را حذف کنید.' };
              return call('DELETE', '/api/admin/categories/' + c.id).then(function () { cats.splice(cats.indexOf(c), 1); draw(); close(); toast('دستهٔ «' + c.name + '» حذف شد.'); });
            }, m);
          }, 'btn soft')));
          return submitter(f, m, sb, function () { return call('PUT', '/api/admin/categories/' + c.id, { name: n.value.trim() }).then(function () { c.name = n.value.trim(); draw(); close(); toast('نام دسته ذخیره شد.'); }); });
        });
      };
      var none = h('p.p-calm', null, 'هنوز دسته‌ای ندارید. اولی را بالا بنویسید.');
      var form = submitter(h('form.p-form.p-addcat', null, h('div.p-inline', null, field('دستهٔ تازه', name, { name: 'name' }), b), msg), msg, b, function () {
        if (!name.value.trim()) throw fieldError({ name: 'نام دسته را بنویسید.' });
        return call('POST', '/api/admin/categories', { name: name.value.trim() }).then(function (r) { cats.push(r.category || r); name.value = ''; draw(); toast('دسته اضافه شد.'); });
      });
      draw();
      return [head('دسته‌ها', { back: ['بیشتر', function () { go('more'); }] }), form, none, ul];
    });
  };

  /* ---------- تخفیف‌ها ---------- */
  VIEWS.coupons = function () {
    return call('GET', '/api/admin/coupons').then(function (r) {
      var list = r.coupons || r, now = Date.now() / 1000;
      var row = function (c) {
        var over = c.expires && c.expires < now, full = c.max_uses && c.uses >= c.max_uses;
        var bits = [c.min && 'خرید بالای ' + toman(c.min), c.max_uses ? fa(c.uses) + ' بار از ' + fa(c.max_uses) + ' بار' : fa(c.uses || 0) + ' بار استفاده شده', c.expires && (over ? 'مهلت تمام شده' : 'تا ' + dFull(c.expires))].filter(Boolean);
        return h('button.p-row', { type: 'button', onclick: function () { edit(c); } }, h('span.p-grow', null, h('strong', null, h('bdi.p-code', null, c.code), ' ', c.type === 'percent' ? fa(c.value) + '٪ تخفیف' : toman(c.value) + ' تخفیف'), h('span.p-soft', null, bits.join('، '))), h('span.p-chip', { 'data-s': c.active && !over && !full ? 'confirmed' : 'canceled' }, !c.active ? 'خاموش' : over ? 'تمام شده' : full ? 'پر شده' : 'روشن'));
      };
      var edit = function (c) {
        sheet(c ? 'کد تخفیف ' + c.code : 'کد تخفیف تازه', function (close) {
          var k = c || { code: '', type: 'percent', value: '', min: '', max_uses: '', expires: null, active: true };
          var code = input('code', k.code, { dir: 'ltr', autocapitalize: 'characters', spellcheck: 'false', maxlength: '30', oninput: function () { var s = code.selectionStart; code.value = latin(code.value).toUpperCase(); code.setSelectionRange(s, s); } });
          var type = select('type', [['percent', 'درصد'], ['fixed', 'مبلغ ثابت']], k.type), value = numInput('value', k.value), min = numInput('min', k.min || ''), uses = numInput('max_uses', k.max_uses || ''), on = toggle('active', 'کد کار کند', k.active);
          var opts = [['', 'بدون پایان'], ['7', 'تا یک هفتهٔ دیگر'], ['14', 'تا دو هفتهٔ دیگر'], ['30', 'تا یک ماه دیگر'], ['90', 'تا سه ماه دیگر']];
          if (k.expires) opts.unshift(['keep', 'تا ' + dFull(k.expires)]);
          var exp = select('expires', opts, k.expires ? 'keep' : ''), b = saveBtn(), msg = h('p.p-msg', { role: 'alert', hidden: true });
          var f = h('form.p-form', null, field('کد', code, { name: 'code', hint: 'با حروف انگلیسی و عدد، مثل SHIRIN10' }), h('div.p-two', null, field('نوع تخفیف', type, { name: 'type' }), field('اندازهٔ تخفیف', value, { name: 'value', hint: 'درصد یا تومان' })),
            field('کمترین خرید به تومان', min, { name: 'min', hint: 'خالی یعنی برای هر خریدی' }), h('div.p-two', null, field('چند بار قابل استفاده', uses, { name: 'max_uses', hint: 'خالی یعنی بدون محدودیت' }), field('مهلت', exp, { name: 'expires' })), on, msg,
            h('div.p-actions', null, b, c && btn('حذف کد', function (e) { var x = e.currentTarget; if (x.dataset.sure) busy(x, null, function () { return call('DELETE', '/api/admin/coupons/' + c.id).then(function () { close(); render(); toast('کد حذف شد.'); }); }, msg); else { x.dataset.sure = '1'; x.lastChild.textContent = 'مطمئنم، حذف کن'; } }, 'btn soft')));
          return submitter(f, msg, b, function () {
            var body = { code: latin(code.value).toUpperCase().trim(), type: type.value, value: toInt(value.value), min: toInt(min.value) || 0, max_uses: toInt(uses.value) || 0, expires: exp.value === 'keep' ? k.expires : exp.value ? Math.floor(Date.now() / 1000) + exp.value * 86400 : null, active: on.querySelector('input').checked }, fe = {};
            if (body.code.length < 3) fe.code = 'کد را بنویسید، دست‌کم ۳ نویسه.';
            if (!body.value) fe.value = 'اندازهٔ تخفیف را بنویسید.'; else if (body.type === 'percent' && body.value > 90) fe.value = 'درصد تخفیف بین ۱ تا ۹۰ باشد.';
            if (Object.keys(fe).length) throw fieldError(fe);
            return (c ? call('PUT', '/api/admin/coupons/' + c.id, body) : call('POST', '/api/admin/coupons', body)).then(function () { close(); render(); toast('کد تخفیف ذخیره شد.'); });
          });
        });
      };
      var addBtn = function () { return btn('کد تازه', function () { edit(null); }, 'btn', 'plus'); };
      return [head('تخفیف‌ها', { back: ['بیشتر', function () { go('more'); }], action: list.length ? addBtn() : null }), h('p', null, 'مشتری این کد را هنگام خرید می‌نویسد و مبلغ کم می‌شود.'), list.length ? h('div.p-list', null, list.map(row)) : empty('کد تخفیفی ندارید', 'برای جشن‌ها یا مشتری‌های همیشگی یک کد بسازید.', addBtn())];
    });
  };

  /* ---------- تنظیمات ---------- */
  var SETS = [['shop', 'اطلاعات مزون', 'نام، شماره، نشانی و ساعت کار'], ['ship', 'روش‌های ارسال', 'پست، تیپاکس، تحویل در مزون و هزینه‌ها'], ['pay', 'پرداخت', 'درگاه بانکی و کارت به کارت'], ['pages', 'مرجوعی و متن صفحه‌ها', 'دربارهٔ ما، بازگشت کالا، حریم خصوصی'], ['enamad', 'اینماد', 'نماد اعتماد الکترونیکی پایین سایت'], ['sms', 'پیامک', 'خبر دادن سفارش به مشتری'], ['pass', 'رمز پرتال', 'عوض کردن رمز ورود']];
  VIEWS.settings = function (which) {
    if (!which) return [head('تنظیمات', { back: ['بیشتر', function () { go('more'); }] }), h('div.p-list', null, SETS.map(function (s) { return h('button.p-row', { type: 'button', onclick: function () { go('settings', s[0]); } }, h('span.p-grow', null, h('strong', null, s[1]), h('span.p-soft', null, s[2])), icon('go')); }))];
    var meta = SETS.find(function (s) { return s[0] === which; }) || SETS[0], b = saveBtn(), msg = h('p.p-msg', { role: 'alert', hidden: true });
    var page = function (kids, collect, send) {
      var f = h('form.p-form.p-set', { oninput: function () { state.dirty = true; } }, kids, msg, h('div.p-actions', null, b));
      submitter(f, msg, b, function () {
        return send ? send(f) : call('PUT', '/api/admin/settings', collect()).then(function () { state.dirty = false; toast('تنظیمات ذخیره شد.'); });
      });
      return [head(meta[1], { back: ['تنظیمات', function () { go('settings', null, true); }] }), f];
    };
    if (which === 'pass') {
      var pw = function (n, a) { return input(n, '', { type: 'password', dir: 'ltr', autocomplete: a }); }, o = pw('old', 'current-password'), n = pw('new', 'new-password'), n2 = pw('new2', 'new-password');
      return page([field('رمز فعلی', o, { name: 'old' }), field('رمز تازه', n, { name: 'new', hint: 'دست‌کم ۸ نویسه. رمزی بگذارید که جای دیگری استفاده نکرده‌اید.' }), field('تکرار رمز تازه', n2, { name: 'new2' })], null, function () {
        var fe = {};
        if (!o.value) fe.old = 'رمز فعلی را بنویسید.';
        if (n.value.length < 8) fe.new = 'رمز تازه دست‌کم ۸ نویسه داشته باشد.'; else if (n.value !== n2.value) fe.new2 = 'تکرار رمز با رمز تازه یکی نیست.';
        if (Object.keys(fe).length) throw fieldError(fe);
        return call('POST', '/api/admin/password', { old: o.value, new: n.value }).then(function () { o.value = n.value = n2.value = ''; state.dirty = false; toast('رمز تازه ذخیره شد.'); });
      });
    }
    return call('GET', '/api/admin/settings').then(function (s) {
      s = s.settings || s;
      var shop = s.shop || {}, ltr = function (o) { return Object.assign({ dir: 'ltr', autocapitalize: 'off', spellcheck: 'false' }, o); };
      if (which === 'shop') {
        var F = { name: input('name', shop.name), tagline: input('tagline', shop.tagline), phone: input('phone', faDigits(shop.phone), ltr({ inputmode: 'tel' })), whatsapp: input('whatsapp', faDigits(shop.whatsapp), ltr({ inputmode: 'tel' })), instagram: input('instagram', shop.instagram, ltr()), address: area('address', shop.address, 2), hours: input('hours', shop.hours), map_url: input('map_url', shop.map_url, ltr({ inputmode: 'url' })) };
        var fl = function (k, l, hint) { return field(l, F[k], { name: 'shop.' + k, hint: hint }); };
        return page([fl('name', 'نام مزون'), fl('tagline', 'یک جملهٔ کوتاه'), h('div.p-two', null, fl('phone', 'تلفن'), fl('whatsapp', 'شمارهٔ واتساپ')), fl('instagram', 'اینستاگرام', 'فقط نام صفحه، بدون @'), fl('address', 'نشانی'), fl('hours', 'ساعت کار', 'مثلاً هر روز ۱۰ تا ۱۳ و ۱۷ تا ۲۱'), fl('map_url', 'لینک نقشه', 'در نشان، بلد یا گوگل‌مپ «هم‌رسانی» را بزنید و لینک را اینجا بگذارید.')], function () {
          var v = {}; Object.keys(F).forEach(function (k) { v[k] = F[k].value.trim(); });
          v.phone = latin(v.phone); v.whatsapp = latin(v.whatsapp);
          return { shop: Object.assign({}, shop, v) };
        });
      }
      if (which === 'ship') {
        var rows = (s.shipping || []).map(function (x) { return Object.assign({}, x); }), box = h('div.p-ships'), free = numInput('free', s.free_ship_over || ''), touch = function () { state.dirty = true; };
        var draw = function () {
          box.replaceChildren.apply(box, rows.map(function (x, i) {
            var price = numInput('price', x.price), pf = field('هزینه به تومان', price, { name: 'shipping.' + i + '.price', hint: 'صفر یعنی رایگان' });
            price.addEventListener('input', function () { x.price = toInt(price.value) || 0; });
            pf.hidden = !!x.pay_on_delivery;
            return h('fieldset.p-ship', null, h('legend', null, x.name || 'روش تازه'), field('نام', input('name', x.name, { oninput: function (e) { x.name = e.target.value; } }), { name: 'shipping.' + i + '.name' }), field('توضیح کوتاه', input('note', x.note, { oninput: function (e) { x.note = e.target.value; } })), pf,
              toggle('pod', 'هزینه را گیرنده موقع تحویل می‌دهد', x.pay_on_delivery, '', function (v) { x.pay_on_delivery = v; pf.hidden = v; }), toggle('need', 'نشانی مشتری لازم است', x.needs_address, '', function (v) { x.needs_address = v; }), rows.length > 1 && btn('برداشتن این روش', function () { rows.splice(i, 1); touch(); draw(); }, 'p-link'));
          }));
        };
        draw();
        return page([box, btn('روش ارسال تازه', function () { rows.push({ id: '', name: '', note: '', price: 0, pay_on_delivery: false, needs_address: true }); touch(); draw(); var l = box.lastChild.querySelector('input'); l.focus(); }, 'btn soft', 'plus'), h('div', { 'data-f': 'shipping' }, h('span.err')), field('ارسال رایگان برای خرید بالای', free, { name: 'free_ship_over', hint: 'به تومان. خالی یعنی ارسال رایگان ندارید.' })], function () {
          return { shipping: rows.map(function (x, i) { var c = Object.assign({}, x, { name: x.name.trim(), price: x.pay_on_delivery ? 0 : Number(x.price) || 0 }); if (!c.id) c.id = x.id = 'ship-' + Date.now().toString(36) + i; return c; }), free_ship_over: toInt(free.value) };
        });
      }
      if (which === 'pay') {
        var on = {}; if (Array.isArray(s.pay)) s.pay.forEach(function (x) { on[x.id || x] = true; }); else on = s.pay || {};
        var gw = s.gateway || {}, card = s.card || {}, drv = select('driver', [['zarinpal', 'زرین‌پال'], ['zibal', 'زیبال']], gw.driver || 'zarinpal'), mer = input('merchant', '', ltr({ placeholder: gw.merchant_set ? 'ذخیره شده است' : '' })), sand = toggle('sandbox', 'حالت آزمایشی', gw.sandbox, 'هیچ پول واقعی جابه‌جا نمی‌شود. قبل از شروع فروش خاموشش کنید.');
        var num = input('number', (card.number || '').replace(/(\d{4})(?=\d)/g, '$1 '), ltr({ inputmode: 'numeric' })), fmtCard = function () { num.value = faDigits(onlyNum(num.value).slice(0, 16)).replace(/(.{4})(?=.)/g, '$1 '); }, hold = input('holder', card.holder), bank = input('bank', card.bank);
        fmtCard(); num.addEventListener('input', fmtCard);
        var A = h('div.p-sub', null, h('div.p-tip', null, h('p', null, 'درگاه، واسطهٔ سایت شما و بانک است. مشتری در صفحهٔ بانک پرداخت می‌کند و پول به حساب شما می‌آید.'), h('p', null, 'در سایت زرین‌پال یا زیبال ثبت‌نام کنید، مدارک و آدرس سایت را بدهید. بعد از تأیید، یک «کد پذیرنده» (مرچنت) می‌گیرید. همان را اینجا بگذارید.'), h('p', null, 'تا وقتی کد ندارید، حالت آزمایشی را روشن بگذارید و خرید را امتحان کنید.')),
          field('درگاه', drv, { name: 'gateway.driver' }), field('کد پذیرنده', mer, { name: 'gateway.merchant', hint: gw.merchant_set ? 'کد قبلی ذخیره شده است. فقط اگر عوض شده، کد تازه را بنویسید.' : 'کد زرین‌پال ۳۶ نویسه است، مثل xxxxxxxx-xxxx-…' }), sand);
        var B = h('div.p-sub', null, h('p', null, 'مشتری به این کارت واریز می‌کند و شمارهٔ پیگیری را می‌نویسد. شما بعد از دیدن پول، سفارش را تأیید می‌کنید.'), field('شمارهٔ کارت', num, { name: 'card.number' }), h('div.p-two', null, field('نام صاحب کارت', hold, { name: 'card.holder' }), field('بانک', bank, { name: 'card.bank' })));
        var t1 = toggle('online', 'پرداخت آنلاین', on.online, '', function (v) { A.hidden = !v; }), t2 = toggle('card', 'کارت به کارت', on.card, '', function (v) { B.hidden = !v; }), t3 = toggle('cod', 'پرداخت هنگام تحویل', on.cod, 'مشتری پول را موقع گرفتن بسته می‌دهد.');
        A.hidden = !on.online; B.hidden = !on.card;
        var val = function (t) { return t.querySelector('input').checked; };
        return page([t1, A, t2, B, t3, h('div', { 'data-f': 'pay' }, h('span.err'))], function () {
          var fe = {}, d = onlyNum(num.value);
          if (!val(t1) && !val(t2) && !val(t3)) fe.pay = 'دست‌کم یک روش پرداخت را روشن بگذارید.';
          if (val(t2) && d.length !== 16) fe['card.number'] = 'شمارهٔ کارت ۱۶ رقم است.';
          if (val(t2) && !hold.value.trim()) fe['card.holder'] = 'نام صاحب کارت را بنویسید.';
          if (Object.keys(fe).length) throw fieldError(fe);
          var g = { driver: drv.value, sandbox: val(sand) }; if (mer.value.trim()) g.merchant = latin(mer.value).trim();
          return { pay: { online: val(t1), card: val(t2), cod: val(t3) }, gateway: g, card: { number: d, holder: hold.value.trim(), bank: bank.value.trim() } };
        });
      }
      if (which === 'pages') {
        var pg = s.pages || {}, days = numInput('return_days', s.return_days), T = { returns: area('returns', pg.returns, 7), about: area('about', pg.about, 5), sizeguide: area('sizeguide', pg.sizeguide, 5), privacy: area('privacy', pg.privacy, 6) };
        return page([field('مهلت بازگشت کالا، چند روز', days, { name: 'return_days' }), field('شرایط بازگشت و تعویض', T.returns, { name: 'pages.returns', hint: 'یک خط خالی بین جمله‌ها، بند تازه می‌سازد.' }), field('دربارهٔ ما', T.about, { name: 'pages.about' }), field('راهنمای سایز', T.sizeguide, { name: 'pages.sizeguide', hint: 'اگر خالی باشد، جدول سایز معمول نشان داده می‌شود.' }), field('حریم خصوصی', T.privacy, { name: 'pages.privacy' })], function () {
          var v = {}; Object.keys(T).forEach(function (k) { v[k] = T[k].value.trim(); });
          return { return_days: toInt(days.value) || 0, pages: Object.assign({}, pg, v) };
        });
      }
      if (which === 'enamad') {
        var eid = input('enamad_id', faDigits(shop.enamad_id), ltr({ inputmode: 'numeric' })), ec = input('enamad_code', shop.enamad_code, ltr());
        return page([h('div.p-tip', null, h('p', null, 'اینماد را از سایت enamad.ir می‌گیرید و درگاه بانکی معمولاً آن را می‌خواهد.'), h('p', null, 'بعد از تأیید، یک کد به شما می‌دهند که در آن id و code هست. همان دو را اینجا بنویسید تا نشان پایین سایت بیاید.')), field('شناسه (id)', eid, { name: 'shop.enamad_id' }), field('کد (code)', ec, { name: 'shop.enamad_code' })], function () {
          return { shop: Object.assign({}, shop, { enamad_id: onlyNum(eid.value), enamad_code: ec.value.trim() }) };
        });
      }
      var sms = s.sms || {}, key = input('key', '', ltr({ placeholder: sms.key_set ? 'ذخیره شده است' : '' })), snd = input('sender', faDigits(sms.sender), ltr({ inputmode: 'tel' })), en = toggle('enabled', 'پیامک فرستاده شود', sms.enabled, 'ثبت سفارش و کد رهگیری به مشتری پیامک می‌شود.');
      return page([h('div.p-tip', null, h('p', null, 'برای این کار باید در یک سامانهٔ پیامکی حساب داشته باشید. کلید (API key) و شمارهٔ فرستنده را از همان‌جا بردارید. هزینهٔ هر پیامک با همان سامانه است.')), en, field('کلید سامانه', key, { name: 'sms.key', hint: sms.key_set ? 'کلید قبلی ذخیره شده است. فقط اگر عوض شده، دوباره بنویسید.' : '' }), field('شمارهٔ فرستنده', snd, { name: 'sms.sender' })], function () {
        var v = { enabled: en.querySelector('input').checked, sender: latin(snd.value).trim() };
        if (key.value.trim()) v.key = key.value.trim(); else if (v.enabled && !sms.key_set) throw fieldError({ 'sms.key': 'کلید سامانهٔ پیامک را بنویسید.' });
        return { sms: v };
      });
    });
  };

  /* ---------- روشن و خاموش شدن ---------- */
  function warn(e) { if (state && state.dirty) { e.preventDefault(); e.returnValue = ''; } }
  function mount(el) {
    if (root) unmount();
    root = el || document.getElementById('portal');
    root.classList.add('portal'); root.dir = 'rtl'; root.lang = 'fa';
    root.replaceChildren(h('div.p-load', { role: 'status' }, h('span', null, 'در حال آماده کردن…')));
    window.addEventListener('beforeunload', warn);
    var me = root;
    return API.call('GET', '/api/admin/me').then(function () { if (root === me) start(); }, function (e) {
      if (root !== me) return;
      e = norm(e);
      if (e.status === 401) return showLogin();
      root.replaceChildren(h('div.p-login', null, h('div.p-empty', { role: 'alert' }, h('h1', null, 'پرتال باز نشد'), h('p', null, e.message), btn('دوباره امتحان کن', function () { mount(me); }))));
    });
  }
  function unmount() {
    if (!root) return;
    window.removeEventListener('beforeunload', warn);
    gen++; clearTimeout(toastTimer); asking = null;
    root.classList.remove('portal', 'p-editing'); root.replaceChildren();
    root = main = state = null;
  }
  function auto() { var el = document.querySelector('#portal[data-auto]'); if (el && !root) mount(el); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', auto); else auto();
})();
