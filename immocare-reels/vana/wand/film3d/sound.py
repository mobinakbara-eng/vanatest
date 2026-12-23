"""12 s sound: real roller recording driven by the roller speed, laughs getting younger, stop, "Papa". All sources CC0 (freesound ids)."""
import subprocess,numpy as np,sys
from scipy.interpolate import PchipInterpolator as Q
from scipy.signal import butter,sosfiltfilt,fftconvolve,resample_poly
from scipy.io import wavfile
from fractions import Fraction
K="/tmp/claude-0/s/744028979632/scratchpad/snd/kid/fs_%s.mp3";SR=48000;D=12.0;N=int(SR*D);g=np.random.default_rng(3)
def load(i,a=0,b=None):
    c=["ffmpeg","-v","error","-i",K%i,"-ac","1","-ar",str(SR),"-f","f32le","-"];x=np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).astype(float);return x[int(a*SR):int(b*SR) if b else None].copy()
def bp(x,lo,hi,o=3):
    if lo:x=sosfiltfilt(butter(o,lo,"hp",fs=SR,output="sos"),x)
    if hi:x=sosfiltfilt(butter(o,hi,"lp",fs=SR,output="sos"),x)
    return x
def fade(x,a=.008,b=.05):
    n=int(a*SR);m=int(b*SR);x=x.copy();x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m)**1.5;return x
def pitch(x,r):f=Fraction(1/r).limit_denominator(60);return resample_poly(x,f.numerator,f.denominator)
db=lambda v:10**(v/20)
def ir(T,lp,seed,pre=.012):
    n=int(T*1.4*SR);q=np.random.default_rng(seed).normal(size=(n,2))*np.exp(-6.9*np.arange(n)/SR/T)[:,None];q[:int(pre*SR)]=0;q=np.stack([bp(q[:,c],180,lp,2) for c in(0,1)],1);return q/np.sqrt((q**2).sum(0))
ROOM=ir(.55,5200,1);HALL=ir(1.9,3400,2,.03)
mix=np.zeros((N+SR*3,2))
def put(x,t,gain,pan=0,wet=0,hall=0):
    i=int(t*SR);s=np.stack([x*np.sqrt(.5-pan/2),x*np.sqrt(.5+pan/2)],1)*1.0
    out=np.pad(s,((0,int(2.8*SR)),(0,0)))
    for w,I in((wet,ROOM),(hall,HALL)):
        if w:
            r=np.stack([fftconvolve(x,I[:,c]) for c in(0,1)],1)*w;r=r[:len(out)];out[:len(r)]+=r
    m=min(len(out),len(mix)-i);mix[i:i+m]+=out[:m]*gain
KT=np.array([0,.5,1.0,1.5,2.05,2.5,2.95,3.65,4.1,4.9,5.35,6.15,6.65,7.5,8.0,8.8,9.2,9.6,12.2]);KZ=np.array([2.020,1.975,1.900,1.812,1.700,1.642,1.588,1.500,1.446,1.348,1.293,1.203,1.160,1.078,1.030,.952,.922,.849,.849])
t=np.arange(N)/SR;v=-Q(KT,KZ).derivative()(t);v=np.clip(v,0,None);v/=np.percentile(v[v>0],97);v=np.convolve(v,np.ones(1200)/1200,"same")
# roller: grains of the real recording
r=bp(load("708207"),160,13000);r/=np.abs(r).max();h=SR//50;e=np.sqrt((r[:len(r)//h*h].reshape(-1,h)**2).mean(1));ek=np.convolve(e,np.ones(12)/12,"same")
good=np.where((ek>np.percentile(ek,45)))[0];good=good[good<len(e)-22]
G=int(.36*SR);H=G//2;w=np.hanning(G);rol=np.zeros(N+G)
for i in range(0,N,H):
    s=int(g.choice(good))*h;q=r[s:s+G];q=q/ (np.sqrt((q**2).mean())+1e-4)*.1;rol[i:i+G]+=q*w
rol=rol[:N]*np.clip(v,0,1.25)**.75
# wet nap letting go of the paint: tiny random ticks, denser when faster
tick=np.zeros(N);k=np.where(g.random(N)<v*430/SR)[0]
for i in k:
    n=int(g.uniform(.0012,.005)*SR);q=g.normal(size=n)*np.exp(-np.arange(n)/n*4)*g.lognormal(-1.2,.6);m=min(n,N-i);tick[i:i+m]+=q[:m]
tick=bp(tick,1400,9000,2);tick*=.022/np.sqrt((tick[:9*SR]**2).mean())
body=bp(g.normal(size=N),110,420,2);body*=.05/body.std();body*=np.clip(v,0,1.2)*(1+.35*np.sin(2*np.pi*np.cumsum(v)*1.9/SR))
put(rol,0,db(-1.5),.05,wet=.22);put(tick,0,db(-1),-.05,wet=.2);put(body,0,db(-6),0,wet=.2)
# laughs, one per wiped name, each younger
L=[("218308",6.74,7.56,1.00,2.02,-.18,-9),("218308",4.97,5.78,.96,2.66,.22,-9),("240324",.42,1.80,1.00,3.40,-.25,-9),("365632",3.85,4.78,1.03,4.58,.28,-8.5),("365632",1.60,2.75,1.00,5.72,-.2,-8.5),("135387",0.02,1.01,1.00,7.08,.2,-8),("260774",4.42,5.2,1.06,8.52,-.1,-7.5)]
for i,a,b,p,T,pan,gn in L:
    x=fade(pitch(bp(load(i,a,b),190,9000),p),.012,.09);x/=np.sqrt((x**2).mean())/.1;x=np.tanh(x*1.6)/1.6
    put(bp(x,240,5200),T,db(gn),pan,wet=.28,hall=.24)
# stop: nap sticks, a short tacky click
c=bp(g.normal(size=int(.09*SR)),500,5200)*np.exp(-np.arange(int(.09*SR))/(.014*SR));put(c/np.abs(c).max()*.22,9.60,db(-9),0,wet=.3)
# Papa, close and dry
from scipy.signal import stft,istft
x=bp(load("665064",0,1.22),230,7000,4);f,tt,Z=stft(x,SR,nperseg=1536,noverlap=1152);M=np.abs(Z);nz=np.median(M[:,tt<.22],1)[:,None]
from scipy.ndimage import uniform_filter as U
G_=np.clip(1-(1.9*nz/(U(M,3)+1e-9))**2,.03,1);_,x=istft(Z*G_,SR,nperseg=1536,noverlap=1152)
x=x[int(.245*SR):int(1.10*SR)];n1=int(.42*SR);r1,r2=[np.sqrt((q**2).mean()) for q in(x[int(.04*SR):int(.2*SR)],x[int(.46*SR):int(.64*SR)])]
en=np.interp(np.arange(len(x))/SR,[0,.38,.43,1],[min(4,r2/r1*.7),min(4,r2/r1*.7),1,1]);x=fade(x*en,.01,.15);x/=np.abs(x).max();wavfile.write("papa_clean.wav",SR,(x*28000).astype(np.int16))
put(x*.8,10.45,db(0),0,wet=.10,hall=.07)
# room tone of an empty flat
rt=np.stack([bp(g.normal(size=len(mix)),60,900,1) for _ in(0,1)],1);rt/=rt.std();mix+=rt*db(-58)
mix=mix[:N];mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];mix[:480]*=np.linspace(0,1,480)[:,None]
np.save("snd_raw.npy",mix);wavfile.write("snd_raw.wav",SR,(np.clip(mix/np.abs(mix).max()*.9,-1,1)*32767).astype(np.int16))
