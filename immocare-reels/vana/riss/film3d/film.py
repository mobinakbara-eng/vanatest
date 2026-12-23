"""python film.py OUTDIR W H SPP f0,f1,...|a-b[/step]   renders frames (EXR: beauty+depth) ; TEST=1 -> png"""
import sys,os;CG="/tmp/claude-0/s/744028979632/scratchpad/cg";sys.path.insert(0,CG+"/src");import bpy,time as T_
from act import *;import world as WD
FPS=24;DUR=26.0
bpy.ops.wm.open_mainfile(filepath=CG+"/man2.blend");s=bpy.context.scene;col=s.collection
m=Man();h=make(m);YAW=math.radians(27)            # he half faces the crack
root=bpy.data.objects.new("root",None);col.objects.link(root);root.rotation_euler=(0,0,YAW);RM=Matrix.Rotation(YAW,4,'Z')
def lib(f,names=None):
    with bpy.data.libraries.load(f) as (a,c):c.objects=names or a.objects
    for o in c.objects:
        if o:col.objects.link(o)
    return [o for o in c.objects if o]
ch=lib(CG+"/assets/GreenChair_01/GreenChair_01.blend",["GreenChair_01"])[0];ch.parent=root;m.rig.parent=root
bpy.context.view_layer.update()
w=WD.World();stones=[o for o in lib(CG+"/assets/namaqualand_stones_01/namaqualand_stones_01.blend")+lib(CG+"/assets/namaqualand_boulder_05/namaqualand_boulder_05.blend") if o.type=='MESH']
dim=[max(o.dimensions) for o in stones]
for o in stones:o.hide_render=True;o.location=(0,0,-50)
for M in {x for o in stones for x in o.data.materials}:                      # dusty, same soil colour
    for x in M.node_tree.nodes:
        if x.type=='BSDF_PRINCIPLED' and x.inputs[0].links:
            l=x.inputs[0].links[0].from_socket;q=M.node_tree.nodes.new("ShaderNodeMix");q.data_type='RGBA';q.inputs[0].default_value=.6;q.inputs[7].default_value=(.30,.225,.155,1);M.node_tree.links.new(l,q.inputs[6]);M.node_tree.links.new(q.outputs[2],x.inputs[0])
g=np.random.default_rng(8);ST=[]
def TB(y):
    a,b=0.,EYE
    for _ in range(22):
        c_=(a+b)/2
        if front(c_)<y:a=c_
        else:b=c_
    return b
def stone(size):
    i=g.integers(len(stones));o=bpy.data.objects.new("st",stones[i].data);col.objects.link(o);k=size/dim[i];o.scale=(k*g.uniform(.7,1.2),k,k*g.uniform(.7,1.1));o.rotation_euler=g.uniform(0,6.28,3);return o
for i in range(1500):                                                         # lying stones, mostly near the lips
    near=i<1200;y=(g.normal(-.5,4.5) if i<700 else g.uniform(-40,14)) if near else g.uniform(-60,40);u=g.exponential(.42)+.0 if near else g.exponential(9)+1;sd=g.choice((-1,1));sz=float(np.clip(g.lognormal(-3.35,.75),.014,.34));x=float(WD.path(y))+sd*(u+WD.halfw(y));
    if np.hypot(x,y)<.75:continue
    o=stone(sz);o.location=(x,y,float(WD.height(x,y))+sz*.12);ST.append((o,"lie",0,0,0))
FL=[]
for i in range(300):                                                         # thrown up where the earth bursts
    y=g.uniform(-54,-1.5);o=stone(float(np.clip(g.lognormal(-3.2,.55),.015,.20)));FL.append((o,y,g.normal(0,.35),np.array([g.normal(0,1.7),g.uniform(-1.5,2.5),g.uniform(2.,6.2)]),g.uniform(-9,9,3)))
CR=[]
for i in range(60):                                                          # crumbling at his feet all along
    CR.append((stone(float(g.uniform(.012,.06))),g.uniform(5.2,20),g.uniform(-.9,.5),g.uniform(-6,6,3)))
# ---------- time
def sm(x):x=min(1,max(0,x));return x*x*(3-2*x)
def sm5(x):x=min(1,max(0,x));return x**3*(x*(6*x-15)+10)
def tab(t,k):
    if t<=k[0][0]:return k[0][1]
    for (a,p),(b,q) in zip(k,k[1:]):
        if t<=b:return p+(q-p)*sm((t-a)/(b-a))
    return k[-1][1]
EYE,OPEN,PULL,ORB,HAND,HANDE,FACE,FACEE,BACK,RISE=3.0,3.95,4.95,5.85,8.4,9.6,11.7,13.2,15.6,18.4
def act(t):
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
def world_pt(p):return RM@Vector(p)
# ---------- camera
seat(m,lean=2,slump=6,nod=-1);EY=RM@((m.pos("eye.L")+m.pos("eye.R"))/2);HQ=(m.M[m.idx["head"]]).to_quaternion();GZ=(RM.to_3x3()@(HQ@Vector((0,-1,0)))).normalized();MID=Vector((0,0,.80));AZ0=math.degrees(math.atan2(GZ.y,GZ.x))
def noise(t,s,f):return .6*math.sin(t*f*2.1+s)+.4*math.sin(t*f*3.73+2.1*s)
def cam(t,insert=True):
    if insert and HAND<=t<HANDE:
        u=(t-HAND)/(HANDE-HAND);H=RM@Vector((.288,-.12,.70));p=RM@Vector((.70-.03*u,-.66,.98));return p+Vector((0,0,.002*noise(t,1,5))),H+Vector((0,0,.03)),58,.0,(p-H).length,4.
    if insert and FACE<=t<FACEE:
        u=(t-FACE)/(FACEE-FACE);hd=RM@m.pos("eye.L");c=RM@Vector((.40+.03*u,-1.30+.05*u,1.22));q=RM@(m.M[m.idx["head"]]@Vector((0,-.10,1.555)));return c+Vector((.002*noise(t,2,5),0,.002*noise(t,5,6))),FT0.lerp(q,.35),62,0.,(c-hd).length,4.
    stop=EY+GZ*.225
    if t<EYE:
        # high speed run along the crack, braking hard into the eyes
        L=60.;u=t/EYE;d=L*(1-sm5(.5+.5*u)*1.0)*2*.5 if False else L*(1-u)**1.0
        d=L*(1-(1.06*u-.06*u**2)) if u<.80 else None
        if d is None:v=(u-.80)/.20;d0=L*(1-(1.06*.8-.06*.64));d=d0*(1-v)**2.6
        y=stop.y-d;k=sm(1-min(1,d/6.5));x=float(WD.path(y))*(1-k)+(stop.x+(stop.y-y)*-.15)*k;z=.98+.2*math.sin(t*2.4)+(stop.z-.98-.2*math.sin(t*2.4))*sm(1-min(1,d/16))
        sh=.045*(1-k);p=Vector((x+sh*noise(t,0,9),y,z+sh*noise(t,3,11)));a=y+9;tg=Vector((float(WD.path(a))*.6,a,.45)).lerp(EY,sm(1-min(1,(d-1)/26)));return p,tg,24+26*sm(1-min(1,d/4)),1.6*noise(t,4,5)*(1-k),max(.19,(EY-p).length-.035),5.6+4*min(1,d/4)
    if t<PULL:
        b=.0025*noise(t,1,1.6);return stop-GZ*.018*(t-EYE)/(PULL-EYE)+Vector((b,0,b)),EY+Vector((0,0,-.006)),50,0.,.19,5.6
    ang=lambda T:AZ0+8+182*sm5((T-ORB)/(BACK-ORB))
    def orb(T):
        a=math.radians(ang(T));r=2.55-.35*sm((T-ORB)/(BACK-ORB));return Vector((r*math.cos(a),r*math.sin(a),1.72-.10*sm((T-ORB)/(BACK-ORB))))
    if t<ORB+.5:
        u=(t-PULL)/(ORB+.5-PULL);e=1-(1-u)**4;e*=1+.0*u;p=stop.lerp(orb(t),e);p.z+=.10*math.sin(math.pi*min(1,u*1.3))*(u<.77);tg=EY.lerp(MID+Vector((0,0,-.10)),sm5(min(1,e*1.05)));q=(1-u)**3*.03;return p+Vector((q*noise(t,1,12),0,q*noise(t,2,12))),tg,50-18*e,2.2*(1-u)**2*noise(t,3,8),(EY-p).length,2.8+3*e
    if t<RISE:
        b=.004;p=orb(t);return p+Vector((b*noise(t,1,1.1),0,b*noise(t,2,1.3))),MID+Vector((0,0,-.10)),32,.25*noise(t,5,.8),(EY-p).length,5.6
    u=sm5(.0+(t-RISE)/(DUR+1.2-RISE));u=u**.92;p0=orb(RISE);d=Vector((p0.x,p0.y,0)).normalized();p=p0+d*(8.2*u)+Vector((0,0,6.6*u**1.05));return p,(MID+Vector((0,0,-.10+1.5*u))),32-3*u,0.,(EY-p).length,5.6
act(12.3);FT0=RM@(m.M[m.idx["head"]]@Vector((0,-.10,1.555)))
cd=bpy.data.cameras.new("cam");c=bpy.data.objects.new("cam",cd);col.objects.link(c);s.camera=c;cd.dof.use_dof=True;cd.clip_end=400;cd.clip_start=.02
def setcam(t,ins=True):
    p,tg,l,roll,fd,fs=cam(t,ins);q=(tg-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll));return p,q,l,fd,fs
def keycam(f):                                                               # three keys around the frame -> true camera motion blur, no blur over cuts
    c.animation_data_clear();cd.animation_data_clear();c.rotation_mode='QUATERNION';t=f/FPS;ins=lambda x:HAND<=x<HANDE or FACE<=x<FACEE;P=[]
    for k in(-1,0,1):
        x=t+k*.5/FPS;x=x if ins(x)==ins(t) else t;P.append(setcam(max(0,x)))
    for k,(p,q,l,fd,fs) in zip((-.5,0,.5),P):
        if k!=-.5:q=q if q.dot(P[0][1])>0 else -q
        c.location=p;c.rotation_quaternion=q;cd.lens=l;c.keyframe_insert("location",frame=f+k);c.keyframe_insert("rotation_quaternion",frame=f+k);cd.keyframe_insert("lens",frame=f+k)
    cd.dof.focus_distance=P[1][3];cd.dof.aperture_fstop=P[1][4];return P[1]
def front(t):
    if t<EYE:return min(4.,cam(t,False)[0].y+3.+9.*sm(t/.5)+6*sm((t-1.6)/1.)) 
    return 4+(t-EYE)*26
FL=[q+(TB(q[1]),) for q in FL]
# ---------- light
wd=bpy.data.worlds.new("w");s.world=wd;wd.use_nodes=True;nt=wd.node_tree;e=nt.nodes.new("ShaderNodeTexEnvironment");e.image=bpy.data.images.load(CG+"/assets/kloofendal_overcast_puresky.hdr");mp=nt.nodes.new("ShaderNodeMapping");mp.inputs[2].default_value=(0,0,math.radians(float(os.environ.get("SKY","0"))));tc=nt.nodes.new("ShaderNodeTexCoord");nt.links.new(tc.outputs[0],mp.inputs[0]);nt.links.new(mp.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],nt.nodes["Background"].inputs[0]);nt.nodes["Background"].inputs[1].default_value=float(os.environ.get("ENV",".34"))
sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun","SUN"));col.objects.link(sun);sun.data.energy=6.0;sun.data.angle=.035;sun.data.color=(1,.80,.56);sun.rotation_euler=Vector((.74,-.52,-.36)).to_track_quat('-Z','Y').to_euler()
out,W,H,SPP,fr=sys.argv[1:6];os.makedirs(out,exist_ok=True);r=s.render;r.engine='CYCLES';cy=s.cycles;cy.samples=int(SPP);cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.max_bounces=4;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transmission_bounces=3;cy.transparent_max_bounces=8;cy.caustics_reflective=cy.caustics_refractive=False
r.use_motion_blur=True;r.motion_blur_shutter=.5;r.resolution_x=int(W);r.resolution_y=int(H);r.threads_mode='FIXED';r.threads=int(os.environ.get("THR","4"));r.use_persistent_data=True;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [i.name for i in type(s.view_settings).bl_rna.properties['look'].enum_items] else 'None';s.view_settings.exposure=float(os.environ.get("EXP",".25"))
s.view_layers[0].use_pass_z=True
sweat=[x for M in bpy.data.materials if M.node_tree for x in M.node_tree.nodes if x.name=="SWEAT"][0]
F=[]
for a in fr.split(","):
    if "-" in a:x,y=a.split("-");st=1;y,_,q=y.partition("/");F+=list(range(int(x),int(y)+1,int(q or 1)))
    else:F.append(int(a))
TEST=os.environ.get("TEST");last=None
if True:r.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(r.image_settings,'media_type') else None;r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='16'
for f in F:
    fn=f"{out}/{f:04d}";ext=".exr"
    if os.path.exists(fn+ext) and not TEST:continue
    t=f/FPS;t0=T_.time();s.frame_set(f);A_=act(t);m.apply();h.update(t,m.verts(),m.b.matrix_world);sweat.outputs[0].default_value=A_["sweat"]
    fy=min(front(t),160)
    if fy!=last:w.open(fy);last=fy
    for o,y,dx,v,sp,tb in FL:
        a=t-tb-.05;o.hide_render=a<0 or a>1.6
        if a>0:o.location=(float(WD.path(y))+dx+v[0]*a,y+v[1]*a,.05+v[2]*a-4.9*a*a);o.rotation_euler=sp*a
    for o,tb,y,sp in CR:
        a=t-tb;o.hide_render=a<-1 or a>1.3;lx=float(WD.path(y))-float(WD.halfw(y));q=max(0,a);o.location=(lx-.02+.35*q+.02,y,.02-4.9*q*q);o.rotation_euler=sp*q
    keycam(f);s.frame_set(f);r.filepath=fn+".tmp";r.use_file_extension=True
    bpy.ops.render.render(write_still=True)
    if True:os.rename(fn+".tmp.exr",fn+".exr") if os.path.exists(fn+".tmp.exr") else os.rename(fn+".tmp",fn+".exr")
    p,q,l,fd,fs=setcam(t);import json;json.dump(dict(p=list(p),q=list(q),l=l,front=front(t),t=t,p0=list(setcam(max(0,t-.01))[0]),p1=list(setcam(t+.01)[0]),q0=list(setcam(max(0,t-.01))[1]),q1=list(setcam(t+.01)[1])),open(fn+".json","w"))
    print("FRAME",f,round(T_.time()-t0,1),flush=True)
