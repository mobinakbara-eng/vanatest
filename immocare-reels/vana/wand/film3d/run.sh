#!/bin/bash
# resumable: every 4th frame first, then every 2nd, then the rest
cd /tmp/claude-0/s/744028979632/scratchpad/wand
for k in 0 1 2 3; do (THR=1 ../venv/bin/python src/scene.py out 810 1440 14 $((k*4))-287/16,$((k*4+2))-287/16,$((k*2+1))-287/8 > out$k.log 2>&1) & done; wait; ls out/*.png | grep -v tmp | wc -l
