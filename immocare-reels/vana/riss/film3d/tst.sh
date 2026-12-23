cd /tmp/claude-0/s/744028979632/scratchpad/cg; rm -rf tst tstp; W=${W:-216}; H=$((W*16/9)); SP=${SP:-10}
for F in "$@"; do TEST=1 THR=1 timeout 165 ../venv/bin/python src/film.py tst $W $H $SP $F 2>&1 | grep -E "FRAME|rror|line" & done; wait
../av/bin/python src/post.py tst tstp 2>&1 | tail -4
../av/bin/python - <<'P'
import glob,os
from PIL import Image
f=sorted(glob.glob('tstp/*.jpg'));n=int(os.environ.get('N',6));w=int(os.environ.get('CW',300));h=w*16//9;s=Image.new('RGB',(w*min(n,len(f)),h*-(-len(f)//n)))
for i,p in enumerate(f):s.paste(Image.open(p).resize((w,h),Image.LANCZOS),(w*(i%n),h*(i//n)))
s.save('v.jpg',quality=92)
P
