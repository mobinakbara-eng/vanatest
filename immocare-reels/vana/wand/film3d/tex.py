"""wall maps. area x -.5...5, z .35..2.05 ; H,PREV,STIP at .5 mm ; OLD colour strip x -.16...16 at .25 mm"""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
O="/tmp/claude-0/s/744028979632/scratchpad/wand/tex/";F="/home/user/vanatest/immocare-reels/assets/fonts/Caveat.ttf";g=np.random.default_rng(7)
W,Hh=2000,3400
def fbm(h,w,s,oct=4,p=.55,seed=0,ax=1.):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1
    for i in range(oct):o+=a*cv2.resize(r.normal(size=(max(2,int(h/s)+2),max(2,int(w/s/ax)+2))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=p;s=max(1.,s/2)
    return o/o.std()
# --- woodchip wallpaper: chips under paint
h=np.zeros((Hh,W),np.float32);n=21000;xs=g.integers(0,W,n);ys=g.integers(0,Hh,n)
for x,y in zip(xs,ys):
    L=float(np.clip(g.lognormal(1.55,.55),1.6,15));B=float(np.clip(L*g.uniform(.22,.6),1.1,4.5));a=g.uniform(0,np.pi);r=int(L*1.6+3);x0,x1,y0,y1=max(0,x-r),min(W,x+r+1),max(0,y-r),min(Hh,y+r+1);Y,X=np.mgrid[y0:y1,x0:x1];u=(X-x)*np.cos(a)+(Y-y)*np.sin(a);v=-(X-x)*np.sin(a)+(Y-y)*np.cos(a);e=(np.abs(u)/L)**2.6+(np.abs(v)/B)**2.2;k=np.clip(1.25-e,0,1);k=k*k*(3-2*k)*g.uniform(.35,1.);h[y0:y1,x0:x1]=np.maximum(h[y0:y1,x0:x1],k)
h=cv2.GaussianBlur(h,(0,0),1.25);h=h+.05*fbm(Hh,W,14,4,.6,1)+.10*fbm(Hh,W,300,2,.5,2);h=(h-h.min())/(h.max()-h.min());cv2.imwrite(O+"H.png",(h*65535).astype(np.uint16));np.save(O+"H.npy",h.astype(np.float32))
# --- zone already painted: edge of earlier roller tracks, thin and speckled where the roller ran dry
X=np.linspace(-.5,.5,W)[None];Z=np.linspace(2.05,.35,Hh)[:,None]
hp=(h-cv2.GaussianBlur(h,(0,0),14))/.12
def edge(x0,seed):return x0+.0045*fbm(Hh,1,420,3,.5,seed)+.0012*fbm(Hh,1,30,3,.6,seed+1)
eL,eR=edge(-.113,11),edge(.115,21);d=np.maximum(eL-X,X-eR);spk=hp*.0035+.0022*fbm(Hh,W,5,3,.7,5);prev=np.clip((d+spk)/.0012+.5,0,1);cv2.imwrite(O+"PREV.png",(prev*255).astype(np.uint8))
# --- roller stipple of fresh paint
s=fbm(Hh,W,9,3,.6,31,1.)+.6*fbm(Hh,W,4,2,.6,32);s=np.where(s>0,np.abs(s)**1.3,s*.5);s=(s-s.min())/(s.max()-s.min());cv2.imwrite(O+"STIP.png",(cv2.GaussianBlur(s,(0,0),.8)*65535).astype(np.uint16))
cov=np.clip(.955+.030*fbm(Hh,W,26,4,.6,41)-.05*np.clip(-hp,0,2)*0-.035*np.clip(hp-.6,0,2),.70,1);lane=.012*fbm(1,W,60,3,.5,43);cov=np.clip(cov+lane,.68,.995);cv2.imwrite(O+"COV.png",(cov*255).astype(np.uint8))
# --- old paint with the marks
w,hh=1280,6800;S=4000.                                         # px per metre
P=lambda x,z:((x+.16)*S,(2.05-z)*S)
base=np.ones((hh,w,3),np.float32)*np.float32([226,192,132]);n1=fbm(hh,w,900,4,.55,51);n2=fbm(hh,w,60,4,.6,52);base*=(1+.018*n1+.008*n2)[...,None]
gr=np.clip(fbm(hh,w,700,6,.6,53)-1.0,0,2);base*=(1-gr[...,None]*np.float32([.03,.04,.06]))                     # hand grime
zz=np.linspace(2.05,.35,hh)[:,None];base*=(1-.10*np.exp(-((zz-1.02)/.30)**2)*np.clip(.6+.4*fbm(hh,w,400,3,.5,54),0,1.4))[...,None]
for i in range(26):                                             # scuffs
    x,z=g.uniform(-.13,.13),g.uniform(.4,1.5);a=g.normal(0,.5);L=g.uniform(.01,.06);q=np.zeros((hh,w),np.uint8);cv2.line(q,tuple(int(v) for v in P(x,z)),tuple(int(v) for v in P(x+L*np.cos(a),z+L*np.sin(a))),255,int(g.integers(1,5)),cv2.LINE_AA);y0=int(P(0,z+.05)[1]);y1=int(P(0,z-.05)[1]);y0,y1=max(0,y0),min(hh,y1);k=cv2.GaussianBlur(q[y0:y1],(0,0),1.5)/255.*g.uniform(.08,.3);base[y0:y1]*=(1-k[...,None]*np.float32([.5,.55,.6]))
HB=cv2.resize(h[:, int(.34*W):int(.66*W)],(w,hh),interpolation=cv2.INTER_CUBIC);hb=(HB-cv2.GaussianBlur(HB,(0,0),30))/.12
gn=fbm(hh,w,3,2,.7,61)
def ink(mask,col,dens,grain):
    global base
    k=mask.astype(np.float32)/255.;k=k*np.clip(dens+grain*(.55*gn+.75*hb),.0,1.);k=np.clip(k,0,1)[...,None];base=base*(1-k)+base*np.float32(col)/255.*k*1. if False else base*(1-k)+np.float32(col)*k
def warp(m,amp,seed):
    r=np.random.default_rng(seed);yy,xx=np.nonzero(m)
    if not len(yy):return m
    y0,y1,x0,x1=max(0,yy.min()-60),yy.max()+60,max(0,xx.min()-60),xx.max()+60;c=m[y0:y1,x0:x1];H_,W_=c.shape;dx=cv2.resize(r.normal(size=(5,9)).astype(np.float32),(W_,H_),interpolation=cv2.INTER_CUBIC)*amp;dy=cv2.resize(r.normal(size=(5,9)).astype(np.float32),(W_,H_),interpolation=cv2.INTER_CUBIC)*amp;Y,X_=np.mgrid[0:H_,0:W_].astype(np.float32);o=np.zeros_like(m);o[y0:y1,x0:x1]=cv2.remap(c,X_+dx,Y+dy,cv2.INTER_LINEAR);return o
MARK=[(18,1.680,(40,38,42),.97,.30,470),(15,1.612,(44,42,46),.93,.32,450),(12,1.520,(38,58,122),.92,.18,480),(9,1.375,(46,44,48),.94,.32,450),(7,1.235,(36,96,70),.92,.15,500),(5,1.105,(44,42,46),.95,.32,470),(3,.960,(176,44,38),.80,.50,560),(1,.752,(40,38,42),.97,.30,520)]
for i,(a,z,c,dn,gr_,wt) in enumerate(MARK):
    r=np.random.default_rng(100+i);m=np.zeros((hh,w),np.uint8);x=np.linspace(-.098,.086+r.uniform(-.008,.010),60);sl=r.normal(0,.008);y=z+sl*x+.0007*np.cumsum(r.normal(size=60))*.35;pts=np.stack([(x+.16)*S,(2.05-y)*S],1);cv2.polylines(m,[(pts*16).astype(np.int32)],False,255,9 if a!=3 else 14,cv2.LINE_AA,4);k=np.zeros_like(m);cv2.polylines(k,[(pts[8:44]*16+[0,24]).astype(np.int32)],False,220,7,cv2.LINE_AA,4);m=np.maximum(m,k)
    im=Image.fromarray(m);sz=int(.0560*S);f=ImageFont.truetype(F,sz);f.set_variation_by_axes([wt]);cx,cy=P(-.088+r.uniform(-.006,.006),z+.0052)
    for ch in f"Lena, {a}":
        lay=Image.new("L",(sz*2,sz*2),0);ff=ImageFont.truetype(F,int(sz*r.uniform(.95,1.05)));ff.set_variation_by_axes([wt]);ImageDraw.Draw(lay).text((sz*.5,sz*1.4),ch,font=ff,fill=255,anchor="ls");lay=lay.rotate(r.normal(0,2.4),center=(sz*.6,sz*1.2),resample=Image.BICUBIC);im.paste(255,(int(cx-sz*.5),int(cy-sz*1.4+r.normal(0,.0009*S))),lay);cx+=ff.getlength(ch)*(1.03 if ch!=" " else .8)
    m=warp(np.array(im),3.2,200+i);m=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)),iterations=2 if a not in(3,12,7) else 1);ink(cv2.GaussianBlur(m,(0,0),1.1),c,dn,gr_*.62)
im=Image.new("L",(w,hh),0);dr=ImageDraw.Draw(im);GF="/home/user/vanatest/immocare-reels/assets/fonts/Gabarito.ttf"
for tx,z,sz,wt in(("Auszug.",1.918,.050,800),("Alles wieder weiß.",1.858,.0265,700)):
    f=ImageFont.truetype(GF,int(sz*S));f.set_variation_by_axes([wt]);dr.text((w/2,(2.05-z)*S),tx,font=f,fill=255,anchor="mm")
ink(cv2.GaussianBlur(np.array(im),(0,0),1.2),(24,33,48),.97,.05)
# crayon house with sun, drawn at child height
def cray(pts,col,wd,seed):
    m=np.zeros((hh,w),np.uint8);r=np.random.default_rng(seed)
    for p in pts:
        p=np.array(p,float);q=np.concatenate([np.linspace(p[i],p[i+1],14,endpoint=False) for i in range(len(p)-1)]+[p[-1:]]);q+=.0011*np.cumsum(r.normal(size=q.shape),0)*.35;cv2.polylines(m,[(np.stack([(q[:,0]+.16)*S,(2.05-q[:,1])*S],1)*16).astype(np.int32)],False,255,wd,cv2.LINE_AA,4)
    ink(cv2.GaussianBlur(m,(0,0),1.6),col,.62,.62)
hx,hz=.028,.862
cray([[(hx-.026,hz-.030),(hx-.027,hz+.018),(hx+.027,hz+.019),(hx+.028,hz-.031),(hx-.027,hz-.029)]],(50,80,170),13,1);cray([[(hx-.034,hz+.018),(hx+.001,hz+.050),(hx+.036,hz+.017)]],(190,48,38),16,2);cray([[(hx-.006,hz-.030),(hx-.006,hz-.006),(hx+.009,hz-.005),(hx+.010,hz-.030)]],(120,70,40),11,3);cray([[(hx-.020,hz+.003),(hx-.020,hz+.012),(hx-.011,hz+.012),(hx-.011,hz+.003),(hx-.020,hz+.003)]],(50,80,170),8,4)
th=np.linspace(0,6.6,30);sx,sz_=-.052,.900;cray([[(sx+.010*np.cos(t),sz_+.010*np.sin(t)) for t in th]]+[[(sx+.014*np.cos(t),sz_+.014*np.sin(t)),(sx+.023*np.cos(t),sz_+.023*np.sin(t))] for t in np.arange(0,6.2,.79)],(226,150,20),13,5)
base=np.clip(base,0,255).astype(np.uint8);cv2.imwrite(O+"OLD.png",base[...,::-1]);cv2.imwrite(O+"old_s.jpg",cv2.resize(base[...,::-1],(w//5,hh//5),interpolation=cv2.INTER_AREA));cv2.imwrite(O+"crop.jpg",base[int(P(0,1.75)[1]):int(P(0,1.5)[1]),:,::-1]);print("ok")
