<?php
// ورودی سایت. پوشه‌های app و data را پیدا می‌کند و بقیه را به app/router.php می‌سپارد.
declare(strict_types=1);

define('PUBLIC_DIR', __DIR__);

// سرور آزمایشی PHP: فایل‌های موجود را خودش بدهد
if (PHP_SAPI === 'cli-server') {
    $f = rawurldecode((string) parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH));
    if (preg_match('~^/(assets|uploads)/[A-Za-z0-9_./-]+\.(css|js|woff2|webp|svg|png|jpg|ico)$~', $f) && !str_contains($f, '..') && is_file(__DIR__ . $f)) {
        return false;
    }
}

// config.php اختیاری است: SHOP_ROOT (جای app و data)، SHOP_DB_DSN و SHOP_DB_USER و SHOP_DB_PASS برای MySQL، SHOP_URL
if (is_file(__DIR__ . '/config.php')) {
    require __DIR__ . '/config.php';
}
define('ROOT', defined('SHOP_ROOT') ? rtrim(SHOP_ROOT, '/') : (is_dir(dirname(__DIR__) . '/app') ? dirname(__DIR__) : __DIR__));
if (ROOT !== __DIR__ && is_file(ROOT . '/config.php')) {
    require ROOT . '/config.php';
}
define('DATA', defined('SHOP_DATA') ? rtrim(SHOP_DATA, '/') : ROOT . '/data');

if (!is_file(ROOT . '/app/router.php')) {
    http_response_code(500);
    exit('app/ not found. Set SHOP_ROOT in config.php.');
}
require ROOT . '/app/router.php';
run();
