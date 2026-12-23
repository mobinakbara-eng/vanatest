"""python scene.py OUT W H SPP frames(a,b|a-b/step) : wall, marks, roller, hand. 24 fps, 11 s"""
import bpy,sys,os,math,time as T_,numpy as np
from mathutils import Vector,Matrix,Quaternion
D="/tmp/claude-0/s/744028979632/scratchpad/wand/";CG="/tmp/claude-0/s/744028979632/scratchpad/cg";FPS=24;E=os.environ.get
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;col=s.collection
# ---------- time: roller contact height. he slows down with every mark, stops above the last one
KT=np.array([0,.5,1.0,1.5,2.05,2.5,2.95,3.65,4.1,4.9,5.35,6.15,6.65,7.5,8.0,8.8,9.2,9.6,12.2])
KZ=np.array([2.020,1.975,1.900,1.812,1.700,1.642,1.588,1.500,1.446,1.348,1.293,1.203,1.160,1.078,1.030,.952,.922,.849,.849])
from scipy.interpolate import PchipInterpolator
ZF=PchipInterpolator(KT,KZ)
def zc(t):
    z=float(ZF(min(max(t,-.0),12.2)))+max(0,-t)*.08
    if t>9.5:q=min(1,(t-9.5)/.5);z+=.0042*q*math.sin((t-9.5)*3.1)*math.exp(-(t-9.5)*.7)+.0009*q*(math.sin(t*41)+.6*math.sin(t*57+1))     # rocks back, hand trembles
    return z
R=.0290;GAP=.0035
xc=lambda t:.0016*math.sin(t*1.7)+.0008*math.sin(t*4.1+1)
# ---------- node helper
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
        x=s.n("ShaderNodeTexImage",{0:v},image=i);x.extension=ext;x.interpolation='Linear';return x.outputs[0]
def mat(nm):
    M=bpy.data.materials.new(nm);M.use_nodes=True;t=M.node_tree;return M,t,next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),G(t)
def obj(nm,V,F,M,smooth=True):
    me=bpy.data.meshes.new(nm);me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]) if not isinstance(V,np.ndarray) or len(V)<200000 else None
    o=bpy.data.objects.new(nm,me);col.objects.link(o);me.materials.append(M)
    for p in me.polygons:p.use_smooth=smooth
    return o
def link(names,f):
    with bpy.data.libraries.load(f) as(a,c):c.objects=[n for n in a.objects if n in names]
    for o in c.objects:col.objects.link(o)
    return list(c.objects)
# ---------- wall
H=np.load(D+"tex/H.npy");hh,ww=H.shape;st=int(E("GRID","3"));import cv2
Hs=cv2.GaussianBlur(H,(0,0),st*.45)[::st,::st];ny,nx=Hs.shape;X=np.linspace(-.5,.5,nx);Z=np.linspace(2.05,.35,ny);AMP=.00075
co=np.stack([np.broadcast_to(X[None],(ny,nx)),-(Hs-.25)*AMP,np.broadcast_to(Z[:,None],(ny,nx))],2).reshape(-1,3).astype(np.float32);i=np.arange(ny*nx).reshape(ny,nx);q=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],2).reshape(-1,4)
me=bpy.data.meshes.new("wall");me.vertices.add(len(co));me.vertices.foreach_set("co",co.ravel());me.loops.add(q.size);me.loops.foreach_set("vertex_index",q.ravel().astype(np.int32));me.polygons.add(len(q));me.polygons.foreach_set("loop_start",np.arange(0,q.size,4,dtype=np.int32));me.polygons.foreach_set("use_smooth",np.ones(len(q),bool));me.update();wall=bpy.data.objects.new("wall",me);col.objects.link(wall)
M,t,p,w=mat("wall");pos=w.n("ShaderNodeNewGeometry").outputs[0];sx=w.n("ShaderNodeSeparateXYZ",{0:pos});px,pz=sx.outputs[0],sx.outputs[2]
uv=w.n("ShaderNodeCombineXYZ",{0:w.m('ADD',px,.5),1:w.m('DIVIDE',w.m('SUBTRACT',pz,.35),1.7)}).outputs[0];uo=w.n("ShaderNodeCombineXYZ",{0:w.m('DIVIDE',w.m('ADD',px,.16),.32),1:w.m('DIVIDE',w.m('SUBTRACT',pz,.35),1.7)}).outputs[0]
hi=w.img(D+"tex/H.png",uv);prev=w.img(D+"tex/PREV.png",uv);stp=w.img(D+"tex/STIP.png",uv);cov=w.img(D+"tex/COV.png",uv);old=w.img(D+"tex/OLD.png",uo,False)
FR=w.n("ShaderNodeValue");XC=w.n("ShaderNodeValue");nz=w.n("ShaderNodeTexNoise",{0:pos,2:260.,3:3.}).outputs[0]
ab=w.m('ABSOLUTE',w.m('SUBTRACT',px,XC.outputs[0]));trk=w.rng(w.m('ADD',ab,w.m('MULTIPLY',w.m('SUBTRACT',nz,.5),.006)),.1262,.1240);fresh=w.m('MULTIPLY',trk,w.rng(w.m('SUBTRACT',w.m('ADD',pz,w.m('MULTIPLY',w.m('SUBTRACT',nz,.5),.008)),FR.outputs[0]),-.002,.003))
wn=w.n("ShaderNodeTexNoise",{0:pos,2:7.,3:5.}).outputs[0];white=w.mix(w.rng(wn,.35,.7),(.735,.722,.690,1),(.70,.688,.655,1));wetw=w.mix(w.m('MULTIPLY',stp,.45),(.86,.86,.855,1),(.77,.77,.765,1))
c=w.mix(prev,old,white);c=w.mix(w.m('MULTIPLY',fresh,w.rng(cov,.70,1.,.80,.97)),c,wetw);t.links.new(c,p.inputs[0])
age=w.rng(w.m('SUBTRACT',pz,FR.outputs[0]),.02,.55)                                             # wet near the roller, already matter above
ro=w.m('ADD',.62,w.m('MULTIPLY',fresh,w.m('SUBTRACT',w.m('MULTIPLY',age,.22),.46)));t.links.new(ro,p.inputs["Roughness"])
b1=w.n("ShaderNodeBump",{0:.55,1:.0007,'Height':hi}).outputs[0];hs=w.m('MULTIPLY',stp,w.m('ADD',.16,w.m('MULTIPLY',fresh,w.rng(age,0.,1.,1.,.55))));hs=w.m('ADD',hs,w.m('MULTIPLY',fresh,.5));t.links.new(w.n("ShaderNodeBump",{0:.8,1:.00055,'Height':hs,'Normal':b1}).outputs[0],p.inputs["Normal"]);p.inputs["Specular IOR Level"].default_value=.45
me.materials.append(M)
Mw,_,pw,_w=mat("far");pw.inputs[0].default_value=(.715,.703,.67,1);pw.inputs["Roughness"].default_value=.7
obj("far",[(-4,.004,-.2),(4,.004,-.2),(4,.004,3),(-4,.004,3)],[(0,1,2,3)],Mw)
# ---------- door casing on the left, taped
Mc,t,pc_,w=mat("casing");nn=w.n("ShaderNodeTexNoise",{0:w.n("ShaderNodeMapping",{0:w.n("ShaderNodeTexCoord").outputs[3],3:(30,30,2.)}).outputs[0],3:6.}).outputs[0];t.links.new(w.mix(w.rng(nn,.35,.75),(.74,.70,.60,1),(.66,.61,.50,1)),pc_.inputs[0]);pc_.inputs["Roughness"].default_value=.28;pc_.inputs["Coat Weight"].default_value=.4;t.links.new(w.n("ShaderNodeBump",{0:.3,1:.0006,'Height':nn}).outputs[0],pc_.inputs["Normal"])
prof=[(-.252,0),(-.252,.010),(-.256,.014),(-.268,.015),(-.272,.019),(-.276,.024),(-.300,.025),(-.306,.021),(-.314,.021),(-.320,.026),(-.352,.027),(-.358,.020),(-.360,-.10)]
V=[(x,-y,z) for z in(-.1,2.6) for x,y in prof];n=len(prof);obj("casing",V,[(i,i+1,n+i+1,n+i) for i in range(n-1)],Mc,False)
Mt,t,pt_,w=mat("tape");nn=w.n("ShaderNodeTexNoise",{0:w.n("ShaderNodeMapping",{0:w.n("ShaderNodeTexCoord").outputs[3],3:(90,90,260.)}).outputs[0],3:3.}).outputs[0];spl=w.n("ShaderNodeTexNoise",{0:w.n("ShaderNodeTexCoord").outputs[3],2:60.,3:5.,4:.7}).outputs[0];t.links.new(w.mix(w.rng(spl,.56,.60),(.78,.60,.30,1),(.80,.79,.77,1)),pt_.inputs[0]);pt_.inputs["Roughness"].default_value=.6;t.links.new(w.n("ShaderNodeBump",{0:.7,1:.0005,'Height':nn}).outputs[0],pt_.inputs["Normal"])
g=np.random.default_rng(2);zs=np.linspace(-.1,2.6,400);V=[];F=[]
for k,z in enumerate(zs):
    e=.0012*math.sin(z*9)+.0006*g.normal();V+=[(-.2495+e,-.0006,z),(-.2512,-.0009,z),(-.2524,-.0103,z),(-.2563,-.0145,z),(-.2690+e,-.0154,z)]
    if k:F+=[(5*k-5+j,5*k-4+j,5*k+1+j,5*k+j) for j in range(4)]
obj("tape",V,F,Mt)
# ---------- roller (origin = axis centre, x = axis)
RT=bpy.data.objects.new("roller",None);col.objects.link(RT)
Mp,t,pp,w=mat("nap");pp.inputs[0].default_value=(.93,.93,.92,1);pp.inputs["Roughness"].default_value=.24;pp.inputs["Subsurface Weight"].default_value=0.;pp.inputs["Emission Color"].default_value=(.93,.95,1,1);pp.inputs["Emission Strength"].default_value=float(E("NEM",".02"));pp.inputs["Specular IOR Level"].default_value=.5
Mb,t,pb,w=mat("body");pb.inputs[0].default_value=(.88,.88,.87,1);pb.inputs["Roughness"].default_value=.5
Ms,t,pst,w=mat("steel");pst.inputs[0].default_value=(.62,.61,.59,1);pst.inputs["Metallic"].default_value=1;pst.inputs["Roughness"].default_value=.28;dn=w.n("ShaderNodeTexNoise",{0:w.n("ShaderNodeTexCoord").outputs[3],2:120.,3:4.}).outputs[0];wh_=w.rng(dn,.55,.60);t.links.new(w.mix(wh_,(.62,.61,.59,1),(.78,.78,.76,1)),pst.inputs[0]);t.links.new(w.m('SUBTRACT',1.,wh_),pst.inputs["Metallic"]);t.links.new(w.rng(wh_,0,1,.28,.6),pst.inputs["Roughness"])
Mh,t,ph,w=mat("handle");dn=w.n("ShaderNodeTexNoise",{0:w.n("ShaderNodeTexCoord").outputs[3],2:70.,3:5.,4:.65}).outputs[0];wh_=w.rng(dn,.60,.625);t.links.new(w.mix(wh_,(.012,.115,.092,1),(.78,.78,.76,1)),ph.inputs[0]);ph.inputs["Roughness"].default_value=.38;ph.inputs["Coat Weight"].default_value=.25;t.links.new(w.n("ShaderNodeBump",{0:.5,1:.0006,'Height':wh_}).outputs[0],ph.inputs["Normal"])
L2=.125
def tube(prof,seg,M,nm,par,ax='x'):
    V=[];F=[]
    for u,r in prof:
        for j in range(seg):a=2*math.pi*j/seg;V.append((u,r*math.cos(a),r*math.sin(a)) if ax=='x' else (r*math.cos(a),r*math.sin(a),u))
    for k in range(len(prof)-1):
        for j in range(seg):F.append((k*seg+j,k*seg+(j+1)%seg,(k+1)*seg+(j+1)%seg,(k+1)*seg+j))
    o=obj(nm,V,F,M);o.parent=par;return o
SP=bpy.data.objects.new("spin",None);col.objects.link(SP)
core=tube([(-L2+.001,.0),(-L2+.001,.0205),(-L2+.004,.0225),(L2-.004,.0225),(L2-.001,.0205),(L2-.001,0)],64,Mb,"core",SP);tube([(L2-.001,.0),(L2+.004,.0),(L2+.004,.013),(L2+.001,.0155),(L2-.002,.0155)],48,Mh,"cap",SP);tube([(-L2+.002,.0155),(-L2-.001,.0155),(-L2-.004,.013),(-L2-.004,0)],48,Mh,"cap2",SP)
# wet pile: tufts stuck together by paint
N=int(E("NAP","90000"));K=5;gr=np.random.default_rng(5);X0=gr.uniform(-L2+.0005,L2-.0005,N);A0=gr.uniform(0,2*np.pi,N);nc=N//26;cx=gr.uniform(-L2,L2,nc);ca=gr.uniform(0,2*np.pi,nc)
from scipy.spatial import cKDTree
k=cKDTree(np.stack([cx,.026*np.cos(ca),.026*np.sin(ca)],1)).query(np.stack([X0,.026*np.cos(A0),.026*np.sin(A0)],1))[1];da=(ca[k]-A0+np.pi)%(2*np.pi)-np.pi;U=np.linspace(0,1,K)[None];cl=gr.uniform(.45,.95,(N,1))*U**1.2;LN=(.0068*gr.uniform(.75,1.12,nc)[k]*gr.uniform(.85,1.05,N))[:,None]
RX=X0[:,None]+(cx[k]-X0)[:,None]*cl+.0007*gr.normal(size=(N,1))*U;RA=A0[:,None]+da[:,None]*cl+(.12*gr.normal(size=(N,1))-.16)*U;RR=.0222+LN*U;endf=np.clip((np.abs(RX)-(L2-.004))/.004,0,1);RR=RR-.0022*endf**2
hc=bpy.data.hair_curves.new("nap");hc.add_curves([K]*N);nap=bpy.data.objects.new("nap",hc);col.objects.link(nap);hc.materials.append(Mp);a=hc.attributes.get("radius") or hc.attributes.new("radius",'FLOAT','POINT');a.data.foreach_set("value",(np.full((N,1),.00029)*(1-.35*U)).ravel().astype(np.float32))
def naps(t,z,x):
    an=-(z-1.7)/.0265;aa=RA+an;yy=RR*np.cos(aa);zz=RR*np.sin(aa);ym=(R-GAP)-.0002;ov=np.clip(yy-ym,0,None);yy=yy-ov;zz=zz+np.sign(zz)*ov*.45                 # flattened where it touches the wall (+y)
    P=np.stack([RX+x,yy-(R-GAP),zz+z],2).astype(np.float32);hc.attributes["position"].data.foreach_set("vector",P.ravel());hc.update_tag();SP.location=(x,-(R-GAP),z);SP.rotation_euler=(an,0,0)
# wire and handle
def curve(pts,r,M,par):
    c=bpy.data.curves.new("wire","CURVE");c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.resolution_u=16;sp=c.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
    for b,q in zip(sp.bezier_points,pts):b.co=q;b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new("wire",c);col.objects.link(o);c.materials.append(M);o.parent=par;return o
AXD=Vector((-.10,-.70,.72)).normalized();HB=Vector((.012,-.088,.082))                              # handle starts here, runs away from the wall and up
curve([(L2,0,0),(L2+.014,0,0),(L2+.0205,-.006,.006),(L2+.020,-.030,.029),(L2+.012,-.041,.040),(L2-.02,-.046,.045),(.045,-.050,.049),(.020,-.058,.056),HB+AXD*.02],.0033,Ms,RT)
hz=[(.0,.0065),(.002,.0085),(.012,.0105),(.020,.0140),(.030,.0150),(.050,.0142),(.075,.0150),(.100,.0146),(.118,.0156),(.126,.0135),(.129,.007),(.1295,0)];hd=tube(hz,48,Mh,"grip",RT,'z');hd.matrix_local=Matrix.Translation(HB)@AXD.to_track_quat('Z','X').to_matrix().to_4x4()
# ---------- hand: rotate about the handle so that the forearm leaves to the right
arm=link(["ARM","SLEEVE"],D+E("HAND","w2")+".blend");Zax=-AXD;want=Vector([float(v) for v in E("ARMDIR",".80,-.35,.45").split(",")]);best=None
for a in np.arange(0,360,3):
    Rm=(Matrix.Rotation(math.radians(a),3,Zax)@Zax.to_track_quat('Z','X').to_matrix());d=(Rm@Vector((-.317,.063,-.055)).normalized()).dot(want)
    if best is None or d>best[0]:best=(d,Rm)
HM=Matrix.Translation(HB+AXD*.072)@best[1].to_4x4();print("arm fit",best[0],"camdir",tuple(round(v,3) for v in best[1].transposed()@Vector((0,-1,.12))))
AR=bpy.data.objects.new("armroot",None);col.objects.link(AR)
for o in arm:o.parent=AR;o.matrix_parent_inverse=Matrix();o.matrix_basis=Matrix()
def tweak():
    for M in bpy.data.materials:
        if M.name.startswith("skin"):
            t=M.node_tree;w=G(t);p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');l=p.inputs[0].links[0].from_socket;ob=w.n("ShaderNodeTexCoord").outputs[3]
            v=w.n("ShaderNodeTexNoise",{0:ob,2:34.,3:4.,4:.6,8:1.2}).outputs[0];l=w.mix(w.m('MULTIPLY',w.rng(v,.50,.72),.35),l,(.36,.13,.09,1));sp=w.n("ShaderNodeTexNoise",{0:ob,2:85.,3:2.}).outputs[0];l=w.mix(w.m('MULTIPLY',w.rng(sp,.66,.72),.45),l,(.27,.13,.07,1))     # age spots
            l=w.n("ShaderNodeHueSaturation",{0:.5,1:.92,2:.80,4:l}).outputs[0]
            d1=w.n("ShaderNodeTexNoise",{0:ob,2:95.,3:4.,4:.6,8:.7}).outputs[0];d2=w.n("ShaderNodeTexNoise",{0:ob,2:18.,3:2.}).outputs[0];wp=w.m('MULTIPLY',w.rng(d1,.60,.625),w.rng(d2,.44,.56));l=w.mix(wp,l,(.76,.76,.74,1));t.links.new(l,p.inputs[0])
            fine=w.n("ShaderNodeTexVoronoi",{0:ob,2:760.},feature='DISTANCE_TO_EDGE').outputs[0];wr=w.n("ShaderNodeTexNoise",{0:ob,2:130.,3:5.,4:.62,8:1.3}).outputs[0];ht=w.m('ADD',w.m('MULTIPLY',w.rng(fine,0,.25),.35),w.m('MULTIPLY',wr,1.5));ht=w.m('ADD',ht,w.m('MULTIPLY',wp,1.2))
            on=p.inputs["Normal"].links[0].from_socket;t.links.new(w.n("ShaderNodeBump",{0:.75,1:.0011,'Height':ht,'Normal':on}).outputs[0],p.inputs["Normal"]);t.links.new(w.rng(wp,0,1,.46,.55),p.inputs["Roughness"]);p.inputs["Coat Weight"].default_value=.06
        if M.name.startswith("cloth_jacket"):
            t=M.node_tree;w=G(t);p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');l=p.inputs[0].links[0].from_node
            if l.type=='MIX':
                q=[k for k in t.links if k.to_node==l and k.to_socket==l.inputs[6]]
                if q:c=q[0].from_socket
                else:c=l.outputs[2]
            else:c=l.outputs[0]
            ob=w.n("ShaderNodeTexCoord").outputs[3];d1=w.n("ShaderNodeTexNoise",{0:ob,2:80.,3:4.,4:.6}).outputs[0];wp=w.rng(d1,.63,.645);t.links.new(w.mix(wp,w.mix(1.,c,(.72,.70,.74,1),'MULTIPLY'),(.76,.76,.74,1)),p.inputs[0])
tweak()
# ---------- one drop of paint
Md,t,pd_,w=mat("drop");pd_.inputs[0].default_value=(.80,.80,.79,1);pd_.inputs["Roughness"].default_value=.10;pd_.inputs["Coat Weight"].default_value=.6
nr,ns=70,14;Fd=[(a*ns+b,a*ns+b+1,(a+1)*ns+b+1,(a+1)*ns+b) for a in range(nr-1) for b in range(ns-1)];drop=obj("drop",[(0,0,0)]*(nr*ns),Fd,Md);DX=-.0415
def droplet(t,z):
    u=max(0,t-9.9);top=z-.012;fall=.0145*(1-math.exp(-u*2.4))+.034*min(1,max(0,(u-.55)/1.45))**1.35;V=np.zeros((nr,ns,3));bot=top-.004-fall;ln=top-bot;grow=min(1,u/.5)
    for a in range(nr):
        k=a/(nr-1);zz=bot+ln*(k**1.7);dd=zz-bot;hd_=math.sqrt(max(0,1-((dd-.0036)/.0036)**2)) if dd<.0036 else math.exp(-((dd-.0036)/.0075)**2)*.62+.38+.35*max(0,(k-.90)/.10);wd=.0031*hd_*grow;th=.0021*hd_*grow*(1 if dd<.012 else max(.35,1-(dd-.012)*28))
        wob=.0006*math.sin(zz*330)+.0004*math.sin(zz*120)
        for b in range(ns):an=math.pi*b/(ns-1);V[a,b]=(DX+wob+wd*math.cos(an),-.0002-th*math.sin(an)*1.0,zz)
    drop.data.vertices.foreach_set("co",V.astype(np.float32).ravel());drop.data.update();drop.hide_render=u<=0
# ---------- light: low afternoon sun through a window on the left, sky, white room
wd=bpy.data.worlds.new("w");s.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes["Background"];bg.inputs[0].default_value=(.55,.62,.74,1);bg.inputs[1].default_value=float(E("AMB",".26"))
sd=Vector((.80,.46,-.385)).normalized();sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun","SUN"));col.objects.link(sun);sun.data.energy=float(E("SUN","6.5"));sun.data.angle=.011;sun.data.color=(1,.80,.56);sun.rotation_euler=sd.to_track_quat('-Z','Y').to_euler()
Mk,t,pk,w=mat("black");pk.inputs[0].default_value=(.02,.02,.02,1)
def gobo():                                                                                      # window: bright panes hit the wall between z .52 and 1.20
    back=1.9;c0=Vector((.03,0,.88))-sd*back;ux=Vector((-sd.y,sd.x,0)).normalized();uz=sd.cross(ux).normalized();uz=uz if uz.z>0 else -uz
    def box(u0,u1,v0,v1):return [c0+ux*a+uz*b for a,b in((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
    Wd,H0,H1=.36,-.42,1.16;B_=[(-3,3,H1,4),(-3,3,-3,H0),(-3,-Wd,H0,H1),(Wd,3,H0,H1),(.165,.195,H0,H1)];R_=B_+[(-Wd,Wd,v,v+.028) for v in(-.02,.40,.80)];V=[];F=[]
    for r in R_:F.append(tuple(range(len(V),len(V)+4)));V+=box(*r)
    o=obj("gobo",V,F,Mk,False);o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False;return o
gobo()
def area(nm,loc,to,sx_,sy_,e,c):
    l=bpy.data.lights.new(nm,"AREA");l.shape='RECTANGLE';l.size=sx_;l.size_y=sy_;l.energy=e;l.color=c;o=bpy.data.objects.new(nm,l);col.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
area("win",(-1.7,-.42,1.5),(0,0,1.15),.9,1.3,float(E("WIN","22")),(.80,.90,1.0));area("room",(1.5,-2.4,1.9),(0,0,1.1),2.4,1.8,float(E("ROOM","7")),(1,.93,.84))
# ---------- camera: one take
def nz_(t,sd,f):return .6*math.sin(t*f*2.1+sd)+.4*math.sin(t*f*3.7+2.1*sd)
sm=lambda x:(lambda k:k*k*k*(k*(6*k-15)+10))(min(1,max(0,x)))
ZL=PchipInterpolator([-.5,0,1,2,3,4,5,6,7,8,9,10,11,12.2],[1.800,1.798,1.760,1.655,1.545,1.440,1.330,1.220,1.120,1.030,.935,.862,.818,.802])
def cam(t):
    a=sm((t-.9)/2.6);b=sm((t-8.3)/3.1);d=.62+.25*a-.33*b;x=-.055*a*(1-b)-.02*b;z=float(ZL(t));h=.0016
    p=Vector((x+h*nz_(t,1,1.3)-.03,-d,z-.045*a+h*nz_(t,2,1.1)));tg=Vector((-.002+.0011*nz_(t,3,1.7),0,z+.0011*nz_(t,4,1.5)));return p,tg,45.,.5*nz_(t,5,.9),(Vector((0,0,zc(t)-.05))-p).length,4.0
cd=bpy.data.cameras.new("cam");C=bpy.data.objects.new("cam",cd);col.objects.link(C);s.camera=C;cd.clip_start=.02;cd.dof.use_dof=True;C.rotation_mode='QUATERNION'
QA=[None]
def key(f):
    t0=f/FPS;P=[];[o.animation_data_clear() for o in(C,RT,AR,SP)]
    for k in(-.5,0,.5):
        t=t0+k/FPS;p,tg,l,ro,fd,fs=cam(t);q=(tg-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(ro));q=q if not P or q.dot(P[0])>0 else -q;P.append(q);fr=f+k
        C.location=p;C.rotation_quaternion=q;C.keyframe_insert("location",frame=fr);C.keyframe_insert("rotation_quaternion",frame=fr)
        z=zc(t);RT.location=(xc(t),-(R-GAP),z);RT.keyframe_insert("location",frame=fr)
        tr=min(1,max(0,(t-9.7)/.8));sw=math.radians(1.6*math.sin(t*1.9)+.9*math.sin(t*3.3+.5)+.55*tr*(math.sin(t*39)+.5*math.sin(t*53)));AR.matrix_world=Matrix.Translation(RT.location)@Matrix.Translation(HB)@Matrix.Rotation(sw,4,AXD)@Matrix.Translation(-HB)@HM;AR.rotation_mode='QUATERNION';qa=AR.rotation_quaternion.copy();qa=qa if QA[0] is None or qa.dot(QA[0])>0 else -qa;QA[0]=qa;AR.rotation_quaternion=qa;AR.keyframe_insert("location",frame=fr);AR.keyframe_insert("rotation_quaternion",frame=fr)
    cd.lens=45.;cd.sensor_width=36;cd.dof.focus_distance=fd;cd.dof.aperture_fstop=fs;t=t0;z=zc(t);naps(t,z,xc(t));an=SP.rotation_euler.x
    for k in(-.5,.5):SP.location=(xc(t+k/FPS),-(R-GAP),zc(t+k/FPS));SP.rotation_euler=(-(zc(t+k/FPS)-1.7)/.0265,0,0);SP.keyframe_insert("location",frame=f+k);SP.keyframe_insert("rotation_euler",frame=f+k)
    FR.outputs[0].default_value=z;XC.outputs[0].default_value=xc(t);droplet(t,z)
if E("X"):
    for k in E("X").split(","):
        if k=="arm":[setattr(o,"hide_render",True) for o in arm]
        if k=="nap":nap.hide_render=True
        if k=="wall":wall.data.materials.clear();wall.data.materials.append(Mw)
        if k=="blur":s.render.use_motion_blur=False
        if k=="dof":cd.dof.use_dof=False
out,Wd_,Hd_,SPP,fr=sys.argv[1:6];os.makedirs(out,exist_ok=True);r=s.render;r.engine='CYCLES';cy=s.cycles;cy.samples=int(SPP);cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=float(E('AT','.04'));cy.max_bounces=3;cy.diffuse_bounces=int(E('DB','2'));cy.glossy_bounces=1;cy.transmission_bounces=1;cy.caustics_reflective=cy.caustics_refractive=False
r.use_motion_blur=E('X','')!='blur';r.motion_blur_shutter=.5;r.resolution_x=int(Wd_);r.resolution_y=int(Hd_);r.threads_mode='FIXED';r.threads=int(E("THR","4"));r.use_persistent_data=True;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=float(E("EXP","0"))
r.image_settings.file_format='PNG';r.image_settings.color_depth='16' if E("P16") else '8';r.image_settings.compression=30
F=[]
for a in fr.split(","):
    if "-" in a:x,y=a.split("-");y,_,q=y.partition("/");F+=list(range(int(x),int(y)+1,int(q or 1)))
    else:F.append(int(a))
for f in F:
    fn=f"{out}/{f:04d}.png"
    if os.path.exists(fn) and not E("TEST"):continue
    t0=T_.time();s.frame_set(f);key(f);s.frame_set(f);r.filepath=fn+".tmp.png";bpy.ops.render.render(write_still=True);os.rename(fn+".tmp.png",fn);print("FRAME",f,round(T_.time()-t0,1),flush=True)
