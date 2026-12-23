"""tired neighbours: colour + height maps, 320 x 660 mm, 4 px/mm"""
import numpy as np,cv2
D="/tmp/claude-0/s/744028979632/scratchpad/haus/";S=4;WW,HH=320,660;W,H=WW*S,HH*S;X=((np.arange(W)+.5)/S).astype(np.float32)[None];Z=(HH-(np.arange(H)+.5)/S).astype(np.float32)[:,None]
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)).astype(np.float32)
def noise(c,sd,o=4,ay=1.):
    r=np.random.default_rng(sd);q=np.zeros((H,W),np.float32);a=1;n=0
    for k in range(o):e=c/2**k;q+=a*cv2.resize(r.random((max(2,int(HH/e/ay)+3),max(2,int(WW/e)+3))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);n+=a;a*=.5
    return q/n
def tile(f,mm,g=False):
    im=cv2.imread(D+"ph/"+f,cv2.IMREAD_UNCHANGED);im=im.astype(np.float32)/(65535. if im.dtype==np.uint16 else 255.);im=im[...,0] if g and im.ndim==3 else im;n=int(mm*S);im=cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA);return np.tile(im,(H//n+2,W//n+2)+((1,) if im.ndim==3 else ()))[:H,:W]
for q in(0,1):
    r=np.random.default_rng(20+q);T=("worn_plaster_wall","cracked_concrete_wall")[q];c=tile(T+"_Diff.jpg",(240,300)[q])[...,::-1]*255;h=(tile(T+"_Disp.png",(240,300)[q],True)-.5)*1.4;l=c.mean(2,keepdims=True);c=(l+(c-l)*.35)*(.80,.62)[q]+(6,10)[q];c=c*np.array([(1.,.985,.95),(.97,.99,1.)][q])
    c=c*.55+c.mean((0,1))*.45
    pitch=(76,68)[q];fl=(88,96)[q];b0=(108,118)[q];wd,ht=(30,27)[q],(50,54)[q]
    for z in[b0-4]+[b0+fl*k-4 for k in range(1,6)]:m=((np.abs(Z-z)<1.6)*np.ones_like(X))>0;h[m]=1.3;c[m]*=1.08
    for f in range(-1,6):
        for i in range(-1,6):
            cx=pitch*(i+.5)+(8,-6)[q];z0=b0+fl*f+17 if f>=0 else 14;z1=z0+ht if f>=0 else 84;w=wd if f>=0 else wd+14
            if z1>HH-40:continue
            d=np.maximum(np.abs(X-cx)-w/2,np.maximum(z0-Z,Z-z1));fr=(d<3.6)&(d>=0);h[fr]=1.0;c[fr]*=1.10;s_=(np.abs(X-cx)<w/2+4)&(Z>z0-4)&(Z<z0-.5);h[s_]=2.4;c[s_]*=1.05;inn=d<0
            gl=np.array([30,35,40.])*r.uniform(.7,1.3)+16*noise(12,int(r.integers(1e6)),2)[...,None];k=r.random()
            if k<.3 and f>=0:gl=np.where((Z>z1-(z1-z0)*r.uniform(.3,.9))[...,None],np.array([118,112,100.])*r.uniform(.6,.9),gl)      # blind half down
            ba=(d>-1.5)|(np.abs(X-cx)<.9)|(np.abs(Z-(z0+(z1-z0)*.7))<1.0);gl=np.where(ba[...,None],np.array([150,145,134.])*(.7+.1*q),gl)
            if f<0 and k<.75:gl=np.ones((H,W,3))*np.array([84,86,86.])*(.8+.25*(np.abs(((Z)%3)-1.5)/1.5))[...,None]
            c=np.where(inn[...,None],gl,c);h=np.where(inn,np.where(ba,-3.5,-5.),h);c*=(1-.25*np.clip(1-np.abs(d)/1.4,0,1)*(d>=0))[...,None];st=sm(14,0,np.abs(X-cx))*sm(z0-60,z0-4,Z)*(Z<z0-4);c*=(1-.28*st*noise(5,3,3,12.))[...,None]
    c*=(1-.45*sm(.3,.55,noise(7,30+q,4,16.)*noise(60,31+q,3)))[...,None];c*=(1-.35*sm(60,0,Z))[...,None]
    cv2.imwrite(D+f"tex/NB{q}.png",np.clip(c,0,255)[...,::-1].astype(np.uint8));np.save(D+f"tex/NB{q}.npy",h.astype(np.float32));cv2.imwrite(D+f"t/nb{q}.png",cv2.resize(np.clip(c,0,255)[...,::-1],(W//3,H//3),interpolation=cv2.INTER_AREA))
