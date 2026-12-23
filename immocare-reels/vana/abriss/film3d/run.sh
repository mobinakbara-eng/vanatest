#!/bin/bash
# run.sh DIR W H SPP LAST GRID : three resumable processes
cd /tmp/claude-0/s/744028979632/scratchpad/ball
for k in 0 1 2; do ( for n in 1 2 3; do GRID=$6 THR=2 ../venv/bin/python -W ignore src/kugel.py $1 $2 $3 $4 $k-$5/3 >> $1.r$k.log 2>&1 && break; sleep 3; done ) & done; wait
