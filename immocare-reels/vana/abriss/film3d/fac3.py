"""facade maps, 1:40 Berlin house. x -250..250 mm, z 0..615 mm. python fac.py [S px/mm]"""
import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
S=float(sys.argv[1]) if len(sys.argv)>1 else 5.;D="/tmp/claude-0/s/744028979632/scratchpad/ball/";P="/tmp/claude-0/s/744028979632/scratchpad/haus/ph/";W,H=int(500*S),int(615*S);cv2.setNumThreads(4)
X=((np.arange(W)+.5)/S-250).astype(np.float32)[None];Z=(615-(np.arange(H)+.5)/S).astype(np.float32)[:,None];ax=np.array([-208.3,-125,-41.7,41.7,125,208.3]);FL=[115,207,299,391];g=np.random.default_rng(11)
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)).astype(np.float32)
def noise(cell,sd,oct=4,ay=1.):                                                                    # value noise, cell in mm
    r=np.random.default_rng(sd);o=np.zeros((H,W),np.float32);a=1.;n=0
    for k in range(oct):
        c=cell/2**k;q=r.random((max(2,int(615/(c*ay))+3),max(2,int(500/c)+3))).astype(np.float32);o+=a*cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);n+=a;a*=.5
    return o/n
def tile(f,mm,gray=False,off=(0,0)):
    im=cv2.imread(P+f,cv2.IMREAD_UNCHANGED);im=im.astype(np.float32)/(65535. if im.dtype==np.uint16 else 255.)
    if gray and im.ndim==3:im=im[...,0]
    n=int(mm*S);im=cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA if n<im.shape[0] else cv2.INTER_CUBIC);ny,nx=H//n+2,W//n+2;im=np.tile(im,(ny,nx)+((1,) if im.ndim==3 else ()));return im[int(off[1]*S):,int(off[0]*S):][:H,:W]
box=lambda x0,x1,z0,z1,e=.35:sm(x0-e,x0+e,X)*sm(-x1-e,-x1+e,-X)*sm(z0-e,z0+e,Z)*sm(-z1-e,-z1+e,-Z)
def sd_arch(cx,w,z0,zs):                                                                           # signed distance-ish of an arched opening (<0 inside)
    dx=np.abs(X-cx);up=np.sqrt(dx**2+np.clip(Z-zs,0,None)**2)-w/2;return np.maximum(up,z0-Z)
def sd_rect(cx,w,z0,z1):return np.maximum(np.abs(X-cx)-w/2,np.maximum(z0-Z,Z-z1))
# ---------------------------------------------------------------- new
hn=np.zeros((H,W),np.float32);st=np.zeros((H,W),np.float32);op=np.zeros((H,W),np.float32)            # height, stucco mask, opening
def add(m,h,s=1.):
    global hn,st
    hn=np.maximum(hn,h*m) if h>0 else hn+h*m;st=np.maximum(st,m*s)
gf=sm(-114,-113,-Z)
hn+=gf*1.0;st=np.maximum(st,gf*.55)
jz=np.abs(((Z-12)%10)-5);hn-=gf*sm(1.1,.2,5-jz)*.9*(Z>12)
k=np.floor((Z-12)/10)%2;jx=np.abs(((X+k*11)%22)-11);hn-=gf*sm(1.0,.2,11-jx)*.8*(Z>12);add(box(-251,251,-1,11),2.4,.8)
def belt(z,h,p,dent=0):
    global hn
    q=np.clip((Z-(z-h))/(2*h),0,1);pr=np.where(q<.25,.35,np.where(q<.5,.35+.4*np.sin((q-.25)/.25*np.pi/2),np.where(q<.85,1.,.7)));m=((Z>z-h)&(Z<z+h)).astype(np.float32);add(m,1,1);hn=np.where(m>0,pr*p,hn)
    if dent:add(((np.abs(((X)%5)-2.5)<1.5)&(Z>z-h-3.4)&(Z<z-h)).astype(np.float32),p*.62)
belt(115,3.6,2.8,1);belt(207,1.9,1.7);belt(299,1.9,1.7);belt(391,2.2,1.9);belt(484,2.8,2.4,1)
for s in(-1,1):
    for i,z in enumerate(np.arange(120,480,9.2)):w=12 if i%2 else 8;add(box(*(sorted((s*250,s*(250-w)))),z,z+8.2,.4),1.1)
for fi,b in enumerate(FL):
    for cx in ax:
        z0,z1=b+18,b+73;d=sd_rect(cx,30,z0,z1);fr=((d<5)&(d>0)&(Z>z0-1)).astype(np.float32);add(fr,1.,1);hn=np.where(fr>0,.9+.7*np.exp(-((d-4.2)/.55)**2)+.45*np.exp(-((d-1.0)/.5)**2),hn)
        add(box(cx-20.5,cx+20.5,b+14.2,b+17.9),3.2);add(box(cx-19.5,cx+19.5,b+12.9,b+14.3),2.0)
        for e in(-16,16):add(box(cx+e-1.6,cx+e+1.6,b+7,b+13),1.7)
        if fi<3:add(box(cx-12.5,cx+12.5,b+4.6,b+12),.55,.7)
        t=z1+5
        if fi==0:                                                                                    # triangular pediment
            xx=np.abs(X-cx);tr=t+9.5-xx*(9.5/22);rim=((xx<22)&(Z>t)&(Z<tr+1.2)).astype(np.float32);inn=((xx<17)&(Z>t+2.2)&(Z<tr-1.9)).astype(np.float32);add(rim,3.0);hn=np.where(inn>0,1.1+.9*np.exp(-(xx/3.)**2-((Z-t-4.4)/1.5)**2),hn)
        elif fi==1:                                                                                  # segmental
            xx=X-cx;R_=30.;zc=t+8.5-R_;rr=np.sqrt(xx**2+(Z-zc)**2);rim=((np.abs(xx)<21.5)&(Z>t)&(rr<R_+1)).astype(np.float32);inn=((np.abs(xx)<16.5)&(Z>t+2.2)&(rr<R_-2.)).astype(np.float32);add(rim,2.9);sh=np.abs(np.sin(np.arctan2(xx,Z-t-1.5)*7));hn=np.where(inn>0,1.+.8*sh*np.exp(-((rr-R_+4)/5)**2),hn)
        elif fi==2:add(box(cx-21.5,cx+21.5,t+.8,t+4),2.8);add(box(cx-20,cx+20,t-.6,t+.9),1.7);[add(box(cx+e-1.7,cx+e+1.7,t-7,t),1.9) for e in(-18.5,18.5)]
        else:add(box(cx-20.5,cx+20.5,t-.4,t+2),1.9);xx=np.abs(X-cx);add(((xx<2.2+(Z-t+5)*.16)&(Z>t-5.4)&(Z<t+3)).astype(np.float32),2.5)
        op=np.maximum(op,(d<0).astype(np.float32))
RW=[(cx,529,9.) for cx in ax]                                                                       # round attic windows
for cx,cz,r in RW:
    d=np.sqrt((X-cx)**2+(Z-cz)**2)-r;fr=((d>0)&(d<4.6)).astype(np.float32);add(fr,1.);a_=np.arctan2(Z-cz,X-cx);hn=np.where(fr>0,1.+1.5*np.sqrt(np.clip(1-((d-2.3)/2.3)**2,0,1))*(1-.16*(np.cos(a_*22)>0)),hn);op=np.maximum(op,(d<0).astype(np.float32))
def swag(x0,x1,z,sag):                                                                              # garland of leaves
    n=34
    for i in range(n+1):
        u=i/n;x=x0+(x1-x0)*u;zz=z-sag*4*u*(1-u);r=1.0+1.3*4*u*(1-u)
        for j in range(3):an=i*2.4+j*2.1;add(np.exp(-(((X-x-np.cos(an)*r*.6)/(r*.62))**2+((Z-zz-np.sin(an)*r*.6)/(r*.62))**2)).astype(np.float32),2.2)
def loc(f,x0,x1,z0,z1):                                                                             # run a stamp only on a window of the maps
    global X,Z,hn,st
    a,b=max(0,int((x0+250)*S)),min(W,int((x1+250)*S));c,d=max(0,int((615-z1)*S)),min(H,int((615-z0)*S));K=(X,Z,hn,st);X,Z=X[:,a:b],Z[c:d];hn,st=hn[c:d,a:b].copy(),st[c:d,a:b].copy();f();q=(hn,st);X,Z,hn,st=K;hn[c:d,a:b],st[c:d,a:b]=q
mids=[(-250-0+0,-208.3-14)]+[]
for a,b in zip(ax[:-1],ax[1:]):
    loc(lambda:swag(a+17,b-17,543,11),a+10,b-10,520,556);c=(a+b)/2
    def ros(x=c,z=509):
        rr=np.sqrt((X-x)**2+(Z-z)**2);th=np.arctan2(Z-z,X-x);add(((rr<6.4)*1.).astype(np.float32),.8);add(np.exp(-((rr-3.4-.7*np.cos(th*8))/1.1)**2).astype(np.float32),2.1);add(np.exp(-(rr/1.3)**2).astype(np.float32),2.3)
    loc(ros,c-9,c+9,500,518)
for i in range(6):
    c=ax[i];loc(lambda:add(box(c-33,c+33,496,498),.9),c-36,c+36,490,503)
belt(560,1.7,2.0);add(((np.abs((X%6.2)-3.1)<2.0)&(Z>569)&(Z<577)).astype(np.float32),3.6)
q=np.clip((Z-577)/38,0,1);cor=np.interp(q,[0,.08,.09,.25,.42,.44,.62,.64,.80,.95,1.],[2.8,3.4,5.,5.4,8.5,12.,12.4,14.,14.8,16.4,16.6]).astype(np.float32);m=(Z>577).astype(np.float32)*np.ones_like(X);hn=np.where(m>0,cor,hn);st=np.maximum(st,m)
GW=[]
for i,cx in enumerate(ax):
    door=i in(1,4);z0=2 if door else 15;w=40 if door else 52;d=sd_arch(cx,w,z0,86-w/2);fr=((d>0)&(d<6)).astype(np.float32);an=np.arctan2(Z-(86-w/2),X-cx);add(fr,1.);hn=np.where(fr>0,2.2+.6*np.exp(-((d-5)/.7)**2)-.7*(np.abs(((an/np.pi*9)%1)-.5)>.42)*(Z>86-w/2),hn);op=np.maximum(op,(d<0).astype(np.float32));GW.append((cx,w,z0))
    xx=np.abs(X-cx);add(((xx<3.4+(Z-84)*.12)&(Z>84.5)&(Z<98)).astype(np.float32),3.4)
    if not door:add(box(cx-w/2-5,cx+w/2+5,11,15),3.4)
gr=noise(1.6,3,3);hn+=.05*(gr-.5)*(1-.5*st)
hr=cv2.GaussianBlur(hn,(0,0),2.2*S);cav=np.clip((hr-hn)*.5,0,1);hr2=cv2.GaussianBlur(hn,(0,0),.7*S);cav2=np.clip((hr2-hn)*1.1,0,1)
fld=np.array([170,190,162],np.float32);stc=np.array([243,238,226],np.float32);gfc=np.array([208,208,192],np.float32)
s3=np.clip(st,0,1)[...,None];cn=fld*(1-s3)+stc*s3;gg=(gf*(st<.7))[...,None];cn=cn*(1-gg)+gfc*gg
v=noise(60,21,5)[...,None];cn*=.965+.07*v;cn*=(1-.34*cav-.30*cav2)[...,None]*np.array([1,1,1]);cn=np.clip(cn,0,255)
# ---------------------------------------------------------------- old
d1=tile("rough_plaster_broken_Disp.png",330,True,(40,20));d2=tile("cracked_concrete_wall_Disp.png",260,True,(10,90));c1=tile("rough_plaster_broken_Diff.jpg",330,False,(40,20))[...,::-1]*255;c2=tile("cracked_concrete_wall_Diff.jpg",260,False,(10,90))[...,::-1]*255
b=sm(.46,.56,noise(90,5,5));ho=(d1-d1.mean())*4.2*(1-b)+(d2-d2.mean())*4.0*b;co=c1*(1-b[...,None])+c2*b[...,None]
l=co.mean(2,keepdims=True);co=l+(co-l)*.42;co=co*np.array([.98,1.,1.03])*.95+10                          # grey, tired
br=noise(70,8,5)+.10*noise(9,9,3);tz=np.maximum(sm(300,335,Z)*sm(15,-5,X)*.5,sm(330,400,Z)*.30+sm(400,470,Z)*.4);pm=sm(.570,.578,br-tz);               # plaster gone, bricks show
bd=tile("brick_wall_006_Disp.png",78,True);bc=tile("brick_wall_006_Diff.jpg",78)[...,::-1]*255;bc=bc.mean(2,keepdims=True)*.30+bc*.42;edge=np.clip(cv2.GaussianBlur(pm,(0,0),.8*S)*2-.2,0,1)*(1-pm)
ho=ho*(1-pm)+(-1.5+(bd-.5)*1.1)*pm+edge*.35;co=co*(1-pm[...,None])+bc*pm[...,None];co*=(1-.16*edge)[...,None]
# leftovers of the old cornice and belts
ho-=(1-sm(0,1.6,614.5-Z+1.2*noise(9,15,3)))*2.*(Z>600)
# cracks
cr=np.zeros((H,W),np.float32)
def crack(x,z,a,n,w,dep=0):
    p=[(x,z)]
    a0=a
    for i in range(n):
        a=a0+(a-a0)*.55+g.normal()*.62;a0+=g.normal()*.07;l_=g.uniform(1.0,3.6);x+=np.cos(a)*l_;z+=np.sin(a)*l_;p.append((x,z))
        if dep<2 and g.random()<.055:crack(x,z,a0+g.choice([-1,1])*g.uniform(.5,1.2),int(n*.4),w*.6,dep+1)
    for i in range(n):cv2.line(cr,*[tuple(int(v*8) for v in((q[0]+250)*S,(615-q[1])*S)) for q in p[i:i+2]],1.,max(1,int(round(w*S*(1-i/n*.75)))),cv2.LINE_AA,3)
for a in((-196,575,-1.25,60,.5),(-62,470,-2.2,42,.45),(-150,455,-.9,44,.45),(-226,440,-.4,30,.35)):crack(*a)
for i in range(15):crack(g.uniform(-245,245),g.uniform(30,560),g.uniform(-3.1,3.1),int(g.uniform(14,46)),g.uniform(.25,.6))
cr=cv2.GaussianBlur(cr,(0,0),.12*S);ho-=1.5*cr;co*=(1-.78*cr)[...,None]
# old openings: boards or black broken panes
ro=np.full((H,W),.86,np.float32);wd=tile("weathered_planks_Diff.jpg",60)[...,::-1]*255;wdh=tile("weathered_planks_Disp.png",60,True);wd=wd*.95+np.array([26,24,22]);gy=wd.mean(2,keepdims=True);wd=gy+(wd-gy)*.55
def old_open(cx,w,z0,z1,kind,arch=False,sd=0):
    global ho,co,ro
    d=sd_arch(cx,w,z0,z1-w/2) if arch else sd_rect(cx,w,z0,z1);q=d<0;r=np.random.default_rng(sd);dark=np.array([17,18,20.])
    hh=np.full((H,W),-6.,np.float32);cc_=np.ones((H,W,3),np.float32)*dark;rr=np.full((H,W),.35,np.float32)
    fw=1.6;fr=q&((d>-fw)|(np.abs(X-cx)<.9)|(np.abs(Z-(z0+(z1-z0)*.68))<1.1));frc=np.array([112,104,92.])*(.7+.5*noise(3,41,2))[...,None]
    if kind=="glass":
        im=np.zeros((H,W),np.float32)
        for _ in range(4):
            px=cx+r.choice([-1,1])*w/4;pz=r.uniform(z0+5,z1-5);pts=[]
            n=9;an=np.sort(r.uniform(0,2*np.pi,n));rd=r.uniform(3,10,n)
            pts=np.array([[(px+np.cos(t)*k_+250)*S,(615-pz-np.sin(t)*k_)*S] for t,k_ in zip(an,rd)],np.int32);cv2.fillPoly(im,[pts],1.)
        gl=(im<.5)&q;cc_=np.where(gl[...,None],np.array([44,50,54.])+22*noise(14,43+sd,3)[...,None],cc_);hh=np.where(gl,-4.,hh);rr=np.where(gl,.12,.8);cc_=np.where(fr[...,None],frc,cc_);hh=np.where(fr,-2.6,hh)
    elif kind=="boards":
        cc_=np.where(fr[...,None],frc,cc_);hh=np.where(fr,-2.6,hh);z=z0+r.uniform(-1,2)
        while z<z1:
            t=r.uniform(-.09,.09);hgt=r.uniform(7,10.5);zz=Z-(X-cx)*np.tan(t)
            if r.random()>.13:
                m_=q&(zz>z)&(zz<z+hgt);f=r.uniform(.72,1.15);sh=int(r.integers(0,H));cc_=np.where(m_[...,None],np.rot90(np.roll(wd,sh,1),1,(0,1))[:H,:W] *f if False else np.roll(cv2.resize(np.transpose(wd,(1,0,2)),(W,H)),sh,0)*f,cc_);hh=np.where(m_,-1.1+r.uniform(-.4,.5)+.35*np.roll(cv2.resize(wdh.T,(W,H)),sh,0),hh);rr=np.where(m_,.8,rr)
            z+=hgt+r.uniform(.2,1.4)
    else:
        su=tile("rusted_shutter_Diff.jpg",44)[...,::-1]*255;sh_=tile("rusted_shutter_Disp.png",44,True);cc_=su*.75+18;hh=-2.2+sh_*1.4;rr[:]=.55
    ho=np.where(q,hh,ho);co=np.where(q[...,None],cc_,co);ro=np.where(q,rr,ro);sh2=np.clip(1-np.abs(d)/1.5,0,1)*(d>=0);co*=(1-.35*sh2)[...,None]
K=0;kinds=["boards","glass","boards","glass","boards","boards", "glass","boards","glass","boards","glass","glass", "boards","boards","glass","glass","boards","glass", "boards","glass","boards"]
for fi,b_ in enumerate(FL):
    for i,cx in enumerate(ax):
        if fi==2 and i==2:old_open(cx,31,b_+18,b_+74,"glass",False,50);K+=1;continue
        old_open(cx,31,b_+18,b_+74,kinds[K%21],False,50+K);K+=1
        co*=(1-.30*box(cx-17,cx+17,b_-10,b_+17,3.)*(noise(5,60,3,12.)))[...,None]                 # rain streaks under the opening
for i,(cx,w,z0) in enumerate(GW):old_open(cx,w,z0,86,"shutter" if i in(0,2,3,5) else "boards",i not in(0,2,3,5) and False or True,90+i)
# rain, soot, damp
stq=noise(7,70,4,16.)*noise(60,71,3);txt=np.exp(-(X/225)**6-((Z-528)/52)**4);co*=(1-.50*sm(.26,.52,stq)*(1-.75*txt))[...,None];co=co*(1+.16*txt[...,None]);co*=(1-.20*sm(520,583,Z)*(.4+.9*noise(20,72,4)))[...,None]
damp=sm(70,0,Z+40*(noise(40,73,4)-.5));co=co*(1-.42*damp[...,None])+np.array([34,42,26])*.42*damp[...,None]
# the sentence, painted on the wall
im=Image.new("L",(W,H),0);dr=ImageDraw.Draw(im);GF="/home/user/vanatest/immocare-reels/assets/fonts/Gabarito.ttf"
for tx,z,sz in(("Alle wollten",552.,57.),("es abreißen.",505.,57.)):
    f=ImageFont.truetype(GF,int(sz*S));f.set_variation_by_axes([800]);dr.text(((0+250)*S,(615-z)*S),tx,font=f,fill=255,anchor="mm")
tg=cv2.GaussianBlur(np.array(im).astype(np.float32)/255,(0,0),.07*S);wear=1-.40*sm(.62,.78,noise(3.2,80,4))-.15*sm(.5,.7,d1);tg=(tg*np.clip(wear,0,1)*(1-.6*cr))[...,None];co=co*(1-.94*tg)+np.array([26,27,30])*.94*tg
co=np.clip(co,0,255)
wr=lambda n,a:cv2.imwrite(D+"tex/"+n,a)
wr("OLD.png",co[...,::-1].astype(np.uint8));wr("NEW.png",cn[...,::-1].astype(np.uint8));np.save(D+"tex/HO.npy",ho.astype(np.float32));np.save(D+"tex/HN.npy",hn.astype(np.float32));np.save(D+"tex/OP.npy",(op>.5))
wr("HO.png",(np.clip((ho+8)/28,0,1)*65535).astype(np.uint16));wr("HN.png",(np.clip((hn+8)/28,0,1)*65535).astype(np.uint16));wr("M.png",np.dstack([ro*255,op*255,np.clip(st,0,1)*255]).astype(np.uint8))
def shade(h,c):
    h=h.astype(np.float32)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*S/8;gz=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*S/8;l=(.55*1+.55*(gx)*.8+.5*(-gz)*-.9)/np.sqrt(1+gx**2+gz**2);return np.clip(c*np.clip(.45+l,.1,1.5)[...,None]*.95,0,255)
pn=np.where((op>.5)[...,None],np.array([255,205,130.]),shade(hn,cn));v=np.hstack([shade(ho,co),pn])[...,::-1];cv2.imwrite(D+"t/fac.png",cv2.resize(v,(1600,int(1600*H/W/2)),interpolation=cv2.INTER_AREA));cv2.imwrite(D+"t/fac_close.png",cv2.resize(shade(ho,co)[...,::-1][int(20*S):int(300*S),int(40*S):int(210*S)],(850,1400)))
print("ok",W,H)
