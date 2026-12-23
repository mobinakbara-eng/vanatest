"""sound.py OUT.wav : built from CC0 field and foley recordings (OpenGameArt), placed to the picture"""
import sys,glob,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve,resample
SR=48000;DUR=26.;N=int(DUR*SR);S="/tmp/claude-0/s/744028979632/scratchpad/snd/";r=np.random.default_rng(3);tt=np.arange(N)/SR
def load(p):
    q=subprocess.run(["ffmpeg","-nostdin","-v","quiet","-i",p,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout;x=np.frombuffer(q[:len(q)//8*8],np.float32).reshape(-1,2).astype(float);a=np.abs(x).max(1);i=np.nonzero(a>.012*a.max())[0];x=x[max(0,i[0]-60):i[-1]+2000] if len(i) else x;return x/(np.abs(x).max()+1e-9)
flt=lambda s,f,k:sosfilt(butter(2,f,k,fs=SR,output="sos"),s,axis=0)
def pitch(x,k):return resample(x,max(64,int(len(x)/k)),axis=0)                       # tape speed: slower = bigger and heavier
def fade(x,a=.004,b=.05):n=len(x);e=np.minimum(1,np.arange(n)/(a*SR+1))*np.minimum(1,(n-np.arange(n))/(b*SR+1));return x*e[:,None]
env=lambda q:np.interp(tt,*zip(*q))[:,None]
def loop(x,f=1.):
    n=len(x);k=min(n//3,SR);o=np.zeros((N+n,2));p=0;w=np.ones(n);w[:k]=np.sin(np.linspace(0,np.pi/2,k));w[-k:]=np.cos(np.linspace(0,np.pi/2,k))
    while p<N:o[p:p+n]+=x*w[:,None];p+=n-k
    return o[:N]
B={k:np.zeros((N,2)) for k in("wind","low","ice","man","music")}
def add(bus,t0,x,g=1.,pan=0.):
    k=int(t0*SR);
    if k<0:x=x[-k:];k=0
    x=x[:max(0,N-k)];B[bus][k:k+len(x)]+=x*g*np.array([min(1,1-pan),min(1,1+pan)])
bf=lambda k:[load(p) for p in sorted(glob.glob(S+"sfx_breaking_and_falling/**/bfh1_"+k+"*.ogg",recursive=True))]
RB,RF,RH,GB,GF,WB,HT=bf("rock_breaking"),bf("rock_falling"),bf("rock_hit"),bf("glass_breaking"),bf("glass_falling"),bf("wood_breaking"),bf("hit")
DB=[load(p) for p in sorted(glob.glob(S+"deep_breaks/**/*.wav",recursive=True))];IC=[load(f"{S}pick/ice{i}.wav") for i in(1,2,3,4,5)]+[load(S+"pick/coldsnap.wav")]
P=lambda n:load(S+"pick/"+n+".wav");R=lambda a:a[r.integers(len(a))]
def zing(x,g=1.,T=.55):                                                              # dispersion in a floating ice sheet: high tones arrive first
    n=int(1.7*SR);X=np.fft.rfft(np.concatenate([x[:n],np.zeros((max(0,n-len(x)),2))]),axis=0);f=np.fft.rfftfreq(n,1/SR);w=2*np.pi*f;tau=T*np.sqrt(140/np.maximum(f,90));ph=-np.cumsum(tau)*2*np.pi*(f[1]);Y=X*np.exp(1j*ph)[:,None]*((f>110)&(f<7500))[:,None]*(1/np.sqrt(np.maximum(f,200)/200))[:,None];y=np.fft.irfft(Y,n,axis=0);return fade(y/(abs(y).max()+1e-9)*g,.001,.4)
def bigcrack(t0,g,pan=0.,size=1.):
    add("ice",t0,fade(pitch(R(DB),.9/size),.001),.9*g,pan);add("ice",t0,fade(pitch(R(RB),.62/size),.001,.2),1.0*g,pan*.6);add("ice",t0+.01,fade(pitch(R(IC),.55),.001,.15),.55*g,-pan*.5);add("ice",t0+.03,flt(pitch(R(RF),.8/size),2500,"low"),.45*g,pan)
    u=np.arange(int(.9*SR))/SR;s=np.sin(6.283*(38*u+4*(1-np.exp(-u*22))))*np.exp(-u*5.5);add("low",t0,np.stack([s,s],1),.75*g*size)
# --- wind: recorded gusts, pitched into a storm bed, plus air
w1,w2,wb,hl=P("wind1"),P("wind2"),P("windbg"),P("hollow");nz=r.normal(size=(N,2));gust=(.62+.38*np.sin(6.283*.17*tt)*np.sin(6.283*.071*tt+1.3)+.12*np.sin(6.283*.43*tt+.6))[:,None]
W=loop(pitch(w1,.62))*.9+np.roll(loop(pitch(w2,.81)),int(2.6*SR),0)*.7+loop(flt(hl,90,"high"))*.5+flt(nz,[260,1500],"band")*.55*gust+flt(nz,[2500,9000],"band")*.075*gust**2
B["wind"]+=W*env([(0,.30),(1.2,.8),(2.6,1.45),(2.97,1.7),(3.05,.045),(4.90,.05),(4.99,1.15),(6.2,.62),(8.35,.6),(8.45,.36),(9.6,.36),(9.7,.55),(11.65,.55),(11.75,.32),(13.2,.32),(13.35,.5),(18.4,.42),(21,.6),(24.5,.55),(26,0)])*.62
for t0,g,k in((.1,.8,1.3),(1.35,1.,1.6),(2.1,1.2,1.9)):add("wind",t0,pitch(P("wind3"),k),g*.8,r.uniform(-.6,.6))
# --- ground tone
rm=loop(P("rumble"));B["low"]+=flt(rm,140,"low")*env([(0,.5),(1.5,1.),(2.92,1.9),(3.03,0),(4.92,0),(4.98,1.7),(6.5,.5),(12,.42),(13.1,.7),(15.5,.3),(18.4,.25),(22,.5),(25,.4),(26,0)])*.95
# --- the ice splits: accelerating hits running past left and right
t0=.0;k=0
while t0<2.88:
    bigcrack(t0,.42+.42*(t0/2.9)**1.5,(-1)**k*r.uniform(.25,.75),r.uniform(.8,1.25));t0+=.36-.22*(t0/2.9)+r.uniform(-.04,.05);k+=1
for i in range(46):add("ice",r.uniform(0,2.9),fade(pitch(R(IC+GB[:3]),r.uniform(.6,1.1))),r.uniform(.08,.26),r.uniform(-.9,.9))
for t0,g in((.18,.5),(1.05,.6),(1.9,.75),(2.5,.8)):add("ice",t0,zing(R(IC),1.),g,r.uniform(-.7,.7))
# --- eyes: vacuum, one thin tick of ice, heart
hb=P("heart");hb=flt(hb[:int(1.1*SR)],160,"low");hb/=abs(hb).max()
for b,g in((3.22,.9),(4.02,1.05),(4.62,1.15)):add("low",b,hb,g)
add("ice",3.55,pitch(R(IC),1.2),.05,.3)
td=flt(P("tired"),90,"high");td=pitch(td,.86);td/=abs(td).max();ex=[td[int(a*SR/.86):int(b*SR/.86)] for a,b in((0.,.60),(.55,1.22),(1.2,1.9),(2.25,3.1))]
def breath(t0,i,g,k=1.):add("man",t0,fade(pitch(ex[i%4],k),.05,.14),g,.0)
breath(3.36,1,.10,.8);breath(3.98,0,.55,1.12)                                           # startled intake as the eyes open
# --- jerk back: everything returns at once
bigcrack(4.94,1.25,0,1.5);bigcrack(5.02,.9,-.5,1.1);bigcrack(5.16,.8,.55,1.0);add("ice",4.97,zing(DB[0],1.),.95,.2);add("low",4.93,pitch(P("expl"),.38),1.05);add("ice",5.3,pitch(R(GF),.6),.4,.4);add("ice",5.55,flt(pitch(R(RF),.55),1800,"low"),.6,-.3)
# --- struggle
cr=P("creak");cr=flt(cr,[180,5200],"band");cr/=abs(cr).max();L=len(cr)/SR
def creak(t0,a,d,g,k=1.):x=cr[int(a*SR):int((a+d)*SR)];add("man",t0,fade(pitch(x,k),.02,.12),g,.12)
for q in((6.3,.1,1.1,.26,1.15),(7.3,1.2,.9,.30,1.),(8.2,2.0,.6,.30,1.25),(8.75,3.0,.7,.42,1.1),(9.9,.2,1.5,.34,.95),(11.2,2.6,.9,.32,1.1),(12.0,1.1,1.2,.48,.9),(13.02,2.1,.7,.62,.8),(14.2,3.1,.6,.30,1.),(15.0,.6,.5,.26,1.2)):creak(*q)
for b in np.arange(5.6,13.0,.64):add("low",b,hb,.42)
for b in np.arange(13.5,18.4,.80):add("low",b,hb,.30)
for t0 in(5.45,6.15,6.75,8.55,9.15,9.75,10.35):breath(t0,int(t0*7)%4,.42)
gb=P("gbreath");gb=pitch(gb,.8)
for t0,d,g in((7.05,1.0,.30),(10.7,1.05,.34),(11.8,1.25,.46),(14.35,.7,.28)):add("man",t0,fade(gb[int(.7*SR):int((.7+d)*SR)],.12,.2)*(1+.35*np.sin(6.283*27*np.arange(len(gb[int(.7*SR):int((.7+d)*SR)]))/SR))[:,None],g)      # strain held in the throat
add("man",13.06,pitch(HT[2],.62),.8);add("man",13.08,pitch(R(WB),.7),.34);bigcrack(13.22,.42,.45,.9)                                                 # falls back, the lip answers
for t0,p in((6.9,-.4),(9.95,.5),(11.3,-.6),(14.9,.4),(16.9,-.5)):add("ice",t0,flt(pitch(R(RF),r.uniform(.8,1.2)),3500,"low"),.22,p)
for t0,g in((7.7,.18),(10.2,.24),(14.0,.2),(16.2,.26),(19.4,.34),(21.3,.30),(23.9,.24)):add("ice",t0,zing(R(IC+DB[:3]),1.,.8),g,r.uniform(-.7,.7))
c=0
for t0 in np.arange(13.55,20.5,1.02):breath(t0,0+c%2*2,.62*(1-.05*c),.95);breath(t0+.5,1+c%2*2,.72*(1-.06*c),.9);c+=1
# --- music: low strings bowed by many detuned players, one rising line, last hit under the name
def strings(m,t0,t1,g,at=2.5,rl=2.,br=1400):
    n=int((t1-t0)*SR);u=np.arange(n)/SR;o=np.zeros((n,2));f0=440*2**((m-69)/12)
    for v in range(7):
        d=2**(r.normal(0,6)/1200);ph=np.cumsum(f0*d*(1+.0035*np.sin(6.283*r.uniform(4.6,5.8)*u+r.uniform(0,6))*np.minimum(1,u/1.5)+.0012*np.interp(u,np.linspace(0,u[-1],40),r.normal(size=40))))/SR+r.random();s=2*(ph%1)-1;a=r.uniform(.25,.75);o+=np.stack([s*(1-a),s*a],1)*(1+.12*np.interp(u,np.linspace(0,u[-1],60),r.normal(size=60)))[:,None]
    o=flt(flt(o,br,"low"),br*1.6,"low");e=np.minimum(1,u/at)**1.5*np.minimum(1,(t1-t0-u)/rl);add("music",t0,o*e[:,None],g/3)
strings(33,0,3.0,.5,2.6,.02,500);strings(45,.8,3.0,.34,2.0,.02,900);strings(46,1.8,3.0,.30,1.1,.02,1600)
strings(33,5.2,13.6,.26,3,2,420);strings(40,9.,13.4,.16,3,.6,700);strings(41,11.4,13.2,.20,1.6,.1,1300)
for m,a,b,g,br in((38,14.6,20.2,.20,600),(45,15.8,20.4,.16,800),(53,17.6,20.6,.14,1000),(34,19.8,26,.30,600),(46,19.8,26,.22,900),(50,20.,26,.18,1200),(58,20.6,26,.17,1500),(65,21.2,26,.13,2100),(70,22.6,26,.09,2600)):strings(m,a,b,g,2.2,1.8,br)
u=np.arange(int(3.2*SR))/SR;s=np.sin(6.283*(31*u+7*(1-np.exp(-u*9))))*np.exp(-u*1.5)
for t0,g in((4.94,1.15),(21.3,.95),(22.8,.7)):add("low",t0,np.stack([s,s],1),g)
add("low",21.3,flt(pitch(P("expl2"),.4),500,"low"),.45)
# --- space: open frozen valley
n=int(3.4*SR);h=r.normal(size=(n,2))*np.exp(-np.arange(n)/SR*2.0)[:,None];h=flt(flt(h,180,"high"),4200,"low");h[:int(.03*SR)]=0
for q in(.21,.38,.61):h[int(q*SR)]+=np.array([.9,-.7])*np.exp(-q)*40*h.std()
h/=np.sqrt((h**2).sum());wet=lambda x:np.stack([fftconvolve(x[:,i],h[:,i])[:N] for i in(0,1)],1)
gate=env([(0,1),(3.0,1),(3.06,.12),(4.9,.12),(4.95,1),(26,1)])
mix=B["wind"]*.9+B["low"]*.62+(B["ice"]*.80+wet(B["ice"])*.55)*gate+B["man"]*1.05+wet(B["man"])*.10+B["music"]*.85+wet(B["music"])*.55*gate
mix=flt(mix,24,"high");lv=np.sqrt(np.convolve((mix**2).mean(1),np.ones(2400)/2400,"same"));mix*=(1/np.maximum(1,(lv/.30)**.45))[:,None];mix=np.tanh(mix*.95);out=sys.argv[1]
wavfile.write(out+".r.wav",SR,(mix/abs(mix).max()*.92*32767).astype(np.int16));subprocess.run(["ffmpeg","-v","error","-y","-i",out+".r.wav","-af","loudnorm=I=-14:TP=-1.2:LRA=18","-ar","48000",out],check=True)
for k,x in B.items():print(k,"rms/s",' '.join(str(int(1000*np.sqrt((x[i*SR:(i+1)*SR]**2).mean()))) for i in range(26)))
_,y=wavfile.read(out);y=y/32768;print("mix",' '.join(str(int(20*np.log10(1e-6+np.sqrt((y[i*SR//2:(i+1)*SR//2]**2).mean())))) for i in range(52)))
