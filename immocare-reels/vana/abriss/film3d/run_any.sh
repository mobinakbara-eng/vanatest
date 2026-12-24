#!/bin/bash
# run_any.sh DIR W H SPP GRID PROCS THR first last step : resumable, missing frames only, shared out over the processes
cd /tmp/claude-0/s/744028979632/scratchpad/ball; mkdir -p $1
for r in 1 2 3; do
for ((k=0;k<$6;k++)); do F=$(python3 -c "
import os
L=[f for f in range($8,$9+1,${10}) if not os.path.exists(f'$1/{f:04d}.z.npy')]
print(','.join(map(str,L[$k::$6])))"); [ -n "$F" ] && AT=${AT:-.05} GRID=$5 THR=$7 ../venv/bin/python -u -W ignore src/kugel.py $1 $2 $3 $4 $F >> $1.r$k.log 2>&1 & done; wait; done; echo finished; ls $1/*.z.npy | wc -l
