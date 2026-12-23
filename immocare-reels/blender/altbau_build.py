"""3D insert: a Berlin Altbau assembles itself bay by bay, then the windows light up. Geometry Nodes drive everything from the scene time.

  python altbau_build.py OUT_DIR [--frames 1,20,40,60] [--width 540] [--samples 24] [--threads 1] [--alpha]

One bay (wall, frame, glass, sill, cornice) is modelled once and instanced; delay = floor and distance from the corner, so the build order
is one formula. Curve = ease-out-back (about 4 % overshoot). 30 fps, 72 frames."""
import argparse, math, os
import bpy
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--frames", default=""); ap.add_argument("--width", type=int, default=540)
ap.add_argument("--samples", type=int, default=24); ap.add_argument("--threads", type=int, default=0); ap.add_argument("--alpha", action="store_true"); a = ap.parse_args()
FPS, END, FLOORS, BX, BY, BW, FH = 30, 72, 5, 5, 4, 1.5, 1.85
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = FPS; S.frame_start, S.frame_end = 1, END

def rgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
def mat(name, col, rough, bump=0, scale=40):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = t.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb(col); p.inputs["Roughness"].default_value = rough
    if bump:   # a little uneven, or it looks like plastic
        n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6; b = t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .02
        c = t.nodes.new("ShaderNodeTexCoord"); t.links.new(c.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs[0], b.inputs["Height"]); t.links.new(b.outputs[0], p.inputs["Normal"])
    return m, p
STUCCO, _ = mat("stucco", "efe9dc", .85, .35, 30); TRIM, _ = mat("trim", "fbf8f1", .6, .12, 60); FRAME, _ = mat("frame", "065d53", .35); ROOF, _ = mat("roof", "2b3440", .55, .4, 18); IRON, _ = mat("iron", "17202e", .4); GROUND, _ = mat("ground", "e9e3d6", .8, .1, 8)
GLASS, g = mat("glass", "0d1a24", .06); t = GLASS.node_tree; at = t.nodes.new("ShaderNodeAttribute"); at.attribute_type = 'INSTANCER'; at.attribute_name = "on"; g.inputs["Emission Color"].default_value = rgb("ffb45e")
mu = t.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 2.6
tc = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (9, 1, .7); no = t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.6; t.links.new(tc.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], no.inputs["Vector"])
ra = t.nodes.new("ShaderNodeMapRange"); ra.inputs["From Min"].default_value = .32; ra.inputs["From Max"].default_value = .68; ra.inputs["To Min"].default_value = .25; ra.inputs["To Max"].default_value = 1.35; t.links.new(no.outputs[0], ra.inputs[0])     # curtain folds, not a flat lamp
m2 = t.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; t.links.new(at.outputs["Fac"], m2.inputs[0]); t.links.new(ra.outputs[0], m2.inputs[1]); t.links.new(m2.outputs[0], mu.inputs[0])
t.links.new(mu.outputs[0], g.inputs["Emission Strength"])

def build(name, boxes, bevel=.012):
    """boxes: (x0,x1,y0,y1,z0,z1,material) ; front faces -y"""
    V, F, M, mats = [], [], [], []
    for x0, x1, y0, y1, z0, z1, m in boxes:
        k = len(V); V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        F += [[k + i for i in f] for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        if m not in mats: mats.append(m)
        M += [mats.index(m)] * 6
    d = bpy.data.meshes.new(name); d.from_pydata(V, [], F); [d.materials.append(m) for m in mats]; d.polygons.foreach_set("material_index", M); d.update()
    o = bpy.data.objects.new(name, d); S.collection.objects.link(o)
    if bevel: b = o.modifiers.new("b", 'BEVEL'); b.width = bevel; b.segments = 2
    return o
def bay(name, balcony=False, door=False):
    w, h, W, D = BW / 2, FH, .40, .22; z0, z1 = (.02, 1.42) if door else ((.12, 1.45) if balcony else (.45, 1.45))
    B = [(-w, -W, 0, D, 0, h, STUCCO), (W, w, 0, D, 0, h, STUCCO), (-W, W, 0, D, z1, h, STUCCO)]
    if z0 > .1: B += [(-W, W, 0, D, 0, z0, STUCCO)]
    B += [(-W, W, .13, .15, z0, z1, GLASS)]
    for x0, x1, a0, a1 in ((-W, -W + .055, z0, z1), (W - .055, W, z0, z1), (-.025, .025, z0, z1), (-W, W, z0, z0 + .055), (-W, W, z1 - .055, z1), (-W, W, z0 + (z1 - z0) * .68, z0 + (z1 - z0) * .68 + .04)): B.append((x0, x1, .09, .135, a0, a1, FRAME))
    B += [(-W - .09, -W, -.03, .0, z0 - .02, z1 + .06, TRIM), (W, W + .09, -.03, .0, z0 - .02, z1 + .06, TRIM), (-W - .15, W + .15, -.09, .0, z1 + .06, z1 + .15, TRIM)]
    if not balcony and not door: B += [(-W - .12, W + .12, -.09, .0, z0 - .07, z0 - .0, TRIM)]
    B += [(-w, w, -.05, .0, h - .07, h, TRIM)]
    if balcony:
        B += [(-W - .16, W + .16, -.42, .0, .0, .07, TRIM)] + [(x - .008, x + .008, -.40, -.384, .07, .50, IRON) for x in [-.54 + i * .09 for i in range(13)]] + [(-.56, .56, -.41, -.375, .50, .53, IRON)]
        for x in (-.55, .55): B += [(x - .012, x + .012, -.41, .0, .50, .53, IRON)] + [(x - .008, x + .008, y - .008, y + .008, .07, .50, IRON) for y in (-.3, -.2, -.1)]
    return build(name, B)
KIT = bpy.data.collections.new("kit"); S.collection.children.link(KIT)
for i, o in enumerate((bay("0_window"), bay("1_balcony", balcony=True), bay("2_door", door=True), build("3_corner", [(-.17, .07, -.07, .17, 0, FH, TRIM)] + [(-.20, .10, -.10, .20, i * FH / 4 + .03, (i + 1) * FH / 4 - .03, STUCCO) for i in range(4)]))): S.collection.objects.unlink(o); KIT.objects.link(o)
bpy.context.view_layer.layer_collection.children["kit"].exclude = True

# ---- Geometry Nodes: points carry floor / column, instances fly in
T = bpy.data.node_groups.new("build", 'GeometryNodeTree'); T.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); T.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
gi, go = T.nodes.new("NodeGroupInput"), T.nodes.new("NodeGroupOutput")
def N(k, inp=None, **kw):
    n = T.nodes.new(k); [setattr(n, x, y) for x, y in kw.items()]
    for x, y in (inp or {}).items(): T.links.new(y, n.inputs[x]) if isinstance(y, bpy.types.NodeSocket) else setattr(n.inputs[x], "default_value", y)
    return n
def M(op, x, y=0., z=0.): return N("ShaderNodeMath", {0: x, 1: y, 2: z}, operation=op).outputs[0]
def attr(n, ty='FLOAT'): q = N("GeometryNodeInputNamedAttribute", data_type=ty); q.inputs["Name"].default_value = n; return next(x for x in q.outputs if x.enabled)
time = N("GeometryNodeInputSceneTime").outputs["Frame"]
p = M('MINIMUM', M('MAXIMUM', M('DIVIDE', M('SUBTRACT', time, attr("delay")), 13.), 0.), 1.); q = M('SUBTRACT', p, 1.)
back = M('ADD', M('ADD', M('MULTIPLY', M('POWER', q, 3.), 2.05), M('MULTIPLY', M('POWER', q, 2.), 1.05)), 1.)          # ease-out-back
lift = M('MULTIPLY', M('SUBTRACT', 1., back), 2.6); shown = M('GREATER_THAN', p, .001); push = M('MULTIPLY', M('SUBTRACT', 1., back), -1.1)
ci = N("GeometryNodeCollectionInfo", {"Separate Children": True, "Reset Children": True}); ci.inputs["Collection"].default_value = KIT
sel = N("GeometryNodeInputNamedAttribute", data_type='INT'); sel.inputs["Name"].default_value = "kind"; rot = N("ShaderNodeCombineXYZ", {2: attr("rz")}).outputs[0]
on = M('MULTIPLY', M('MINIMUM', M('MAXIMUM', M('DIVIDE', M('SUBTRACT', time, attr("light")), 3.), 0.), 1.), attr("lum"))
st = N("GeometryNodeStoreNamedAttribute", {"Geometry": gi.outputs[0]}, data_type='FLOAT', domain='POINT'); st.inputs["Name"].default_value = "on"; T.links.new(on, next(x for x in st.inputs if x.name == "Value" and x.enabled))
ip = N("GeometryNodeInstanceOnPoints", {"Points": st.outputs[0], "Selection": shown, "Instance": ci.outputs[0], "Pick Instance": True, "Instance Index": next(x for x in sel.outputs if x.enabled), "Rotation": rot})
tr = N("GeometryNodeTranslateInstances", {"Instances": ip.outputs[0], "Translation": N("ShaderNodeCombineXYZ", {1: push, 2: lift}).outputs[0], "Local Space": True})
sc = N("GeometryNodeScaleInstances", {"Instances": tr.outputs[0], "Scale": N("ShaderNodeCombineXYZ", {0: M('ADD', M('MULTIPLY', back, .3), .7), 1: 1., 2: M('ADD', M('MULTIPLY', back, .3), .7)}).outputs[0]}); T.links.new(sc.outputs[0], go.inputs[0])
import random; random.seed(4); P, A = [], dict(delay=[], rz=[], light=[], lum=[], kind=[])
W2, D2 = BX * BW / 2, BY * BW / 2
for f in range(FLOORS):
    for side, nb in ((0, BX), (1, BY)):
        for i in range(nb):
            c = (i + .5) * BW; P.append((-W2 + c, -D2, f * FH) if side == 0 else (W2, -D2 + c, f * FH)); dist = (nb - 1 - i) if side == 0 else i
            A["rz"].append(0. if side == 0 else math.pi / 2); A["delay"].append(2 + f * 6.2 + dist * 1.5 + side * .8); A["light"].append(random.uniform(44, 62)); A["lum"].append(1. if random.random() < .72 else .0)
            A["kind"].append(2 if f == 0 and side == 0 and i == 2 else (1 if (side == 0 and 0 < f < 4 and i in (1, 3)) or (side == 1 and 0 < f < 4 and i == 2) else 0))
    P.append((W2, -D2, f * FH)); [A[k].append(v) for k, v in dict(rz=0., delay=3.5 + f * 6.2, light=99., lum=0., kind=3).items()]          # rusticated corner stone
d = bpy.data.meshes.new("pts"); d.from_pydata(P, [], [])
for k, v in A.items(): d.attributes.new(k, 'INT' if k == "kind" else 'FLOAT', 'POINT').data.foreach_set("value", v)
H = bpy.data.objects.new("house", d); S.collection.objects.link(H); H.modifiers.new("g", 'NODES').node_group = T

# ---- roof, comes down last ; ground
zt = FLOORS * FH; e = .28; ins = 1.15; rh = 1.5; V = [(-W2 - e, -D2 - e, 0), (W2 + e, -D2 - e, 0), (W2 + e, D2 + e, 0), (-W2 - e, D2 + e, 0), (-W2 + ins, -D2 + ins, rh), (W2 - ins, -D2 + ins, rh), (W2 - ins, D2 - ins, rh), (-W2 + ins, D2 - ins, rh)]
rm = bpy.data.meshes.new("roof"); rm.from_pydata(V, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); rm.materials.append(ROOF); R = bpy.data.objects.new("roof", rm); S.collection.objects.link(R); R.modifiers.new("b", 'BEVEL').width = .03
cor = build("cornice", [(-W2 - .24, W2 + .24, -D2 - .24, D2 + .24, 0, .16, TRIM), (-W2 - .12, W2 + .12, -D2 - .12, D2 + .12, -.10, 0, TRIM)]); core = build("core", [(-W2 + .25, W2 - .25, -D2 + .25, D2 - .25, 0, zt - .02, STUCCO)], 0)
dorm = []
for x in (-2.25, 0, 2.25): dorm.append(build("dormer", [(x - .42, x + .42, -D2 + .10, -D2 + 1.6, .16, 1.12, TRIM), (x - .28, x + .28, -D2 + .06, -D2 + .12, .30, .98, FRAME), (x - .23, x + .23, -D2 + .04, -D2 + .1, .35, .93, IRON), (x - .5, x + .5, -D2 + .0, -D2 + 1.7, 1.12, 1.2, ROOF)]))
def key(o, k, f, v): setattr(o, k, v); o.keyframe_insert(k, frame=f)
for o, t0 in [(cor, 36), (R, 39)] + [(x, 43 + i * 1.5) for i, x in enumerate(dorm)]:
    zb = zt + (.16 if o is R else .0)
    for f, z in ((t0, zb + 5), (t0 + 9, zb - .05), (t0 + 13, zb)): key(o, "location", f, (0, 0, z))
    key(o, "hide_render", 1, True); key(o, "hide_render", int(t0), False)
for f, z in ((13, .001), (43, 1.)): key(core, "scale", f, (1, 1, z))
try:
    for fc in core.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, "interpolation", 'LINEAR') for k in fc.keyframe_points]
except Exception: pass
gp = bpy.data.meshes.new("gr"); gp.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); gp.materials.append(GROUND); go_ = bpy.data.objects.new("ground", gp); S.collection.objects.link(go_)
if a.alpha: go_.is_shadow_catcher = True
# ---- light: low evening sun as key, blue sky as fill
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = rgb("8fb0cc"); bg.inputs[1].default_value = .26
su = bpy.data.lights.new("sun", 'SUN'); su.energy = 4.6; su.angle = .05; su.color = (1, .82, .62); so = bpy.data.objects.new("sun", su); S.collection.objects.link(so); so.rotation_euler = Vector((.95, .62, -.62)).to_track_quat('-Z', 'Y').to_euler()
# ---- camera: slow rise and orbit
cd = bpy.data.cameras.new("c"); cd.lens = 42; C = bpy.data.objects.new("c", cd); S.collection.objects.link(C); S.camera = C
for f in range(1, END + 1):
    u = (f - 1) / (END - 1); u = u * u * (3 - 2 * u); an = math.radians(-58 + 12 * u); r = 25.5 - 1.5 * u; C.location = (r * math.cos(an), r * math.sin(an), 3.2 + 2.2 * u); C.rotation_euler = (Vector((0, 0, 5.1)) - C.location).to_track_quat('-Z', 'Y').to_euler()
    C.keyframe_insert("location", frame=f); C.keyframe_insert("rotation_euler", frame=f)
r = S.render; r.engine = 'CYCLES'; S.cycles.samples = a.samples; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; r.resolution_x, r.resolution_y = a.width, a.width * 16 // 9; r.film_transparent = a.alpha; r.use_motion_blur = True; r.use_persistent_data = True
if a.threads: r.threads_mode = 'FIXED'; r.threads = a.threads
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'PNG'; os.makedirs(a.out, exist_ok=True)
for f in [int(x) for x in a.frames.split(",")] if a.frames else range(1, END + 1):
    fn = f"{a.out}/{f:04d}.png"
    if os.path.exists(fn): continue
    S.frame_set(f); r.filepath = fn; bpy.ops.render.render(write_still=True)
