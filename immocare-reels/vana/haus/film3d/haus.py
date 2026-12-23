"""python haus.py OUT W H SPP frames(a,b|a-b/step) : one roller stroke revives an old Berlin house. 1:40, metres. 24 fps"""
import bpy,sys,os,math,time as T_,numpy as np,cv2
from mathutils import Vector,Matrix,Quaternion
from scipy.interpolate import PchipInterpolator as PI
D="/tmp/claude-0/s/744028979632/scratchpad/haus/";WD="/tmp/claude-0/s/744028979632/scratchpad/wand/";FPS=24;E=os.environ.get
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;col=s.collection;sm=lambda x:(lambda k:k*k*k*(k*(6*k-15)+10))(min(1,max(0,x)))
# ================= time: two strokes
KT=[0,.7,1.25,1.9,2.3,2.7,3.15,3.6,3.95,4.5,5.05,5.6,6.05,6.25];KZ=[.672,.648,.603,.549,.508,.470,.432,.402,.384,.296,.196,.105,.040,.030]
Z1=PI(KT,KZ);T1=6.25;T2=7.15;T3=8.45;Z2=PI([T2,T2+.12,T2+.45,T2+.95,T3-.12,T3],[.668,.655,.52,.235,.052,.034])
R=.0290;GAP=.0035
def roll(t):                                                                                     # x, lift from the wall, z
    if t<=T1:return -.125+.0006*math.sin(t*1.7),lift(float(Z1(max(0,t)))),float(Z1(max(0,t)))
    if t<T2:
        q=sm((t-T1)/(T2-T1));return -.125+.25*q,.004+.115*math.sin(math.pi*q)**.8+lift(.668)*q,.030+.638*sm((t-T1)/(T2-T1)*1.0)
    if t<=T3:z=float(Z2(t));return .125+.0006*math.sin(t*1.7),lift(z),z
    q=sm((t-T3)/1.3);return .125+.55*q,.20*q,.034+.02*q
lift=lambda z:.0145*sm((z-.552)/.05)
def front(t):return (float(Z1(max(0,min(t,T1)))) if t<T1 else -.05,(9. if t<T2 else float(Z2(min(t,T3))) if t<T3 else -.05))
def tcross(x,z):                                                                                  # when does the roller pass height z in this half
    a,b,Q=(0,T1,Z1) if x<0 else (T2,T3,Z2)
    for _ in range(40):
        m=(a+b)/2
        if Q(m)>z:a=m
        else:b=m
    return b
# ================= node helper
class G:
    def __init__(s,t):s.t=t
    def n(s,k,inp=None,**kw):
        x=s.t.nodes.new(k)
        for a,c in kw.items():setattr(x,a,c)
        for a,c in(inp or {}).items():
            if isinstance(c,bpy.types.NodeSocket):s.t.links.new(c,x.inputs[a])
            else:x.inputs[a].default_value=c
        return x
    def m(s,op,a,b=0.,c=0.):return s.n("ShaderNodeMath",{0:a,1:b,2:c},operation=op).outputs[0]
    def rng(s,v,a,b,c=0.,d=1.):return s.n("ShaderNodeMapRange",{0:v,1:a,2:b,3:c,4:d}).outputs[0]
    def mix(s,f,a,b,mode='MIX'):return s.n("ShaderNodeMix",{0:f,6:a,7:b},data_type='RGBA',blend_type=mode).outputs[2]
    def img(s,p,v,nc=True,ext='EXTEND'):
        i=bpy.data.images.load(p,check_existing=True)
        if nc:i.colorspace_settings.name='Non-Color'
        x=s.n("ShaderNodeTexImage",{0:v},image=i);x.extension=ext;return x.outputs[0]
    def at(s,n,o=0):return s.n("ShaderNodeAttribute",attribute_name=n).outputs[o]
    def pos(s):return s.n("ShaderNodeNewGeometry").outputs[0]
    def scl(s,v,k):return s.n("ShaderNodeVectorMath",{0:v,1:k if isinstance(k,tuple) else (k,k,k)},operation='MULTIPLY').outputs[0]
def mat(nm):
    M=bpy.data.materials.new(nm);M.use_nodes=True;t=M.node_tree;return M,t,next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),G(t)
def plain(nm,c,ro=.6,metal=0.,coat=0.,var=0.,sc=300.):
    M,t,p,w=mat(nm);p.inputs[0].default_value=(*c,1);p.inputs["Roughness"].default_value=ro;p.inputs["Metallic"].default_value=metal;p.inputs["Coat Weight"].default_value=coat
    if var:t.links.new(w.mix(w.rng(w.n("ShaderNodeTexNoise",{0:w.pos(),2:sc,3:4.}).outputs[0],.3,.7),tuple(v*(1-var) for v in c)+(1,),tuple(min(1,v*(1+var)) for v in c)+(1,)),p.inputs[0])
    return M
def bulk(nm,co,q,M,smooth=True,attr=None):
    co=np.asarray(co,np.float32).reshape(-1,3);q=np.asarray(q,np.int32);k=q.shape[1];me=bpy.data.meshes.new(nm);me.vertices.add(len(co));me.vertices.foreach_set("co",co.ravel());me.loops.add(q.size);me.loops.foreach_set("vertex_index",q.ravel());me.polygons.add(len(q));me.polygons.foreach_set("loop_start",np.arange(0,q.size,k,dtype=np.int32));me.polygons.foreach_set("use_smooth",np.full(len(q),smooth))
    for n,v in(attr or {}).items():
        v=np.asarray(v,np.float32)
        if v.ndim==1:me.attributes.new(n,'FLOAT','POINT').data.foreach_set("value",v)
        else:me.attributes.new(n,'FLOAT_VECTOR','POINT').data.foreach_set("vector",v.ravel())
    me.update();me.validate();o=bpy.data.objects.new(nm,me);col.objects.link(o);me.materials.append(M);return o
class B:                                                                                          # collects boxes and quads
    def __init__(s):s.V=[];s.F=[];s.A={}
    def add(s,V,F,**a):
        k=len(s.V);s.V+=[tuple(map(float,v)) for v in V];s.F+=[tuple(i+k for i in f) for f in F]
        for n,v in a.items():s.A.setdefault(n,[]).extend([v]*len(V) if not isinstance(v,list) else v)
    def box(s,x0,x1,y0,y1,z0,z1,**a):s.add([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)],**a)
    def obj(s,nm,M,smooth=False):return bulk(nm,s.V,s.F,M,smooth,s.A)
def link(names,f):
    with bpy.data.libraries.load(f) as(a,c):c.objects=[n for n in a.objects if n in names]
    for o in c.objects:col.objects.link(o)
    return list(c.objects)
rg=np.random.default_rng(7);TT=[]                                                                  # TT: value nodes carrying the time
def tnode(w):x=w.n("ShaderNodeValue");TT.append(x);return x.outputs[0]
# ================= facade: one mesh, heights and colour switch at the paint front
HO=np.load(D+"tex/HO.npy");HN=np.load(D+"tex/HN.npy");OP=np.load(D+"tex/OP.npy");hh,ww=HO.shape;S=ww/500.;st=float(E("GRID",".4"));nx,ny=int(500/st)+1,int(615/st)+1
gx=np.linspace(-.25,.25,nx);gz=np.linspace(.615,0,ny)
def down(a,k=.42):a=cv2.GaussianBlur(a.astype(np.float32),(0,0),max(.3,st*S*k));mx,my=np.meshgrid(((gx+.25)*1000*S-.5).astype(np.float32),((.615-gz)*1000*S-.5).astype(np.float32));return cv2.remap(a,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
ho=down(HO);hn=down(HN);op=down(OP.astype(np.float32),.1)>.5;hn=np.where(op,-68.,hn);YO=(-ho*.001).astype(np.float32);YN=(-hn*.001).astype(np.float32);del HO,HN,OP,ho,hn
i=np.arange(ny*nx).reshape(ny,nx);q=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],2).reshape(-1,4);CO=np.stack([np.broadcast_to(gx[None],(ny,nx)),YO,np.broadcast_to(gz[:,None],(ny,nx))],2).astype(np.float32)
M,t,p,w=mat("facade");pos=w.pos();sx=w.n("ShaderNodeSeparateXYZ",{0:pos});px,pz=sx.outputs[0],sx.outputs[2];uv=w.n("ShaderNodeCombineXYZ",{0:w.m('MULTIPLY',w.m('ADD',px,.25),2.),1:w.m('DIVIDE',pz,.615)}).outputs[0]
F1=w.n("ShaderNodeValue");F2=w.n("ShaderNodeValue");nz=w.n("ShaderNodeTexNoise",{0:pos,2:400.,3:3.}).outputs[0];left=w.m('LESS_THAN',w.m('ADD',px,w.m('MULTIPLY',w.m('SUBTRACT',nz,.5),.0016)),0.)
P1=w.m('MULTIPLY',left,w.m('GREATER_THAN',pz,F1.outputs[0]));P2=w.m('MULTIPLY',w.m('SUBTRACT',1.,left),w.m('GREATER_THAN',pz,F2.outputs[0]));pt=w.m('ADD',P1,P2)
co_=w.img(D+"tex/OLD.png",uv,False);cn_=w.img(D+"tex/NEW.png",uv,False);mk=w.n("ShaderNodeSeparateColor",{0:w.img(D+"tex/M.png",uv)});roug,opn,stuc=mk.outputs[0],mk.outputs[1],mk.outputs[2]
grain=w.n("ShaderNodeTexNoise",{0:pos,2:2600.,3:3.,4:.6}).outputs[0];co_=w.mix(1.,co_,w.mix(grain,(.78,.78,.78,1),(1.2,1.2,1.2,1)),'MULTIPLY');cn_=w.n('ShaderNodeHueSaturation',{0:.488,1:.86,2:1.03,4:cn_}).outputs[0];cn_=w.mix(1.,cn_,w.mix(w.rng(w.n('ShaderNodeTexNoise',{0:w.scl(pos,(1.,1.,.45)),2:22.,3:7.,4:.62}).outputs[0],.32,.70),(.86,.85,.84,1),(1.04,1.03,1.02,1)),'MULTIPLY');cn_=w.mix(opn,cn_,(.80,.78,.72,1));cn_=w.mix(1.,cn_,w.mix(grain,(.93,.93,.93,1),(1.05,1.05,1.05,1)),'MULTIPLY')
t.links.new(w.mix(pt,co_,cn_),p.inputs[0]);dz=w.m('SUBTRACT',pz,w.m('ADD',w.m('MULTIPLY',left,F1.outputs[0]),w.m('MULTIPLY',w.m('SUBTRACT',1.,left),F2.outputs[0])));t.links.new(w.m('ADD',w.m('MULTIPLY',w.m('SUBTRACT',1.,pt),roug),w.m('MULTIPLY',pt,w.rng(dz,.02,.17,.24,.72))),p.inputs["Roughness"]);p.inputs["Specular IOR Level"].default_value=.35
hO=w.img(D+"tex/HO.png",uv);hN=w.img(D+"tex/HN.png",uv);hh_=w.m('ADD',w.m('MULTIPLY',w.m('SUBTRACT',1.,pt),w.m('MULTIPLY',hO,.028)),w.m('MULTIPLY',pt,w.m('MULTIPLY',hN,.028)));hh_=w.m('ADD',hh_,w.m('MULTIPLY',grain,w.m('ADD',.00006,w.m('MULTIPLY',w.m('SUBTRACT',1.,pt),.00016))));t.links.new(w.n("ShaderNodeBump",{0:.55,1:1.,'Height':hh_}).outputs[0],p.inputs["Normal"])
ZC=[.615,.572,.548,.4885,.474,.4005,.3785,.309,.286,.217,.194,.1245,.100,.050,0.];STR=[];nl=int((gx<0).sum())        # strips: only the one under the roller is rebuilt
for a_,b_ in zip(ZC[:-1],ZC[1:]):
    r0=int(round((.615-a_)/.615*(ny-1)));r1=int(round((.615-b_)/.615*(ny-1)))+1
    for c0,c1,sd in((0,nl,0),(nl-1,nx,1)):
        i=np.arange((r1-r0)*(c1-c0)).reshape(r1-r0,c1-c0);q=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],2).reshape(-1,4);STR.append([bulk("facade",CO[r0:r1,c0:c1],q,M),r0,r1,c0,c1,sd,None])
def setfac(f1,f2):
    F1.outputs[0].default_value=f1;F2.outputs[0].default_value=f2
    for L in STR:
        o,r0,r1,c0,c1,sd,last=L;k=int((gz[r0:r1]>(f2 if sd else f1)).sum())
        if k==last:continue
        L[6]=k;c=CO[r0:r1,c0:c1].copy();c[:k,:,1]=YN[r0:r0+k,c0:c1];c[k:,:,1]=YO[r0+k:r1,c0:c1]
        if sd:c[:,0,1]=(YN if f1<0 else YO)[r0:r1,c0]                                             # seam column belongs to the left half
        o.data.vertices.foreach_set("co",c.ravel());o.data.update()
# ================= windows
ax=np.array([-208.3,-125,-41.7,41.7,125,208.3])/1000;FL=[.115,.207,.299,.391];White=plain("white",(.80,.79,.75),.35,0,.3);Green=plain("green",(.012,.10,.080),.35,0,.4);Wood=plain("wood",(.16,.065,.028),.4,0,.5,.35,180.);Iron=plain("iron",(.018,.022,.021),.42,.0,.3);Stone=plain("stone",(.66,.62,.54),.75,0,0,.1);Zinc=plain("zinc",(.30,.33,.35),.45,.8,0,.15,60.)
Mi=bpy.data.materials.new("inside");Mi.use_nodes=True;t=Mi.node_tree;t.nodes.clear();w=G(t);dd=w.n("ShaderNodeVectorMath",{0:w.pos(),1:w.at("lamp",1)},operation='DISTANCE').outputs[1];ton=w.at("ton",2);tm=tnode(w);a=w.m('SUBTRACT',tm,ton)
on=w.m('MAXIMUM',w.m('MULTIPLY',w.m('LESS_THAN',w.m('ABSOLUTE',w.m('SUBTRACT',a,.03)),.03),.5),w.n("ShaderNodeMapRange",{0:a,1:.10,2:.24}).outputs[0]);fall=w.m('DIVIDE',1.,w.m('ADD',.16,w.m('POWER',w.m('DIVIDE',dd,.030),2.)))
em=w.n("ShaderNodeEmission",{0:w.at("wc",0),1:w.m('ADD',w.m('MULTIPLY',w.m('MULTIPLY',on,fall),float(E("LIT","1.0"))),.010)});t.links.new(em.outputs[0],w.n("ShaderNodeOutputMaterial").inputs[0]);Mi.cycles.emission_sampling='NONE'
Mg=bpy.data.materials.new("glass");Mg.use_nodes=True;t=Mg.node_tree;t.nodes.clear();w=G(t);nn=w.n("ShaderNodeBump",{0:.12,1:.0008,'Height':w.n("ShaderNodeTexNoise",{0:w.pos(),2:70.,3:2.}).outputs[0]}).outputs[0];fr=w.m('ADD',.05,w.m('MULTIPLY',w.n("ShaderNodeFresnel",{0:1.5,1:nn}).outputs[0],1.1));mx=w.n("ShaderNodeMixShader",{0:fr,1:w.n("ShaderNodeBsdfTransparent",{0:(.86,.90,.88,1)}).outputs[0],2:w.n("ShaderNodeBsdfGlossy",{0:(1,1,1,1),1:.02,'Normal':nn}).outputs[0]});t.links.new(mx.outputs[0],w.n("ShaderNodeOutputMaterial").inputs[0])
fw,fg,fd=B(),B(),B();gl=B();ins=B();WIN=[];Y0=.0068
def interior(cx,w_,z0,z1,ton,k,depth=.052,wide=.006,bright=1.):
    c=[(1.,.36,.12),(.95,.30,.10),(1.,.42,.18),(.85,.28,.12),(.95,.34,.16),(.95,.38,.17)][k%6];c=tuple(v*bright*rg.uniform(.75,1.15) for v in c);x0,x1=cx-w_/2-wide,cx+w_/2+wide;za,zb=z0-.012,z1+.004;y0,y1=Y0+.004,Y0+depth;L=(cx+rg.uniform(-.3,.3)*w_,y0+depth*rg.uniform(.35,.7),zb-rg.uniform(.012,.02));A=dict(lamp=L,ton=ton)
    ins.add([(x0,y1,za),(x1,y1,za),(x1,y1,zb),(x0,y1,zb)],[(0,1,2,3)],wc=c,**A);ins.add([(x0,y0,za),(x0,y1,za),(x0,y1,zb),(x0,y0,zb)],[(0,1,2,3)],wc=tuple(v*.8 for v in c),**A);ins.add([(x1,y0,za),(x1,y1,za),(x1,y1,zb),(x1,y0,zb)],[(3,2,1,0)],wc=tuple(v*.8 for v in c),**A);ins.add([(x0,y0,zb),(x1,y0,zb),(x1,y1,zb),(x0,y1,zb)],[(0,1,2,3)],wc=(.95,.54,.20),**A);ins.add([(x0,y0,za),(x1,y0,za),(x1,y1,za),(x0,y1,za)],[(3,2,1,0)],wc=(.4,.22,.12),**A)
    r=.0036;n=9;V=[];F=[]                                                                         # pendant lamp
    for a in range(n):
        for b in range(n):u,v=math.pi*a/(n-1),2*math.pi*b/(n-1);V.append((L[0]+r*math.sin(u)*math.cos(v),L[1]+r*math.sin(u)*math.sin(v),L[2]+r*.8*math.cos(u)))
    ins.add(V,[(a*n+b,a*n+b+1,(a+1)*n+b+1,(a+1)*n+b) for a in range(n-1) for b in range(n-1)],wc=(2.6,1.7,.8),**A);ins.box(L[0]-.0002,L[0]+.0002,L[1]-.0002,L[1]+.0002,L[2],zb,wc=(.05,.04,.03),**A)
    for _ in range(int(rg.integers(1,4)) if z1-z0>.04 else 0):                                                          # pictures, shelf
        u=rg.uniform(x0+.004,x1-.012);z=rg.uniform(z0+.016,z1-.018);cc=tuple(np.array((.42,.17,.07))*rg.uniform(.15,1.3)*rg.uniform(.8,1.2,3));ins.box(u,u+rg.uniform(.005,.012),y1-.001,y1-.0004,z,z+rg.uniform(.006,.014),wc=cc,**A)
    if rg.random()<.6:u=rg.uniform(x0,x1-.014);ins.box(u,u+.014,y1-.012,y1-.001,za,za+rg.uniform(.022,.05),wc=tuple(np.array((.30,.17,.09))*rg.uniform(.6,1.6)),**A)
    if k>=0:                                                                                      # curtains with folds
        cc=[(.98,.42,.17),(.92,.36,.14),(.62,.10,.05),(.98,.46,.21),(.60,.22,.10),(.95,.34,.12)][int(rg.integers(6))]
        for sd in(-1,1):
            W2=w_*rg.uniform(.20,.34);n=40;V=[];C_=[];a0=cx+sd*w_/2+sd*.002
            for j in range(n):
                u=j/(n-1);x=a0-sd*(W2+.002)*u;f=math.sin(u*W2*2600+k);V+=[(x,y0+.0012+.0006*f,z0-.003),(x,y0+.0012+.0006*f,z1+.003)];g_=.62+.38*f*.5+.2;C_+=[tuple(v*g_ for v in cc)]*2
            ins.add(V,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(n-1)],wc=C_,lamp=[(L[0],y0+.012,L[2]-.012)]*len(V),ton=[ton]*len(V))
def frame(b,cx,w_,z0,z1,split=.68,mull=True,y=Y0,e=.0016):
    x0,x1=cx-w_/2-.0014,cx+w_/2+.0014;z1=z1+.0010;zt=z0+(z1-z0)*split
    for a in[(x0,x0+e,z0,z1),(x1-e,x1,z0,z1),(x0,x1,z0-.0004,z0+e*1.2),(x0,x1,z1-e,z1+.0006)]:b.box(a[0],a[1],y-.0004,y+.003,a[2],a[3])
    b.box(x0,x1,y-.0012,y+.003,zt-.0010,zt+.0010)
    if mull:b.box(cx-.0010,cx+.0010,y-.0010,y+.003,z0,zt);b.box(cx-.0006,cx+.0006,y,y+.002,zt,z1)
    for a in[(x0+e,cx-.001),(cx+.001,x1-e)]:                                                       # inner casements
        for q_ in[(a[0],a[0]+.0009),(a[1]-.0009,a[1])]:b.box(*q_,y+.0006,y+.0026,z0+e,zt-.001)
        b.box(*a,y+.0006,y+.0026,z0+e,z0+e+.0011);b.box(*a,y+.0006,y+.0026,zt-.0020,zt-.001)
k=0
for fi,b_ in enumerate(FL):
    for i,cx in enumerate(ax):
        z0,z1=b_+.018,b_+.073;tc=tcross(cx,z0-.004);to=tc+rg.uniform(.08,.75);k+=1
        if fi==3 and i==0:to=tcross(cx,z0+.022)+.10
        if (fi,i) in((1,2),(3,4),(0,5)):to=99.                                                     # not everyone is at home
        frame(fw,cx,.030,z0,z1);gl.box(cx-.015,cx+.015,Y0+.0016,Y0+.0017,z0,z1);interior(cx,.030,z0,z1,to,k);WIN.append((cx,z0,z1,to))
for i,cx in enumerate(ax):                                                                        # attic rounds
    n=20;V=[];F=[]
    for r_,y in((.0092,Y0-.0002),(.0076,Y0-.0002),(.0076,Y0+.002)):V+=[(cx+r_*math.cos(2*math.pi*j/n),y,.529+r_*math.sin(2*math.pi*j/n)) for j in range(n)]
    fw.add(V,[(a*n+j,a*n+(j+1)%n,(a+1)*n+(j+1)%n,(a+1)*n+j) for a in(0,1) for j in range(n)]);fw.box(cx-.0005,cx+.0005,Y0,Y0+.0015,.521,.537);fw.box(cx-.008,cx+.008,Y0,Y0+.0015,.5285,.5295);gl.box(cx-.009,cx+.009,Y0+.0012,Y0+.0013,.520,.538);interior(cx,.018,.520,.538,tcross(cx,.515)+rg.uniform(.2,.8),-1,.03,.001,.8)
for i,cx in enumerate(ax):
    door=i in(1,4);w_=.040 if door else .052;z0=.002 if door else .015;to=tcross(cx,.012)+.1+.12*rg.random()
    if door:
        zt=.062
        for a,b in((cx-w_/2,cx-.0003),(cx+.0003,cx+w_/2)):
            fd.box(a,b,Y0,Y0+.003,z0,.024);fd.box(a,a+.004,Y0,Y0+.003,.024,zt);fd.box(b-.004,b,Y0,Y0+.003,.024,zt);fd.box(a+.004,b-.004,Y0-.0008,Y0,.006,.020)
        fd.box(cx-w_/2,cx+w_/2,Y0-.001,Y0+.003,zt,zt+.004);[fd.box(cx+u-.0005,cx+u+.0005,Y0,Y0+.002,zt+.004,.086) for u in(-.010,0,.010)]
    else:
        for a in[(cx-w_/2,cx-w_/2+.002),(cx+w_/2-.002,cx+w_/2),(cx-.001,cx+.001)]:fg.box(*a,Y0-.0004,Y0+.003,z0,.086)
        fg.box(cx-w_/2,cx+w_/2,Y0-.0008,Y0+.003,z0,z0+.007);fg.box(cx-w_/2,cx+w_/2,Y0-.001,Y0+.003,.063,.0655)
    gl.box(cx-w_/2,cx+w_/2,Y0+.0016,Y0+.0017,z0,.087);interior(cx,w_,z0+.004,.084,to,-1,.058,.004,1.25)
fw.obj("frames",White);fg.obj("shopframes",Green);fd.obj("doors",Wood);gl.obj("glass",Mg);ins.obj("inside",Mi)
# ================= people
PE={}
def person(i,loc,h,rz=0.,par=None,nm=None):
    if i not in PE:o=link([f"P{i}"],D+f"ph/pe/P{i}.blend")[0];PE[i]=o.data;col.objects.unlink(o)
    o=bpy.data.objects.new(nm or f"per{i}",PE[i]);col.objects.link(o);k=h/40;o.scale=(k,k,k);o.location=loc;o.rotation_euler=(0,0,rz)
    if par:o.parent=par
    return o
if not E("NOPE"):
    for i,(fi,a,x,y) in enumerate(((3,2,.004,.020),(2,3,-.005,.024),(1,0,.003,.022),(0,3,.004,.022))):person((5,1,2,6)[i],(ax[a]+x,y,FL[fi]+.002),1.0,rg.uniform(-.5,.5))
    HERO=person(0,(ax[0]+.003,.019,FL[3]+.004),1.04,-.15)
# ================= balconies: grow out of the wall once the roller has passed
BAL=[];Leaf=plain("leaf",(.045,.13,.025),.5,0,0,.5,900.);Ml,t,p,w=mat("bloom");t.links.new(w.at("wc",0),p.inputs[0]);p.inputs["Roughness"].default_value=.5
def balcony(cx,b_,fcol,folk):
    e=bpy.data.objects.new("bal",None);col.objects.link(e);e.location=(cx,-.0004,b_);W2=.0325;d=.031;st_,ir=B(),B();st_.box(-W2-.0015,W2+.0015,-d-.0015,0,-.0005,.0032);st_.box(-W2,W2,-d,0,-.0022,-.0005)
    for u in(-.024,.024):
        for j in range(6):q=j/5;st_.box(u-.0028,u+.0028,-d*.80*(1-q)**.55-.001,0,-.0022-.0125*(j+1)/6,-.0022-.0125*j/6)
    H_=.0275;ir.box(-W2,W2,-d-.0006,-d+.0008,H_-.0010,H_+.0004);[ir.box(u-.0007 if u<0 else u-.0001,u+.0001 if u<0 else u+.0007,-d,0,H_-.0010,H_+.0004) for u in(-W2,W2)]
    ir.box(-W2,W2,-d-.0002,-d+.0004,.0055,.0061);ir.box(-W2,W2,-d-.0002,-d+.0004,H_-.0052,H_-.0047);[ir.box(u-.0003,u+.0003,-d,0,.0055,.0061) for u in(-W2,W2)]
    for u in np.linspace(-W2,W2,27):ir.box(u-.00022,u+.00022,-d-.0002,-d+.0002,.0032,H_)
    for sd in(-W2,W2):
        for v in np.linspace(-d,-.001,12):ir.box(sd-.00022,sd+.00022,v-.0002,v+.0002,.0032,H_)
    for u in np.linspace(-W2,W2,14)[:-1]+W2/13:                                                    # rings in the upper band
        n=12;V=[(u+r_*math.cos(2*math.pi*j/n),-d-.0003,H_-.0029+r_*math.sin(2*math.pi*j/n)) for r_ in(.0016,.0011) for j in range(n)];ir.add(V,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)])
    fb=B();fb.box(-W2+.003,W2-.003,-d-.0062,-d-.0010,H_-.0072,H_-.0022);N=900;P=np.stack([rg.uniform(-W2+.002,W2-.002,N),-d-.0036+rg.normal(0,.0024,N),H_-.0022+rg.gamma(2.,.0013,N)-.0035*(rg.random(N)<.35)],1);D1=rg.normal(size=(N,3));D1/=np.linalg.norm(D1,axis=1,keepdims=True);D2=np.cross(D1,rg.normal(size=(N,3)));D2/=np.linalg.norm(D2,axis=1,keepdims=True)
    fl=rg.random(N)<.36;sz=np.where(fl,rg.uniform(.0006,.00115,N),rg.uniform(.0008,.0017,N))[:,None];V=np.stack([P-D1*sz-D2*sz*.7,P+D1*sz-D2*sz*.7,P+D1*sz+D2*sz*.7,P-D1*sz+D2*sz*.7],1).reshape(-1,3);C_=np.where(fl[:,None],np.array(fcol)*rg.uniform(.7,1.25,(N,1)),np.array((.05,.14,.028))*rg.uniform(.5,1.6,(N,1)));C_=np.repeat(C_,4,0)
    for o in(st_.obj("slab",Stone),ir.obj("rail",Iron),fb.obj("fbox",Green),bulk("flowers",V,np.arange(4*N).reshape(-1,4),Ml,False,dict(wc=C_))):o.parent=e
    pp=[person(i,(x,y,.0032),h,rz,e) for i,x,y,h,rz in folk];BAL.append((e,tcross(cx,b_-.036)+.02,pp));return e
Rd,Pk,Wh_=(.62,.02,.02),(.70,.12,.30),(.75,.72,.65)
balcony(ax[1],FL[2],Rd,[(0,-.010,-.0175,1.,.1)]);balcony(ax[1],FL[1],Wh_,[(2,.012,-.018,1.,-.2)]);balcony(ax[1],FL[0],Pk,[(1,-.012,-.018,1.,.25),(4,.010,-.019,.98,-.1)])
balcony(ax[4],FL[2],Pk,[(3,.006,-.017,.97,-.2)]);balcony(ax[4],FL[1],Rd,[(5,-.012,-.018,1.,.2),(1,.009,-.017,1.,-.3)]);balcony(ax[4],FL[0],Wh_,[(0,.008,-.018,1.,-.15)])
def bscale(t,t0):q=min(1,max(0,(t-t0)/.42));return max(.001,1-(1-q)**3*(1-1.9*q)) if q>0 else .001
# awnings over the shops
AWN=[];Ma,t,p,w=mat("awning");xx=w.n("ShaderNodeSeparateXYZ",{0:w.n("ShaderNodeTexCoord").outputs[3]}).outputs[0];t.links.new(w.mix(w.m('GREATER_THAN',w.m('FRACT',w.m('DIVIDE',w.m('ADD',xx,.029),.0116)),.5),(.012,.12,.095,1),(.78,.75,.66,1)),p.inputs[0]);p.inputs["Roughness"].default_value=.85
for i in(0,2,3,5):
    n=30;V=[];F=[]
    for j in range(n):x=-.029+.058*j/(n-1);sag=.0006*math.cos(j/(n-1)*2*math.pi*5);V+=[(x,0,0),(x,-.024,-.0125-.0006+sag*.4),(x,-.0243,-.0168+.0009*abs(math.sin(j/(n-1)*math.pi*5)))]
    for j in range(n-1):F+=[(3*j+q_,3*j+3+q_,3*j+4+q_,3*j+1+q_) for q_ in(0,1)]
    o=bulk("awn",V,F,Ma);o.location=(ax[i],-.0042,.0905);AWN.append((o,tcross(ax[i],.032)+.10+.05*i%3))
# ================= roof
def aged(M,col_old,f=.8):                                                                         # still derelict on the right until the second stroke
    t=M.node_tree;p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');w=G(t);sx=w.n("ShaderNodeSeparateXYZ",{0:w.pos()});o=w.m('MULTIPLY',w.m('GREATER_THAN',sx.outputs[0],0.),w.m('LESS_THAN',tnode(w),T2+.10));src=p.inputs[0].links[0].from_socket if p.inputs[0].links else w.n("ShaderNodeRGB").outputs[0]
    if not p.inputs[0].links:src.default_value=p.inputs[0].default_value
    n=w.n("ShaderNodeTexNoise",{0:w.pos(),2:42.,3:6.,4:.65}).outputs[0];t.links.new(w.mix(w.m('MULTIPLY',o,f),src,w.mix(w.rng(n,.42,.60),tuple(v*.45 for v in col_old)+(1,),(*col_old,1))),p.inputs[0])
Ms_,t,p,w=mat("slate");c_=w.scl(w.pos(),(6.,6.,7.));uvr=w.n("ShaderNodeCombineXYZ",{0:w.n("ShaderNodeSeparateXYZ",{0:c_}).outputs[0],1:w.n("ShaderNodeSeparateXYZ",{0:c_}).outputs[2]}).outputs[0];t.links.new(w.mix(1.,w.img(D+"ph/grey_roof_01_Diff.jpg",uvr,False,'REPEAT'),(.70,.76,.85,1),'MULTIPLY'),p.inputs[0]);p.inputs["Roughness"].default_value=.55;t.links.new(w.n("ShaderNodeBump",{0:.8,1:.0009,'Height':w.img(D+"ph/grey_roof_01_Disp.png",uvr,True,'REPEAT')}).outputs[0],p.inputs["Normal"])
aged(Ms_,(.10,.095,.08),.75);aged(Zinc,(.16,.10,.06),.8)
rf=B();rf.add([(-.25,-.002,.615),(.25,-.002,.615),(.25,.036,.692),(-.25,.036,.692)],[(0,1,2,3)]);rf.add([(-.25,.036,.692),(.25,.036,.692),(.25,.16,.722),(-.25,.16,.722)],[(0,1,2,3)]);rf.add([(-.25,-.002,.615),(-.25,.036,.692),(-.25,.16,.722),(-.25,.16,.0),(-.25,.004,.0)],[(0,1,2,3)]);rf.add([(.25,-.002,.615),(.25,.036,.692),(.25,.16,.722),(.25,.16,.0)],[(3,2,1,0)]);rf.obj("roof",Ms_)
zb=B();zb.box(-.2505,.2505,-.0185,-.0135,.6135,.6172);zb.box(-.2505,.2505,-.016,.004,.6146,.6156);zb.box(-.25,.25,.0335,.0385,.6895,.6945)
dw,dg_,ds=B(),B(),B();ins2=ins=B();gl2=B()
for i in range(6):
    cx=ax[i];wo=.0150;z0,z1=.632,.664;y=.0015
    ds.box(cx-wo-.004,cx-wo,y,.05,.618,z1+.002);ds.box(cx+wo,cx+wo+.004,y,.05,.618,z1+.002);ds.box(cx-wo,cx+wo,y,.05,.618,z0);ds.box(cx-wo-.0055,cx+wo+.0055,y-.003,.05,z1+.001,z1+.0042)
    n=16;V=[];F=[]
    for yy in(y-.003,.055):
        for j in range(n+1):a=math.pi*j/n;V.append((cx+(wo+.0055)*math.cos(a),yy,z1+.004+.0105*math.sin(a)))
    zb.add(V,[(j,j+1,n+2+j,n+1+j) for j in range(n)]);ds.add([(cx,y-.0024,z1+.004)]+[(v[0],y-.0024,v[2]) for v in V[:n+1]],[(0,j+2,j+1,0) if False else (0,j+1,j+2) for j in range(n)] if False else [(0,1,2,3)]);ds.add([(cx+(wo+.005)*math.cos(math.pi*j/n),y-.0026,z1+.0035+.0098*math.sin(math.pi*j/n)) for j in range(n+1)],[(j,j+1,n-j-1,n-j) for j in range(n//2)])
    frame(dw,cx,.030,z0,z1,.66,True,y+.003);gl2.box(cx-.015,cx+.015,y+.0048,y+.0049,z0,z1);Yk=Y0;Y0=y+.003;interior(cx,.030,z0,z1,(3.0 if cx<0 else T2+.4)+rg.uniform(0,2.) if i not in(2,) else 99,i,.030,.0,.9);Y0=Yk
Mdo=plain("dorm",(.72,.69,.61),.6);aged(Mdo,(.17,.155,.135),.95);Wh2=plain("white2",(.80,.79,.75),.35);aged(Wh2,(.13,.12,.11),.95);zb.obj("zinc",Zinc,True);ds.obj("dormer",Mdo);dw.obj("dframes",Wh2);gl2.obj("dglass",Mg);ins.obj("inside2",Mi)
ch=B();[ch.box(x-.013,x+.013,.075,.095,.69,.752) for x in(-.15,.02,.19)];[ch.box(x-.015,x+.015,.073,.097,.752,.756) for x in(-.15,.02,.19)]
Mbr,t,p,w=mat("brick");c_=w.scl(w.pos(),(12.,12.,12.));uvr=w.n("ShaderNodeCombineXYZ",{0:w.n("ShaderNodeSeparateXYZ",{0:c_}).outputs[0],1:w.n("ShaderNodeSeparateXYZ",{0:c_}).outputs[2]}).outputs[0];t.links.new(w.mix(1.,w.img(D+"ph/brick_wall_006_Diff.jpg",uvr,False,'REPEAT'),(.34,.30,.30,1),'MULTIPLY'),p.inputs[0]);p.inputs["Roughness"].default_value=.9;ch.obj("chim",Mbr)
# ================= neighbours
for q_,(x0,flip,top) in enumerate(((-.5715,False,.585),(.2515,True,.600))):
    h=np.load(D+f"tex/NB{q_}.npy");stp=4;h=cv2.resize(h,(320,660),interpolation=cv2.INTER_AREA);nn_=int(top*1000);h=h[660-nn_:];ny_,nx_=h.shape;xs=np.linspace(0,.32,nx_);zs=np.linspace(top,0,ny_);V=np.stack([np.broadcast_to((x0+xs)[None],(ny_,nx_)),-h*.001+.004,np.broadcast_to(zs[:,None],(ny_,nx_))],2);i_=np.arange(nx_*ny_).reshape(ny_,nx_)
    M,t,p,w=mat(f"nb{q_}");sx=w.n("ShaderNodeSeparateXYZ",{0:w.pos()});uv=w.n("ShaderNodeCombineXYZ",{0:w.m('DIVIDE',w.m('SUBTRACT',sx.outputs[0],x0),.32),1:w.m('DIVIDE',sx.outputs[2],.66)}).outputs[0];c=w.img(D+f"tex/NB{q_}.png",uv,False);t.links.new(w.mix(1.,c,(.82,.84,.88,1),'MULTIPLY'),p.inputs[0]);p.inputs["Roughness"].default_value=.8
    bulk(f"nb{q_}",V,np.stack([i_[1:,:-1],i_[1:,1:],i_[:-1,1:],i_[:-1,:-1]],2).reshape(-1,4),M)
    r_=B();r_.add([(x0,-.004,top),(x0+.32,-.004,top),(x0+.32,.05,top+.055),(x0,.05,top+.055)],[(0,1,2,3)]);r_.add([(x0,.05,top+.055),(x0+.32,.05,top+.055),(x0+.32,.16,top+.075),(x0,.16,top+.075)],[(0,1,2,3)]);r_.obj("nroof",Ms_);c_=B();c_.box(x0,x0+.32,-.010,.0,top-.008,top+.002);c_.obj("ngut",plain("ng",(.22,.22,.21),.8));c_=B();c_.box(x0+.10,x0+.125,.06,.08,top+.04,top+.115);c_.obj("nch",Mbr)
bk=B();bk.box(-3,3,.20,.21,-.01,.30);bk.obj("back",plain("bk",(.20,.20,.21),.9))
# ================= street
def ground(nm,y0,y1,z,tex,k,tint,wet):
    M,t,p,w=mat(nm);pos=w.pos();uv=w.scl(pos,k);dn=w.n("ShaderNodeTexNoise",{0:w.scl(pos,(1.,1.25,1.)),2:16.,3:6.,4:.6}).outputs[0];pu=w.rng(dn,.68-.10*wet,.73-.10*wet);c=w.mix(1.,w.img(D+f"ph/{tex}_Diff.jpg",uv,False,'REPEAT'),(*tint,1),'MULTIPLY');dirt=w.n("ShaderNodeTexNoise",{0:pos,2:26.,3:6.}).outputs[0];c=w.mix(1.,c,w.mix(dirt,(.62,.62,.62,1),(1.15,1.13,1.1,1)),'MULTIPLY');t.links.new(w.mix(pu,c,w.mix(1.,c,(.36,.36,.37,1),'MULTIPLY')),p.inputs[0]);t.links.new(w.rng(pu,0.,1.,.62-.34*wet,.04),p.inputs["Roughness"])
    t.links.new(w.n("ShaderNodeBump",{0:w.rng(pu,0,1,.9-.35*wet,.08),1:.0016,'Height':w.img(D+f"ph/{tex}_Disp.png",uv,True,'REPEAT')}).outputs[0],p.inputs["Normal"]);bulk(nm,[(-3,y0,z),(3,y0,z),(3,y1,z),(-3,y1,z)],[(0,1,2,3)],M,False)
ground("walk",-.105,.02,0.,"concrete_pavers",(21.,21.,21.),(.75,.74,.72),.35);ground("road",-3.,-.105,-.0035,"cobblestone_floor_04",(27.,27.,27.),(.36,.40,.47),.90)
cb=B();cb.box(-3,3,-.1085,-.105,-.004,.0006);cb.obj("curb",plain("curb",(.20,.20,.20),.6,0,0,.35,120.))
LAST=[None];LATE=[]
def gltf(n,loc,k,rz=0.):
    f=D+f"ph/m/{n}.blend"
    with bpy.data.libraries.load(f) as(a,c):c.objects=list(a.objects)
    L=list(c.objects);LAST[0]=dup(L,loc,k,rz);return None,L
def dup(new,loc,k,rz):
    e=bpy.data.objects.new("dup",None);col.objects.link(e);e.location=loc;e.scale=(k,k,k);e.rotation_euler=(0,0,rz)
    for o in new:n=bpy.data.objects.new("d",o.data);col.objects.link(n);n.parent=e;n.matrix_basis=o.matrix_basis.copy()
    return e
if not E("NOPROP"):
    K=1/40
    e,L_=gltf("street_lamp_01",(-.262,-.092,0),K*1.15);dup(L_,(.262,-.092,0),K*1.15,math.pi);gltf("covered_car",(-.36,-.150,-.0035),K,math.pi/2)
    e,tr=gltf("tree_lo",(-.375,-.36,0),K*.60,.4);dup(tr,(.44,-.19,0),K*.62,2.4)
    _,tb=gltf("outdoor_table_chair_set_01",(ax[2]-.004,-.052,0),K,.2);LATE=[(dup(tb,(ax[0]+.004,-.055,0),K,1.9),T1+.75),(dup(tb,(ax[3]+.006,-.055,0),K,1.4),T3+.7),(dup(tb,(ax[5]-.006,-.052,0),K,.6),T3+.9)];LATE.append((LAST[0],T1+.55))
    
# ================= roller, handle, hand (from "Die Wand")
RT=bpy.data.objects.new("roller",None);col.objects.link(RT);SP=bpy.data.objects.new("spin",None);col.objects.link(SP)
Mp,t,pp,w=mat("nap");pp.inputs[0].default_value=(.93,.86,.72,1);pp.inputs['Emission Color'].default_value=(.95,.86,.70,1);pp.inputs['Emission Strength'].default_value=.05;pp.inputs["Roughness"].default_value=.20;Mb=plain("body",(.93,.86,.72),.4)
Ms=plain("steel",(.62,.61,.59),.28,1.);Mh,t,ph,w=mat("handle");dn=w.n("ShaderNodeTexNoise",{0:w.n("ShaderNodeTexCoord").outputs[3],2:70.,3:5.,4:.65}).outputs[0];wh_=w.rng(dn,.60,.625);t.links.new(w.mix(wh_,(.012,.115,.092,1),(.78,.76,.70,1)),ph.inputs[0]);ph.inputs["Roughness"].default_value=.38;ph.inputs["Coat Weight"].default_value=.25;t.links.new(w.n("ShaderNodeBump",{0:.5,1:.0006,'Height':wh_}).outputs[0],ph.inputs["Normal"])
L2=.125
def tube(prof,seg,M,nm,par,ax_='x'):
    V=[];F=[]
    for u,r in prof:
        for j in range(seg):a=2*math.pi*j/seg;V.append((u,r*math.cos(a),r*math.sin(a)) if ax_=='x' else (r*math.cos(a),r*math.sin(a),u))
    for k in range(len(prof)-1):
        for j in range(seg):F.append((k*seg+j,k*seg+(j+1)%seg,(k+1)*seg+(j+1)%seg,(k+1)*seg+j))
    o=bulk(nm,V,F,M);o.parent=par;return o
tube([(-L2+.001,.0),(-L2+.001,.0205),(-L2+.004,.0225),(L2-.004,.0225),(L2-.001,.0205),(L2-.001,0)],64,Mb,"core",SP);tube([(L2-.001,.0),(L2+.004,.0),(L2+.004,.013),(L2+.001,.0155),(L2-.002,.0155)],48,Mh,"cap",SP);tube([(-L2+.002,.0155),(-L2-.001,.0155),(-L2-.004,.013),(-L2-.004,0)],48,Mh,"cap2",SP)
N=int(E("NAP","90000"));K_=5;gr=np.random.default_rng(5);X0=gr.uniform(-L2+.0005,L2-.0005,N);A0=gr.uniform(0,2*np.pi,N);nc=max(1,N//34);cx_=gr.uniform(-L2,L2,nc);ca=gr.uniform(0,2*np.pi,nc)
from scipy.spatial import cKDTree
kk=cKDTree(np.stack([cx_,.026*np.cos(ca),.026*np.sin(ca)],1)).query(np.stack([X0,.026*np.cos(A0),.026*np.sin(A0)],1))[1];da=(ca[kk]-A0+np.pi)%(2*np.pi)-np.pi;U=np.linspace(0,1,K_)[None];cl=gr.uniform(.60,1.0,(N,1))*U**.9;LN=(.0054*gr.uniform(.75,1.12,nc)[kk]*gr.uniform(.85,1.05,N))[:,None]
RX=X0[:,None]+(cx_[kk]-X0)[:,None]*cl+.0007*gr.normal(size=(N,1))*U;RA=A0[:,None]+da[:,None]*cl+(.12*gr.normal(size=(N,1))-.16)*U;RR=.0236+LN*U;endf=np.clip((np.abs(RX)-(L2-.004))/.004,0,1);RR=RR-.0022*endf**2
hc=bpy.data.hair_curves.new("nap");hc.add_curves([K_]*N);nap=bpy.data.objects.new("nap",hc);col.objects.link(nap);hc.materials.append(Mp);a=hc.attributes.get("radius") or hc.attributes.new("radius",'FLOAT','POINT');a.data.foreach_set("value",(np.full((N,1),.00034)*(1-.35*U)).ravel().astype(np.float32))
SPIN=[0.,None]
def spin(t):                                                                                      # rolled distance / radius
    z=roll(t)[2]
    if t<=T1:return -(z-.6)/.0265
    if t<T2:return -(.030-.6)/.0265+2.5*(1-math.exp(-(t-T1)*2))
    return -(z-.6)/.0265
def naps():
    P=np.stack([RX,RR*np.cos(RA),RR*np.sin(RA)],2).astype(np.float32);hc.attributes["position"].data.foreach_set("vector",P.ravel());hc.update_tag()
naps();nap.parent=SP
def curve(pts,r,M,par):
    c=bpy.data.curves.new("wire","CURVE");c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.resolution_u=16;sp=c.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
    for b,q in zip(sp.bezier_points,pts):b.co=q;b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new("wire",c);col.objects.link(o);c.materials.append(M);o.parent=par
AXD=Vector((-.10,-.70,.72)).normalized();HB=Vector((.012,-.088,.082))
curve([(L2,0,0),(L2+.014,0,0),(L2+.0205,-.006,.006),(L2+.020,-.030,.029),(L2+.012,-.041,.040),(L2-.02,-.046,.045),(.045,-.050,.049),(.020,-.058,.056),HB+AXD*.02],.0033,Ms,RT)
hz=[(.0,.0065),(.002,.0085),(.012,.0105),(.020,.0140),(.030,.0150),(.050,.0142),(.075,.0150),(.100,.0146),(.118,.0156),(.126,.0135),(.129,.007),(.1295,0)];hd=tube(hz,48,Mh,"grip",RT,'z');hd.matrix_local=Matrix.Translation(HB)@AXD.to_track_quat('Z','X').to_matrix().to_4x4()
arm=link(["ARM","SLEEVE"],WD+"w2.blend");Zax=-AXD;want=Vector([float(v) for v in E("ARMDIR",".80,-.35,.45").split(",")]);best=None
for a in np.arange(0,360,3):
    Rm=(Matrix.Rotation(math.radians(a),3,Zax)@Zax.to_track_quat('Z','X').to_matrix());d=(Rm@Vector((-.317,.063,-.055)).normalized()).dot(want)
    if best is None or d>best[0]:best=(d,Rm)
HM=Matrix.Translation(HB+AXD*.072)@best[1].to_4x4();AR=bpy.data.objects.new("armroot",None);col.objects.link(AR)
for o in arm:
    o.parent=AR;o.matrix_parent_inverse=Matrix();o.matrix_basis=Matrix()
    if o.name.startswith("ARM"):                                                                  # the forearm ends inside the sleeve
        import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x<-.125],context='VERTS');bm.to_mesh(o.data);bm.free()
    if o.name.startswith("SLEEVE"):                                                               # longer sleeve: stretch everything behind the elbow away along the arm
        v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get("co",v);v=v.reshape(-1,3);k_=np.clip((-.24-v[:,0])/.18,0,1);ex=float(E("EXT",".55"))*k_**1.0;dr=np.array([-.96,-.10,.10]);dr/=np.linalg.norm(dr);v+=dr[None]*ex[:,None];v[:,1:]+=np.stack([.004*np.sin(v[:,0]*55+v[:,2]*40),.005*np.sin(v[:,0]*41+1+v[:,1]*50)],1)*k_[:,None];o.data.vertices.foreach_set("co",v.astype(np.float32).ravel());o.data.update()
for M in bpy.data.materials:                                                                      # paint flecks, a little age
    if M.name.startswith("skin"):
        t=M.node_tree;w=G(t);p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');l=p.inputs[0].links[0].from_socket;ob=w.n("ShaderNodeTexCoord").outputs[3];l=w.n("ShaderNodeHueSaturation",{0:.5,1:.95,2:.88,4:l}).outputs[0];d1=w.n("ShaderNodeTexNoise",{0:ob,2:95.,3:4.,4:.6,8:.7}).outputs[0];d2=w.n("ShaderNodeTexNoise",{0:ob,2:18.,3:2.}).outputs[0];wp=w.m('MULTIPLY',w.rng(d1,.62,.645),w.rng(d2,.46,.58));t.links.new(w.mix(wp,l,(.78,.72,.60,1)),p.inputs[0])
        fine=w.n("ShaderNodeTexVoronoi",{0:ob,2:760.},feature='DISTANCE_TO_EDGE').outputs[0];wr=w.n("ShaderNodeTexNoise",{0:ob,2:130.,3:5.,4:.62,8:1.3}).outputs[0];ht=w.m('ADD',w.m('MULTIPLY',w.rng(fine,0,.25),.35),w.m('MULTIPLY',wr,1.2));on=p.inputs["Normal"].links[0].from_socket;t.links.new(w.n("ShaderNodeBump",{0:.7,1:.001,'Height':ht,'Normal':on}).outputs[0],p.inputs["Normal"])
# ================= crumbs falling from the dead wall
CH=[];rc=np.random.default_rng(21);Mch=[plain("chip1",(.42,.41,.39),.9,0,0,.3,900.),plain("chip2",(.62,.61,.59),.9,0,0,.3,900.),plain("chip3",(.30,.24,.20),.9)]
for T_0,n_,x_c,z_c in((.32,13,-.176,.575),(.95,9,-.098,.545),(1.55,16,-.150,.520),(2.0,14,-.09,.500),(2.9,12,-.19,.42),(3.5,10,-.13,.36)):
    for _ in range(n_):
        sz=.00045*rc.lognormal(0,.55);P_=rc.normal(size=(7,3));P_/=np.linalg.norm(P_,axis=1,keepdims=True);P_=P_*np.array([1.,.45,.8])*rc.uniform(.7,1.2,(7,1))*sz
        from scipy.spatial import ConvexHull
        o=bulk("chip",P_,ConvexHull(P_).simplices,Mch[int(rc.integers(3))],False);CH.append((o,T_0+rc.gamma(2.,.09),x_c+rc.normal(0,.016),z_c+rc.normal(0,.008),rc.normal(0,.012),rc.uniform(.004,.03),rc.uniform(-14,14,3)))
def chips(t,f,k):
    for o,t0,x,z,vx,vy,w_ in CH:
        u=t-t0;zz=z-.5*1.9*u*u-.02*u
        if k==0:o.hide_render=u<0 or zz<.10
        if o.hide_render and k==0:continue
        if u<-.05 or zz<.0:continue
        u=max(u,0);o.location=(x+vx*u,-.0022-vy*u,z-.5*1.9*u*u-.02*u);o.rotation_euler=(w_[0]*u,w_[1]*u,w_[2]*u);o.keyframe_insert("location",frame=f+k);o.keyframe_insert("rotation_euler",frame=f+k)
# ================= light: grey morning turns into a golden evening
wd=bpy.data.worlds.new("w");s.world=wd;wd.use_nodes=True;t=wd.node_tree;w=G(t);bgn=t.nodes["Background"];mp=w.n("ShaderNodeMapping",{0:w.n("ShaderNodeTexCoord").outputs[0],2:(0,0,math.radians(float(E("SKYR","150"))))},vector_type='POINT');im=bpy.data.images.load(D+f"ph/{E('SKY','citrus_orchard_puresky')}.hdr");sk=w.n("ShaderNodeTexEnvironment",{0:mp.outputs[0]},image=im).outputs[0]
GO=w.n("ShaderNodeValue");bw=w.n("ShaderNodeRGBToBW",{0:sk}).outputs[0];gc=w.n("ShaderNodeCombineColor",{0:w.m('MULTIPLY',bw,.92),1:w.m('MULTIPLY',bw,.99),2:w.m('MULTIPLY',bw,1.10)}).outputs[0];gc=w.mix(.62,gc,(.30,.335,.375,1));t.links.new(w.mix(GO.outputs[0],gc,sk),bgn.inputs[0]);SKS=w.n("ShaderNodeValue");t.links.new(SKS.outputs[0],bgn.inputs[1])
sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun","SUN"));col.objects.link(sun);sd=Vector([float(v) for v in E("SDIR",".80,.36,-.30").split(",")]).normalized();sun.rotation_euler=sd.to_track_quat('-Z','Y').to_euler()
gb=B();r_=np.random.default_rng(12);u=-3.2                                                              # skyline across the street: its shadow climbs over the lower floors
while u<.0:
    W_=r_.uniform(.18,.34);H=float(E("GOH",".60"))+r_.uniform(-.05,.05);gb.add([(-1.2,u,-.1),(-1.2,u+W_,-.1),(-1.2,u+W_,H),(-1.2,u+W_*.5,H+r_.uniform(0,.06)),(-1.2,u,H)],[(0,1,2,3)]);gb.add([(-1.2,u,H-.1),(-1.2,u+W_,H-.1),(-1.2,u+W_,H),(-1.2,u,H)],[(0,1,2,3)]);u+=W_
go=gb.obj("gobo",Iron);go.visible_camera=go.visible_diffuse=go.visible_glossy=go.visible_transmission=False
gold=lambda t:sm((t-3.3)/4.2)
dusk=lambda t:sm((t-8.3)/3.4)                                                                   # evening falls, the windows take over
def light(t):
    g=gold(t);u=dusk(t);GO.outputs[0].default_value=g;SKS.outputs[0].default_value=(1-g)*float(E("SK0",".95"))+g*float(E("SK1",".40"));sun.data.energy=((1-g)*float(E("SU0","1.1"))+g*float(E("SU1","5.0")))*(1-.93*u);SKS.outputs[0].default_value*=1-.42*u;go.hide_render=t<3.3;sun.data.angle=(1-g)*.30+g*.012;sun.data.color=(1.,.95-.25*g,.90-.50*g)
# ================= camera: one take
nz_=lambda t,sd,f:.6*math.sin(t*f*2.1+sd)+.4*math.sin(t*f*3.7+2.1*sd)
CZ=PI([-.5,0,1.2,2.2,3.0,3.8,4.6,5.6,6.8,9.,12.],[.478,.4775,.4765,.466,.448,.432,.400,.345,.318,.318,.318])
def cam(t):
    b=sm((t-3.55)/3.6);d=.335*(1-.03*sm(t/2.5))*(1-b)+1.42*b if False else math.exp(math.log(.335*(1-.035*sm(t/2.6)))*(1-b)+math.log(1.46)*b);x=(-.125-.036*sm((t-1.9)/1.7))*(1-b);z=float(CZ(t));h=.0010+.0022*b
    p=Vector((x+h*nz_(t,1,1.1)-.020*(1-b)-.05*b,-d,z+h*nz_(t,2,.9)-.055*b));tg=Vector((x+.0008*nz_(t,3,1.5),0,z+.0008*nz_(t,4,1.3)+.012*b));return p,tg,45.,.35*nz_(t,5,.8)
cd=bpy.data.cameras.new("cam");C=bpy.data.objects.new("cam",cd);col.objects.link(C);s.camera=C;cd.clip_start=.02;cd.lens=45;cd.sensor_width=36;C.rotation_mode='QUATERNION';cd.dof.use_dof=True
QA=[None]
def key(f):
    t0=f/FPS;P=[];[o.animation_data_clear() for o in[C,RT,AR,SP]+[b[0] for b in BAL]+[a[0] for a in AWN]+[c[0] for c in CH]]
    for k in(-.5,0,.5):
        t=t0+k/FPS;p,tg,l,ro=cam(t);q=(tg-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(ro));q=q if not P or q.dot(P[0])>0 else -q;P.append(q);fr=f+k;C.location=p;C.rotation_quaternion=q;C.keyframe_insert("location",frame=fr);C.keyframe_insert("rotation_quaternion",frame=fr)
        x,li,z=roll(t);RT.location=(x,-(R-GAP)-li,z);RT.keyframe_insert("location",frame=fr);SP.location=RT.location;SP.rotation_euler=(spin(t),0,0);SP.keyframe_insert("location",frame=fr);SP.keyframe_insert("rotation_euler",frame=fr)
        sw=math.radians(1.6*math.sin(t*1.9)+.9*math.sin(t*3.3+.5));AR.matrix_world=Matrix.Translation(RT.location)@Matrix.Translation(HB)@Matrix.Rotation(sw,4,AXD)@Matrix.Translation(-HB)@HM;AR.rotation_mode='QUATERNION';qa=AR.rotation_quaternion.copy();qa=qa if QA[0] is None or qa.dot(QA[0])>0 else -qa;QA[0]=qa;AR.rotation_quaternion=qa;AR.keyframe_insert("location",frame=fr);AR.keyframe_insert("rotation_quaternion",frame=fr)
        for e,tb_,_p in BAL:v=bscale(t,tb_);e.scale=(.6+.4*min(1,v),v,.75+.25*min(1,v));e.keyframe_insert("scale",frame=fr)
        chips(t,f,k)
        for o,ta in AWN:v=bscale(t,ta);o.scale=(1,v,.3+.7*v);o.keyframe_insert("scale",frame=fr)
    for e,tb_,pp_ in BAL:
        h=t0<tb_
        for o in e.children:o.hide_render=h
        for i,o in enumerate(pp_):
            q=sm((t0-tb_-.30-.18*i)/.55);o.hide_render=q<=0;y0=o.get("y0",o.location.y);o["y0"]=y0;o.location.y=y0+(1-q)*.017;b0=o.get("b0",o.rotation_euler.z);o["b0"]=b0;o.rotation_euler.z=b0+.10*math.sin(t0*2.3+i*2+e.location.z*30)     # steps out of the room, sways
    for o,ta in AWN:o.hide_render=t0<ta
    for e,ta in LATE:
        v=max(.001,bscale(t0,ta));e.scale=(v/40,v/40,v/40)
        for o in e.children:o.hide_render=t0<ta
    setfac(*front(t0));light(t0);s.view_settings.exposure=float(E('EXP','0'))+float(E('EX0','.55'))*(1-gold(t0+.6));[setattr(x.outputs[0],"default_value",t0) for x in TT];b=sm((t0-3.3)/2.4);cd.dof.focus_distance=(Vector(cam(t0)[0])-Vector(cam(t0)[1])).length-.012*(1-b);cd.dof.aperture_fstop=5.6+ (22-5.6)*b
if E("X"):
    for k in E("X").split(","):
        if k=="arm":[setattr(o,"hide_render",True) for o in arm]
        if k=="roller":
            for o in[nap,hd]+list(SP.children)+list(RT.children)+arm:o.hide_render=True
        if k=="dof":cd.dof.use_dof=False
if __name__=="__main__":
    out,Wd_,Hd_,SPP,fr=sys.argv[1:6];os.makedirs(out,exist_ok=True);r=s.render;r.engine='CYCLES';cy=s.cycles;cy.samples=int(SPP);cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=float(E('AT','.04'));cy.max_bounces=5;cy.diffuse_bounces=int(E('DB','2'));cy.glossy_bounces=2;cy.transmission_bounces=1;cy.transparent_max_bounces=10;cy.caustics_reflective=cy.caustics_refractive=False
    r.use_motion_blur=E('MB','1')=='1';r.motion_blur_shutter=.5;r.resolution_x=int(Wd_);r.resolution_y=int(Hd_);r.threads_mode='FIXED';r.threads=int(E("THR","4"));r.use_persistent_data=E("PD","1")=="1";s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';r.image_settings.file_format='PNG';r.image_settings.color_depth='16' if E("P16") else '8';r.image_settings.compression=30
    F=[]
    for a in fr.split(","):
        if "-" in a:x,y=a.split("-");y,_,q=y.partition("/");F+=list(range(int(x),int(y)+1,int(q or 1)))
        else:F.append(int(a))
    if E("CAMX"):v=[float(a) for a in E("CAMX").split(",")];cam=lambda t:(Vector(v[:3]),Vector(v[3:6]),45.,0.)
    for ENV in [None]+(E("VARS").split("|") if E("VARS") else []):
      pass
    for f in F:
        fn=f"{out}/{f:04d}.png"
        if os.path.exists(fn) and not E("TEST"):continue
        t0=T_.time();s.frame_set(f);key(f);s.frame_set(f);r.filepath=fn+".tmp.png";bpy.ops.render.render(write_still=True);os.rename(fn+".tmp.png",fn);print("FRAME",f,round(T_.time()-t0,1),flush=True)
