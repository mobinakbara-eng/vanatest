import bpy,math,numpy as np,cv2,random
from scipy.interpolate import RBFInterpolator
CG="/tmp/claude-0/s/744028979632/scratchpad/cg"
bpy.ops.wm.open_mainfile(filepath=CG+"/man1.blend")
P={o["part"]:o for o in bpy.data.objects if o.get("part")};b=P["body"];me=b.data;n=len(me.vertices)
kb=me.shape_keys.key_blocks;g=lambda k:(lambda a:(k.data.foreach_get("co",a),a.reshape(-1,3))[1])(np.empty(n*3))
B=g(kb[0]);BL=B+(g(kb["eyeBlinkLeft"])-B)+(g(kb["eyeBlinkRight"])-B)
grp={x.name:x.index for x in b.vertex_groups}
def vg(name):
    w=np.zeros(n)
    for v in me.vertices:
        for q in v.groups:
            if q.group==grp[name]: w[v.index]=q.weight
    return w
scalp=vg("scalp");body=vg("body")>.5;TOP=B[scalp>.5][:,2].max();np.save(CG+"/top.npy",TOP)
px=560+BL[:,0]*4000;py=560-(BL[:,2]-(TOP-.13))*4000
# --- 1 wrinkle map wrapped on the face (landmarks: model front view -> skin map)
L=[((500,478),(275,655)),((440,508),(130,702)),((385,488),(8,722)),((440,455),(130,625)),((420,415),(100,530)),((500,430),(250,540)),((500,560),(255,860)),((495,605),(205,1100)),((520,560),(300,880)),((520,625),(300,1160)),((450,690),(95,1210)),((400,560),(20,860)),((420,640),(20,1040)),((500,712),(300,1372)),((420,330),(60,270)),((420,240),(60,40)),((500,330),(260,270)),((500,240),(260,40)),((370,415),(5,520)),((370,330),(5,270)),((400,720),(5,1260))]
C=[((560,470),(390,625)),((560,420),(385,470)),((560,330),(388,270)),((560,240),(388,40)),((560,540),(395,840)),((560,600),(400,1080)),((560,634),(400,1225)),((560,712),(400,1372))]
S=[];D=[]
for (x,y),(u,v) in L: S+=[(x,y),(1120-x,y)];D+=[(u,v),(778-u,v)]
for s,d in C: S.append(s);D.append(d)
q=RBFInterpolator(np.array(S,float),np.array(D,float),kernel='thin_plate_spline',smoothing=2)(np.stack([px,py],1))
u,v=q[:,0]/768,1-q[:,1]/1376
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
me.calc_loop_triangles();N=np.empty(n*3);me.vertices.foreach_get("normal",N);N=N.reshape(-1,3)
m=st(px,372,412)*st(-px,-748,-708)*st(py,225,310)*st(-py,-716,-690)*st(-N[:,1],.05,.45);m[(~body)|(B[:,1]>-.02)]=0
uv=me.uv_layers.new(name="scan");li=np.empty(len(me.loops),int);me.loops.foreach_get("vertex_index",li);uv.data.foreach_set("uv",np.stack([u[li],v[li]],1).ravel());me.uv_layers[0].active=True;me.uv_layers[0].active_render=True
def attr(nm,w): a=me.attributes.new(nm,'FLOAT','POINT');a.data.foreach_set("value",w.astype(np.float32))
attr("mscan",m);hz0=TOP-B[:,2];hh=np.clip(scalp,0,1)*st(B[:,1],-.080,-.050)*np.where((np.abs(B[:,0])>.046)|(B[:,1]>.0),1,0)*st(hz0,.010,.045)*body;attr("mhair",hh);cold=np.exp(-((B-np.array([0,-.150,TOP-.150]))**2).sum(1)/.022**2)+.75*np.exp(-((np.abs(B)*[1,0,0]+B*[0,1,1]-np.array([.045,-.115,TOP-.152]))**2).sum(1)/.020**2)+.8*np.exp(-((np.abs(B)*[1,0,0]+B*[0,1,1]-np.array([.083,-.02,TOP-.135]))**2).sum(1)/.03**2);attr("mcold",np.clip(cold*body,0,1))
face=st(B[:,2],TOP-.27,TOP-.24);attr("mface",face);attr("mscalp",np.clip(np.maximum(scalp*st(B[:,1],-.128,-.104),st(B[:,2],TOP-.066,TOP-.048)*body),0,1))
fx,fz=px,560-(B[:,2]-(TOP-.13))*4000;sidex=np.abs(B[:,0])
beard=st(fz,600,680)*st(-fz,-930,-850)*st(-B[:,1],-.01,.03)*np.clip(1-m*0,0,1);beard[(np.abs(fx-560)<98)&(fz>712)&(fz<742)]=0;beard[~body]=0;attr("mbeard",beard)
# images
im=cv2.imread(CG+"/../riss/eyes_closed.png").astype(np.float32);lm=np.zeros(im.shape[:2],np.uint8)
for sgn in (0,1):
    pts=np.array([(-10,716),(60,714),(120,706),(190,692),(262,664)]);pts=pts if sgn==0 else np.stack([778-pts[:,0],pts[:,1]],1);cv2.polylines(lm,[pts.astype(np.int32)],False,255,34)
im=cv2.inpaint(im.astype(np.uint8),lm,9,cv2.INPAINT_TELEA).astype(np.float32);im+=np.random.default_rng(1).normal(0,5,im.shape[:2])[...,None]*(lm[...,None]>0)
bl=cv2.GaussianBlur(im,(0,0),90);mean=bl[200:1200].mean((0,1));lum=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);lb=cv2.GaussianBlur(lum,(0,0),80);flat=(im/mean)*((lb.mean()/lb)**.6)[...,None];g_=flat.mean(2,keepdims=True);flat=(g_+(flat-g_)*1.1);flat=(1+(flat-1)*.72)*np.float32([104,134,186]);cv2.imwrite(CG+"/scan_col.png",np.clip(flat,0,255))
gr=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);h=np.clip((gr-cv2.GaussianBlur(gr,(0,0),22))*1.2+128,0,255);cv2.imwrite(CG+"/scan_h.png",cv2.GaussianBlur(h,(0,0),1.1))
sk=cv2.imread(CG+"/mh/makehuman_system_assets_cc0/skins/old_caucasian_male/old_lightskinned_male_diffuse.png").astype(np.float32);gr=cv2.cvtColor(sk,cv2.COLOR_BGR2GRAY);h=np.clip((gr-cv2.GaussianBlur(gr,(0,0),9))*2.2+128,0,255);cv2.imwrite(CG+"/skin_h.png",h)
# --- 2 skin material
def mat(name):
    M=bpy.data.materials.new(name);M.use_nodes=True;t=M.node_tree;p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');return M,t,p
class G:
    def __init__(s,t):s.t=t
    def n(s,k,inp=None,**kw):
        x=s.t.nodes.new(k)
        for a,c in kw.items():setattr(x,a,c)
        for a,c in (inp or {}).items():
            if isinstance(c,bpy.types.NodeSocket): s.t.links.new(c,x.inputs[a])
            else: x.inputs[a].default_value=c
        return x
    def img(s,p,uv=None,nc=False,scale=None):
        i=bpy.data.images.load(p,check_existing=True)
        if nc:i.colorspace_settings.name='Non-Color'
        x=s.n("ShaderNodeTexImage",image=i)
        if uv or scale:
            c=s.n("ShaderNodeUVMap",uv_map=uv or "UVMap").outputs[0]
            if scale:c=s.n("ShaderNodeMapping",{0:c,3:(scale,)*3}).outputs[0]
            s.t.links.new(c,x.inputs[0])
        return x.outputs[0]
    def at(s,nm):return s.n("ShaderNodeAttribute",attribute_name=nm).outputs[2]
    def m(s,op,a,b_=0.,c=0.):return s.n("ShaderNodeMath",{0:a,1:b_,2:c},operation=op).outputs[0]
    def mix(s,f,a,b_,mode='MIX'):return s.n("ShaderNodeMix",{0:f,6:a,7:b_},data_type='RGBA',blend_type=mode).outputs[2]
M,t,p=mat("skin");w=G(t);SK=CG+"/mh/makehuman_system_assets_cc0/skins/old_caucasian_male/old_lightskinned_male_diffuse.png"
base=w.mix(1.,w.img(SK,"UVMap"),(1.0,.86,.80,1),'MULTIPLY');obj=w.n("ShaderNodeTexCoord").outputs[2];base=w.mix(w.at("mscalp"),base,(.53,.335,.255,1));base=w.mix(w.m("MULTIPLY",w.at("mhair"),.3),base,(.20,.165,.145,1))   # UV for patterns: sticks to the skin
blot=w.n("ShaderNodeTexNoise",{0:obj,2:55.,3:6.,4:.65}).outputs[0]
base=w.mix(w.m('MULTIPLY',w.n("ShaderNodeMapRange",{0:blot,1:.52,2:.75}).outputs[0],.5),base,(.40,.13,.09,1))
sp=w.n("ShaderNodeTexNoise",{0:obj,2:170.,3:2.}).outputs[0];base=w.mix(w.m('MULTIPLY',w.n("ShaderNodeMapRange",{0:sp,1:.68,2:.74}).outputs[0],.55),base,(.30,.17,.11,1))
ms=w.at("mscan");col=w.mix(ms,base,w.img(CG+"/scan_col.png","scan"))
dirt=w.n("ShaderNodeTexNoise",{0:obj,2:14.,3:8.,4:.7}).outputs[0];col=w.mix(w.m('MULTIPLY',w.n("ShaderNodeMapRange",{0:dirt,1:.5,2:.78}).outputs[0],.45),col,(.27,.19,.12,1))
col=w.mix(w.m("MULTIPLY",w.at("mcold"),.24),col,(.50,.13,.10,1));col=w.n("ShaderNodeHueSaturation",{0:.5,1:.78,2:1.,4:col}).outputs[0];t.links.new(col,p.inputs["Base Color"])
por=w.n("ShaderNodeTexVoronoi",{0:obj,2:900.},feature='F1').outputs[0];fold=w.n("ShaderNodeTexNoise",{0:obj,2:420.,3:4.,4:.6}).outputs[0]
hgt=w.m('ADD',w.m('MULTIPLY',por,.25),w.m('MULTIPLY',fold,.55));hgt=w.m('ADD',hgt,w.m('MULTIPLY',w.m('MULTIPLY',w.img(CG+"/skin_h.png","UVMap",True),1.6),w.m('SUBTRACT',1.,w.at('mscalp'))))
hgt=w.m('ADD',w.m('MULTIPLY',hgt,w.m('SUBTRACT',1.,w.m('MULTIPLY',ms,.75))),w.m('MULTIPLY',w.m('MULTIPLY',w.img(CG+"/scan_h.png","scan",True),ms),2.4))
# sweat: beads as raised, very smooth dots
sw=w.n("ShaderNodeValue",label="sweat");sw.name="SWEAT";sw.outputs[0].default_value=.5
vo=w.n("ShaderNodeTexVoronoi",{0:obj,2:330.,8:1.},feature='F1');sel=w.n("ShaderNodeSeparateColor",{0:vo.outputs[1]}).outputs[0]
bead=w.m('MULTIPLY',w.n("ShaderNodeMapRange",{0:vo.outputs[0],1:.34,2:.05}).outputs[0],w.m('LESS_THAN',sel,w.m('MULTIPLY',sw.outputs[0],.42)));bead=w.m('MULTIPLY',bead,w.at("mface"))
hgt=w.m('ADD',hgt,w.m('MULTIPLY',bead,.9));t.links.new(w.n("ShaderNodeBump",{0:.75,1:.00075,'Height':hgt}).outputs[0],p.inputs["Normal"])
ro=w.m('SUBTRACT',.52,w.m('MULTIPLY',w.m('MULTIPLY',w.at("mface"),sw.outputs[0]),.25));ro=w.m('ADD',w.m('MULTIPLY',ro,w.m('SUBTRACT',1.,bead)),w.m('MULTIPLY',bead,.03));t.links.new(ro,p.inputs["Roughness"])
p.inputs["Subsurface Weight"].default_value=.55;p.inputs["Subsurface Radius"].default_value=(1,.32,.14);p.inputs["Subsurface Scale"].default_value=.0028;t.links.new(w.m("ADD",.10,w.m("MULTIPLY",bead,.9)),p.inputs["Coat Weight"]);p.inputs["Coat Roughness"].default_value=.30;p.inputs["Coat IOR"].default_value=1.4;p.inputs["Specular IOR Level"].default_value=.42
me.materials.clear();me.materials.append(M)
# --- 3 hair
def hmat(nm,c,r=.35):
    H=bpy.data.materials.new(nm);H.use_nodes=True;t=H.node_tree;t.nodes.clear();o=t.nodes.new("ShaderNodeOutputMaterial");x=t.nodes.new("ShaderNodeBsdfHairPrincipled");x.parametrization='COLOR';x.inputs["Color"].default_value=(*c,1);x.inputs["Roughness"].default_value=r;x.inputs["Random Roughness"].default_value=.2
    if "Random Color" in x.inputs: x.inputs["Random Color"].default_value=.7
    t.links.new(x.outputs[0],o.inputs[0]);me.materials.append(H);return len(me.materials)
wh=hmat("hairwhite",(.32,.31,.29),.28);gy=hmat("stubble",(.62,.59,.55));ey=hmat("browhair",(.70,.66,.58))
def group(nm,w):
    G_=b.vertex_groups.new(name=nm)
    for i in np.nonzero(w>.01)[0]: G_.add([int(i)],float(min(1,w[i])),'REPLACE')
hz=TOP-B[:,2];top=st(-hz,-.045,-.02)*st(-B[:,1],-.05,0)
hair=np.clip(scalp,0,1)*(st(B[:,1],-.080,-.055));dens=hair*np.where((sidex>.050)|(B[:,1]>.012),1,.0);dens=dens*st(hz,.012,.035)+hair*.07;dens[~body]=0;group("h_side",dens)
brow=np.exp(-(((np.abs(px-560)-118)/52)**4))*np.exp(-((py-(425-.10*(np.abs(px-560)-118)))/13)**4)*(N[:,1]<-.2)*body*(B[:,1]<-.02);group("h_brow",brow);group("h_beard",beard)
def hairs(nm,vg_,cnt,ln,mat_,rad,child,rl=.5,nf=1,tx=(0,0,0),br=.0,rough=(0,0,0),clump=.0,seg=5):
    md=b.modifiers.new(nm,'PARTICLE_SYSTEM');ps=b.particle_systems[-1];s=ps.settings;s.name=nm;s.type='HAIR';s.use_advanced_hair=True;s.count=cnt;s.hair_length=ln;s.hair_step=seg;s.display_step=3;s.render_step=4;s.emit_from='FACE';s.use_modifier_stack=False
    s.normal_factor=nf*ln*.25 if False else nf;s.object_align_factor=tx;s.brownian_factor=br;s.length_random=rl
    ps.vertex_group_density=vg_;s.material=mat_;s.root_radius=rad;s.tip_radius=rad*.3;s.radius_scale=.001;s.shape=0
    if child:s.child_type='INTERPOLATED';s.rendered_child_count=child;s.child_percent=1;s.roughness_1,s.roughness_2,s.roughness_endpoint=rough;s.clump_factor=clump;s.child_length=1
    return s
s_=b.modifiers.new("sub",'SUBSURF');s_.levels=1;s_.render_levels=2
# --- 4 eyes, lashes, clothes
e=P["eyes"];E,t,p=mat("eye");w=G(t);et=CG+"/mh/makehuman_system_assets_cc0/eyes/materials/grey_eye.png";i=w.n("ShaderNodeTexImage",image=bpy.data.images.load(et));c=w.mix(1.,i.outputs[0],(.92,.78,.72,1),'MULTIPLY');t.links.new(c,p.inputs["Base Color"]);t.links.new(i.outputs[1],p.inputs["Alpha"]);p.inputs["Roughness"].default_value=.06;p.inputs["Coat Weight"].default_value=1;p.inputs["Coat Roughness"].default_value=.02;p.inputs["Subsurface Weight"].default_value=.1;p.inputs["Subsurface Scale"].default_value=.002;e.data.materials.clear();e.data.materials.append(E)
A=CG+"/assets"
def cloth(o,col,tex,sc,rough,bump,tint=1.,wr=9.):
    M,t,p=mat("cloth_"+o["part"]);w=G(t);u="UVMap" if "UVMap" in o.data.uv_layers else o.data.uv_layers[0].name
    import glob
    f=lambda k:sorted(glob.glob(f"{A}/{tex}/textures/*{k}*"))
    d=w.img(f("diff")[0],u,scale=sc);d=w.n("ShaderNodeHueSaturation",{0:.5,1:0.,2:tint,4:d}).outputs[0];c=w.mix(1.,d,(*col,1),'MULTIPLY')
    ob=w.n("ShaderNodeTexCoord").outputs[2];du=w.n("ShaderNodeTexNoise",{0:ob,2:3.,3:8.,4:.65}).outputs[0];c=w.mix(w.m('MULTIPLY',w.n("ShaderNodeMapRange",{0:du,1:.52,2:.85}).outputs[0],.22),c,(.62,.66,.70,1));t.links.new(c,p.inputs[0])
    nr=[x for x in f("nor") if "gl" in x] or f("nor");nm=w.n("ShaderNodeNormalMap",{0:bump,1:w.img(nr[0],u,True,sc)},uv_map=u).outputs[0]
    big=w.n("ShaderNodeTexNoise",{0:ob,2:wr,3:3.,8:1.6}).outputs[0];t.links.new(w.n("ShaderNodeBump",{0:.45,1:.012,'Height':big,'Normal':nm}).outputs[0],p.inputs["Normal"])
    p.inputs["Roughness"].default_value=rough;p.inputs["Specular IOR Level"].default_value=.15;p.inputs["Sheen Weight"].default_value=.25;p.inputs["Sheen Roughness"].default_value=.5;o.data.materials.clear();o.data.materials.append(M)
WAIST=.955;cloth(P["jacket"],(.27,.36,.46),"denim_fabric_03",7,.85,.8,2.2);
o=P["jacket"];M=o.data.materials[0];t=M.node_tree;w=G(t);p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');u=o.data.uv_layers[0].name
import glob
D0=CG+"/mh/makehuman_system_assets_cc0/clothes/male_casualsuit01/";dif=D0+"male_casualsuit01_diffuse.png"
c0=p.inputs[0].links[0].from_socket;c1=w.mix(1.,w.n("ShaderNodeHueSaturation",{0:.5,1:.55,2:1.9,4:w.img(dif,u)}).outputs[0],(.74,.70,.62,1),'MULTIPLY');mx=w.mix(.72,c0,c1);t.links.new(mx,p.inputs[0])
gr=cv2.cvtColor(cv2.imread(dif),cv2.COLOR_BGR2GRAY).astype(np.float32);cv2.imwrite(CG+"/suit_h.png",np.clip((cv2.GaussianBlur(gr,(0,0),1.2)-cv2.GaussianBlur(gr,(0,0),30))*3+128,0,255).astype(np.uint8))
ob=w.n("ShaderNodeTexCoord").outputs[0]
def fold(sc,rot,s2):
    mp=w.n("ShaderNodeMapping",{0:w.n("ShaderNodeTexCoord").outputs[2],2:rot,3:sc}).outputs[0];return w.n("ShaderNodeTexNoise",{0:mp,2:s2,3:3.,4:.55,8:1.1},noise_type='RIDGED_MULTIFRACTAL',normalize=True).outputs[0]
hf=w.m('ADD',w.m('MULTIPLY',fold((1,1,.35),(.0,.5,.3),9.),1.),w.m('MULTIPLY',fold((.4,.4,1.5),(.2,-.3,.0),8.),.8));hf=w.m('ADD',hf,w.m('MULTIPLY',w.img(CG+"/suit_h.png",u,True),1.1))
bn=next(x for x in t.nodes if x.type=='BUMP');t.links.new(hf,bn.inputs['Height']);bn.inputs[0].default_value=1.;bn.inputs[1].default_value=.026

for o in (P["pants"],P["sweater"]): bpy.data.objects.remove(o,do_unlink=True)
o=P["jacket"];z=np.array([x.co.z for x in o.data.vertices]);a_=o.data.attributes.new("mleg",'FLOAT','POINT');a_.data.foreach_set("value",(z<WAIST).astype(np.float32))
M=o.data.materials[0];t=M.node_tree;w=G(t);p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');old=p.inputs[0].links[0].from_socket
t.links.new(w.mix(w.n("ShaderNodeMapRange",{0:w.at("mleg"),1:.45,2:.55}).outputs[0],old,w.mix(1.,old,(.42,.27,.18,1),'MULTIPLY')),p.inputs[0])
l=P["lash"]
for M in l.data.materials:
    for x in M.node_tree.nodes:
        if x.type=='BSDF_PRINCIPLED':
            for k in list(x.inputs[0].links): M.node_tree.links.remove(k)
            x.inputs[0].default_value=(.30,.26,.21,1)
for m_ in list(b.modifiers):
    if "fisherman" in m_.name or "wool" in m_.name: b.modifiers.remove(m_)

for M in P["shoes"].data.materials:
    t=M.node_tree;q=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED']
    if q and q[0].inputs[0].links:
        w=G(t);l=q[0].inputs[0].links[0].from_socket;t.links.new(w.mix(.35,w.mix(1.,l,(.30,.27,.25,1),'MULTIPLY'),(.20,.15,.10,1)),q[0].inputs[0]);q[0].inputs["Roughness"].default_value=.7

def frost(M,amt,lo=.45,hi=.95,sc=38.):
    t=M.node_tree;q=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED']
    if not q:return
    q=q[0];w=G(t);nz=w.n("ShaderNodeSeparateXYZ",{0:w.n("ShaderNodeNewGeometry").outputs[1]}).outputs[2];ob=w.n("ShaderNodeTexCoord").outputs[3];n1=w.n("ShaderNodeTexNoise",{0:ob,2:sc,3:6.,4:.7}).outputs[0]
    f=w.n("ShaderNodeMapRange",{0:w.m('ADD',nz,w.m('MULTIPLY',w.m('SUBTRACT',n1,.5),1.7)),1:lo,2:hi}).outputs[0];f=w.m('MULTIPLY',f,amt);l=q.inputs[0].links;a=l[0].from_socket if l else None
    c=w.mix(f,a if a else tuple(q.inputs[0].default_value),(.80,.83,.87,1));t.links.new(c,q.inputs[0])
frost(P["jacket"].data.materials[0],.80,.62,1.05)
for M in P["shoes"].data.materials:frost(M,.8,.5,.9)
bpy.ops.file.pack_all() if False else None
bpy.ops.wm.save_as_mainfile(filepath=CG+"/man2.blend");print("OK",TOP,m.max(),dens.sum(),brow.sum(),beard.sum())
