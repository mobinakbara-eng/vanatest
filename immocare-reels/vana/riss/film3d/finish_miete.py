"""finish_miete.py JPGDIR BASE_AUDIO.mp4 OUT.mp4 [sheet] : version '516' : rent counter on the ride, question behind him, answer = the chair"""
import sys,os,subprocess,numpy as np
from multiprocessing import Pool
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.io import wavfile
sys.argv,ARG=sys.argv[:1]+[sys.argv[1],"x","1"],sys.argv[1:]
from finish import line,sm,L,W,H,A
SRC,BASE,OUT=ARG[:3];FPS=24;N=624;NAVY=(23,32,46);TEAL=(6,93,83)
CNT=[1]*11+[int(round(1+515*((f-10)/48)**2.6)) for f in range(11,59)];CNT[-1]=516          # rent number per film frame, 516 = 43 years x 12
def count(f):return CNT[min(f,len(CNT)-1)]
line=lru_cache(200)(line)
T=[(("516 Mal",150,800,NAVY),170,5.75,.45,8.25),(("Miete bezahlt.",92,600,NAVY),356,6.15,.45,8.25),
   (("Und was",110,600,NAVY),150,14.9,.6,18.7),(("gehört ihm?",120,800,NAVY),270,15.5,.6,18.7),
   (("Der Stuhl.",170,800,TEAL),200,19.6,.12,21.35)]
E=[(("Bevor es zu spät ist:",62,500,NAVY),482,22.3,.6),(("Sorgen Sie vor.",118,700,NAVY),552,22.8,.6),(("Mit Immobilien.",84,700,TEAL),724,23.3,.6)]
def put(im,s,x,y,a):
    if a<=0:return
    q=s
    if a<1:q=s.copy();q.putalpha(q.getchannel("A").point(lambda v:int(v*a)))
    im.alpha_composite(q,(x,y))
def frame(f):
    im=Image.open(f"{SRC}/{f:04d}.jpg").convert("RGBA");t=f/FPS
    a=1-sm((f-62)/4)
    if a>0:put(im,line("Miete Nr.",76,600,NAVY),0,190,a);put(im,line(str(count(f)),250,800,TEAL if count(f)==516 else NAVY),0,225,a)
    for q,y,t0,d,t1 in T:put(im,line(*q),0,y,min(sm((t-t0)/d),1-sm((t-t1+.3)/.3)))
    put(im,L,(W-600)//2,262,sm((t-21.6)/.8))
    for q,y,t0,d in E:put(im,line(*q),0,y,sm((t-t0)/d))
    return np.asarray(im.convert("RGB"))
def audio(p):
    SR=48000;raw=subprocess.run(["ffmpeg","-v","error","-i",BASE,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout;x=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float).copy()
    r=np.random.default_rng(1);n=int(.09*SR);u=np.arange(n)/SR
    def tick(t,g,k):                                            # stamp on paper: dull knock, short click
        s=np.sin(6.283*(150*k)*u)*np.exp(-u*60)*.9+r.normal(size=n)*np.exp(-u*420)*.8+np.sin(6.283*1900*k*u)*np.exp(-u*170)*.25;i=int(t*SR);x[i:i+n]+=(s*g)[:,None]*np.array([1-.15*r.random(),1-.15*r.random()])
    last=0;lt=-1
    for f in range(0,59):
        if count(f)!=last and f/FPS-lt>.06:tick(f/FPS+.01,.34+.16*f/58,1+.25*f/58);last=count(f);lt=f/FPS
    tick(58/FPS+.03,.75,.7)
    tt=np.arange(len(x))/SR;x*=np.interp(tt,[0,18.7,19.15,19.56,19.6,20.6,26],[1,1,.16,.10,.55,1,1])[:,None]   # hole before the answer
    cr=wavfile.read("/tmp/claude-0/s/744028979632/scratchpad/snd/pick/creak.wav");c=cr[1].astype(float);c=c if c.ndim==2 else np.stack([c,c],1);c=c/abs(c).max();c=c[int(1.2*cr[0]):int(2.3*cr[0])];m=int(len(c)*SR/cr[0]*1.15);c=np.stack([np.interp(np.linspace(0,len(c)-1,m),np.arange(len(c)),c[:,i]) for i in(0,1)],1);e=np.minimum(1,np.arange(m)/600)*np.minimum(1,(m-np.arange(m))/9000);i=int(19.62*SR);x[i:i+m]+=c*e[:,None]*.55
    v=np.arange(int(1.6*SR))/SR;s=np.sin(6.283*(42*v+3*(1-np.exp(-v*20))))*np.exp(-v*3.2);x[i:i+len(s)]+=(s*.55)[:,None]
    wavfile.write(p,SR,x.astype(np.float32))
if __name__=="__main__":
    if len(ARG)>3:
        S=[Image.fromarray(frame(f)).resize((270,480)) for f in(0,20,36,50,58,63,70,110,150,190,215,300,365,400,435,455,476,500,520,545,575,620)];n=8;o=Image.new("RGB",(270*n,480*3));[o.paste(s,(270*(i%n),480*(i//n))) for i,s in enumerate(S)];o.save(OUT);sys.exit()
    audio(OUT+".wav")
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",OUT+".wav","-af","alimiter=limit=.74:level=0","-c:v","libx264","-preset","veryfast","-crf","18","-maxrate","15M","-bufsize","30M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
    with Pool(3) as P:
        for a in P.imap(frame,range(N),chunksize=4):p.stdin.write(a.tobytes())
    p.stdin.close();p.wait()
