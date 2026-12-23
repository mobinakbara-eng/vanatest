# ct.sh W SPP FRAME camoff... : same frame of acting seen from other camera times
cd /tmp/claude-0/s/744028979632/scratchpad/cg; W=$1; S=$2; F=$3; shift 3; rm -rf tc_* tcp tcp_*; mkdir tcp; n=$#
for c in "$@"; do (CAMOFF=$c THR=$((n>2?1:4/n)) timeout 160 ../venv/bin/python src/film.py tc_$c $W $((W*16/9)) $S $F 2>&1 | grep -E "FRAME|Err|line"; ../av/bin/python src/post.py tc_$c tcp_$c 2>&1|tail -2; mv tcp_$c/$(printf %04d $F).jpg tcp/$c.jpg ) & done; wait; ../av/bin/python src/sheet.py tcp ${N:-3} ${CW:-600}
