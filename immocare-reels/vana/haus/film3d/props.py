import bpy,sys,addon_utils
D="/tmp/claude-0/s/744028979632/scratchpad/haus/ph/";n=sys.argv[1];bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable("io_scene_gltf2");bpy.ops.import_scene.gltf(filepath=D+f"m/{n}/{n}.gltf");bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o.type!='MESH':continue
    m=o.matrix_world.copy();o.parent=None;o.matrix_world=m
for o in list(bpy.data.objects):
    if o.type!='MESH':bpy.data.objects.remove(o)
print(n,[(o.name,len(o.data.polygons)) for o in bpy.data.objects]);bpy.ops.wm.save_as_mainfile(filepath=D+f"m/{n}.blend")
