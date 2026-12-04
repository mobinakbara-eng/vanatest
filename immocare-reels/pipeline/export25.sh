#!/bin/bash
# usage: export25.sh VIDEO_IN AUDIO_IN OUT.mp4 [scale]   -> H.264, 2-pass, fits < 25 MB
set -e
IN="$1"; AUD="$2"; OUT="$3"; SC="${4:-}"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
VK=$(python3 -c "print(int((22.3*8*1024*1024/$DUR - 160000)/1000))")
VF="format=yuv420p"; [ -n "$SC" ] && VF="scale=$SC:flags=lanczos,unsharp=5:5:0.6:5:5:0.0,format=yuv420p"
cd "$(dirname "$OUT")"
ffmpeg -v error -y -i "$IN" -vf "$VF" -c:v libx264 -preset slow -b:v ${VK}k -maxrate $((VK*13/10))k -bufsize $((VK*2))k -pass 1 -passlogfile p25 -an -f null /dev/null
ffmpeg -v error -y -i "$IN" -i "$AUD" -map 0:v -map 1:a -vf "$VF" -c:v libx264 -preset slow -b:v ${VK}k -maxrate $((VK*13/10))k -bufsize $((VK*2))k -pass 2 -passlogfile p25 -c:a aac -b:a 160k -ar 48000 -shortest -movflags +faststart "$OUT"
rm -f p25*
ls -la "$OUT"
