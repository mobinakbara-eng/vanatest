"""post.py EXRDIR OUTDIR [frames]: scene-linear dust, haze, light and film look. Everything is placed in world space and hidden by depth."""
import sys,glob,json,os,math,numpy as np,cv2,OpenEXR
cv2.setNumThreads(1);src,out=sys.argv[1:3];os.makedirs(out,exist_ok=True);OW,OH=1080,1920
SUN=-np.array([.74,-.52,-.36]);SUN/=np.linalg.norm(SUN);DC=np.float32([.60,.67,.75]);WARM=np.float32([1.10,.86,.62]);R=np.random.default_rng(4)
def fbm(n,s0,o,seed):
    r=np.random.default_rng(seed);a=np.zeros((n,n),np.float32);k=1.
    for i in range(o):
        s=s0*2**i;g=r.random((s,s)).astype(np.float32);a+=k*cv2.resize(np.pad(g,((0,1),(0,1)),"wrap"),(n,n),interpolation=cv2.INTER_CUBIC);k*=.55
    return (a-a.min())/(a.max()-a.min())
yy,xx=np.mgrid[-1:1:256j,-1:1:256j].astype(np.float32);SPR=[]
for i in range(14):                                               # smoke sprites: density + soft self-shading
    d=np.clip(1-np.hypot(xx*(1+.25*math.sin(i)),yy)+ (fbm(256,3,6,100+i)-.5)*1.5,0,1)*np.clip(1.15-np.hypot(xx,yy),0,1);d=np.clip(d*1.5,0,1)**1.35;b=cv2.GaussianBlur(d,(0,0),9);gx=cv2.Sobel(b,cv2.CV_32F,1,0,ksize=5);gy=cv2.Sobel(b,cv2.CV_32F,0,1,ksize=5);SPR.append((d,gx/abs(gx).max(),gy/abs(gx).max()))
HZ=fbm(1024,4,6,7)
def path(y):e=1/(1+np.exp(-(y+.95)/.20));return 1.36*e
# --- dust puffs: (birth, x,y,z, vx,vy,vz, size0, growth, alpha, life, sprite)
PF=[];FR={}
for p in glob.glob(src+"/*.json"):
    j=json.load(open(p));FR[int(os.path.basename(p)[:4])]=j
def frontT(y):return np.clip((y+50)/54*3.0,0,3.)
for y in np.arange(-56,2.5,.30):
    for k in range(2):PF.append((frontT(y)+R.uniform(-.06,.2),path(y)+R.normal(0,.7),y,R.uniform(0,.3),R.normal(1.0,1.4),R.normal(0,.8),R.uniform(.7,2.4),R.uniform(.35,.8),R.uniform(.9,1.9),R.uniform(.22,.6),R.uniform(1.8,4.5)))
for i in range(420):                                              # wind-driven ground dust all the time
    t0=R.uniform(-6,26);r=R.uniform(3,48);a=R.uniform(0,6.283);PF.append((t0,r*math.cos(a)-5,r*math.sin(a),R.uniform(-.1,.7),R.uniform(1.6,3.6),R.uniform(-.8,.3),R.uniform(.02,.25),R.uniform(.7,1.8),R.uniform(.35,.8),R.uniform(.10,.30),R.uniform(4,8)))
for i in range(200):                                              # dust breathing out of the crack
    t0=R.uniform(3,26);y=R.normal(-.5,9);PF.append((t0,path(y)+R.normal(0,.4),y,R.uniform(-1.8,-.2),R.uniform(.3,1.0),R.uniform(-.3,.2),R.uniform(.25,.7),R.uniform(.4,.9),R.uniform(.3,.6),R.uniform(.12,.30),R.uniform(3,6)))

MO={round(j["t"]*24):j["mouth"] for j in FR.values() if "mouth" in j}
def mouth(t):
    k=min(MO,key=lambda q:abs(q-t*24)) if MO else None;return MO.get(k)
NB=len(PF)
if MO:
    for c in range(3,26):
        t0=c/.95-.12
        if t0<3.9 or 10.3<t0<12.6 or 6.9<t0<7.9:continue
        for i in range(11):
            tb=t0+i*.045;m=mouth(tb);p,d=np.array(m[0]),np.array(m[1]);sp=R.uniform(.55,.95)*(1-.05*i);PF.append((tb,*(p+d*.015),*(d*sp+np.array([.22,.07,.05])+R.normal(0,.05,3)),R.uniform(.010,.018),R.uniform(.13,.22),R.uniform(.16,.30)*(1.25 if t0>13 else 1),R.uniform(.8,1.5)))
PF=np.array(PF);PS=R.integers(0,14,len(PF));PA=R.uniform(0,6.28,len(PF))
def rot(q):w,x,y,z=q;return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def proj(P,p,q,l,W,H):c=(P-np.array(p))@rot(q);d=-c[:,2];f=l/36*H;dd=np.maximum(d,1e-3);return W/2+c[:,0]/dd*f,H/2-c[:,1]/dd*f,d,f
G0=R.uniform(-1,1,(2600,3));G1=R.random((2600,2))
def film(x):                                                      # filmic curve with toe and long shoulder
    x=np.maximum(x,0);a,b,c,d,e=2.51,.03,2.43,.59,.14;return np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1)
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def do(f):
    j=FR[f];t=j["t"];fl=OpenEXR.File(f"{src}/{f:04d}.exr",separate_channels=True);C={k:v.pixels for i in range(len(fl.parts)) for k,v in fl.channels(i).items()}
    g=lambda s:next(v for k,v in C.items() if k.endswith(s));im=np.stack([g("Combined.R"),g("Combined.G"),g("Combined.B")],-1).astype(np.float32);Z=g("Depth.Z") if any(k.endswith("Depth.Z") for k in C) else g("Depth.V");Z=np.minimum(Z.astype(np.float32),900);H,W=Z.shape;Z=np.exp(cv2.medianBlur(cv2.medianBlur(np.log(np.maximum(Z,.05)),5),5))
    ins=8.4<=t<9.6 or 11.7<=t<13.2;eye=3.0<=t<4.95
    yv,xv=np.mgrid[0:H,0:W].astype(np.float32);fpx=j["l"]/36*H;V=np.stack([(xv-W/2)/fpx,-(yv-H/2)/fpx,-np.ones_like(xv)],-1)@rot(j["q"]).T.astype(np.float32);V/=np.linalg.norm(V,axis=-1,keepdims=True)
    # haze: thick near the ground, moving banks, glowing towards the sun
    L=50 if t<3 else 46;az=np.arctan2(V[...,1],V[...,0]);el=V[...,2];u=((az/6.2832*1024*2+t*14)%1024).astype(np.float32);v=((el*900-t*2)%1024).astype(np.float32);n=cv2.remap(HZ,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    ground=Z<800;zz=np.minimum(Z,420)/L*(.075+1.1*np.exp(-np.clip(el,0,1)*5.))*(.45+1.15*n);a=cv2.GaussianBlur(1-np.exp(-zz**1.2),(0,0),W/360);sg=np.clip((V*SUN).sum(-1),0,1);glow=.60+.25*sg**2;hz=DC*glow[...,None]+WARM*(.42*sg**7+1.1*sg**60)[...,None]
    im=im*(1-a[...,None])+hz*a[...,None]
    # ground blizzard: thin sheets of snow streaming low over the ice, evaluated on the plane
    tt=np.where(V[...,2]<-.004,-(j["p"][2]-.10)/np.minimum(V[...,2],-.004),1e6);hit=(tt>0)&(tt<Z+.6)&(tt<140);gx=j["p"][0]+V[...,0]*tt;gy=j["p"][1]+V[...,1]*tt;ca,sa=.914,.405;U=(gx*ca+gy*sa-t*5.2);Q=(-gx*sa+gy*ca)
    s1=cv2.remap(HZ,((U*15)%1024).astype(np.float32),((Q*70)%1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);s2=cv2.remap(HZ,(((U-t*1.2)*5+300)%1024).astype(np.float32),((Q*19)%1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    sd=np.clip((s1*.55+s2*.75-.66)*2.6,0,1)*np.clip(tt/4-.25,0,1)*np.clip((Z-tt)/.25+1,0,1)*hit;sd=np.where(hit,sd,0).astype(np.float32);sd=cv2.GaussianBlur(sd,(0,0),W/500)*.55;im=im*(1-sd[...,None])+DC*1.10*(.8+.5*sg**4)[...,None]*sd[...,None]
    # puffs, far to near
    ag=t-PF[:,0];ok=(ag>0)&(ag<PF[:,10]);I=np.nonzero(ok)[0]
    if len(I):
        q=PF[I];A=ag[I];dr=np.exp(-A*.9);P=np.stack([q[:,1]+q[:,4]*A,q[:,2]+q[:,5]*A,q[:,3]+q[:,6]*(1-dr)/.9],1);S=q[:,7]+q[:,8]*A;al=q[:,9]*np.minimum(1,A/.12)*(1-(A/q[:,10]))**1.2
        x,y,d,fp=proj(P,j["p"],j["q"],j["l"],W,H);Rm=rot(j["q"]);sv=SUN@Rm
        for k in np.argsort(-d):
            if d[k]<(.12 if I[k]>=NB else .35):continue
            r=S[k]/d[k]*fp;
            if r<1.5 or x[k]+r<0 or x[k]-r>W or y[k]+r<0 or y[k]-r>H:continue
            br=I[k]>=NB;fade=al[k]*min(1,max(0,d[k]-.12)/.25) if br else min(1,max(0,d[k]-.8)/6.)*al[k]*(.45 if (eye or ins) else 1)
            x0,x1,y0,y1=[int(z) for z in(max(0,x[k]-r),min(W,x[k]+r+1),max(0,y[k]-r),min(H,y[k]+r+1))]
            if x1-x0<2 or y1-y0<2:continue
            D,gx,gy=SPR[PS[I[k]]];c,s=math.cos(PA[I[k]]),math.sin(PA[I[k]]);X,Y=np.meshgrid((np.arange(x0,x1)-x[k])/r,(np.arange(y0,y1)-y[k])/r);mx=((X*c+Y*s)*.5+.5)*255;my=((-X*s+Y*c)*.5+.5)*255;rm=lambda q_:cv2.remap(q_,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)
            m=rm(D)*fade*np.clip((Z[y0:y1,x0:x1]-d[k])/(S[k]*.7)+.35,0,1);GX,GY=rm(gx),rm(gy);wx=GX*c-GY*s;wy=GX*s+GY*c;lit=np.clip(.62-(wx*sv[0]-wy*sv[1])*.9,.25,1.5);w=j and (.55+.6*max(0,-sv[2]));m=m[...,None]
            im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-m)+(DC*1.12)*(lit*w)[...,None]*m
    # flying grains with true motion streaks
    if not eye or t<3.05:
        B=np.array([2.6,2.6,1.7]) if t>=3 else np.array([3.5,7,2.]);p=np.array(j["p"]);ctr=p+(-rot(j["q"])[:,2])*(1.8 if t>3 else 4.);vel=np.array([5.2,1.6,-.55]);
        def at(tt):return ctr+((G0*B+vel*tt*(.6+.8*G1[:,:1])-ctr+B)%(2*B))-B
        xa,ya,da,_=proj(at(t-.010),j["p0"],j["q0"],j["l"],W,H);xb,yb,db,fp=proj(at(t+.010),j["p1"],j["q1"],j["l"],W,H);lay=np.zeros((H,W),np.float32);N_=750 if t<3 else 1700 if t>5 else 260
        for k in range(N_ if not ins else 700):
            if min(da[k],db[k])<.22 or not(-50<xb[k]<W+50 and -50<yb[k]<H+50) or db[k]>Z[int(np.clip(yb[k],0,H-1)),int(np.clip(xb[k],0,W-1))]:continue
            ln=math.hypot(xb[k]-xa[k],yb[k]-ya[k]);
            if ln>W*.5:continue
            sz=max(1,(.0014+.0036*G1[k,1]**3)/db[k]*fp);cv2.line(lay,(int(xa[k]*8),int(ya[k]*8)),(int(xb[k]*8),int(yb[k]*8)),float(min(.8,.75*sz/(sz+ln*.35))),max(1,int(sz)),cv2.LINE_AA,3)
        lay=cv2.GaussianBlur(lay,(0,0),.7)[...,None];im=im*(1-lay)+np.float32([.86,.91,.97])*lay
    im=cv2.resize(im,(OW,OH),interpolation=cv2.INTER_LANCZOS4);im=np.maximum(im,0)
    # lens: halation + bloom, vignette; then film stock
    hi=np.maximum(im-.75,0);im+=cv2.GaussianBlur(hi,(0,0),16)*np.float32([.30,.16,.07])+cv2.GaussianBlur(cv2.resize(im,(270,480)),(0,0),18)[...,None].reshape(480,270,3).repeat(4,0).repeat(4,1)*.05 if False else cv2.GaussianBlur(hi,(0,0),16)*np.float32([.30,.16,.07])
    Yv,Xv=np.mgrid[0:OH,0:OW].astype(np.float32);rr=((Xv/OW-.5)**2*1.1+(Yv/OH-.5)**2*1.25)*2;im*=(1-.55*np.clip(rr,0,1))[...,None]
    ev=float(os.environ.get("EV",".72"))*(1.75 if 8.4<=t<9.6 else 1.30 if eye else 1.12 if 11.7<=t<13.2 else 1.);im=film(im*ev);lu=(im@np.float32([.3,.59,.11]))[...,None];im=lu+(im-lu)*.86
    im+=np.float32([-.016,.002,.024])*(1-lu)**3*.9+np.float32([.012,.004,-.010])*lu**1.2*(1-lu)*3;im=np.clip(im,0,1)**(1/2.2);im=im+(ease(im)-im)*.50
    gr=np.random.default_rng(f).normal(0,1,(OH,OW)).astype(np.float32);gr=cv2.GaussianBlur(gr,(0,0),.75)*1.6;im+=(gr*.021*(1.15-lu[...,0]))[...,None]
    cv2.imwrite(f"{out}/{f:04d}.jpg",np.clip(im[...,::-1]*255,0,255).astype(np.uint8),[1,95]);return f
if __name__=="__main__":
    from multiprocessing import Pool
    F=[f for f in sorted(FR) if os.path.exists(f"{src}/{f:04d}.exr") and (len(sys.argv)<4 or str(f) in sys.argv[3].split(","))]
    with Pool(int(os.environ.get("NP","2"))) as p:
        for f in p.imap_unordered(do,F):pass
