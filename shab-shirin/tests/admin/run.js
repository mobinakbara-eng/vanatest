/* node tests/admin/run.js [out-dir]   پرتال را با نسخهٔ نمایشی API در مرورگر واقعی امتحان می‌کند. */
const fs = require('fs'), http = require('http'), path = require('path'), { chromium } = require('playwright');
const root = path.join(__dirname, '../..'), out = process.argv[2] || require('os').tmpdir();
const seed = fs.readFileSync(path.join(root, 'demo/seed.json'), 'utf8').replace(/</g, '\\u003c');
const shopCss = fs.existsSync(path.join(root, 'public/assets/shop.css')) ? '<link rel="stylesheet" href="/public/assets/shop.css">' : '';
const page = `<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><link rel="stylesheet" href="/public/assets/base.css">${shopCss}<link rel="stylesheet" href="/public/assets/admin.css"><body><div id="portal" data-auto></div><script src="/seed.js"></script><script src="/demo/mock.js"></script><script src="/public/assets/admin.js"></script></body></html>`;
const CSP = "default-src 'self'; img-src 'self' data: blob:; script-src 'self'; style-src 'self'; font-src 'self'; object-src 'none'; base-uri 'none'";
const TYPES = { '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => {
  const u = q.url.split('?')[0];
  if (u === '/') { r.writeHead(200, { 'Content-Type': 'text/html', 'Content-Security-Policy': CSP }); return r.end(page); }
  if (u === '/seed.js') { r.writeHead(200, { 'Content-Type': 'text/javascript' }); return r.end('window.SEED=' + seed); }
  const f = path.join(root, path.normalize(u));
  if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
let bad = 0;
const ok = (c, name) => { if (!c) bad++; console.log((c ? 'ok   ' : 'FAIL ') + name); };
const EVIL = '<img src=x onerror="window.HACKED=1"> مانتو';

(async () => {
  await new Promise(a => server.listen(0, a));
  const url = `http://localhost:${server.address().port}/`, b = await chromium.launch();
  const open = async w => {
    const c = await b.newContext({ viewport: { width: w, height: w < 600 ? 844 : 860 }, reducedMotion: 'reduce' }), p = await c.newPage();
    p.setDefaultTimeout(6000); p.errs = [];
    p.on('console', m => m.type() === 'error' && p.errs.push(m.text())); p.on('pageerror', e => p.errs.push(String(e)));
    p.shot = (n, full) => p.screenshot({ path: path.join(out, `${w}-${n}.png`), fullPage: !!full });
    p.btn = (n, o) => p.getByRole('button', { name: n, exact: true, ...o });
    p.tab = n => p.locator('nav:visible').getByRole('button', { name: n, exact: true }).click();
    p.h1 = n => p.getByRole('heading', { level: 1, name: n }).waitFor();
    p.toast = t => p.locator('.p-toast', { hasText: t }).waitFor();
    p.api = (m, u, body) => p.evaluate(([m, u, x]) => API.call(m, u, x).catch(e => ({ err: e })), [m, u, body]);
    p.wide = async n => { const d = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(d <= 0, `${w}px: no horizontal overflow on ${n}`); };
    await p.goto(url);
    return p;
  };
  const login = async (p, pass = '۱۴۰۵') => { await p.getByLabel('نام کاربری').fill('admin'); await p.getByLabel('رمز', { exact: true }).fill(pass); await p.btn('ورود').click(); };
  const png = (p, c, w, h) => p.evaluate(([c, w, h]) => { const k = document.createElement('canvas'); k.width = w; k.height = h; const x = k.getContext('2d'); x.fillStyle = c; x.fillRect(0, 0, w, h); x.fillStyle = '#fff'; x.fillRect(w / 4, h / 4, w / 2, 60); return k.toDataURL('image/png').split(',')[1]; }, [c, w, h]).then(s => Buffer.from(s, 'base64'));

  for (const w of [390, 1280]) {
    const p = await open(w), T = `${w}px: `;
    await p.h1('پرتال شب شیرین'); await p.shot('login');
    await login(p, 'bad'); await p.getByText('نام کاربری یا رمز درست نیست.').waitFor();
    ok(await p.getByLabel('نام کاربری').inputValue() === 'admin', T + 'wrong password keeps typed text');
    await login(p); await p.h1('فروش امروز'); ok(true, T + 'login with Persian digits');
    await p.wide('today'); await p.shot('today', true);

    /* لباس تازه */
    await p.tab('لباس‌ها'); await p.h1('لباس‌ها'); await p.wide('products'); await p.shot('products');
    await p.btn('لباس تازه').click(); await p.h1('لباس تازه');
    await p.btn('ذخیره و افزودن').click(); await p.getByText('نام لباس را بنویسید.').waitFor(); ok(await p.getByText('قیمت را به تومان بنویسید.').isVisible(), T + 'field errors next to fields');
    await p.getByLabel('نام لباس').fill(EVIL); await p.getByLabel('دسته').selectOption({ label: 'مانتو' });
    await p.getByLabel('قیمت به تومان').pressSequentially('1850000'); ok(await p.getByLabel('قیمت به تومان').inputValue() === '۱٬۸۵۰٬۰۰۰', T + 'price grouped while typing');
    await p.locator('input[type=file]').setInputFiles([{ name: 'a.png', mimeType: 'image/png', buffer: await png(p, '#f2a7b5', 2400, 3000) }, { name: 'b.png', mimeType: 'image/png', buffer: await png(p, '#b9cf95', 900, 1200) }, { name: 'c.heic', mimeType: 'image/heic', buffer: Buffer.from('nope') }]);
    await p.getByText('این فایل‌ها به شکل عکس باز نشد: c.heic').waitFor(); ok(await p.locator('.p-photo').count() === 2, T + '2 photos ready, unreadable one named');
    await p.btn('صورتی').click(); await p.btn('پسته‌ای').click(); await p.btn('۴۴').click();
    ok(await p.locator('.err:not(:empty)').count() === 0, T + 'errors go away once fixed');
    await p.getByLabel('موجودی سایز ۳۸، صورتی').fill('۵'); await p.btn('یکی بیشتر، سایز ۴۰، پسته‌ای').click();
    await p.wide('editor'); await p.shot('editor', true);
    await p.btn('عقب‌تر بردن عکس ۱').click();
    await p.btn('ذخیره و افزودن').click(); await p.toast('لباس تازه اضافه شد.');
    let list = (await p.api('GET', '/api/admin/products')).products, np = list.find(x => x.name.includes('onerror'));
    ok(np && np.photos.length === 2 && np.variants.find(v => v.size === '۳۸' && v.color === 'صورتی').stock === 5 && np.variants.length === 6, T + 'product saved with 2 photos and stock');
    const dim = await p.evaluate(s => new Promise(r => { const i = new Image(); i.onload = () => r([i.naturalWidth, i.naturalHeight]); i.src = s; }), np.photos[0].url);
    ok(dim[0] === 900, T + 'photo order saved (second became cover)');
    ok(await p.locator('strong', { hasText: EVIL }).count() === 1 && !(await p.evaluate(() => window.HACKED)) && !await p.locator('.portal img[src="x"]').count(), T + 'HTML in a name shown as text');
    await p.shot('products-added');

    /* ویرایش، موجودی، پنهان، حذف */
    await p.btn('ویرایش ' + EVIL).click(); await p.h1('ویرایش لباس');
    await p.getByLabel('قیمت قبل از تخفیف').fill('100'); await p.btn('ذخیره').click(); await p.getByText('قیمت قبلی باید از قیمت فروش بیشتر باشد.').waitFor();
    await p.getByLabel('قیمت قبل از تخفیف').fill('2100000'); await p.getByLabel('نام لباس').fill('مانتو آزمایشی'); await p.btn('برداشتن عکس ۲').click();
    await p.btn('ذخیره').click(); await p.toast('تغییرها ذخیره شد.');
    np = (await p.api('GET', '/api/admin/products')).products.find(x => x.id === np.id); ok(np.old_price === 2100000 && np.photos.length === 1 && np.name === 'مانتو آزمایشی', T + 'product edited, photo removed');
    const row = p.locator(`.p-prod[data-id="${np.id}"]`);
    await row.getByRole('button', { name: 'موجودی', exact: true }).click(); await p.getByLabel('موجودی سایز ۴۲، صورتی').fill('7'); await p.shot('stock'); await p.btn('ذخیرهٔ موجودی').click(); await p.toast('موجودی ذخیره شد.');
    await row.getByText('موجودی ۱۳ عدد').waitFor(); ok(true, T + 'quick stock edit');
    await row.getByRole('button', { name: 'پنهان کن' }).click(); await row.getByText('پنهان از فروشگاه').waitFor();
    ok(!(await p.api('GET', '/api/boot')).products.some(x => x.id === np.id), T + 'hidden product not in shop'); await row.getByRole('button', { name: 'نمایش بده' }).click(); await p.toast('دیده می‌شود');
    await row.getByRole('button', { name: 'حذف' }).click(); await p.btn('برگردان').waitFor(); ok(await row.count() === 0, T + 'deleted'); await p.btn('برگردان').click(); await row.waitFor(); ok(true, T + 'undo restores it');
    const before = (await p.api('GET', '/api/admin/products')).products.map(x => x.id);
    await p.btn('چیدن ترتیب').click(); await p.h1('ترتیب لباس‌ها'); await p.locator('.p-sort').nth(1).getByRole('button', { name: /^بالا بردن/ }).click(); await p.shot('arrange'); await p.btn('ذخیرهٔ ترتیب').click(); await p.toast('ترتیب تازه ذخیره شد.');
    const after = (await p.api('GET', '/api/admin/products')).products.map(x => x.id); ok(after[0] === before[1] && after[1] === before[0], T + 'products reordered');

    /* دسته‌ها */
    const more = async n => { if (w < 900) { await p.tab('بیشتر'); await p.locator('.p-row', { hasText: n }).click(); } else await p.tab(n); await p.h1(n); };
    if (w < 900) { await p.tab('بیشتر'); await p.h1('بیشتر'); await p.shot('more'); }
    await more('دسته‌ها'); await p.getByLabel('دستهٔ تازه').fill('دامن'); await p.btn('افزودن').click(); await p.toast('دسته اضافه شد.');
    await p.btn('ویرایش دستهٔ مانتو').click(); await p.btn('حذف دسته').click(); await p.getByText('اول دستهٔ آن لباس‌ها را عوض کنید').waitFor(); await p.shot('cat-refused'); await p.btn('بستن').click();
    const ref = await p.api('DELETE', '/api/admin/categories/1'); ok(ref.err && ref.err.status === 422, T + 'category with products not deleted');
    await p.btn('ویرایش دستهٔ دامن').click(); await p.btn('حذف دسته').click(); await p.toast('حذف شد'); ok(!(await p.api('GET', '/api/admin/categories')).categories.some(c => c.name === 'دامن'), T + 'empty category deleted');
    await p.wide('categories'); await p.shot('cats');

    /* سفارش: تا ارسال با کد رهگیری */
    await p.tab('سفارش‌ها'); await p.h1('سفارش‌ها'); await p.wide('orders'); await p.shot('orders');
    await p.getByLabel('جست‌وجوی سفارش').fill('۰۹۱۲۰۰۰۰۰۰۱'); await p.waitForFunction(() => document.querySelectorAll('.p-order').length === 1);
    await p.locator('.p-order').click(); await p.h1('سارا نمونه'); await p.shot('order', true); await p.wide('order');
    ok(await p.locator('a[href="tel:09120000001"]').count() === 1, T + 'tap-to-call link');
    await p.btn('برگهٔ بسته‌بندی').click(); await p.locator('.p-slip').waitFor(); await p.shot('slip'); await p.btn('بستن').click();
    await p.getByLabel('فقط شما این را می‌بینید').fill('کادو شود'); await p.btn('ذخیرهٔ یادداشت').click(); await p.toast('یادداشت ذخیره شد.');
    await p.btn('سفارش را تأیید کن').click(); await p.btn('بسته‌بندی را شروع کن').click(); await p.btn('بسته را فرستادم').click();
    await p.btn('ثبت ارسال').click(); await p.getByText('کد رهگیری را بنویسید، یا').waitFor(); await p.shot('tracking'); await p.getByLabel('کد رهگیری').fill('۱۲۳۴۵۶۷۸۹۰'); await p.btn('ثبت ارسال').click(); await p.btn('به دست مشتری رسید').waitFor();
    let o = (await p.api('GET', '/api/admin/orders?q=09120000001')).orders[0]; ok(o.status === 'sent' && o.tracking === '1234567890' && o.admin_note === 'کادو شود', T + 'order confirmed, packed, sent with tracking');
    await p.btn('همهٔ سفارش‌ها').click(); await p.h1('سفارش‌ها');
    await p.getByLabel('جست‌وجوی سفارش').fill('مریم'); await p.locator('.p-order', { hasText: 'مریم' }).click(); await p.h1('مریم آزمایشی'); await p.shot('transfer');
    await p.btn('پول رسیده است').click(); await p.btn('سفارش را تأیید کن').waitFor(); ok(true, T + 'card transfer confirmed');
    const stock = async () => (await p.api('GET', '/api/admin/products')).products.reduce((a, x) => a + x.variants.reduce((c, v) => c + v.stock, 0), 0), s0 = await stock();
    await p.btn('لغو سفارش').click(); await p.shot('confirm'); await p.btn('بله، لغو کن').click(); await p.btn('پول را برگرداندم').click(); await p.getByText('پول برگشته').waitFor();
    ok(await stock() === s0 + 1, T + 'cancel puts stock back, refund recorded');

    /* تخفیف و تنظیمات */
    await more('تخفیف‌ها'); await p.btn('کد تازه').click(); await p.getByLabel('کد', { exact: true }).fill('eid۲۰'); await p.getByLabel('اندازهٔ تخفیف').fill('95'); await p.btn('ذخیره').click(); await p.getByText('درصد تخفیف بین ۱ تا ۹۰ باشد.').waitFor(); await p.shot('coupon');
    await p.getByLabel('اندازهٔ تخفیف').fill('20'); await p.btn('ذخیره').click(); await p.toast('کد تخفیف ذخیره شد.'); await p.getByText('EID20').waitFor(); ok(true, T + 'coupon created'); await p.wide('coupons'); await p.shot('coupons');
    await more('تنظیمات'); await p.shot('settings');
    const set = async n => { await p.locator('.p-row', { hasText: n }).first().click(); await p.h1(n); await p.wide('settings ' + n); };
    await set('اطلاعات مزون'); await p.getByLabel('ساعت کار').fill('هر روز ۱۰ تا ۱۳'); await p.getByLabel('شمارهٔ واتساپ').fill('123'); await p.btn('ذخیره').click(); await p.getByText('شمارهٔ واتساپ را مثل').waitFor(); ok(await p.getByLabel('ساعت کار').inputValue() === 'هر روز ۱۰ تا ۱۳', T + 'typed text kept on error');
    await p.getByLabel('شمارهٔ واتساپ').fill('۰۹۱۲۰۰۰۰۰۰۹'); await p.btn('ذخیره').click(); await p.toast('تنظیمات ذخیره شد.'); await p.btn('تنظیمات').first().click().catch(() => {}); await p.h1('تنظیمات');
    for (const n of ['روش‌های ارسال', 'پرداخت', 'مرجوعی و متن صفحه‌ها', 'اینماد', 'پیامک', 'رمز پرتال']) { await set(n); await p.shot('set-' + n.slice(0, 4).trim(), true); await p.locator('.p-back').click(); await p.h1('تنظیمات'); }
    ok((await p.api('GET', '/api/boot')).settings.shop.whatsapp === '09120000009', T + 'settings reach the shop');

    /* ماندن بعد از بارگذاری دوباره */
    await p.reload(); await p.h1('تنظیمات'); const again = (await p.api('GET', '/api/admin/products')).products;
    ok(again.some(x => x.name === 'مانتو آزمایشی' && x.photos.length === 1) && (await p.api('GET', '/api/admin/coupons')).coupons.some(c => c.code === 'EID20'), T + 'reload keeps data and login');

    /* نشست تمام‌شده وسط کار */
    await p.tab('لباس‌ها'); await p.btn('لباس تازه').click(); await p.h1('لباس تازه'); await p.getByLabel('نام لباس').fill('وسط کار'); await p.getByLabel('دسته').selectOption({ index: 1 }); await p.getByLabel('قیمت به تومان').fill('900000'); await p.btn('صورتی').click();
    await p.api('POST', '/api/admin/logout'); await p.btn('ذخیره و افزودن').click(); await p.getByText('هرچه نوشته‌اید سر جایش هست').waitFor(); await p.getByLabel('نام کاربری').fill('admin'); await p.getByLabel('رمز', { exact: true }).fill('1405'); await p.btn('ورود').click(); await p.toast('لباس تازه اضافه شد.');
    ok(true, T + 'expired login mid-edit: log in again and the save goes on');
    ok(!p.errs.length, T + 'no console errors ' + p.errs.join(' | '));
    await p.context().close();
  }

  /* ۳۶۰ پیکسل */
  const p = await open(360); await login(p); await p.h1('فروش امروز'); await p.wide('today');
  for (const t of ['سفارش‌ها', 'لباس‌ها', 'بیشتر']) { await p.tab(t); await p.h1(t); await p.wide(t); }
  await p.tab('لباس‌ها'); await p.h1('لباس‌ها'); await p.locator('.p-prod-main').first().click(); await p.h1('ویرایش لباس'); await p.wide('editor'); await p.shot('editor', true);
  await p.btn('انصراف').click(); await p.h1('لباس‌ها');
  const small = await p.evaluate(() => [...document.querySelectorAll('.portal button,.portal a')].filter(e => e.offsetParent).filter(e => { const r = e.getBoundingClientRect(); return r.height < 43.5; }).map(e => e.textContent)); ok(!small.length, '360px: targets at least 44px ' + small.slice(0, 3));
  ok(!p.errs.length, '360px: no console errors ' + p.errs.join(' | '));

  /* قواعد فروشگاه در mock */
  const S = await p.evaluate(async () => {
    const c = (m, u, b) => API.call(m, u, b), e = f => f.then(() => null, x => x), r = {}, boot = await c('GET', '/api/boot');
    const pr = boot.products.find(x => x.variants.some(v => v.stock === 3)), v = pr.variants.find(x => x.stock === 3), stock = async () => (await c('GET', '/api/boot')).products.find(x => x.id === pr.id).variants.find(x => x.id === v.id).stock;
    const base = { items: [{ variant_id: v.id, qty: 2 }], name: 'سارا نمونه', phone: '۰۹۱۲۳۴۵۶۷۸۹', province: 'تهران', city: 'تهران', address: 'خیابان نمونه پلاک ۱', postal: '', shipping_id: 'post', pay_method: 'online', idem: 'i1' };
    const a = await c('POST', '/api/orders', base), a2 = await c('POST', '/api/orders', base); r.idem = a.order.code === a2.order.code; r.reserve = await stock() === 1; r.total = a.order.total === pr.price * 2 + (pr.price * 2 >= 5e6 ? 0 : 90000);
    r.short = (await e(c('POST', '/api/orders', { ...base, idem: 'i2' }))).code === 'stock'; r.fields = !!(await e(c('POST', '/api/orders', { ...base, idem: 'i3', phone: '1' }))).fields.phone;
    const paid = await c('POST', '/api/demo/pay', { code: a.order.code, token: a.token, ok: true }); r.paid = paid.order.pay_status === 'paid'; r.noCancel = (await e(c('POST', `/api/orders/${a.order.code}/cancel`, { token: a.token }))).code === 'closed';
    const b = await c('POST', '/api/orders', { ...base, idem: 'i4', items: [{ variant_id: v.id, qty: 1 }], pay_method: 'card' }); r.card = !!b.order.card.number; const rc = await c('POST', `/api/orders/${b.order.code}/card`, { token: b.token, ref: '123456', last4: '۱۲۳۴' }); r.review = rc.order.pay_status === 'review';
    await c('POST', `/api/orders/${b.order.code}/cancel`, { token: b.token }); r.back = await stock() === 1; r.track = (await c('POST', '/api/orders/track', { code: a.order.code.toLowerCase(), phone: '09123456789' })).token === a.token; r.token = (await e(c('GET', `/api/orders/${a.order.code}?token=x`))).status === 404;
    await c('POST', '/api/demo/reset'); r.reset = await stock() === 3; return r;
  });
  Object.keys(S).forEach(k => ok(S[k], 'mock: ' + k));
  await b.close(); server.close(); console.log(bad ? bad + ' failed' : 'all passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
