"""sign.py -> sign.json : outlines (x,z in metres) of the roof sign: 'Wir schon.', the VANA logo from logo.svg and the claim"""
import json,re,numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from fontTools.pens.recordingPen import DecomposingRecordingPen as RP
from shapely.geometry import Polygon,LineString,MultiPolygon
from shapely.ops import unary_union
B="/home/user/vanatest/immocare-reels/assets/";D="/tmp/claude-0/s/744028979632/scratchpad/ball/";F=inst(TTFont(B+"fonts/Gabarito.ttf"),{"wght":800});F2=inst(TTFont(B+"fonts/Gabarito.ttf"),{"wght":600});gs=F.getGlyphSet();cm=F.getBestCmap();U=F["head"].unitsPerEm;kern=lambda a,b:0
def rings(g):
    p=RP(gs);gs[g].draw(p);R=[];c=[]
    for op,a in p.value:
        if op=="moveTo":c=[a[0]]
        elif op=="lineTo":c.append(a[0])
        elif op=="qCurveTo":
            P=[c[-1],*a];on=[P[0]];q=P[1:-1];pts=[]
            for i,o in enumerate(q):e=P[-1] if i==len(q)-1 else tuple((np.array(o)+np.array(q[i+1]))/2);pts.append((o,e))
            s=P[0]
            for o,e in pts:
                for t in np.linspace(0,1,7)[1:]:c.append(tuple((1-t)**2*np.array(s)+2*t*(1-t)*np.array(o)+t*t*np.array(e)))
                s=e
        elif op=="curveTo":
            s,(a1,a2,a3)=np.array(c[-1]),map(np.array,a)
            for t in np.linspace(0,1,10)[1:]:c.append(tuple((1-t)**3*s+3*t*(1-t)**2*a1+3*t*t*(1-t)*a2+t**3*a3))
        elif op in("closePath","endPath"):R.append(c)
    ar=lambda c:sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(c,c[1:]+c[:1]));R=[r for r in R if len(r)>2];big=max(R,key=lambda c:abs(ar(c)));sg=ar(big)>0      # contours that turn the other way are holes
    P=unary_union([Polygon(r).buffer(0) for r in R if (ar(r)>0)==sg])
    for r in R:
        if (ar(r)>0)!=sg:P=P.difference(Polygon(r).buffer(0))
    return P
def out(P,s,x,z):
    L=[]
    for p in(P.geoms if isinstance(P,MultiPolygon) else [P]):
        for r in[p.exterior,*p.interiors]:
            q=np.array(r.coords)[:-1];q=q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)*s>2e-5]];L.append([[round(float(a*s+x),6),round(float(b*s+z),6)] for a,b in q])
    return L
def line(tx,width,z,track=0):
    adv=[F["hmtx"][cm[ord(c)]][0]+track for c in tx];s=width/(sum(adv)-track);x=-width/2;G=[]
    for c,a in zip(tx,adv):
        if c!=" ":P=rings(cm[ord(c)]);b=P.bounds;G.append(dict(c=c,r=out(P,s,x,z),x0=x+b[0]*s,x1=x+b[2]*s,z0=z+b[1]*s,z1=z+b[3]*s))
        x+=a*s
    print(repr(tx),"cap height mm %.1f"%(F["OS/2"].sCapHeight*s*1e3));return G
R={};R["A"]=line("Wir nicht.",.415,.728,14)
R["K1"]=line("Kaufen.",.186,.784,10);R["K2"]=line("Sanieren.",.186*1.231,.784,10);R["K3"]=line("Wert schaffen.",.186*1.90,.728,10)
# same em for the three claim parts: rescale from one em
em=.0475;F=F2;gs=F.getGlyphSet()
def lineem(tx,x,z,track=14):
    s=em/U;G=[]
    for c in tx:
        a=F["hmtx"][cm[ord(c)]][0]+track
        if c!=" ":P=rings(cm[ord(c)]);b=P.bounds;G.append(dict(c=c,r=out(P,s,x,z),x0=x+b[0]*s,x1=x+b[2]*s,z0=z+b[1]*s,z1=z+b[3]*s))
        x+=a*s
    return G,x
w1=lineem("Kaufen. Sanieren.",0,0)[1];w2=lineem("Wert schaffen.",0,0)[1];R["K1"],x=lineem("Kaufen.",-w1/2,.784);R["K2"],x=lineem("Sanieren.",x+F["hmtx"][cm[32]][0]*em/U,.784);R["K3"],_=lineem("Wert schaffen.",-w2/2,.731);print("claim widths",round(w1,3),round(w2,3),"cap mm",round(F["OS/2"].sCapHeight/U*em*1e3,1))
# logo: strokes with mitred corners, y down in the svg
S=open(B+"brand_vana/logo.svg").read();sw=9.5;st=[];ro=[]
for d in re.findall(r'd="([^"]+)"',S):
    tk=re.findall(r"[MLHVZ]|-?\d+\.?\d*",d);P=[];i=0;cl=False
    while i<len(tk):
        c=tk[i];i+=1
        if c in"ML":P.append((float(tk[i]),float(tk[i+1])));i+=2
        elif c=="H":P.append((float(tk[i]),P[-1][1]));i+=1
        elif c=="V":P.append((P[-1][0],float(tk[i])));i+=1
        elif c=="Z":cl=True
    (ro if cl else st).append(Polygon(P).buffer(1.1,join_style=2) if cl else LineString(P).buffer(sw/2,cap_style=2,join_style=2,mitre_limit=10))
W=.420;sc=W/(1063-240);bot=.838;al=unary_union(st);zb=max(-0,al.bounds[3]);f=lambda P:out(P,1,0,0)
from shapely.affinity import affine_transform as AT
tr=lambda P:AT(P,[sc,0,0,-sc,-651.5*sc,bot+zb*sc]);L=[]
for P in(al.geoms if isinstance(al,MultiPolygon) else [al]):q=tr(P);b=q.bounds;L.append(dict(c="logo",r=out(q,1,0,0),x0=b[0],x1=b[2],z0=b[1],z1=b[3]))
R["L"]=sorted(L,key=lambda g:g["x0"]);q=tr(unary_union(ro));b=q.bounds;R["R"]=[dict(c="roof",r=out(q,1,0,0),x0=b[0],x1=b[2],z0=b[1],z1=b[3])]
json.dump(R,open(D+"sign.json","w"));print({k:(len(v),[round(min(g['x0'] for g in v),3),round(max(g['x1'] for g in v),3)],[round(min(g['z0'] for g in v),3),round(max(g['z1'] for g in v),3)]) for k,v in R.items()})
