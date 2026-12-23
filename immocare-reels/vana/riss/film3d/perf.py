"""Performance: timing and acting tables, shared by cloth simulation and film."""
from act import *
# ---------- time
def sm(x):x=min(1,max(0,x));return x*x*(3-2*x)
def sm5(x):x=min(1,max(0,x));return x**3*(x*(6*x-15)+10)
def tab(t,k):
    if t<=k[0][0]:return k[0][1]
    for (a,p),(b,q) in zip(k,k[1:]):
        if t<=b:return p+(q-p)*sm((t-a)/(b-a))
    return k[-1][1]
EYE,OPEN,PULL,ORB,HAND,HANDE,FACE,FACEE,BACK,RISE=3.0,3.95,4.95,5.85,8.4,9.6,11.7,13.2,15.6,18.4
def act(m,t):
    if t<EYE+.6 or t<OPEN: blink=1
    br=(1 if t<ORB else 0)*.35*math.sin(t*2.2)
    k=dict(
     rise=tab(t,[(6.2,0),(7.5,.50),(8.1,.46),(8.6,0),(9.4,0),(10.5,.88),(11.6,.95),(12.6,.72),(13.3,0),(14.0,0),(14.7,.22),(15.2,0)]),
     lean=tab(t,[(5.0,2),(6.1,14),(7.4,20),(8.7,8),(9.4,16),(10.6,24),(12.6,20),(13.4,2),(14.1,10),(14.7,14),(15.4,-1)]),
     slump=tab(t,[(5.5,6),(8.1,6),(8.9,12),(9.5,8),(12.6,8),(13.6,18),(15.6,20),(18,18)]),
     nod=tab(t,[(PULL,-1),(5.7,3),(6.2,13),(6.9,5),(8.2,-2),(8.8,10),(10.4,-3),(12.4,-5),(13.5,15),(14.7,6),(15.6,19),(18,15),(20,11)]),
     yaw=tab(t,[(5.0,0),(5.7,14),(6.4,17),(7.2,2),(8.8,8),(9.8,-4),(12.5,6),(13.6,10),(15.5,6)]),
     tilt=tab(t,[(6,0),(7.4,5),(8.7,-3),(10.6,-6),(12.4,4),(13.6,7),(15.6,4)]),
     tr=tab(t,[(6.1,.12),(7.0,.9),(8.2,1),(8.7,.35),(9.5,.45),(10.4,1.1),(12.7,1.35),(13.5,.45),(15,.5),(17,.28),(20,.15)]),
     grip=tab(t,[(5,.75),(6.2,1),(8.8,.9),(9.5,1.05),(13.2,1.05),(14,.7),(15.6,.6)]),
     twist=tab(t,[(6.3,0),(7.4,4),(8.6,0),(10.5,-6),(12.4,3),(13.6,0)]))
    rate=tab(t,[(5,.45),(13,1.05),(16,1.0),(19,.75)]);amp=tab(t,[(5,.35),(8.5,.7),(9.4,.5),(13,1.0),(15,1.35),(18.5,1.2),(22,.8)])
    k["breath"]=amp*math.sin(6.283*(t*.95))*(1-.7*min(1,k["rise"]*1.6))
    eff=min(1,k["rise"]*1.5);o=sm((t-OPEN)/.13);sq=max(0,1-abs(t-OPEN-.35)/.3)
    bl=0
    for tb in(4.62,5.6,7.0,9.7,11.2,13.7,14.6,16.4,17.9):bl=max(bl,1-min(1,abs(t-tb)/.09))
    tired=tab(t,[(13,0),(14,.35),(16,.5)]);bk=max(1-o,bl,tired*.8);fear=tab(t,[(OPEN,0),(OPEN+.2,.8),(6.2,.9),(8,.7),(13,.8),(16,.45)])
    pant=max(0,math.sin(6.283*(t*.95)-.6))*tab(t,[(8,.0),(8.9,.6),(9.5,.3),(13.2,.7),(18,.75),(21,.5)])*(1-eff)
    v=dict(eyeBlinkLeft=bk,eyeBlinkRight=bk*.97,eyeWideLeft=.55*fear*o*(1-eff)*(1-bk),eyeWideRight=.55*fear*o*(1-eff)*(1-bk),browInnerUp=.15+.75*fear,browDownLeft=.55*eff+.25*(1-o),browDownRight=.6*eff+.25*(1-o),
     eyeSquintLeft=.75*eff+.25*(1-o),eyeSquintRight=.7*eff+.25*(1-o),noseSneerLeft=.6*eff,noseSneerRight=.7*eff,mouthStretchLeft=.75*eff,mouthStretchRight=.85*eff,mouthUpperUpLeft=.35*eff,mouthUpperUpRight=.45*eff,mouthLowerDownLeft=.45*eff,mouthLowerDownRight=.45*eff,
     jawOpen=.05*eff+.22*pant+.05*fear*(1-eff)+.012*k["tr"]*math.sin(t*51),mouthFrownLeft=.35*tired+.3*fear*(1-eff),mouthFrownRight=.4*tired+.3*fear*(1-eff),cheekSquintLeft=.5*eff,cheekSquintRight=.6*eff,mouthPucker=.15*pant)
    look=(tab(t,[(OPEN,0),(4.8,0),(5.3,9),(6.1,15),(6.9,3),(8,-6),(9.5,8),(11.8,-3),(13.3,3)]),tab(t,[(OPEN,0),(5.0,0),(5.5,-14),(6.3,-16),(7.0,0),(8.6,-10),(9.6,2),(12,5),(13.6,-14),(16,-18)]))
    sl=tab(t,[(8.9,0),(9.25,1),(9.55,0)])                                    # right hand slips and grips again (insert)
    seat(m,time=t,val=v,look=look,handL=(0,-.035*sl,-.004*sl),**k)
    return dict(sweat=tab(t,[(3,.35),(6,.45),(12,1.),(20,.9)]))
