"""rm.py MODE OUT SIZE SPP frames...   MODE room | obj:<name>   frames = film frames (room) or i:angle (obj)"""
import bpy,time,sys,os,math,random
from mathutils import Vector as V
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import zeit
D="/tmp/claude-0/s/744028979632/scratchpad/west/";R=math.radians
mode,out,size,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);FR=sys.argv[5].split(",")
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;C=s.collection
def mat(n,col=(.8,.8,.8),rough=.5,metal=0,tex=None,sc=1,em=0,coat=0,tint=None,trans=0,sat=1,lift=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;b=N.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*col,1);b.inputs["Roughness"].default_value=rough;b.inputs["Metallic"].default_value=metal;b.inputs["Coat Weight"].default_value=coat;b.inputs["Transmission Weight"].default_value=trans
    if em:b.inputs["Emission Color"].default_value=(*col,1);b.inputs["Emission Strength"].default_value=em
    if tex:
        co=N.nodes.new("ShaderNodeTexCoord");mp=N.nodes.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(sc,)*3;N.links.new(co.outputs["UV"],mp.inputs[0])
        def im(k,cs):
            q=N.nodes.new("ShaderNodeTexImage");q.image=bpy.data.images.load(D+f"ph/tx/{tex}_{k}.jpg",check_existing=True);q.image.colorspace_settings.name=cs;N.links.new(mp.outputs[0],q.inputs[0]);return q
        d=im("Diff","sRGB").outputs[0]
        if tint:
            x=N.nodes.new("ShaderNodeMix");x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;N.links.new(d,x.inputs[6]);x.inputs[7].default_value=(*tint,1);d=x.outputs[2]
        if lift:
            h=N.nodes.new("ShaderNodeHueSaturation");h.inputs["Saturation"].default_value=sat;N.links.new(d,h.inputs["Color"]);x=N.nodes.new("ShaderNodeMix");x.data_type='RGBA';x.inputs[0].default_value=.5;N.links.new(h.outputs[0],x.inputs[6]);g=lift*2*.9;x.inputs[7].default_value=(g*(1 if sat<.5 else 1.35),g*(1 if sat<.5 else .85),g*(.98 if sat<.5 else .45),1);d=x.outputs[2]
        N.links.new(d,b.inputs["Base Color"]);N.links.new(im("Roug","Non-Color").outputs[0],b.inputs["Roughness"]);nm=N.nodes.new("ShaderNodeNormalMap");nm.inputs[0].default_value=.8;N.links.new(im("nor_","Non-Color").outputs[0],nm.inputs[1]);N.links.new(nm.outputs[0],b.inputs["Normal"])
    return m
root=bpy.data.objects.new("root",None);C.objects.link(root)
def fin(o,m,bev=0,par=None,smooth=False):
    if m:o.data.materials.clear();o.data.materials.append(m)
    if bev:q=o.modifiers.new("b","BEVEL");q.width=bev;q.segments=4;q.limit_method='ANGLE'
    if smooth or bev:
        for p in o.data.polygons:p.use_smooth=True
        if bev:q=o.modifiers.new("w","WEIGHTED_NORMAL")
    o.parent=par or root;return o
def box(a,b,m,bev=0,par=None):                # corner to corner, UV in metres
    x0,y0,z0=a;x1,y1,z1=b;v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)];F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new("b");me.from_pydata(v,[],F);uv=me.uv_layers.new()
    for p in me.polygons:
        n=p.normal
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(c.x,c.y) if abs(n.z)>.5 else ((c.x,c.z) if abs(n.y)>.5 else (c.y,c.z))
    o=bpy.data.objects.new("b",me);C.objects.link(o);return fin(o,m,bev,par)
def cyl(p,q,r,m,r2=None,bev=0,par=None,n=48):
    p,q=V(p),V(q);d=q-p;bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(p+q)/2,rotation=d.to_track_quat('Z','Y').to_euler());return fin(bpy.context.object,m,bev,par,True) if bev else fin(bpy.context.object,m,.0015,par)
def tube(P,r,m,par=None,cyc=False):
    cu=bpy.data.curves.new("t","CURVE");cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;sp=cu.splines.new("BEZIER");sp.bezier_points.add(len(P)-1);sp.use_cyclic_u=cyc
    for bp,p in zip(sp.bezier_points,P):bp.co=p;bp.handle_left_type=bp.handle_right_type='AUTO'
    o=bpy.data.objects.new("t",cu);C.objects.link(o);cu.materials.append(m);o.parent=par or root;return o
def lathe(P,m,par=None,n=96):
    vs=[];fs=[]
    for i in range(n):
        a=2*math.pi*i/n;vs+=[(r*math.cos(a),r*math.sin(a),z) for r,z in P]
    k=len(P)
    for i in range(n):
        for j in range(k-1):fs.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    me=bpy.data.meshes.new("l");me.from_pydata(vs,[],fs);o=bpy.data.objects.new("l",me);C.objects.link(o);me.validate();fin(o,m,0,par,True);q=o.modifiers.new("e","EDGE_SPLIT");q.split_angle=R(38);return o
def load(n,loc=(0,0,0),rot=0,h=None,par=None,fit=None):      # glTF, placed by its base centre; h = height in metres, fit = largest side
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=D+f"ph/m/{n}/{n}_1k.gltf");new=[o for o in bpy.data.objects if o not in old];e=bpy.data.objects.new(n,None);C.objects.link(e);e.parent=par or root
    bpy.context.view_layer.update();P=[o.matrix_world@V(c) for o in new if o.type=="MESH" for c in o.bound_box];lo=V([min(p[i] for p in P) for i in range(3)]);hi=V([max(p[i] for p in P) for i in range(3)]);k=h/(hi.z-lo.z) if h else (fit/max(hi-lo) if fit else 1)
    inn=bpy.data.objects.new("i",None);C.objects.link(inn);inn.parent=e;inn.location=(-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z if not fit else -(lo.z+hi.z)/2)
    for o in new:
        if o.parent is None:o.parent=inn
    e.scale=(k,)*3;e.location=loc;e.rotation_euler=(0,0,R(rot)) if not isinstance(rot,tuple) else tuple(map(R,rot));return e
gold=mat("gold",(.52,.32,.13),.28,1);white=mat("white",(.86,.85,.83),.35);black=mat("black",(.012,.012,.014),.35,0,coat=.5);steel=mat("steel",(.62,.62,.64),.25,1);anth=mat("anth",(.035,.036,.04),.5)
def light(loc,tgt,size_,e,col=(1,1,1)):
    l=bpy.data.lights.new("l","AREA");l.size=size_;l.energy=e;l.color=col;o=bpy.data.objects.new("l",l);C.objects.link(o);o.location=loc;o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c"));C.objects.link(cam);s.camera=cam
def view(loc,tgt,lens):cam.location=loc;cam.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
w=bpy.data.worlds.new("w");s.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.93,.95,1,1)
ST=[]
def room():
    w.node_tree.nodes["Background"].inputs[1].default_value=.55;L=3.6;H=2.5;t=.14;c=-L/2
    brick=mat("brick",tex="brick_wall_006",sc=.5,tint=(1.25,1.1,1.02));conc=mat("conc",tex="concrete_floor_02",sc=.35,tint=(1.0,1.03,1.12),sat=.25,lift=.24);parq=mat("parq",tex="herringbone_parquet",sc=.55,tint=(1.25,1.15,1.0),sat=.8,lift=.16);board=mat("board",(.66,.67,.65),.8);joint=mat("joint",(.84,.83,.8),.8)
    sage=mat("sage",(.36,.43,.35),.75);wh=mat("wh",(.83,.81,.77),.7);edge=mat("edge",(.80,.79,.77),.7);glass=mat("gl",(.75,.88,1),.05,em=1.1);oak=mat("oak",tex="wood_floor",sc=.8,tint=(1.25,1.1,.95));film=mat("film",(.78,.74,.66),.85);ply=mat("ply",tex="plywood",sc=.6);rug=mat("rug",(.62,.56,.48),.95);warm=mat("warm",(1,.78,.48),.4,em=9);cop=mat("cable",(.75,.28,.05),.4)
    def shell(par,wa,wb,fl,win=True):        # back wall along x (y=+), left wall along y (x=-), opening for a window in the left wall, a door in the back wall
        box((c-t,c,-.16),(L/2,L/2+t,-.02),edge,.004,par)
        if fl:box((c,c,-.02),(L/2,L/2,0),fl,0,par)
        wx0,wx1,wz0,wz1=-.75,.75,.85,2.1      # window (y range, z range)
        for a,b in(((c-t,c,-.02),(c,wx0,H)),((c-t,wx1,-.02),(c,L/2+t,H)),((c-t,wx0,-.02),(c,wx1,wz0)),((c-t,wx0,wz1),(c,wx1,H))):box(a,b,wa,0,par)
        dx0,dx1,dz=.62,1.47,2.02
        for a,b in(((c,L/2,-.02),(dx0,L/2+t,H)),((dx1,L/2,-.02),(L/2,L/2+t,H)),((dx0,L/2,dz),(dx1,L/2+t,H))):box(a,b,wb,0,par)
        box((c-t,c,H),(c,L/2+t,H+.02),edge,0,par);box((c,L/2,H),(L/2,L/2+t,H+.02),edge,0,par)
        if win:
            f=white;box((c-.10,wx0,wz0+.07),(c-.03,wx0+.07,wz1-.07),f,.004,par);box((c-.10,wx1-.07,wz0+.07),(c-.03,wx1,wz1-.07),f,.004,par);box((c-.10,-.045,wz0+.07),(c-.03,.045,wz1-.07),f,.004,par)
            for z in(wz0,wz1-.07):box((c-.10,wx0,z),(c-.029,wx1,z+.07),f,.004,par)
            box((c-.075,wx0,wz0),(c-.06,wx1,wz1),glass,0,par);box((c-.02,wx0-.05,wz0-.04),(c+.14,wx1+.05,wz0),white,.006,par)
        return dx0,dx1,dz
    def E():
        e=bpy.data.objects.new("S",None);C.objects.link(e);e.parent=root;ST.append(e);return e
    def door(p):
        box((.55,L/2-.02,0),(.63,L/2+t,2.02),white,.004,p);box((1.46,L/2-.02,0),(1.54,L/2+t,2.02),white,.004,p);box((.55,L/2-.02,2.02),(1.54,L/2+t,2.10),white,.004,p);box((.63,L/2+.02,0),(1.46,L/2+.06,2.02),oak,.004,p);cyl((.72,L/2-.05,1.02),(.84,L/2-.05,1.02),.011,black,par=p);cyl((.72,L/2+.02,1.02),(.72,L/2-.05,1.02),.011,black,par=p)
    def skirt(p):box((c,c,0),(c+.018,L/2,.09),white,.003,p);box((c,L/2-.018,0),(.55,L/2,.09),white,.003,p);box((1.54,L/2-.018,0),(L/2,L/2,.09),white,.003,p)
    def bucket(p,x,y,colr):
        e=bpy.data.objects.new("bu",None);C.objects.link(e);e.parent=p;e.location=(x,y,0);lathe([(0,0),(.13,0),(.155,.29),(.165,.29),(.165,.31),(.145,.31),(.142,.25),(0,.25)],white,e);lathe([(0,.255),(.143,.255)],colr,e);tube([(-.16,0,.29),(-.09,-.13,.22),(0,-.17,.19),(.09,-.13,.22),(.16,0,.29)],.005,steel,e)
    def plant(p,x,y):
        old=set(bpy.data.objects);e=load("pachira_aquatica_01",(0,0,0),0,par=p);q=[o for o in bpy.data.objects if o not in old and o.type=="MESH"];bpy.context.view_layer.update();print("PLANT",[(o.name,[round(v,2) for v in o.matrix_world.translation],[round(v,2) for v in o.dimensions]) for o in q]);q.sort(key=lambda o:-o.dimensions.z);k=q[0]
        for o in q[1:]:bpy.data.objects.remove(o)
        bb=[k.matrix_world@V(c) for c in k.bound_box];k.parent=None;m=k.matrix_world.copy();lo=min(b.z for b in bb);h=max(b.z for b in bb)-lo;me=k.data.copy();me.transform(m);z=[v.co for v in me.vertices if v.co.z<lo+.06*h];cx=sum(v.x for v in z)/len(z);cy=sum(v.y for v in z)/len(z);o=bpy.data.objects.new("pl",me);C.objects.link(o);o.parent=p;f=1.25/h;o.scale=(f,)*3;o.location=(x-cx*f,y-cy*f,.24-lo*f);bpy.data.objects.remove(k)
        lathe([(0,0),(.13,0),(.17,.32),(.155,.32),(.15,.27),(0,.27)],white,p).location=(x,y,0);lathe([(0,.275),(.152,.275)],anth,p).location=(x,y,0)
    # 0 Rohbau
    p=E();shell(p,brick,brick,conc,False);load("cement_bag",(-1.05,1.15,0),20,h=.20,par=p);load("cement_bag",(-1.0,1.2,.19),-35,h=.20,par=p);load("wooden_ladder",(-.15,1.35,0),90,h=1.9,par=p)
    for x in(.1,.2,.3):tube([(x-.5,L/2-.02,H),(x-.5,L/2-.03,1.9),(x-.5+.04,L/2-.05,1.55),(x-.5-.03,L/2-.16,1.25+x*.4)],.011,cop,p)
    random.seed(3)
    for i in range(26):
        x,y=random.uniform(.1,1.6),random.uniform(-1.5,.9);k=random.uniform(.03,.09);o=box((-k,-k*.6,0),(k,k*.6,k*.8),brick,.006,p);o.location=(x,y,0);o.rotation_euler=(random.uniform(-.3,.3),0,random.uniform(0,6))
    # 1 Trockenbau
    p=E();shell(p,board,board,conc)
    for y in(-1.2,1.2):box((c-.0,y-.05,0),(c+.004,y+.05,H),joint,0,p)
    for x in(-.6,.2):box((x-.05,L/2-.004,0),(x+.05,L/2,H),joint,0,p)
    box((c,L/2-.004,2.05),(.5,L/2,2.13),joint,0,p)
    for x in(-1.7,-1.15,-.67,-.53,.13,.27):
        for k in range(9):cyl((x,L/2-.006,.15+k*.28),(x,L/2,.15+k*.28),.011,steel,par=p,n=12)
    for y in(-1.7,-1.27,-1.13,1.13,1.27,1.7):
        for k in range(9):cyl((c,y,.15+k*.28),(c+.006,y,.15+k*.28),.011,steel,par=p,n=12)
    for i in range(7):box((.35,-1.25,.0+i*.03),(1.6,.35,.0125+i*.03+.012),board,.002,p)
    load("wooden_ladder",(-.75,1.25,0),90,h=1.9,par=p);load("Drill_01",(.8,-.5,.20),35,h=.24,par=p)
    # 2 Maler
    p=E();shell(p,wh,sage,conc);door(p);box((c+.02,c+.02,0),(1.75,1.75,.004),film,0,p);bucket(p,.55,.35,sage);bucket(p,.95,.1,white)
    e=bpy.data.objects.new("ro",None);C.objects.link(e);e.parent=p;roller(e,sage);e.scale=(1.5,)*3;e.location=(-.45,L/2-.13,1.55);e.rotation_euler=(R(12),0,0);load("wooden_ladder",(-1.15,1.2,0),90,h=1.9,par=p)
    # 3 Boden
    p=E();shell(p,wh,sage,conc);door(p);n=9;q=L/n
    for i in range(n):
        y1=L/2;y0=max(c,c+ (i*.27 if i>1 else 0)+(.13 if i%2 and i>1 else 0));box((c+i*q,y0,0),(c+(i+1)*q-.002,y1,.018),parq,.001,p)
    for i in range(6):
        o=box((-.55,-.075,0),(.55,.075,.018),oak,.002,p);o.location=(1.0,-1.25+.02*(i%2),.0+i*.019);o.rotation_euler=(0,0,R(4*(i%3)-3))
    # 4 Fertig
    p=E();shell(p,wh,sage,parq);door(p);skirt(p);load("sofa_02",(-.62,1.22,0),0,h=.78,par=p);box((-1.35,-1.15,.0),(1.05,.62,.016),rug,.006,p);load("modern_coffee_table_01",(-.45,-.15,.016),0,h=.36,par=p);plant(p,-1.38,-1.28);load("modern_arm_chair_01",(1.02,-.55,.016),-60,h=.78,par=p)
    for x in(-1.05,-.35):box((x-.25,L/2-.03,1.25),(x+.25,L/2,1.95),black,.003,p);box((x-.225,L/2-.034,1.275),(x+.225,L/2-.03,1.925),white,0,p);cyl((x,L/2-.038,1.66),(x,L/2-.034,1.66),.12,gold,par=p);box((x-.15,L/2-.038,1.38),(x+.15,L/2-.034,1.50),sage,0,p)
    load("ceramic_vase_01",(-.5,-.15,.376),0,h=.24,par=p);cyl((-.45,-.1,H),(-.45,-.1,1.98),.004,black,par=p);lathe([(.03,.26),(.07,.25),(.20,.05),(.21,0),(.2,0),(.06,.235),(.03,.24)],gold,p).location=(-.45,-.1,1.75);bpy.ops.mesh.primitive_uv_sphere_add(radius=.055,location=(-.45,-.1,1.79));fin(bpy.context.object,warm,0,p,True)
    bl=bpy.data.lights.new("p","POINT");bl.energy=22;bl.color=(1,.72,.42);bl.shadow_soft_size=.1;o=bpy.data.objects.new("p",bl);C.objects.link(o);o.location=(-.45,-.1,1.72);o.parent=p
    light((4.5,-3.5,6),(0,0,.8),3,520,(1,.95,.88));light((-1,-7,3),(0,0,1),4,170,(.85,.92,1));light((0,0,9),(0,0,0),5,230)
    root.location=(0,0,0);d=V((1,-1,.78)).normalized()*13;view(d+V((0,0,1.06)),(0,0,1.06),80)
def roller(e,pm):
    naps=mat("nap",(.9,.88,.84),.95)
    cyl((-.125,0,0),(.125,0,0),.035,pm,bev=.008,par=e);cyl((-.128,0,0),(-.1245,0,0),.02,black,par=e);cyl((.1245,0,0),(.128,0,0),.02,black,par=e)
    tube([(.125,0,0),(.158,0,0),(.166,0,-.012),(.166,0,-.065),(.155,0,-.082),(.02,0,-.098),(.0,0,-.115),(0,0,-.17)],.0042,steel,e);lathe([(0,-.17),(.011,-.17),(.013,-.18),(.0145,-.22),(.0125,-.26),(.016,-.30),(.0135,-.315),(0,-.318)],gold if pm!=gold else black,e)
TILT=[0]
def obj(n):
    w.node_tree.nodes["Background"].inputs[1].default_value=.5;e=root
    if n=="roller":roller(e,mat("paint",(.52,.33,.14),.45));k=.42;ctr=(0.02,0,-.14)
    elif n=="helmet":
        g=mat("h",(.83,.50,.10),.3,coat=.6);P=[(.0,.155)]+[(.128*math.sin(a),.155*math.cos(a)) for a in [R(x) for x in range(6,91,6)]]+[(.129,-.012),(.126,-.012)];o=lathe(P,g,e);o.scale=(1.0,1.22,1)
        for x in(-.045,0,.045):tube([(x,1.22*.128*math.cos(a)*math.sqrt(max(0,1-(x/.128)**2)),.153*math.sin(a)*math.sqrt(1-(x/.128)**2)) for a in [R(q) for q in range(28,153,8)]],.007,g,e)
        o=lathe([(.122,-.012),(.158,-.018),(.160,-.013),(.126,-.002)],g,e);o.scale=(1,1.25,1);box((-.022,-.157,.035),(.022,-.147,.075),white,.003,e);k=.42;ctr=(0,0,.06)
    elif n=="key":
        for z in(0,):
            bpy.ops.mesh.primitive_torus_add(major_radius=.5,minor_radius=.13,major_segments=96,minor_segments=32,location=(0,0,1.15),rotation=(R(90),0,0));fin(bpy.context.object,gold,0,e,True);cyl((0,0,.62),(0,0,-1.15),.115,gold,bev=.03,par=e);cyl((0,0,.66),(0,0,.5),.19,gold,bev=.03,par=e);cyl((0,0,.40),(0,0,.32),.16,gold,bev=.02,par=e)
            for a,b in((-1.1,-.9),(-.78,-.52)):box((0,-.06,a),(.42 if b>-.6 else .34,.06,b),gold,.03,e)
        bpy.ops.mesh.primitive_torus_add(major_radius=.33,minor_radius=.03,major_segments=96,location=(-.34,0,1.62),rotation=(R(90),0,R(0)));fin(bpy.context.object,steel,0,e,True);o=box((-.3,-.045,-.5),(.3,.045,.5),anth,.07,e);o.location=(-.88,0,1.12);o.rotation_euler=(0,R(18),0);o=box((-.18,-.055,-.05),(.18,.055,.05),gold,.01,e);o.location=(-.90,0,1.0);o.rotation_euler=(0,R(18),0);k=3.7;ctr=(-.3,0,.35)
    elif n=="suitcase":
        g=mat("su",(.20,.27,.25),.38,coat=.3);box((-.23,-.13,.05),(.23,.13,.70),g,.05,e)
        for i in range(7):x=-.168+i*.056;box((x-.010,-.139,.11),(x+.010,.139,.64),g,.009,e)
        box((-.233,-.006,.07),(.233,.006,.68),anth,.002,e)
        for x in(-.09,.09):cyl((x,.07,.68),(x,.07,1.0),.009,steel,par=e)
        o=box((-.115,.052,.985),(.115,.088,1.02),anth,.012,e)
        for x in(-.17,.17):
            for y in(-.08,.08):cyl((x-.014,y,.03),(x+.014,y,.03),.03,black,bev=.005,par=e);box((x-.02,y-.02,.035),(x+.02,y+.02,.06),anth,.004,e)
        box((.07,-.146,.47),(.155,-.139,.53),gold,.003,e);k=1.22;ctr=(0,0,.50)
    elif n=="bell":
        lathe([(0,.0),(.5,.0),(.52,.03),(.52,.07),(.47,.10),(0,.10)],anth,e);lathe([(.43,.13),(.45,.135),(.45,.15)]+[(.445*math.cos(R(a)),.16+.435*math.sin(R(a))) for a in range(0,91,5)],gold,e);cyl((0,0,.58),(0,0,.67),.03,steel,par=e);lathe([(0,.655),(.085,.655),(.09,.68),(.06,.715),(0,.725)],gold,e);k=1.35;ctr=(0,0,.34)
    elif n=="spray":
        g=mat("sp",(.24,.31,.27),.3,coat=.4);lathe([(0,0),(.20,0),(.225,.02),(.23,.06),(.23,.52),(.215,.62),(.15,.72),(.085,.77),(.08,.84),(0,.84)],g,e);lathe([(.2315,.14),(.2325,.14),(.2325,.46),(.2315,.46)],white,e);lathe([(.233,.27),(.2335,.27),(.2335,.33),(.233,.33)],gold,e)
        cyl((0,0,.80),(0,0,.90),.10,white,bev=.012,par=e);box((-.20,-.06,.90),(.15,.06,1.06),white,.035,e);cyl((-.20,0,1.0),(-.27,0,1.0),.035,gold,bev=.006,par=e);o=box((-.02,-.028,-.24),(.03,.028,0),gold,.018,e);o.location=(-.12,0,.93);o.rotation_euler=(0,R(20),0);k=1.35;ctr=(0,0,.53)
    elif n=="kelle":
        box((-.15,-.055,-.0008),(.15,.055,.0008),steel,0,e);box((-.13,-.008,.0008),(.13,.008,.010),steel,.002,e)
        for x in(-.05,.06):cyl((x,0,.008),(x,0,.05),.006,steel,par=e)
        tube([(-.085,0,.052),(-.04,0,.056),(.03,0,.056),(.09,0,.052)],.0155,gold,e);k=.40;ctr=(0,0,.02);root.rotation_mode='YZX'
        for o in root.children:pass
        TILT[0]=R(-52)
    elif n=="phone":
        box((-.37,-.04,-.78),(.37,.04,.78),anth,.0395,e);bpy.data.materials["steel"];im=bpy.data.images.load(D+"src/screen.png");m=mat("scr",(0,0,0),.2);N=m.node_tree;q=N.nodes.new("ShaderNodeTexImage");q.image=im;b=N.nodes["Principled BSDF"];N.links.new(q.outputs[0],b.inputs["Emission Color"]);b.inputs["Emission Strength"].default_value=.95;b.inputs["Specular IOR Level"].default_value=.2
        r=.085;x1,z1=.345,.755;P=[]
        for cx,cz,a0 in((x1-r,z1-r,0),(-x1+r,z1-r,90),(-x1+r,-z1+r,180),(x1-r,-z1+r,270)):P+=[(cx+r*math.cos(R(a0+i*7.5)),-.0412,cz+r*math.sin(R(a0+i*7.5))) for i in range(13)]
        me=bpy.data.meshes.new("s");me.from_pydata(P,[],[tuple(range(len(P)))]);u=me.uv_layers.new()
        for l in me.loops:c=me.vertices[l.vertex_index].co;u.data[l.index].uv=((c.x+x1)/2/x1,(c.z+z1)/2/z1)
        o=bpy.data.objects.new("s",me);C.objects.link(o);fin(o,m,0,e);box((-.30,.034,.40),(.02,.062,.72),anth,.03,e)
        for x,z in((-.22,.64),(-.07,.64),(-.22,.49)):cyl((x,.055,z),(x,.075,z),.055,black,bev=.008,par=e)
        k=1.85;ctr=(0,0,0)
    else:
        rot={"trowel_01":(0,60,0),"cross_pein_hammer":(0,70,0),"handsaw_wood":(0,0,0),"measuring_tape_01":0,"Drill_01":0}.get(n,0);load(n,(0,0,0),rot,fit=1);k=1.15;ctr=(0,0,0)
    K=k;light((K*1.2,-K*1.8,K*2.2),ctr,K*1.2,60*K*K);light((-K*2.2,-K*.8,K*.8),ctr,K*1.0,34*K*K,(.9,.95,1));light((0,K*2,K*2),ctr,K*1.2,55*K*K);c0=V(ctr)
    view(c0+V((0,-K*3.4,K*.75)),c0,36*3.48*.92)
    return
if mode=="room":room()
else:obj(mode[4:])
r=s.render;r.engine='CYCLES';cy=s.cycles;cy.device='CPU';cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.06;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_quality=os.environ.get('DQ','FAST');cy.denoising_prefilter='NONE';cy.adaptive_min_samples=4;cy.max_bounces=4;cy.transparent_max_bounces=6;r.threads_mode='FIXED';r.threads=int(os.environ.get("THR","1"));r.use_persistent_data=True
r.film_transparent=True;r.resolution_x=r.resolution_y=size;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.exposure=float(os.environ.get("EXP","0"));r.use_motion_blur=os.environ.get('MB','1')=='1';r.motion_blur_shutter=.5;r.fps=60
os.makedirs(out,exist_ok=True)
for f in FR:
    if mode=="room":f=int(f);st=zeit.state(f/60/zeit.B);a=zeit.spin(f/60/zeit.B);da=zeit.spin((f+1)/60/zeit.B)-a;fn=f"{out}/{f:04d}.png"
    else:n_,a,da=(list(map(float,f.split(":")))+[0])[:3];fn=f"{out}/{int(n_):04d}.png"
    if os.path.exists(fn) and not os.environ.get("TEST"):continue
    if mode=="room":
        if "STATE" in os.environ:st=int(os.environ["STATE"]);da=0
        for i,e in enumerate(ST):
            for o in e.children_recursive:o.hide_render=i!=st
    for q,v in((0,a),(1,a+da)):root.rotation_euler=(TILT[0],0,R(v)) if TILT[0]==0 else (TILT[0]*-1,0,R(v));root.keyframe_insert("rotation_euler",frame=q)
    s.frame_set(0);T0=time.time();r.filepath=fn[:-4]+".tmp.png";bpy.ops.render.render(write_still=True);os.replace(r.filepath,fn);print('FRAME',f,round(time.time()-T0,2),flush=True)
