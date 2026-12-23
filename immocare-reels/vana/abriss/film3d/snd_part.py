Q=D+"snd/dl/";H_=D+"../haus/snd/"
def seg(n,a,b,rate=1.,fi=.002,fo=.05,lo=None,hi=None):                                             # piece of a recording; rate below 1 = deeper and longer
    x=load(Q+n+".mp3",a,b);x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x) if rate!=1 else x
    if lo or hi:x=bp(x,lo,hi,2)
    x=x/(np.abs(x).max()+1e-9);k=np.arange(len(x))/SR;return x*np.clip(k/fi,0,1)*np.clip((k[-1]-k)/fo,0,1)
def sub(T,f0,f1,L,gn,dec=4.):n=int(L*SR);k=np.arange(n)/SR;ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-k*9))/SR;put(np.tanh(np.sin(ph)*1.8)*np.exp(-k*dec)*np.clip(k/.002,0,1)*.5,T,db(gn))
def bed(x,gn,en,off=0):y=np.tile(x[int(off*SR):],int(np.ceil(N/len(x[int(off*SR):])))+1);a=y[:N];b=np.roll(y,-SR//6)[:N];mix[:N]+=np.stack([a/a.std(),b/a.std()],1)*.05*(en*db(gn))[:,None]
tt=np.arange(0,LEN+.1,.01);bv=np.array([ball(a)[0] for a in tt]);spd=np.linalg.norm(np.gradient(bv,tt,axis=0),axis=1);spd=np.where(tt<TI,spd,0);prox=1/(.25+np.abs(bv[:,1]));SPD=np.interp(t,tt,spd)
pre=(t<TI).astype(float);duck=1-.72*sm(TL-.02,TL+.10)*(1-sm(TL+.42,TI-.10))                       # the light goes on: the world holds its breath
rise=np.clip(t/TI,0,1)
# ---- flight: storm, the roar of the ball, chain, far siren
bed(bp(load(Q+"wind.mp3"),60,6000,2),2,(.55+.75*rise)*pre*duck,20);bed(bp(load(Q+"whist.mp3"),250,7000,2),-4,(.4+.9*rise**1.5)*pre*duck,8)
nn=g.normal(size=N);r1=bp(nn,45,170,2);r2=bp(nn,160,650,2);r3=bp(nn,650,3000,2);wob=1+.35*np.sin(2*np.pi*(2.1*t+1.4*t*t*.5))
roar=(r1/r1.std()*1.2+r2/r2.std()*(.35+.7*rise)*wob+r3/r3.std()*.40*rise**2)*.05*(.45+1.5*rise**1.6)*pre*duck;mix[:N]+=np.stack([roar*.98,np.roll(roar,int(.0007*SR))],1)*db(3.5)
ph=2*np.pi*np.cumsum(41+34*rise**2)/SR;dr=np.tanh((np.sin(ph)+.6*np.sin(2.01*ph)+.35*np.sin(3.02*ph))*1.6)*.05*(.4+1.1*rise)*pre*duck;mix[:N]+=dr[:,None]*db(1)
for T,a in((.0,5.05),(.31,11.4),(.72,13.95),(1.02,16.95),(1.41,18.36),(1.72,21.25),(2.05,23.92),(2.33,28.05),(2.72,35.1),(2.98,48.9)):put(seg("chainr",a,a+.7,.62,.002,.3,120,6500),T,db(-13+3*T/3.4),.15,room=.1,street=.35)
for T,a,L_,gn in((-.0,20.2,1.6,-15),(1.2,48.,1.5,-15)):put(seg("chainh",a,a+L_,.5,.05,.5,70,2600),T,db(gn),.1,street=.4)
si=load(Q+"siren.mp3",1.2,1.2+TL+.9);si=bp(si,350,1700,2);si/=np.abs(si).max();k_=np.arange(len(si))/SR;put(si*np.clip(k_/.4,0,1)*np.clip((TL+.35-k_)/.6,0,1),0,db(-17),-.45,street=1.1,hall=.6)
# ---- the lamp: one small click, one warm tone; the heart starts
click(TL,-.15,1);put(note(hz(69),.8,2.6),TL+.02,db(-3),-.1,room=.1,hall=.6);put(note(hz(76),.5,2.6),TL+.05,db(-6),-.1,hall=.6)
def heart(T,gn):
    for d,f,v in((0,54,1.),(.27,46,.72)):n=int(.34*SR);k=np.arange(n)/SR;put((np.sin(2*np.pi*(f*k+1.1*(1-np.exp(-k*38))))*np.exp(-k*15)+.30*np.sin(2*np.pi*(2.1*f*k+.5))*np.exp(-k*24)+.05*bp(g.normal(size=n),120,420,2)*np.exp(-k*30))*np.clip(k/.004,0,1)*v*.62,T+d,db(gn),0,room=.10,hall=.05)
heart(TL+.12,-6);heart(TL+.56,-5)
# last pull before the hit
L_=.62;n=int(L_*SR);k=np.arange(n)/SR;u=k/L_;x=bp(g.normal(size=n),300,7000,2);x/=x.std();put((x*.055*u**3+.16*np.sin(2*np.pi*(90*k+150*k**2.4))*u**3.2)*np.clip((L_-k)/.035,0,1),TI-L_-.03,db(3))
mix*=db(-2.5)                                                                                        # room for the hit
# ---- the hit, for a third of a second in real time
sub(TI,118,33,1.1,4,3.6);sub(TI+.01,62,28,1.5,1,2.6);put(seg("wall",3.44,4.7,.86,.001,.7),TI-.02,db(3),.10,room=.12,street=.35);put(seg("stone",.17,1.3,.72,.001,.5),TI-.005,db(1.5),0,room=.15);put(seg("heavy",.80,1.6,.80,.001,.4,60,7000),TI,db(-4),.12,street=.3);put(seg("inb",1.42,2.7,.9,.004,.7),TI+.02,db(-2),-.10,street=.3)
for i,(T,a) in enumerate(((.012,23.0),(.05,34.55),(.09,11.15),(.15,44.6),(.22,8.85))):put(seg("glass",a,a+.9,.95,.001,.5),TI+T,db(-8-i),(-.55,-.2,.5,-.7,.3)[i],street=.3)
n=int(.9*SR);k=np.arange(n)/SR;put(sum(np.sin(2*np.pi*f*k+f)*np.exp(-k*d) for f,d in((137,4),(291,5),(433,6.5),(677,8),(1012,11),(1530,15)))*.07,TI,db(-1),.2,street=.4)            # the ball rings
def slow(a,b,T0,T1,r0,r1):                                                                          # like a tape that is stopped: everything after the hit sinks and gets dull
    global mix
    i0=int(T0*SR);tot=int((T1-T0)*SR);rt=np.concatenate([[0],np.cumsum(np.interp(np.arange(tot)/tot,[0,.18,.55,1],[1,.62,.22,r1]))]);ix=i0+rt[:-1];s=np.stack([np.interp(ix,np.arange(len(mix)),mix[:,c]) for c in(0,1)],1);dl=np.stack([bp(s[:,c],None,420,2) for c in(0,1)],1);w=np.clip(np.linspace(0,1,tot)/.30,0,1)[:,None];o=(s*(1-w)+dl*w*1.3)*(np.linspace(1,0,tot)**1.15)[:,None];mix[i0:i0+tot]=o;mix[i0+tot:]=0
slow(0,0,TI+.16,TI+1.28,1.,.06)
# ---- silence: heart, a thin ring in the ears, two crumbs turning past
for T,v in((TI+.98,-1.5),(TI+1.92,-.5),(TI+2.72,.5)):heart(T,v)
n=int(2.6*SR);k=np.arange(n)/SR;put((np.sin(2*np.pi*6150*k)+.5*np.sin(2*np.pi*6172*k))*.012*np.clip(k/.5,0,1)*np.exp(-k*.9),TI+.35,db(-6))
for T,p0,p1 in((TI+1.35,-.8,.6),(TI+2.15,.7,-.5)):whoosh(T,.75,60,300,-14,p0,p1)
# ---- time runs again
if LEN>TS+.3:
    L_=.85;n=int(L_*SR);k=np.arange(n)/SR;u=k/L_;x=seg("wall",3.44,3.44+L_,1.,.001,.02)[::-1];x=np.pad(x,(max(0,n-len(x)),0))[:n];put(x*u**2,TS-.72,db(-3));y=bp(g.normal(size=n),200,6000,2);put(y/y.std()*.06*u**3.2*np.clip((L_-k)/.02,0,1),TS-.72,db(0))
    T=TS+.13;sub(T,84,30,1.5,2.5,2.4);sub(T+.42,58,27,1.6,0,2.2);put(seg("wall",9.85,12.9,1.,.05,1.1),T-.10,db(2),-.1,street=.25);put(seg("woodb",.05,3.2,.84,.004,1.2,45,8000),T,db(-2),.25,street=.3);put(seg("mine",8.2,12.,1.,.02,1.6),T+.05,db(-1.5),-.3,street=.3);put(seg("inb",1.42,3.0,.72,.002,.8),T+.32,db(-1),.1,street=.3)
    for i,(d,a) in enumerate(((.10,.17),(.38,2.60),(.62,4.50),(.95,6.62),(1.22,8.45))):put(seg("stone",a,a+1.1,(.8,.95,.7,.9,1.05)[i],.001,.5),T+d,db((-1,-3,-2,-6,-9)[i]),(-.4,.5,.1,-.6,.35)[i],street=.35)
    put(seg("rockd",5.8,9.,1.,.05,1.2),T+.7,db(-6),.3,street=.3);put(seg("rockd",18.4,22.5,1.,.1,1.6),T+1.35,db(-10),-.3,street=.35)
    for i in range(16):a=float(g.choice([55.1,62.2,43.35,47.6,46.]));put(seg("glass",a,a+.35,g.uniform(.95,1.25),.001,.2),T+.25+g.uniform(0,2.1),db(-20-g.uniform(0,7)),g.uniform(-.8,.8),street=.4)
    # dust settles, light: one long warm chord; the window opens
    P=pad([38,50,57,62],7.2,8.4,9.8,10.6,-1.5)+pad([43,50,59,62,66],9.4,10.3,11.1,11.9,-1.);mix[:N]+=P
    for T,m in zip((7.75,8.10,8.52,9.02,9.52,10.02),(62,69,74,78,81,86)):put(note(hz(m),.8,4.),T,db(-4.5),(m-74)*.03,room=.1,hall=.5)
    click(8.12,-.05,0);put(seg("chainh",61.,61.45,.8,.01,.2,500,5200),8.16,db(-22),0,room=.4)
    whoosh(8.14,.45,180,1400,-13,-.2,.2);n=int(.60*SR);k=np.arange(n)/SR;x=bp(g.normal(size=n),700,5200,2);x/=x.std();put(x*.06*np.clip(k/.07,0,1)*np.exp(-np.clip(k-.18,0,9)*8),9.22,db(-3),-.05,room=.25)        # she blows the dust away
    EV=1-.85*sm(10.6,12.4);DU=1-.75*sm(10.7+DT,11.35+DT)*(1-sm(11.55+DT,12.3+DT))
    bed(bp(load(H_+"birds.mp3"),1500,9500,2),-10,sm(8.0,9.2)*EV*DU,2);bed(bp(load(H_+"city.mp3"),60,4500,2),-13,sm(7.8,9.4)*DU,3)
