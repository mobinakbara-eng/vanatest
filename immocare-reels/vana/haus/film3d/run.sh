#!/bin/bash
# run.sh OUT LAST : four processes, even frames first, resumable
cd /tmp/claude-0/s/744028979632/scratchpad/haus
for k in 0 1 2 3; do F=$(python3 -c "
L=list(range(0,$2,4))+list(range(2,$2,4))+list(range(1,$2,2));print(','.join(map(str,L[$k::4])))"); THR=1 GRID=.5 AT=.06 ../venv/bin/python -u -W ignore src/haus_v1.py $1 720 1280 14 $F > t/run$k.log 2>&1 & done; wait; echo finished; ls $1/*.png | wc -l
