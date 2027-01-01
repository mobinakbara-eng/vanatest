<?php
// تنظیمات، کاتالوگ و دادهٔ نمونه
declare(strict_types=1);

const SHOP_FIELDS = ['name', 'tagline', 'phone', 'whatsapp', 'instagram', 'address', 'hours', 'map_url', 'enamad_id', 'enamad_code'];
const PAGES = ['about' => 'دربارهٔ ما', 'returns' => 'تعویض و بازگشت', 'sizeguide' => 'راهنمای سایز', 'privacy' => 'حریم خصوصی'];
const PAY_METHODS = ['online', 'card', 'cod'];

function default_settings(): array
{
    return [
        'shop' => ['name' => 'شب شیرین', 'tagline' => 'مزون لباس زنانه در چالوس'] + array_fill_keys(SHOP_FIELDS, ''),
        'shipping' => [
            ['id' => 'post', 'name' => 'پست پیشتاز', 'note' => '', 'price' => 90000, 'pay_on_delivery' => false, 'needs_address' => true],
            ['id' => 'pickup', 'name' => 'تحویل در مزون', 'note' => 'با هماهنگی قبلی', 'price' => 0, 'pay_on_delivery' => false, 'needs_address' => false],
        ],
        'free_ship_over' => null,
        'pay' => ['online' => true, 'card' => false, 'cod' => false],
        'card' => ['number' => '', 'holder' => '', 'bank' => ''],
        'return_days' => 7,
        'pages' => ['about' => '', 'returns' => '', 'privacy' => '', 'sizeguide' => ''],
        'gateway' => ['driver' => 'zarinpal', 'sandbox' => false, 'merchants' => []],
        'sms' => ['enabled' => false, 'key' => '', 'sender' => ''],
    ];
}

/** همهٔ تنظیمات، همراه با کلیدهای محرمانه. این آرایه هرگز مستقیم به مرورگر نمی‌رود. */
function settings(bool $fresh = false): array
{
    static $s = null;
    if ($s === null || $fresh) {
        $s = default_settings();
        foreach (all('SELECT k, v FROM settings') as $r) {
            if (array_key_exists($r['k'], $s)) {
                $v = json_decode($r['v'], true);
                $s[$r['k']] = is_array($v) && is_array($s[$r['k']]) && $r['k'] !== 'shipping' ? $v + $s[$r['k']] : $v;
            }
        }
    }
    return $s;
}

function setting_put(string $k, mixed $v): void
{
    tx(function () use ($k, $v) {
        q('DELETE FROM settings WHERE k=?', [$k]);
        insert('settings', ['k' => $k, 'v' => json($v)]);
    });
}

function installed(): bool
{
    return (bool) val("SELECT v FROM settings WHERE k='installed'");
}

function can_pay_online(): bool
{
    $g = settings()['gateway'];
    return is_test() || !empty($g['merchants'][$g['driver']]) || ($g['driver'] === 'zibal' && $g['sandbox']);
}

/** روش‌هایی که روشن‌اند و واقعاً کار می‌کنند */
function pay_methods(): array
{
    $s = settings();
    $all = [
        'online' => ['id' => 'online', 'name' => 'پرداخت آنلاین', 'note' => 'با همهٔ کارت‌های بانکی'],
        'card' => ['id' => 'card', 'name' => 'کارت به کارت', 'note' => 'بعد از واریز، شمارهٔ پیگیری را ثبت می‌کنید'],
        'cod' => ['id' => 'cod', 'name' => 'پرداخت هنگام تحویل', 'note' => 'مبلغ را موقع گرفتن بسته می‌پردازید'],
    ];
    return array_values(array_filter($all, fn($p) => !empty($s['pay'][$p['id']])
        && ($p['id'] !== 'online' || can_pay_online()) && ($p['id'] !== 'card' || $s['card']['number'] !== '')));
}

function public_settings(): array
{
    $s = settings();
    return ['shop' => $s['shop'], 'shipping' => $s['shipping'], 'free_ship_over' => $s['free_ship_over'] ?: null, 'pay' => pay_methods(),
        'card' => null, 'return_days' => $s['return_days'], 'pages' => $s['pages']];
}

// ---- کاتالوگ ----

function photo_out(array $p): array
{
    return ['id' => $p['id'], 'url' => "/uploads/{$p['file']}-1200.webp", 'thumb' => "/uploads/{$p['file']}-480.webp"];
}

/** $where فقط از خود کد می‌آید. */
function products(string $where = 'active=1 AND deleted=0', array $args = [], bool $admin = false): array
{
    $rows = all("SELECT * FROM products WHERE $where ORDER BY sort, id", $args);
    if (!$rows) {
        return [];
    }
    $ids = implode(',', array_map('intval', array_column($rows, 'id')));
    $variants = $photos = [];
    foreach (all("SELECT * FROM variants WHERE gone=0 AND product_id IN ($ids) ORDER BY sort, id") as $v) {
        $variants[$v['product_id']][] = ['id' => $v['id'], 'color' => $v['color'], 'size' => $v['size'], 'stock' => $admin ? $v['stock'] : min(5, $v['stock'])];
    }
    foreach (all("SELECT * FROM photos WHERE product_id IN ($ids) ORDER BY sort, id") as $p) {
        $photos[$p['product_id']][] = photo_out($p);
    }
    return array_map(function ($p) use ($variants, $photos, $admin) {
        $vs = $variants[$p['id']] ?? [];
        return [
            'id' => $p['id'], 'slug' => $p['slug'], 'name' => $p['name'], 'cat_id' => $p['cat_id'], 'desc' => $p['descr'], 'fabric' => $p['fabric'],
            'care' => $p['care'], 'size_note' => $p['size_note'], 'price' => $p['price'], 'old_price' => $p['old_price'], 'tone' => $p['tone'],
            'photos' => $photos[$p['id']] ?? [], 'colors' => json_decode($p['colors'], true) ?: [], 'variants' => $vs,
            'sold_out' => array_sum(array_column($vs, 'stock')) === 0, 'created' => $p['created'], 'featured' => (bool) $p['featured'], 'sort' => $p['sort'],
        ] + ($admin ? ['active' => (bool) $p['active']] : []);
    }, $rows);
}

function categories(bool $admin = false): array
{
    return all('SELECT c.id, c.slug, c.name, (SELECT COUNT(*) FROM products p WHERE p.cat_id=c.id AND p.deleted=0' . ($admin ? '' : ' AND p.active=1')
        . ') AS count FROM categories c ORDER BY c.sort, c.id');
}

function boot(): array
{
    return ['settings' => public_settings(), 'categories' => categories(), 'products' => products()];
}

function new_slug(string $text, string $prefix, string $table): string
{
    $base = trim(preg_replace('/[^a-z0-9]+/', '-', strtolower(latin($text))), '-');
    $base = trim(substr($base, 0, 50), '-');
    if (!preg_match('/[a-z]/', $base)) {
        $base = $prefix . '-' . random_text(5, 'abcdefghjkmnpqrstuvwxyz23456789');
    }
    for ($slug = $base, $n = 2; val("SELECT 1 FROM $table WHERE slug=?", [$slug]); $n++) {
        $slug = "$base-$n";
    }
    return $slug;
}

function random_text(int $len, string $abc): string
{
    for ($s = ''; strlen($s) < $len;) {
        $s .= $abc[random_int(0, strlen($abc) - 1)];
    }
    return $s;
}

// ---- راه‌اندازی ----

/** ساخت اولین مدیر و قفل همیشگیِ /setup. با $sample دادهٔ نمونهٔ demo/seed.json هم وارد می‌شود. */
function install(string $user, string $pass, bool $sample): void
{
    $file = ROOT . '/demo/seed.json';
    $seed = is_file($file) ? json_decode((string) file_get_contents($file), true) : null;
    if ($sample && !$seed) {
        fail('validation', 'فایل demo/seed.json روی هاست نیست. آن را بارگذاری کنید یا «خالی» را انتخاب کنید.');
    }
    tx(function () use ($user, $pass, $sample, $seed) {
        try {
            insert('settings', ['k' => 'installed', 'v' => (string) time()]); // کلید یکتا: فقط یک نفر می‌تواند نصب کند
        } catch (PDOException) {
            fail('closed', 'سایت قبلاً راه‌اندازی شده است.');
        }
        insert('admins', ['user' => $user, 'pass' => password_hash($pass, PASSWORD_DEFAULT), 'created' => time()]);
        foreach (array_intersect_key($seed['settings'] ?? [], default_settings()) as $k => $v) {
            setting_put($k, $v);
        }
        if (!$sample) {
            return;
        }
        $cats = [];
        foreach ($seed['categories'] as $i => $c) {
            $cats[$c['slug']] = insert('categories', ['slug' => $c['slug'], 'name' => $c['name'], 'sort' => $i]);
        }
        $n = count($seed['products']);
        foreach ($seed['products'] as $i => $p) {
            $id = insert('products', ['slug' => $p['slug'], 'name' => $p['name'], 'cat_id' => $cats[$p['cat']], 'descr' => $p['desc'], 'fabric' => $p['fabric'],
                'care' => $p['care'], 'size_note' => $p['size_note'], 'price' => $p['price'], 'old_price' => $p['old_price'], 'tone' => $p['tone'],
                'colors' => json($p['colors']), 'featured' => $p['featured'], 'sort' => $i, 'created' => time() - ($n - $i) * 60]);
            foreach ($p['variants'] as $j => $v) {
                insert('variants', ['product_id' => $id, 'color' => $v['color'], 'size' => $v['size'], 'stock' => $v['stock'], 'sort' => $j]);
            }
        }
        foreach ($seed['coupons'] ?? [] as $c) {
            insert('coupons', array_intersect_key($c, array_flip(['code', 'type', 'value', 'min', 'max_uses', 'expires', 'active'])));
        }
    });
    settings(true);
    @unlink(DATA . '/setup-key.txt');
}

/** کلید راه‌اندازی؛ بار اول ساخته و در data/setup-key.txt نوشته می‌شود. */
function setup_key(): string
{
    $f = DATA . '/setup-key.txt';
    if (!is_file($f)) {
        $h = @fopen($f, 'x');
        if ($h) {
            @chmod($f, 0600);
            fwrite($h, random_text(16, 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789') . "\n");
            fclose($h);
        }
    }
    return trim((string) @file_get_contents($f));
}

function check_credentials(string $user, string $pass): array
{
    $f = [];
    if (!preg_match('/^[a-z0-9._-]{3,40}$/', $user)) {
        $f['user'] = 'نام کاربری با حروف انگلیسی کوچک و عدد، دست‌کم ۳ نویسه.';
    }
    if (mb_strlen($pass) < 8) {
        $f['pass'] = 'رمز دست‌کم ۸ نویسه داشته باشد.';
    } elseif (strlen($pass) > 72) {
        $f['pass'] = 'رمز کوتاه‌تری انتخاب کنید.'; // bcrypt بعد از ۷۲ بایت را نمی‌بیند
    }
    return $f;
}
