"""gltf -> blend (metres, base at 0, centred), prints size and faces"""
import bpy,sys,addon_utils,numpy as np,os,glob,json
from mathutils import Matrix,Vector
D="/tmp/claude-0/s/744028979632/scratchpad/ball/ph/";N=sys.argv[1:]
for n in N:
    bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable("io_scene_gltf2")
    try:bpy.ops.import_scene.gltf(filepath=D+f"m/{n}/{n}.gltf")
    except Exception as e:print("FAIL",n,repr(e)[:80]);continue
    bpy.context.view_layer.update();O=[o for o in bpy.data.objects if o.type=='MESH'];lo=np.full(3,1e9);hi=-lo;R=[]
    for o in O:m=o.matrix_world.copy();o.parent=None;o.matrix_world=m
    for o in list(bpy.data.objects):
        if o.type!='MESH':bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    for o in O:
        v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get("co",v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];lo=np.minimum(lo,v.min(0));hi=np.maximum(hi,v.max(0));R.append((o.name[-22:],len(o.data.polygons),v.min(0).round(2).tolist(),v.max(0).round(2).tolist()))
    print("P",n,"size",(hi-lo).round(2).tolist(),"min",lo.round(2).tolist(),"faces",sum(r[1] for r in R),"parts",len(R),flush=True)
    if len(R)>1 and len(R)<14:
        for r in R:print("    ",*r)
    bpy.ops.wm.save_as_mainfile(filepath=D+f"m/{n}.blend")
