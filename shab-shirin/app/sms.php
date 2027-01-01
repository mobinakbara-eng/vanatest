<?php
// پیامک اختیاری با کاوه‌نگار. بعد از پاسخ فرستاده می‌شود و خطایش سفارش را خراب نمی‌کند.
declare(strict_types=1);

function sms_order(array $order, string $event): void
{
    $s = settings()['sms'];
    if (!$s['enabled'] || $s['key'] === '') {
        return;
    }
    $shop = settings()['shop']['name'];
    $text = $event === 'paid'
        ? "$shop: پرداخت سفارش {$order['code']} انجام شد. ممنون از خرید شما."
        : "$shop: سفارش {$order['code']} فرستاده شد." . ($order['tracking'] !== '' ? " کد رهگیری: {$order['tracking']}" : '');
    defer(function () use ($s, $order, $text) {
        if (is_test()) {
            file_put_contents(DATA . '/sms-test.log', "{$order['phone']} $text\n", FILE_APPEND);
            throw new RuntimeException('sms test failure');
        }
        // کلید داخل نشانی است؛ نشانی هیچ‌وقت در گزارش نوشته نمی‌شود
        $r = http_post('https://api.kavenegar.com/v1/' . rawurlencode($s['key']) . '/sms/send.json',
            array_filter(['receptor' => $order['phone'], 'message' => $text, 'sender' => $s['sender']]), 5, true);
        if (($r['return']['status'] ?? 0) !== 200) {
            log_line("sms {$order['code']} failed, status " . (int) ($r['return']['status'] ?? 0));
        }
    });
}
