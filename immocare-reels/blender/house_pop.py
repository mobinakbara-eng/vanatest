"""3D insert: a small house pops up on a coloured set (transparent option for compositing in Remotion/ffmpeg).

  python house_pop.py OUT_DIR [--frames 1,8,16] [--width 540] [--samples 24] [--alpha]

Lighting: key (large, 45 deg) / fill (larger, weaker) / rim (from behind, light-linked away from the backdrop).
Motion: anticipation -> overshoot -> settle on the body, roof follows 4 frames later, windows light up last.
"""
import argparse, math, os
import bpy

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--frames", default="")
ap.add_argument("--width", type=int, default=540)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--alpha", action="store_true")
a = ap.parse_args()

FPS, END = 30, 48
CREAM, TEAL, INK, GOLD = "f7f6f2", "065d53", "17202e", "ffc46b"


def rgb(h):  # sRGB hex -> linear
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]


def mat(name, color, rough=.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(color)
    b.inputs["Roughness"].default_value = rough
    return m, b


def mesh(name, verts, faces, m, bevel=.04):
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    d.materials.append(m)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 4
    return o


def box(name, x, y, z, m, bevel=.04):  # origin at the bottom centre, so scaling grows from the floor
    v = [(sx * x / 2, sy * y / 2, sz * z) for sz in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh(name, v, f, m, bevel)


def key_scale(o, keys):
    for f, s in keys:
        o.scale = s
        o.keyframe_insert("scale", frame=f)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
wall, _ = mat("wall", CREAM)
roofm, _ = mat("roof", TEAL, .35)
doorm, _ = mat("door", INK)
floorm, _ = mat("floor", TEAL, .8)

body = box("body", 2, 1.7, 1.5, wall)
roof = mesh("roof", [(-1.25, -1.1, 0), (1.25, -1.1, 0), (1.25, 1.1, 0), (-1.25, 1.1, 0), (-1.25, 0, 1.05), (1.25, 0, 1.05)],
            [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], roofm, .05)
door = box("door", .42, .08, .85, doorm, .02)
door.parent, door.location = body, (0, -.86, 0)
glow = []
for i, x in enumerate((-.62, .62)):
    m, b = mat(f"win{i}", GOLD)
    b.inputs["Emission Color"].default_value = rgb(GOLD)
    s = b.inputs["Emission Strength"]
    for f, v in ((28 + 4 * i, 0), (31 + 4 * i, 5), (36 + 4 * i, 2.5)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)
    w = box(f"w{i}", .42, .08, .48, m, .02)
    w.parent, w.location = body, (x, -.86, .62)

# body: hidden, squash (anticipation), stretch past the target, settle
key_scale(body, [(1, (.001,) * 3), (4, (1.15, 1.15, .08)), (11, (.93, .93, 1.14)), (16, (1.03, 1.03, .97)), (21, (1, 1, 1))])
# roof drops on 4 frames later (follow-through) and squashes on contact
key_scale(roof, [(1, (.001,) * 3), (12, (.001,) * 3), (16, (1, 1, 1)), (21, (1.08, 1.08, .84)), (26, (1, 1, 1))])
for f, z in ((12, 3.4), (16, 3.2), (21, 1.5), (26, 1.5)):
    roof.location = (0, 0, z)
    roof.keyframe_insert("location", frame=f)

if not a.alpha:  # curved backdrop without a visible horizon
    prof = [(-9, 0)] + [(3 + 3 * math.sin(t), 3 - 3 * math.cos(t)) for t in [i * math.pi / 32 for i in range(17)]] + [(6, 14)]
    v = [(x, y, z) for y, z in prof for x in (-14, 14)]
    drop = mesh("backdrop", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], floorm, 0)
    for p in drop.data.polygons:
        p.use_smooth = True


def area(name, loc, size, power):
    l = bpy.data.lights.new(name, "AREA")
    l.size, l.energy = size, power
    o = bpy.data.objects.new(name, l)
    bpy.context.collection.objects.link(o)
    o.location = loc
    c = o.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
    return o


target = bpy.data.objects.new("target", None)
target.location = (0, 0, 1.15)
bpy.context.collection.objects.link(target)
area("key", (-4, -4.5, 5), 2.5, 950)
area("fill", (5, -4, 2.5), 5, 80)
rim = area("rim", (3, 3.5, 4.5), 1.5, 800)
only = bpy.data.collections.new("rim_receivers")
for o in (body, roof, door):
    only.objects.link(o)
rim.light_linking.receiver_collection = only

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.collection.objects.link(cam)
cam.data.lens = 50
c = cam.constraints.new("TRACK_TO")
c.target, c.track_axis, c.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
for f, ang, r in ((1, 38, 11.5), (END, 24, 10.3)):  # slow drift so the settled house never sits still
    cam.location = (r * math.sin(math.radians(ang)), -r * math.cos(math.radians(ang)), 3.4)
    cam.keyframe_insert("location", frame=f)
sc.camera = cam

w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[1].default_value = 0  # black world: only our lights count
r = sc.render
r.engine, r.fps, r.film_transparent = "CYCLES", FPS, a.alpha
r.resolution_x, r.resolution_y = a.width, a.width * 16 // 9
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA" if a.alpha else "RGB"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.device = a.samples, True, "CPU"
sc.frame_end = END
os.makedirs(a.out, exist_ok=True)
for f in ([int(x) for x in a.frames.split(",")] if a.frames else range(1, END + 1)):
    sc.frame_set(f)
    r.filepath = os.path.join(os.path.abspath(a.out), f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
