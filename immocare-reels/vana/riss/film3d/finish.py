"""finish.py JPGDIR OUT.mp4 STEP : titles, sound, encode"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
src,out,step=sys.argv[1],sys.argv[2],int(sys.argv[3]);W,H=1080,1920;DUR=26.;A="/home/user/vanatest/immocare-reels/assets"
sm=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def line(s,sz,w,col=(245,240,232)):
    f=ImageFont.truetype(A+"/fonts/Gabarito.ttf",sz);f.set_variation_by_axes([w]);im=Image.new("RGBA",(W,sz*2));sh=im.copy();ImageDraw.Draw(sh).text((W/2,sz),s,font=f,fill=(15,11,8,150),anchor="mm");im=Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)),im);ImageDraw.Draw(im).text((W/2,sz),s,font=f,fill=col,anchor="mm");return im
lg=Image.open(A+"/brand_vana/logo.png").convert("RGBA");L=Image.new("RGBA",lg.size,(245,240,232));L.putalpha(lg.getchannel("A"));L=L.resize((470,round(470*lg.height/lg.width)),Image.LANCZOS)
T=[(L,((W-470)//2,270),21.3,1.1),(line("Bevor es zu spät ist:",62,500),(0,470),22.1,.8),(line("Sorgen Sie vor.",118,700),(0,540),22.8,.8),(line("Mit Immobilien.",78,600,(240,200,140)),(0,712),23.5,.8)]
def titles(im,t):
    if t<21.2:return im
    im=im.convert("RGBA")
    for s,(x,y),t0,d in T:
        a=sm((t-t0)/d)
        if a>0:q=s.copy();q.putalpha(q.getchannel("A").point(lambda v:int(v*a)));im.alpha_composite(q,(x,y))
    return im.convert("RGB")
def sound(p):
    SR=48000;N=int(DUR*SR);tt=np.arange(N)/SR;r=np.random.default_rng(1);x=np.zeros((N,2));flt=lambda s,f,k:sosfilt(butter(2,f,k,fs=SR,output="sos"),s,axis=0);env=lambda q:np.interp(tt,*zip(*q))[:,None]
    n=r.normal(size=(N,2));g=(.62+.38*np.sin(6.28*.21*tt)*np.sin(6.28*.097*tt+1))[:,None]
    x+=(flt(n,[170,700],"band")*1.1+flt(n,[1000,2600],"band")*.32*g)*g*env([(0,.45),(2.6,1.35),(2.98,1.6),(3.06,.03),(4.9,.03),(5.05,.8),(7,.36),(18.4,.32),(21,.55),(25,.5),(26,0)])*.5
    x+=flt(r.normal(size=(N,1)),[24,80],"band")*4.6*env([(0,.5),(2.9,1.4),(3.06,0),(4.93,0),(4.98,1.5),(6.4,.3),(15,.22),(15.8,.05),(19,.08),(22,.25),(26,0)])
    def add(t0,s,pan=0.):
        k=int(t0*SR);s=s[:max(0,N-k)];x[k:k+len(s)]+=np.stack([s*(1-pan)*.5,s*(1+pan)*.5],1)*1.4
    for i in range(190):                                      # splitting earth: sharp cracks + clods
        t0=r.uniform(0,2.95) if i<120 else r.uniform(4.95,6.8) if i<140 else r.uniform(6.8,20);d=int(r.uniform(.02,.14)*SR);u=np.arange(d)/d;add(t0,flt(r.normal(size=d),[r.uniform(160,700),r.uniform(1400,5200)],"band")*np.exp(-u*6)*r.uniform(.25,1.)*(1 if i<140 else .28),r.uniform(-.8,.8))
    def beat(t0,g):
        for o,q in((0,1),(.19,.7)):
            u=np.arange(int(.24*SR))/SR;add(t0+o,g*q*np.sin(6.283*(45*u+1.4*(1-np.exp(-u*30))))*np.exp(-u*16))
    for b in(3.28,4.05,4.72):beat(b,.95)
    for b in np.arange(5.9,13.3,.60):beat(b,.34)
    for b in np.arange(13.4,18.4,.74):beat(b,.30)
    for b in np.arange(18.5,22,.98):beat(b,.22)
    u=np.arange(int(3*SR))/SR;add(4.95,1.7*np.sin(6.283*(32*u+8*(1-np.exp(-u*7))))*np.exp(-u*1.7))
    def creak(t0,d,f0,g):                                     # wood under load: stick-slip pulses through resonances
        m=int(d*SR);s=np.zeros(m);p=0.
        while p<m:s[int(p)]=r.uniform(.5,1);p+=SR/(f0*(1+.5*np.sin(p/m*3))*r.uniform(.85,1.15))
        s=sum(flt(s,[f*.94,f*1.06],"band")*w for f,w in((410,1.),(870,.8),(1530,.5),(2600,.25)));add(t0,s/abs(s).max()*g*np.sin(np.pi*np.arange(m)/m)**.6,.1)
    for a in((6.5,.7,34,.26),(7.5,.5,48,.2),(8.25,.35,28,.26),(8.7,.5,40,.22),(9.8,.9,30,.3),(11.0,.6,46,.24),(12.0,1.,38,.3),(13.0,.35,22,.42),(14.4,.5,36,.2),(15.1,.3,26,.24)):creak(*a)
    u=np.arange(int(.5*SR))/SR;add(13.08,.8*np.sin(6.283*(62*u+2*(1-np.exp(-u*40))))*np.exp(-u*13))     # falls back into the seat
    def breath(t0,d,lo,hi,g,vo=0.):
        m=int(d*SR);u=np.arange(m)/m;e=np.sin(np.pi*u**.7)**1.4;s=flt(r.normal(size=m),[lo,hi],"band")
        if vo:                                                # a trace of an old, strained voice
            f=104*(1+.10*np.sin(np.pi*u)+.02*np.cumsum(r.normal(size=m))/60);ph=np.cumsum(f)/SR;v=((ph%1)**3-.25)*(1+.5*r.normal(size=m)*.3);v=flt(v,[430,760],"band")*1.4+flt(v,[1000,1350],"band")*.7;s=s+v*vo
        add(t0,s*e*g)
    breath(3.98,.42,700,2800,.5)
    for c in np.arange(4,26):
        t0=(c+.0)/.95-.26
        if t0<5.4 or 7.0<t0<8.1 or 10.2<t0<12.9 or t0>24.5:continue
        g=.24+.26*(13<t0<19);breath(t0,.40,750,2700,g);breath(t0+.47,.48,320,1500,g*1.35,.25*(13<t0<17))
    for t0,d,g in((7.05,.95,.5),(10.5,1.0,.55),(11.75,1.15,.72),(14.35,.6,.42)):breath(t0,d,300,1700,g*.55,1.9)
    for m_,a,dt in((45,.13,0),(52,.09,.25),(57,.08,-.2),(60,.07,.2),(64,.05,.1),(69,.03,-.1)):
        f0=440*2**((m_-69)/12)+dt;e=env([(0,0),(13.2,0),(17,.35),(21.3,1),(25,.9),(26,0)])
        for ch,de in((0,.997),(1,1.003)):s=sum(np.sin(6.283*f0*de*h*tt+.25*h*np.sin(6.283*4.7*tt+ch))/h**1.8 for h in range(1,7));x[:,ch]+=flt(s,1500,"low")*a*e[:,0]
    k=int(.045*SR);wet=np.zeros_like(x)
    for i,q in enumerate((1,1.7,2.9,4.1,6.3)):z=int(k*q);wet[z:]+=x[:-z][:,::-1 if i%2 else 1]*.16*.7**i
    x=np.tanh((x+flt(wet,2500,"low"))*.75);wavfile.write(p+".r.wav",SR,(x/abs(x).max()*.9*32767).astype(np.int16));subprocess.run(["ffmpeg","-v","error","-y","-i",p+".r.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=16","-ar","48000",p],check=True)
if __name__=="__main__":
    sound(out+".wav");p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(24/step),"-i","-","-i",out+".wav","-c:v","libx264","-preset","medium","-crf","19","-maxrate","14M","-bufsize","28M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE);last=None
    for f in range(0,624,step):
        q=f"{src}/{f:04d}.jpg";last=Image.open(q).convert("RGB") if os.path.exists(q) else last;p.stdin.write(titles(last,f/24).tobytes())
    p.stdin.close();p.wait()
