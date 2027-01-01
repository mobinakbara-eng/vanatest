<?php
// آزمون‌های سرور. فقط از run.sh اجرا شود.
declare(strict_types=1);

[, $BASE, $TMP] = $argv;
define('ROOT', $TMP);
define('PUBLIC_DIR', "$TMP/public");
is_file("$TMP/config.php") && require "$TMP/config.php";
define('DATA', "$TMP/data");
require "$TMP/app/router.php"; // برای نگاه مستقیم به پایگاه داده

$fails = 0;
$count = 0;
$CSRF = '';
$JAR = "$TMP/jar";

function ok(bool $c, string $name, mixed $got = null): void
{
    global $fails, $count;
    $count++;
    if (!$c) {
        $fails++;
        echo "FAIL  $name" . ($got !== null ? '  got: ' . substr(json_encode($got, JSON_UNESCAPED_UNICODE | JSON_PARTIAL_OUTPUT_ON_ERROR), 0, 700) : '') . "\n";
    }
}

function section(string $s): void
{
    echo "- $s\n";
}

function handle(string $m, string $path, mixed $body = null, array $headers = [], bool $admin = false): CurlHandle
{
    global $BASE, $CSRF, $JAR;
    $c = curl_init($BASE . $path);
    $h = $headers;
    if (is_array($body) && !isset($body['file'])) {
        $h[] = 'Content-Type: application/json';
        $body = json_encode($body, JSON_UNESCAPED_UNICODE);
    }
    if ($admin) {
        curl_setopt($c, CURLOPT_COOKIEFILE, $JAR);
        curl_setopt($c, CURLOPT_COOKIEJAR, $JAR);
        $h[] = "X-CSRF: $CSRF";
    }
    curl_setopt_array($c, [CURLOPT_CUSTOMREQUEST => $m, CURLOPT_RETURNTRANSFER => true, CURLOPT_HEADER => true, CURLOPT_HTTPHEADER => $h, CURLOPT_TIMEOUT => 30,
        CURLOPT_PATH_AS_IS => true, CURLOPT_PROXY => '']);
    if ($body !== null) {
        curl_setopt($c, CURLOPT_POSTFIELDS, $body);
    }
    return $c;
}

function parse(CurlHandle $c, string $raw): array
{
    $n = curl_getinfo($c, CURLINFO_HEADER_SIZE);
    $text = substr($raw, $n);
    return ['s' => curl_getinfo($c, CURLINFO_RESPONSE_CODE), 'h' => substr($raw, 0, $n), 't' => $text, 'j' => json_decode($text, true),
        'loc' => preg_match('/^Location: (\S+)/mi', substr($raw, 0, $n), $m) ? $m[1] : null];
}

function req(string $m, string $path, mixed $body = null, array $headers = []): array
{
    $c = handle($m, $path, $body, $headers);
    return parse($c, (string) curl_exec($c));
}

function adm(string $m, string $path, mixed $body = null): array
{
    $c = handle($m, "/api/admin/$path", $body, [], true);
    $r = parse($c, (string) curl_exec($c));
    unset($c); // کوکی‌ها نوشته شوند
    return $r;
}

function parallel(array $handles): array
{
    $mh = curl_multi_init();
    array_map(fn($c) => curl_multi_add_handle($mh, $c), $handles);
    do {
        curl_multi_exec($mh, $on);
        curl_multi_select($mh, 0.05);
    } while ($on);
    return array_map(fn($c) => parse($c, (string) curl_multi_getcontent($c)), $handles);
}

function stock(int $id): int
{
    return (int) val('SELECT stock FROM variants WHERE id=?', [$id]);
}

function variant(int $stock): int
{
    static $skip = [];
    $id = (int) val('SELECT id FROM variants WHERE gone=0 AND product_id=(SELECT id FROM products WHERE slug=?) ' . ($skip ? 'AND id NOT IN (' . implode(',', $skip) . ')' : '') . ' ORDER BY id LIMIT 1', ['linen-manto']);
    $skip[] = $id;
    q('UPDATE variants SET stock=? WHERE id=?', [$stock, $id]);
    return $id;
}

function order(array $items, array $more = []): array
{
    return $more + ['items' => $items, 'name' => 'مشتري آزمایشی', 'phone' => '۰۹۱۲۳۴۵۶۷۸۹', 'province' => 'مازندران', 'city' => 'چالوس', 'address' => 'خیابان نمونه، پلاک ۱',
        'postal' => '۱۲۳۴۵۶۷۸۹۰', 'note' => '', 'shipping_id' => 'post', 'pay_method' => 'online', 'coupon' => '', 'idem' => bin2hex(random_bytes(16))];
}

function place(array $items, array $more = []): array
{
    q("DELETE FROM hits WHERE bucket LIKE 'order:%'");
    return req('POST', '/api/orders', order($items, $more));
}

/** صفحهٔ بانک ساختگی؛ خروجی: نشانی بازگشت به سایت */
function bank(string $url, bool $ok): string
{
    global $BASE;
    return req('GET', substr($url, strlen($BASE)) . '&ok=' . ($ok ? 1 : 0))['loc'];
}

$t0 = microtime(true);

section('setup');
$r = req('GET', '/api/boot');
ok($r['s'] === 403 && $r['j']['error']['code'] === 'closed', 'api closed before setup', $r);
ok(req('GET', '/')['loc'] === '/setup', 'redirect to setup');
$r = req('GET', '/setup');
ok($r['s'] === 200 && str_contains($r['t'], '<form'), 'setup form');
ok(!str_contains($r['t'], trim(file_get_contents(DATA . '/setup-key.txt'))), 'setup page does not show the key');
$form = ['key' => 'WRONG', 'user' => 'owner', 'pass' => 'رمز-خوب-۱۲۳', 'sample' => '1'];
ok(req('POST', '/setup', http_build_query($form))['s'] === 422 && !installed(), 'wrong key refused');
$form['key'] = trim(file_get_contents(DATA . '/setup-key.txt'));
ok(req('POST', '/setup', http_build_query(['pass' => 'short'] + $form))['s'] === 422 && !installed(), 'short password refused');
ok(req('POST', '/setup', http_build_query($form))['loc'] === '/admin', 'setup works');
ok(installed() && !is_file(DATA . '/setup-key.txt'), 'installed, key deleted');
ok(req('POST', '/setup', http_build_query(['user' => 'evil'] + $form))['s'] === 404 && (int) val('SELECT COUNT(*) FROM admins') === 1, 'setup locked afterwards');

section('boot and pages');
$r = req('GET', '/api/boot');
$boot = $r['j'];
ok($r['s'] === 200 && count($boot['products']) === 10 && count($boot['categories']) === 5, 'boot content');
ok($boot['settings']['card'] === null && !isset($boot['settings']['gateway'], $boot['settings']['sms']), 'boot has no private settings');
ok(array_column($boot['settings']['pay'], 'id') === ['online'], 'only usable payment methods', $boot['settings']['pay']);
ok(max(array_map(fn($p) => max(array_column($p['variants'], 'stock')), $boot['products'])) <= 5 && !isset($boot['products'][0]['active']), 'public product shape');
ok(preg_match('/ETag: (\S+)/i', $r['h'], $m) && req('GET', '/api/boot', null, ["If-None-Match: $m[1]"])['s'] === 304, 'etag 304');
$r = req('GET', '/');
ok($r['s'] === 200 && str_contains($r['t'], '<html lang="fa" dir="rtl">') && str_contains($r['t'], 'ClothingStore') && str_contains($r['t'], '/p/linen-manto'), 'home shell');
ok(preg_match('~id="boot">(.*?)</script>~s', $r['t'], $m) && json_decode($m[1], true) == $boot, 'inline boot equals /api/boot');
ok(str_contains($r['h'], "script-src 'self';") && str_contains($r['h'], 'nosniff') && !preg_match('/<script(?![^>]*(src=|json"))/', $r['t']) && !str_contains($r['t'], 'style='), 'CSP and no inline scripts');
$r = req('GET', '/p/linen-manto');
ok($r['s'] === 200 && str_contains($r['t'], '"price":24500000') && str_contains($r['t'], 'BreadcrumbList') && str_contains($r['t'], '۲٬۴۵۰٬۰۰۰ تومان') && str_contains($r['t'], 'rel="canonical"'), 'product shell');
foreach (['/p/nope' => 404, '/c/nope' => 404, '/nope' => 404, '/c/manto' => 200, '/all' => 200, '/cart' => 200, '/about' => 200, '/track' => 200, '/admin' => 200, '/setup' => 404, '/order/SHABCDE' => 200] as $p => $s) {
    $r = req('GET', $p);
    ok($r['s'] === $s, "status $p", $r['s']);
}
ok(str_contains(req('GET', '/order/SHABCDE')['h'], 'Referrer-Policy: strict-origin' . "\r\n"), 'order page referrer policy');
ok(str_contains(req('GET', '/sitemap.xml')['t'], '/p/linen-manto</loc>') && str_contains(req('GET', '/robots.txt')['t'], 'Disallow: /admin'), 'sitemap, robots');
ok(str_contains(req('GET', '/', null, ['Accept-Encoding: gzip'])['h'], 'Content-Encoding: gzip'), 'gzip');
ok(req('GET', '/assets/base.css')['s'] === 200, 'static asset');

section('path traversal and private files');
foreach (['/../data/shop.sqlite', '/..%2fdata%2fshop.sqlite', '/data/shop.sqlite', '/data/error.log', '/uploads/../../data/shop.sqlite', '/assets/..%2f..%2fapp/db.php', '/app/db.php', '/config.php', '/.htaccess', '/index.php%00.css'] as $p) {
    $r = req('GET', $p);
    ok(!str_contains($r['t'], 'SQLite format') && !str_contains($r['t'], '<?php') && in_array($r['s'], [400, 403, 404], true), "blocked $p", [$r['s'], substr($r['t'], 0, 80)]);
}

section('quote');
$v = variant(3);
$r = req('POST', '/api/cart/quote', ['items' => [['variant_id' => $v, 'qty' => 2, 'price' => 1]], 'shipping_id' => 'post'])['j'];
ok($r['subtotal'] === 4900000 && $r['ship_cost'] === 90000 && $r['total'] === 4990000 && $r['items'][0]['ok'], 'quote total', $r);
$r = req('POST', '/api/cart/quote', ['items' => [['variant_id' => $v, 'qty' => 3]], 'shipping_id' => 'post'])['j'];
ok($r['ship_cost'] === 0, 'free shipping over limit', $r);
$r = req('POST', '/api/cart/quote', ['items' => [['variant_id' => $v, 'qty' => 9], ['variant_id' => 99999, 'qty' => 1]]])['j'];
ok(!$r['items'][0]['ok'] && $r['items'][0]['available'] === 3 && !$r['items'][1]['ok'], 'quote shortage', $r);
$r = req('POST', '/api/cart/quote', ['items' => [['variant_id' => $v, 'qty' => 1]], 'coupon' => 'shirin۱۰'])['j'];
ok($r['coupon']['ok'] && $r['discount'] === 245000, 'coupon in quote', $r);
ok(req('POST', '/api/cart/quote', '{bad')['s'] === 422, 'bad json');

section('order validation');
$r = place([['variant_id' => $v, 'qty' => 1]], ['name' => '', 'phone' => '123', 'address' => '', 'postal' => '12', 'shipping_id' => 'post']);
ok($r['s'] === 422 && !array_diff(['name', 'phone', 'address', 'postal'], array_keys($r['j']['error']['fields'])), 'fields', $r['j']);
ok(place([])['s'] === 422 && place([['variant_id' => $v, 'qty' => 1]], ['pay_method' => 'cod'])['s'] === 422 && place([['variant_id' => $v, 'qty' => 1]], ['idem' => 'x'])['s'] === 422, 'empty cart, closed method, weak idem');
ok(stock($v) === 3, 'refused orders do not touch stock');

section('happy path with fake gateway');
$r = place([['variant_id' => $v, 'qty' => 2, 'price' => 1]], ['total' => 1, 'subtotal' => 1, 'ship_cost' => 0]);
$o = $r['j']['order'];
$tok = $r['j']['token'];
ok($r['s'] === 200 && $o['total'] === 4990000 && $o['can_pay'] && $o['expires'] > time() + 1700 && stock($v) === 1, 'tampered price ignored, stock reserved', $r['j']);
ok(preg_match('/^SH[A-HJ-NP-Z2-9]{5}$/', $o['code']) && preg_match('/^[0-9a-f]{32}$/', $tok) && $o['phone_masked'] === '0912***6789' && $o['name'] === 'مشتری آزمایشی', 'code, token, mask, normalised name', $o);
ok(!isset($o['phone'], $o['admin_note'], $o['attention']), 'customer order has no private fields');
$P = "/api/orders/{$o['code']}";
ok(req('GET', "$P?token=" . str_repeat('0', 32))['s'] === 404 && req('GET', $P)['s'] === 404, 'wrong token');
$auth = substr(strrchr($r['j']['pay_url'], '='), 1);
$back = req('GET', "/pay/callback?Authority=$auth&Status=OK")['loc'];
ok(str_ends_with($back, 'paid=0') && req('GET', "$P?token=$tok")['j']['order']['pay_status'] === 'unpaid', 'forged callback does not pay', $back);
$r = req('POST', "$P/pay", ['token' => $tok]);
ok($r['s'] === 200, 'retry payment', $r['j']);
$back = bank($r['j']['pay_url'], false);
ok(str_contains(req('GET', $back)['loc'], 'paid=0'), 'canceled at bank');
$r = req('POST', "$P/pay", ['token' => $tok]);
$back = bank($r['j']['pay_url'], true);
$rs = parallel([handle('GET', $back), handle('GET', $back), handle('GET', $back)]);
ok(count(array_filter($rs, fn($x) => str_contains((string) $x['loc'], "/order/{$o['code']}?token=$tok&paid=1"))) === 3, 'callback idempotent, parallel', $rs);
$r = req('GET', "$P?token=$tok")['j']['order'];
ok($r['pay_status'] === 'paid' && $r['status'] === 'new' && $r['ref_id'] !== '' && $r['expires'] === null && !$r['can_pay'] && stock($v) === 1, 'paid once', $r);
ok((int) val("SELECT COUNT(*) FROM payments WHERE status='paid'") === 1 && (int) val("SELECT COUNT(*) FROM orders WHERE attention IS NOT NULL") === 0, 'one paid payment row');
ok(req('POST', "$P/pay", ['token' => $tok])['s'] === 403 && req('POST', "$P/cancel", ['token' => $tok])['s'] === 403, 'paid order cannot be paid or cancelled again');
ok(req('GET', '/pay/callback?Authority=nope&Status=OK')['s'] === 404, 'unknown authority');

section('stock and concurrency');
$r = place([['variant_id' => $v, 'qty' => 2]]);
ok($r['s'] === 409 && $r['j']['error']['code'] === 'stock' && isset($r['j']['error']['fields'][(string) $v]) && stock($v) === 1, 'insufficient stock', $r['j']);
$v2 = variant(5);
$r = place([['variant_id' => $v2, 'qty' => 1], ['variant_id' => $v, 'qty' => 2]]);
ok($r['s'] === 409 && stock($v2) === 5, 'nothing reserved when one line is short');
q("DELETE FROM hits");
$last = variant(1);
$rs = parallel(array_map(fn() => handle('POST', '/api/orders', order([['variant_id' => $last, 'qty' => 1]])), range(1, 16)));
$codes = array_count_values(array_column($rs, 's'));
ok(($codes[200] ?? 0) === 1 && ($codes[409] ?? 0) === 15 && stock($last) === 0, 'exactly one of 16 parallel orders gets the last item', $codes);
$b = order([['variant_id' => $v2, 'qty' => 1]]);
$rs = parallel(array_map(fn() => handle('POST', '/api/orders', $b), range(1, 8)));
ok(count(array_unique(array_map(fn($x) => $x['j']['order']['code'] ?? $x['s'], $rs))) === 1 && stock($v2) === 4, 'same idem in parallel makes one order', array_column($rs, 's'));
ok(req('POST', '/api/orders', $b)['j']['order']['code'] === $rs[0]['j']['order']['code'] && stock($v2) === 4, 'same idem later');

section('expiry, cancel, late payment');
$r = place([['variant_id' => $v2, 'qty' => 2]])['j'];
ok(stock($v2) === 2, 'reserved');
q('UPDATE orders SET expires=? WHERE code=?', [time() - 1, $r['order']['code']]);
parallel(array_map(fn() => handle('GET', '/api/boot'), range(1, 10)));
ok(stock($v2) === 4 && val('SELECT status FROM orders WHERE code=?', [$r['order']['code']]) === 'canceled', 'expiry releases stock once', stock($v2));
$back = bank($r['pay_url'], true);
ok(str_contains(req('GET', $back)['loc'], 'paid=1') && stock($v2) === 2, 'late payment takes the stock again');
$x = one('SELECT * FROM orders WHERE code=?', [$r['order']['code']]);
ok($x['status'] === 'new' && $x['pay_status'] === 'paid' && $x['attention'] === null, 'late payment revives order', $x);
$r = place([['variant_id' => $v2, 'qty' => 2]])['j'];
q('UPDATE orders SET expires=1 WHERE code=?', [$r['order']['code']]);
req('GET', '/api/boot');
q('UPDATE variants SET stock=1 WHERE id=?', [$v2]);
req('GET', bank($r['pay_url'], true));
$x = one('SELECT * FROM orders WHERE code=?', [$r['order']['code']]);
ok($x['pay_status'] === 'paid' && $x['status'] === 'canceled' && $x['attention'] !== null && stock($v2) === 1, 'late payment without stock needs attention', $x);

$r = place([['variant_id' => $v2, 'qty' => 1]])['j'];
$rs = parallel(array_map(fn() => handle('POST', "/api/orders/{$r['order']['code']}/cancel", ['token' => $r['token']]), range(1, 6)));
ok(stock($v2) === 1 && array_count_values(array_column($rs, 's'))[200] === 1, 'cancel restocks once', array_column($rs, 's'));

section('gateway unreachable');
$r = place([['variant_id' => $v2, 'qty' => 1]])['j'];
$back = bank($r['pay_url'], true);
touch(DATA . '/fake/down');
$loc = req('GET', $back)['loc'];
$x = one('SELECT o.*, p.status AS ps, p.id AS pid FROM orders o JOIN payments p ON p.order_id=o.id WHERE code=?', [$r['order']['code']]);
ok(str_contains($loc, 'paid=0&pending=1') && $x['ps'] === 'unknown' && $x['expires'] > time() + 80000, 'kept as unknown, not failed', [$loc, $x]);
$r2 = place([['variant_id' => $v, 'qty' => 1]]);
ok($r2['s'] === 200 && $r2['j']['pay_url'] === null, 'order is kept when the gateway does not answer', $r2['j']);
ok(req('POST', "/api/orders/{$r2['j']['order']['code']}/pay", ['token' => $r2['j']['token']])['s'] === 502, 'retry says gateway');
unlink(DATA . '/fake/down');
q('UPDATE payments SET next_try=0 WHERE id=?', [$x['pid']]);
ok(req('GET', "/api/orders/{$r['order']['code']}?token={$r['token']}")['j']['order']['pay_status'] === 'paid', 're-verified later');

section('coupons');
$v3 = variant(50);
q("UPDATE coupons SET max_uses=2, uses=0 WHERE code='SHIRIN10'");
q('DELETE FROM hits');
$rs = parallel(array_map(fn() => handle('POST', '/api/orders', order([['variant_id' => $v3, 'qty' => 1]], ['coupon' => 'SHIRIN10'])), range(1, 8)));
$good = array_values(array_filter($rs, fn($x) => $x['s'] === 200));
$uses = fn() => (int) val("SELECT uses FROM coupons WHERE code='SHIRIN10'");
ok(count($good) === 2 && $uses() === 2 && stock($v3) === 48, 'coupon limit holds in parallel', [array_column($rs, 's'), $uses(), stock($v3)]);
ok($good[0]['j']['order']['discount'] === 245000, 'discount applied');
req('POST', "/api/orders/{$good[0]['j']['order']['code']}/cancel", ['token' => $good[0]['j']['token']]);
ok($uses() === 1, 'coupon use given back on cancel');
q('UPDATE orders SET expires=1 WHERE code=?', [$good[1]['j']['order']['code']]);
req('GET', '/api/boot');
ok($uses() === 0 && stock($v3) === 50, 'coupon use given back on expiry');
ok(place([['variant_id' => $v3, 'qty' => 1]], ['coupon' => 'NOPE'])['j']['error']['fields']['coupon'] !== '', 'bad coupon refused');

section('tracking');
$code = $o['code'];
$r = req('POST', '/api/orders/track', ['code' => strtolower($code), 'phone' => '+98 912 345 6789']);
ok($r['s'] === 200 && $r['j']['token'] === $tok, 'track', $r['j']);
$s = [];
for ($i = 0; $i < 13; $i++) {
    $s[] = req('POST', '/api/orders/track', ['code' => 'SH22222', 'phone' => '09123456789'])['s'];
}
ok($s[0] === 404 && end($s) === 429, 'track rate limit', $s);

section('admin login');
ok(adm('GET', 'me')['s'] === 401 && adm('GET', 'settings')['s'] === 401 && req('GET', '/api/admin/nothing')['s'] === 401, 'closed without login');
ok(req('PUT', '/api/admin/settings', ['return_days' => 1])['s'] === 401, 'write closed without login');
$r = adm('POST', 'login', ['user' => 'Owner', 'pass' => 'رمز-خوب-123']);
ok($r['s'] === 200 && strlen($r['j']['csrf']) >= 32 && preg_match('/Set-Cookie: shab_admin=.*HttpOnly.*SameSite=Lax/i', $r['h']), 'login, cookie flags', $r);
ok(adm('PUT', 'settings', ['return_days' => 9])['s'] === 403, 'csrf needed');
$CSRF = $r['j']['csrf'];
ok(adm('GET', 'me')['j'] === ['csrf' => $CSRF, 'user' => 'owner'], 'me');
$c = handle('PUT', '/api/admin/settings', ['return_days' => 9], ['Origin: https://evil.example'], true);
ok(parse($c, curl_exec($c))['s'] === 403, 'foreign origin refused');
$old = file_get_contents($JAR);
ok(adm('POST', 'password', ['old' => 'x', 'new' => 'newpass-123'])['s'] === 422, 'password needs the old one');
$stale = handle('GET', '/api/admin/me', null, ['Cookie: shab_admin=' . (preg_match('/shab_admin\s+(\S+)/', $old, $m) ? $m[1] : '')]);
$r = adm('POST', 'password', ['old' => 'رمز-خوب-۱۲۳', 'new' => 'newpass-123']);
$CSRF = $r['j']['csrf'] ?? '';
ok($r['s'] === 200 && adm('GET', 'me')['s'] === 200 && parse($stale, curl_exec($stale))['s'] === 401, 'password change closes old sessions');
$s = [];
for ($i = 0; $i < 8; $i++) {
    $s[] = req('POST', '/api/admin/login', ['user' => 'owner', 'pass' => "wrong$i"])['s'];
}
ok($s[0] === 401 && end($s) === 429 && req('POST', '/api/admin/login', ['user' => 'owner', 'pass' => 'newpass-123'])['s'] === 429, 'lockout', $s);

section('products and photos');
$cat = $boot['categories'][0]['id'];
$p = ['name' => 'مانتو آزمایشي', 'cat_id' => $cat, 'price' => '۱٬۲۰۰٬۰۰۰', 'old_price' => null, 'desc' => '<b>x</b></script>', 'fabric' => '', 'care' => '', 'size_note' => '',
    'colors' => [['name' => 'سبز', 'hex' => '#33AA77']], 'variants' => [['color' => 'سبز', 'size' => '۳۸', 'stock' => 7], ['color' => 'سبز', 'size' => '۴۰', 'stock' => '۲']]];
$r = adm('POST', 'products', $p);
$np = $r['j']['product'];
ok($r['s'] === 200 && $np['price'] === 1200000 && $np['active'] && $np['variants'][0]['stock'] === 7 && slug_ok($np['slug']) && $np['tone'] === '#33aa77', 'create', $r['j']);
ok(str_contains(req('GET', "/p/{$np['slug']}")['t'], '&lt;b&gt;x&lt;/b&gt;&lt;/script&gt;'), 'description escaped');
$r = adm('POST', 'products', ['name' => '', 'price' => 'abc'] + $p);
ok($r['s'] === 422 && isset($r['j']['error']['fields']['name'], $r['j']['error']['fields']['price']), 'validation');
$r = adm('PUT', "products/{$np['id']}", ['price' => 1500000, 'variants' => [['id' => $np['variants'][0]['id'], 'color' => 'سبز', 'size' => '۳۸', 'stock' => 9, 'stock_was' => 6]]])['j']['product'];
ok($r['price'] === 1500000 && count($r['variants']) === 1 && $r['variants'][0]['stock'] === 10 && $r['name'] === 'مانتو آزمایشی', 'partial update, stock difference', $r);
$U = "$TMP/public/uploads";
$file = function (string $name, string $bytes) use ($TMP): CURLFile {
    file_put_contents("$TMP/$name", $bytes);
    return new CURLFile("$TMP/$name", 'image/jpeg', $name);
};
$im = imagecreatetruecolor(1600, 800);
imagefilledrectangle($im, 0, 0, 799, 799, imagecolorallocate($im, 255, 0, 0));
ob_start();
imagejpeg($im, null, 90);
$jpg = ob_get_clean();
// EXIF با Orientation=6 و یک متن محرمانه
$tiff = "II*\0\x08\0\0\0" . "\x02\0" . "\x0E\x01\x02\0\x0A\0\0\0\x26\0\0\0" . "\x12\x01\x03\0\x01\0\0\0\x06\0\0\0" . "\0\0\0\0" . "SECRETGPS\0";
$exif = "Exif\0\0" . $tiff;
$jpg = substr($jpg, 0, 2) . "\xFF\xE1" . pack('n', strlen($exif) + 2) . $exif . substr($jpg, 2);
$r = adm('POST', "products/{$np['id']}/photos", ['file' => $file('a.jpg', $jpg)]);
$ph = $r['j']['photo'] ?? [];
$big = "$TMP/public" . ($ph['url'] ?? '');
ok($r['s'] === 200 && is_file($big), 'photo upload', $r);
$size = getimagesize($big);
ok($size[0] === 600 && $size[1] === 1200 && $size['mime'] === 'image/webp' && !str_contains(file_get_contents($big), 'SECRETGPS'), 'rotated, resized, metadata gone', $size);
$g = imagecreatefromwebp($big);
ok((imagecolorat($g, 300, 100) >> 16 & 255) > 200 && (imagecolorat($g, 300, 1100) >> 16 & 255) < 60, 'rotation direction');
ok(getimagesize("$TMP/public{$ph['thumb']}")[1] === 480 && req('GET', $ph['url'])['s'] === 200, 'thumb, served');
ob_start();
imagegif($im);
$gif = ob_get_clean();
foreach (['x.svg' => '<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', 'x.php.jpg' => '<?php echo 1;', 'x.gif' => $gif, 'cut.jpg' => substr($jpg, 0, 30)] as $n => $bytes) {
    $r = adm('POST', "products/{$np['id']}/photos", ['file' => $file($n, $bytes)]);
    ok($r['s'] === 422, "refused $n", $r['j']);
}
$r = adm('POST', "products/{$np['id']}/photos", ['file' => $file('big.jpg', $jpg . str_repeat('x', 12 * 1024 * 1024))]);
ok($r['s'] === 422, 'too big refused', $r['j']);
// سرآیند PNG با ابعاد ۳۰۰۰۰×۳۰۰۰۰
$ihdr = 'IHDR' . pack('NN', 30000, 30000) . "\x08\x02\0\0\0";
$r = adm('POST', "products/{$np['id']}/photos", ['file' => $file('bomb.png', "\x89PNG\r\n\x1a\n" . pack('N', 13) . $ihdr . pack('N', crc32($ihdr)))]);
ok($r['s'] === 422, 'pixel bomb refused', $r['j']);
$ph2 = adm('POST', "products/{$np['id']}/photos", ['file' => $file('b.jpg', $jpg)])['j']['photo'];
ok(array_column(adm('PUT', "products/{$np['id']}/photos", ['order' => [$ph2['id'], $ph['id']]])['j']['product']['photos'], 'id') === [$ph2['id'], $ph['id']], 'photo order');
ok(adm('DELETE', "photos/{$ph['id']}")['s'] === 200 && clearstatcache() === null && !is_file($big) && count(glob("$U/*.webp")) === 2, 'photo delete removes files');
ok(adm('DELETE', "products/{$np['id']}")['s'] === 200 && req('GET', "/p/{$np['slug']}")['s'] === 404, 'soft delete');
ok(adm('POST', "products/{$np['id']}/restore")['s'] === 200 && req('GET', "/p/{$np['slug']}")['s'] === 200, 'restore');
ok(adm('PUT', 'products/order', ['ids' => [$np['id']]])['s'] === 200 && req('GET', '/api/boot')['j']['products'][0]['id'] === $np['id'], 'product order');
$r = adm('POST', 'categories', ['name' => 'دستهٔ تازه']);
ok($r['s'] === 200 && adm('DELETE', "categories/{$r['j']['category']['id']}")['s'] === 200 && adm('DELETE', "categories/$cat")['s'] === 422, 'categories');

section('admin orders');
$r = adm('GET', "orders?q=$code")['j'];
ok(count($r['orders']) === 1 && $r['orders'][0]['phone'] === '09123456789' && $r['counts']['new'] > 0, 'search', $r);
$id = $r['orders'][0]['id'];
ok(adm('PUT', "orders/$id", ['status' => 'delivered'])['s'] === 422, 'impossible step refused');
ok(adm('PUT', "orders/$id", ['status' => 'confirmed'])['j']['order']['status'] === 'confirmed', 'confirm');
$r = adm('PUT', 'settings', ['sms' => ['enabled' => true, 'key' => 'SMS-SECRET-KEY', 'sender' => '1000'], 'gateway' => ['driver' => 'zarinpal', 'merchant' => '11111111-2222-3333-4444-555555555555'],
    'card' => ['number' => '۶۰۳۷-۹۹۰۰-۰۰۰۰-۰۰۰۰', 'holder' => 'نمونه', 'bank' => 'ملی'], 'pay' => ['card' => true, 'cod' => true]]);
ok($r['s'] === 200 && $r['j']['gateway']['merchant_set'] && $r['j']['sms']['key_set'] && $r['j']['card']['number'] === '6037990000000000', 'settings saved', $r);
foreach ([$r, adm('GET', 'settings'), req('GET', '/api/boot'), req('GET', '/')] as $i => $x) {
    ok(!str_contains($x['t'], 'SMS-SECRET') && !str_contains($x['t'], '11111111-2222') && ($i < 2 || !str_contains($x['t'], '6037990000000000')), "no secrets in response $i");
}
$r = adm('PUT', "orders/$id", ['status' => 'sent', 'tracking' => '۱۲۳۴']);
ok($r['s'] === 200 && $r['j']['order']['tracking'] === '1234' && str_contains((string) @file_get_contents(DATA . '/sms-test.log'), "09123456789"), 'sent, sms failure does not break it', $r);
$before = stock($v);
adm('PUT', "orders/$id", ['status' => 'returned']);
adm('PUT', "orders/$id", ['status' => 'returned']);
ok(stock($v) === $before + 2, 'return restocks once', [$before, stock($v)]);
q('UPDATE variants SET stock=5 WHERE id=?', [$v]);
$r = place([['variant_id' => $v, 'qty' => 1]], ['pay_method' => 'card', 'shipping_id' => 'pickup', 'address' => '', 'city' => '', 'province' => '', 'postal' => ''])['j'];
ok($r['order']['card']['number'] === '6037990000000000' && $r['pay_url'] === null && $r['order']['expires'] > time() + 86000 && $r['order']['ship_cost'] === 0, 'card order, pickup without address', $r);
$x = req('POST', "/api/orders/{$r['order']['code']}/card", ['token' => $r['token'], 'ref' => '۱۲۳۴۵۶', 'last4' => '۴۴۱۷'])['j']['order'];
ok($x['pay_status'] === 'review' && $x['expires'] === null, 'card report', $x);
$id = (int) val('SELECT id FROM orders WHERE code=?', [$r['order']['code']]);
ok(adm('PUT', "orders/$id", ['pay_status' => 'paid', 'status' => 'confirmed'])['j']['order']['status'] === 'confirmed', 'approve card payment');
adm('PUT', "orders/$id", ['status' => 'canceled']);
ok(stock($v) === 5 && adm('GET', "orders/$id")['j']['order']['attention'] !== null, 'admin cancel restocks, refund reminder');
$r = adm('GET', 'summary')['j'];
ok(count($r['days']) === 14 && $r['today']['orders'] > 0 && end($r['days'])['total'] === $r['today']['total'] && $r['month']['total'] >= $r['today']['total'], 'summary', $r);
$r = adm('POST', 'coupons', ['code' => 'عید1', 'type' => 'percent', 'value' => 95]);
ok($r['s'] === 422 && isset($r['j']['error']['fields']['code'], $r['j']['error']['fields']['value']), 'coupon validation');
$r = adm('POST', 'coupons', ['code' => 'eid-۱', 'type' => 'fixed', 'value' => 50000])['j']['coupon'];
ok($r['code'] === 'EID-1' && adm('PUT', "coupons/{$r['id']}", ['active' => false])['j']['coupon']['active'] === false && adm('DELETE', "coupons/{$r['id']}")['s'] === 200, 'coupon crud', $r);
ok(adm('POST', 'logout')['s'] === 200 && adm('GET', 'me')['s'] === 401, 'logout');
$days = [[2027, 3, 20, 29], [2027, 3, 21, 1], [2027, 1, 1, 11], [2026, 9, 22, 31], [2026, 9, 23, 1]];
ok(!array_filter($days, fn($d) => jalali_day(intdiv(gmmktime(0, 0, 0, $d[1], $d[2], $d[0]), 86400)) !== $d[3]), 'jalali day', array_map(fn($d) => jalali_day(intdiv(gmmktime(0, 0, 0, $d[1], $d[2], $d[0]), 86400)), $days));

$log = (string) @file_get_contents(DATA . '/error.log');
ok(!str_contains($log, 'SECRET') && !str_contains($log, '11111111-2222') && !str_contains($log, $tok), 'no secrets in the log');
ok(!preg_match('/ php: |PDOException|Error: /', $log), 'no php warnings or exceptions', $log);

printf("%s: %d checks, %d failed, %.1fs\n", $fails ? 'FAILED' : 'OK', $count, $fails, microtime(true) - $t0);
exit($fails ? 1 : 0);
