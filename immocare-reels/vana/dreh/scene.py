"""VANA "Drehhaus": a Berlin house as a twisted puzzle, every floor turns its own way until one plan aligns it.
  python scene.py OUT_DIR [--frames 0,60] [--width 720] [--samples 20] [--part 0/1]     (needs `pip install bpy`)"""
import argparse, json, math, os, sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--frames", default=""); ap.add_argument("--width", type=int, default=720)
ap.add_argument("--samples", type=int, default=20)
ap.add_argument("--bounces", type=int, default=3); ap.add_argument("--blur", type=int, default=1)
a = ap.parse_args()


def rgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
def mix(p, q, u): return [x + (y - x) * u for x, y in zip(p, q)]


def mat(name, color, rough=.5, noise=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(color); b.inputs["Roughness"].default_value = rough
    if noise:                                       # stained plaster
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.6; n.inputs["Detail"].default_value = 7
        r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .42, .6
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = rgb(noise), rgb(color)
        c = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(c.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m, b


def mesh(name, v, f, m, bevel, parent, loc=(0, 0, 0), rz=0):
    d = bpy.data.meshes.new(name); d.from_pydata(v, [], f); d.materials.append(m)
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    if bevel:
        mod = o.modifiers.new("b", "BEVEL"); mod.width, mod.segments = bevel, 3
    o.parent, o.location, o.rotation_euler = parent, loc, (0, 0, rz)
    return o


def box(x, y, z, m, parent, loc=(0, 0, 0), rz=0, bevel=.02, ry=0):      # centred
    v = [(sx * x / 2, sy * y / 2, sz * z / 2) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh("box", v, f, m, bevel, parent, loc, rz); o.rotation_euler[1] = ry
    return o


def empty(parent=None, loc=(0, 0, 0), rz=0):
    o = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(o)
    o.parent, o.location, o.rotation_euler = parent, loc, (0, 0, rz)
    return o


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
OLD, _ = mat("old", "8a847c", .9, "4d4a49"); SLAB, _ = mat("slab", "5d5b5c", .8); HOLE, _ = mat("hole", "0c0f15", .4)
WOOD, _ = mat("wood", "7a5a3c", .8); NEW, _ = mat("new", "f7f0e2", .55); WHITE, _ = mat("white", "ffffff", .4)
TEAL, _ = mat("teal", "0a7a6c", .35); ROOFO, _ = mat("roofo", "39363a", .8, "6b4a3d"); GREEN, _ = mat("green", "2f8f5b", .7)
TRUNK, _ = mat("trunk", "6b4a30", .8); BRASS, _ = mat("brass", "d9a441", .3)
LAST, lastb = mat("last", "ffb84d"); lastb.inputs["Emission Color"].default_value = rgb("ffb13d")
GLOW = []
for k in range(4):
    m, b = mat(f"glow{k}", "ffc46b", .3); b.inputs["Emission Color"].default_value = rgb("ffb648"); GLOW.append((m, b))

W, H = 2.5, .92
floors = []
for k in range(4):
    p = empty(None, (0, 0, k * (H + .035) + .1)); floors.append(p)
    box(W - .3, W - .3, H - .02, HOLE, p, (0, 0, H / 2), bevel=0)
    for s, new in enumerate((False, False, True, True)):              # -Y, +X old | +Y, -X renovated
        side = empty(p, (0, 0, 0), math.radians(90 * s))
        wall = NEW if new else OLD
        y = -W / 2
        wh, ww, cz = (.62, .42, .47) if k else (.7, .46, .41)
        xs = (-.76, 0, .76)
        # wall as strips around the openings, so windows have real depth
        zb, zt = cz - wh / 2, cz + wh / 2
        box(W, .1, zb, wall, side, (0, y + .05, zb / 2), bevel=.008); box(W, .1, H - zt, wall, side, (0, y + .05, (H + zt) / 2), bevel=.008)
        edges = [-W / 2] + [e for x in xs for e in (x - ww / 2, x + ww / 2)] + [W / 2]
        for i in range(0, 8, 2):
            box(edges[i + 1] - edges[i], .1, wh + .01, wall, side, ((edges[i] + edges[i + 1]) / 2, y + .05, cz), bevel=.004)
        for i, x in enumerate(xs):
            door = k == 0 and i == 1
            if new:
                box(ww, .02, wh, TEAL if door else GLOW[k][0], side, (x, y + .07, cz), bevel=0)
                if door: box(.05, .05, .05, BRASS, side, (x + .13, y + .04, cz - .03), bevel=.02)
                else:
                    box(.03, .03, wh, WHITE, side, (x, y + .05, cz), bevel=0); box(ww, .024, .03, WHITE, side, (x, y + .05, cz + .1), bevel=0)
                    if k: box(ww + .12, .12, .05, WHITE, side, (x, y - .02, zb - .02))
                for dx in (-1, 1): box(.045, .05, wh + .08, WHITE, side, (x + dx * (ww / 2 + .02), y, cz), bevel=.008)
                box(ww + .14, .07, .06, WHITE, side, (x, y - .01, zt + .03), bevel=.01)
            else:
                lit = k == 2 and s == 1 and i == 1
                box(ww, .02, wh, LAST if lit else HOLE, side, (x, y + .09, cz), bevel=0)
                if not lit and (k + i + s) % 3 != 1:
                    for q, (dz, r) in enumerate(((.12, .22), (-.1, -.16))):
                        box(ww + .16, .035, .11, WOOD, side, (x, y - .01 - .02 * q, cz + dz), bevel=.008, ry=r)
                elif not lit: box(.025, .03, wh, SLAB, side, (x, y + .06, cz), bevel=0, ry=.12)
        # cornice at the top of every floor
        box(W + .14, .12, .07, TEAL if new else SLAB, side, (0, y, H - .02), bevel=.015)
top = empty(floors[3], (0, 0, H))
e, z = W / 2 + .12, 1.05
for s in range(4):                                                    # hipped roof, one wedge per side
    q = empty(top, (0, 0, .02), math.radians(90 * s)); t = .3
    mesh("roof", [(-e, -e, 0), (e, -e, 0), (t, -t, z), (-t, -t, z), (0, 0, 0), (0, 0, z)], [(0, 1, 2, 3), (1, 4, 5, 2), (4, 0, 3, 5), (3, 2, 5), (1, 0, 4)],
         TEAL if s > 1 else ROOFO, .02, q)
    dm = NEW if s > 1 else OLD
    box(.62, .55, .55, dm, q, (0, -.95, .33)); box(.34, .02, .34, GLOW[3][0] if s > 1 else HOLE, q, (0, -1.235, .34), bevel=0)
    box(.74, .66, .07, WHITE if s > 1 else SLAB, q, (0, -.96, .63))
box(.26, .26, .7, SLAB, top, (.35, .3, 1.15))
base = empty(); mesh("plinth", [(2.35 * math.cos(i * math.pi / 32), 2.35 * math.sin(i * math.pi / 32), zz) for zz in (-.12, .06) for i in range(64)],
     [tuple(range(63, -1, -1)), tuple(range(64, 128))] + [(i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i) for i in range(64)], SLAB, .03, base)
trees = []
for x, y, s in ((-1.75, -1.0, .8), (1.0, -1.85, .62), (1.95, -.55, .5)):
    p = empty(None, (x, y, .05)); trees.append((p, s)); box(.1, .1, .8, TRUNK, p, (0, 0, .4))
    d = bpy.data.meshes.new("ico"); import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.5); bm.to_mesh(d); bm.free(); d.materials.append(GREEN)
    o = bpy.data.objects.new("crown", d); bpy.context.collection.objects.link(o); o.parent, o.location = p, (0, 0, 1.05)

BACK, backb = mat("back", "0b2438", .9)
prof = [(-14, 0)] + [(5 + 4 * math.sin(t), 4 - 4 * math.cos(t)) for t in [i * math.pi / 40 for i in range(21)]] + [(9, 26)]
d = mesh("drop", [(x, y, zz - .12) for y, zz in prof for x in (-24, 24)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], BACK, 0, None, rz=math.radians(30))
for p in d.data.polygons: p.use_smooth = True

target = empty(None, (0, 0, 2.45))
def area(loc, size, col):
    l = bpy.data.lights.new("l", "AREA"); l.size, l.color = size, rgb(col)[:3]
    o = bpy.data.objects.new("l", l); bpy.context.collection.objects.link(o); o.location = loc
    c = o.constraints.new("TRACK_TO"); c.target, c.track_axis, c.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
    return o
keyn, keyd = area((-5, -6, 8), 3, "8fb4ff"), area((-4.5, -7, 8), 3, "ffdfb0")
fill, rim = area((8, -4, 4), 6, "a8c8ff"), area((5, 6, 8), 2.5, "9fd0ff")
only = bpy.data.collections.new("rimonly")
for o in bpy.data.objects:
    if o.type == "MESH" and o.name != d.name: only.objects.link(o)
rim.light_linking.receiver_collection = only

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam)
cam.data.lens, cam.data.sensor_fit, cam.data.sensor_width = 50, "HORIZONTAL", 36
cam.data.shift_y = .16                                              # house low in frame, titles above
c = cam.constraints.new("TRACK_TO"); c.target, c.track_axis, c.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
sc.camera = cam
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]

r = sc.render
r.engine, r.fps, r.resolution_x, r.resolution_y = "CYCLES", T.FPS, a.width, a.width * 16 // 9
r.image_settings.file_format = "PNG"; r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .45
sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
cy = sc.cycles; cy.samples, cy.use_denoising, cy.device, cy.max_bounces = a.samples, True, "CPU", a.bounces
cy.use_adaptive_sampling, cy.adaptive_threshold = True, .05
sc.frame_end = T.N

SHIFT = [(0, 0), (.16, -.06), (-.17, .05), (.12, .1)]
for f in range(-1, T.N + 1):                                         # real keyframes, so Cycles gets motion blur
    t = f / T.FPS
    for k, o in enumerate(floors):
        o.rotation_euler[2] = math.radians(T.angle(k, t)); o.keyframe_insert("rotation_euler", index=2, frame=f)
        hit = t - T.SNAP[k] - T.LAND
        o.location[2] = k * (H + .035) + .1 + (.09 * math.sin(math.pi * T.clamp((t - T.SNAP[k]) / T.LAND)) if hit < 0 else 0)
        off = (1 - T.smooth((t - T.SNAP[k]) / T.LAND)) + T.smooth((t - T.LOOP) / .35)          # crooked stack
        o.location[0], o.location[1] = SHIFT[k][0] * off, SHIFT[k][1] * off
        o.keyframe_insert("location", frame=f)
    ang = math.radians(38 - 7 * math.sin(math.pi * T.clamp(t / T.DUR))); dist = 10.4 - .7 * math.sin(math.pi * T.clamp(t / T.DUR)) ** 2
    cam.location = (dist * math.sin(ang), -dist * math.cos(ang), 4.6); cam.keyframe_insert("location", frame=f)
    for i, (p, s) in enumerate(trees):
        v = max(.001, s * T.spring(t - T.REVEAL - .08 * i) * (1 - T.smooth((t - T.LOOP) / .2)))
        p.scale = (v, v, v); p.keyframe_insert("scale", frame=f)

os.makedirs(a.out, exist_ok=True); proj = {}
for f in ([int(x) for x in a.frames.split(",")] if a.frames else range(T.N)):
    sc.frame_set(f); t = f / T.FPS; u = T.day(t)
    for k in range(4): 
        g = T.glow(k, t); GLOW[k][1].inputs["Emission Strength"].default_value = g
        GLOW[k][1].inputs["Base Color"].default_value = mix(rgb("10151d"), rgb("e8a03a"), min(1, g / 1.5))
    lw = T.last_window(t); lastb.inputs["Emission Strength"].default_value = lw * 1.3
    lastb.inputs["Base Color"].default_value = mix(rgb("0c0f15"), rgb("ff9d2e"), min(1, lw / 3))
    backb.inputs["Base Color"].default_value = mix(rgb("12344f"), rgb("0b8a79"), u)
    keyn.data.energy, keyd.data.energy = 2300 * (1 - u) + 100, 1650 * u
    fill.data.energy, rim.data.energy = 420 + 280 * u, 1500
    bg.inputs[0].default_value, bg.inputs[1].default_value = mix(rgb("29507a"), rgb("dff3ee"), u), .25 + .3 * u
    bpy.context.view_layer.update()
    proj[f] = [[*world_to_camera_view(sc, cam, Vector((0, 0, k * (H + .035) + .55)))[:2]] for k in range(4)]
    path = os.path.join(os.path.abspath(a.out), f"f_{f:04d}.png")
    if not a.frames and (os.path.exists(path) or T.skip(f)): continue
    r.use_motion_blur = bool(a.blur) and T.fast(f); r.filepath = path; bpy.ops.render.render(write_still=True)
json.dump(proj, open(os.path.join(a.out, "proj.json"), "w"))
