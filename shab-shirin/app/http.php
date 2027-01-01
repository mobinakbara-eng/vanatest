<?php
// ورودی، خروجی، خطا، نشست، محدودیت تعداد درخواست
declare(strict_types=1);

const STATUS = ['validation' => 422, 'stock' => 409, 'not_found' => 404, 'auth' => 401, 'csrf' => 403, 'rate' => 429, 'closed' => 403, 'gateway' => 502, 'server' => 500];

final class ApiError extends Exception
{
    public function __construct(public readonly string $kind, string $message, public readonly array $fields = [])
    {
        parent::__construct($message);
    }
}

function fail(string $kind, string $message, array $fields = []): never
{
    throw new ApiError($kind, $message, $fields);
}

function is_test(): bool
{
    return getenv('SHOP_TEST') === '1';
}

function log_line(string $line): void
{
    $f = DATA . '/error.log';
    if (is_file($f) && filesize($f) > 2_000_000) {
        @rename($f, "$f.old");
    }
    @file_put_contents($f, date('c') . ' ' . str_replace(["\r", "\n"], ' ', $line) . "\n", FILE_APPEND | LOCK_EX);
}

function is_https(): bool
{
    return (($_SERVER['HTTPS'] ?? '') !== '' && strtolower($_SERVER['HTTPS']) !== 'off')
        || ($_SERVER['SERVER_PORT'] ?? '') === '443'
        || strtolower($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
}

function base_url(): string
{
    if (defined('SHOP_URL')) {
        return rtrim(SHOP_URL, '/');
    }
    $host = $_SERVER['HTTP_HOST'] ?? 'localhost';
    if (!preg_match('/^[a-z0-9.-]+(:\d{1,5})?$/i', $host)) {
        fail('validation', 'نشانی سایت درست نیست.');
    }
    return (is_https() ? 'https://' : 'http://') . strtolower($host);
}

function client_ip(): string
{
    // پشت CDN می‌توان نام سرآیند قابل اعتماد را در config.php گذاشت، مثلا HTTP_AR_REAL_IP
    $ip = defined('SHOP_IP_HEADER') ? ($_SERVER[SHOP_IP_HEADER] ?? '') : '';
    return filter_var($ip, FILTER_VALIDATE_IP) ? $ip : ($_SERVER['REMOTE_ADDR'] ?? '0.0.0.0');
}

/** کارهایی که بعد از فرستادن پاسخ انجام می‌شوند (پیامک، پیگیری پرداخت). */
function defer(?callable $f = null): array
{
    static $jobs = [];
    if ($f) {
        $jobs[] = $f;
        return [];
    }
    $r = $jobs;
    $jobs = [];
    return $r;
}

function can_finish_early(): bool
{
    return function_exists('fastcgi_finish_request') || function_exists('litespeed_finish_request');
}

function security_headers(): void
{
    header("Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; "
        . "img-src 'self' data: blob: https://trustseal.enamad.ir; connect-src 'self'; font-src 'self'; object-src 'none'; "
        . "base-uri 'none'; form-action 'self'; frame-ancestors 'none'");
    header('X-Content-Type-Options: nosniff');
    header('X-Frame-Options: DENY');
    header('Referrer-Policy: strict-origin-when-cross-origin');
    header('Permissions-Policy: camera=(), microphone=(), geolocation=()');
    if (is_https()) {
        header('Strict-Transport-Security: max-age=15552000');
    }
    header_remove('X-Powered-By');
}

function send(int $status, string $type, string $body, array $headers = []): never
{
    http_response_code($status);
    header("Content-Type: $type");
    $headers += ['Cache-Control' => 'no-store'];
    if ($status === 200 && $headers['Cache-Control'] === 'no-cache') {
        $etag = 'W/"' . substr(sha1($body), 0, 20) . '"';
        header("ETag: $etag");
        if (($_SERVER['HTTP_IF_NONE_MATCH'] ?? '') === $etag) {
            http_response_code(304);
            $body = '';
        }
    }
    foreach ($headers as $k => $v) {
        header("$k: $v");
    }
    if (strlen($body) > 1000 && function_exists('gzencode') && !ini_get('zlib.output_compression')) {
        header('Vary: Accept-Encoding');
        if (preg_match('/\bgzip\b/i', $_SERVER['HTTP_ACCEPT_ENCODING'] ?? '')) {
            header('Content-Encoding: gzip');
            $body = gzencode($body, 6);
        }
    }
    echo $body;
    if (function_exists('fastcgi_finish_request')) {
        fastcgi_finish_request();
    } elseif (function_exists('litespeed_finish_request')) {
        litespeed_finish_request();
    }
    foreach (defer() as $job) {
        try {
            $job();
        } catch (Throwable $e) {
            log_line('deferred: ' . $e->getMessage());
        }
    }
    exit;
}

function json(mixed $v): string
{
    return json_encode($v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG | JSON_HEX_AMP | JSON_THROW_ON_ERROR | JSON_INVALID_UTF8_SUBSTITUTE);
}

function send_json(mixed $data, int $status = 200, array $headers = []): never
{
    send($status, 'application/json; charset=utf-8', json($data), $headers);
}

function redirect(string $to, int $status = 303): never
{
    send($status, 'text/html; charset=utf-8', '', ['Location' => $to]);
}

/** بدنهٔ JSON درخواست */
function body(): array
{
    static $b = null;
    if ($b === null) {
        $raw = (string) file_get_contents('php://input', false, null, 0, 500_001);
        if (strlen($raw) > 500_000) {
            fail('validation', 'حجم اطلاعات بیش از اندازه است.');
        }
        $b = $raw === '' ? [] : json_decode($raw, true, 20);
        if (!is_array($b)) {
            fail('validation', 'اطلاعات فرستاده‌شده درست نیست. صفحه را تازه کنید.');
        }
    }
    return $b;
}

// ---- پاک‌سازی ورودی ----

/** اعداد فارسی و عربی به لاتین؛ فقط برای فیلدهای عددی و کدها */
function latin(string $s): string
{
    return strtr($s, ['۰' => '0', '۱' => '1', '۲' => '2', '۳' => '3', '۴' => '4', '۵' => '5', '۶' => '6', '۷' => '7', '۸' => '8', '۹' => '9',
        '٠' => '0', '١' => '1', '٢' => '2', '٣' => '3', '٤' => '4', '٥' => '5', '٦' => '6', '٧' => '7', '٨' => '8', '٩' => '9']);
}

/** متن معمولی: ي و ك عربی یکدست می‌شود، نویسه‌های کنترلی حذف می‌شود */
function txt(mixed $v, int $max = 200, bool $lines = false): string
{
    if (!is_string($v) && !is_int($v)) {
        return '';
    }
    $v = mb_scrub((string) $v, 'UTF-8');
    $v = strtr($v, ['ي' => 'ی', 'ى' => 'ی', 'ك' => 'ک', "\r\n" => "\n", "\r" => "\n"]);
    $v = preg_replace($lines ? '/[\x00-\x09\x0B-\x1F\x7F]/' : '/[\x00-\x1F\x7F]+/', ' ', $v);
    return mb_substr(trim($v), 0, $max);
}

/** متن کوتاه عددی یا کد: اعداد لاتین */
function code_txt(mixed $v, int $max = 80): string
{
    return latin(txt($v, $max));
}

/** عدد صحیح نامنفی یا null */
function num(mixed $v, int $max = 100_000_000_000): ?int
{
    if (is_float($v) && floor($v) === $v) {
        $v = (int) $v;
    }
    if (is_string($v)) {
        $v = preg_replace('/[\s,٬،]+/u', '', latin($v));
        $v = preg_match('/^\d{1,12}$/', (string) $v) ? (int) $v : null;
    }
    return is_int($v) && $v >= 0 && $v <= $max ? $v : null;
}

function mobile(mixed $v): ?string
{
    $d = preg_replace('/\D+/', '', code_txt($v, 40));
    $d = preg_replace('/^(0098|98|0)?(9\d{9})$/', '0$2', $d);
    return preg_match('/^09\d{9}$/', $d) ? $d : null;
}

function slug_ok(string $s): bool
{
    return (bool) preg_match('/^[a-z0-9]+(-[a-z0-9]+)*$/', $s) && strlen($s) <= 80;
}

function h(mixed $s): string
{
    return htmlspecialchars((string) $s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

// ---- محدودیت تعداد ----

/** یک بار می‌شمارد و اگر از حد گذشته باشد خطا می‌دهد. اول می‌شمارد، بعد می‌سنجد تا درخواست‌های موازی فرار نکنند. */
function rate(string $bucket, int $max, int $window, string $message = 'تعداد درخواست‌ها زیاد است. چند دقیقه صبر کنید و دوباره امتحان کنید.'): void
{
    $bucket = strlen($bucket) > 110 ? sha1($bucket) : $bucket;
    if (random_int(1, 50) === 1) {
        q('DELETE FROM hits WHERE at<?', [time() - 86400]);
    }
    insert('hits', ['bucket' => $bucket, 'at' => time()]);
    if ((int) val('SELECT COUNT(*) FROM hits WHERE bucket=? AND at>?', [$bucket, time() - $window]) > $max) {
        fail('rate', $message);
    }
}

// ---- نشست مدیر ----

const SESSION_DAYS = 14;

function session_open(): void
{
    if (session_status() === PHP_SESSION_ACTIVE) {
        return;
    }
    $dir = DATA . '/sessions';
    is_dir($dir) || mkdir($dir, 0700, true);
    session_name('shab_admin');
    session_start([
        'save_path' => $dir, 'use_strict_mode' => 1, 'use_only_cookies' => 1, 'use_trans_sid' => 0,
        'gc_maxlifetime' => SESSION_DAYS * 86400, 'gc_probability' => 1, 'gc_divisor' => 100, 'cache_limiter' => '',
        'cookie_lifetime' => SESSION_DAYS * 86400, 'cookie_path' => '/', 'cookie_httponly' => 1, 'cookie_samesite' => 'Lax', 'cookie_secure' => is_https() ? 1 : 0,
    ]);
}

/** مدیر فعلی یا خطای ۴۰۱. برای هر چیز جز GET سرآیند X-CSRF لازم است. */
function require_admin(): array
{
    $admin = null;
    if (isset($_COOKIE['shab_admin'])) {
        session_open();
        $s = $_SESSION;
        session_write_close();
        $row = isset($s['uid']) ? one('SELECT * FROM admins WHERE id=?', [$s['uid']]) : null;
        // با عوض شدن رمز، نشست‌های قدیمی از کار می‌افتند
        if ($row && hash_equals($s['pv'] ?? '', sha1($row['pass']))) {
            $admin = ['id' => $row['id'], 'user' => $row['user'], 'pass' => $row['pass'], 'csrf' => $s['csrf']];
        }
    }
    if (!$admin) {
        fail('auth', 'لطفاً وارد پرتال شوید.');
    }
    if (method() !== 'GET' && !hash_equals($admin['csrf'], (string) ($_SERVER['HTTP_X_CSRF'] ?? ''))) {
        fail('csrf', 'نشست شما تازه نیست. صفحه را تازه کنید و دوباره امتحان کنید.');
    }
    return $admin;
}

function session_login(array $admin): array
{
    session_open();
    session_regenerate_id(true);
    $_SESSION = ['uid' => $admin['id'], 'pv' => sha1($admin['pass']), 'csrf' => bin2hex(random_bytes(24))];
    session_write_close();
    return ['csrf' => $_SESSION['csrf'], 'user' => $admin['user']];
}

function method(): string
{
    $m = $_SERVER['REQUEST_METHOD'] ?? 'GET';
    if ($m === 'POST' && in_array($o = strtoupper($_SERVER['HTTP_X_HTTP_METHOD_OVERRIDE'] ?? ''), ['PUT', 'DELETE'], true)) {
        return $o; // بعضی هاست‌ها PUT و DELETE را می‌بندند
    }
    return $m === 'HEAD' ? 'GET' : $m;
}

/** درخواست خارجی JSON. null یعنی پاسخ قابل فهمی نرسید. */
function http_post(string $url, array $data, int $timeout = 12, bool $form = false): ?array
{
    $c = curl_init($url);
    curl_setopt_array($c, [
        CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => false,
        CURLOPT_CONNECTTIMEOUT => min(6, $timeout), CURLOPT_TIMEOUT => $timeout,
        CURLOPT_SSL_VERIFYPEER => true, CURLOPT_SSL_VERIFYHOST => 2, CURLOPT_PROTOCOLS => CURLPROTO_HTTPS,
        CURLOPT_POSTFIELDS => $form ? http_build_query($data) : json_encode($data, JSON_UNESCAPED_UNICODE),
        CURLOPT_HTTPHEADER => $form ? ['Accept: application/json'] : ['Content-Type: application/json', 'Accept: application/json'],
    ]);
    $raw = curl_exec($c);
    if ($raw === false) {
        log_line('http ' . parse_url($url, PHP_URL_HOST) . ' curl error ' . curl_errno($c));
        return null;
    }
    $j = json_decode($raw, true);
    if (!is_array($j)) {
        log_line('http ' . parse_url($url, PHP_URL_HOST) . ' non-json, status ' . curl_getinfo($c, CURLINFO_RESPONSE_CODE));
        return null;
    }
    return $j;
}
