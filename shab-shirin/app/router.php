<?php
// مسیرها و مدیریت خطا
declare(strict_types=1);

foreach (['db', 'http', 'shop', 'orders', 'payments', 'sms', 'photos', 'admin', 'pages'] as $f) {
    require __DIR__ . "/$f.php";
}

const PUBLIC_API = [
    'GET boot' => 'boot', 'POST cart/quote' => 'api_quote', 'POST orders' => 'api_order_create', 'POST orders/track' => 'api_order_track',
    'GET orders/{code}' => 'api_order_get', 'POST orders/{code}/pay' => 'api_order_pay', 'POST orders/{code}/card' => 'api_order_card',
    'POST orders/{code}/cancel' => 'api_order_cancel', 'POST admin/login' => 'api_login', 'POST admin/logout' => 'api_logout',
];
/** همهٔ این‌ها از require_admin می‌گذرند. ورودی اول: مدیر، بعد شناسه */
const ADMIN_API = [
    'GET me' => 'admin_me', 'POST password' => 'admin_password', 'GET summary' => 'admin_summary',
    'GET products' => 'admin_products', 'POST products' => 'admin_product_create', 'PUT products/order' => 'admin_products_order',
    'PUT products/{id}' => 'admin_product_update', 'DELETE products/{id}' => 'admin_product_delete', 'POST products/{id}/restore' => 'admin_product_restore',
    'POST products/{id}/photos' => 'admin_photo_add', 'PUT products/{id}/photos' => 'admin_photos_order', 'DELETE photos/{id}' => 'admin_photo_delete',
    'GET categories' => 'admin_categories', 'POST categories' => 'admin_category_create', 'PUT categories/order' => 'admin_categories_order',
    'PUT categories/{id}' => 'admin_category_update', 'DELETE categories/{id}' => 'admin_category_delete',
    'GET orders' => 'admin_orders', 'GET orders/{id}' => 'admin_order_get', 'PUT orders/{id}' => 'admin_order_update',
    'GET coupons' => 'admin_coupons', 'POST coupons' => 'admin_coupon_create', 'PUT coupons/{id}' => 'admin_coupon_update', 'DELETE coupons/{id}' => 'admin_coupon_delete',
    'GET settings' => 'admin_settings', 'PUT settings' => 'admin_settings_update',
];

/** @return array{0:string,1:array}|null */
function match_route(array $table, string $path): ?array
{
    $key = method() . ' ' . $path;
    if (isset($table[$key])) {
        return [$table[$key], []];
    }
    foreach ($table as $pattern => $fn) {
        if (str_contains($pattern, '{') && preg_match('~^' . strtr($pattern, ['{id}' => '(\d{1,9})', '{code}' => '([A-Za-z0-9]{4,12})']) . '$~', $key, $m)) {
            return [$fn, str_contains($pattern, '{id}') ? [(int) $m[1]] : [$m[1]]];
        }
    }
    return null;
}

function run_api(string $path): never
{
    if (method() !== 'GET' && ($origin = $_SERVER['HTTP_ORIGIN'] ?? '') !== '') {
        $host = parse_url($origin, PHP_URL_HOST) . (($port = parse_url($origin, PHP_URL_PORT)) ? ":$port" : '');
        if (strcasecmp($host, $_SERVER['HTTP_HOST'] ?? '') !== 0 && $origin !== (defined('SHOP_URL') ? rtrim(SHOP_URL, '/') : null)) {
            fail('csrf', 'این درخواست از سایت ما نیامده است.');
        }
    }
    if (!installed()) {
        fail('closed', 'فروشگاه هنوز راه‌اندازی نشده است.');
    }
    sweep();
    if ($r = match_route(PUBLIC_API, $path)) {
        [$fn, $args] = $r;
    } elseif (str_starts_with($path, 'admin/')) {
        $admin = require_admin(); // قبل از جستجوی مسیر، تا غریبه حتی وجود مسیر را نفهمد
        [$fn, $args] = match_route(ADMIN_API, substr($path, 6)) ?? fail('not_found', 'این نشانی پیدا نشد.');
        array_unshift($args, $admin);
    } else {
        fail('not_found', 'این نشانی پیدا نشد.');
    }
    send_json($fn(...$args), 200, $path === 'boot' ? ['Cache-Control' => 'no-cache'] : []);
}

function run(): never
{
    ini_set('display_errors', '0');
    set_error_handler(function (int $no, string $msg, string $file, int $line): bool {
        if (error_reporting() & $no) {
            log_line("php: $msg at " . basename($file) . ":$line");
        }
        return true;
    });
    security_headers();
    $path = rawurldecode(parse_url('http://x' . ($_SERVER['REQUEST_URI'] ?? '/'), PHP_URL_PATH) ?: '/');
    $api = str_starts_with($path, '/api/');
    try {
        prepare_data_dir();
        if ($api) {
            run_api(substr($path, 5));
        }
        if ($path === '/setup.css') {
            setup_css();
        }
        if (!installed()) {
            $path === '/setup' ? setup_page() : redirect('/setup', 302);
        }
        sweep();
        match ($path) {
            '/admin' => admin_page(),
            '/pay/callback' => pay_callback(),
            '/pay/fake' => fake_bank(),
            '/sitemap.xml' => sitemap(),
            '/robots.txt' => robots(),
            default => null,
        };
        if ($path !== '/' && str_ends_with($path, '/') && preg_match('~^(/[A-Za-z0-9-]+)+/$~', $path)) {
            redirect(rtrim($path, '/'), 301);
        }
        shop_page($path);
    } catch (ApiError $e) {
        $status = STATUS[$e->kind];
        if ($api) {
            send_json(['error' => ['code' => $e->kind, 'message' => $e->getMessage()] + ($e->fields ? ['fields' => (object) $e->fields] : [])], $status);
        }
        send($status, 'text/html; charset=utf-8', simple_page('خطا', '<h1>' . h($e->getMessage()) . '</h1><p><a class="btn" href="/">صفحهٔ اصلی</a></p>'));
    } catch (Throwable $e) {
        log_line(get_class($e) . ': ' . $e->getMessage() . ' at ' . basename($e->getFile()) . ':' . $e->getLine());
        $m = 'مشکلی پیش آمد. چند لحظه بعد دوباره امتحان کنید.';
        if ($api) {
            send_json(['error' => ['code' => 'server', 'message' => $m]], 500);
        }
        send(500, 'text/html; charset=utf-8', simple_page('خطا', "<h1>$m</h1>"));
    }
}

/** پوشهٔ data باید نوشتنی و از بیرون بسته باشد. */
function prepare_data_dir(): void
{
    if (!is_dir(DATA)) {
        @mkdir(DATA, 0750, true);
    }
    if (!is_writable(DATA)) {
        throw new RuntimeException('data dir is not writable');
    }
    if (!is_file(DATA . '/.htaccess')) {
        file_put_contents(DATA . '/.htaccess', "Require all denied\n");
    }
}
