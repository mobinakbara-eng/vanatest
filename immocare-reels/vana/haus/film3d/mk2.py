"""mk2.py : haus_v1.py + evening, street lamps, rising camera and the roof sign -> haus_v2.py (identical picture up to frame 227)"""
D="/tmp/claude-0/s/744028979632/scratchpad/haus/src/";s=open(D+"haus_v1.py").read()
def rep(a,b,n=1):
    global s;assert s.count(a)>=1,a;s=s.replace(a,b,n)
# evening: the sky turns blue above and keeps a warm rim
rep('t.links.new(w.mix(GO.outputs[0],gc,sk),bgn.inputs[0]);','''NI=w.n("ShaderNodeValue");dz=w.n("ShaderNodeSeparateXYZ",{0:w.n("ShaderNodeTexCoord").outputs[0]}).outputs[2];nt=w.mix(w.rng(dz,.02,.42),(1.25,.66,.52,1),(.26,.40,.86,1));day=w.mix(GO.outputs[0],gc,sk);t.links.new(w.mix(NI.outputs[0],day,w.mix(1.,w.mix(.45,day,w.n("ShaderNodeCombineColor",{0:bw,1:bw,2:bw}).outputs[0]),nt,'MULTIPLY')),bgn.inputs[0]);''')
rep('SKS.outputs[0].default_value*=1-.42*u;','SKS.outputs[0].default_value*=1-.42*u;n=night(t);NI.outputs[0].default_value=n;SKS.outputs[0].default_value*=1-.45*n;lamps(t);signs(t);')
rep('dusk=lambda t:','night=lambda t:sm((t-9.47)/3.0)\ndusk=lambda t:')
# camera: rises with the evening to make room above the roof
rep('cd=bpy.data.cameras.new("cam")','''cam1=cam
def cam(t):
    p,tg,l,ro=cam1(t);e=sm((t-9.47)/3.1)
    if e>0:p=p+Vector((.035*e,-.27*e,.135*e));tg=tg+Vector((.004*e,0,.150*e))
    return p,tg,l,ro
cd=bpy.data.cameras.new("cam")''')
rep("# ================= roller, handle, hand",'''# ================= street lamps come on
BU=[m for m in bpy.data.materials if m.name.startswith("street_lamp_01_bulb") or m.name.startswith("street_lamp_01_glass")];LQ=[]
for m in BU:
    p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(1.,.62,.26,1);LQ.append((p.inputs['Emission Strength'],6. if "bulb" in m.name else 1.6))
for x in(-.262,.262):
    l=bpy.data.lights.new("lan",'POINT');l.color=(1.,.60,.27);l.shadow_soft_size=.006;l.energy=0;o=bpy.data.objects.new("lan",l);col.objects.link(o);o.location=(x,-.108,.096);LQ.append((l,.10))
for x in(-.2083,-.0417,.0417,.2083,-.125,.125):                                                  # facade lights at the foot of the wall
    l=bpy.data.lights.new("wash",'SPOT');l.color=(1.,.70,.40);l.spot_size=math.radians(74);l.spot_blend=1.;l.shadow_soft_size=.012;l.energy=0;o=bpy.data.objects.new("wash",l);col.objects.link(o);o.location=(x,-.085,.012);o.rotation_euler=Vector((0,.085,.30)).to_track_quat('-Z','Y').to_euler();LQ.append((l,float(E("WASH",".26"))))
NL=len(LQ)-6
def lamps(t):
    for i,(a,v) in enumerate(LQ):
        q=t-(10.15+.32*(i%2) if i<NL else 10.7);k=0. if q<0 else (.5 if q<.05 else .12 if q<.11 else sm((q-.11)/.5)*.88+.12)
        if hasattr(a,"energy"):a.energy=v*k;a.id_data.update_tag() if hasattr(a,"id_data") else None
        else:a.default_value=v*k
# ================= sign on the roof: "Wir schon." rises letter by letter, later the VANA logo takes its place
import json;SG=json.load(open(D+"sign.json"));YS=.050;TA,TA_ON,TA_OFF,TB,TB_ON=10.55,11.50,13.45,13.62,14.22;TW=(14.62,14.98,15.34)
Sid=plain("signside",(.055,.060,.070),.45,.3);SM={}
def face(nm,c=(1.,.76,.45)):
    M,t,p,w=mat(nm);p.inputs[0].default_value=(.72,.69,.62,1);p.inputs["Roughness"].default_value=.35;p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=0;SM[nm]=p.inputs['Emission Strength'];return M
SO=[]
def glyph(g_,M,grp,i,dep=.0055):
    for q_,(m_,y0,y1,off) in enumerate(((Sid,.0,dep,.0),(M,-.0007,.0,-.0006))):
        c=bpy.data.curves.new("gl",'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=(y1-y0)/2;c.offset=off if grp!="B" else off*.35
        for r in g_["r"]:
            sp=c.splines.new('POLY');sp.points.add(len(r)-1);sp.points.foreach_set("co",[v for a,b in r for v in(a,b,0,1)]);sp.use_cyclic_u=True
        c.materials.append(m_);o=bpy.data.objects.new("gl",c);col.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.location=(0,YS+(y0+y1)/2,0);o["y"]=o.location.y;SO.append((o,grp,i))
def bar(x0,x1,z0,z1,grp,i,y=.0062):b=B();b.box(x0,x1,YS+y,YS+y+.0016,z0,z1);o=b.obj("sbar",Sid);SO.append((o,grp,i))
for i,g_ in enumerate(SG["A"]):
    glyph(g_,face(f"A{i}"),"A",i);w_=g_["x1"]-g_["x0"];[bar(x-.0009,x+.0009,.64,min(g_["z1"],.775)-.006,"A",i) for x in((g_["x0"]+w_*.28,g_["x0"]+w_*.72) if w_>.02 else ((g_["x0"]+g_["x1"])/2,))]
for k in("L","R","K1","K2","K3"):
    M=face(k)
    for g_ in SG[k]:glyph(g_,M,"B",0,.004)
for x in(-.200,-.120,-.040,.040,.120,.200):bar(x-.0011,x+.0011,.52,.905 if abs(x)>.15 else .965 if abs(x)<.05 else .940,"B",0)
for z in(.742,.798,.856,.898):bar(-.206,.206,z-.0009,z+.0009,"B",0,.0078)
def pop(q):q=min(1,max(0,q));return 1-(1-q)**3*(1-2.1*q)                                         # rises past its place and settles
def signs(t):
    fl=lambda q:0. if q<0 else .75 if q<.045 else .05 if q<.12 else .9 if q<.165 else .25 if q<.21 else 1.                # tubes strike twice
    for i in range(len(SG["A"])):SM[f"A{i}"].default_value=ES*(fl(t-TA_ON-(.0,.05,.02,.07,.03,.09,.01,.06,.04)[i%9]) if t<TA_OFF else max(0,1-(t-TA_OFF)/.07))
    for k,a in(("R",TB_ON),("L",TB_ON+.10),("K1",TW[0]),("K2",TW[1]),("K3",TW[2])):SM[k].default_value=ES*fl(t-a)*(1. if k[0]=="K" else 1.25)
ES=float(E("ES","1.5"))
def skey(t0,f):
    for o,g_,i in SO:
        o.animation_data_clear()
        if g_=="A":h=t0<TA+.055*i or t0>TA_OFF+.10+.03*i+.36
        else:h=t0<TB
        o.hide_render=h
        if h:continue
        for k in(-.5,0,.5):
            t=t0+k/FPS
            if g_=="A":z=-.150*(1-pop((t-TA-.055*i)/.50)) if t<TA_OFF else -.150*sm((t-TA_OFF-.10-.03*i)/.36)
            else:z=-.330*(1-pop((t-TB)/.62))
            o.location.z=z;o.keyframe_insert("location",frame=f+k)
# ================= roller, handle, hand''')
rep("setfac(*front(t0));light(t0);","setfac(*front(t0));light(t0);skey(t0,f);gone(t0);")
rep("QA=[None]\n",'''QA=[None]
def gone(t0):
    if t0>9.75:
        for o in[nap,hd]+list(SP.children)+list(RT.children)+arm:o.hide_render=True
''')
rep("*(1-gold(t0+.6));","*(1-gold(t0+.6))+float(E('NX','.45'))*night(t0);")
open(D+"haus_v2.py","w").write(s)
