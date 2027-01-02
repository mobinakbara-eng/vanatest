"""own track, 112 BPM half-time trap, D minor. musik.py -> snd/m1.wav m2.wav (music), fx1.wav fx2.wav, mix"""
import numpy as np,scipy.signal as S,scipy.io.wavfile as w,os
sr=48000;B=60/112;L=36*B;N=int((L+.05)*sr);rng=np.random.default_rng(4);os.makedirs("snd",exist_ok=True)
t_=lambda d:np.arange(int(d*sr))/sr
bp=lambda x,a,b:S.sosfilt(S.butter(2,[a,b],"band",fs=sr,output="sos"),x)
hp=lambda x,a:S.sosfilt(S.butter(2,a,"high",fs=sr,output="sos"),x)
lp=lambda x,a:S.sosfilt(S.butter(2,a,"low",fs=sr,output="sos"),x)
mf=lambda m:440*2**((m-69)/12)
def put(o,x,t,g=1,p=0):
    i=int(t*sr)
    if i<0 or i>=len(o):return
    x=x[:len(o)-i];x=x if x.ndim==2 else np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],1)*1.2;o[i:i+len(x)]+=g*x
def kick():t=t_(.35);return np.tanh(2.2*np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*38))*.9))*np.exp(-t*9))+.3*hp(rng.normal(size=len(t)),3000)*np.exp(-t*300)
def b808(m,d):t=t_(d+.08);f=mf(m);x=np.sin(2*np.pi*(f*t+1.1*(1-np.exp(-t*30))));return np.tanh(2.4*x)*.8*np.exp(-t*1.1)*np.minimum(1,(d+.08-t)/.08)
def clap():t=t_(.3);e=sum(np.where(t>=q,np.exp(-(t-q)*k),0) for q,k in((0,160),(.011,160),(.023,22)));return bp(rng.normal(size=len(t)),900,5200)*e*.9+lp(np.sin(2*np.pi*190*t),800)*np.exp(-t*30)*.35
def hat(d=.045):t=t_(.3 if d>.1 else .09);return hp(rng.normal(size=len(t)),7500)*np.exp(-t/d*2.2)*.5
def brass(ms,d):
    t=t_(d+.12);x=0
    for m in ms:
        for c in(-.08,.0,.07):ph=mf(m+c)*(1-.012*np.exp(-t*30))*t;x=x+(2*(ph%1)-1)
    env=np.minimum(1,t/.018)*np.exp(-t*1.2)*np.minimum(1,np.maximum(0,(d+.12-t)/.1));a=lp(x,900);b=lp(x,3200);k=np.exp(-t*7);return np.tanh((a*(1-k)+b*k)*.16)*env
def pluck(m,d=.7):t=t_(d);f=mf(m);return(np.sin(2*np.pi*f*t+1.6*np.exp(-t*14)*np.sin(2*np.pi*f*3.5*t))*np.exp(-t*6)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*12))*np.minimum(1,t/.002)
def verb(x,d=1.3,g=.2):
    n=int(d*sr);r=np.random.default_rng(1).normal(size=(n,2))*np.exp(-np.arange(n)/sr*5)[:,None];r=S.sosfilt(S.butter(2,[300,6000],"band",fs=sr,output="sos"),r,axis=0);r/=np.sqrt((r**2).sum(0));return x+g*np.stack([S.fftconvolve(x[:,i],r[:,i])[:len(x)] for i in(0,1)],1)
def music(v):
    dr=np.zeros((N,2));ba=dr.copy();me=dr.copy()
    roots=[26,26,22,24] if v==1 else [26,22,29,24]                        # D D Bb C / D Bb F C (low octave)
    ch={26:(62,65,69),22:(58,62,65),24:(60,64,67),29:(57,60,65)}
    mel={1:[(0,74),(.75,77),(1.5,76),(2,72),(2.75,69),(3.25,72)],2:[(0,69),(.5,74),(1,77),(1.75,76),(2.5,74),(3.5,72)]}[v]
    for bar in range(9):
        t0=bar*4;r=roots[bar%4];intro=bar==0;gap=(bar==2) ;last=bar==8
        for a,m in mel:
            if last and a>=2:continue
            m2=m-(2 if r==24 and m in(74,) else 0);put(me,pluck(m2),(t0+a)*B,.20,(-.35 if int(a*4)%2 else .3));put(me,pluck(m2+12,.4),(t0+a)*B+.75*B,.045,.6)
        if last:
            put(dr,kick(),t0*B,.9);put(ba,b808(26+12,2.2),t0*B,.5);put(dr,clap(),(t0+2)*B,.55);put(me,brass((50,62,65,69),1.3),t0*B,.5);continue
        bs=[(0,1.4),(1.5,.9),(2.75,.55),(3.25,.6)] if bar%2==0 else [(0,1.2),(1.25,.5),(2.5,.9),(3.5,.45)]
        for a,d in bs:
            if intro and a<1.5 :pass
            put(ba,b808(r+12 if r+12>=34 else r+24,d*B),(t0+a)*B,.50);put(dr,kick(),(t0+a)*B,.75)
        put(dr,clap(),(t0+2)*B,.62);put(dr,clap(),(t0+2)*B+.012,.16,.7)
        if not intro:
            k=0
            while k<16:
                roll=(bar%2==1 and k in(6,14)) or (bar%4==2 and k==11)
                for j in range(3 if roll else 1):put(dr,hat(),(t0+k/4+j/12)*B,(.24 if k%4==0 else .15)*(1-.15*j)*rng.uniform(.9,1.05),.25)
                k+=1 if roll or k%2 else 2 if k%8 else 1
            put(dr,hat(.2),(t0+2.5)*B,.13,-.3)
        if bar>=1:
            for a,d in((0,.55),(.75,.3),(1.5,.5)) if bar%2 else ((0,.9),(3.5,.35)):put(me,brass([c-12 for c in ch[r]]+[ch[r][1]],d*B),(t0+a)*B,.36,.1)
    k=np.ones(N);tt=np.arange(N)/sr                                          # duck under the kicks
    me=verb(me,1.6,.28);dr=verb(dr,.7,.07);x=dr+ba+me
    return x
def sw(d,up=True,lo=400,hi=6000):
    n=int(d*sr);x=rng.normal(size=n);o=np.zeros(n);k=12
    for i in range(k):
        c=lo*(hi/lo)**((i+.5)/k);u=(i+.5)/k if up else 1-(i+.5)/k;e=np.exp(-((np.arange(n)/n-(.1+.75*u))**2)/.02);o+=bp(x,c*.8,min(c*1.25,20000))*e
    return o/abs(o).max()*np.hanning(n)**.5
def pop(f=520):t=t_(.12);return np.sin(2*np.pi*(f*t+f*.02*(1-np.exp(-t*60))*3))*np.exp(-t*42)
def tick():t=t_(.03);return bp(rng.normal(size=len(t)),2500,9000)*np.exp(-t*260)
def click():t=t_(.06);return bp(rng.normal(size=len(t)),1200,6000)*(np.exp(-t*400)+np.where(t>.028,.6*np.exp(-(t-.028)*500),0))
def boom():t=t_(.9);return np.sin(2*np.pi*(44*t+3*(1-np.exp(-t*20))))*np.exp(-t*4.5)
def fx(v):
    o=np.zeros((N,2));P=lambda x,b,g,p=0:put(o,x,b*B,g,p)
    P(sw(.5),.25,.20);P(pop(300),1.15,.35);P(boom(),1.15,.35)
    for i in range(9):P(tick(),3+i*.10,.22,-.5+i*.12)
    P(sw(.45),5.35,.22)
    for i in range(6):P(pop(380+i*55),5.95+i*.14,.20,-.5+i*.2)
    P(sw(.45,False),9.55,.22);P(pop(260),10.25,.4)
    for b in(13,15,17,19,21,23):P(sw(.62),b-.58,.30);P(boom(),b,.25);P(tick(),b,.25)
    for i in range(6):P(pop(600+40*i),23.6+i*.25,.13,-.3)
    P(click(),28.5,.7);P(sw(.5,False),29.3,.25);P(boom(),30.3,.4);P(pop(300),30.3,.3)
    for i in range(3):P(tick(),31.2+i*.3,.2)
    return verb(o,.8,.12)
def master(x,g):
    x=S.sosfilt(S.butter(2,28,"high",fs=sr,output="sos"),x,axis=0);x=x*g;x=np.tanh(x*1.05)/1.05;f=np.ones(len(x));n=int(.5*sr);f[-n:]=np.linspace(1,0,n)**1.5;return x*f[:,None]
for v in(1,2):
    m,f=music(v),fx(v);k=.30/np.sqrt((m**2).mean());k=min(k,2.2)
    for n,x in((f"m{v}",m*k),(f"fx{v}",f*1.0),(f"mix{v}",m*k+f*.9)):
        y=master(x,.62 if n[0]!="f" else .8);y*=.84/max(.84,abs(y).max());w.write(f"snd/{n}.wav",sr,(y*32767).astype(np.int16))
