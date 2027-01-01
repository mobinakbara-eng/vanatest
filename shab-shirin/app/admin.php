<?php
// پرتال مدیر. ورود و CSRF در router بررسی می‌شود؛ این توابع فقط برای مدیرِ واردشده اجرا می‌شوند.
declare(strict_types=1);

const TEHRAN = 12600; // ایران از ۱۴۰۱ ساعت تابستانی ندارد

function api_login(): array
{
    $b = body();
    $user = strtolower(code_txt($b['user'] ?? '', 60));
    $ip = client_ip();
    $wait = 'چند بار پشت سر هم تلاش شد. یک ربع صبر کنید و دوباره امتحان کنید.';
    // حد کم برای «این IP با این نام»، حد بالاتر برای کل IP و کل نام؛ تا غریبه‌ای نتواند راحت صاحب سایت را بیرون نگه دارد
    rate("login:$ip:$user", 6, 900, $wait);
    rate("login-ip:$ip", 20, 900, $wait);
    rate("login-user:$user", 60, 900, $wait);
    $a = one('SELECT * FROM admins WHERE user=?', [$user]);
    $pass = is_string($b['pass'] ?? null) ? latin($b['pass']) : '';
    if (!password_verify($pass, $a['pass'] ?? '$2y$10$abcdefghijklmnopqrstuuWcpW8zTn0zOwGkT7bS1u6gq8mVd0xwW') || !$a) {
        fail('auth', 'نام کاربری یا رمز درست نیست.');
    }
    q('DELETE FROM hits WHERE bucket IN (?, ?)', ["login:$ip:$user", "login-ip:$ip"]);
    return session_login($a);
}

function api_logout(): array
{
    if (isset($_COOKIE['shab_admin'])) {
        session_open();
        $_SESSION = [];
        session_destroy();
        setcookie('shab_admin', '', ['expires' => 1, 'path' => '/', 'httponly' => true, 'samesite' => 'Lax', 'secure' => is_https()]);
    }
    return ['ok' => true];
}

function admin_me(array $admin): array
{
    return ['csrf' => $admin['csrf'], 'user' => $admin['user']];
}

function admin_password(array $admin): array
{
    $b = body();
    rate('password:' . $admin['id'], 10, 900);
    $old = is_string($b['old'] ?? null) ? latin($b['old']) : '';
    $new = is_string($b['new'] ?? null) ? latin($b['new']) : '';
    if (!password_verify($old, $admin['pass'])) {
        fail('validation', 'رمز فعلی درست نیست.', ['old' => 'رمز فعلی درست نیست.']);
    }
    if ($f = check_credentials($admin['user'], $new)) {
        fail('validation', $f['pass'] ?? $f['user'], ['new' => $f['pass'] ?? $f['user']]);
    }
    $admin['pass'] = password_hash($new, PASSWORD_DEFAULT);
    update('admins', $admin['id'], ['pass' => $admin['pass']]);
    return ['ok' => true] + session_login($admin); // نشست‌های دیگر بسته می‌شوند
}

// ---- خلاصه ----

function jalali_day(int $day): int
{
    [$y, $m, $d] = array_map('intval', explode('-', gmdate('Y-n-j', $day * 86400)));
    $n = 355666 + 365 * $y + intdiv(($m > 2 ? $y + 1 : $y) + 3, 4) - intdiv(($m > 2 ? $y + 1 : $y) + 99, 100) + intdiv(($m > 2 ? $y + 1 : $y) + 399, 400)
        + $d + [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334][$m - 1];
    $n = ($n % 12053) % 1461;
    $n = $n > 365 ? ($n - 1) % 365 : $n;
    return 1 + ($n < 186 ? $n % 31 : ($n - 186) % 30);
}

function admin_summary(): array
{
    $today = intdiv(time() + TEHRAN, 86400);
    $month = $today - jalali_day($today) + 1;
    $byDay = [];
    foreach (all("SELECT created, total FROM orders WHERE created>=? AND status NOT IN ('canceled','returned') AND (pay_status='paid' OR (pay_method='cod' AND pay_status<>'refunded'))",
        [min($month, $today - 13) * 86400 - TEHRAN]) as $o) {
        $byDay[intdiv($o['created'] + TEHRAN, 86400)][] = $o['total'];
    }
    $sum = function (int $from) use ($byDay, $today): array {
        $t = array_merge([], ...array_values(array_filter($byDay, fn($d) => $d >= $from && $d <= $today, ARRAY_FILTER_USE_KEY)));
        return ['orders' => count($t), 'total' => array_sum($t)];
    };
    $days = [];
    for ($d = $today - 13; $d <= $today; $d++) {
        $days[] = ['date' => gmdate('Y-m-d', $d * 86400), 'total' => array_sum($byDay[$d] ?? []), 'orders' => count($byDay[$d] ?? [])];
    }
    return [
        'today' => $sum($today), 'month' => $sum($month),
        'to_confirm' => (int) val("SELECT COUNT(*) FROM orders WHERE status='new' AND (pay_status<>'unpaid' OR pay_method='cod')"),
        'to_pack' => (int) val("SELECT COUNT(*) FROM orders WHERE status='confirmed'"),
        'low_stock' => all('SELECT p.id AS product_id, p.name, v.color, v.size, v.stock FROM variants v JOIN products p ON p.id=v.product_id
            WHERE v.gone=0 AND p.active=1 AND p.deleted=0 AND v.stock<=1 ORDER BY v.stock, p.sort, v.sort LIMIT 200'),
        'days' => $days,
    ];
}

// ---- لباس‌ها ----

function product_row(int $id, bool $deleted = false): array
{
    return one('SELECT * FROM products WHERE id=?' . ($deleted ? '' : ' AND deleted=0'), [$id]) ?? fail('not_found', 'این لباس پیدا نشد.');
}

function product_reply(int $id): array
{
    return ['product' => products('id=?', [$id], true)[0]];
}

function admin_products(): array
{
    return ['products' => products(($_GET['deleted'] ?? '') === '1' ? 'deleted=1' : 'deleted=0', [], true)];
}

/** ورودی لباس را می‌سنجد. خروجی: [ستون‌های products، تنوع‌ها یا null] */
function read_product(array $b, ?array $p): array
{
    $f = $row = [];
    $has = fn($k) => !$p || array_key_exists($k, $b);
    if ($has('name')) {
        $row['name'] = txt($b['name'] ?? '', 120);
        mb_strlen($row['name']) >= 2 || $f['name'] = 'نام لباس را بنویسید.';
    }
    if ($has('cat_id')) {
        $row['cat_id'] = num($b['cat_id'] ?? null);
        $row['cat_id'] && val('SELECT 1 FROM categories WHERE id=?', [$row['cat_id']]) || $f['cat_id'] = 'دسته را انتخاب کنید.';
    }
    if ($has('price')) {
        $row['price'] = num($b['price'] ?? null, 2_000_000_000);
        $row['price'] >= 1000 || $f['price'] = 'قیمت را به تومان بنویسید.';
    }
    if ($has('old_price') || isset($row['price'])) {
        $old = array_key_exists('old_price', $b) ? $b['old_price'] : ($p['old_price'] ?? null);
        $empty = in_array($old, [null, '', 0, '0'], true);
        $row['old_price'] = $empty ? null : num($old, 2_000_000_000);
        $empty || $row['old_price'] > ($row['price'] ?? $p['price'] ?? 0) || $f['old_price'] = 'قیمت قبلی باید از قیمت فروش بیشتر باشد.';
    }
    foreach (['desc' => ['descr', 3000], 'fabric' => ['fabric', 200], 'care' => ['care', 500], 'size_note' => ['size_note', 300]] as $k => [$col, $max]) {
        if ($has($k)) {
            $row[$col] = txt($b[$k] ?? '', $max, true);
        }
    }
    foreach (['active', 'featured'] as $k) {
        if (isset($b[$k])) {
            $row[$k] = (int) (bool) $b[$k];
        }
    }
    $hex = fn($v) => is_string($v) && preg_match('/^#[0-9a-f]{6}$/i', $v) ? strtolower($v) : null;
    if (isset($b['tone'])) {
        ($row['tone'] = $hex($b['tone'])) || $f['tone'] = 'رنگ طرح درست نیست.';
    }
    $colors = $p ? json_decode($p['colors'], true) : [];
    if ($has('colors')) {
        $colors = [];
        foreach (array_slice((array) ($b['colors'] ?? []), 0, 20) as $c) {
            $name = txt($c['name'] ?? '', 40);
            if ($name === '' || !$hex($c['hex'] ?? null)) {
                $f['colors'] = 'برای هر رنگ، نام بنویسید و رنگ را انتخاب کنید.';
            } elseif (in_array($name, array_column($colors, 'name'), true)) {
                $f['colors'] = "رنگ «{$name}» دو بار آمده است.";
            }
            $colors[] = ['name' => $name, 'hex' => $hex($c['hex'] ?? null)];
        }
        $colors || $f['colors'] = 'دست‌کم یک رنگ انتخاب کنید.';
        $row['colors'] = json($colors);
        $p || $row += ['tone' => $colors[0]['hex'] ?? '#f2a7b5'];
    }
    $variants = null;
    if ($has('variants')) {
        $variants = [];
        foreach (array_slice((array) ($b['variants'] ?? []), 0, 300) as $v) {
            $n = ['id' => num($v['id'] ?? null) ?? 0, 'color' => txt($v['color'] ?? '', 40), 'size' => txt($v['size'] ?? '', 30),
                'stock' => num($v['stock'] ?? null, 9999), 'stock_was' => num($v['stock_was'] ?? null, 9999)];
            $key = $n['color'] . '|' . latin($n['size']);
            $f += array_filter(['variants' => match (true) {
                $n['size'] === '' => 'سایز خالی است.',
                !in_array($n['color'], array_column($colors, 'name'), true) => "رنگ «{$n['color']}» در فهرست رنگ‌ها نیست.",
                $n['stock'] === null => 'موجودی باید عددی از صفر به بالا باشد.',
                isset($variants[$key]) => "سایز {$n['size']} برای رنگ {$n['color']} دو بار آمده است.",
                default => null,
            }]);
            $variants[$key] = $n;
        }
        $variants || $f['variants'] = 'دست‌کم یک سایز انتخاب کنید.';
    }
    if ($f) {
        fail('validation', 'چند مورد را کامل یا درست کنید.', $f);
    }
    return [$row, $variants];
}

function save_variants(int $product, array $variants): void
{
    $old = all('SELECT * FROM variants WHERE product_id=?' . for_update(), [$product]);
    $keep = [];
    $i = 0;
    foreach ($variants as $key => $v) {
        $hit = null;
        foreach ($old as $o) {
            if (!isset($keep[$o['id']]) && ($o['id'] === $v['id'] || (!$hit && $o['color'] . '|' . latin($o['size']) === $key))) {
                $hit = $o;
                if ($o['id'] === $v['id']) {
                    break;
                }
            }
        }
        $set = ['color' => $v['color'], 'size' => $v['size'], 'sort' => $i++, 'gone' => 0];
        if (!$hit) {
            insert('variants', $set + ['product_id' => $product, 'stock' => $v['stock']]);
            continue;
        }
        $keep[$hit['id']] = 1;
        // stock_was: اگر فرم بگوید موجودی هنگام باز شدن چند بود، فقط تفاوت اعمال می‌شود و فروش‌های همین چند دقیقه گم نمی‌شود
        $set['stock'] = $v['stock_was'] !== null && !$hit['gone'] ? max(0, $hit['stock'] + $v['stock'] - $v['stock_was']) : $v['stock'];
        update('variants', $hit['id'], $set);
    }
    foreach ($old as $o) {
        if (!isset($keep[$o['id']])) {
            update('variants', $o['id'], ['gone' => 1]); // سفارش‌های قدیمی هنوز به آن اشاره می‌کنند
        }
    }
}

function admin_product_create(): array
{
    [$row, $variants] = read_product(body(), null);
    $id = tx(function () use ($row, $variants) {
        $id = insert('products', $row + ['slug' => new_slug($row['name'], 'p', 'products'), 'created' => time(),
            'sort' => (int) val('SELECT COALESCE(MIN(sort), 1) FROM products WHERE deleted=0') - 1]);
        save_variants($id, $variants);
        return $id;
    });
    return product_reply($id);
}

function admin_product_update(array $admin, int $id): array
{
    [$row, $variants] = read_product(body(), product_row($id));
    tx(function () use ($id, $row, $variants) {
        update('products', $id, $row);
        $variants === null || save_variants($id, $variants);
    });
    return product_reply($id);
}

function admin_product_delete(array $admin, int $id): array
{
    product_row($id);
    update('products', $id, ['deleted' => 1]);
    return ['ok' => true];
}

function admin_product_restore(array $admin, int $id): array
{
    $p = product_row($id, true);
    $cat = $p['cat_id'] ?? (val('SELECT id FROM categories ORDER BY sort, id LIMIT 1') ?: fail('not_found', 'دستهٔ این لباس پیدا نشد. اول یک دسته بسازید.'));
    update('products', $id, ['deleted' => 0, 'cat_id' => $cat]);
    return product_reply($id);
}

/** شناسه‌های داده‌شده اول می‌آیند و بقیه با ترتیب قبلی بعد از آن‌ها. */
function reorder(string $table, string $where, mixed $ids): array
{
    tx(function () use ($table, $where, $ids) {
        $now = array_column(all("SELECT id FROM $table WHERE $where ORDER BY sort, id"), 'id');
        $ids = array_values(array_unique(array_intersect(array_map(fn($x) => num($x) ?? 0, is_array($ids) ? $ids : []), $now)));
        foreach ([...$ids, ...array_diff($now, $ids)] as $i => $id) {
            update($table, $id, ['sort' => $i]);
        }
    });
    return ['ok' => true];
}

function admin_products_order(): array
{
    return reorder('products', 'deleted=0', body()['ids'] ?? []);
}

// ---- عکس‌ها ----

function admin_photo_add(array $admin, int $id): array
{
    product_row($id);
    $full = fn() => (int) val('SELECT COUNT(*) FROM photos WHERE product_id=?', [$id]) >= PHOTOS_PER_PRODUCT
        && fail('validation', 'برای هر لباس تا ۱۲ عکس می‌شود گذاشت.', ['file' => 'جای عکس پر است.']);
    $full();
    $file = save_photo();
    try {
        $photo = tx(function () use ($id, $file, $full) {
            $full();
            return insert('photos', ['product_id' => $id, 'file' => $file, 'sort' => (int) val('SELECT COALESCE(MAX(sort), -1) FROM photos WHERE product_id=?', [$id]) + 1]);
        });
    } catch (Throwable $e) {
        delete_photo_files($file);
        throw $e;
    }
    return ['photo' => photo_out(['id' => $photo, 'file' => $file])];
}

function admin_photos_order(array $admin, int $id): array
{
    product_row($id);
    reorder('photos', "product_id=$id", body()['order'] ?? []);
    $r = product_reply($id);
    return $r + ['photos' => $r['product']['photos']];
}

function admin_photo_delete(array $admin, int $id): array
{
    $p = one('SELECT * FROM photos WHERE id=?', [$id]) ?? fail('not_found', 'این عکس پیدا نشد.');
    q('DELETE FROM photos WHERE id=?', [$id]);
    delete_photo_files($p['file']);
    return ['ok' => true];
}

// ---- دسته‌ها ----

function admin_categories(): array
{
    return ['categories' => categories(true)];
}

function category_name(int $me): string
{
    $n = txt(body()['name'] ?? '', 60);
    $m = $n === '' ? 'نام دسته را بنویسید.' : (val('SELECT 1 FROM categories WHERE name=? AND id<>?', [$n, $me]) ? 'دسته‌ای با همین نام دارید.' : null);
    if ($m) {
        fail('validation', $m, ['name' => $m]);
    }
    return $n;
}

function category_reply(int $id): array
{
    return ['category' => array_values(array_filter(categories(true), fn($c) => $c['id'] === $id))[0] ?? fail('not_found', 'این دسته پیدا نشد.')];
}

function admin_category_create(): array
{
    $name = category_name(0);
    return category_reply(insert('categories', ['name' => $name, 'slug' => new_slug(txt(body()['slug'] ?? '') ?: $name, 'cat', 'categories'),
        'sort' => (int) val('SELECT COALESCE(MAX(sort), -1) FROM categories') + 1]));
}

function admin_category_update(array $admin, int $id): array
{
    category_reply($id);
    update('categories', $id, ['name' => category_name($id)]);
    return category_reply($id);
}

function admin_category_delete(array $admin, int $id): array
{
    $c = category_reply($id)['category'];
    tx(function () use ($c, $id) {
        $n = (int) val('SELECT COUNT(*) FROM products WHERE cat_id=? AND deleted=0', [$id]);
        if ($n) {
            fail('validation', "در دستهٔ «{$c['name']}» " . fa($n) . ' لباس هست. اول آن‌ها را به دستهٔ دیگری ببرید، بعد دسته را حذف کنید.', ['id' => 'دسته خالی نیست.']);
        }
        q('UPDATE products SET cat_id=NULL WHERE cat_id=?', [$id]);
        q('DELETE FROM categories WHERE id=?', [$id]);
    });
    return ['ok' => true];
}

function admin_categories_order(): array
{
    return reorder('categories', '1=1', body()['ids'] ?? []);
}

// ---- سفارش‌ها ----

function admin_orders(): array
{
    if (can_finish_early()) {
        defer(fn() => recheck_payments('1=1')); // بعد از فرستادن پاسخ، تا پرتال کند نشود
    }
    $counts = array_fill_keys(ORDER_STATUSES, 0);
    foreach (all('SELECT status, COUNT(*) AS n FROM orders GROUP BY status') as $r) {
        $counts[$r['status']] = $r['n'];
    }
    $where = '1=1';
    $args = [];
    if (in_array($_GET['status'] ?? '', ORDER_STATUSES, true)) {
        $where .= ' AND status=?';
        $args[] = $_GET['status'];
    }
    $s = txt($_GET['q'] ?? '', 60);
    if ($s !== '') {
        $like = '%' . preg_replace('/[!%_]/', '!$0', $s) . '%';
        $where .= " AND (code LIKE ? ESCAPE '!' OR phone LIKE ? ESCAPE '!' OR name LIKE ? ESCAPE '!')";
        array_push($args, latin($like), latin($like), $like);
    }
    $pages = max(1, (int) ceil((int) val("SELECT COUNT(*) FROM orders WHERE $where", $args) / 20));
    $offset = (max(1, num($_GET['page'] ?? 1, 100000) ?? 1) - 1) * 20;
    return ['orders' => orders_out(all("SELECT * FROM orders WHERE $where ORDER BY created DESC, id DESC LIMIT 20 OFFSET $offset", $args), true), 'counts' => $counts, 'pages' => $pages];
}

function admin_order_get(array $admin, int $id): array
{
    $o = order_by_id($id) ?? fail('not_found', 'سفارش پیدا نشد.');
    if ($o['pay_status'] === 'unpaid' && $o['pay_method'] === 'online') {
        recheck_payments("order_id=$id", 3);
        $o = order_by_id($id);
    }
    return ['order' => orders_out([$o], true)[0]];
}

function admin_order_update(array $admin, int $id): array
{
    $b = body();
    $sms = tx(function () use ($b, $id) {
        $o = order_by_id($id, true) ?? fail('not_found', 'سفارش پیدا نشد.');
        $was = $o;
        $pay = $b['pay_status'] ?? $o['pay_status'];
        $st = $b['status'] ?? $o['status'];
        if (!in_array($pay, PAY_STATUSES, true)) {
            fail('validation', 'وضعیت پرداخت درست نیست.', ['pay_status' => 'وضعیت پرداخت درست نیست.']);
        }
        if ($st !== $o['status']) {
            if (!in_array($st, ORDER_NEXT[$o['status']], true)) {
                fail('validation', 'وضعیت سفارش عوض شده است. صفحه را تازه کنید.', ['status' => 'از این مرحله نمی‌شود به آن مرحله رفت.']);
            }
            if (in_array($st, ['confirmed', 'packing', 'sent'], true) && $pay !== 'paid' && $o['pay_method'] !== 'cod') {
                fail('validation', 'اول پرداخت این سفارش را تأیید کنید.', ['status' => 'اول پرداخت را تأیید کنید.']);
            }
        }
        $set = [];
        if ($pay !== $o['pay_status']) {
            $set['pay_status'] = $pay;
            if ($pay === 'unpaid' && $o['status'] === 'new' && $o['pay_method'] !== 'cod') {
                $set['expires'] = time() + EXPIRE_CARD;
            }
            if ($pay === 'refunded') {
                $set['attention'] = null;
            }
        }
        if (isset($b['tracking'])) {
            $set['tracking'] = code_txt($b['tracking'], 60);
        }
        if (isset($b['admin_note'])) {
            $set['admin_note'] = txt($b['admin_note'], 1000, true);
        }
        if ($st !== $o['status']) {
            if ($st === 'canceled' || $st === 'returned') {
                release($id, $st === 'canceled');
                if ($pay === 'paid') {
                    $set['attention'] = 'پول این سفارش گرفته شده است. آن را برگردانید و بعد ثبت کنید.';
                }
            }
            if ($st === 'delivered' && $o['pay_method'] === 'cod') {
                $set['pay_status'] = 'paid';
            }
            set_status($o, $st);
        }
        update('orders', $id, $set);
        return [$was, order_by_id($id)];
    });
    [$was, $o] = $sms;
    if ($o['status'] === 'sent' && $was['status'] !== 'sent') {
        sms_order($o, 'sent');
    } elseif ($o['pay_status'] === 'paid' && $was['pay_status'] !== 'paid' && $o['pay_method'] !== 'cod') {
        sms_order($o, 'paid');
    }
    return ['order' => orders_out([$o], true)[0]];
}

// ---- کد تخفیف ----

function coupon_out(array $c): array
{
    return ['active' => (bool) $c['active']] + $c;
}

function coupon_row(int $id): array
{
    return one('SELECT * FROM coupons WHERE id=?', [$id]) ?? fail('not_found', 'این کد پیدا نشد.');
}

function read_coupon(?array $k): array
{
    $b = body() + ($k ?? []) + ['code' => '', 'type' => 'percent', 'value' => 0, 'min' => 0, 'max_uses' => 0, 'expires' => null, 'active' => true];
    $c = ['code' => preg_replace('/\s+/', '', strtoupper(code_txt($b['code'], 30))), 'type' => $b['type'] === 'fixed' ? 'fixed' : 'percent',
        'value' => num($b['value']) ?? 0, 'min' => num($b['min'] ?: 0), 'max_uses' => num($b['max_uses'] ?: 0, 1_000_000),
        'expires' => $b['expires'] ? num($b['expires']) : null, 'active' => (int) (bool) $b['active']];
    $percent = $c['type'] === 'percent';
    $f = array_filter([
        'code' => !preg_match('/^[A-Z0-9-]{3,30}$/', $c['code']) ? 'کد را با حروف انگلیسی و عدد بنویسید، دست‌کم ۳ نویسه.'
            : (val('SELECT 1 FROM coupons WHERE code=? AND id<>?', [$c['code'], $k['id'] ?? 0]) ? 'این کد را قبلاً ساخته‌اید.' : null),
        'value' => $percent ? ($c['value'] < 1 || $c['value'] > 90 ? 'درصد تخفیف بین ۱ تا ۹۰ باشد.' : null) : ($c['value'] < 1000 ? 'مبلغ تخفیف را به تومان بنویسید.' : null),
        'min' => $c['min'] === null ? 'عدد درست نیست.' : null, 'max_uses' => $c['max_uses'] === null ? 'عدد درست نیست.' : null,
        'expires' => $b['expires'] && $c['expires'] === null ? 'تاریخ درست نیست.' : null,
    ]);
    if ($f) {
        fail('validation', 'چند مورد را کامل یا درست کنید.', $f);
    }
    return $c;
}

function admin_coupons(): array
{
    return ['coupons' => array_map('coupon_out', all('SELECT * FROM coupons ORDER BY id DESC'))];
}

function admin_coupon_create(): array
{
    return ['coupon' => coupon_out(coupon_row(insert('coupons', read_coupon(null))))];
}

function admin_coupon_update(array $admin, int $id): array
{
    update('coupons', $id, read_coupon(coupon_row($id)));
    return ['coupon' => coupon_out(coupon_row($id))];
}

function admin_coupon_delete(array $admin, int $id): array
{
    coupon_row($id);
    q('DELETE FROM coupons WHERE id=?', [$id]);
    return ['ok' => true];
}

// ---- تنظیمات ----

/** کلید درگاه و پیامک هیچ‌وقت برنمی‌گردد؛ فقط گفته می‌شود که ثبت شده‌اند یا نه. */
function admin_settings(): array
{
    $s = settings(true);
    $g = $s['gateway'];
    $s['gateway'] = ['driver' => $g['driver'], 'sandbox' => $g['sandbox'], 'merchant_set' => !empty($g['merchants'][$g['driver']])];
    $s['sms'] = ['enabled' => $s['sms']['enabled'], 'key_set' => $s['sms']['key'] !== '', 'sender' => $s['sms']['sender']];
    return $s;
}

function admin_settings_update(): array
{
    $b = body();
    $s = settings(true);
    $f = [];
    $part = fn($k) => is_array($b[$k] ?? null) ? $b[$k] : [];

    $shop = &$s['shop'];
    foreach (array_intersect_key($part('shop'), array_flip(SHOP_FIELDS)) as $k => $v) {
        $shop[$k] = in_array($k, ['phone', 'whatsapp', 'enamad_id', 'enamad_code', 'instagram', 'map_url'], true) ? code_txt($v, 500) : txt($v, 500, true);
    }
    if ($part('shop')) {
        $shop['name'] !== '' || $f['shop.name'] = 'نام مزون را بنویسید.';
        if ($shop['whatsapp'] !== '') {
            $shop['whatsapp'] = mobile($shop['whatsapp']) ?? '';
            $shop['whatsapp'] !== '' || $f['shop.whatsapp'] = 'شمارهٔ واتساپ را مثل ۰۹۱۲۳۴۵۶۷۸۹ بنویسید.';
        }
        $shop['map_url'] === '' || preg_match('~^https://[^\s"<>]+$~', $shop['map_url']) || $f['shop.map_url'] = 'لینک نقشه باید با https:// شروع شود.';
        $shop['enamad_id'] === '' || ctype_digit($shop['enamad_id']) || $f['shop.enamad_id'] = 'شناسهٔ اینماد فقط عدد است.';
        $shop['enamad_code'] === '' || ctype_alnum($shop['enamad_code']) || $f['shop.enamad_code'] = 'کد اینماد فقط حرف انگلیسی و عدد است.';
        $shop['instagram'] = preg_replace(['~^https?://(www\.)?instagram\.com/~i', '~^@~', '~[/?].*$~'], '', $shop['instagram']);
        preg_match('/^[A-Za-z0-9._]{0,40}$/', $shop['instagram']) || $f['shop.instagram'] = 'نام صفحهٔ اینستاگرام را بنویسید، مثل shab.shirin.';
    }
    unset($shop);

    if (is_array($b['shipping'] ?? null)) {
        $s['shipping'] = [];
        foreach (array_slice(array_values($b['shipping']), 0, 10) as $i => $x) {
            $cod = !empty($x['pay_on_delivery']);
            $price = $cod || in_array($x['price'] ?? '', ['', null], true) ? 0 : num($x['price'], 1_000_000_000);
            $id = is_string($x['id'] ?? null) && slug_ok($x['id']) && strlen($x['id']) <= 40 && !in_array($x['id'], array_column($s['shipping'], 'id'), true)
                ? $x['id'] : 'ship-' . random_text(5, 'abcdefghjkmnpqrstuvwxyz');
            $name = txt($x['name'] ?? '', 60);
            $name !== '' || $f["shipping.$i.name"] = 'نام روش ارسال را بنویسید.';
            $price !== null || $f["shipping.$i.price"] = 'هزینه را به تومان بنویسید.';
            $s['shipping'][] = ['id' => $id, 'name' => $name, 'note' => txt($x['note'] ?? '', 120), 'price' => $price, 'pay_on_delivery' => $cod, 'needs_address' => !empty($x['needs_address'])];
        }
        $s['shipping'] || $f['shipping'] = 'دست‌کم یک روش ارسال لازم است.';
    }
    if (array_key_exists('free_ship_over', $b)) {
        $s['free_ship_over'] = $b['free_ship_over'] ? num($b['free_ship_over']) : null;
        !$b['free_ship_over'] || $s['free_ship_over'] || $f['free_ship_over'] = 'مبلغ را به تومان بنویسید.';
    }
    foreach (PAY_METHODS as $k) {
        if (isset($part('pay')[$k])) {
            $s['pay'][$k] = (bool) $part('pay')[$k];
        }
    }
    array_filter($s['pay']) || $f['pay'] = 'دست‌کم یک روش پرداخت را روشن بگذارید.';
    foreach (array_intersect_key($part('card'), ['number' => 1, 'holder' => 1, 'bank' => 1]) as $k => $v) {
        $s['card'][$k] = $k === 'number' ? preg_replace('/\D/', '', code_txt($v)) : txt($v, 80);
    }
    if (($part('card') || $part('pay')) && $s['pay']['card']) {
        strlen($s['card']['number']) === 16 || $f['card.number'] = 'شمارهٔ کارت ۱۶ رقم است.';
        $s['card']['holder'] !== '' || $f['card.holder'] = 'نام صاحب کارت را بنویسید.';
    }
    if (isset($b['return_days'])) {
        $s['return_days'] = num($b['return_days'], 60);
        $s['return_days'] !== null || $f['return_days'] = 'عددی بین ۰ تا ۶۰ بنویسید.';
    }
    foreach (array_intersect_key($part('pages'), PAGES) as $k => $v) {
        $s['pages'][$k] = txt($v, 10000, true);
    }

    $g = $part('gateway');
    if (isset($g['driver'])) {
        in_array($g['driver'], ['zarinpal', 'zibal'], true) ? $s['gateway']['driver'] = $g['driver'] : $f['gateway.driver'] = 'درگاه را انتخاب کنید.';
    }
    if (isset($g['sandbox'])) {
        $s['gateway']['sandbox'] = (bool) $g['sandbox'];
    }
    if (!empty($g['merchant'])) {
        $driver = $s['gateway']['driver'];
        $m = strtolower(code_txt($g['merchant'], 60));
        if ($driver === 'zarinpal' && !preg_match('/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/', $m)) {
            $f['gateway.merchant'] = 'کد پذیرندهٔ زرین‌پال ۳۶ نویسه است. آن را کامل کپی کنید.';
        } elseif (!preg_match('/^[a-z0-9-]{4,60}$/', $m)) {
            $f['gateway.merchant'] = 'کد پذیرنده درست نیست. آن را کامل کپی کنید.';
        }
        $s['gateway']['merchants'][$driver] = $driver === 'zibal' ? code_txt($g['merchant'], 60) : $m;
    }
    $sms = $part('sms');
    if (isset($sms['enabled'])) {
        $s['sms']['enabled'] = (bool) $sms['enabled'];
    }
    if (!empty($sms['key'])) {
        $s['sms']['key'] = txt($sms['key'], 200);
    }
    if (isset($sms['sender'])) {
        $s['sms']['sender'] = preg_replace('/\D/', '', code_txt($sms['sender'], 30));
    }
    !$s['sms']['enabled'] || $s['sms']['key'] !== '' || $f['sms.key'] = 'کلید پنل پیامک را بنویسید.';

    if ($f) {
        fail('validation', 'چند مورد را کامل یا درست کنید.', $f);
    }
    tx(function () use ($s, $b) {
        foreach (array_intersect_key($s, $b) as $k => $v) {
            setting_put($k, $v);
        }
    });
    return admin_settings();
}
