#!/bin/bash
# final.sh : full quality, resumable. the light stages run without the loose pieces (memory!), the avalanche with two processes only
cd /tmp/claude-0/s/744028979632/scratchpad/ball; mkdir -p out; rm -f out/*.tmp.png
st(){ # name X procs first last
for r in 1 2 3; do for ((k=0;k<$3;k++)); do F=$(python3 -c "
import os
L=[f for f in range($4,$5+1) if not os.path.exists(f'out/{f:04d}.z.npy')];L=[f for f in L if f%2==0]+[f for f in L if f%2]
print(','.join(map(str,L[$k::$3])))"); [ -n "$F" ] && X=$2 AT=.05 GRID=.5 THR=2 ../venv/bin/python -u -W ignore src/kugel.py out 720 1280 16 $F >> t/final_$1$k.log 2>&1 & done; wait; done; }
st A shell,loose 3 204 425
st B loose 3 0 81
st C "" 2 82 203
echo finished; ls out/*.z.npy | wc -l
