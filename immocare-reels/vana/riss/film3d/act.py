"""Pose of the man from a few acting dials. Local frame = chair frame, he faces -y."""
from rig import *
FLIP=False
def basis(d,n):
    d=d.normalized();n=(n-d*n.dot(d)).normalized();return Matrix((d,n,d.cross(n))).transposed()
def seat(m,rise=0.,lean=8.,slump=0.,yaw=0.,nod=0.,tilt=0.,twist=0.,breath=0.,grip=1.,tr=0.,time=0.,handL=(0,0,0),handR=(0,0,0),handrot=0.,val=None,look=(0,0)):
    """rise 0..1 (hips off the seat), lean/slump degrees, breath -1..1, tr tremble 0..1"""
    s=m;s.reset();j=lambda a,f:tr*math.sin(time*f*6.283+a)
    s.loc=Vector((.004*j(0,7),.100-.085*rise,-.335+.150*rise+.003*j(1,9)+.004*breath))
    X=(1,0,0);Z=(0,0,1);Y=(0,1,0)
    s.turn("root",X,lean*.35+9*rise)
    for n,k in (("spine05",.15),("spine04",.2),("spine03",.2),("spine02",.15),("spine01",.15)):
        s.turn(n,X,(lean+slump)*k*1.1+9*rise*k*2);s.turn(n,Z,twist*k)
    s.turn("spine02",X,-1.6*breath);s.turn("spine01",X,-1.4*breath)
    for sd,q in(("L",1),("R",-1)):
        s.turn("clavicle."+sd,Y,-q*(2.2*breath+7*rise+.12*slump));s.turn("shoulder01."+sd,Y,-q*3*rise)
    comp=(lean+slump)*.6+42*rise*.8
    for n,k in(("neck01",.25),("neck02",.2),("neck03",.2),("head",.35)):
        s.turn(n,X,(nod-comp*.75)*k+(2.2*breath*k)+.6*j(2,8)*k);s.turn(n,Z,(yaw-twist)*k+.8*j(3,6.3)*k);s.turn(n,Y,tilt*k)
    s.fk()
    for sd,q,ho in(("L",1,handL),("R",-1,handR)):
        # legs: feet planted
        A=Vector((q*.150,-.300 if q>0 else -.255,.074));s.ik("upperleg01."+sd,"lowerleg01."+sd,"foot."+sd,A,Vector((q*.26,-1.4,.75)));s.orient("foot."+sd,Matrix.Rotation(math.radians(q*7),3,'Z')@Matrix.Rotation(math.radians(3),3,'X'))
        W=Vector((q*.288+ho[0]+.002*j(4+q,8.7),-.050+ho[1]+.002*j(5,7.9),.728+ho[2]+.002*j(6+q,9.3)))
        s.ik("upperarm01."+sd,"lowerarm01."+sd,"wrist."+sd,W,Vector((q*.75,.55,.75+.2*rise)))
        h=s.head;w=h[s.idx["wrist."+sd]];d=h[s.idx["finger3-1."+sd]]-w;a=h[s.idx["finger2-1."+sd]]-w;c=h[s.idx["finger5-1."+sd]]-w;n=a.cross(c)*(1 if q>0 else -1)
        if n.z>0:n=-n
        n=-n if FLIP else n
        s.orient("wrist."+sd,basis(Vector((q*-.10+.02*handrot,-1,-.20-.10*rise)),Vector((q*-.16,0,-1)))@basis(d,n).transposed())
        s.palm=None
        for f,base in((2,34),(3,38),(4,42),(5,46)):s.curl(sd,f,[-base*grip*.75,-base*grip*1.35,-base*grip*.8])
        s.turn(f"finger1-1.{sd}",(0,0,1),q*8*grip);s.curl(sd,1,[-4*grip,-22*grip,-26*grip])
    v=dict(val or {});lx,ly=look
    for n,a in(("eye.L",1),("eye.R",1)):s.turn(n,Z,lx);s.turn(n,X,-ly)
    if ly<0:
        for sd in("Left","Right"):v["eyeLookDown"+sd]=min(1,-ly/25)
    s.val=v;s.fk()
