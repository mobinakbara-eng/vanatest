<?php
// عکس لباس: بررسی نوع واقعی، چرخاندن درست، ساخت دو اندازهٔ WebP بدون متادیتا. فایل اصلی نگه داشته نمی‌شود.
declare(strict_types=1);

const PHOTO_MAX_BYTES = 12 * 1024 * 1024;
const PHOTO_MAX_PIXELS = 40_000_000;
const PHOTOS_PER_PRODUCT = 12;

function uploads_dir(): string
{
    return PUBLIC_DIR . '/uploads';
}

function save_photo(): string
{
    $f = $_FILES['file'] ?? null;
    $err = is_array($f) && !is_array($f['error']) ? $f['error'] : UPLOAD_ERR_NO_FILE;
    if ($err === UPLOAD_ERR_INI_SIZE || $err === UPLOAD_ERR_FORM_SIZE || (!$f && (int) ($_SERVER['CONTENT_LENGTH'] ?? 0) > 1_000_000)
        || ($err === UPLOAD_ERR_OK && $f['size'] > PHOTO_MAX_BYTES)) {
        fail('validation', 'حجم عکس زیاد است. عکسی تا ۱۲ مگابایت بفرستید.', ['file' => 'عکس بزرگ است.']);
    }
    if ($err !== UPLOAD_ERR_OK || !is_uploaded_file($f['tmp_name'])) {
        fail('validation', 'عکس کامل نرسید. دوباره امتحان کنید.', ['file' => 'عکس نرسید.']);
    }
    $info = @getimagesize($f['tmp_name']);
    $open = [IMAGETYPE_JPEG => 'imagecreatefromjpeg', IMAGETYPE_PNG => 'imagecreatefrompng', IMAGETYPE_WEBP => 'imagecreatefromwebp'][$info[2] ?? 0] ?? null;
    if (!$open) {
        fail('validation', 'این فایل به شکل عکس باز نشد. عکس JPG یا PNG بفرستید.', ['file' => 'نوع فایل درست نیست.']);
    }
    [$w, $h] = $info;
    if ($w < 1 || $h < 1 || $w * $h > PHOTO_MAX_PIXELS || !memory_for($w * $h * 5 + 60_000_000)) {
        fail('validation', 'ابعاد این عکس خیلی بزرگ است. عکس کوچک‌تری بفرستید.', ['file' => 'ابعاد عکس بزرگ است.']);
    }
    $turn = 1;
    if ($info[2] === IMAGETYPE_JPEG && function_exists('exif_read_data')) {
        $turn = (int) ((@exif_read_data($f['tmp_name']) ?: [])['Orientation'] ?? 1);
    }
    $im = @$open($f['tmp_name']);
    if (!$im) {
        fail('validation', 'این فایل به شکل عکس باز نشد. عکس JPG یا PNG بفرستید.', ['file' => 'عکس خراب است.']);
    }
    $big = oriented(shrink($im, 1200), $turn);
    unset($im);
    $small = shrink($big, 480);
    $name = bin2hex(random_bytes(12));
    $dir = uploads_dir();
    if (!@imagewebp($big, "$dir/$name-1200.webp", 82) || !@imagewebp($small, "$dir/$name-480.webp", 78)) {
        delete_photo_files($name);
        log_line('cannot write photo to uploads');
        fail('server', 'عکس ذخیره نشد. دسترسی نوشتن پوشهٔ uploads را بررسی کنید.');
    }
    return $name;
}

function memory_for(int $bytes): bool
{
    $raw = strtoupper(trim((string) ini_get('memory_limit')));
    $limit = (int) $raw * (['K' => 1024, 'M' => 1024 ** 2, 'G' => 1024 ** 3][substr($raw, -1)] ?? 1);
    if ($limit <= 0 || $limit - memory_get_usage() > $bytes) {
        return true;
    }
    return @ini_set('memory_limit', (string) ($bytes + memory_get_usage() + 8_000_000)) !== false;
}

/** کوچک‌کردن روی زمینهٔ سفید (PNG شفاف سیاه نشود) */
function shrink(GdImage $im, int $max): GdImage
{
    $w = imagesx($im);
    $h = imagesy($im);
    $k = min(1, $max / max($w, $h));
    $out = imagecreatetruecolor($nw = max(1, (int) round($w * $k)), $nh = max(1, (int) round($h * $k)));
    imagefill($out, 0, 0, imagecolorallocate($out, 255, 255, 255));
    imagecopyresampled($out, $im, 0, 0, 0, 0, $nw, $nh, $w, $h);
    return $out;
}

function oriented(GdImage $im, int $o): GdImage
{
    if (in_array($o, [2, 5, 7, 4], true)) {
        imageflip($im, $o === 4 ? IMG_FLIP_VERTICAL : IMG_FLIP_HORIZONTAL);
    }
    $deg = [3 => 180, 5 => 90, 6 => 270, 7 => 270, 8 => 90][$o] ?? 0;
    return $deg ? imagerotate($im, $deg, 0) : $im;
}

function delete_photo_files(string $name): void
{
    if (preg_match('/^[0-9a-f]{24}$/', $name)) {
        @unlink(uploads_dir() . "/$name-1200.webp");
        @unlink(uploads_dir() . "/$name-480.webp");
    }
}
