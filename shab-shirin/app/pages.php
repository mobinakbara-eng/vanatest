<?php
// پوستهٔ HTML، محتوای قابل خواندن برای موتور جستجو، راه‌اندازی، نقشهٔ سایت
declare(strict_types=1);

function asset(string $file): string
{
    $t = @filemtime(PUBLIC_DIR . "/assets/$file");
    return "/assets/$file" . ($t ? "?v=$t" : '');
}

function data_script(string $attrs, array $data): string
{
    return "<script $attrs>" . json($data) . '</script>';
}

function shop_page(string $path): never
{
    $url = base_url();
    $b = boot();
    $shop = $b['settings']['shop'];
    $name = $shop['name'];
    $cats = array_column($b['categories'], null, 'id');
    $status = 200;
    $index = true;
    $image = null;
    $ld = [];
    $title = $name . ($shop['tagline'] !== '' ? " | {$shop['tagline']}" : '');
    $desc = trim(mb_substr(preg_replace('/\s+/u', ' ', $b['settings']['pages']['about'] ?: $shop['tagline']), 0, 160));
    $crumbs = [[$name, '/']];

    $card = function (array $p): string {
        $old = $p['old_price'] ? ' <s>' . fa($p['old_price']) . '</s>' : '';
        $img = $p['photos'] ? '<img src="' . h($p['photos'][0]['thumb']) . '" alt="" loading="lazy" width="240"> ' : '';
        return '<li><a href="/p/' . h($p['slug']) . '">' . $img . h($p['name']) . '</a> ' . $old . ' ' . fa($p['price']) . ' تومان' . ($p['sold_out'] ? ' (ناموجود)' : '') . '</li>';
    };
    $list = fn(array $ps) => $ps ? '<ul>' . implode('', array_map($card, $ps)) . '</ul>' : '<p>فعلاً لباسی در این بخش نیست.</p>';
    $para = fn(string $t) => implode('', array_map(fn($x) => '<p>' . nl2br(h(trim($x))) . '</p>', array_filter(preg_split('/\n{2,}/', $t), fn($x) => trim($x) !== '')));
    $nav = '<nav><a href="/">' . h($name) . '</a> <a href="/all">همهٔ لباس‌ها</a>'
        . implode('', array_map(fn($c) => ' <a href="/c/' . h($c['slug']) . '">' . h($c['name']) . '</a>', $b['categories'])) . '</nav>';

    if ($path === '/') {
        $html = '<h1>' . h($name) . '</h1><p>' . h($shop['tagline']) . '</p>' . $para($b['settings']['pages']['about']) . '<h2>لباس‌ها</h2>' . $list($b['products']);
        $ld[] = array_filter(['@context' => 'https://schema.org', '@type' => 'ClothingStore', 'name' => $name, 'description' => $desc, 'url' => "$url/",
            'telephone' => $shop['phone'], 'hasMap' => $shop['map_url'], 'currenciesAccepted' => 'IRR',
            'address' => array_filter(['@type' => 'PostalAddress', 'streetAddress' => $shop['address'], 'addressLocality' => 'چالوس', 'addressCountry' => 'IR']),
            'sameAs' => $shop['instagram'] !== '' ? ["https://www.instagram.com/{$shop['instagram']}/"] : null]);
    } elseif ($path === '/all') {
        $title = "همهٔ لباس‌ها | $name";
        $crumbs[] = ['همهٔ لباس‌ها', '/all'];
        $html = '<h1>همهٔ لباس‌ها</h1>' . $list($b['products']);
    } elseif (preg_match('~^/c/([a-z0-9-]+)$~', $path, $m) && ($c = array_column($cats, null, 'slug')[$m[1]] ?? null)) {
        $title = "{$c['name']} | $name";
        $desc = "خرید {$c['name']} از {$name}، {$shop['tagline']}";
        $crumbs[] = [$c['name'], $path];
        $html = '<h1>' . h($c['name']) . '</h1>' . $list(array_values(array_filter($b['products'], fn($p) => $p['cat_id'] === $c['id'])));
    } elseif (preg_match('~^/p/([a-z0-9-]+)$~', $path, $m) && ($p = array_column($b['products'], null, 'slug')[$m[1]] ?? null)) {
        $title = "{$p['name']} | $name";
        $desc = trim(mb_substr(preg_replace('/\s+/u', ' ', $p['desc']) ?: $p['name'], 0, 160));
        $images = array_map(fn($x) => $url . $x['url'], $p['photos']);
        $image = $images[0] ?? null;
        if ($c = $cats[$p['cat_id']] ?? null) {
            $crumbs[] = [$c['name'], "/c/{$c['slug']}"];
        }
        $crumbs[] = [$p['name'], $path];
        $sizes = array_unique(array_column(array_filter($p['variants'], fn($v) => $v['stock'] > 0), 'size'));
        $html = '<h1>' . h($p['name']) . '</h1>'
            . implode('', array_map(fn($x) => '<img src="' . h($x['url']) . '" alt="' . h($p['name']) . '" width="600">', $p['photos']))
            . '<p>' . ($p['old_price'] ? '<s>' . fa($p['old_price']) . '</s> ' : '') . fa($p['price']) . ' تومان</p><p>' . ($p['sold_out'] ? 'ناموجود' : 'سایزهای موجود: ' . h(implode('، ', $sizes))) . '</p>'
            . $para($p['desc']) . '<dl>'
            . implode('', array_map(fn($k, $v) => $v === '' ? '' : "<dt>$k</dt><dd>" . h($v) . '</dd>',
                ['رنگ‌ها', 'جنس', 'نگهداری', 'اندازه'], [implode('، ', array_column($p['colors'], 'name')), $p['fabric'], $p['care'], $p['size_note']])) . '</dl>';
        $ld[] = array_filter(['@context' => 'https://schema.org', '@type' => 'Product', 'name' => $p['name'], 'description' => $p['desc'], 'sku' => $p['slug'],
            'image' => $images, 'material' => $p['fabric'], 'category' => $c['name'] ?? '', 'color' => implode('، ', array_column($p['colors'], 'name')),
            'offers' => ['@type' => 'Offer', 'url' => $url . $path, 'priceCurrency' => 'IRR', 'price' => $p['price'] * 10, 'itemCondition' => 'https://schema.org/NewCondition',
                'availability' => 'https://schema.org/' . ($p['sold_out'] ? 'OutOfStock' : 'InStock'), 'seller' => ['@type' => 'ClothingStore', 'name' => $name]]]);
    } elseif (isset(PAGES[$k = substr($path, 1)])) {
        $title = PAGES[$k] . " | $name";
        $text = $b['settings']['pages'][$k];
        $index = $text !== '';
        $desc = trim(mb_substr(preg_replace('/\s+/u', ' ', $text), 0, 160)) ?: $desc;
        $crumbs[] = [PAGES[$k], $path];
        $html = '<h1>' . PAGES[$k] . '</h1>' . $para($text);
    } elseif (($t = ['/cart' => 'سبد خرید', '/checkout' => 'ثبت سفارش', '/track' => 'پیگیری سفارش'][$path] ?? null) || preg_match('~^/order/[A-Za-z0-9]{4,12}$~', $path)) {
        $title = ($t ?? 'سفارش شما') . " | $name";
        $index = false;
        $html = '<h1>' . ($t ?? 'سفارش شما') . '</h1><noscript><p>برای این بخش، جاوااسکریپت مرورگر باید روشن باشد. می‌توانید با مزون هم تماس بگیرید' . ($shop['phone'] !== '' ? ': ' . h($shop['phone']) : '.') . '</p></noscript>';
    } else {
        $status = 404;
        $index = false;
        $title = "صفحه پیدا نشد | $name";
        $html = '<h1>این صفحه پیدا نشد</h1><p>شاید نشانی عوض شده باشد. <a href="/all">همهٔ لباس‌ها را ببینید</a>.</p>';
    }
    if (count($crumbs) > 1 && $index) {
        $ld[] = ['@context' => 'https://schema.org', '@type' => 'BreadcrumbList', 'itemListElement' => array_map(
            fn($i, $c) => ['@type' => 'ListItem', 'position' => $i + 1, 'name' => $c[0], 'item' => $url . $c[1]], array_keys($crumbs), $crumbs)];
    }

    $private = str_starts_with($path, '/order') || $path === '/checkout';
    if ($private) {
        // فقط دامنه فرستاده می‌شود: نشانی سفارش لو نمی‌رود، ولی درگاه بانک دامنه را می‌بیند (زیبال لازم دارد)
        header('Referrer-Policy: strict-origin');
    }
    $meta = fn($p, $c) => $c === null || $c === '' ? '' : "<meta property=\"$p\" content=\"" . h($c) . '">';
    send($status, 'text/html; charset=utf-8', '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        . '<title>' . h($title) . '</title><meta name="description" content="' . h($desc) . '"><meta name="theme-color" content="#ffffff">'
        . ($index ? '<link rel="canonical" href="' . h($url . $path) . '">' : '<meta name="robots" content="noindex">')
        . $meta('og:type', str_starts_with($path, '/p/') ? 'product' : 'website') . $meta('og:site_name', $name) . $meta('og:locale', 'fa_IR')
        . $meta('og:title', $title) . $meta('og:description', $desc) . ($index ? $meta('og:url', $url . $path) : '') . $meta('og:image', $image)
        . '<link rel="preload" href="/assets/fonts/estedad-arabic.woff2" as="font" type="font/woff2" crossorigin>'
        . '<link rel="stylesheet" href="' . asset('base.css') . '"><link rel="stylesheet" href="' . asset('shop.css') . '">'
        . '<script src="' . asset('api.js') . '" defer></script><script src="' . asset('shop.js') . '" defer></script>'
        . implode('', array_map(fn($x) => data_script('type="application/ld+json"', $x), $ld))
        . data_script('type="application/json" id="boot"', $b)
        . '</head><body><header id="head">' . $nav . '</header><main id="app">' . $html . '</main><footer id="foot"></footer>'
        . '<dialog id="drawer" aria-label="پنجره"></dialog><div id="toast" role="status" aria-live="polite"></div></body></html>', ['Cache-Control' => $private ? 'no-store' : 'no-cache']);
}

function admin_page(): never
{
    send(200, 'text/html; charset=utf-8', '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        . '<title>پرتال | ' . h(settings()['shop']['name']) . '</title><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#ffffff">'
        . '<link rel="stylesheet" href="' . asset('base.css') . '"><link rel="stylesheet" href="' . asset('admin.css') . '">'
        . '<script src="' . asset('api.js') . '" defer></script><script src="' . asset('admin.js') . '" defer></script>'
        . '</head><body><div id="portal" data-auto><noscript>برای پرتال، جاوااسکریپت مرورگر باید روشن باشد.</noscript></div></body></html>');
}

/** صفحهٔ سادهٔ بدون جاوااسکریپت */
function simple_page(string $title, string $html): string
{
    return '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
        . '<title>' . h($title) . '</title><link rel="stylesheet" href="' . asset('base.css') . '"><link rel="stylesheet" href="/setup.css"></head><body><main>' . $html . '</main></body></html>';
}

function setup_css(): never
{
    send(200, 'text/css; charset=utf-8', 'main{max-width:520px;margin:0 auto;padding:40px var(--gutter);display:grid;gap:18px}form{display:grid;gap:18px}.bad{color:var(--accent-deep)}label.pick{display:flex;gap:10px;min-height:44px;align-items:center}',
        ['Cache-Control' => 'no-cache']);
}

function setup_page(): never
{
    $f = [];
    $in = ['key' => '', 'user' => '', 'sample' => '1'];
    setup_key();
    if (method() === 'POST') {
        foreach ($in as $k => $v) {
            $in[$k] = code_txt($_POST[$k] ?? '', 60);
        }
        $in['user'] = strtolower($in['user']);
        $pass = is_string($_POST['pass'] ?? null) ? latin($_POST['pass']) : '';
        try {
            rate('setup:' . client_ip(), 10, 900);
            $key = setup_key();
            if ($key === '' || !hash_equals($key, strtoupper($in['key']))) {
                $f['key'] = 'کلید درست نیست. آن را از فایل data/setup-key.txt روی هاست کپی کنید.';
            } elseif (!($f = check_credentials($in['user'], $pass))) {
                install($in['user'], $pass, $in['sample'] === '1');
                redirect('/admin');
            }
        } catch (ApiError $e) {
            $f['all'] = $e->getMessage();
        }
    }
    $checks = array_filter([
        'PHP 8.1 یا بالاتر' => PHP_VERSION_ID >= 80100, 'افزونهٔ GD با WebP' => function_exists('imagewebp'), 'افزونهٔ exif (جهت درست عکس موبایل)' => function_exists('exif_read_data'),
        'افزونهٔ curl (درگاه پرداخت)' => function_exists('curl_init'), 'اجازهٔ نوشتن در uploads' => is_writable(uploads_dir()),
        'HTTPS' => is_https() || is_test(),
    ], fn($ok) => !$ok);
    $err = fn($k) => isset($f[$k]) ? '<span class="err">' . h($f[$k]) . '</span>' : '';
    $pick = fn($v, $t) => '<label class="pick"><input type="radio" name="sample" value="' . $v . '"' . ($in['sample'] === $v ? ' checked' : '') . "> $t</label>";
    send($f ? 422 : 200, 'text/html; charset=utf-8', simple_page('راه‌اندازی', '<h1>راه‌اندازی فروشگاه</h1>'
        . ($checks ? '<p class="bad">روی این هاست آماده نیست: ' . h(implode('، ', array_keys($checks))) . '</p>' : '')
        . (isset($f['all']) ? '<p class="bad" role="alert">' . h($f['all']) . '</p>' : '')
        . '<form method="post" action="/setup"><label class="field">کلید راه‌اندازی (در فایل data/setup-key.txt)<input name="key" dir="ltr" required autocomplete="off" value="' . h($in['key']) . '">' . $err('key') . '</label>'
        . '<label class="field">نام کاربری<input name="user" dir="ltr" required autocomplete="username" value="' . h($in['user']) . '">' . $err('user') . '</label>'
        . '<label class="field">رمز (دست‌کم ۸ نویسه)<input name="pass" type="password" dir="ltr" required minlength="8" autocomplete="new-password">' . $err('pass') . '</label>'
        . '<div>' . $pick('1', 'با لباس‌های نمونه شروع شود') . $pick('0', 'خالی شروع شود') . '</div><button class="btn">ساختن فروشگاه</button></form>'));
}

function sitemap(): never
{
    $url = base_url();
    $pages = array_filter(settings()['pages'], fn($t) => $t !== '');
    $paths = ['/', '/all', ...array_map(fn($c) => "/c/{$c['slug']}", array_filter(categories(), fn($c) => $c['count'] > 0)),
        ...array_map(fn($p) => "/p/{$p['slug']}", all('SELECT slug FROM products WHERE active=1 AND deleted=0 ORDER BY sort, id')), ...array_map(fn($k) => "/$k", array_keys($pages))];
    send(200, 'application/xml; charset=utf-8', '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        . implode('', array_map(fn($p) => '<url><loc>' . h($url . $p) . '</loc></url>', $paths)) . '</urlset>', ['Cache-Control' => 'no-cache']);
}

function robots(): never
{
    send(200, 'text/plain; charset=utf-8', "User-agent: *\nDisallow: /admin\nDisallow: /api/\nDisallow: /cart\nDisallow: /checkout\nDisallow: /order/\nDisallow: /pay/\nDisallow: /track\n\nSitemap: "
        . base_url() . "/sitemap.xml\n", ['Cache-Control' => 'no-cache']);
}
