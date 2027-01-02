"""shared clock: 112 BPM, 60 fps, 36 beats"""
import math
B=60/112;FPS=60;NB=36;NF=round(NB*B*FPS)
T=lambda b:b*B
def sm(a,b,x):
    k=min(1,max(0,(x-a)/(b-a)));return k*k*k*(k*(6*k-15)+10)
SW=[15,17,19,21]                       # beats on which the state changes (5 states between 13 and 23)
def state(b):return sum(b>=s for s in SW)
def spin(b):                           # room / object yaw in degrees: slow drift plus one fast full turn per change
    y=-9+18*((b-10)/20)
    for s in SW:y+=360*sm(s-.55,s+.55,b)
    return y+360*sm(12.6,13.5,b)+360*sm(22.6,23.5,b)
