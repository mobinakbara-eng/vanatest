#!/bin/bash
# offline + empty env: the renderer sees no tokens and has no network
cd "$(dirname "$0")"
exec env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp/rmxhome NO_PROXY='*' \
  node node_modules/@remotion/cli/remotion-cli.js "$@" --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
