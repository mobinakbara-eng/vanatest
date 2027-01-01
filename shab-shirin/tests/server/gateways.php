<?php
// آزمون درگاه‌های زرین‌پال و زیبال با پاسخ‌های ساختگی، بدون اینترنت
declare(strict_types=1);

$next = $sent = [];
function http_post(string $url, array $data, int $timeout = 12, bool $form = false): ?array
{
    global $next, $sent;
    $sent[] = [$url, $data];
    return array_shift($next);
}
require dirname(__DIR__, 2) . '/app/payments.php';

$bad = 0;
function check(bool $c, string $name): void
{
    global $bad, $sent;
    if (!$c) {
        $bad++;
        echo "FAIL  gateway: $name " . json_encode($sent) . "\n";
    }
    $sent = [];
}
function refused(callable $f): bool
{
    try {
        $f();
        return false;
    } catch (GatewayError) {
        return true;
    }
}

$o = ['code' => 'SH7K2QX', 'phone' => '09123456789'];
$z = new Zarinpal('AAAA-bb', false);
$next = [['data' => ['code' => 100, 'authority' => 'A0001'], 'errors' => []]];
$a = $z->request(49900000, $o, 'https://x/pay/callback');
check($a === 'A0001' && $sent[0][0] === 'https://payment.zarinpal.com/pg/v4/payment/request.json' && $sent[0][1]['amount'] === 49900000 && $sent[0][1]['currency'] === 'IRR'
    && $sent[0][1]['merchant_id'] === 'aaaa-bb' && $z->url($a) === 'https://payment.zarinpal.com/pg/StartPay/A0001', 'zarinpal request');
$next = [['data' => [], 'errors' => ['code' => -9, 'message' => 'x']], null];
check(refused(fn() => $z->request(1, $o, '')) && refused(fn() => $z->request(1, $o, '')), 'zarinpal refusals');
foreach ([100 => 'paid', 101 => 'paid', -51 => 'failed', -50 => 'mismatch', -54 => 'failed', -11 => 'unknown', -12 => 'unknown'] as $code => $state) {
    $next = [$code > 0 ? ['data' => ['code' => $code, 'ref_id' => 201, 'card_pan' => '5022**1'], 'errors' => []] : ['data' => [], 'errors' => ['code' => $code]]];
    check($z->verify('A0001', 10, 'SH7K2QX')['state'] === $state, "zarinpal verify $code");
}
$next = [null, ['weird' => 1]];
check($z->verify('A', 10, '')['state'] === 'unknown' && $z->verify('A', 10, '')['state'] === 'unknown', 'zarinpal unreachable');

$b = new Zibal('m1', false);
$next = [['result' => 100, 'trackId' => 15966442233311]];
check($b->request(20000, $o, 'https://x') === '15966442233311' && $sent[0][1]['amount'] === 20000 && $sent[0][1]['merchant'] === 'm1', 'zibal request');
$next = [['result' => 105]];
check(refused(fn() => $b->request(1, $o, '')), 'zibal refusal');
$good = ['result' => 100, 'status' => 1, 'amount' => 20000, 'orderId' => 'SH7K2QX', 'refNumber' => 77, 'cardNumber' => '62741****44'];
$v = fn(...$r) => [$next = $GLOBALS['next'] = $r, $b->verify('159', 20000, 'SH7K2QX')][1];
check(($r = $v($good))['state'] === 'paid' && $r['ref'] === '77' && $sent[0][1]['trackId'] === 159, 'zibal verify 100');
check($v(['amount' => 1] + $good)['state'] === 'mismatch' && $v(['orderId' => 'OTHER'] + $good)['state'] === 'mismatch', 'zibal amount and order are compared');
check($v(['result' => 201], $good)['state'] === 'paid' && $v(['result' => 201], ['status' => 3] + $good)['state'] === 'unknown' && $v(['result' => 201], null)['state'] === 'unknown', 'zibal 201 asks inquiry');
check($v(['result' => 202])['state'] === 'failed' && $v(['result' => 203])['state'] === 'failed' && $v(['result' => 104])['state'] === 'unknown' && $v(null)['state'] === 'unknown', 'zibal failures');
echo $bad ? "FAILED: gateways, $bad\n" : "OK: gateways\n";
exit($bad ? 1 : 0);
