<?php
// پایگاه داده: یک کد برای SQLite (پیش‌فرض) و MySQL. نتیجه‌ها همیشه آرایهٔ انجمنی هستند.
declare(strict_types=1);

const SCHEMA_VERSION = 1;

function is_mysql(): bool
{
    return db()->getAttribute(PDO::ATTR_DRIVER_NAME) === 'mysql';
}

function db(): PDO
{
    static $db = null;
    if ($db) {
        return $db;
    }
    $dsn = defined('SHOP_DB_DSN') ? SHOP_DB_DSN : 'sqlite:' . DATA . '/shop.sqlite';
    $opt = [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
    ];
    if (str_starts_with($dsn, 'mysql:')) {
        $opt[PDO::MYSQL_ATTR_FOUND_ROWS] = true;
        $dsn .= str_contains($dsn, 'charset=') ? '' : ';charset=utf8mb4';
        $db = new PDO($dsn, SHOP_DB_USER, SHOP_DB_PASS, $opt);
        $db->exec("SET SESSION sql_mode='STRICT_ALL_TABLES'");
    } else {
        $opt[PDO::ATTR_TIMEOUT] = 10;
        $db = new PDO($dsn, null, null, $opt);
        $db->exec('PRAGMA busy_timeout=10000');
        $db->exec('PRAGMA journal_mode=WAL');
        $db->exec('PRAGMA synchronous=NORMAL');
        $db->exec('PRAGMA foreign_keys=ON');
    }
    migrate($db);
    return $db;
}

function migrate(PDO $db): void
{
    $version = static function () use ($db): int {
        try {
            return (int) $db->query("SELECT v FROM settings WHERE k='schema'")->fetchColumn();
        } catch (PDOException) {
            return 0;
        }
    };
    if ($version() >= SCHEMA_VERSION) {
        return;
    }
    $lock = fopen(DATA . '/migrate.lock', 'c');
    flock($lock, LOCK_EX);
    if ($version() < 1) {
        $mysql = $db->getAttribute(PDO::ATTR_DRIVER_NAME) === 'mysql';
        $id = $mysql ? 'id INTEGER PRIMARY KEY AUTO_INCREMENT' : 'id INTEGER PRIMARY KEY AUTOINCREMENT';
        $end = $mysql ? ' ENGINE=InnoDB DEFAULT CHARSET=utf8mb4' : '';
        $tables = [
            'settings' => 'k VARCHAR(40) PRIMARY KEY, v TEXT NOT NULL',
            'admins' => "$id, user VARCHAR(60) NOT NULL UNIQUE, pass VARCHAR(255) NOT NULL, created BIGINT NOT NULL",
            'hits' => "$id, bucket VARCHAR(120) NOT NULL, at BIGINT NOT NULL",
            'categories' => "$id, slug VARCHAR(80) NOT NULL UNIQUE, name VARCHAR(120) NOT NULL, sort INTEGER NOT NULL DEFAULT 0",
            'products' => "$id, slug VARCHAR(80) NOT NULL UNIQUE, name VARCHAR(160) NOT NULL, cat_id INTEGER NULL,
                descr TEXT NOT NULL, fabric VARCHAR(300) NOT NULL DEFAULT '', care VARCHAR(500) NOT NULL DEFAULT '',
                size_note VARCHAR(500) NOT NULL DEFAULT '', price BIGINT NOT NULL, old_price BIGINT NULL,
                tone VARCHAR(7) NOT NULL DEFAULT '#f2a7b5', colors TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1,
                featured INTEGER NOT NULL DEFAULT 0, deleted INTEGER NOT NULL DEFAULT 0, sort INTEGER NOT NULL DEFAULT 0,
                created BIGINT NOT NULL, FOREIGN KEY (cat_id) REFERENCES categories(id)",
            'variants' => "$id, product_id INTEGER NOT NULL, color VARCHAR(80) NOT NULL DEFAULT '', size VARCHAR(40) NOT NULL DEFAULT '',
                stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0), gone INTEGER NOT NULL DEFAULT 0, sort INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (product_id) REFERENCES products(id)",
            'photos' => "$id, product_id INTEGER NOT NULL, file VARCHAR(40) NOT NULL, sort INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (product_id) REFERENCES products(id)",
            'coupons' => "$id, code VARCHAR(40) NOT NULL UNIQUE, type VARCHAR(10) NOT NULL, value BIGINT NOT NULL, min BIGINT NOT NULL DEFAULT 0,
                max_uses INTEGER NOT NULL DEFAULT 0, uses INTEGER NOT NULL DEFAULT 0, expires BIGINT NULL, active INTEGER NOT NULL DEFAULT 1",
            'orders' => "$id, code VARCHAR(12) NOT NULL UNIQUE, token VARCHAR(32) NOT NULL, idem VARCHAR(64) NOT NULL UNIQUE,
                status VARCHAR(12) NOT NULL, pay_status VARCHAR(12) NOT NULL, pay_method VARCHAR(12) NOT NULL,
                created BIGINT NOT NULL, expires BIGINT NULL, stock_held INTEGER NOT NULL DEFAULT 0, coupon_held INTEGER NOT NULL DEFAULT 0,
                subtotal BIGINT NOT NULL, discount BIGINT NOT NULL, coupon VARCHAR(40) NULL, ship_id VARCHAR(40) NOT NULL,
                ship_name VARCHAR(120) NOT NULL, ship_cost BIGINT NOT NULL, total BIGINT NOT NULL,
                name VARCHAR(120) NOT NULL, phone VARCHAR(11) NOT NULL, province VARCHAR(60) NOT NULL DEFAULT '', city VARCHAR(80) NOT NULL DEFAULT '',
                address VARCHAR(600) NOT NULL DEFAULT '', postal VARCHAR(10) NOT NULL DEFAULT '', note VARCHAR(600) NOT NULL DEFAULT '',
                admin_note VARCHAR(1000) NOT NULL DEFAULT '', tracking VARCHAR(80) NOT NULL DEFAULT '', ref_id VARCHAR(80) NOT NULL DEFAULT '',
                card_ref VARCHAR(40) NOT NULL DEFAULT '', card_last4 VARCHAR(4) NOT NULL DEFAULT '', attention VARCHAR(400) NULL",
            'order_items' => "$id, order_id INTEGER NOT NULL, product_id INTEGER NOT NULL, variant_id INTEGER NOT NULL, name VARCHAR(160) NOT NULL,
                color VARCHAR(80) NOT NULL, size VARCHAR(40) NOT NULL, price BIGINT NOT NULL, qty INTEGER NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id), FOREIGN KEY (variant_id) REFERENCES variants(id)",
            'order_history' => "$id, order_id INTEGER NOT NULL, at BIGINT NOT NULL, status VARCHAR(12) NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id)",
            'payments' => "$id, order_id INTEGER NOT NULL, driver VARCHAR(12) NOT NULL, sandbox INTEGER NOT NULL DEFAULT 0, authority VARCHAR(80) NULL,
                amount BIGINT NOT NULL, status VARCHAR(10) NOT NULL, ref_id VARCHAR(80) NOT NULL DEFAULT '', card_pan VARCHAR(30) NOT NULL DEFAULT '',
                log TEXT NOT NULL, next_try BIGINT NOT NULL DEFAULT 0, created BIGINT NOT NULL, updated BIGINT NOT NULL,
                UNIQUE (driver, authority), FOREIGN KEY (order_id) REFERENCES orders(id)",
        ];
        foreach ($tables as $name => $cols) {
            $db->exec("CREATE TABLE IF NOT EXISTS $name ($cols)$end");
        }
        $indexes = ['hits' => 'bucket, at', 'products' => 'deleted, active, sort', 'variants' => 'product_id', 'photos' => 'product_id, sort',
            'orders' => 'status, pay_status, expires', 'order_items' => 'order_id', 'order_history' => 'order_id', 'payments' => 'status, next_try'];
        foreach ($indexes as $table => $cols) {
            try {
                $db->exec("CREATE INDEX ix_$table ON $table ($cols)");
            } catch (PDOException) {
                // از اجرای نیمه‌کارهٔ قبلی مانده است
            }
        }
        // روی هاست اشتراکی، بقیهٔ کاربران سرور نباید سفارش‌ها را بخوانند
        @chmod(DATA, 0700);
        $db->exec("DELETE FROM settings WHERE k='schema'");
        $db->exec("INSERT INTO settings (k, v) VALUES ('schema', '1')");
    }
    flock($lock, LOCK_UN);
}

function q(string $sql, array $args = []): PDOStatement
{
    $st = db()->prepare($sql);
    foreach (array_values($args) as $i => $v) {
        $v = is_bool($v) ? (int) $v : $v;
        $st->bindValue($i + 1, $v, is_int($v) ? PDO::PARAM_INT : ($v === null ? PDO::PARAM_NULL : PDO::PARAM_STR));
    }
    $st->execute();
    return $st;
}

function all(string $sql, array $args = []): array
{
    return q($sql, $args)->fetchAll();
}

function one(string $sql, array $args = []): ?array
{
    return q($sql, $args)->fetch() ?: null;
}

function val(string $sql, array $args = []): mixed
{
    return q($sql, $args)->fetchColumn();
}

/** نام جدول و ستون‌ها همیشه از خود کد می‌آید، نه از کاربر. */
function insert(string $table, array $row): int
{
    q("INSERT INTO $table (" . implode(', ', array_keys($row)) . ') VALUES (' . implode(', ', array_fill(0, count($row), '?')) . ')', $row);
    return (int) db()->lastInsertId();
}

function update(string $table, int $id, array $row): void
{
    if ($row) {
        q("UPDATE $table SET " . implode(', ', array_map(fn($c) => "$c=?", array_keys($row))) . ' WHERE id=?', [...array_values($row), $id]);
    }
}

/** تراکنش. در SQLite از اول قفل نوشتن می‌گیرد تا دو سفارش هم‌زمان پشت سر هم اجرا شوند. */
function tx(callable $f): mixed
{
    static $depth = 0;
    if ($depth > 0) {
        return $f();
    }
    for ($try = 1; ; $try++) {
        db()->exec(is_mysql() ? 'START TRANSACTION' : 'BEGIN IMMEDIATE');
        $depth = 1;
        try {
            $r = $f();
            db()->exec('COMMIT');
            $depth = 0;
            return $r;
        } catch (Throwable $e) {
            $depth = 0;
            try {
                db()->exec('ROLLBACK');
            } catch (PDOException) {
            }
            // بن‌بست MySQL: دوباره تلاش کن
            if ($try < 4 && $e instanceof PDOException && in_array($e->errorInfo[1] ?? 0, [1213, 1205], true) && is_mysql()) {
                usleep(random_int(10, 60) * 1000);
                continue;
            }
            throw $e;
        }
    }
}

function for_update(): string
{
    return is_mysql() ? ' FOR UPDATE' : '';
}
