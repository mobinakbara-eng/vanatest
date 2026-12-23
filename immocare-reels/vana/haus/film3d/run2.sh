#!/bin/bash
# frames 228-407 into out/, four processes, resumable; long holds last
cd /tmp/claude-0/s/744028979632/scratchpad/haus
for r in 1 2 3; do
for k in 0 1 2 3; do F=$(python3 -c "
import os
H=[f for f in range(228,408) if (306<=f<=320 or f>=376) and f%2]
L=list(range(228,408,4))+[f for f in range(228,408) if f%4 and f not in H]+H
L=[f for f in L if not os.path.exists(f'out/{f:04d}.png')]
print(','.join(map(str,L[$k::4])))"); [ -n "$F" ] && NAP=2000 THR=1 GRID=.5 AT=.05 ../venv/bin/python -u -W ignore src/haus_v2.py out 720 1280 16 $F > t/r2_$k.log 2>&1 & done; wait; done; echo finished; ls out/????.png | wc -l
