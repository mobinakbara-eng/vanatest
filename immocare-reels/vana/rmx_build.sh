#!/bin/bash
# Remotion pipeline: motion layers (offline, empty env) -> composite over plate with person matte -> audio -> exports
set -e
WORK=$(realpath "$1"); RMX=$(realpath "$2"); NAME="$3"; HERE=$(dirname "$(realpath "$0")")
cd "$RMX"
./still.sh bundle src/index.ts --out-dir build > /dev/null
for L in ${LAYERS:-back front}; do
  rm -rf "out/seq_$L"
  ./still.sh render build $L "out/seq_$L" --sequence --image-format=png --concurrency=3 2>&1 | grep -E "Rendered [0-9]+/[0-9]+" | tail -1
done
while pgrep -f vana_plate.py > /dev/null; do sleep 15; done
cd "$WORK"
ffmpeg -v error -y -i plate.mp4 -framerate 30 -i "$RMX/out/seq_back/element-%04d.png" -i matte.mp4 -framerate 30 -i "$RMX/out/seq_front/element-%04d.png" \
  -filter_complex "[0:v]split[pl][pp];[2:v]format=gray[m];[pp][m]alphamerge[person];[pl][1:v]overlay=format=auto[x];[x][person]overlay=format=auto[y];[y][3:v]overlay=format=auto,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -preset medium -crf 15 video_rmx.mp4
python3 - "$WORK" "$RMX" <<'PY'
import json, sys, os
W, R = sys.argv[1], sys.argv[2]
d = json.load(open(os.path.join(R, "public", "data.json"))); ev = json.load(open(os.path.join(W, "vana_real_events.json")))
ev["pops"] = [m["t0"] for m in d["moments"] if m["type"] not in ("cross", "queue", "card40", "houses")]
ev["mg_in"] = [m["t0"] + 0.15 for m in d["moments"] if m["type"] in ("cross", "queue", "card40")] + [f["a"] + 0.15 for f in d["fs"]]
ev["mg_out"] = [f["b"] - 0.05 for f in d["fs"]]
ev["ticks"] = [h["bigT"] for h in d["heads"]]
json.dump(ev, open(os.path.join(W, "vana_real_events.json"), "w"), indent=0)
PY
python3 -W ignore "$HERE/vana_real_audio.py" "$WORK" "$WORK/mix_rmx.wav" | tail -1
E=/home/user/vanatest/immocare-reels/pipeline/export25.sh
bash $E "$WORK/video_rmx.mp4" "$WORK/mix_rmx.wav" "$WORK/${NAME}_4K.mp4" 2160:3840 | tail -1
bash $E "$WORK/video_rmx.mp4" "$WORK/mix_rmx.wav" "$WORK/${NAME}_1080.mp4" 1080:1920 | tail -1
ffmpeg -v error -y -i "$WORK/${NAME}_1080.mp4" -vf "fps=2,scale=135:-1,tile=12x8" -frames:v 1 "$WORK/sheet_rmx.jpg"
echo BUILD_DONE
