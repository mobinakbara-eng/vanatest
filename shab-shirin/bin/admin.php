<?php
// ساخت مدیر یا عوض‌کردن رمز از خط فرمان:  php bin/admin.php نام‌کاربری [رمز]
declare(strict_types=1);

if (PHP_SAPI !== 'cli') {
    exit;
}
define('ROOT', dirname(__DIR__));
define('PUBLIC_DIR', ROOT . '/public');
if (is_file(ROOT . '/config.php')) {
    require ROOT . '/config.php';
}
define('DATA', defined('SHOP_DATA') ? rtrim(SHOP_DATA, '/') : ROOT . '/data');
require ROOT . '/app/router.php';
prepare_data_dir();

$user = strtolower($argv[1] ?? '');
if ($user === '') {
    fwrite(STDERR, "php bin/admin.php USER [PASSWORD]\n");
    exit(1);
}
$pass = latin($argv[2] ?? '');
if ($pass === '') {
    fwrite(STDERR, 'Password: ');
    $pass = latin(trim((string) fgets(STDIN)));
}
if ($f = check_credentials($user, $pass)) {
    fwrite(STDERR, implode("\n", $f) . "\n");
    exit(1);
}
if (!installed()) {
    install($user, $pass, false);
    echo "Installed. Admin created: $user\n";
} elseif ($a = one('SELECT id FROM admins WHERE user=?', [$user])) {
    update('admins', $a['id'], ['pass' => password_hash($pass, PASSWORD_DEFAULT)]);
    q("DELETE FROM hits WHERE bucket LIKE 'login%'");
    echo "Password changed: $user\n";
} else {
    insert('admins', ['user' => $user, 'pass' => password_hash($pass, PASSWORD_DEFAULT), 'created' => time()]);
    echo "Admin created: $user\n";
}
