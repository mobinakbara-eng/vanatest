<?php
// قیمت‌گذاری سبد، ثبت سفارش، موجودی، مهلت، تخفیف
declare(strict_types=1);

const ORDER_STATUSES = ['new', 'confirmed', 'packing', 'sent', 'delivered', 'canceled', 'returned'];
const PAY_STATUSES = ['unpaid', 'review', 'paid', 'refunded'];
const ORDER_NEXT = [
    'new' => ['confirmed', 'packing', 'canceled'], 'confirmed' => ['packing', 'sent', 'canceled'], 'packing' => ['confirmed', 'sent', 'canceled'],
    'sent' => ['delivered', 'returned'], 'delivered' => ['returned'], 'canceled' => [], 'returned' => [],
];
const EXPIRE_ONLINE = 1800;
const EXPIRE_CARD = 86400;

function fa(int $n): string
{
    return strtr(number_format($n, 0, '.', '٬'), ['0' => '۰', '1' => '۱', '2' => '۲', '3' => '۳', '4' => '۴', '5' => '۵', '6' => '۶', '7' => '۷', '8' => '۸', '9' => '۹']);
}

function coupon_for(mixed $raw, int $subtotal): ?array
{
    $code = preg_replace('/\s+/', '', strtoupper(code_txt($raw, 40)));
    if ($code === '') {
        return null;
    }
    $c = one('SELECT * FROM coupons WHERE code=?', [$code]);
    $message = match (true) {
        !$c, !$c['active'] => 'این کد تخفیف پیدا نشد.',
        $c['expires'] && $c['expires'] < time() => 'مهلت این کد تخفیف تمام شده است.',
        $c['max_uses'] && $c['uses'] >= $c['max_uses'] => 'ظرفیت این کد تخفیف پر شده است.',
        $subtotal < $c['min'] => 'این کد برای خرید بالای ' . fa($c['min']) . ' تومان است.',
        default => null,
    };
    if ($message) {
        return ['code' => $code, 'ok' => false, 'message' => $message, 'discount' => 0];
    }
    $d = $c['type'] === 'percent' ? intdiv($subtotal * $c['value'], 100) : $c['value'];
    return ['code' => $code, 'ok' => true, 'message' => 'کد تخفیف اعمال شد.', 'discount' => min($d, $subtotal), 'id' => $c['id']];
}

/** همهٔ قیمت‌ها از پایگاه داده خوانده می‌شود؛ قیمتی که مرورگر بفرستد نادیده گرفته می‌شود. */
function quote(array $b): array
{
    $want = [];
    foreach (array_slice(is_array($b['items'] ?? null) ? $b['items'] : [], 0, 50) as $x) {
        $id = num($x['variant_id'] ?? null);
        $qty = num($x['qty'] ?? null, 999);
        if ($id && $qty) {
            $want[$id] = min(999, ($want[$id] ?? 0) + $qty);
        }
    }
    $rows = [];
    if ($want) {
        foreach (all('SELECT v.id, v.stock, v.color, v.size, v.product_id, p.name, p.price FROM variants v JOIN products p ON p.id=v.product_id
            WHERE v.gone=0 AND p.active=1 AND p.deleted=0 AND v.id IN (' . implode(',', array_keys($want)) . ')') as $r) {
            $rows[$r['id']] = $r;
        }
    }
    $subtotal = 0;
    $lines = [];
    foreach ($want as $id => $qty) {
        $r = $rows[$id] ?? null;
        $stock = $r['stock'] ?? 0;
        $subtotal += ($r['price'] ?? 0) * min($qty, $stock);
        $lines[] = ['variant_id' => $id, 'qty' => $qty, 'ok' => $r && $qty <= $stock, 'available' => min($stock, max(5, $qty)),
            'price' => $r['price'] ?? 0, 'name' => $r['name'] ?? '', 'row' => $r];
    }
    $coupon = coupon_for($b['coupon'] ?? '', $subtotal);
    $discount = $coupon['discount'] ?? 0;
    $ship = null;
    foreach (settings()['shipping'] as $s) {
        if ($s['id'] === ($b['shipping_id'] ?? null)) {
            $ship = $s;
        }
    }
    $free = settings()['free_ship_over'];
    $cost = !$ship || $ship['pay_on_delivery'] || ($free && $subtotal - $discount >= $free) ? 0 : $ship['price'];
    return ['lines' => $lines, 'subtotal' => $subtotal, 'discount' => $discount, 'coupon' => $coupon, 'ship' => $ship, 'ship_cost' => $cost, 'total' => $subtotal - $discount + $cost];
}

function api_quote(): array
{
    $b = body();
    $q = quote($b);
    if ($q['coupon'] && !$q['coupon']['ok']) {
        rate('coupon:' . client_ip(), 40, 600); // حدس زدن کد تخفیف
    }
    return [
        'items' => array_map(fn($l) => array_intersect_key($l, array_flip(['variant_id', 'ok', 'available', 'price', 'name'])), $q['lines']),
        'subtotal' => $q['subtotal'], 'discount' => $q['discount'],
        'coupon' => $q['coupon'] ? ['code' => $q['coupon']['code'], 'message' => $q['coupon']['message'], 'ok' => $q['coupon']['ok']] : null,
        'ship_cost' => $q['ship_cost'], 'total' => $q['total'],
    ];
}

function api_order_create(): array
{
    $b = body();
    $idem = txt($b['idem'] ?? '', 64);
    if (!preg_match('/^[A-Za-z0-9_-]{16,64}$/', $idem)) {
        fail('validation', 'صفحه را تازه کنید و دوباره سفارش بدهید.', ['idem' => 'شناسهٔ سفارش درست نیست.']);
    }
    if ($o = one('SELECT * FROM orders WHERE idem=?', [$idem])) {
        return order_reply($o);
    }
    rate('order:' . client_ip(), 30, 3600);

    $name = txt($b['name'] ?? '', 80);
    $phone = mobile($b['phone'] ?? '');
    $postal = preg_replace('/\D/', '', code_txt($b['postal'] ?? ''));
    $row = ['province' => txt($b['province'] ?? '', 40), 'city' => txt($b['city'] ?? '', 60), 'address' => txt($b['address'] ?? '', 500, true)];
    $pay = $b['pay_method'] ?? '';
    $f = [];
    if (!in_array($pay, array_column(pay_methods(), 'id'), true)) {
        $f['pay_method'] = 'روش پرداخت را انتخاب کنید.';
    }
    if (mb_strlen($name) < 3) {
        $f['name'] = 'نام و نام خانوادگی را بنویسید.';
    }
    if (!$phone) {
        $f['phone'] = 'شمارهٔ موبایل را کامل بنویسید، مثل ۰۹۱۲۳۴۵۶۷۸۹.';
    }
    if ($postal !== '' && strlen($postal) !== 10) {
        $f['postal'] = 'کد پستی ۱۰ رقم است.';
    }

    try {
        $order = tx(function () use ($b, $idem, $name, $phone, $postal, $row, $pay, $f) {
            if ($o = one('SELECT * FROM orders WHERE idem=?', [$idem])) {
                return $o;
            }
            $q = quote($b);
            if (!$q['lines']) {
                fail('validation', 'سبد خرید خالی است.', ['items' => 'سبد خرید خالی است.']);
            }
            $ship = $q['ship'];
            if (!$ship) {
                $f['shipping_id'] = 'روش ارسال را انتخاب کنید.';
            } elseif ($ship['needs_address']) {
                $f += array_filter([
                    'province' => $row['province'] === '' ? 'استان را انتخاب کنید.' : null,
                    'city' => $row['city'] === '' ? 'شهر را بنویسید.' : null,
                    'address' => mb_strlen($row['address']) < 8 ? 'نشانی کامل را بنویسید.' : null,
                ]);
            } else {
                $row = ['province' => '', 'city' => '', 'address' => ''];
                $postal = '';
            }
            // کمبود موجودی قبل از تخفیف گفته می‌شود، چون جمع سبد را عوض می‌کند
            $short = [];
            foreach ($q['lines'] as $l) {
                if (!$l['ok']) {
                    $short[$l['variant_id']] = stock_message($l['available']);
                }
            }
            if (!$short && $q['coupon'] && !$q['coupon']['ok']) {
                $f['coupon'] = $q['coupon']['message'];
            }
            if ($f) {
                fail('validation', 'چند مورد را کامل یا درست کنید.', $f);
            }
            if (!$short) {
                $short = take_stock(array_map(fn($l) => ['variant_id' => $l['variant_id'], 'qty' => $l['qty']], $q['lines']));
            }
            if ($short) {
                fail('stock', 'موجودی یکی از لباس‌ها تغییر کرده است. سبد خرید را ببینید.', $short);
            }
            if ($q['coupon']) {
                $used = q('UPDATE coupons SET uses=uses+1 WHERE id=? AND active=1 AND (max_uses=0 OR uses<max_uses)', [$q['coupon']['id']])->rowCount();
                if (!$used) {
                    fail('validation', 'ظرفیت این کد تخفیف پر شده است.', ['coupon' => 'ظرفیت این کد تخفیف پر شده است.']);
                }
            }
            do {
                $code = 'SH' . random_text(5, 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789');
            } while (val('SELECT 1 FROM orders WHERE code=?', [$code]));
            $now = time();
            $free = $q['total'] === 0; // تخفیف کامل: چیزی برای پرداخت نیست
            $id = insert('orders', [
                'code' => $code, 'token' => bin2hex(random_bytes(16)), 'idem' => $idem, 'status' => 'new', 'pay_status' => $free ? 'paid' : 'unpaid', 'pay_method' => $pay,
                'created' => $now, 'expires' => $free ? null : match ($pay) { 'online' => $now + EXPIRE_ONLINE, 'card' => $now + EXPIRE_CARD, default => null },
                'stock_held' => 1, 'coupon_held' => $q['coupon'] ? 1 : 0, 'subtotal' => $q['subtotal'], 'discount' => $q['discount'], 'coupon' => $q['coupon']['code'] ?? null,
                'ship_id' => $ship['id'], 'ship_name' => $ship['name'], 'ship_cost' => $q['ship_cost'], 'total' => $q['total'],
                'name' => $name, 'phone' => $phone, ...$row, 'postal' => $postal, 'note' => txt($b['note'] ?? '', 500, true),
            ]);
            foreach ($q['lines'] as $l) {
                insert('order_items', ['order_id' => $id, 'product_id' => $l['row']['product_id'], 'variant_id' => $l['variant_id'], 'name' => $l['name'],
                    'color' => $l['row']['color'], 'size' => $l['row']['size'], 'price' => $l['price'], 'qty' => $l['qty']]);
            }
            insert('order_history', ['order_id' => $id, 'at' => $now, 'status' => 'new']);
            return order_by_id($id);
        });
    } catch (PDOException $e) {
        // MySQL: دو درخواست هم‌زمان با یک idem
        $order = one('SELECT * FROM orders WHERE idem=?', [$idem]) ?? throw $e;
    }
    return order_reply($order);
}

function stock_message(int $available): string
{
    return $available > 0 ? 'از این لباس فقط ' . fa($available) . ' عدد مانده است.' : 'این لباس تمام شده است.';
}

/**
 * موجودی را اتمی کم می‌کند. خروجی: کمبودها {variant_id: پیام}؛ اگر خالی نبود، چیزی کم نشده است.
 * باید داخل تراکنش صدا زده شود.
 */
function take_stock(array $items): array
{
    usort($items, fn($a, $b) => $a['variant_id'] <=> $b['variant_id']); // ترتیب ثابت، تا بن‌بست پیش نیاید
    $taken = $short = [];
    foreach ($items as $i) {
        if (q('UPDATE variants SET stock=stock-? WHERE id=? AND stock>=?', [$i['qty'], $i['variant_id'], $i['qty']])->rowCount()) {
            $taken[] = $i;
        } else {
            $short[$i['variant_id']] = stock_message(min(5, (int) val('SELECT stock FROM variants WHERE id=?', [$i['variant_id']])));
        }
    }
    if ($short) {
        foreach ($taken as $i) {
            q('UPDATE variants SET stock=stock+? WHERE id=?', [$i['qty'], $i['variant_id']]);
        }
    }
    return $short;
}

/** موجودی (و در لغو، ظرفیت کد تخفیف) را دقیقاً یک بار برمی‌گرداند. داخل تراکنش. */
function release(int $id, bool $coupon): void
{
    if (q('UPDATE orders SET stock_held=0 WHERE id=? AND stock_held=1', [$id])->rowCount()) {
        foreach (all('SELECT variant_id, qty FROM order_items WHERE order_id=? ORDER BY variant_id', [$id]) as $i) {
            q('UPDATE variants SET stock=stock+? WHERE id=?', [$i['qty'], $i['variant_id']]);
        }
    }
    if ($coupon && q('UPDATE orders SET coupon_held=0 WHERE id=? AND coupon_held=1', [$id])->rowCount()) {
        q('UPDATE coupons SET uses=uses-1 WHERE uses>0 AND code=(SELECT coupon FROM orders WHERE id=?)', [$id]);
    }
}

function set_status(array $o, string $status): void
{
    if ($o['status'] !== $status) {
        update('orders', $o['id'], ['status' => $status]);
        insert('order_history', ['order_id' => $o['id'], 'at' => time(), 'status' => $status]);
    }
}

function order_by_id(int $id, bool $lock = false): ?array
{
    return one('SELECT * FROM orders WHERE id=?' . ($lock ? for_update() : ''), [$id]);
}

function order_by_token(string $code, mixed $token): array
{
    $o = one('SELECT * FROM orders WHERE code=?', [strtoupper(code_txt($code, 12))]);
    if (!$o || !is_string($token) || !hash_equals($o['token'], $token)) {
        fail('not_found', 'سفارش پیدا نشد.');
    }
    return $o;
}

/** سفارش‌های پرداخت‌نشده‌ای که مهلتشان گذشته است. با هر درخواست اجرا می‌شود و به cron نیاز ندارد. */
function sweep(): void
{
    $sql = "status='new' AND pay_status='unpaid' AND expires IS NOT NULL AND expires<=?";
    foreach (all("SELECT id FROM orders WHERE $sql LIMIT 20", [time()]) as $r) {
        tx(function () use ($r, $sql) {
            $o = one("SELECT * FROM orders WHERE id=? AND $sql" . for_update(), [$r['id'], time()]);
            if ($o) {
                release($o['id'], true);
                set_status($o, 'canceled');
            }
        });
    }
}

function can_pay(array $o): bool
{
    return $o['pay_method'] === 'online' && $o['status'] === 'new' && $o['pay_status'] === 'unpaid' && $o['expires'] > time();
}

function orders_out(array $rows, bool $admin = false): array
{
    if (!$rows) {
        return [];
    }
    $ids = implode(',', array_map('intval', array_column($rows, 'id')));
    $items = $history = [];
    foreach (all("SELECT i.*, p.slug, p.tone, (SELECT file FROM photos WHERE product_id=p.id ORDER BY sort, id LIMIT 1) AS file
        FROM order_items i JOIN products p ON p.id=i.product_id WHERE i.order_id IN ($ids) ORDER BY i.id") as $i) {
        $items[$i['order_id']][] = ['name' => $i['name'], 'color' => $i['color'], 'size' => $i['size'], 'price' => $i['price'], 'qty' => $i['qty'],
            'slug' => $i['slug'], 'thumb' => $i['file'] ? "/uploads/{$i['file']}-480.webp" : '', 'tone' => $i['tone']];
    }
    foreach (all("SELECT order_id, at, status FROM order_history WHERE order_id IN ($ids) ORDER BY id") as $x) {
        $history[$x['order_id']][] = ['at' => $x['at'], 'status' => $x['status']];
    }
    return array_map(function ($o) use ($items, $history, $admin) {
        $out = array_intersect_key($o, array_flip(['code', 'status', 'pay_status', 'pay_method', 'created', 'subtotal', 'discount', 'ship_name', 'ship_cost',
            'total', 'name', 'city', 'address', 'postal', 'tracking', 'ref_id']));
        $out['expires'] = $o['status'] === 'new' && $o['pay_status'] === 'unpaid' ? $o['expires'] : null;
        $out['items'] = $items[$o['id']] ?? [];
        $out['history'] = $history[$o['id']] ?? [];
        $out['phone_masked'] = substr($o['phone'], 0, 4) . '***' . substr($o['phone'], -4);
        $out['card'] = $o['pay_method'] === 'card' ? settings()['card'] : null;
        $out['can_pay'] = can_pay($o);
        return $admin ? $out + array_intersect_key($o, array_flip(['id', 'phone', 'province', 'note', 'coupon', 'admin_note', 'card_ref', 'card_last4', 'attention'])) : $out;
    }, $rows);
}

function order_reply(array $o): array
{
    $url = null;
    if (can_pay($o)) {
        try {
            $url = payment_url($o);
        } catch (ApiError) {
            // سفارش ثبت شده است؛ مشتری از صفحهٔ سفارش دوباره «پرداخت» را می‌زند
        }
    }
    return ['order' => orders_out([$o])[0], 'token' => $o['token'], 'pay_url' => $url];
}

function api_order_get(string $code): array
{
    $o = order_by_token($code, $_GET['token'] ?? '');
    if ($o['pay_status'] === 'unpaid' && $o['pay_method'] === 'online') {
        recheck_payments('status=\'unknown\' AND order_id=' . $o['id']);
        $o = order_by_id($o['id']);
    }
    return ['order' => orders_out([$o])[0]];
}

function api_order_track(): array
{
    $b = body();
    $code = strtoupper(code_txt($b['code'] ?? '', 12));
    $phone = mobile($b['phone'] ?? '');
    $f = array_filter(['code' => $code === '' ? 'کد سفارش را بنویسید.' : null, 'phone' => $phone ? null : 'شمارهٔ موبایل را کامل بنویسید.']);
    if ($f) {
        fail('validation', 'چند مورد را کامل یا درست کنید.', $f);
    }
    rate('track:' . client_ip(), 12, 300);
    rate('track-phone:' . $phone, 30, 3600);
    $o = one('SELECT * FROM orders WHERE code=? AND phone=?', [$code, $phone]);
    if (!$o) {
        fail('not_found', 'سفارشی با این کد و شماره پیدا نشد. هر دو را دوباره ببینید.');
    }
    return ['order' => orders_out([$o])[0], 'token' => $o['token']];
}

function api_order_pay(string $code): array
{
    $o = order_by_token($code, body()['token'] ?? '');
    if (!can_pay($o)) {
        fail('closed', $o['pay_status'] === 'paid' ? 'این سفارش قبلاً پرداخت شده است.' : 'مهلت پرداخت این سفارش تمام شده است. دوباره سفارش بدهید.');
    }
    return ['pay_url' => payment_url($o, true)];
}

function api_order_card(string $code): array
{
    $b = body();
    $o = order_by_token($code, $b['token'] ?? '');
    $ref = preg_replace('/\s+/', '', code_txt($b['ref'] ?? '', 40));
    $last = preg_replace('/\D/', '', code_txt($b['last4'] ?? ''));
    $f = [];
    if (!preg_match('/^[0-9A-Za-z-]{4,30}$/', $ref)) {
        $f['ref'] = 'شمارهٔ پیگیری را از رسید بانک بنویسید.';
    }
    if (strlen($last) !== 4) {
        $f['last4'] = 'چهار رقم آخر کارت خودتان را بنویسید.';
    }
    if ($f) {
        fail('validation', 'چند مورد را کامل یا درست کنید.', $f);
    }
    $done = q("UPDATE orders SET card_ref=?, card_last4=?, pay_status='review' WHERE id=? AND pay_method='card' AND status='new' AND pay_status IN ('unpaid','review')",
        [$ref, $last, $o['id']])->rowCount();
    if (!$done) {
        fail('closed', 'برای این سفارش دیگر نمی‌شود واریز ثبت کرد.');
    }
    return ['order' => orders_out([order_by_id($o['id'])])[0]];
}

function api_order_cancel(string $code): array
{
    $id = order_by_token($code, body()['token'] ?? '')['id'];
    tx(function () use ($id) {
        $o = order_by_id($id, true);
        if ($o['status'] !== 'new' || $o['pay_status'] === 'paid') {
            fail('closed', 'این سفارش را از اینجا نمی‌شود لغو کرد. لطفاً به مزون پیام بدهید.');
        }
        if ($o['pay_status'] === 'review') {
            update('orders', $id, ['attention' => 'مشتری بعد از ثبت واریز، سفارش را لغو کرد. اگر پول رسیده است آن را برگردانید.']);
        }
        release($id, true);
        set_status($o, 'canceled');
    });
    return ['order' => orders_out([order_by_id($id)])[0]];
}
