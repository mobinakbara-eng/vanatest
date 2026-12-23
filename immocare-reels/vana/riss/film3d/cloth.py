"""cloth.py LAST : simulates the suit over the animated body, writes cloth/verts.npy (frames x n x 3, chair frame) + cloth/suit.blend"""
import sys,os;CG="/tmp/claude-0/s/744028979632/scratchpad/cg";sys.path.insert(0,CG+"/src");import bpy,time as T_
from perf import *
bpy.ops.wm.open_mainfile(filepath=CG+"/man2.blend");s=bpy.context.scene;m=Man();P=m.P;j=P["jacket"];b=P["body"];LAST=int(sys.argv[1]);SET=26
os.makedirs(CG+"/cloth",exist_ok=True)
# denser cloth mesh, in the rest pose
for x in list(j.modifiers):
    if x.type=='SUBSURF':j.modifiers.remove(x)
bpy.context.view_layer.objects.active=j
for o in bpy.data.objects:o.select_set(o==j)
j.hide_set(False);x=j.modifiers.new("d",'SUBSURF');x.levels=1;x.render_levels=1
while j.modifiers[0].name!="d":bpy.ops.object.modifier_move_up(modifier="d")
bpy.ops.object.modifier_apply(modifier="d");me=j.data;n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get("co",co);co=co.reshape(-1,3);print("cloth verts",n,flush=True)
# collider: whole body without masks and helpers
c=b.copy();c.data=b.data.copy();s.collection.objects.link(c);c.name="collider";c.shape_key_clear()
for x in list(c.modifiers):
    if x.type!='ARMATURE':c.modifiers.remove(x)
import bmesh;gi=c.vertex_groups["body"].index;bm=bmesh.new();bm.from_mesh(c.data);dl=bm.verts.layers.deform.active;V=[v for v in bm.verts if v[dl].get(gi,0)<.5 or v.co.z>1.52];bmesh.ops.delete(bm,geom=V,context='VERTS');bm.to_mesh(c.data);bm.free()
cm=c.modifiers.new("col",'COLLISION');c.collision.thickness_outer=.004;c.collision.thickness_inner=.02;c.collision.cloth_friction=18
# how firmly each part is held: cuffs, collar, belt tight; sleeves, belly, back, knees loose
W=np.zeros(n);gix={g.index:g.name for g in j.vertex_groups}
z=co[:,2];ax=np.abs(co[:,0]);st=lambda x,a,b_:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
from scipy.spatial import cKDTree
Wr=np.array([m.head[m.idx["wrist.L"]],m.head[m.idx["wrist.R"]]]);dw=np.min([np.linalg.norm(co-w,axis=1) for w in Wr],0);Nk=np.array(m.head[m.idx["neck01"]]);dn=np.linalg.norm(co-Nk,axis=1)
W=.018+.9*(1-st(dw,.055,.11))+.75*(1-st(dn,.075,.135))+.95*np.exp(-((z-.965)/.035)**2)*(ax<.25)+.8*(1-st(z,.10,.17));W+=.10*st(z,1.36,1.42)*(ax<.2);W=np.clip(W,0,1)
G=j.vertex_groups.new(name="pin")
for k in range(n):G.add([k],float(W[k]),'REPLACE')
j.shape_key_add(name="Basis")
x=j.modifiers.new("cloth",'CLOTH');q=x.settings;q.vertex_group_mass="pin";q.pin_stiffness=1.;q.quality=5;q.mass=.22;q.air_damping=1.2;q.tension_stiffness=22;q.compression_stiffness=6;q.shear_stiffness=6;q.bending_stiffness=.06;q.tension_damping=8;q.compression_damping=8;q.shear_damping=6;q.bending_damping=.6;q.shrink_min=-.085
try:q.rest_shape_key=j.data.shape_keys.key_blocks[0]
except Exception as e:print("rest",e)
k=x.collision_settings;k.use_collision=True;k.distance_min=.0035;k.collision_quality=2;k.friction=12;k.use_self_collision=os.environ.get("SELF")=="1";k.self_distance_min=.003
x.point_cache.frame_start=1;x.point_cache.frame_end=LAST+SET+2
bpy.ops.object.effector_add(type='WIND',location=(-3,1.0,1.2),rotation=(0,math.radians(90),math.radians(-12)));w=bpy.context.object;w.field.strength=55;w.field.noise=3.;w.field.flow=.4
bpy.ops.object.effector_add(type='TURBULENCE',location=(0,0,1));w2=bpy.context.object;w2.field.strength=9;w2.field.size=.35;w2.field.noise=2.
for o in list(bpy.data.objects):
    if o.type=='MESH' and o not in(j,c):o.hide_viewport=True
    if o.type in('CURVES','CURVE'):o.hide_viewport=True
b.hide_viewport=True;s.frame_start=1;s.frame_end=LAST+SET+2;OUT=np.zeros((LAST+1,n,3),np.float32);t0=T_.time()
# from the rest pose slowly into the first pose, then the performance
R0=[Quaternion() for _ in m.bones];act(m,0);Q=[x.copy() for x in m.rot];L0=m.loc.copy()
for f in range(1,LAST+SET+2):
    if f<=SET:
        u=min(1,(f-1)/(SET-8));u=u*u*(3-2*u);m.reset();m.rot=[Quaternion().slerp(a,u) for a in Q];m.loc=L0*u;m.fk()
    else:act(m,(f-SET-1)/24)
    m.apply();s.frame_set(f);bpy.context.view_layer.update()
    if f>SET:
        e=j.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;v=np.empty(n*3,np.float32);e.vertices.foreach_get("co",v);OUT[f-SET-1]=v.reshape(-1,3)
    if f%100==0:np.save(CG+"/cloth/part.npy",OUT[:max(1,f-SET)])
    if f%5==0:print(f,round(T_.time()-t0,1),flush=True)
np.save(CG+"/cloth/verts.npy",OUT);print("moved vs skin max",np.abs(OUT[-1]).max(),round(T_.time()-t0,1))
j.modifiers.clear();j.shape_key_clear();bpy.data.libraries.write(CG+"/cloth/suit.blend",{j},fake_user=True)
