#!/bin/bash
# fresh container: Remotion project for the VANA reel in the scratchpad.  bash rmx_setup.sh RMX_DIR
# security (user rule): packages installed with --ignore-scripts, rendering only through still.sh (env -i, no network)
set -e
RMX=$(realpath -m "$1"); HERE=$(dirname "$(realpath "$0")"); A="$HERE/../assets"
mkdir -p "$RMX/public/photos" "$RMX/out"
cp -r "$HERE/remotion/src" "$HERE/remotion/package.json" "$HERE/remotion/still.sh" "$RMX/"
cp "$A/fonts/Gabarito.ttf" "$A/fonts/IbarraRealNova.ttf" "$RMX/public/"
cp "$A/vana_photos/"*.jpg "$RMX/public/photos/"
cp "$A/brand_vana/logo.png" "$RMX/public/logo.png"
[ -f "$RMX/public/NotoColorEmoji.ttf" ] || : > "$RMX/public/NotoColorEmoji.ttf"     # old @font-face reference, unused
cd "$RMX" && npm install --ignore-scripts --no-audit --no-fund 2>&1 | tail -1
chmod +x still.sh; echo "rmx ready: $RMX (public/caps.json + data.json come from vana_plate.py / vana_v10.py)"
