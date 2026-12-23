"""interp.py EXRDIR [frames] : fills a missing frame from its two neighbours by optical flow (picture and depth). Snow, haze and breath are
added later per frame, so only the slow camera move is interpolated. Never works across the cuts to the close-ups."""
import sys,os,json,numpy as np,cv2,OpenEXR
cv2.setNumThreads(1);D=sys.argv[1];CUT=(202,231,281,317)
def flow(a,b):
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(0);return d.calc(a,b,None)
g8=lambda x:np.clip((np.clip(x[...,:3].astype(np.float32).mean(-1),0,8)/(np.clip(x[...,:3].astype(np.float32).mean(-1),0,8)+.35))*320,0,255).astype(np.uint8)
def warp(x,f,k):
    h,w=f.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));q=cv2.remap(x.astype(np.float32),X-f[...,0]*k,Y-f[...,1]*k,cv2.INTER_CUBIC if x.ndim==3 else cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE);return q
def mid(f,lo,hi,out=None):
    A=OpenEXR.File(f"{D}/{lo:04d}.exr");B=OpenEXR.File(f"{D}/{hi:04d}.exr");k=(f-lo)/(hi-lo);beauty=None
    for pa in A.parts:
        for n,c in pa.channels.items():
            if c.pixels.ndim==3 and beauty is None:beauty=(pa,n)
    ia=[(i,n) for i,p in enumerate(A.parts) for n in p.channels];pi,bn=next((i,n) for i,n in ia if A.parts[i].channels[n].pixels.ndim==3)
    a=A.parts[pi].channels[bn].pixels;b=B.parts[pi].channels[bn].pixels;F=flow(g8(a),g8(b));G=flow(g8(b),g8(a))
    for i,n in ia:
        x,y=A.parts[i].channels[n].pixels,B.parts[i].channels[n].pixels;p,q=warp(x,F,k),warp(y,G,1-k)
        r=p*(1-k)+q*k if x.ndim==3 else (p if k<=.5 else q)
        A.parts[i].channels[n].pixels=(np.clip(r,0,None) if x.ndim==3 else r).astype(x.dtype)
    o=out or f"{D}/{f:04d}";A.write(o+".tmp.exr");os.rename(o+".tmp.exr",o+".exr")
    ja,jb=[json.load(open(f"{D}/{q:04d}.json")) for q in(lo,hi)];mx=lambda u,v:[mx(c,d) for c,d in zip(u,v)] if isinstance(u,list) else u*(1-k)+v*k
    J={q:mx(ja[q],jb[q]) for q in ja};J["t"]=f/24;json.dump(J,open(o+".json","w"))
if __name__=="__main__":
    ex=lambda f:os.path.exists(f"{D}/{f:04d}.exr");N=int(sys.argv[2]) if len(sys.argv)>2 else 624;have=[f for f in range(N) if ex(f)];made=[]
    for f in range(N):
        if f in have:continue
        lo=max([h for h in have if h<f],default=None);hi=min([h for h in have if h>f],default=None)
        if lo is None or hi is None or any(lo<c<=hi for c in CUT):print("cannot fill",f,lo,hi);continue
        mid(f,lo,hi);made.append(f)
    json.dump(made,open(D+"/interpolated.txt","w"));print("filled",len(made))
