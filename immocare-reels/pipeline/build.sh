#!/bin/bash
# usage: build.sh WORKDIR PLAN.py NAME     -> WORKDIR/NAME_4K.mp4 and WORKDIR/NAME_1080.mp4 (both < 25 MB)
set -e
PIPE="$(cd "$(dirname "$0")" && pwd)"
export WORK="$(cd "$1" && pwd)"; export PLAN="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"; NAME="$3"
cd "$PIPE"
python3 -W ignore render.py "$WORK/source.mp4" "$WORK/video.mp4"
python3 -W ignore audio.py "$WORK/mix.wav"
./export25.sh "$WORK/video.mp4" "$WORK/mix.wav" "$WORK/${NAME}_4K.mp4" 2160:3840
./export25.sh "$WORK/video.mp4" "$WORK/mix.wav" "$WORK/${NAME}_1080.mp4"
for f in "$WORK/${NAME}_4K.mp4" "$WORK/${NAME}_1080.mp4"; do
  s=$(stat -c %s "$f"); [ "$s" -lt 25000000 ] && echo "OK  $f  $s bytes" || echo "TOO BIG  $f  $s bytes"
done
