<?php
// درگاه‌های پرداخت. مبلغ در سایت تومان است و فقط همین‌جا به ریال تبدیل می‌شود.
declare(strict_types=1);

interface Gateway
{
    /** شروع پرداخت. خروجی: شناسهٔ پرداخت نزد درگاه. خطا: GatewayError */
    public function request(int $rial, array $order, string $callback): string;

    /** نشانی صفحهٔ بانک */
    public function url(string $authority): string;

    /**
     * تأیید سرور به سرور. state:
     *   paid     پول گرفته شده (یا قبلاً تأیید شده)
     *   failed   درگاه صریحاً گفته پرداخت نشده است
     *   unknown  پاسخ نرسید یا معلوم نیست؛ بعداً دوباره پرسیده می‌شود
     *   mismatch مبلغ یا سفارش با پاسخ درگاه نمی‌خواند
     * @return array{state:string, ref?:string, pan?:string, note:string}
     */
    public function verify(string $authority, int $rial, string $orderCode): array;
}

final class GatewayError extends Exception
{
}

final class Zarinpal implements Gateway
{
    public function __construct(private readonly string $merchant, private readonly bool $sandbox)
    {
    }

    private function host(): string
    {
        return $this->sandbox ? 'https://sandbox.zarinpal.com' : 'https://payment.zarinpal.com';
    }

    /** data و errors گاهی آرایهٔ خالی هستند */
    private function post(string $path, array $data): array
    {
        $r = http_post($this->host() . "/pg/v4/payment/$path.json", ['merchant_id' => strtolower($this->merchant)] + $data);
        $d = is_array($r['data'] ?? null) ? $r['data'] : [];
        $e = is_array($r['errors'] ?? null) ? $r['errors'] : [];
        return $d + ['code' => $e['code'] ?? null];
    }

    public function request(int $rial, array $order, string $callback): string
    {
        $d = $this->post('request', ['amount' => $rial, 'currency' => 'IRR', 'callback_url' => $callback, 'description' => "سفارش {$order['code']}",
            'metadata' => ['mobile' => $order['phone'], 'order_id' => $order['code']]]);
        if ((int) $d['code'] !== 100 || !is_string($d['authority'] ?? null) || $d['authority'] === '') {
            throw new GatewayError('request code=' . var_export($d['code'], true));
        }
        return $d['authority'];
    }

    public function url(string $authority): string
    {
        return $this->host() . '/pg/StartPay/' . rawurlencode($authority);
    }

    public function verify(string $authority, int $rial, string $orderCode): array
    {
        $d = $this->post('verify', ['amount' => $rial, 'authority' => $authority]);
        $code = (int) $d['code'];
        return [
            'state' => match ($code) { 100, 101 => 'paid', -51, -53, -54 => 'failed', -50 => 'mismatch', default => 'unknown' },
            'ref' => (string) ($d['ref_id'] ?? ''), 'pan' => (string) ($d['card_pan'] ?? ''), 'note' => "verify code=$code",
        ];
    }
}

final class Zibal implements Gateway
{
    private const HOST = 'https://gateway.zibal.ir';

    public function __construct(private readonly string $merchant, private readonly bool $sandbox)
    {
    }

    private function post(string $path, array $data): array
    {
        return http_post(self::HOST . "/v1/$path", ['merchant' => $this->sandbox ? 'zibal' : $this->merchant] + $data) ?? [];
    }

    public function request(int $rial, array $order, string $callback): string
    {
        $r = $this->post('request', ['amount' => $rial, 'callbackUrl' => $callback, 'orderId' => $order['code'], 'mobile' => $order['phone'], 'description' => "سفارش {$order['code']}"]);
        $id = (string) ($r['trackId'] ?? '');
        if ((int) ($r['result'] ?? 0) !== 100 || !ctype_digit($id)) {
            throw new GatewayError('request result=' . (int) ($r['result'] ?? 0));
        }
        return $id;
    }

    public function url(string $authority): string
    {
        return self::HOST . '/start/' . rawurlencode($authority);
    }

    public function verify(string $authority, int $rial, string $orderCode): array
    {
        $r = $this->post('verify', ['trackId' => (int) $authority]);
        $result = (int) ($r['result'] ?? 0);
        $note = "verify result=$result";
        if (in_array($result, [202, 203], true)) {
            return ['state' => 'failed', 'note' => $note];
        }
        if ($result === 201) { // قبلاً تأیید شده؛ جزئیات را جدا می‌پرسیم
            $r = $this->post('inquiry', ['trackId' => (int) $authority]);
            $note .= ' inquiry result=' . (int) ($r['result'] ?? 0) . ' status=' . (int) ($r['status'] ?? 0);
        }
        if (!in_array($result, [100, 201], true) || (int) ($r['result'] ?? 0) !== 100 || (int) ($r['status'] ?? 0) !== 1) {
            return ['state' => 'unknown', 'note' => $note];
        }
        $same = (int) ($r['amount'] ?? 0) === $rial && (!isset($r['orderId']) || (string) $r['orderId'] === $orderCode);
        return ['state' => $same ? 'paid' : 'mismatch', 'ref' => (string) ($r['refNumber'] ?? ''), 'pan' => (string) ($r['cardNumber'] ?? ''), 'note' => $note];
    }
}

/** درگاه ساختگی برای آزمون؛ فقط با SHOP_TEST=1. وضعیت «بانک» در data/fake نگه‌داری می‌شود. */
final class FakeGateway implements Gateway
{
    public static function file(string $authority): string
    {
        $dir = DATA . '/fake';
        is_dir($dir) || @mkdir($dir);
        return $dir . '/' . preg_replace('/\W/', '', $authority) . '.json';
    }

    private static function down(): bool
    {
        return is_file(DATA . '/fake/down');
    }

    public function request(int $rial, array $order, string $callback): string
    {
        $a = 'FAKE' . bin2hex(random_bytes(12));
        $f = self::file($a);
        if (self::down()) {
            throw new GatewayError('down');
        }
        file_put_contents($f, json(['amount' => $rial, 'paid' => false]));
        return $a;
    }

    public function url(string $authority): string
    {
        return base_url() . "/pay/fake?authority=$authority";
    }

    public function verify(string $authority, int $rial, string $orderCode): array
    {
        $f = self::file($authority);
        $s = is_file($f) && !self::down() ? json_decode(file_get_contents($f), true) : null;
        return match (true) {
            !$s => ['state' => 'unknown', 'note' => 'down'],
            !$s['paid'] => ['state' => 'failed', 'note' => 'not paid'],
            $s['amount'] !== $rial => ['state' => 'mismatch', 'note' => 'amount'],
            default => ['state' => 'paid', 'ref' => '1' . substr(preg_replace('/\D/', '', $authority) . '00000000', 0, 8), 'pan' => '603799******0000', 'note' => 'ok'],
        };
    }
}

function gateway(string $driver, bool $sandbox): Gateway
{
    $merchant = settings()['gateway']['merchants'][$driver] ?? '';
    return match (true) {
        $driver === 'fake' && is_test() => new FakeGateway(),
        $driver === 'zarinpal' && $merchant !== '' => new Zarinpal($merchant, $sandbox),
        $driver === 'zibal' && ($merchant !== '' || $sandbox) => new Zibal($merchant, $sandbox),
        default => throw new GatewayError("driver $driver is not configured"),
    };
}

function payment_log(int $id, string $line, array $set = []): void
{
    $old = (string) val('SELECT log FROM payments WHERE id=?', [$id]);
    update('payments', $id, ['log' => substr($old . date('Y-m-d H:i:s ') . $line . "\n", -4000), 'updated' => time()] + $set);
}

/** نشانی بانک برای سفارش. اگر $fresh نباشد، پرداختِ بازِ قبلی دوباره استفاده می‌شود. */
function payment_url(array $o, bool $fresh = false): string
{
    if (!$fresh) {
        $p = one("SELECT * FROM payments WHERE order_id=? AND status='pending' AND created>? ORDER BY id DESC LIMIT 1", [$o['id'], time() - 900]);
        if ($p) {
            return gateway($p['driver'], (bool) $p['sandbox'])->url($p['authority']);
        }
    }
    rate('pay:' . $o['id'], 10, 3600);
    $message = 'درگاه بانک الان پاسخ نمی‌دهد. سفارش شما ثبت است؛ چند دقیقه بعد دوباره «پرداخت» را بزنید.';
    if ($o['total'] < 1000) {
        fail('gateway', 'مبلغ این سفارش برای درگاه بانک کم است. لطفاً با مزون تماس بگیرید.');
    }
    $g = settings()['gateway'];
    $driver = is_test() && empty($g['merchants'][$g['driver']]) ? 'fake' : $g['driver'];
    $now = time();
    $row = ['order_id' => $o['id'], 'driver' => $driver, 'sandbox' => $g['sandbox'], 'amount' => $o['total'], 'created' => $now, 'updated' => $now, 'next_try' => $now + 1200];
    try {
        $gw = gateway($driver, $g['sandbox']);
        $authority = $gw->request($o['total'] * 10, $o, base_url() . '/pay/callback');
    } catch (GatewayError $e) {
        insert('payments', $row + ['status' => 'error', 'log' => date('Y-m-d H:i:s ') . $e->getMessage() . "\n"]);
        log_line("payment request {$o['code']} $driver: " . $e->getMessage());
        fail('gateway', $message);
    }
    insert('payments', $row + ['authority' => $authority, 'status' => 'pending', 'log' => date('Y-m-d H:i:s ') . "started\n"]);
    // تا وقتی مشتری در صفحهٔ بانک است لباس را نگه می‌داریم، ولی نه بیشتر از ۲ ساعت از ثبت سفارش
    q("UPDATE orders SET expires=? WHERE id=? AND status='new' AND pay_status='unpaid' AND expires<?", [min($now + 900, $o['created'] + 7200), $o['id'], min($now + 900, $o['created'] + 7200)]);
    return $gw->url($authority);
}

/** از درگاه می‌پرسد و نتیجه را ثبت می‌کند. $returned یعنی مشتری از بانک برگشته است. */
function verify_payment(array $p, bool $returned): string
{
    if ($p['status'] === 'paid') {
        return 'paid';
    }
    $code = (string) val('SELECT code FROM orders WHERE id=?', [$p['order_id']]);
    try {
        $r = gateway($p['driver'], (bool) $p['sandbox'])->verify($p['authority'], $p['amount'] * 10, $code);
    } catch (GatewayError $e) {
        $r = ['state' => 'unknown', 'note' => $e->getMessage()];
    }
    $now = time();
    if ($r['state'] === 'paid') {
        settle($p['id'], $r);
        return 'paid';
    }
    // پاسخ کندِ این درخواست نباید نتیجهٔ درخواست موازیِ موفق را پاک کند
    tx(function () use ($p, $r, $now, $returned) {
        $status = val('SELECT status FROM payments WHERE id=?' . for_update(), [$p['id']]);
        if ($status === 'paid') {
            return;
        }
        $set = ['next_try' => $now + 600];
        if ($r['state'] === 'failed') {
            // وقتی مشتری هنوز در صفحهٔ بانک است، «پرداخت نشده» پایان کار نیست
            if ($returned || $status === 'unknown' || $p['created'] < $now - 3600) {
                $set['status'] = 'failed';
            }
        } elseif ($returned) {
            $set['status'] = 'unknown';
            $set['next_try'] = $now + 60;
            // پولِ شاید گرفته‌شده: سفارش را تا یک روز منقضی نکن
            q("UPDATE orders SET expires=? WHERE id=? AND status='new' AND pay_status='unpaid' AND expires<?", [$p['created'] + 86400, $p['order_id'], $p['created'] + 86400]);
        }
        if ($r['state'] === 'mismatch') {
            attention($p['order_id'], 'پاسخ درگاه با مبلغ این سفارش نمی‌خواند. پرداخت را در پنل درگاه بررسی کنید.');
        }
        payment_log($p['id'], $r['note'], $set);
    });
    return (string) val('SELECT status FROM payments WHERE id=?', [$p['id']]);
}

function attention(int $order, string $text): void
{
    $old = (string) val('SELECT attention FROM orders WHERE id=?', [$order]);
    if (!str_contains($old, $text)) {
        update('orders', $order, ['attention' => mb_substr(trim("$text $old"), 0, 400)]);
    }
}

/** ثبت پرداخت موفق؛ هر پرداخت فقط یک بار اثر می‌کند. */
function settle(int $paymentId, array $r): void
{
    $sms = tx(function () use ($paymentId, $r) {
        $p = one('SELECT * FROM payments WHERE id=?', [$paymentId]);
        $o = order_by_id($p['order_id'], true);
        $first = q("UPDATE payments SET status='paid', ref_id=?, card_pan=? WHERE id=? AND status<>'paid'",
            [substr($r['ref'] ?? '', 0, 80), substr($r['pan'] ?? '', 0, 30), $paymentId])->rowCount();
        payment_log($paymentId, $r['note'] . ($first ? ' -> paid' : ' (repeat)'));
        if (!$first) {
            return false;
        }
        if (in_array($o['pay_status'], ['paid', 'refunded'], true)) {
            attention($o['id'], "برای این سفارش دو بار پول گرفته شده است. پرداخت با شمارهٔ پیگیری {$r['ref']} را برگردانید.");
            return false;
        }
        update('orders', $o['id'], ['pay_status' => 'paid', 'ref_id' => substr($r['ref'] ?? '', 0, 80), 'expires' => null]);
        if ($p['sandbox']) {
            attention($o['id'], 'درگاه در حالت آزمایشی بود و پولی گرفته نشده است.');
        }
        if ($o['status'] === 'canceled') { // پرداخت بعد از تمام شدن مهلت رسید
            $items = all('SELECT variant_id, qty FROM order_items WHERE order_id=?', [$o['id']]);
            if (take_stock($items)) {
                attention($o['id'], 'پرداخت بعد از پایان مهلت انجام شد و لباس دیگر موجود نیست. پول را برگردانید.');
                return false;
            }
            update('orders', $o['id'], ['stock_held' => 1]);
            if ($o['coupon']) {
                q('UPDATE coupons SET uses=uses+1 WHERE code=?', [$o['coupon']]);
                update('orders', $o['id'], ['coupon_held' => 1]);
            }
            set_status($o, 'new');
        }
        return $o;
    });
    if ($sms) {
        sms_order($sms, 'paid');
    }
}

/** پرداخت‌های بی‌نتیجهٔ یک روز اخیر را دوباره از درگاه می‌پرسد. $where فقط از خود کد می‌آید. */
function recheck_payments(string $where, int $limit = 1): void
{
    foreach (all("SELECT * FROM payments WHERE $where AND status IN ('pending','unknown') AND next_try<=? AND created>? ORDER BY next_try LIMIT $limit", [time(), time() - 86400 * 2]) as $p) {
        // نوبت را بگیر تا دو درخواست هم‌زمان هر دو نپرسند
        if (q('UPDATE payments SET next_try=? WHERE id=? AND next_try=?', [time() + 60, $p['id'], $p['next_try']])->rowCount()) {
            verify_payment($p, false);
        }
    }
}

function pay_callback(): never
{
    $in = $_GET + $_POST;
    $zibal = isset($in['trackId']);
    $authority = $in[$zibal ? 'trackId' : 'Authority'] ?? '';
    $p = is_string($authority) && $authority !== ''
        ? one('SELECT * FROM payments WHERE authority=? AND driver IN (' . ($zibal ? "'zibal'" : "'zarinpal','fake'") . ')', [$authority]) : null;
    if (!$p) {
        fail('not_found', 'این پرداخت پیدا نشد.');
    }
    // فقط پاسخ سرور درگاه معتبر است، نه پارامترهای این نشانی
    $ok = $zibal ? ($in['success'] ?? '') === '1' : ($in['Status'] ?? '') === 'OK';
    if ($ok) {
        $state = verify_payment($p, true);
    } else {
        $state = $p['status'];
        if ($state === 'pending') {
            payment_log($p['id'], 'returned without payment', ['status' => $state = 'failed']);
        }
    }
    $o = order_by_id($p['order_id']);
    redirect("/order/{$o['code']}?token={$o['token']}&paid=" . ($state === 'paid' ? '1' : '0') . ($state === 'unknown' ? '&pending=1' : ''));
}

/** صفحهٔ بانک ساختگی، فقط در آزمون */
function fake_bank(): never
{
    $a = (string) ($_GET['authority'] ?? '');
    $f = FakeGateway::file($a);
    if (!is_test() || !is_file($f)) {
        fail('not_found', 'این صفحه پیدا نشد.');
    }
    $s = json_decode(file_get_contents($f), true);
    if (isset($_GET['ok'])) {
        $s['paid'] = $s['paid'] || $_GET['ok'] === '1';
        file_put_contents($f, json($s));
        redirect('/pay/callback?Authority=' . rawurlencode($a) . '&Status=' . ($_GET['ok'] === '1' ? 'OK' : 'NOK'));
    }
    send(200, 'text/html; charset=utf-8', simple_page('بانک آزمایشی', '<h1>بانک آزمایشی</h1><p>این صفحه واقعی نیست. مبلغ: ' . fa(intdiv($s['amount'], 10))
        . ' تومان</p><p><a class="btn" href="?authority=' . h($a) . '&amp;ok=1">پرداخت موفق</a> <a class="btn soft" href="?authority=' . h($a) . '&amp;ok=0">انصراف</a></p>'));
}
