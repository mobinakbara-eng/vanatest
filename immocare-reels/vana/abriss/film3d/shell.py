"""old facade -> loose pieces. tex/shell.npz : V (rest pos, metres), T (tris), side flag, piece offsets, centres, impact distance ; tex/CID.npy : piece id per mm of the wall"""
import numpy as np,cv2,sys,time
from scipy.spatial import Voronoi,Delaunay,cKDTree
from shapely.geometry import Polygon,Point,box as BX,MultiPolygon
from shapely import contains_xy
D="/tmp/claude-0/s/744028979632/scratchpad/ball/";t0=time.time();g=np.random.default_rng(4);IX,IZ=30.,335.                              # impact, mm
HO=np.load(D+"tex/HO.npy");H,W=HO.shape;S=W/500.;HO=cv2.GaussianBlur(HO,(0,0),.10*S)
size=lambda x,z:np.interp(np.hypot(x-IX,z-IZ),[0,30,60,110,200,420],[5.5,7.5,11,18,27,34])
# variable poisson disc
P=np.empty((0,2));tr=0;cand=np.stack([g.uniform(-250,250,60000),g.uniform(0,615,60000)],1);cand=np.r_[np.stack([IX+g.normal(0,45,30000),IZ+g.normal(0,45,30000)],1),cand];cand=cand[(abs(cand[:,0])<250)&(cand[:,1]>0)&(cand[:,1]<615)];sz=size(cand[:,0],cand[:,1]);o=np.argsort(sz+g.uniform(0,6,len(sz)));cell={};keep=[]
A=np.empty((3000,3));n=0
for i in o:
    x,z=cand[i];r=sz[i]*g.uniform(.72,1.05)
    if n and (np.hypot(A[:n,0]-x,A[:n,1]-z)<np.minimum(A[:n,2],r)*1.0+0*r).any():continue
    A[n]=(x,z,r);n+=1
P=A[:n,:2];print("pieces",n)
M=np.r_[P,P*[-1,1]+[-500,0],P*[-1,1]+[500,0],P*[1,-1],P*[1,-1]+[0,1230]];vo=Voronoi(M)
def nz(p,c,sd):                                                                                   # smooth vector noise at points (mm)
    r=np.random.default_rng(sd);G=r.normal(size=(2,int(640/c)+6,int(530/c)+6)).astype(np.float32);mx=((p[:,0]+258)/c).astype(np.float32);mz=((p[:,1]+8)/c).astype(np.float32);return np.stack([cv2.remap(G[k],mx[None],mz[None],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)[0] for k in(0,1)],1)
def warp(p,k):                                                                                     # broken edges; the outline of the house stays straight
    e=np.minimum(np.clip((250-abs(p[:,0]))/3,0,1),np.minimum(np.clip(p[:,1]/3,0,1),np.clip((615-p[:,1])/3,0,1)))[:,None];return p+e*k*(nz(p,9.,1)*.95+nz(p,3.2,2)*.42+nz(p,1.1,3)*.16)
WIN=BX(-41.7-15.8,317-.6,-41.7+15.8,372.6)
VV,TT,SD,OF,CE,RR=[],[],[],[0],[],[];nv=0;CID=np.zeros((616,500),np.int16);kk=0
for i in range(n):
    R=[v for v in vo.regions[vo.point_region[i]]];q=vo.vertices[R];r0=np.hypot(P[i,0]-IX,P[i,1]-IZ);st=float(np.interp(r0,[0,60,150,300],[.34,.42,.62,.85]));pts=[]
    for a,b in zip(q,np.roll(q,-1,0)):                                                             # same samples on both sides of an edge
        L=np.hypot(*(b-a));f=(tuple(a)<tuple(b));k=max(1,int(round(L/ .45)));u=np.linspace(0,1,k+1);e=(a+(b-a)*u[:,None]) if f else (b+(a-b)*u[::-1,None]);pts.append(e[:-1])
    pts=np.concatenate(pts);k=min(1.,size(*P[i])/13);pg=Polygon(warp(pts,1.));pg=pg if pg.is_valid else pg.buffer(0);pg=pg.difference(WIN)
    for pg in(pg.geoms if isinstance(pg,MultiPolygon) else [pg]):
        if pg.is_empty or pg.area<3 or pg.geom_type!='Polygon':continue
        rg_=[np.array(r.coords)[:-1] for r in[pg.exterior,*pg.interiors]];rg_=[r[np.r_[True,np.hypot(*np.diff(r,axis=0).T)>.05]] for r in rg_];x0,z0,x1,z1=pg.bounds;gx,gz=np.meshgrid(np.arange(x0+st*.5,x1,st),np.arange(z0+st*.5,z1,st));gp=np.stack([gx.ravel(),gz.ravel()],1);inn=pg.buffer(-st*.45);gp=gp[contains_xy(inn,gp[:,0],gp[:,1])] if not inn.is_empty else gp[:0]
        B=np.concatenate(rg_);nb=len(B);Q=np.r_[B,gp];d=Delaunay(Q).simplices;c=Q[d].mean(1);d=d[contains_xy(pg,c[:,0],c[:,1])];ar=np.cross(Q[d[:,1]]-Q[d[:,0]],Q[d[:,2]]-Q[d[:,0]]) if False else ((Q[d[:,1],0]-Q[d[:,0],0])*(Q[d[:,2],1]-Q[d[:,0],1])-(Q[d[:,1],1]-Q[d[:,0],1])*(Q[d[:,2],0]-Q[d[:,0],0]));d=d[abs(ar)>1e-5];ar=ar[abs(ar)>1e-5];d=np.where((ar<0)[:,None],d[:,[0,2,1]],d)      # counter-clockwise seen from -y
        h=cv2.remap(HO,((Q[:,0]+250)*S-.5).astype(np.float32)[None],((615-Q[:,1])*S-.5).astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0];yf=-h-4.;n1=nz(Q,7.,5)[:,0]*.55+nz(Q,2.2,6)[:,0]*.35+nz(Q,.9,7)[:,0]*.12;yb=np.maximum(yf+1.4,1.3+n1*1.1);yb=np.where(np.arange(len(Q))<nb,np.maximum(yf+1.2,yb-.5*abs(n1)),yb)
        m=len(Q);F=np.stack([Q[:,0],yf,Q[:,1]],1);K=np.stack([Q[:,0],yb,Q[:,1]],1);T=[d,d[:,::-1]+m];V=[F,K];s_=[np.zeros(m),np.ones(m)];a0=0;base=2*m
        for r in rg_:                                                                              # broken side: own vertices, three rows
            j=np.arange(len(r))+a0;a0+=len(r);rows=[F[j],F[j]*.5+K[j]*.5+np.stack([n1[j]*.10,0*j,n1[j]*.10],1),K[j]];V+=rows;s_+=[np.ones(len(r))]*3;j0=np.arange(len(r));j1=np.roll(j0,-1);l=len(r)
            for a in(0,1):T+=[np.stack([base+a*l+j0,base+a*l+l+j1,base+a*l+j1],1),np.stack([base+a*l+j0,base+a*l+l+j0,base+a*l+l+j1],1)]
            base+=3*l
        V=np.concatenate(V);T=np.concatenate(T)[:,::-1] if False else np.concatenate(T);VV.append(V);TT.append(T);SD.append(np.concatenate(s_));OF.append(OF[-1]+len(V));CE.append((pg.centroid.x,float((yf.mean()+yb.mean())/2),pg.centroid.y));RR.append(np.sqrt(pg.area/np.pi))
        xi=np.clip((np.round(Q[:,0]-.5)+250).astype(int),0,499);zi=np.clip(np.round(Q[:,1]).astype(int),0,615);CID[zi,xi]=kk+1;kk+=1
E_=CID==0;ix=cv2.distanceTransformWithLabels(E_.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1];lab=np.zeros(ix.max()+1,np.int16);lab[ix[~E_]]=CID[~E_];CID=lab[ix]-1
TO=np.cumsum([0]+[len(t) for t in TT]);np.savez(D+"tex/shell.npz",V=(np.concatenate(VV)*.001).astype(np.float32),T=np.concatenate(TT).astype(np.int32),sd=np.concatenate(SD).astype(np.float32),OF=np.array(OF),TO=TO,CE=np.array(CE)*.001,RR=np.array(RR)*.001);np.save(D+"tex/CID.npy",CID)
print("cells",kk,"verts",OF[-1],"tris",TO[-1],round(time.time()-t0,1),"s")
r=np.random.default_rng(1).integers(60,255,(kk,3)).astype(np.uint8);cv2.imwrite(D+"t/cells.png",r[CID][::-1])
