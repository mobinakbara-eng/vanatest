"""grip pose of the man's right hand -> ARM + SLEEVE meshes in handle space (origin = handle centre, +Z = towards the roller, -Y = back of the hand side)"""
import sys,os;CG="/tmp/claude-0/s/744028979632/scratchpad/cg";sys.path.insert(0,CG+"/src")
import bpy,bmesh,numpy as np,math
from mathutils import Matrix,Vector
from rig import Man
bpy.ops.wm.open_mainfile(filepath=CG+"/man2.blend");m=Man();m.reset();m.fk()
S="R";A=lambda n:m.pos(n+S) if n.endswith('.') else m.pos(n)
if "names" in sys.argv:print([b.name for b in m.bones if b.name.endswith('.R')]);sys.exit()
C={2:(70,72,40),3:(76,76,42),4:(78,78,44),5:(80,74,46)}
for f,d in C.items():m.curl(S,f,d)
h=lambda n:m.head[m.idx[n]]
nrm=(h("finger2-1.R")-h("wrist.R")).cross(h("finger5-1.R")-h("wrist.R")).normalized()*-1   # curl axis helper sign as in rig.curl
i=m.idx["finger1-1.R"];d0=(m.tail[i]-m.head[i]).normalized();along=(h("finger3-1.R")-h("wrist.R")).normalized()
T=[float(x) for x in os.environ.get("TH","0,30,0,18,30").split(",")]
m.turn("finger1-1.R",along,T[0]);m.turn("finger1-1.R",nrm,T[1]);m.curl(S,1,(T[2],T[3],T[4]))
m.apply();bpy.context.view_layer.update()
p2,p5=m.pos("finger2-1.R"),m.pos("finger5-1.R");w=m.pos("wrist.R");tip=m.pos("finger3-3.R",True);mid=m.pos("finger3-2.R")
ax=(p2-p5).normalized();
# palm side = side on which the fingertips are
pc=(p2+p5)/2;pd=(tip-pc);pd=(pd-ax*pd.dot(ax)).normalized()
c3=(m.pos("finger3-1.R")+m.pos("finger3-2.R")+m.pos("finger3-3.R")+tip)/4
c3=c3+(pc-c3)*float(os.environ.get("SH",".22"));c=c3-ax*(c3-pc).dot(ax);R=Matrix((ax.cross(-pd).normalized() if False else (-pd).cross(ax).normalized(),-pd,ax)).transposed();R.col[0]=R.col[1].cross(R.col[2])
M=(Matrix.Translation(c)@R.to_4x4()).inverted();print("finger circle r",[(m.pos(n)-c).length for n in("finger3-1.R","finger3-2.R","finger3-3.R")],(tip-c).length)
bpy.ops.file.make_paths_absolute()
dg=bpy.context.evaluated_depsgraph_get();out=[]
for part,nm,keep in(("body","ARM",.36),("jacket","SLEEVE",.42)):
    o=m.P[part]
    for md in o.modifiers:
        if md.type=='PARTICLE_SYSTEM':md.show_viewport=md.show_render=False
        if md.type=='SUBSURF':md.levels=2
        if md.type=='MASK':md.show_viewport=md.show_render=False
    dg.update();e=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);e.transform(M@o.matrix_world);W=M@w
    b=bmesh.new();b.from_mesh(e);el=M@m.pos("lowerarm01.R");
    dl=[v for v in b.verts if (v.co).length>keep or (v.co-W).dot((el-W).normalized())>.33];bmesh.ops.delete(b,geom=dl,context='VERTS')
    # keep only the connected part around the wrist
    left=set(b.verts);seen=set()
    while left:
        v0=left.pop();c_={v0};st=[v0]
        while st:
            for ed in st.pop().link_edges:
                for q in ed.verts:
                    if q not in c_:c_.add(q);st.append(q)
        left-=c_
        if len(c_)>len(seen):seen=c_
    bmesh.ops.delete(b,geom=[v for v in b.verts if v not in seen],context='VERTS');b.to_mesh(e);x=bpy.data.objects.new(nm,e)
    for mt in list(o.data.materials):
        if mt and mt.name not in e.materials:e.materials.append(mt)
    for pl in e.polygons:pl.use_smooth=True
    out.append(x);print(nm,len(e.vertices),[a.name for a in e.attributes][:20],[q.name for q in e.materials if q],"wrist",tuple(round(v,3) for v in W),"elbow",tuple(round(v,3) for v in el))
bpy.data.libraries.write("/tmp/claude-0/s/744028979632/scratchpad/wand/"+os.environ.get("HO","hand")+".blend",set(out),fake_user=True)
