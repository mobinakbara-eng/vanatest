"""clocks and paths, shared by picture, dust and sound (no bpy)"""
import math,numpy as np
from scipy.interpolate import PchipInterpolator as PI,CubicSpline as CS
FPS=24;sm=lambda x:(lambda k:k*k*k*(k*(6*k-15)+10))(min(1,max(0,x)));sm3=lambda x:(lambda k:k*k*(3-2*k))(min(1,max(0,x)))
TI=3.42;TL=2.52;TS=6.30;DT=.75;TEND=17.75;NF=int(round(TEND*FPS))                                   # impact, lamp in the window, time starts again, shift of the ending
IMP=(.030,.335);RB=.034
# debris clock: burst at full speed, then almost frozen, then on again
_r=PI([-1,0,.10,.18,.30,TS-TI-.10,TS-TI+.30,TS-TI+.65,20],[1,1,1,.62,.060,.040,.55,1.,1.]);_u=np.arange(0,20,.002);_c=np.concatenate([[0],np.cumsum(np.clip(_r(_u),.03,1)[:-1])*.002])
tau=lambda t:float(np.interp(t-TI,_u,_c)) if t>TI else t-TI
TAUS=tau(TS)
itau=lambda q:TI+float(np.interp(q,_c,_u))                                                          # film time of a debris time
# ball: distance from the wall (centre), pendulum height
_b=PI([-.5,0,.4,.8,1.2,1.6,2.0,2.3,2.55,3.0,3.24,TI,TI+.10,TI+.5,TS,TS+.7,TS+2.2,TS+3.6,20],[2.08,1.70,1.395,1.10,.835,.615,.455,.362,.300,.215,.165,.0405,.036,.041,.052,.115,.30,.55,.60])
PIV=3.0
def ball(t):
    d=float(_b(t));a=math.asin(min(.72,d/PIV));z=IMP[1]+PIV*(1-math.cos(a))*1.0;up=.55*sm((t-TS-.35)/2.6);return (IMP[0]+.0012*math.sin(t*2.3)*min(1,d*4),-d,z+up),a
def shake(t):
    k=0.
    if t>TI:k=math.exp(-(t-TI)*4.6)+.10*math.exp(-abs(t-TS-.75)*2.)
    return k
nz_=lambda t,sd,f:.6*math.sin(t*f*2.1+sd)+.4*math.sin(t*f*3.7+2.1*sd)
_cx=PI([-.5,0,.8,1.2,1.6,2.1,2.7,3.24,TI+.05,TI+.5,4.6,5.3,5.9,TS+.2,TS+1.1,8.0,8.8,9.7,11.6,30],[-.036,-.036,-.036,-.034,-.031,-.022,-.008,-.010,-.014,-.030,-.062,-.074,-.070,-.058,-.040,-.036,-.030,-.033,-.050,-.050])
_cy=PI([-.5,0,.4,.8,1.2,1.6,2.0,2.3,2.55,3.0,3.24,TI,TI+.12,TI+.5,4.6,5.3,5.9,TS+.2,TS+1.05,8.0,8.8,9.7,11.6,30],[2.00,1.920,1.750,1.445,1.150,.905,.715,.608,.530,.430,.375,.262,.268,.245,.172,.150,.158,.225,.560,.400,.185,.158,1.46,1.46])
_cz=PI([-.5,0,.4,.8,1.2,1.6,2.0,2.3,2.55,3.24,TI,4.6,5.3,5.9,TS+.2,TS+1.05,8.0,8.8,9.7,11.6,30],[1.03,.965,.806,.652,.552,.492,.455,.436,.422,.385,.372,.362,.356,.352,.350,.368,.356,.352,.3525,.318,.318])
_tx=PI([-.5,0,.4,.8,1.2,1.6,2.2,2.55,3.24,TI+.3,4.6,5.3,5.9,TS+1.1,8.4,9.6,11.6,30],[.095,.073,.052,.038,.030,.022,.010,.002,-.012,-.012,-.026,-.034,-.036,-.030,-.040,-.0415,0.,0.])
_tz=PI([-.5,0,.4,.8,1.2,1.6,2.2,2.55,3.24,TI,4.6,5.3,5.9,TS+1.1,8.0,8.8,9.7,11.6,30],[.38,.392,.425,.438,.438,.422,.392,.368,.350,.347,.350,.3465,.3465,.352,.347,.3425,.3425,.330,.330])
_ln=PI([-.5,0,.4,.8,1.2,1.6,2.0,2.3,2.6,3.24,TI,TI+.5,4.6,5.9,TS+1.1,8.4,30],[52,50,47,43,38,34,31,29.5,29,30,28,30,33,35,42,45,45])
def cam0(t):
    b=sm((t-9.6)/2.0);k=shake(t);n=.0010+.0012*b+.0016*(t<TI)*min(1,max(0,(2.6-t)))
    p=np.array([float(_cx(t))+n*nz_(t,1,1.1)+k*.007*math.sin(t*71),-float(_cy(t)),float(_cz(t))+n*nz_(t,2,.9)+k*.009*math.sin(t*83+1)]);tg=np.array([float(_tx(t))+.0008*nz_(t,3,1.5)+k*.006*math.sin(t*64+2),0.,float(_tz(t))+.0008*nz_(t,4,1.3)+k*.008*math.sin(t*77)])
    ro=.35*nz_(t,5,.8)-5.*(1-sm(t/1.3))+1.6*math.sin(t*1.5)*(1-sm(t/3.2))+k*1.6*math.sin(t*59)-3.5*sm((t-3.6)/1.2)*(1-sm((t-5.6)/1.4));return p,tg,float(_ln(t)),ro
ZEV=None
night=lambda t:sm((t-DT-9.47)/3.0)
def cam(t):
    p,tg,l,ro=cam0(t);e=sm((t-DT-9.47)/3.1)
    if e>0:p=p+np.array([.035*e,-.27*e,.135*e]);tg=tg+np.array([.004*e,0,.150*e])
    return p,tg,l,ro
# pieces: when they come loose (debris time)
def loose(cx,cz,rng,n):
    r=np.hypot(cx-IMP[0],cz-IMP[1]);j=rng.uniform(0,1,n);R1=.082
    return np.where(r<R1,r/6.+.004*j,TAUS+.02+(r-R1)*1.15+.10*j+.05*np.clip(cz-IMP[1],0,1)),r
if __name__=="__main__":
    print("NF",NF,"TAUS",round(TAUS,3))
    for t in np.arange(0,float(__import__("sys").argv[1]) if len(__import__("sys").argv)>1 else TEND,.4):p,tg,l,ro=cam(t);b,_=ball(t);d=np.linalg.norm(p-tg);print(f"{t:5.2f} tau {tau(t):6.3f} ball y {b[1]:6.3f} z {b[2]:.3f} cam",p.round(3),"width %.3f"%(d*20.25/l),"lens %.0f"%l)
