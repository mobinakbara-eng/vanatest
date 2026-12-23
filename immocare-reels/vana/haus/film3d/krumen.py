"""loose plaster falling in front of the old wall, drawn onto the finished plates: same camera and roller as haus.py, facets shaded by the same light, soft shadow on the wall, motion blur from sub-frames.
from krumen import krumen ; im=krumen(im,f)      |  python krumen.py DIR OUT.png f,f,f  (test sheet)"""
import cv2,sys,math,numpy as np
from scipy.interpolate import PchipInterpolator as PI
D="/tmp/claude-0/s/744028979632/scratchpad/haus/";FPS=24;S=open(D+"src/haus_v1.py").read();sm=lambda x:(lambda k:k*k*k*(k*(6*k-15)+10))(min(1,max(0,x)));Vector=lambda v:np.array(v,float)
exec(S[S.index("KT=["):S.index("# ================= node helper")]);exec(S[S.index("nz_=lambda"):S.index("cd=bpy.data.cameras")])
g=np.random.default_rng(8);CH=[];G_=1.7;SHUT=.36;SUB=19;LI=np.array([-.80,-.36,.30]);LI/=np.linalg.norm(LI)
def flake(sz):                                                                                   # flat broken piece, front painted grey, core sandy
    n=int(g.integers(7,12));a=np.sort(g.uniform(0,2*np.pi,n));rad=g.uniform(.6,1.,n);P=np.stack([np.cos(a)*rad,np.sin(a)*rad*g.uniform(.5,.95)],1)*sz/2;th=sz*g.uniform(.16,.34)+.00008
    V=np.array([(x,-th/2,z) for x,z in P]+[(x*k,th/2,z*k) for (x,z),k in zip(P,g.uniform(.70,1.06,n))]+[(0,-th*.55,0),(0,th/2*g.uniform(1.,1.5),0)]);F=[]
    fr=np.array([172,178,182.])*g.uniform(.72,1.15);co=np.array([148,168,184.])*g.uniform(.72,1.2)                          # BGR, display values of the wall
    for i in range(n):
        j=(i+1)%n;F+=[((i,j,2*n),fr*g.uniform(.9,1.08)),((j+n,i+n,2*n+1),co*g.uniform(.82,1.12)),((i,i+n,j+n,j),co*g.uniform(.8,1.1))]
    return V,F
def shed(t0,x,z,sz):big=min(1,sz/.002);CH.append((*flake(sz),t0,x,-.0012-sz*.4,z,g.normal(0,.012),-g.uniform(.004,.030),g.uniform(-9,9,3)*(1.4-big*.75),g.uniform(0,6,3)*np.array([.25,1,.25]),sz))
size=lambda med:float(np.clip(med*g.lognormal(0,.62),.00026,.0062))
for T,x,n in((-.17,-.158,46),(.05,-.098,26),(.36,-.140,20),(.62,-.112,60)):                                     # first pieces are already in the air in frame 0
    for i in range(n):shed(T+g.gamma(1.6,.055),x+g.normal(0,.020),.6165+g.normal(0,.004),size(.0015 if i%3 else .0005))
for T,x,z,sz in((-.20,-.172,.614,.0072),(-.10,-.146,.616,.0055),(.06,-.090,.616,.0060),(.37,-.150,.616,.0050),(.62,-.128,.617,.0085),(.68,-.092,.617,.0062),(1.10,-.150,None,.0070),(1.32,-.176,None,.0064),(1.60,-.112,None,.0075),(1.86,-.080,None,.0068),(2.25,-.165,None,.0064),(2.62,-.150,None,.0048),(3.2,-.105,None,.0055)):shed(T,x,z or float(Z1(T))-R*.92,sz)
t_=1.0
while t_<4.6:                                                                                    # the roller strips whatever is loose
    v_=abs(float(Z1(t_+.02)-Z1(t_)))/.02;t_+=g.exponential(1/(22+420*v_));z_=float(Z1(min(t_,T1)))
    if z_<.61:shed(t_,-.125+g.uniform(-.105,.105),z_-R*.90,size(.0014 if g.random()<.6 else .0005))
def rot(e):
    c,s=np.cos(e),np.sin(e);X=np.array([[1,0,0],[0,c[0],-s[0]],[0,s[0],c[0]]]);Y=np.array([[c[1],0,s[1]],[0,1,0],[-s[1],0,c[1]]]);Z=np.array([[c[2],-s[2],0],[s[2],c[2],0],[0,0,1]]);return Z@Y@X
class Cam:
    def __init__(c,t,W,H):
        p,tg,_,ro=cam(t);f=tg-p;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f);a=math.radians(ro);c.r=math.cos(a)*r+math.sin(a)*u;c.u=-math.sin(a)*r+math.cos(a)*u;c.f=f;c.p=p;c.k=45/36*H;c.W=W;c.H=H
    def __call__(c,X):v=X-c.p;d=v@c.f;return np.stack([c.W/2+c.k*(v@c.r)/d,c.H/2-c.k*(v@c.u)/d],-1)
def fill(img,P,col):cv2.fillConvexPoly(img,np.round(P*16).astype(np.int32),col,cv2.LINE_AA,4)
def krumen(im,f,full=False):
    H,W=im.shape[:2];t0=f/FPS;A=[c for c in CH if t0+.02>c[2] and t0-c[2]<.62]
    if not A or t0>5.2:return im
    bg=(im.astype(np.float32)/255)**2.2;acc=np.zeros((H,W,3),np.float32);al=np.zeros((H,W),np.float32);sh=np.zeros((H,W),np.float32)
    for k in range(SUB):
        t=t0+(k/(SUB-1)-.5)*SHUT/FPS;C=Cam(t,W,H);col=np.zeros((H,W,3),np.uint8);m=np.zeros((H,W),np.uint8);s=np.zeros((H,W),np.uint8)
        for V,F,tb,x,y,z,vx,vy,w,r0,sz in A:
            u=t-tb
            if u<0:continue
            Q=V@rot(r0+w*u).T+np.array([x+vx*(1-math.exp(-u*3))/1.5,y+vy*u,z-.5*G_*u*u]);p=C(Q)
            if p[:,1].min()>H+5 or p[:,1].max()<-5:continue
            q=Q-LI*(Q[:,1:2]/LI[1]);fill(s,cv2.convexHull(C(q).astype(np.float32))[:,0],255)                          # shadow falls right and down on the wall
            hull=cv2.convexHull(p.astype(np.float32))[:,0];fill(m,hull,255)
            for ix,c in F:
                a=Q[list(ix)];n=np.cross(a[1]-a[0],a[2]-a[0]);n/=np.linalg.norm(n)+1e-12;n=n if n@(a.mean(0)-Q.mean(0))>0 else -n
                if n@(a.mean(0)-C.p)>=0:continue
                fill(col,p[list(ix)],[float(min(255,v)) for v in c*(.60+.16*n[2]+.52*max(0,n@LI))])
        X,li,Z=roll(t);an=np.linspace(0,2*np.pi,40);cy=np.concatenate([np.stack([np.full(40,X+e),-(R-GAP)-li+R*np.cos(an),Z+R*np.sin(an)],1) for e in(-.125,.125)]);ro=np.zeros((H,W),np.uint8);fill(ro,cv2.convexHull(C(cy).astype(np.float32))[:,0],255);keep=1-ro.astype(np.float32)/255
        a=m.astype(np.float32)/255*keep;acc+=(col.astype(np.float32)/255)**2.2*keep[...,None]*(m>0)[...,None];al+=a;sh+=s.astype(np.float32)/255*keep
    al/=SUB;acc/=SUB;sh=cv2.GaussianBlur(sh/SUB,(0,0),W/720*2.0)*.78;o=bg*(1-sh[...,None]*(1-al[...,None]))*(1-al[...,None])+acc;return (np.clip(o,0,1)**(1/2.2)*255+.5).astype(np.uint8)
if __name__=="__main__":
    import time;L=[];t1=time.time()
    for f in sys.argv[3].split(","):L.append(krumen(cv2.imread(f"{sys.argv[1]}/{int(f):04d}.png"),int(f)))
    print(len(CH),"flakes, %.1f s per frame"%((time.time()-t1)/len(L)));cv2.imwrite(sys.argv[2],np.hstack(L))
