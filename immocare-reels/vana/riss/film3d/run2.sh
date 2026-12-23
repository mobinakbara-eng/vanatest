# run2.sh DIR W SPP : 4 workers, resumable. Order: every 4th frame, fast part in full, cut edges, even frames, the rest
cd /tmp/claude-0/s/744028979632/scratchpad/cg; W=$2; H=$((W*16/9)); mkdir -p $1
for k in 0 1 2 3; do L=$(python3 -c "
o=[]
for p in (range(0,624,4),range(0,142),(201,231,281,317),range(142,624,2),range(143,624,2)):
    o+=[f for f in p if f not in o]
print(','.join(map(str,o[$k::4])))"); THR=1 ../venv/bin/python src/film.py $1 $W $H $3 $L > $1/log$k 2>&1 & sleep 3; done; wait
