"""Storyloom v4 Wi-Fi: ONE room geography in Blender (proof only).

TX/router always left, person centre, RX always right -- in home, MIT lab,
Carnegie lab, protocol space and back home. The 3D assets (router, signal
paths, CSI bars, procedural skeleton) live INSIDE this geography; they
never replace it. Camera is locked in every shot except the four declared
moves of the motivation manifest:
  1. S02 follow wavefront TX->surfaces->RX (bounces)
  2. S03 detail push onto CSI bars (CSI)
  3. S05 lateral track locked to walking person (walking)
  4. S10 detail push to gateway toggle (Check)
No orbit, no crop-faked movement, no modulo/parity/ping-pong: every
animated quantity is a deterministic function of a named storyboard event
time. Run by make_v4.py via: blender -b --python blender_scene.py -- OUTDIR FPS W H
"""
import bpy, math, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUTDIR, FPS, W, H = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
DUR = 73.041

# ---------- clean ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 8
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, int(DUR * FPS)
if len(argv) > 5 and argv[5].startswith("range:"):
    _a, _b = argv[5][6:].split(":")
    scene.frame_start, scene.frame_end = int(_a), int(_b)
scene.render.filepath = OUTDIR + "/f_"
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = -0.35
world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.015, 0.02, 0.035, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.9

def mat(name, color, rough=0.75, emit=None, emit_s=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Alpha"].default_value = alpha
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1)
        bsdf.inputs["Emission Strength"].default_value = emit_s
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m

M = {
    "wall": mat("wall", (0.11, 0.14, 0.20)), "wall_lab": mat("wall_lab", (0.07, 0.10, 0.14)),
    "floor": mat("floor", (0.20, 0.14, 0.10), 0.9), "floor_lab": mat("floor_lab", (0.09, 0.11, 0.13), 0.6),
    "dark": mat("dark", (0.03, 0.035, 0.05), 0.5), "plastic": mat("plastic", (0.75, 0.78, 0.82), 0.45),
    "router": mat("router", (0.05, 0.06, 0.09), 0.35), "sofa": mat("sofa", (0.20, 0.16, 0.28), 0.95),
    "wood": mat("wood", (0.24, 0.15, 0.09), 0.85), "skin": mat("skin", (0.72, 0.52, 0.40), 0.8),
    "shirt": mat("shirt", (0.06, 0.28, 0.36), 0.9), "pants": mat("pants", (0.08, 0.09, 0.16), 0.9),
    "accent": mat("accent", (0.85, 0.45, 0.10), 0.4, (0.85, 0.45, 0.10), 1.6),
    "signal": mat("signal", (0.15, 0.75, 0.85), 0.3, (0.15, 0.75, 0.85), 2.2),
    "signal_dim": mat("signal_dim", (0.10, 0.35, 0.45), 0.4, (0.10, 0.35, 0.45), 0.7),
    "bone": mat("bone", (0.92, 0.90, 0.82), 0.5, (0.9, 0.85, 0.7), 0.35),
    "joint": mat("joint", (0.95, 0.55, 0.15), 0.4, (0.95, 0.55, 0.15), 1.8),
    "paper": mat("paper", (0.88, 0.86, 0.80), 0.9), "red": mat("red", (0.7, 0.08, 0.06), 0.5),
    "green": mat("green", (0.1, 0.75, 0.35), 0.4, (0.1, 0.75, 0.35), 1.4),
    "glass": mat("glass", (0.4, 0.7, 0.85), 0.15, alpha=0.35),
    "field": mat("field", (0.15, 0.75, 0.85), 0.3, (0.15, 0.80, 0.90), 2.0, alpha=0.62),
}

def box(name, loc, scale, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    o.data.materials.append(material); return o

def cyl(name, loc, radius, depth, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=radius, depth=depth, rotation=rot, vertices=20)
    o = bpy.context.object; o.name = name; o.data.materials.append(material); return o

def sph(name, loc, radius, material, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, radius=radius, segments=24, ring_count=16)
    o = bpy.context.object; o.name = name; o.scale = scale
    o.data.materials.append(material); return o

def torus(name, loc, major, minor, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=major, minor_radius=minor,
                                     major_segments=48, minor_segments=10, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(material); return o

def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); o.location = loc
    scene.collection.objects.link(o); return o

def parent(child, par):
    child.parent = par

def seg(name, a, b, radius, material):
    """Cylinder between two points (bone / path segment), repositioned per frame if needed."""
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2; d = b - a
    o = cyl(name, tuple(mid), radius, max(d.length, 0.001), material)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o

def set_seg(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2
    o.scale = (1, 1, max(d.length, 0.001) / o.dimensions.z if o.dimensions.z else 1)
    o.rotation_mode = "QUATERNION"
    if d.length > 1e-6:
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())

# ---------- room geography (never flips) ----------
room = empty("ROOM")
floor = box("floor", (0, -0.6, -0.05), (3.6, 3.6, 0.05), M["floor"]); parent(floor, room)
back = box("back_wall", (0, 2.3, 3.1), (3.6, 0.08, 3.3), M["wall"]); parent(back, room)
left_w = box("left_wall", (-3.35, -0.4, 2.6), (0.08, 3.4, 2.8), M["wall"]); parent(left_w, room)
right_w = box("right_wall", (3.35, -0.4, 2.6), (0.08, 3.4, 2.8), M["wall"]); parent(right_w, room)
# floor boards (mechanism floor reflections read on a real surface)
for i in range(7):
    b = box(f"board{i}", (-3 + i, -0.6, 0.005), (0.495, 3.55, 0.006), M["wood"]); parent(b, room)
# sofa (furniture reflector) right-back, door right, rug centre, lamp left-back
sofa = empty("SOFA", (1.55, 1.55, 0)); parent(sofa, room)
for nm, loc, sc in [("sofa_base", (0, 0, 0.32), (0.95, 0.42, 0.32)),
                    ("sofa_back", (0, 0.38, 0.72), (0.95, 0.14, 0.55)),
                    ("sofa_arm_l", (-0.95, 0, 0.55), (0.14, 0.42, 0.5)),
                    ("sofa_arm_r", (0.95, 0, 0.55), (0.14, 0.42, 0.5))]:
    o = box(nm, loc, sc, M["sofa"]); parent(o, sofa)
door = box("door", (3.22, 0.9, 1.15), (0.06, 0.55, 1.15), M["wood"]); parent(door, room)
knob = sph("knob", (3.12, 0.55, 1.05), 0.05, M["accent"]); parent(knob, room)
rug = box("rug", (0, 0.25, 0.012), (1.35, 0.75, 0.012), mat("rug", (0.18, 0.12, 0.17), 1.0)); parent(rug, room)
shelf = box("shelf", (-1.55, 0.55, 0.92), (0.62, 0.4, 0.04), M["wood"]); parent(shelf, room)
table = box("side_table", (1.75, 0.35, 0.45), (0.4, 0.35, 0.45), M["wood"]); parent(table, room)
# lab dressing: floor grid lines + back panel seams (same room, dressing changes)
lab_grid = []
for i in range(7):
    g = box(f"labgrid{i}", (-3 + i, -0.6, 0.02), (0.015, 3.55, 0.008), M["signal_dim"])
    parent(g, room); lab_grid.append(g)

# ---------- router (TX, left) ----------
router = empty("ROUTER", (-1.55, 0.55, 1.02)); parent(router, room)
rb = box("router_body", (0, 0, 0.09), (0.48, 0.32, 0.10), M["router"]); parent(rb, router)
for i, dx in enumerate((-0.3, 0.0, 0.3)):
    a = cyl(f"antenna{i}", (dx, 0.22, 0.42), 0.022, 0.55, M["dark"], (math.radians(12), 0, math.radians(-8 + 8 * i)))
    parent(a, router)
leds = []
for i in range(4):
    led_mat = mat(f"led{i}", (0.1, 0.8, 0.4), 0.4, (0.1, 0.8, 0.4), 2.0)
    led = sph(f"led{i}", (-0.24 + 0.16 * i, -0.31, 0.09), 0.028, led_mat)
    parent(led, router); leds.append(led_mat)
# plain front face: explicitly NO lens, NO mic grille (negations by absence)
face = box("router_face_plain", (0, -0.305, 0.09), (0.40, 0.008, 0.075), M["plastic"]); parent(face, router)
# gateway toggle plate (revealed on Check, grows from router front)
toggle = empty("TOGGLE", (-1.55, 0.18, 1.55)); parent(toggle, room)
tp = box("toggle_plate", (0, 0, 0), (0.72, 0.03, 0.44), M["dark"]); parent(tp, toggle)
track = box("toggle_track", (0.14, -0.04, -0.10), (0.34, 0.02, 0.12), M["green"]); parent(track, toggle)
knob_t = sph("toggle_knob", (0.38, -0.07, -0.10), 0.11, M["plastic"]); parent(knob_t, toggle)
cursor = sph("cursor_hover", (0.42, -0.16, -0.22), 0.05, M["accent"]); parent(cursor, toggle)

# ---------- receiver (RX, right) + phone ----------
receiver = empty("RECEIVER", (1.55, 0.55, 0.98)); parent(receiver, room)
rc = box("receiver_body", (0, 0, 0.08), (0.42, 0.29, 0.09), M["plastic"]); parent(rc, receiver)
ra = cyl("receiver_antenna", (0.22, 0.18, 0.38), 0.02, 0.5, M["dark"], (math.radians(10), 0, math.radians(-10)))
parent(ra, receiver)
chip = box("receiver_chip", (0, -0.05, 0.20), (0.16, 0.16, 0.025), M["dark"]); parent(chip, receiver)
phone = empty("PHONE", (1.45, -0.10, 1.02)); parent(phone, room)
ph = box("phone_body", (0, 0, 0), (0.20, 0.03, 0.40), M["dark"], (math.radians(-18), 0, 0)); parent(ph, phone)
screen_mat = mat("phone_screen", (0.05, 0.08, 0.12), 0.3, (0.2, 0.6, 0.9), 0.15)
scr = box("phone_screen", (0, -0.035, 0.01), (0.17, 0.008, 0.36), screen_mat, (math.radians(-18), 0, 0))
parent(scr, phone)

# ---------- person (articulated, centre) ----------
person = empty("PERSON", (0, 0.2, 0)); parent(person, room)
torso = cyl("torso", (0, 0, 1.18), 0.21, 0.72, M["shirt"]); torso.scale = (1.25, 0.75, 1); parent(torso, person)
head = sph("head", (0, 0, 1.78), 0.17, M["skin"]); parent(head, person)
hips = sph("hips", (0, 0, 0.86), 0.20, M["pants"], (1.2, 0.8, 0.8)); parent(hips, person)
limbs = {}
for side, sx in (("l", -1), ("r", 1)):
    ua = cyl(f"upperarm_{side}", (sx * 0.34, 0, 1.28), 0.065, 0.42, M["shirt"]); parent(ua, person)
    fa = cyl(f"forearm_{side}", (sx * 0.38, 0, 0.92), 0.055, 0.38, M["skin"]); parent(fa, person)
    th = cyl(f"thigh_{side}", (sx * 0.13, 0, 0.60), 0.085, 0.5, M["pants"]); parent(th, person)
    sh = cyl(f"shin_{side}", (sx * 0.13, 0, 0.22), 0.065, 0.44, M["pants"]); parent(sh, person)
    ft = box(f"foot_{side}", (sx * 0.13, -0.07, 0.035), (0.07, 0.14, 0.035), M["dark"]); parent(ft, person)
    limbs[side] = (ua, fa, th, sh, ft)
# 24 body regions: small emissive discs on torso/limbs/head (counted on body)
region_mats, regions = [], []
region_spots = []
for row, z in enumerate((1.62, 1.42, 1.22, 1.02)):
    for col, dx in enumerate((-0.18, -0.06, 0.06, 0.18)):
        region_spots.append((dx, -0.17, z))
region_spots += [(-0.34, -0.06, 1.35), (0.34, -0.06, 1.35), (-0.38, -0.05, 0.95), (0.38, -0.05, 0.95),
                 (-0.13, -0.09, 0.62), (0.13, -0.09, 0.62), (0, -0.16, 1.80), (0, -0.18, 0.86)]
assert len(region_spots) == 24
for i, loc in enumerate(region_spots):
    rm = mat(f"region{i}", (0.15, 0.4, 0.5), 0.4, (0.2, 0.85, 0.95), 0.05)
    r = sph(f"region{i}", loc, 0.072, rm); parent(r, person)
    region_mats.append(rm); regions.append(r)

# ---------- skeleton (procedural, reconstruction canvas right) ----------
skel = empty("SKELETON", (1.55, 0.45, 0)); parent(skel, room)
canvas = box("recon_canvas", (0, 0.35, 1.05), (0.62, 0.04, 1.12), mat("canvas", (0.04, 0.07, 0.11), 0.6))
parent(canvas, skel)
JOINTS = {  # name: (x, z) rest pose, walk animated in code
    "head": (0, 1.78), "neck": (0, 1.55), "chest": (0, 1.30), "pelvis": (0, 0.92),
    "sh_l": (-0.30, 1.48), "sh_r": (0.30, 1.48), "el_l": (-0.42, 1.16), "el_r": (0.42, 1.16),
    "ha_l": (-0.46, 0.86), "ha_r": (0.46, 0.86),
    "hip_l": (-0.14, 0.90), "hip_r": (0.14, 0.90), "knee_l": (-0.16, 0.50), "knee_r": (0.16, 0.50),
    "foot_l": (-0.16, 0.06), "foot_r": (0.16, 0.06)}
BONES = [("head", "neck"), ("neck", "chest"), ("chest", "pelvis"), ("neck", "sh_l"), ("neck", "sh_r"),
         ("sh_l", "el_l"), ("el_l", "ha_l"), ("sh_r", "el_r"), ("el_r", "ha_r"),
         ("pelvis", "hip_l"), ("pelvis", "hip_r"), ("hip_l", "knee_l"), ("knee_l", "foot_l"),
         ("hip_r", "knee_r"), ("knee_r", "foot_r")]
joint_objs, bone_objs = {}, []
for jn, (jx, jz) in JOINTS.items():
    j = sph(f"joint_{jn}", (jx, 0, jz), 0.072, M["joint"]); parent(j, skel); joint_objs[jn] = j
for i, (a, b) in enumerate(BONES):
    bo = seg(f"bone{i}", (JOINTS[a][0], 0, JOINTS[a][1]), (JOINTS[b][0], 0, JOINTS[b][1]), 0.046, M["bone"])
    parent(bo, skel); bone_objs.append((bo, a, b))

# ---------- lab rig / arrays / wall / inset ----------
rig = empty("LAB_RIG", (-1.55, 0.55, 0.95)); parent(rig, room)
rigb = box("rig_body", (0, 0, 0.12), (0.5, 0.38, 0.14), M["dark"]); parent(rigb, rig)
for i in range(4):
    a = cyl(f"rig_ant{i}", (-0.36 + 0.24 * i, 0.25, 0.55), 0.018, 0.7, M["plastic"],
            (math.radians(8), 0, math.radians(-6 + 4 * i))); parent(a, rig)
tx_units, rx_units, tx_mats, rx_mats = [], [], [], []
for i in range(3):
    tm = mat(f"tx{i}", (0.1, 0.3, 0.4), 0.4, (0.15, 0.75, 0.85), 0.1)
    u = box(f"tx_unit{i}", (-1.55, 0.5, 0.55 + 0.62 * i), (0.30, 0.24, 0.16), tm); parent(u, room)
    tx_units.append(u); tx_mats.append(tm)
    rm = mat(f"rx{i}", (0.35, 0.2, 0.08), 0.4, (0.9, 0.5, 0.15), 0.1)
    u2 = box(f"rx_unit{i}", (1.55, 0.5, 0.55 + 0.62 * i), (0.30, 0.24, 0.16), rm); parent(u2, room)
    rx_units.append(u2); rx_mats.append(rm)
wall_panel = empty("WALL_PANEL", (-2.4, -0.55, 1.25)); parent(wall_panel, room)
wp = box("wall_slab", (0, 0, 0), (0.62, 0.07, 1.32),
         mat("wallpanel", (0.42, 0.36, 0.30), 0.95)); parent(wp, wall_panel)
for i, dx in enumerate((-0.52, 0.0, 0.52)):
    trim = box(f"wall_trim{i}", (dx, -0.085, 0), (0.035, 0.02, 1.32), M["wood"])
    parent(trim, wall_panel)
inset = empty("LAB_INSET", (1.30, 1.15, 2.35)); parent(inset, room)
inset_frame = box("inset_frame", (0, 0, 0), (0.85, 0.05, 0.62), M["signal_dim"]); parent(inset_frame, inset)
inset_skel = sph("inset_skel_head", (0, -0.08, 0.28), 0.09, M["bone"]); parent(inset_skel, inset)
inset_body = cyl("inset_skel_body", (0, -0.08, -0.08), 0.035, 0.62, M["bone"]); parent(inset_body, inset)
prereqs = []
for i in range(3):
    p = box(f"prereq{i}", (-1.15, 0.05, 2.05 - 0.42 * i), (0.62, 0.04, 0.17),
            mat(f"prereq_m{i}", (0.16, 0.14, 0.10), 0.8, (0.85, 0.6, 0.2), 0.25))
    parent(p, room); prereqs.append(p)
    plug = cyl(f"prereq_plug{i}", (-0.42, 0.05, 2.05 - 0.42 * i), 0.045, 0.22, M["accent"],
               (0, math.radians(90), 0)); parent(plug, room); prereqs.append(plug)

# ---------- document plate / packets / timeline / camera object ----------
plate = empty("PLATE", (0, 0.80, 2.35)); parent(plate, room)
pl = box("doc_plate", (0, 0, 0), (0.95, 0.05, 0.68), M["paper"]); parent(pl, plate)
seal = cyl("seal", (0.55, -0.06, -0.35), 0.17, 0.04, M["red"], (math.radians(90), 0, 0)); parent(seal, plate)
for i in range(4):
    ln = box(f"doc_line{i}", (-0.15, -0.04, 0.38 - 0.2 * i), (0.62, 0.012, 0.035), M["dark"])
    parent(ln, plate)
packets = []
for i in range(3):
    pk = box(f"packet{i}", (0, 0.2, 1.3), (0.16, 0.10, 0.11), M["signal"]); parent(pk, room); packets.append(pk)
timeline = empty("TIMELINE", (0, 2.05, 2.72)); parent(timeline, room)
tl_bar = box("tl_bar", (0, 0, 0), (2.3, 0.04, 0.05), M["signal_dim"]); parent(tl_bar, timeline)
tl_marks = []
for i in range(12):
    mk = box(f"tl_mark{i}", (-2.1 + 0.38 * i, -0.05, 0.14 if i % 3 == 0 else -0.14),
             (0.07, 0.03, 0.11), M["accent"] if i % 3 == 1 else M["signal"])
    parent(mk, timeline); tl_marks.append(mk)
cam_obj = empty("CAMERA_OBJ", (-2.45, -0.35, 2.45)); parent(cam_obj, room)
cb = box("camera_body", (0, 0, 0), (0.22, 0.3, 0.16), M["dark"]); parent(cb, cam_obj)
lens = cyl("camera_lens", (0, -0.2, 0), 0.09, 0.14, M["glass"], (math.radians(90), 0, 0)); parent(lens, cam_obj)
room_glow = []
for nm, loc, sc in [("glow_top", (0, 2.15, 3.18), (2.95, 0.05, 0.06)),
                    ("glow_l", (-2.95, 2.15, 1.60), (0.06, 0.05, 1.58)),
                    ("glow_r", (2.95, 2.15, 1.60), (0.06, 0.05, 1.58)),
                    ("glow_floor", (0, -1.35, 0.04), (2.95, 0.05, 0.04))]:
    g = box(nm, loc, sc, M["signal"]); parent(g, room); room_glow.append(g)

# ---------- CSI bars ----------
csi = empty("CSI", (0, -0.55, 0.42)); parent(csi, room)
csi_base = box("csi_base", (0, 0.1, -0.06), (1.95, 0.3, 0.05), M["dark"]); parent(csi_base, csi)
bars, bar_mats = [], []
for i in range(18):
    bm = mat(f"bar{i}", (0.05, 0.35, 0.5), 0.35, (0.10, 0.65, 0.85), 0.9)
    bar = box(f"csi_bar{i}", (-1.7 + 0.2 * i, 0, 0.25), (0.085, 0.085, 0.25), bm)
    parent(bar, csi); bars.append(bar); bar_mats.append(bm)
thresh = box("csi_threshold", (0, -0.02, 0.62), (1.55, 0.015, 0.015), M["accent"]); parent(thresh, csi)

# ---------- wavefront rings + paths + pulse ----------
rings = [torus(f"ring{i}", (-1.55, 0.55, 1.15), 0.4, 0.022, M["field"],
               (math.radians(90), 0, 0)) for i in range(5)]
for r in rings: parent(r, room)
# multipath segments: TX->surface->RX for wall/sofa/floor/person
SURFACES = {"wall": (-3.25, 1.4, 1.9), "sofa": (1.55, 1.5, 0.85),
            "floor": (0.2, -0.6, 0.05), "person": (0.0, 0.2, 1.25)}
TX_P, RX_P = (-1.55, 0.55, 1.25), (1.55, 0.55, 1.15)
path_segs = {}
for sname, sp in SURFACES.items():
    s1 = seg(f"path_{sname}_in", TX_P, sp, 0.036, M["signal"]); parent(s1, room)
    s2 = seg(f"path_{sname}_out", sp, RX_P, 0.036, M["signal"]); parent(s2, room)
    hit = sph(f"hit_{sname}", sp, 0.06, M["accent"]); parent(hit, room)
    path_segs[sname] = (s1, s2, hit)
direct = seg("path_direct", TX_P, RX_P, 0.02, M["signal_dim"]); parent(direct, room)
pulse = sph("pulse", TX_P, 0.12, M["accent"]); parent(pulse, room)
pulse2 = sph("pulse2", TX_P, 0.10, M["signal"]); parent(pulse2, room)
pulse3 = sph("pulse3", TX_P, 0.10, M["accent"]); parent(pulse3, room)

# ---------- lights ----------
def light(name, loc, energy, color=(1, 1, 1), size=3.0):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = color; ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size, size
    o = bpy.data.objects.new(name, ld); o.location = loc
    o.rotation_euler = (math.radians(55), 0, 0)
    scene.collection.objects.link(o); return o
light("key", (-2.5, -4.5, 5.5), 850, (1.0, 0.95, 0.88), 5)
light("fill", (3.5, -4.0, 3.0), 340, (0.75, 0.85, 1.0), 4)
light("top", (0, 0.5, 5.2), 450, (0.9, 0.95, 1.0), 6)

cam_data = bpy.data.cameras.new("CAM"); cam_data.lens = 26
cam = bpy.data.objects.new("CAM", cam_data); scene.collection.objects.link(cam); scene.camera = cam

# ---------- choreography: deterministic functions of storyboard event times ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def seg_t(t, a, b): return smooth((t - a) / (b - a)) if b > a else (1.0 if t >= a else 0.0)
def lerp(a, b, k): return a + (b - a) * k
def lerp3(a, b, k): return tuple(lerp(a[i], b[i], k) for i in range(3))
def vis(o, on): o.hide_render = not on; o.hide_viewport = not on
def vis_tree(o, on):
    vis(o, on)
    for c in o.children: vis_tree(c, on)

SHOTS = [(0.0, "S01"), (5.843, "S02"), (9.469, "S03"), (15.763, "S04"), (27.39, "S05"),
         (33.73, "S06"), (36.05, "S07"), (42.173, "S08"), (49.30, "S09"), (59.048, "S10")]
def shot_at(t):
    s = "S01"
    for a, name in SHOTS:
        if t >= a: s = name
    return s

def person_state(t):
    """(x, y, z_base, walk_phase, walking, seated, present) from storyboard."""
    if t < 2.14: return (-0.18, 0.2, 0, 0, False, False, True)
    if t < 5.843:  # one step on 'moving'
        k = seg_t(t, 2.14, 2.9); return (lerp(-0.18, 0.12, k), 0.2, 0, k * math.pi, k < 1, False, True)
    if t < 15.763: return (0.12, 0.2, 0, 0, False, False, True)
    if t < 18.109:  # walk through room
        k = (t - 15.763) / 2.346; return (lerp(-1.0, 0.95, smooth(k)), 0.2, 0, k * math.pi * 4, True, False, True)
    if t < 20.755: return (0.0, 0.2, 0, 0, False, False, True)  # breathing still (recentred by cut staging)
    if t < 23.83:  # step again -> alert
        k = seg_t(t, 20.755, 23.38); return (lerp(0.0, 0.55, k), 0.2, 0, k * math.pi * 2, k < 1, False, True)
    if t < 27.39: return (0.0, 0.2, 0, 0, False, False, True)
    if t < 36.05:  # MIT lab walk, continuous through wall test
        k = (t - 27.39) / 8.66; return (lerp(-1.05, 0.75, k), 0.25, 0, k * math.pi * 8, True, False, True)
    if t < 59.048: return (0.0, 0.2, 0, 0, False, False, True)
    if t < 60.62: return (1.55, 1.25, -0.42, 0, False, True, True)   # wellness resting on sofa
    if t < 61.30:  # security entry
        k = seg_t(t, 60.62, 61.30); return (lerp(2.9, 0.4, k), lerp(0.9, 0.2, k), 0, k * math.pi * 2, True, False, True)
    if t < 63.0: return (0.0, 0.2, 0, 0, False, False, False)        # occupancy: empty room
    return (0.0, 0.2, 0, 0, False, False, True)

def csi_height(i, t, px, walking, breathing):
    base = 0.30 + 0.16 * math.sin(i * 1.7) + 0.10 * math.cos(i * 0.9)
    if walking: base += 0.20 * math.sin(i * 0.8 + px * 6.0)
    if breathing: base += 0.065 * math.sin((t - 19.409) * 2 * math.pi / 2.6 + i * 0.15)
    return max(0.06, base)

def apply(t):
    shot = shot_at(t)
    px, py, pz, phase, walking, seated, present = person_state(t)
    lab = shot in ("S05", "S06", "S07")
    # room dressing
    floor.data.materials[0] = M["floor_lab"] if lab else M["floor"]
    back.data.materials[0] = M["wall_lab"] if lab else M["wall"]
    for g in lab_grid: vis(g, lab)
    vis_tree(sofa, not lab); vis(door, not lab); vis(knob, not lab); vis(rug, not lab)
    vis(shelf, shot not in ("S05", "S06", "S07")); vis(table, not lab)
    # devices by shot (geography fixed)
    vis_tree(router, shot not in ("S05", "S06", "S07"))
    vis_tree(receiver, shot not in ("S05", "S06", "S07", "S09") or shot == "S09")
    vis_tree(rig, shot in ("S05", "S06"))
    for u in tx_units + rx_units: vis(u, shot == "S07")
    vis_tree(phone, shot in ("S04", "S10"))
    vis_tree(wall_panel, shot == "S06")
    if shot == "S06":  # wall slides in front of person on 'wall' (no cut);
        # person keeps walking behind it, skeleton stays visible right
        wall_panel.location.x = lerp(-2.4, 0.55, seg_t(t, 33.73, 34.54))
    vis_tree(skel, shot in ("S05", "S06"))
    vis_tree(inset, shot == "S08" and t < 44.2)
    if shot == "S08":  # lab inset shrinks then vanishes (caveat)
        k = seg_t(t, 42.173, 44.2); inset.scale = (lerp(1.5, 0.55, k),) * 3
    for i, p in enumerate(prereqs):
        vis(p, 44.75 + (i // 2) * 0.75 <= t < 47.23)
    vis_tree(plate, shot == "S09")
    if shot == "S09":
        k = seg_t(t, 49.30, 52.02); plate.scale = (lerp(0.25, 1.0, k),) * 3
        seal.scale = (seg_t(t, 52.02, 52.35),) * 3
    vis_tree(timeline, 62.42 <= t < 67.8)
    for i, mk in enumerate(tl_marks):
        vis(mk, t >= 62.42 + i * 0.12 and t < 67.8)
    vis_tree(cam_obj, 65.47 <= t < 69.32)
    if 65.47 <= t < 69.32:  # dismissed on 'never': dims/exits left
        k = seg_t(t, 66.24, 67.8); cam_obj.location = (lerp(-2.45, -3.9, k), -0.35, lerp(2.45, 2.95, k))
    for g in room_glow: vis(g, t >= 67.8)
    vis_tree(toggle, t >= 69.75)
    if t >= 69.75:  # cursor hovers, does not flip toggle for viewer
        cursor.location = (0.42 + 0.03 * math.sin((t - 69.75) * 2.2), -0.16, -0.22)
    # person pose
    vis_tree(person, present)
    person.location = (px, py, pz + (0.035 * abs(math.sin(phase)) if walking else 0))
    breath = 1.0
    if 18.109 <= t < 20.755 or 59.048 <= t < 60.62:
        breath = 1.0 + 0.085 * math.sin((t - 19.409) * 2 * math.pi / 2.6)
    torso.scale = (1.25 * breath, 0.75 * breath, 1)
    swing = math.sin(phase) if walking else 0.0
    for side, sgn in (("l", 1), ("r", -1)):
        ua, fa, th, sh, ft = limbs[side]
        th.rotation_euler = (sgn * swing * 0.55, 0, 0)
        sh.rotation_euler = (-max(0, -sgn * swing) * 0.7, 0, 0)
        ua.rotation_euler = (-sgn * swing * 0.4, 0, 0)
        fa.rotation_euler = (-sgn * swing * 0.25, 0, 0)
        if seated:
            th.rotation_euler = (math.radians(-78), 0, 0); sh.rotation_euler = (math.radians(72), 0, 0)
    # regions: counted 1..24 on body (S07), off elsewhere
    for i, rm in enumerate(region_mats):
        on = shot == "S07" and t >= 36.05 + (i + 1) * (38.80 - 36.05) / 24
        vis(regions[i], shot == "S07")
        bsdf = rm.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Emission Strength"].default_value = 2.4 if on else 0.05
    # arrays light on their nouns
    for i, tm in enumerate(tx_mats):
        tm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = \
            2.2 if t >= 39.54 + i * 0.18 else 0.1
    for i, rm in enumerate(rx_mats):
        rm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = \
            2.2 if t >= 40.54 + i * 0.18 else 0.1
    # skeleton joints: placed sequentially from 'skeleton', then walk in sync
    if shot in ("S05", "S06"):
        order = list(JOINTS)
        for i, jn in enumerate(order):
            born = 30.10 + (33.30 - 30.10) * i / len(order)
            vis(joint_objs[jn], t >= born)
        for bo, a, b in bone_objs:
            vis(bo, t >= 32.2)
        jp = {}
        for jn, (jx, jz) in JOINTS.items():
            x, z = jx, jz + 0.03 * abs(math.sin(phase))
            if jn in ("knee_l", "foot_l"): x += 0.20 * math.sin(phase); z += 0.10 * max(0, math.cos(phase)) if jn == "foot_l" else 0
            if jn in ("knee_r", "foot_r"): x -= 0.20 * math.sin(phase); z += 0.10 * max(0, -math.cos(phase)) if jn == "foot_r" else 0
            if jn in ("el_l", "ha_l"): x -= 0.10 * math.sin(phase)
            if jn in ("el_r", "ha_r"): x += 0.10 * math.sin(phase)
            jp[jn] = (x, 0, z); joint_objs[jn].location = (x, 0, z)
        for bo, a, b in bone_objs: set_seg(bo, jp[a], jp[b])
    # CSI bars: S03 above receiver, S04/S10 strip, hidden otherwise
    csi_on = shot in ("S03", "S04") or (shot == "S10" and t < 62.42)
    vis_tree(csi, csi_on)
    if csi_on:
        if shot == "S03": csi.location = (1.00, 0.75, 1.98); csi.scale = (0.52, 1, 0.72)
        else: csi.location = (0, 1.55, 2.18); csi.scale = (0.88, 1, 0.78)
        breathing = 18.109 <= t < 20.755
        form = seg_t(t, 12.669, 15.219) if shot == "S03" else 1.0
        for i, bar in enumerate(bars):
            h = csi_height(i, t, px, walking, breathing) * form
            if shot == "S03": h *= 1.0 + 0.20 * math.sin(t * 7.0 + i * 0.9)
            if 20.755 <= t < 23.83: h *= 1.0 + 0.9 * seg_t(t, 22.6, 23.38)  # spike to threshold
            bar.scale = (0.085, 0.085, max(h * 1.15, 0.02)); bar.location.z = max(h * 1.15, 0.02)
        vis(thresh, shot == "S04")
    # phone alert screen
    alert = (23.38 <= t < 25.68) or (60.62 <= t < 61.30)
    screen_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.6 if alert else 0.15
    # router LEDs: sensing state after 'moving', calm idle at denial
    led_s = 2.6 if 2.14 <= t < 47.23 else 1.2
    for lm in leds:
        lm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = led_s
    # wavefront rings: emitted from TX, deform around body; period from mechanism
    field_on = shot in ("S01", "S02", "S04", "S05", "S06", "S08", "S09", "S10")
    for i, r in enumerate(rings):
        vis(r, field_on)
        if field_on:
            age = ((t * 0.72 + i * 0.20) % 1.0)
            r.location = (lerp(-1.55, 1.4, age), 0.45, 1.2)
            s = 0.30 + age * 1.7
            deform = 1.0 + 0.18 * math.sin(age * 9.0) if t >= 2.14 else 1.0
            r.scale = (s * deform, s, s / deform)
    # multipath: noun-by-noun in S02; disrupted-only bright in S04 recap; lab paths to canvas
    noun_t = {"wall": 7.293, "sofa": 7.893, "floor": 8.543, "person": 9.068}
    for sname, (s1, s2, hit) in path_segs.items():
        if shot == "S02": on = t >= noun_t[sname]
        elif shot == "S03": on = True
        elif shot in ("S05", "S06", "S07"): on = sname == "person"
        elif t >= 25.68 and shot == "S04": on = sname == "person"
        elif shot in ("S01", "S04", "S08", "S10"): on = sname == "person" and t >= 4.13
        else: on = False
        vis(s1, on); vis(s2, on); vis(hit, on and shot == "S02")
        if on and sname == "person":
            target = (px, py, 1.25 + pz)
            if shot in ("S05", "S06"):
                set_seg(s1, (-1.55, 0.55, 1.35), target); set_seg(s2, target, (1.55, 0.45, 1.3))
            elif shot == "S07":
                set_seg(s1, (-1.55, 0.5, 1.17), target); set_seg(s2, target, (1.55, 0.5, 1.17))
            else:
                set_seg(s1, TX_P, target); set_seg(s2, target, RX_P)
    vis(direct, shot in ("S01", "S02", "S04") and t >= 4.13)
    # travelling pulse: one packet, direction = mechanism direction
    pulse_on, ppos = False, TX_P
    if shot == "S02":
        k = ((t - 5.843) / 3.626) % 1.0; pulse_on = True
        ppos = lerp3(TX_P, RX_P, k) if k < 0.5 else lerp3(SURFACES["person"], RX_P, (k - 0.5) * 2)
        if k < 0.5: ppos = lerp3(TX_P, SURFACES["person"], k * 2)
    elif shot == "S09" and t >= 55.482:
        # REQUEST TX->RX (56.16), FEEDBACK RX->TX arriving on 'presence' (58.53)
        if t < 57.4: k = seg_t(t, 56.157, 57.4); ppos = lerp3((-1.55, 0.4, 1.3), (1.55, 0.4, 1.3), k); pulse_on = True
        elif t >= 57.557: k = seg_t(t, 57.557, 58.532); ppos = lerp3((1.55, 0.4, 1.3), (-1.55, 0.4, 1.3), k); pulse_on = True
    elif shot == "S07":
        k = ((t - 36.05) / 1.8) % 1.0; pulse_on = True
        ppos = lerp3((-1.55, 0.5, 1.17), (px, py, 1.25), k) if k < 0.5 else \
            lerp3((px, py, 1.25), (1.55, 0.5, 1.17), (k - 0.5) * 2)
    elif shot == "S09" and t < 55.482:
        k = ((t - 49.30) / 2.4) % 1.0; pulse_on = True
        ppos = lerp3((-1.55, 0.4, 1.3), (0, 0.7, 1.6), k)
    elif shot in ("S05", "S06"):
        k = ((t - 27.39) / 2.2) % 1.0; pulse_on = True
        ppos = lerp3((-1.55, 0.55, 1.35), (px, py, 1.25), k) if k < 0.5 else \
            lerp3((px, py, 1.25), (1.55, 0.45, 1.3), (k - 0.5) * 2)
    elif shot in ("S01", "S04", "S08", "S10") and t >= 2.14:
        # continuous emission -> body scatter -> receiver sampling
        k = ((t - 2.14) / 1.7) % 1.0; pulse_on = True
        ppos = lerp3(TX_P, (px, py, 1.25), k) if k < 0.5 else \
            lerp3((px, py, 1.25), RX_P, (k - 0.5) * 2)
    vis(pulse, pulse_on); pulse.location = ppos
    # additional mechanism packets: sampling into RX (S03), array exchange (S07),
    # protocol packets forming/exchanging around plate (S09)
    extra = []
    if shot == "S03":
        for j, off in enumerate((0.0, 0.5)):
            k = ((t - 9.469) / 1.6 + off) % 1.0
            extra.append(lerp3((-0.6, 0.3, 1.5), (1.55, 0.55, 1.15), k))
    elif shot == "S07":
        for j, z in enumerate((0.55, 1.17, 1.79)):
            k = ((t - 36.05) / 1.8 + j * 0.33) % 1.0
            extra.append(lerp3((-1.55, 0.5, z), (px, py, 1.25), k) if k < 0.5
                         else lerp3((px, py, 1.25), (1.55, 0.5, z), (k - 0.5) * 2))
    elif shot == "S09":
        for j, off in enumerate((0.0, 0.5)):
            k = ((t - 49.30) / 2.4 + off) % 1.0
            extra.append(lerp3((-1.55, 0.4, 1.3), (1.55, 0.4, 1.3), k))
    for obj, pos in zip((pulse2, pulse3), extra):
        vis(obj, True); obj.location = pos
    for obj in (pulse2, pulse3)[len(extra):]:
        vis(obj, False)
    for i, pk in enumerate(packets):
        vis(pk, shot == "S09" and t >= 49.30)
        if shot == "S09":
            pk.location = (lerp(-1.55, 0, seg_t(t, 49.30, 52.02)) + i * 0.3 - 0.3, 0.35, 1.3)
    # ---------- camera: locked except 4 declared moves ----------
    # (pos, look, lens) per shot; moves interpolate inside their shot only
    CAM = {
        "S01": ((0, -5.5, 2.10), (0, 0.55, 1.18), 31),
        "S02": ((-0.85, -5.4, 2.10), (-0.5, 0.55, 1.18), 31),   # move 1 start
        "S03": ((1.05, -3.2, 2.0), (1.25, 0.5, 1.45), 40),
        "S04": ((0, -5.5, 2.10), (0, 0.55, 1.18), 31),
        "S05": ((-0.40, -5.5, 2.10), (-0.25, 0.55, 1.18), 31),  # move 3 start
        "S06": ((0.40, -5.5, 2.10), (0.30, 0.55, 1.18), 31),  # = S05 track end, no jump
        "S07": ((0, -5.9, 2.10), (0, 0.55, 1.18), 30),
        "S08": ((0, -5.5, 2.10), (0, 0.55, 1.18), 31),
        "S09": ((0, -5.5, 2.15), (0, 0.55, 1.35), 31),
        "S10": ((0, -5.5, 2.10), (0, 0.55, 1.18), 31),         # move 4 start
    }
    pos, look, lens = CAM[shot]
    if shot == "S02":  # follow wavefront left->right, settle on receiver side
        k = seg_t(t, 6.62, 9.30)
        pos = lerp3((-0.85, -5.4, 2.10), (0.75, -5.4, 2.05), k)
        look = lerp3((-0.5, 0.55, 1.18), (0.65, 0.55, 1.18), k)
    elif shot == "S03":  # detail push only as bars are named CSI
        k = seg_t(t, 14.6, 15.55)
        pos = lerp3((1.05, -3.2, 2.0), (1.10, -2.5, 1.95), k)
        look = lerp3((1.25, 0.5, 1.45), (1.15, 0.4, 1.70), k); lens = lerp(40, 48, k)
    elif shot == "S05":  # lateral track locked to walking person
        k = seg_t(t, 27.39, 33.73)
        pos = lerp3((-0.40, -5.5, 2.10), (0.40, -5.5, 2.10), k)
        look = lerp3((-0.25, 0.55, 1.18), (0.30, 0.55, 1.18), k)
    elif shot == "S10" and t >= 69.75:  # push to gateway toggle on Check
        k = seg_t(t, 69.75, 71.6)
        pos = lerp3((0, -5.5, 2.10), (-1.55, -3.1, 1.80), k)
        look = lerp3((0, 0.55, 1.18), (-1.58, 0.25, 1.45), k); lens = lerp(31, 42, k)
    cam.location = pos; cam_data.lens = lens
    direction = Vector(look) - Vector(pos)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

def handler(scene_):
    apply((scene_.frame_current - 1) / FPS)

bpy.app.handlers.frame_change_pre.append(handler)
if len(argv) > 4 and argv[4].startswith("stills:"):
    bpy.app.handlers.frame_change_pre.remove(handler)
    for tok in argv[4][7:].split(","):
        tt = float(tok); apply(tt)
        scene.render.filepath = OUTDIR + f"/still_{tt:05.1f}.png"
        bpy.ops.render.render(write_still=True)
        print("STILL", tt)
else:
    apply(0.0)
    bpy.ops.render.render(animation=True)
print("V4_BLENDER_DONE")
