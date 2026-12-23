"""sound for part 1 (9.5 s): dead wall, real roller recording driven by the roller speed, every window clicks on and is one note, the street comes alive. CC0 sources"""
import subprocess,sys,json,math,numpy as np
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.io import wavfile
D="/tmp/claude-0/s/744028979632/scratchpad/haus/";sys.path.insert(0,D+"src");from tim import roll,T1,T2,T3
SR=48000;LEN=float(sys.argv[1]) if len(sys.argv)>1 else 9.5;N=int(SR*LEN);g=np.random.default_rng(3);t=np.arange(N)/SR;db=lambda v:10**(v/20)
def load(p,a=0,b=None):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).astype(float);return x[int(a*SR):int(b*SR) if b else None].copy()
def bp(x,lo,hi,o=3):
    if lo:x=sosfiltfilt(butter(o,lo,"hp",fs=SR,output="sos"),x)
    if hi:x=sosfiltfilt(butter(o,hi,"lp",fs=SR,output="sos"),x)
    return x
def ir(T,lp,seed,pre=.012):
    n=int(T*1.4*SR);q=np.random.default_rng(seed).normal(size=(n,2))*np.exp(-6.9*np.arange(n)/SR/T)[:,None];q[:int(pre*SR)]=0;q=np.stack([bp(q[:,c],180,lp,2) for c in(0,1)],1);return q/np.sqrt((q**2).sum(0))
ROOM=ir(.5,5200,1);STREET=ir(1.5,4200,2,.03);HALL=ir(2.6,3800,4,.03);mix=np.zeros((N+SR*5,2))
def put(x,T,gain,pan=0,room=0,street=0,hall=0):
    i=int(T*SR);x=np.asarray(x);s=np.stack([x*np.sqrt(.5-pan/2),x*np.sqrt(.5+pan/2)],1);out=np.pad(s,((0,4*SR),(0,0)))
    for w,I in((room,ROOM),(street,STREET),(hall,HALL)):
        if w:r=np.stack([fftconvolve(x,I[:,c]) for c in(0,1)],1)*w;r=r[:len(out)];out[:len(r)]+=r
    if i<len(mix):m=min(len(out),len(mix)-i);mix[i:i+m]+=out[:m]*gain
sm=lambda a,b,x=t:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1));op=sm(3.4,7.0)                    # 0 = in front of a dead wall, 1 = in the living street
# ---- roller
tc=np.arange(0,LEN+.05,.01);zz=np.array([roll(x)[2] for x in tc]);li=np.array([roll(x)[1] for x in tc]);v=np.abs(np.gradient(zz,tc))*((tc<T1+.02)|((tc>T2)&(tc<T3+.01)));v[tc<.55]=0;v=np.interp(t,tc,v);v=np.convolve(v,np.ones(1500)/1500,"same");vn=np.clip(v/.17,0,3.2)
r=bp(load(D+"../snd/kid/fs_708207.mp3"),150,13000);r/=np.abs(r).max();h=SR//50;e=np.sqrt((r[:len(r)//h*h].reshape(-1,h)**2).mean(1));ek=np.convolve(e,np.ones(12)/12,"same");good=np.where(ek>np.percentile(ek,45))[0];good=good[good<len(e)-22];G=int(.36*SR);w=np.hanning(G);rol=np.zeros(N+G)
for i in range(0,N,G//2):s=int(g.choice(good))*h;q=r[s:s+G];rol[i:i+G]+=q/(np.sqrt((q**2).mean())+1e-4)*.1*w
rol=rol[:N]*np.minimum(vn,1.9)**.7
tick=np.zeros(N)
for i in np.where(g.random(N)<vn*420/SR)[0]:n=int(g.uniform(.0012,.005)*SR);q=g.normal(size=n)*np.exp(-np.arange(n)/n*4)*g.lognormal(-1.2,.6);m=min(n,N-i);tick[i:i+m]+=q[:m]
tick=bp(tick,1300,9000,2);tick*=.022/(np.sqrt((tick**2).mean())+1e-9);body=bp(g.normal(size=N),70,300,2);body*=.05/body.std();body*=np.clip(vn,0,2)*(1+.35*np.sin(2*np.pi*np.cumsum(vn)*1.4/SR))
near=1-.45*op;put(rol*near,0,db(-1.5),.0,room=.12,street=.20);put(tick*near,0,db(-1.5),-.05,room=.15);put(body*(1+.6*op),0,db(-3),0,room=.1,street=.25)
# crumbs of plaster falling from the dead wall
for T,k in((.0,38),(.30,16),(.62,40),(1.15,20),(1.70,30),(2.3,18),(2.9,18)):                       # same bursts as krumen.py
    for _ in range(k):n=int(g.uniform(.002,.012)*SR);f=g.uniform(900,5200);q=np.sin(2*np.pi*f*np.arange(n)/SR+g.uniform(0,6))*np.exp(-np.arange(n)/n*5)*g.normal(1,.5)+g.normal(size=n)*np.exp(-np.arange(n)/n*7)*.6;put(q*.05*g.lognormal(-.6,.8),T+g.gamma(2.,.11),db(-7),g.uniform(-.5,.5),room=.3)
# paint roller touches, lifts off, whoosh of the giant arm, second touch, end
def thud(T,f,gn):n=int(.28*SR);k=np.arange(n)/SR;put(np.sin(2*np.pi*(f*k+18*np.exp(-k*30)/30))*np.exp(-k*17)+bp(g.normal(size=n),200,2600)*np.exp(-k*60)*.25,T,db(gn),0,room=.2,street=.3)
def whoosh(T,L,lo,hi,gn,p0,p1):
    n=int(L*SR);x=g.normal(size=n);en=np.sin(np.pi*np.linspace(0,1,n)**.8)**2.2;a=bp(x,lo,hi,2);a/=a.std();a*=en*.1;pan=np.linspace(p0,p1,n);i=int(T*SR);m=min(n,len(mix)-i);mix[i:i+m]+=np.stack([a*np.sqrt(.5-pan/2),a*np.sqrt(.5+pan/2)],1)[:m]*db(gn)
thud(.62,62,-15);whoosh(T1-.02,T2-T1+.10,90,900,4,-.5,.5);whoosh(T1+.12,T2-T1-.1,500,3200,-7,-.5,.6);thud(T2+.02,55,-8);whoosh(T2,T3-T2+.1,60,480,0,.4,.3);thud(T3,48,-5);whoosh(T3+.15,.9,90,800,0,.3,.9)
# ---- windows: switch click + one felt-piano note each
TN=json.load(open(D+"ton.json"));W=sorted([w for w in TN["win"] if w[2]<LEN],key=lambda w:w[2])
def note(f,vel=1.,L=3.2):
    n=int(L*SR);k=np.arange(n)/SR;y=np.zeros(n)
    for h_ in range(1,9):fh=f*h_*math.sqrt(1+.00038*h_*h_);y+=np.sin(2*np.pi*fh*k+h_)*np.exp(-k*(1.05+.55*h_)*(f/330)**.45)*(.78**h_)*(1/(1+(fh/1900)**2.4))
    for d in(-.7,.9):y+=.30*np.sin(2*np.pi*(f+d)*k)*np.exp(-k*1.2)
    a=bp(g.normal(size=n),180,1100,2)*np.exp(-k*70);return (y*np.clip(k/.006,0,1)+a*.10)*vel*.16
def click(T,pan,gn):n=int(.03*SR);k=np.arange(n)/SR;q=(g.normal(size=n)*np.exp(-k*900)+.55*np.sin(2*np.pi*2350*k)*np.exp(-k*420)+.4*np.sin(2*np.pi*980*k)*np.exp(-k*260));put(q*.16,T,db(gn),pan,room=.35,street=.1);put(q*.10,T+.034,db(gn),pan,room=.35)
hz=lambda m:440*2**((m-69)/12);MEL=[74,69,78,76,81,74,78,83,81, 78,81,83,86,81,85,86,88,90,93,90,93]                                                      # D major, climbs
for i,(x,z,T) in enumerate(W):p=x*2.6;first=i==0;click(T-.02,p,-5 if first else -12-4*float(op[min(N-1,int(T*SR))]));put(note(hz(MEL[i%len(MEL)]),1. if first else .62),T,db(-3 if first else -6.5),p,room=.1,hall=.42)
for x,z,T in TN["bal"]:n=int(.12*SR);k=np.arange(n)/SR;put((np.sin(2*np.pi*310*k)*np.exp(-k*60)+.6*np.sin(2*np.pi*1240*k)*np.exp(-k*45)+.4*bp(g.normal(size=n),400,4000)*np.exp(-k*90))*.12,T+.10,db(-10),x*2.6,room=.2,street=.35)
for T in TN["awn"]:n=int(.3*SR);k=np.arange(n)/SR;put(bp(g.normal(size=n),300,3000,2)*np.exp(-((k-.09)/.05)**2)*.10,T,db(-9),0,street=.3)
# ---- warm chord that opens with the camera
def pad(ms,a,b,c,d,gn):
    y=np.zeros((N,2))
    for m in ms:
        for j in range(5):
            f=hz(m)*2**(g.normal(0,4.5)/1200);ph=2*np.pi*f*t+g.uniform(0,6)+.6*np.sin(2*np.pi*g.uniform(3.8,5.2)*t)*.25;s=sum(np.sin(ph*h_)/h_**1.7 for h_ in range(1,6));pn=g.uniform(-.7,.7);y+=np.stack([s*np.sqrt(.5-pn/2),s*np.sqrt(.5+pn/2)],1)
    en=sm(a,b)*(1-sm(c,d));lp=np.stack([bp(y[:,c_],60,900,2)*(1-op)+bp(y[:,c_],60,2600,2)*op for c_ in(0,1)],1);lp/=lp.std();return lp*en[:,None]*.06*db(gn)
P=pad([38,50,57,62],3.2,5.4,6.6,7.4,-4)+pad([43,50,59,62,66],6.5,7.5,8.2,8.7,-2.5)+(pad([38,50,57,62,66,69],8.15,8.8,10.5,11.4,-1.5)+pad([38,45,50,57,62,66,69,74],11.62,12.0,13.3,13.9,.5)+pad([43,50,55,59,62,66],13.3,13.9,14.5,15.2,-1.5)+pad([38,45,50,57,62,66,69,74,78],14.3,15.3,LEN+3,LEN+4,.8) if LEN>12 else pad([38,50,57,62,66,69],8.15,8.8,LEN+3,LEN+4,-1.5));mix[:N]+=P;[mix.__setitem__(slice(0,N),mix[:N]+np.stack([fftconvolve(P[:,c],HALL[:,c])[:N] for c in(0,1)],1)*.35)]
# ---- evening: street lamps, the sign on the roof (times from mk2.py)
if LEN>12:
    TA,ON,OFF,TB,TBON,TW=10.55,11.50,13.45,13.62,14.22,(14.62,14.98,15.34)
    def buzz(T,L,gn,pan=0,f0=100):                                                                  # mains hum of a tube
        n=int(L*SR);k=np.arange(n)/SR;y=sum(np.sin(2*np.pi*f0*h_*k+h_*1.3)/h_**.9 for h_ in range(1,26))+.5*g.normal(size=n)*(np.sin(2*np.pi*f0*k)>.6);y=bp(y,260,5200,2);y/=y.std();put(y*np.minimum(1,np.minimum(k/.002,(L-k)/.004)).clip(0)*.05,T,db(gn),pan,room=.25,street=.15)
    def strike(T,gn,pan=0,hold=0.):
        for a,b,q in((0,.045,0),(.12,.165,-1),(.21,.33,-4)):buzz(T+a,b-a,gn+q,pan);click(T+a,pan,gn+1)
        if hold:buzz(T+.30,hold,gn-15,pan)
    strike(10.15,-13,-.5);strike(10.47,-14,.5)
    for i,m in enumerate((62,66,69,74,76,78,81,83,86)):                                             # nine letters climb out of the roof
        T=TA+.055*i+.17;p=-.45+.11*i;n=int(.16*SR);k=np.arange(n)/SR;put((np.sin(2*np.pi*(210+18*i)*k)*np.exp(-k*48)+.5*np.sin(2*np.pi*(980+60*i)*k)*np.exp(-k*55)+.5*bp(g.normal(size=n),500,5000)*np.exp(-k*110))*.13,T,db(-7),p,room=.25,street=.35);put(note(hz(m),.42,2.2),T,db(-9),p,hall=.4)
    strike(ON,-4,0,OFF-ON-.32)
    for m,v in((38,1.),(45,.7),(50,.9),(57,.7),(62,.8),(66,.75),(69,.7),(74,.8)):put(note(hz(m),v,5.),ON+.21,db(-6.5),(m-56)*.012,room=.1,hall=.5)
    thud(ON+.21,46,-4);click(OFF,0,-3)
    for i in range(9):n=int(.10*SR);k=np.arange(n)/SR;put((np.sin(2*np.pi*(260-12*i)*k)*np.exp(-k*60)+.4*bp(g.normal(size=n),400,3500)*np.exp(-k*90))*.11,OFF+.22+.03*i,db(-10),-.4+.1*i,room=.25,street=.3)
    whoosh(OFF+.02,.42,200,1500,-9,-.2,.2);whoosh(TB-.02,.60,140,1800,-4,.1,0);thud(TB+.40,58,-7)
    n=int(.5*SR);k=np.arange(n)/SR;put(sum(np.sin(2*np.pi*f*k)*np.exp(-k*d) for f,d in((612,14),(1130,18),(1873,24),(2790,32)))*.05,TB+.40,db(-12),0,room=.3,street=.4)      # the steel frame settles
    strike(TBON,-6,0,LEN-TBON-.35)
    for m in(43,55,62,67,71):put(note(hz(m),.7,4.),TBON+.10,db(-8),(m-58)*.014,hall=.5)
    for T,m,p in zip(TW,(69,74,78),(-.3,.3,0)):buzz(T,.05,-9,p);click(T,p,-6);put(note(hz(m),.95,4.),T,db(-5),p,room=.1,hall=.5)
    for m,v in((38,1.),(50,.8),(57,.7),(62,.7),(66,.6),(86,.5)):put(note(hz(m),v,5.),TW[2],db(-6),(m-58)*.012,hall=.55)
    thud(TW[2],44,-6)
# ---- places
EV=1-.8*sm(9.6,11.4) if LEN>12 else 1.;DU=1-.75*sm(10.7,11.35)*(1-sm(11.55,12.3)) if LEN>12 else 1.                                       # birds go to sleep; the street holds its breath before the line
def amb(f,gn,lo,hi,off,pan=0,en=None):
    x=bp(load(f),lo,hi,2);x=x[int(off*SR):];x=np.tile(x,int(np.ceil(N/len(x))+1))[:N+SR//5];y=np.roll(x,-SR//7)[:N];x=x[:N];x=x/x.std()*.05;y=y/y.std()*.05;mix[:N]+=np.stack([x*(1-pan),y*(1+pan)],1)*(en*db(gn))[:,None]
S=D+"snd/";amb(S+"city.mp3",-13,50,420,1,0,1-.5*op);amb(S+"city.mp3",-9,60,5000,3,0,op*DU);amb(S+"birds.mp3",-11,1500,9500,2.,.2,sm(4.6,7.2)*(1+.4*sm(8.3,9.2))*EV*DU);amb(S+"walla.mp3",-13,220,5200,4.,-.25,sm(6.0,8.9)*DU*(1 if LEN<12 else 1-.45*sm(11.4,12.5)));wn=bp(g.normal(size=N),90,520,2)*(1+.5*np.sin(2*np.pi*.31*t+1));wn/=wn.std();mix[:N]+=(wn*.05*db(-15)*(1-.8*op))[:,None]
mix=mix[:N];k=int((.35 if LEN<12 else .75)*SR);mix[-k:]*=np.linspace(1,0,k)[:,None]**1.3;mix[:480]*=np.linspace(0,1,480)[:,None]
wavfile.write(D+"snd/raw.wav",SR,(mix/np.abs(mix).max()*.9*32767).astype(np.int16))
import re
def lufs(f):e=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr[-700:];return [float(re.findall(k+r":\s+(-?[\d.]+)",e)[-1]) for k in("I","LRA","Peak")]
C="acompressor=threshold=-18dB:ratio=1.8:attack=15:release=200"
subprocess.run(["ffmpeg","-v","error","-y","-i",D+"snd/raw.wav","-af",C,D+"snd/c.wav"]);G_=-15.-lufs(D+"snd/c.wav")[0]
subprocess.run(["ffmpeg","-v","error","-y","-i",D+"snd/c.wav","-af",f"volume={G_}dB,alimiter=limit=-1.6dB:attack=4:release=70:level=false","-ar","48000",D+"snd/mix.wav"]);print("I LRA Peak",lufs(D+"snd/mix.wav"))
x=wavfile.read(D+"snd/mix.wav")[1].astype(float)/32768;h=SR//2;print("rms/0.5s",[round(20*np.log10(np.sqrt((x[i:i+h]**2).mean())+1e-9),1) for i in range(0,len(x)-h+1,h)])
