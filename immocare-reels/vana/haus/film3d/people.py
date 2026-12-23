"""python people.py i..  -> ph/pe/P<i>.blend : dressed, posed, one mesh each (metres, feet at 0, looks to -y)"""
import bpy,addon_utils,glob,os,sys,math,numpy as np
from mathutils import Matrix,Vector
MH="/tmp/claude-0/s/744028979632/scratchpad/cg/mh";SY=MH+"/makehuman_system_assets_cc0";D="/tmp/claude-0/s/744028979632/scratchpad/haus/ph/pe/";os.makedirs(D,exist_ok=True)
C=SY+"/clothes/";S1=MH+"/shirts01_cc0/clothes/";P1=MH+"/pants01_cc0/clothes/";HA=SY+"/hair/";SK=SY+"/skins/"
r=lambda b,ax,a:(b,ax,a)
rail=lambda s,o=0:[(f"upperarm01.{s}",(1,0,0),-22+o),(f"lowerarm01.{s}",(1,0,0),-52-o)]                      # hands on the railing
WHO=[ # gender age weight height race(cauc,asian,afr) clothes hair skin pose
 dict(g=0,a=.5,w=.45,h=.5,rc=(1,0,0),c=[C+"female_casualsuit01",C+"shoes04"],hr=HA+"long01",sk="young_caucasian_female",dn=79,po=rail("L")+[("upperarm01.R",(0,1,0),-118),("upperarm01.R",(1,0,0),-10),("lowerarm01.R",(0,1,0),-38)]),   # waves
 dict(g=1,a=.62,w=.55,h=.55,rc=(1,0,0),c=[C+"male_casualsuit02",C+"shoes02"],hr=HA+"short02",sk="middleage_caucasian_male",dn=79,po=rail("L")+rail("R",6)+[("spine03",(1,0,0),9)]),
 dict(g=0,a=.85,w=.6,h=.42,rc=(1,0,0),c=[C+"female_casualsuit01",C+"shoes04"],hr=HA+"bob02",sk="old_caucasian_female",dn=79,po=rail("L",4)+rail("R",-3)+[("spine03",(1,0,0),7),("head",(0,0,1),18)]),
 dict(g=1,a=.5,w=.45,h=.6,rc=(0,0,1),c=[C+"male_casualsuit04",C+"shoes05"],hr=HA+"short04",sk="young_african_male",dn=79,po=rail("R")+[("upperarm01.L",(0,1,0),112),("upperarm01.L",(1,0,0),-14),("lowerarm01.L",(0,1,0),44)]),
 dict(g=0,a=.2,w=.45,h=.4,rc=(1,0,0),c=[C+"female_casualsuit01",C+"shoes04"],hr=HA+"ponytail01",sk="young_caucasian_female",dn=64,po=[("upperarm01.L",(0,1,0),128),("upperarm01.R",(0,1,0),-120),("lowerarm01.L",(0,1,0),20),("lowerarm01.R",(0,1,0),-30)]),   # child, both arms up
 dict(g=0,a=.5,w=.4,h=.52,rc=(0,1,0),c=[C+"female_elegantsuit01",C+"shoes05"],hr=HA+"long01",sk="young_asian_female",dn=79,po=rail("L",2)+rail("R",0)+[("head",(0,0,1),-22)]),
 dict(g=1,a=.88,w=.62,h=.5,rc=(1,0,0),c=[C+"male_casualsuit06",C+"shoes01"],hr=HA+"short01",sk="old_caucasian_male",dn=79,po=[("upperarm01.L",(1,0,0),-18),("lowerarm01.L",(1,0,0),-30),("upperarm01.R",(1,0,0),14),("upperleg01.L",(1,0,0),-24),("lowerleg01.L",(1,0,0),10),("upperleg01.R",(1,0,0),17),("lowerleg01.R",(1,0,0),16)]),   # walks
]
for a in sys.argv[1:]:
    i=int(a);q=WHO[i];bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable("bl_ext.user_default.mpfb",default_set=True)
    from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
    f=lambda p:sorted(glob.glob(p))[0]
    b=HS.create_human(macro_detail_dict=dict(gender=float(q['g']),age=q['a'],muscle=.5,weight=q['w'],proportions=.6,height=q['h'],cupsize=.5,firmness=.5,race=dict(caucasian=q['rc'][0],asian=q['rc'][1],african=q['rc'][2])));rig=HS.add_builtin_rig(b,"default")
    HS.set_character_skin(f(SK+q['sk']+"/*.mhmat"),b,skin_type="MAKESKIN")
    for p,t in[(SY+"/eyes/low-poly","Eyes"),(SY+"/eyebrows/eyebrow001","Eyebrows"),(q['hr'],"Hair")]+[(c,"Clothes") for c in q['c']]:
        try:HS.add_mhclo_asset(f(p+"/*.mhclo"),b,asset_type=t,subdiv_levels=0,material_type="MAKESKIN")
        except Exception as e:print("ASSET",p,repr(e)[:160])
    bpy.context.view_layer.update();pb=rig.pose.bones
    if i==0:print("bones",[x.name for x in pb if any(w in x.name for w in("arm","spine","head","leg","shoulder"))][:60])
    def rot(n,ax,d):
        x=pb[n];m=x.matrix.copy();h=m.translation.copy();x.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(d),4,Vector(ax))@Matrix.Translation(-h)@m;bpy.context.view_layer.update()
    ang=(Vector(pb["lowerarm01.L"].head)-Vector(pb["upperarm01.L"].head)).normalized();rest=math.degrees(math.atan2(ang.z,ang.x));dn=-(q['dn'])-rest       # arms down first
    up={x[0] for x in q['po'] if x[0].startswith("upperarm") and x[1]==(0,1,0)}
    for s,sg in(("L",1),("R",-1)):rot(f"upperarm01.{s}",(0,1,0),-sg*(dn))
    for n,ax,d in q['po']:
        ax2=ax
        if ax==(0,1,0) and n.startswith(("upperarm","lowerarm")):d=-abs(d) if n.endswith(".L") else abs(d)
        rot(n,ax2,d)
    dg=bpy.context.evaluated_depsgraph_get();objs=[];H=0
    for o in list(bpy.data.objects):
        if o.type!='MESH':continue
        e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);n=bpy.data.objects.new("X"+o.name,me);n.matrix_world=o.matrix_world;bpy.context.scene.collection.objects.link(n);objs.append(n)
    for o in list(bpy.data.objects):
        if o not in objs:bpy.data.objects.remove(o)
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name=o.data.name=f"P{i}";v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get("co",v);v=v.reshape(-1,3);M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3];v[:,2]-=v[:,2].min();o.matrix_world=Matrix();o.data.vertices.foreach_set("co",v.ravel());o.data.update()
    COL=[(.62,.10,.08),(.16,.20,.17),(.55,.42,.52),(.80,.74,.60),(.90,.55,.05),(.03,.03,.035),(.10,.16,.30)][i];H=v[:,2].max() if i not in(0,3,4) else dict(((0,1.62),(3,1.86),(4,1.12)))[i]
    for m in o.data.materials:
        if "suit" in m.name and i!=5:
            t=m.node_tree;p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');src=p.inputs[0].links[0].from_socket if p.inputs[0].links else None
            tc=t.nodes.new("ShaderNodeTexCoord");sp=t.nodes.new("ShaderNodeSeparateXYZ");gt=t.nodes.new("ShaderNodeMath");gt.operation='GREATER_THAN';gt.inputs[1].default_value=H*.525;mx=t.nodes.new("ShaderNodeMix");mx.data_type='RGBA';mx.inputs[7].default_value=(*COL,1)
            t.links.new(tc.outputs[3],sp.inputs[0]);t.links.new(sp.outputs[2],gt.inputs[0]);t.links.new(gt.outputs[0],mx.inputs[0]);t.links.new(src,mx.inputs[6]) if src else None;t.links.new(mx.outputs[2],p.inputs[0])
    for m in bpy.data.images:
        if m.size[0]>1024:m.scale(1024,int(1024*m.size[1]/m.size[0]))
        try:m.pack()
        except Exception as e:print("pack",e)
    print(i,"verts",len(v),"size",v.min(0).round(2),v.max(0).round(2),[m.name for m in o.data.materials]);bpy.ops.wm.save_as_mainfile(filepath=D+f"P{i}.blend",compress=True)
