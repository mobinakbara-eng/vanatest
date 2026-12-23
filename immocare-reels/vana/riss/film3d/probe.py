"""timing test of the script 'Später.' from existing frames: python probe.py OUT.mp4 [sheet]"""
import sys,json,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
CG="/tmp/claude-0/s/744028979632/scratchpad/cg/";W,H,F=540,960,24;FD="/home/user/vanatest/immocare-reels/assets/fonts/"
ft=lambda n,s,w=None:(lambda f:(f.set_variation_by_axes([w]) if w else None,f)[1])(ImageFont.truetype(FD+n,s))
cache={}
def img(p):
    if p not in cache:
        if len(cache)>40:cache.clear()
        cache[p]=cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_AREA)
    return cache[p]
def film(x):
    a=int(x);b=min(623,a+1);k=x-a;A=img(CG+f"fullp2/{a:04d}.jpg");return A if k<.05 else cv2.addWeighted(A,1-k,img(CG+f"fullp2/{b:04d}.jpg"),k,0)
def paper(old,word,crack=0,scale=1.):                         # sheet with a floor plan, optional word written on it
    P=Image.new("RGB",(900,1200),(214,196,160) if old else (247,245,239));d=ImageDraw.Draw(P);c=(70,62,50) if old else (40,50,66)
    L=lambda *q,w=9:d.line(q,fill=c,width=w)
    L(110,150,790,150,790,820,110,820,110,150,w=16);L(110,470,360,470);L(450,470,790,470);L(470,150,470,300);L(470,390,470,470);L(560,820,560,690);L(560,600,560,470)
    d.arc((360,380,540,560),180,270,fill=c,width=4);f=ft("Gabarito.ttf",34);[d.text(p,s,font=f,fill=c) for p,s in(((190,290),"Wohnen"),((560,290),"Küche"),((210,630),"Schlafen"),((620,630),"Bad"))]
    if old:
        for y in(400,800):d.line((0,y,900,y+6),fill=(180,160,122),width=5)
    if word>0:
        t=Image.new("L",(900,300),0);ImageDraw.Draw(t).text((90,10),"später.",font=ft("Caveat.ttf",230,700),fill=255);m=np.array(t);m[:,int(110+word*640):]=0;P.paste((150,28,30) if not old else (120,44,38),(0,860),Image.fromarray(m))
    return cv2.cvtColor(np.array(P),cv2.COLOR_RGB2BGR)
ICE=cv2.GaussianBlur(cv2.resize(cv2.imread(CG+"fullp2/0610.jpg")[1150:1900,300:720],(W,H)),(0,0),2)
def onice(P,s=.52,a=-7,bg=None,cy=.47):
    bg=(ICE if bg is None else bg).copy();h,w=P.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),a,s);M[:,2]+=(W/2-w/2,H*cy-h/2);m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H));sh=cv2.GaussianBlur(np.roll(m,(14,10),(0,1)),(0,0),12)/255.*.45
    o=bg*(1-sh[...,None]);p=cv2.warpAffine(P,M,(W,H));k=(m/255.)[...,None];return (o*(1-k)+p*k).astype(np.uint8)
def crackline(I,u,seed=2):
    r=np.random.default_rng(seed);x,y=372.,668.
    for i in range(int(u*40)):
        x2,y2=x+r.normal(-3,13),y-22;cv2.line(I,(int(x),int(y)),(int(x2),int(y2)),(70,40,12),3+i//5,cv2.LINE_AA);x,y=x2,y2
    return I
# years carved in the ice, projected with the film camera, split by the crack
def tex(s):
    t=Image.new("L",(900,520),0);ImageDraw.Draw(t).text((450,250),s,font=ft("Anton-Regular.ttf",470),fill=255,anchor="mm");return np.array(t)
sys.path.insert(0,CG+"src")
def cpath(y):return 0.
YEARS=[("2037",-40.),("2047",-24.),("2057",-9.5)]
def tex(q):
    t=Image.new("L",(1000,560),0);ImageDraw.Draw(t).text((500,290),q,font=ft("Anton-Regular.ttf",500),fill=255,anchor="mm");t=np.array(t);r=np.random.default_rng(int(q));n=cv2.resize(r.random((14,25)).astype(np.float32),(1000,560),interpolation=cv2.INTER_CUBIC);n+=.5*cv2.resize(r.random((70,125)).astype(np.float32),(1000,560));e=cv2.erode(t,np.ones((15,15)));g=np.linspace(1.0,.35,560)[:,None]
    c=np.stack([175+60*g*n/1.5,120+100*g*n/1.5,60+150*g*n/1.5],2);c[(t>0)&(e==0)]=(250,244,232);return np.clip(c,0,255).astype(np.uint8),t
TX={q:tex(q) for q,_ in YEARS}
def cam(i):
    J=json.load(open(CG+f"full2/{i:04d}.json"));w,x,y,z=J["q"];R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);return np.array(J["p"]),R,J["l"]/36*H
def years(I,x):                                               # ice blocks standing on the line; the crack tears them in two
    p,R,f=cam(int(round(x)));f_=1
    for q,y0 in YEARS[::-1]:
        d=y0-p[1];sp=max(0,min(1,(15-d)/12.))**1.4;c3,al=TX[q];r=np.random.default_rng(5)
        if d<1.2:continue
        N=10;xs=np.linspace(-3.7,3.7,N+1);zs=np.linspace(-.15,3.9,6)
        for i in range(N):
            for j in range(5):
                sd=1 if i>=N/2 else -1;h_=r.random(3);ox=sd*sp*(2.2+3.5*h_[0]);oz=sp*(1.5+3*h_[1])*(j/4.)-2.2*sp**2*h_[2];an=sd*sp*1.3*(h_[2]-.2)
                cx,cz=(xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2;P=[]
                for X,Z in((xs[i],zs[j+1]),(xs[i+1],zs[j+1]),(xs[i+1],zs[j]),(xs[i],zs[j])):
                    a_,b_=X-cx,Z-cz;P.append((cx+a_*np.cos(an)-b_*np.sin(an)+ox,y0,cz+a_*np.sin(an)+b_*np.cos(an)+oz))
                c=(np.array(P)-p)@R
                if (c[:,2]>-.4).any():continue
                uv=np.stack([W/2+f*c[:,0]/-c[:,2],H/2-f*c[:,1]/-c[:,2]],1).astype(np.float32);x0,x1=i*100,(i+1)*100;y1,y2=560-(j+1)*112,560-j*112
                M=cv2.getPerspectiveTransform(np.float32([[0,0],[100,0],[100,112],[0,112]]),uv);m=(cv2.warpPerspective(al[y1:y2,x0:x1],M,(W,H),flags=cv2.INTER_AREA)/255.*min(1,(58-d)/14)*min(1,(d-1.2)/2))[...,None]
                if m.max()<=0:continue
                I=(I*(1-np.clip(m,0,1))+cv2.warpPerspective(c3[y1:y2,x0:x1],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*np.clip(m,0,1)).astype(np.uint8)
    return I
def cap(I,s,y=.235,size=44,col=(23,32,46),font="IbarraRealNova.ttf",wt=600,glow=(250,250,250)):
    P=Image.fromarray(cv2.cvtColor(I,cv2.COLOR_BGR2RGB));f=ft(font,size,wt);g=Image.new("L",(W,H),0);ImageDraw.Draw(g).multiline_text((W/2,H*y),s,font=f,fill=255,anchor="mm",align="center",spacing=8);g=np.array(g);b=np.clip(cv2.GaussianBlur(g,(0,0),9)*2.6,0,255)/255.*.8;A=np.array(P)*(1-b[...,None])+np.array(glow)*b[...,None];k=(g/255.)[...,None];return cv2.cvtColor((A*(1-k)+np.array(col)*k).astype(np.uint8),cv2.COLOR_RGB2BGR)
# ---- edit: (name, seconds, function u->image)
RD=float(sys.argv[3]) if len(sys.argv)>3 else 5.2
def ride(u):
    x=70*u;I=years(film(x),x);t=u*RD
    y=cam(int(round(x)))[0][1]
    q=[("„Nächstes Jahr.“",-60,-41.5),("„Wenn's ruhiger wird.“",-41.5,-25),("„Jetzt noch?“",-25,-9)]
    for s,a,b in q:
        if a+1.5<y<b:I=cap(I,s,.16,46)
    return I
def alt(u):
    i=min(72,1+int(u*72*1.02));I=cv2.resize(cv2.imread(CG+f"altbau/{i:04d}.png"),(W,H),interpolation=cv2.INTER_AREA);return I
LOGO=None
seg=[("schreiben",1.1,lambda u:crackline(onice(paper(0,min(1,.45+u*.75))),max(0,(u-.72)/.28))),
("fahrt",RD,ride),
("auge zu",1.0,lambda u:film(72+22*u)),
("auge auf",1.0,lambda u:film(94+25*u)),
("zurück",2.0,lambda u:cap(film(119+48*u),"„Da bist du ja.“",.16,48) if u>.42 else film(119+48*u)),
("aufstehen",1.6,lambda u:film(167+34*u)),
("hand+blatt",1.8,lambda u:onice(paper(1,1),.62+.03*u,-4,bg=cv2.GaussianBlur(film(202+28*u),(0,0),5),cy=.52)),
("versuch 2",1.2,lambda u:film(238+42*u)),
("gesicht",1.6,lambda u:cap(film(281+35*u),"„Geh zurück.“",.84,48,(255,255,255),glow=(30,32,36))),
("hinter ihm",1.8,lambda u:film(400+48*u)),
("steigt",1.2,lambda u:film(448+95*u**1.3)),
("rückflug",2.4,lambda u:years(film(66*(1-u**.85)),66*(1-u**.85))),
("blatt heute",1.1,lambda u:cap(onice(paper(0,0),.52+.05*u),"HEUTE",.12,64,(6,93,83))),
("haus",2.6,alt),
("ende",2.8,lambda u:cap(cap(alt(1),"Bevor es zu spät ist.\nSorge vor. Mit Immobilien.",.17,40,(250,248,242),glow=(35,50,64)),"V A N A",.86,56,(6,93,83)))]
if __name__=="__main__":
    out=sys.argv[1];T=sum(s[1] for s in seg);print("total",T)
    if len(sys.argv)>2 and sys.argv[2]=="sheet":
        L=[]
        for n,d,f in seg:
            for u in((.05,.15,.25,.36,.47,.58,.68,.78,.9) if n in("fahrt","rückflug") else (.25,.9)):L.append(cv2.resize(cap(f(u),n,.96,22),(216,384)))
        while len(L)%9:L.append(np.zeros((384,216,3),np.uint8))
        cv2.imwrite(out,np.vstack([np.hstack(L[i:i+9]) for i in range(0,len(L),9)]));sys.exit()
    import multiprocessing as mp
    J=[];n=0;t0=0
    for i,(nme,d,f) in enumerate(seg):
        print(nme,round(t0,2),d);e=round((t0+d)*F);k=e-n;J+=[(n+j,i,j/max(1,k-1)) for j in range(k)];n=e;t0+=d
    def job(a):
        for n,i,u in a:cv2.imwrite(CG+f"probe/f{n:04d}.jpg",seg[i][2](u),[1,93])
    cv2.setNumThreads(1);P=[mp.get_context("fork").Process(target=job,args=(J[q::4],)) for q in range(4)];[p.start() for p in P];[p.join() for p in P]
    # sound: the film's own track, cut to the new order, the ride reversed for the way back
    from scipy.io import wavfile
    sr=48000;raw=wavfile.read(CG+"snd_v2.wav")[1].astype(float)/32768
    def get(a,b,d):
        x=raw[int(a*sr):int(b*sr)];wavfile.write(CG+"probe/_a.wav",sr,(x*32767).astype(np.int16));k=(b-a)/d;fl=[]
        while k<.5:fl.append("atempo=.5");k/=.5
        while k>2:fl.append("atempo=2");k/=2
        fl.append(f"atempo={k}");subprocess.run(["ffmpeg","-v","error","-y","-i",CG+"probe/_a.wav","-af",",".join(fl),CG+"probe/_b.wav"],check=True);y=wavfile.read(CG+"probe/_b.wav")[1]/32768;o=np.zeros((int(d*sr),2));m=min(len(o),len(y));o[:m]=y[:m];q=int(.015*sr);r=np.linspace(0,1,q)[:,None];o[:q]*=r;o[-q:]*=r[::-1];return o
    S={"schreiben":(3.2,3.5),"fahrt":(0,2.95),"auge zu":(3.0,3.9),"auge auf":(3.9,4.9),"zurück":(4.92,6.92),"aufstehen":(6.95,8.38),"hand+blatt":(8.42,9.6),"versuch 2":(11.9,13.1),"gesicht":(13.15,14.75),"hinter ihm":(15.6,17.4),"steigt":(18.4,19.6),"rückflug":(0.1,2.9),"blatt heute":(3.05,3.5),"haus":(19.8,22.4),"ende":(22.4,25.6)}
    A=[]
    for nme,d,f in seg:
        y=get(*S[nme],d);A.append(y[::-1]*np.linspace(1,.35,len(y))[:,None] if nme=="rückflug" else y*(.0 if nme=="blatt heute" else 1))
    wavfile.write(CG+"probe/a.wav",sr,(np.concatenate(A)*32767).clip(-32767,32767).astype(np.int16))
    subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(F),"-i",CG+"probe/f%04d.jpg","-i",CG+"probe/a.wav","-c:v","libx264","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out],check=True)
