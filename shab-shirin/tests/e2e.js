// خرید و پرتال در مرورگر واقعی روی سرور PHP موقت:  node tests/e2e.js [پوشهٔ عکس]
// پوشهٔ موقت در پوشهٔ موقت سیستم می‌ماند؛ این آزمون چیزی را پاک نمی‌کند.
const { chromium } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path'), { spawn } = require('child_process');
const R = path.join(__dirname, '..'), T = fs.mkdtempSync(path.join(os.tmpdir(), 'shab-'));
const port = 21000 + Math.floor(Math.random() * 9000), U = 'http://127.0.0.1:' + port, out = process.argv[2];
for (const d of ['app', 'bin', 'demo']) fs.cpSync(path.join(R, d), path.join(T, d), { recursive: true });
fs.mkdirSync(path.join(T, 'public', 'uploads'), { recursive: true });
fs.mkdirSync(path.join(T, 'data'));
fs.cpSync(path.join(R, 'public', 'assets'), path.join(T, 'public', 'assets'), { recursive: true });
fs.copyFileSync(path.join(R, 'public', 'index.php'), path.join(T, 'public', 'index.php'));
const srv = spawn('php', ['-S', '127.0.0.1:' + port, '-t', path.join(T, 'public'), path.join(T, 'public', 'index.php')], { env: { ...process.env, SHOP_TEST: '1' }, stdio: 'ignore' });

let bad = 0;
const ok = (c, m) => { console.log(c ? 'ok  ' : 'FAIL', m); if (!c) bad++; };

(async () => {
  let b;
  try {
    await new Promise(r => setTimeout(r, 700));
    await fetch(U + '/setup');
    b = await chromium.launch({ args: ['--use-gl=swiftshader', '--ignore-gpu-blocklist'] });
    const mk = async (width, height) => {
      const p = await (await b.newContext({ viewport: { width, height } })).newPage();
      p.setDefaultTimeout(9000);
      p.on('pageerror', e => ok(false, 'خطای صفحه: ' + e.message));
      p.on('console', m => { if (m.type() === 'error' && !/status of 4(01|04|09|22)/.test(m.text())) ok(false, 'کنسول: ' + m.text().slice(0, 200)); });
      return p;
    };
    const shot = async (p, n) => { if (out) { await p.waitForTimeout(500); await p.screenshot({ path: path.join(out, n + '.png') }); } };

    const a = await mk(1280, 850);
    await a.goto(U + '/setup');
    await shot(a, 'setup');
    await a.fill('[name=key]', fs.readFileSync(path.join(T, 'data', 'setup-key.txt'), 'utf8').trim());
    for (const i of await a.$$('form input:not([name=key])')) {
      const n = await i.getAttribute('name'), t = await i.getAttribute('type');
      if (t === 'password') await i.fill('Chalus-Test-1405'); else if (n === 'user') await i.fill('modir');
    }
    await a.click('form button');
    await a.waitForLoadState();
    ok(!(await a.$('[name=key]')), 'راه‌اندازی اول');
    await a.goto(U + '/admin');
    await a.waitForSelector('#portal input');
    const ins = await a.$$('#portal input');
    await ins[0].fill('modir');
    await ins[1].fill('Chalus-Test-1405');
    await ins[1].press('Enter');
    await a.waitForSelector('text=فروش امروز');
    ok(true, 'ورود مدیر');

    const s = await mk(390, 820);
    await s.goto(U + '/');
    await s.waitForSelector('.hero h1');
    ok((await s.$$('.card')).length >= 4, 'خانه از سرور');
    await shot(s, 'home');
    const shop = async (slug, method) => {
      await s.goto(U + '/p/' + slug);
      await s.waitForSelector('.sizes');
      if (!await s.$('.sizes [aria-pressed=true]')) await s.click('.sizes button:not([disabled])');
      await s.click('[data-add]');
      await s.click('#drawer a[href="/checkout"]');
      await s.waitForSelector('#tot .sum');
      const m = await s.$(`input[value=${method}]`);
      if (!m) return false;
      await m.check();
      await s.fill('#k-name', 'مشتری آزمایشی');
      await s.fill('#k-phone', '۰۹۱۲۰۰۰۰۰۰۷');
      await s.selectOption('#k-province', 'مازندران');
      await s.fill('#k-city', 'چالوس');
      await s.fill('#k-address', 'خیابان آزمایش، پلاک ۱');
      return true;
    };
    ok(await shop('linen-manto', 'online'), 'فرم خرید آنلاین');
    ok(!(await s.$('input[value=card]')), 'بدون شمارهٔ کارت، کارت به کارت نشان داده نمی‌شود');
    await shot(s, 'checkout');
    await s.click('#pay');
    await s.waitForURL(u => !/checkout/.test(u.pathname));
    if (!/\/order\//.test(s.url())) {
      await shot(s, 'fakebank');
      await s.click('a:has-text("موفق"), button:has-text("موفق")');
    }
    await s.waitForSelector('.ord h1');
    const head = await s.innerText('.ord h1');
    ok(/پرداخت انجام شد/.test(head), 'پرداخت و برگشت از بانک: ' + head);
    await shot(s, 'paid');
    const code = await s.innerText('.code');
    await s.reload();
    await s.waitForSelector('.ord');
    ok(true, 'باز کردن دوبارهٔ صفحهٔ سفارش');

    const put = await a.evaluate(async () => {
      const { csrf } = await (await fetch('/api/admin/me')).json();
      const body = { card: { number: '6037991234567890', holder: 'آزمایش', bank: 'آزمایش' } };
      return (await fetch('/api/admin/settings', { method: 'PUT', headers: { 'Content-Type': 'application/json', 'X-CSRF': csrf }, body: JSON.stringify(body) })).status;
    });
    ok(put === 200, 'ثبت شمارهٔ کارت');
    ok(await shop('satin-dress', 'card'), 'فرم خرید کارت به کارت');
    await s.click('#pay');
    await s.waitForSelector('#cf');
    await s.fill('[name=ref]', '778899');
    await s.fill('[name=last4]', '1234');
    await s.click('#cf .btn');
    await s.waitForSelector('h1:has-text("رسید")');
    ok(true, 'اعلام کارت به کارت');
    await s.goto(U + '/track');
    await s.fill('[name=code]', code);
    await s.fill('[name=phone]', '09120000007');
    await s.click('#tr .btn');
    await s.waitForSelector('.ord');
    ok(true, 'پیگیری سفارش');

    await a.reload();
    await a.click('text=سفارش‌ها >> nth=0');
    await a.click(`text=${code}`);
    await a.click('button:has-text("سفارش را تأیید کن")');
    await a.waitForTimeout(900);
    ok(!(await a.$('button:has-text("سفارش را تأیید کن")')), 'تأیید سفارش در پرتال');
    await shot(a, 'admin-order');

    const png = path.join(T, 'x.png');
    await a.screenshot({ path: png });
    await a.click('text=لباس‌ها >> nth=0');
    await a.click('button:has-text("لباس تازه")');
    await a.fill('[name=name]', 'دامن آزمایشی');
    await a.selectOption('[name=cat_id]', { index: 1 });
    await a.fill('[name=price]', '۹۵۰۰۰۰');
    await a.setInputFiles('#portal input[type=file]', png);
    await a.waitForTimeout(500);
    const pre = await a.$$('.p-presets');
    await (await pre[0].$('button')).click();
    await (await pre[1].$('button')).click();
    await (await a.waitForSelector('.p-cell input')).fill('۳');
    await shot(a, 'admin-editor');
    await a.click('button:has-text("ذخیره و افزودن")');
    await a.waitForSelector('text=لباس تازه اضافه شد');
    ok(true, 'لباس تازه با عکس');
    await s.goto(U + '/all');
    await s.waitForSelector('.card');
    const im = await s.$('.card:has-text("دامن آزمایشی") img');
    ok(!!im && await im.evaluate(i => i.decode().then(() => i.naturalWidth > 0)), 'عکس لباس تازه در فروشگاه');
    await shot(s, 'list');
    const csp = (await s.request.get(U + '/')).headers()['content-security-policy'] || '';
    ok(csp.includes("script-src 'self'"), 'CSP فعال');
    ok((await s.request.get(U + '/p/nist')).status() === 404, '۴۰۴ برای لباس ناموجود');
  } catch (e) {
    ok(false, e.message.split('\n').slice(0, 6).join(' | '));
  } finally {
    if (b) await b.close();
    srv.kill();
    console.log(bad ? bad + ' خطا' : 'همه درست');
    process.exit(bad ? 1 : 0);
  }
})();
