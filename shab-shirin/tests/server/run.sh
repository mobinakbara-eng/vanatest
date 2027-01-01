#!/usr/bin/env bash
# آزمون سرور روی یک نسخهٔ موقت؛ به داده‌های واقعی دست نمی‌زند.  bash tests/server/run.sh
set -euo pipefail
here="$(cd "$(dirname "$0")/../.." && pwd)"
tmp="$(mktemp -d)"
port="${PORT:-$((20000 + RANDOM % 20000))}"
pid=
cleanup() { [ -n "$pid" ] && kill "$pid" 2>/dev/null; wait 2>/dev/null; rm -rf "$tmp"; }
trap cleanup EXIT

mkdir -p "$tmp/public/uploads" "$tmp/data" "$tmp/demo" "$tmp/bin"
cp -r "$here/app" "$tmp/"
cp "$here/public/index.php" "$tmp/public/"
cp -r "$here/public/assets" "$tmp/public/"
cp "$here/demo/seed.json" "$tmp/demo/"
cp "$here/bin/admin.php" "$tmp/bin/"
# برای آزمون روی MySQL:  SHOP_DB_DSN='mysql:host=...;dbname=...' SHOP_DB_USER=.. SHOP_DB_PASS=.. (پایگاه خالی)
if [ -n "${SHOP_DB_DSN:-}" ]; then
  cat > "$tmp/config.php" <<'P'
<?php
define('SHOP_DB_DSN', getenv('SHOP_DB_DSN'));
define('SHOP_DB_USER', getenv('SHOP_DB_USER'));
define('SHOP_DB_PASS', getenv('SHOP_DB_PASS'));
P
fi

SHOP_TEST=1 PHP_CLI_SERVER_WORKERS=8 php -d upload_max_filesize=20M -d post_max_size=24M \
  -S "127.0.0.1:$port" -t "$tmp/public" "$tmp/public/index.php" >"$tmp/server.log" 2>&1 &
pid=$!
for _ in $(seq 50); do
  (exec 3<>"/dev/tcp/127.0.0.1/$port") 2>/dev/null && break
  sleep 0.1
done
set +e
php "$here/tests/server/gateways.php"
gw=$?
SHOP_TEST=1 php "$here/tests/server/test.php" "http://127.0.0.1:$port" "$tmp"
code=$?
[ $code -eq 0 ] && code=$gw
if [ -s "$tmp/data/error.log" ] && { [ $code -ne 0 ] || [ -n "${VERBOSE:-}" ]; }; then echo '--- error.log'; cat "$tmp/data/error.log"; fi
exit $code
