# run.sh DIR W SPP STEP : 4 workers, interleaved, resumes
cd /tmp/claude-0/s/744028979632/scratchpad/cg; W=$2; H=$((W*16/9)); mkdir -p $1
for k in 0 1 2 3; do L=$(python3 -c "print(','.join(map(str,list(range(0,624,$4))[$k::4])))"); THR=1 ../venv/bin/python src/film.py $1 $W $H $3 $L > $1/log$k 2>&1 & done; wait
