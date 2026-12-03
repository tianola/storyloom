"""Sceven clip for Spotify Canvas (8 s, 9:16): roar, push-in, two stomps and a big one, shake,
shards, cracks, fire behind him, chaos, then a slow zoom out to the starting frame.

Built from the user's Sceven model (sceven1_O_Sceven1.obj + Sceven_total_color.png).
Blender 4.5, Eevee. Every frame is set by a deterministic function of time, then rendered.

Run from the project root:
  tools/blender-4.5.15-windows-x64/blender.exe -b -P work/sceven-canvas/build_sceven_clip.py -- --asset <folder> --frames <dir> [--stills 0,1.2,2.4]

Without --stills it renders all 240 frames (30 fps, 8.0 s) as JPEG. Encode with ffmpeg afterwards.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


ASSET = Path(arg("--asset"))
FRAMES = Path(arg("--frames"))
STILLS = [float(x) for x in arg("--stills").split(",")] if arg("--stills") else None
FRAMES.mkdir(parents=True, exist_ok=True)

FPS = 30
DURATION = 8.0
NFRAMES = int(FPS * DURATION)
RW, RH = 1216, 2160            # rendered at 2x, the exporter scales to 608x1080
TARGET = Vector((0.0, 0.0, 4.6))  # middle of the figure (height 9.3)
random.seed(21)


def rnd(a, b):
    return a + (b - a) * random.random()


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- import Sceven
bpy.ops.wm.obj_import(filepath=str(ASSET / "sceven1_O_Sceven1.obj"))
src = [o for o in scene.objects if o.type == "MESH"][0]
bpy.ops.object.select_all(action="DESELECT")
src.select_set(True)
bpy.context.view_layer.objects.active = src
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
verts = [v.co.copy() for v in src.data.vertices]
zs = [v.z for v in verts]
ys = [v.y for v in verts]
print("BBOX x", round(min(v.x for v in verts), 2), round(max(v.x for v in verts), 2),
      "y", round(min(ys), 2), round(max(ys), 2), "z", round(min(zs), 2), round(max(zs), 2))
assert max(zs) > 8.0, "expected the figure's height on Z; check the importer axis mapping"

# texture material
body_mat = bpy.data.materials.new("SceventTex")
body_mat.use_nodes = True
nt = body_mat.node_tree
pbsdf = nt.nodes["Principled BSDF"]
img = nt.nodes.new("ShaderNodeTexImage")
img.image = bpy.data.images.load(str(ASSET / "materials" / "Sceven_total_color.png"))
nt.links.new(img.outputs["Color"], pbsdf.inputs["Base Color"])
pbsdf.inputs["Roughness"].default_value = 0.55
src.data.materials.clear()
src.data.materials.append(body_mat)


# ---------------------------------------------------------------- split into moving parts
def part(name, keep, pivot=None):
    me = src.data.copy()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    drop = [f for f in bm.faces if not keep(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.to_mesh(me)
    bm.free()
    if pivot is not None:
        me.transform(Matrix.Translation(-pivot))
        o.location = pivot
    return o


LEG_TOP = 3.0
HEAD_BASE = 7.2
PIV_LEG = {-1: Vector((-0.7, 0, LEG_TOP)), 1: Vector((0.7, 0, LEG_TOP))}
PIV_HEAD = Vector((0.0, 0.0, 7.0))

legs = {}
for s in (-1, 1):
    legs[s] = part(f"Leg{'L' if s < 0 else 'R'}",
                   lambda c, s=s: c.z < LEG_TOP and (c.x * s) > 0,
                   pivot=PIV_LEG[s])
head = part("Head", lambda c: c.z > HEAD_BASE and abs(c.x) < 3.4, pivot=PIV_HEAD)
body = part("Body", lambda c: not (c.z < LEG_TOP) and not (c.z > HEAD_BASE and abs(c.x) < 3.4))
bpy.data.objects.remove(src, do_unlink=True)

# contact points (ground) under each foot, from the lower part of each leg
FOOT_X = {}
for s in (-1, 1):
    # vertices are stored relative to the hip pivot, so add the pivot back to get world positions
    pts = [v.co + legs[s].location for v in legs[s].data.vertices if (v.co.z + legs[s].location.z) < 1.0]
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    FOOT_X[s] = Vector((cx, cy, 0.0))
    print("foot", s, [round(x, 2) for x in FOOT_X[s]])


# ---------------------------------------------------------------- materials for the stage
def cracks_ground_material():
    m = bpy.data.materials.new("CrackedGround")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.05, 0.035, 0.03, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 6.0
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = 0.5
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.02
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    dist = nt.nodes.new("ShaderNodeVectorMath")
    dist.operation = "LENGTH"
    radius = nt.nodes.new("ShaderNodeValue")
    radius.name = "CrackRadius"
    radius.outputs[0].default_value = 0.0
    reach = nt.nodes.new("ShaderNodeMath")
    reach.operation = "SUBTRACT"
    gate = nt.nodes.new("ShaderNodeMath")
    gate.operation = "GREATER_THAN"
    gate.inputs[1].default_value = 0.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    lava = nt.nodes.new("ShaderNodeRGB")
    lava.outputs[0].default_value = (1.0, 0.36, 0.06, 1)
    strength = nt.nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = 14.0

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], sub.inputs[0])
    nt.links.new(sub.outputs["Value"], ab.inputs[0])
    nt.links.new(ab.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(tc.outputs["Object"], dist.inputs[0])
    nt.links.new(dist.outputs["Value"], reach.inputs[1])
    nt.links.new(radius.outputs[0], reach.inputs[0])
    nt.links.new(reach.outputs["Value"], gate.inputs[0])
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(gate.outputs["Value"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], strength.inputs[0])
    nt.links.new(lava.outputs[0], bsdf.inputs["Emission Color"])
    nt.links.new(strength.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def fire_material():
    m = bpy.data.materials.new("FireCard")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Color"].default_value = (1.0, 0.42, 0.08, 1)
    emis.inputs["Strength"].default_value = 7.0
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    # falloff: the flame fades to zero at its top and its sides, so no hard rectangle edges
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    top = nt.nodes.new("ShaderNodeMath")
    top.operation = "SUBTRACT"
    top.inputs[0].default_value = 1.0
    side_arg = nt.nodes.new("ShaderNodeMath")
    side_arg.operation = "MULTIPLY"
    side_arg.inputs[1].default_value = math.pi
    side = nt.nodes.new("ShaderNodeMath")
    side.operation = "SINE"
    fall = nt.nodes.new("ShaderNodeMath")
    fall.operation = "MULTIPLY"
    shape = nt.nodes.new("ShaderNodeMath")
    shape.operation = "MULTIPLY"
    clampn = nt.nodes.new("ShaderNodeMath")
    clampn.operation = "MULTIPLY"
    clampn.inputs[1].default_value = 1.6
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], top.inputs[1])
    nt.links.new(sep.outputs["X"], side_arg.inputs[0])
    nt.links.new(side_arg.outputs["Value"], side.inputs[0])
    nt.links.new(top.outputs["Value"], fall.inputs[0])
    nt.links.new(side.outputs["Value"], fall.inputs[1])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], shape.inputs[0])
    nt.links.new(fall.outputs["Value"], shape.inputs[1])
    nt.links.new(shape.outputs["Value"], clampn.inputs[0])
    nt.links.new(clampn.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(uv.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m


def emissive_material(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.7
    return m


# ---------------------------------------------------------------- stage
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = "Ground"
ground.data.materials.append(cracks_ground_material())
ground_mat = ground.data.materials[0]
CRACK_NODE = ground_mat.node_tree.nodes["CrackRadius"]

# a jagged shard: an irregular tetrahedron (not a ball)
SHARD_MESH = bpy.data.meshes.new("ShardMesh")
_bm = bmesh.new()
_pts = [Vector((1.0, 0.0, 0.0)), Vector((-0.5, 0.9, 0.1)), Vector((-0.4, -0.8, 0.0)), Vector((0.1, 0.1, 1.5))]
_vs = [_bm.verts.new(p + Vector((rnd(-0.18, 0.18), rnd(-0.18, 0.18), rnd(-0.18, 0.18)))) for p in _pts]
for _tri in ((0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)):
    _bm.faces.new([_vs[i] for i in _tri])
_bm.normal_update()
_bm.to_mesh(SHARD_MESH)
_bm.free()
SHARD_MESH.materials.append(emissive_material("ShardRock", (0.12, 0.08, 0.07), 0.8))
RING_MAT = emissive_material("ShockRing", (1.0, 0.55, 0.2), 4.0)

FIRE_MAT = fire_material()
fires = []
for i in range(9):
    x = -6.0 + i * 1.5 + rnd(-0.3, 0.3)
    y = rnd(3.5, 5.5)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(x, y, 0))
    card = bpy.context.active_object
    card.name = f"Fire{i}"
    card.rotation_euler = (math.radians(90), 0, 0)
    card.data.materials.append(FIRE_MAT)
    card.scale = (2.4, 1.0, 1.0)
    fires.append({"obj": card, "base": (x, y), "phase": rnd(0, 6.28), "w": rnd(0.9, 1.4)})

# lights
bpy.ops.object.light_add(type="AREA", location=(4, -14, 14))
key = bpy.context.active_object
key.data.energy = 2600
key.data.size = 8
key.rotation_euler = (math.radians(50), 0, math.radians(20))
bpy.ops.object.light_add(type="AREA", location=(-8, 10, 8))
rim = bpy.context.active_object
rim.data.energy = 1500
rim.data.size = 6
rim.data.color = (0.7, 0.5, 1.0)
rim.rotation_euler = (math.radians(70), 0, math.radians(200))
bpy.ops.object.light_add(type="POINT", location=(0, 5.0, 1.8))
fire_light = bpy.context.active_object
fire_light.data.energy = 300
fire_light.data.color = (1.0, 0.45, 0.12)
fire_light.data.shadow_soft_size = 2.0

world = bpy.data.worlds.new("Sky")
world.use_nodes = True
scene.world = world
sky_bg = world.node_tree.nodes["Background"]
sky_bg.inputs["Color"].default_value = (0.02, 0.016, 0.022, 1)

# camera (portrait sensor so the vertical field is the frame height)
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 50
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 24
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# render settings
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = RW
scene.render.resolution_y = RH
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
scene.eevee.taa_render_samples = 32
scene.view_settings.view_transform = "Standard"


# ---------------------------------------------------------------- timeline (seconds)
ROAR = (0.8, 1.2, 1.8, 2.2)     # head goes back and returns
IMPACTS = [  # time of landing, foot (-1 left, 1 right, 0 both), strength
    {"T": 2.4, "foot": 1, "s": 0.85},
    {"T": 3.5, "foot": -1, "s": 0.85},
    {"T": 4.6, "foot": 0, "s": 1.0},
]
KICK_AMP = 0.8   # radians: the foot lifts about 0.7 units and swings out before the slam
impact_state = [{"spawned": False} for _ in IMPACTS]
shards = []
rings = []
spring = {"x": 0.0, "v": 0.0}
crack_target = 0.0
crack_now = 0.0


def kick_angle(t, T):
    """Foot lifts (rotation about the hip) and slams down onto T."""
    lift0, lift1, slam = T - 0.55, T - 0.09, T
    if t < lift0 or t >= T + 0.2:
        return 0.0
    if t < lift1:
        return KICK_AMP * ease((t - lift0) / (lift1 - lift0))
    if t < slam:
        return KICK_AMP * (1 - ((t - lift1) / (slam - lift1)) ** 2)
    return 0.0


def head_angle(t):
    if t < ROAR[0] or t > ROAR[3]:
        return 0.0
    if t < ROAR[1]:
        return -0.45 * ease((t - ROAR[0]) / (ROAR[1] - ROAR[0]))
    if t < ROAR[2]:
        return -0.45
    return -0.45 * (1 - ease((t - ROAR[2]) / (ROAR[3] - ROAR[2])))


def cam_distance(t):
    far, near = 34.0, 26.0
    if t < ROAR[0]:
        return far
    if t < ROAR[1]:
        return far + (near - far) * ease((t - ROAR[0]) / (ROAR[1] - ROAR[0]))
    if t < 5.0:
        return near
    if t < 8.0:
        return near + (far - near) * ease((t - 5.0) / 3.0)
    return far


def shake_level(t):
    lvl = 0.0
    for im in IMPACTS:
        if t >= im["T"]:
            lvl += im["s"] * math.exp(-(t - im["T"]) / 0.55)
    return lvl


def fire_level(t):
    lvl = 0.0
    for im in IMPACTS:
        if t >= im["T"]:
            lvl += im["s"] * math.exp(-(t - im["T"]) / 1.6)
    return lvl


def spawn_impact(im, t):
    feet = [-1, 1] if im["foot"] == 0 else [im["foot"]]
    for s in feet:
        c = FOOT_X[s]
        # shards
        for _ in range(26):
            o = bpy.data.objects.new("Shard", SHARD_MESH)
            scene.collection.objects.link(o)
            size = rnd(0.12, 0.32) * (0.6 + im["s"] * 0.5)
            o.scale = Vector((size, size * rnd(0.7, 1.3), size * rnd(0.5, 1.0)))
            pos = Vector((c.x + rnd(-0.6, 0.6), c.y + rnd(-0.6, 0.6), rnd(0.2, 0.8)))
            d = Vector((rnd(-1, 1), rnd(-1, 1), 0)).normalized()
            vel = d * rnd(3.0, 7.0) * im["s"] + Vector((0, 0, rnd(5.0, 9.0) * im["s"]))
            shards.append({"o": o, "pos": pos, "vel": vel, "rv": Vector((rnd(-9, 9), rnd(-9, 9), rnd(-9, 9))),
                           "rot": Euler3((rnd(0, 6.28), rnd(0, 6.28), rnd(0, 6.28))), "life": rnd(3.0, 4.2),
                           "size": Vector(o.scale)})
        # shock ring on the floor
        rings.append({"t0": t, "c": c.copy(), "life": 0.9, "o": None, "s": im["s"]})


class Euler3:
    def __init__(self, v):
        self.x, self.y, self.z = v


def update_world(t, dt):
    global crack_target, crack_now
    # landings
    for im, st in zip(IMPACTS, impact_state):
        if not st["spawned"] and t >= im["T"]:
            st["spawned"] = True
            spawn_impact(im, t)
            spring["v"] -= 7.0 * im["s"]
            crack_target = min(15.0, crack_target + 5.0 * im["s"] + 1.5)
            # the biggest stomp also throws the head back a little
            if im["s"] >= 1.0:
                spring["v"] -= 3.0

    # body spring: dip on every landing, then recovers
    spring["v"] += (-120.0 * spring["x"] - 7.0 * spring["v"]) * dt
    spring["x"] += spring["v"] * dt
    shk = shake_level(t)
    jitter = lambda k: math.sin(t * 47.0 + k) * 0.5 + math.sin(t * 19.0 + 2 * k) * 0.5

    # body: breathing, dip, slight shake
    body.location = Vector((0, 0, spring["x"] * 0.35 + 0.02 * math.sin(2 * math.pi * t / 2.2)))
    body.scale = Vector((1.0, 1.0, 1.0 + 0.004 * math.sin(2 * math.pi * t / 2.2)))
    body.rotation_euler = (0.01 * shk * jitter(1), 0.01 * shk * jitter(2), 0.012 * shk * jitter(3))

    # head: roar and shake
    head.rotation_euler = (head_angle(t) + 0.01 * shk * jitter(4), 0, 0.01 * shk * jitter(5))

    # legs: kick and slam on their impacts
    for s in (-1, 1):
        ang = 0.0
        for im in IMPACTS:
            if im["foot"] == 0 or im["foot"] == s:
                ang = max(ang, kick_angle(t, im["T"]) * (1 if s < 0 else -1))
        legs[s].rotation_euler = (ang, 0, 0.01 * shk * jitter(6 + s))

    # camera: push in for the roar, slow zoom out at the end, shake after landings
    d = cam_distance(t)
    ox = (shk * 0.22) * jitter(7)
    oz = (shk * 0.18) * jitter(8)
    cam.location = TARGET + Vector((ox, -d, 0.6 + oz))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (TARGET - cam.location).to_track_quat("-Z", "Y")

    # cracks spread outwards
    crack_now += (crack_target - crack_now) * (1 - math.exp(-dt * 3.0))
    CRACK_NODE.outputs[0].default_value = crack_now

    # fire behind him, flicker
    fl = fire_level(t)
    for fcard in fires:
        k = fl * (0.75 + 0.35 * math.sin(t * 13.0 + fcard["phase"]))
        h = 0.2 + 3.8 * clamp01(k) * fcard["w"]
        card = fcard["obj"]
        # the card is rotated 90 degrees about X, so its local Y is world up
        card.scale = (2.4, max(0.05, h), 1.0)
        card.location = (fcard["base"][0], fcard["base"][1], max(0.05, h) * 0.5)
        # no flame and no glow before the first landing: keep the card out of the frame
        card.hide_render = k < 0.02
    fire_light.data.energy = 240 + 900 * fl + 60 * math.sin(t * 31.0)
    sky_bg.inputs["Color"].default_value = (0.02 + 0.10 * clamp01(fl), 0.016 + 0.02 * clamp01(fl), 0.022, 1)

    # shock rings
    for r in list(rings):
        age = t - r["t0"]
        if age > r["life"]:
            if r["o"] is not None:
                bpy.data.objects.remove(r["o"], do_unlink=True)
            rings.remove(r)
            continue
        if r["o"] is None:
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.05, location=(r["c"].x, r["c"].y, 0.05))
            o = bpy.context.active_object
            o.data.materials.append(RING_MAT)
            r["o"] = o
        k = age / r["life"]
        sc = 0.5 + 15.0 * (1 - (1 - k) ** 3)
        r["o"].scale = (sc, sc, 0.2)

    # shards: simple ballistic motion, bounce on the floor, then shrink away
    for sh in list(shards):
        sh["life"] -= dt
        if sh["life"] <= 0:
            bpy.data.objects.remove(sh["o"], do_unlink=True)
            shards.remove(sh)
            continue
        sh["vel"].z -= 18.0 * dt
        sh["pos"] += sh["vel"] * dt
        r = sh["size"].z * 0.4
        if sh["pos"].z < r:
            sh["pos"].z = r
            sh["vel"].z *= -0.35
            sh["vel"].x *= 0.6
            sh["vel"].y *= 0.6
            sh["rv"] *= 0.7
        sh["rot"].x += sh["rv"].x * dt
        sh["rot"].y += sh["rv"].y * dt
        sh["rot"].z += sh["rv"].z * dt
        o = sh["o"]
        o.location = sh["pos"]
        o.rotation_euler = (sh["rot"].x, sh["rot"].y, sh["rot"].z)
        o.scale = sh["size"] * clamp01(sh["life"] / 0.8)


def set_frame(t):
    dt = 1.0 / FPS
    update_world(t, dt)
    d = cam_distance(t)
    bpy.context.view_layer.update()


# ---------------------------------------------------------------- render
if STILLS:
    targets = {round(x * FPS): x for x in STILLS}
    last = max(targets)
else:
    targets = {f: f / FPS for f in range(NFRAMES)}
    last = NFRAMES - 1

# step the simulation frame by frame so shards and cracks are continuous
for f in range(last + 1):
    t = f / FPS
    set_frame(t)
    if f in targets:
        name = f"still_{targets[f]:.2f}s.jpg" if STILLS else f"f{f:04d}.jpg"
        scene.render.filepath = str(FRAMES / name)
        bpy.ops.render.render(write_still=True)
        print("rendered", name, flush=True)
print("done", FRAMES)
