"""plates.py K N LAST : writes the plates with falling plaster to outk/ (part K of N, resumable)"""
import sys,os,cv2;sys.path.insert(0,"/tmp/claude-0/s/744028979632/scratchpad/haus/src");from krumen import krumen
k,n,L=map(int,sys.argv[1:4]);cv2.setNumThreads(1)
for f in range(k,L,n):
    a,b=f"out/{f:04d}.png",f"outk/{f:04d}.png"
    if os.path.exists(a) and not os.path.exists(b):cv2.imwrite(b[:-4]+"_.png",krumen(cv2.imread(a),f));os.rename(b[:-4]+"_.png",b)
