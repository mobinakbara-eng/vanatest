"""staub.py : dust as a real volume. puffs fly like the pieces, are splatted with their own noise into a 3D grid, lit through the grid, then marched in front of the picture (depth from Cycles)
usage: staub.py IN OUT f0 f1 [part n]"""
import sys,os,math,numpy as np,cv2,numba as nb
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import zeit as ZT
from zeit import TI,TS,DT,IMP,tau,itau,FPS
nb.set_num_threads(int(os.environ.get("THR","2")))
# noise volume, tiling
def fbm(n,sd):
    r=np.random.default_rng(sd);F=np.fft.rfftn(r.normal(size=(n,)*3));k=np.fft.fftfreq(n)*n;kz=np.fft.rfftfreq(n)*n;K=np.sqrt(k[:,None,None]**2+k[None,:,None]**2+kz[None,None,:]**2);K[0,0,0]=1;A=np.where(K<2.5,0,K**-2.35);v=np.fft.irfftn(F*A,s=(n,)*3,axes=(0,1,2));v=(v-v.mean())/v.std();return np.clip(.5+v*.22,0,1).astype(np.float32)
N=fbm(96,5)
GRD=lambda q:(np.array([IMP[0]-.20,-.285,IMP[1]-.19]),.0016,(250,180,240)) if q<ZT.TAUS+.02 else (np.array([-.36,-.46,0.]),.0030,(240,157,230))                                              # grid: x,y,z
# puffs
g=np.random.default_rng(8);P=[]
def puff(c0,v0,tc,r0,gr,life,dens,rise,warm=0.):P.append((*c0,*v0,tc,r0,gr,life,dens,rise,*g.uniform(0,96,3),g.uniform(-1,1)))
for i in range(620):                                                                               # the hit: thin jets that fray out, a few of them thick
    a=g.uniform(0,6.283);q=.060*math.sqrt(g.random());d=np.array([math.cos(a),0,math.sin(a)]);sp=g.lognormal(-.45,.55);v=d*sp*g.uniform(.5,1.05)+np.array([0,-g.uniform(.10,.95),.08])*sp;big=g.random()<.25
    for k in range(3):puff((IMP[0]+q*d[0],-.010,IMP[1]+q*d[2]),v*(1-.17*k)+g.normal(0,.03,3),q/6.+.003*k,g.uniform(.0022,.0050)*(1+.8*big),g.uniform(.014,.030)*(1+.55*big),g.uniform(.5,1.2),g.uniform(.35,.95)*(1.25 if big else 1.),.02)
Z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../tex/shell.npz"));CE=Z["CE"];RR=Z["RR"];TC,RI=ZT.loose(CE[:,0],CE[:,2],np.random.default_rng(31),len(CE))
for c in range(len(CE)):                                                                           # every piece that breaks away smokes
    if TC[c]<ZT.TAUS or g.random()<.30:continue
    for k in range(1+int(RR[c]>.007)):v=np.array([g.normal(0,.10),-g.uniform(.05,.34),-g.uniform(.05,.45)]);puff(CE[c]+[0,-.010,0],v,TC[c]+g.uniform(0,.12),g.uniform(.008,.016),g.uniform(.026,.052),g.uniform(.45,.95),g.uniform(.12,.42),-.02)
for i in range(420):                                                                               # rolls up from the street where the rubble lands
    x=g.uniform(-.27,.27);tc=ZT.TAUS+.38+abs(x-IMP[0])*1.2+g.uniform(0,.55);puff((x,-g.uniform(.02,.12),.012),(g.normal(0,.22)+x*.6,-g.uniform(.1,.75),g.uniform(.10,.55)),tc,g.uniform(.012,.022),g.uniform(.050,.085),g.uniform(.8,1.7),g.uniform(.45,1.0),.05)
P=np.array(P,np.float32);PM=P;P=[];tb=tau(9.27)                                                     # she blows the dust off the sill
for i in range(230):
    x=-.0417+g.uniform(-.0145,.0145);d=g.uniform(0,.30);sp=g.uniform(.35,1.1)*(1-.5*d/.3);puff((x,-.0085-g.uniform(0,.006),.3165),((x+.0417)*3.5*sp+g.normal(0,.025),-.36*sp,g.uniform(.0,.075)),tb+d,g.uniform(.0010,.0024),g.uniform(.006,.017),g.uniform(.40,.85),g.uniform(.4,1.),-.010)
PW=np.array(P,np.float32);print("puffs",len(PM),len(PW))
@nb.njit(fastmath=True,cache=True)
def nse(N,x,y,z):
    n=N.shape[0];fx=math.floor(x);fy=math.floor(y);fz=math.floor(z);a=x-fx;b=y-fy;c=z-fz;i=int(fx)%n;j=int(fy)%n;k=int(fz)%n;i1=(i+1)%n;j1=(j+1)%n;k1=(k+1)%n
    return ((N[i,j,k]*(1-c)+N[i,j,k1]*c)*(1-b)+(N[i,j1,k]*(1-c)+N[i,j1,k1]*c)*b)*(1-a)+((N[i1,j,k]*(1-c)+N[i1,j,k1]*c)*(1-b)+(N[i1,j1,k]*(1-c)+N[i1,j1,k1]*c)*b)*a
@nb.njit(fastmath=True,cache=True)
def splat(P,u0,D,N,g0,vx):
    nx,ny,nz=D.shape
    for q in range(P.shape[0]):
        p=P[q];u=u0-p[6]
        if u<=0 or u>p[9]*1.9:continue
        e=(1-math.exp(-4.2*u))/4.2;cx=p[0]+p[3]*e;cy=p[1]+p[4]*e-.02*u;cz=p[2]+p[5]*e+p[11]*u
        r=p[7]+p[8]*(1-math.exp(-2.6*u));fade=min(1.,u/.03)*max(0.,1-u/(p[9]*1.9))**1.3;de=p[10]*fade*(p[7]+.012)/(r+.004)*1.15
        if cz<r*.3:cz=r*.3
        i0=max(0,int((cx-r-g0[0])/vx));i1=min(nx-1,int((cx+r-g0[0])/vx)+1);j0=max(0,int((cy-r-g0[1])/vx));j1=min(ny-1,int((cy+r-g0[1])/vx)+1);k0=max(0,int((cz-r-g0[2])/vx));k1=min(nz-1,int((cz+r-g0[2])/vx)+1);f=13./r;w=p[15]*u*1.3;cw=math.cos(w);sw=math.sin(w)
        for i in range(i0,i1+1):
            x=(g0[0]+(i+.5)*vx-cx)
            for j in range(j0,j1+1):
                y=(g0[1]+(j+.5)*vx-cy)
                for k in range(k0,k1+1):
                    z=(g0[2]+(k+.5)*vx-cz);d2=(x*x+y*y+z*z)/(r*r)
                    if d2>=1:continue
                    xr=x*cw-z*sw;zr=x*sw+z*cw;n=nse(N,xr*f+p[12],y*f+p[13],zr*f+p[14]);v=(1-math.sqrt(d2))*1.75-(1-n)*1.55+.08
                    if v>0:D[i,j,k]+=de*min(1.,v*1.6)
@nb.njit(fastmath=True,parallel=True,cache=True)
def light(D,L,sg,vx,lx,ly,lz):                                                                     # light falls from above front left: march from every second voxel
    nx,ny,nz=D.shape
    for a in nb.prange(L.shape[0]):
        for b in range(L.shape[1]):
            for c in range(L.shape[2]):
                x=a*2+.5;y=b*2+.5;z=c*2+.5;s=0.;st=2.2
                for q in range(16):
                    x+=lx*st;y+=ly*st;z+=lz*st;i=int(x);j=int(y);k=int(z)
                    if i<0 or j<0 or k<0 or i>=nx or j>=ny or k>=nz:break
                    s+=D[i,j,k]*st;st*=1.13
                L[a,b,c]=math.exp(-s*sg*vx)
@nb.njit(fastmath=True,cache=True)
def tri(D,x,y,z):
    nx,ny,nz=D.shape;x-=.5;y-=.5;z-=.5
    if x<0 or y<0 or z<0 or x>=nx-1 or y>=ny-1 or z>=nz-1:return 0.
    i=int(x);j=int(y);k=int(z);a=x-i;b=y-j;c=z-k
    return ((D[i,j,k]*(1-c)+D[i,j,k+1]*c)*(1-b)+(D[i,j+1,k]*(1-c)+D[i,j+1,k+1]*c)*b)*(1-a)+((D[i+1,j,k]*(1-c)+D[i+1,j,k+1]*c)*(1-b)+(D[i+1,j+1,k]*(1-c)+D[i+1,j+1,k+1]*c)*b)*a
@nb.njit(fastmath=True,parallel=True,cache=True)
def march(D,L,N,ZB,o,R,U,F,hx,hy,g0,vx,sg,out,jit,wp,wa,near,wn):
    h,w=ZB.shape;nx,ny,nz=D.shape
    for v in nb.prange(h):
        for u in range(w):
            a=(2*(u+.5)/w-1)*hx;b=(1-2*(v+.5)/h)*hy;dx=F[0]+R[0]*a+U[0]*b;dy=F[1]+R[1]*a+U[1]*b;dz=F[2]+R[2]*a+U[2]*b;l=math.sqrt(dx*dx+dy*dy+dz*dz);dx/=l;dy/=l;dz/=l;zb=ZB[v,u]*l
            t0=near;t1=zb;og=(o[0]-g0[0],o[1]-g0[1],o[2]-g0[2]);dd=(dx,dy,dz);ex=(nx*vx,ny*vx,nz*vx)
            for q in range(3):
                if abs(dd[q])<1e-7:
                    if og[q]<0 or og[q]>ex[q]:t1=-1.
                    continue
                m=-og[q]/dd[q];n=(ex[q]-og[q])/dd[q]
                if m>n:m,n=n,m
                t0=max(t0,m);t1=min(t1,n)
            T=1.;S=0.;W=0.
            if t1>t0:
                st=max(vx*1.1,(t1-t0)/150.);t=t0+st*jit[v%64,u%64]
                while t<t1:
                    x=(og[0]+dx*t)/vx;y=(og[1]+dy*t)/vx;z=(og[2]+dz*t)/vx;d=tri(D,x,y,z)
                    if d>.004:
                        n=nse(N,x*wn,y*wn,z*wn);n=.65*n+.35*nse(N,x*wn*2.7,y*wn*2.7,z*wn*2.7);d=max(0.,d*(2.3*n-.15)-.03);d*=min(1.,(t-near)/.05)*min(1.,(t1-t)/.010+.15)
                        al=1-math.exp(-d*sg*st);li=tri(L,x*.5+.25,y*.5+.25,z*.5+.25);X=og[0]+g0[0]+dx*t-wp[0];Y=og[1]+g0[1]+dy*t-wp[1];Zz=og[2]+g0[2]+dz*t-wp[2];q2=X*X+Y*Y+Zz*Zz
                        S+=T*al*li;W+=T*al*wa*.0016/(q2+.0016);T*=1-al
                        if T<.01:break
                    t+=st
            out[v,u,0]=T;out[v,u,1]=S;out[v,u,2]=W
def basis(t):
    p,tg,ln,ro=ZT.cam(t);F=tg-p;F=F/np.linalg.norm(F);R=np.cross(F,[0,0,1.]);R/=np.linalg.norm(R);U=np.cross(R,F);a=math.radians(ro);R2=R*math.cos(a)+U*math.sin(a);U2=-R*math.sin(a)+U*math.cos(a);return p,R2,U2,F,ln
jit=np.random.default_rng(2).random((64,64)).astype(np.float32);LT=np.array([-.35,-.62,.70]);LT/=np.linalg.norm(LT)
def layer(q,t,G0,VX,GN,PP,sg,zz,h,w,wn):
    D=np.zeros(GN,np.float32);splat(PP,q,D,N,G0.astype(np.float32),VX)
    if D.max()<=0:return None
    L=np.ones(tuple(n//2 for n in GN),np.float32);light(D,L,sg*1.05,VX,*LT);sub=[-.18,0,.18] if ZT.shake(t)>.12 else [0];o_=np.zeros((h,w,3),np.float32)
    for k in sub:p,R,U,F,ln=basis(t+k/FPS);out=np.empty((h,w,3),np.float32);hy=18./ln;march(D,L,N,zz,p,R,U,F,hy*w/h,hy,G0,VX,sg,out,jit,np.array([-.0417,-.004,.352]),1.*(t>ZT.TL),.045,wn);o_+=out/len(sub)
    return o_
def frame(f,img,zb,sc=1):
    t=f/FPS;q=tau(t);LY=[]
    if 0<q<=4.2:LY.append((*GRD(q),PM,float(os.environ.get("SIG","74"))*(1-.84*ZT.sm((q-.03)/.15)*(1-ZT.sm((q-ZT.TAUS)/.25)))))
    if tb<q<tb+1.9:LY.append((np.array([-.0417-.080,-.185,.262]),.0011,(146,170,110),PW,46.*(1-.55*ZT.sm((q-tb)/.7))))
    if not LY:return img
    H,W=img.shape[:2];h,w=zb.shape;zz=cv2.medianBlur(zb.astype(np.float32),3);rate=(tau(t+.02)-tau(t-.02))/.04;fast=ZT.sm((rate-.25)/.5)*(1-ZT.sm((t-8.3)/.4))
    if fast>.05:zz=cv2.erode(zz,np.ones((3,3),np.uint8))                                              # pieces are blurred by their speed, their depth is not
    gd=ZT.sm((t-TS)/1.8);am=np.array([.090,.092,.098])*(1-gd)+np.array([.150,.135,.120])*gd;su=np.array([.40,.392,.375])*(1-gd)+np.array([.78,.62,.42])*gd;wm=np.array([.95,.50,.18]);x=(img[...,::-1].astype(np.float32)/255)**2.2
    for G0,VX,GN,PP,sg in LY:
        o_=layer(q,t,G0,VX,GN,PP,sg,zz,h,w,1.15*VX/.0030)
        if o_ is None:continue
        o_=cv2.GaussianBlur(o_,(0,0),(.8+2.2*fast)*h/480);o_=cv2.resize(o_,(W,H),interpolation=cv2.INTER_CUBIC);T=np.clip(o_[...,:1],0,1);x=x*T+(1-T)*am+o_[...,1:2]*su+o_[...,2:3]*wm*.20
    return (np.clip(x,0,1)**(1/2.2)*255+.5).astype(np.uint8)[...,::-1]
if __name__=="__main__":
    I,O=sys.argv[1:3];fs=[int(a) for a in sys.argv[3].split(",")] if "," in sys.argv[3] else list(range(int(sys.argv[3]),int(sys.argv[4])+1));k,n=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (0,1);os.makedirs(O,exist_ok=True);import time
    for f in fs[k::n]:
        fn=f"{I}/{f:04d}.png"
        if not os.path.exists(fn):continue
        a=time.time();i=cv2.imread(fn);cv2.imwrite(f"{O}/{f:04d}.png",frame(f,i,np.load(f"{I}/{f:04d}.z.npy").astype(np.float32)));print(f,round(time.time()-a,2),flush=True)
