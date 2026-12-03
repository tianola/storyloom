"""Sceven, 8 s cinematic: one roar, one stomp, the shock travels through the ground and wakes the volcanoes.

Built from the user's model (sceven1_O_Sceven1.obj + Sceven_total_color.png, from sceven.rar).
Blender 4.5, Eevee. The figure is skinned on the CPU (linear blend skinning: 14 joints placed on the
measured anatomy, weights from distance to each bone, the lower face has its own jaw bone). The lifted
left leg uses explicit angles (no IK: the straight rest leg sits at its maximum reach). Secondary motion
(head whip, arm fling, spine recoil) is a damped oscillator started at the impact. The ground is a real
displaced mesh: a shock front leaves the foot at V_WAVE and each volcano erupts when the front reaches it.

Timeline (seconds): 0.30-1.90 roar (jaw drops, head back, arms lift), 1.95-2.62 the left foot rises and
comes down once (impact at 2.62), the front reaches the nearest volcano at about 3.15 and the farthest at
about 3.8, all six are erupting by 3.9, 6.0-8.0 the camera pulls back to the exact starting frame.

Run from the project root:
  tools/blender-4.5.15-windows-x64/blender.exe -b -P work/sceven-stomp/build_sceven_stomp.py -- --obj work/sceven-stomp/assets/sceven1_O_Sceven1.obj --texture work/sceven-stomp/assets/Sceven_total_color.png --frames <dir> [--stills 0.5,2.6] [--scale 100] [--samples 32]

Without --stills every frame (30 fps, 240 frames) is written as JPEG; encode with ffmpeg afterwards.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Quaternion, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


OBJ = Path(arg("--obj"))
TEXTURE = Path(arg("--texture"))
FRAMES = Path(arg("--frames"))
STILLS = [float(x) for x in arg("--stills").split(",")] if arg("--stills") else None
SCALE = int(arg("--scale", "100"))
SAMPLES = int(arg("--samples", "32"))
FRAMES.mkdir(parents=True, exist_ok=True)

FPS = 30
DURATION = 8.0
NFRAMES = int(FPS * DURATION)
RW, RH = 1080 * SCALE // 100, 1920 * SCALE // 100   # 9:16, Canvas-sized at 100
random.seed(7)
np.random.seed(7)

T_OPEN = 0.30          # the scream starts ("suddenly")
T_CLOSE = 2.05         # the scream has ended
T_IMPACT = 2.62        # the one stomp lands
RAISE_START = 1.95     # the left leg starts to rise
RAISE_TOP = 2.44       # top of the lift
SLAM_START = T_IMPACT - 0.12
V_WAVE = 90.0          # speed of the shock front over the ground, units per second
FRONT_R0 = 3.5         # the front starts just outside the foot
D_START = 66.0         # camera distance at frame 0 and at frame 239 (identical)
D_PUSH = 56.0          # push-in reached at 2.0 s
TARGET = Vector((0.0, 0.0, 4.6))
CAM_Z = 1.6
IMPACT_XY = Vector((1.7, -0.5, 0.0))   # where the foot lands (world): the rest footprint of the left foot


def rnd(a, b):
    return a + (b - a) * random.random()


def clamp01(x):
    return max(0.0, min(1.0, x))


def smooth(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def smooth_between(t, a, b):
    return smooth((t - a) / (b - a))


def osc(s, freq, tau, amp):
    """A damped oscillation that starts at s = 0 and is zero before it: the secondary motion after a hit."""
    if s <= 0:
        return 0.0
    return amp * math.exp(-s / tau) * math.sin(2 * math.pi * freq * s)


# ---------------------------------------------------------------- scene and the figure
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.wm.obj_import(filepath=str(OBJ))
fig = [o for o in scene.objects if o.type == "MESH"][0]
fig.name = "Sceven"
bpy.ops.object.select_all(action="DESELECT")
fig.select_set(True)
bpy.context.view_layer.objects.active = fig
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
me = fig.data
V0 = np.array([v.co[:] for v in me.vertices], dtype=np.float64)
N = len(V0)
assert V0[:, 2].max() > 8.0, "figure height is not on Z; check the importer axis mapping"
assert abs(V0[:, 2].min()) < 0.01, "the feet should stand on z = 0"

body_mat = bpy.data.materials.new("SceventTexture")
body_mat.use_nodes = True
nt = body_mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
tex_node = nt.nodes.new("ShaderNodeTexImage")
tex_node.image = bpy.data.images.load(str(TEXTURE))
nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.55
me.materials.clear()
me.materials.append(body_mat)


# ---------------------------------------------------------------- skeleton
def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=np.float64)


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=np.float64)


def hinge(pivot, R):
    """Rotate about a pivot given in parent rest space: T(p) R T(-p)."""
    M = np.eye(4)
    M[:3, :3] = R
    p = np.asarray(pivot, dtype=np.float64)
    M[:3, 3] = p - R @ p
    return M


def translate(v):
    M = np.eye(4)
    M[:3, 3] = v
    return M


def side(p, s):
    """s = +1 for the figure's left (+X, screen right from the front), -1 for the right."""
    return (p[0] * s, p[1], p[2])


BONE_PARENT, BONE_PIVOT, SPAN, SIGMA = {}, {}, {}, {}


def add_bone(name, parent, pivot, a, b, sigma):
    """A joint: its parent, its pivot (rest space), the segment it owns for the weights, and sigma."""
    BONE_PARENT[name] = parent
    BONE_PIVOT[name] = tuple(pivot)
    SPAN[name] = (tuple(a), tuple(b))
    SIGMA[name] = sigma


# the centre line: pelvis (the fixed root), three spine joints, chest, neck, head, crown, jaw
add_bone("pelvis", None, (0, 0, 3.0), (0, 0, 2.2), (0, 0, 3.6), 0.7)
add_bone("spine_lo", "pelvis", (0, 0, 3.0), (0, 0, 3.6), (0, 0, 4.5), 0.6)
add_bone("spine_mid", "spine_lo", (0, 0, 4.5), (0, 0, 4.5), (0, 0, 5.5), 0.6)
add_bone("spine_hi", "spine_mid", (0, 0, 5.5), (0, 0, 5.5), (0, 0, 6.6), 0.6)
add_bone("chest", "spine_hi", (0, 0, 6.6), (0, 0, 6.2), (0, 0, 6.7), 0.8)
add_bone("neck", "chest", (0, 0, 7.0), (0, 0, 6.8), (0, 0, 7.5), 0.4)
add_bone("head", "neck", (0, 0, 7.2), (0, 0, 7.4), (0, 0, 9.3), 0.6)
add_bone("crown", "head", (0, 0, 8.9), (0, -0.4, 8.9), (0, -0.4, 9.3), 0.35)
add_bone("jaw", "head", (0, 0.25, 7.95), (0, 0.25, 8.0), (0, -0.9, 7.1), 0.4)

# both sides: collar, upper arm, arm twist, forearm, hand; thigh, shin, foot, toe
for s, k in ((1, "L"), (-1, "R")):
    def P(p, s=s):
        return side(p, s)

    sh, mid, el, wr = P((2.3, 0.2, 6.3)), P((3.4, 0.25, 5.95)), P((4.5, 0.3, 5.6)), P((5.6, 0.3, 5.1))
    add_bone("clavicle" + k, "chest", P((1.1, 0.1, 6.6)), P((1.1, 0.1, 6.7)), sh, 0.5)
    add_bone("upperarm" + k, "clavicle" + k, sh, sh, mid, 0.45)
    add_bone("twist" + k, "upperarm" + k, mid, mid, el, 0.45)
    add_bone("forearm" + k, "twist" + k, el, el, wr, 0.45)
    add_bone("hand" + k, "forearm" + k, wr, wr, P((7.2, 0.3, 4.6)), 0.45)
    hip, knee, ankle = P((0.9, 0, 3.0)), P((1.45, -0.1, 1.2)), P((1.6, -0.2, 0.7))
    toep, toe_end = P((1.7, -0.95, 0.4)), P((1.75, -1.45, 0.1))
    add_bone("thigh" + k, "pelvis", hip, hip, knee, 0.45)
    add_bone("shin" + k, "thigh" + k, knee, knee, ankle, 0.4)
    add_bone("foot" + k, "shin" + k, ankle, P((1.6, 0.6, 0.2)), toep, 0.4)
    add_bone("toe" + k, "foot" + k, toep, toep, toe_end, 0.3)

BONES = list(BONE_PARENT)


def local(name, R):
    """A joint's own rotation, about its pivot, in its parent's rest space."""
    return hinge(BONE_PIVOT[name], R)


def seg_dist(P, a, b):
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0.0, 1.0)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


cols = []
for name in BONES:
    a, b = SPAN[name]
    cols.append(np.exp(-(seg_dist(V0, a, b) / SIGMA[name]) ** 2))
W = np.stack(cols, axis=1) + 1e-9
W /= W.sum(axis=1, keepdims=True)
# the lower face (teeth, lips, chin) belongs to the jaw bone, so the mouth opens as one piece
_zz, _xx, _yy = V0[:, 2], V0[:, 0], V0[:, 1]
MOUTH = (np.clip((8.3 - _zz) / 0.35, 0, 1) * np.clip((_zz - 6.9) / 0.15, 0, 1)   # only the face, never the legs
         * np.clip((1.25 - np.abs(_xx)) / 0.25, 0, 1) * np.clip((0.45 - _yy) / 0.3, 0, 1))
W *= (1 - MOUTH)[:, None]
W[:, BONES.index("jaw")] += MOUTH
W /= W.sum(axis=1, keepdims=True)
Vh = np.hstack([V0, np.ones((N, 1))])


# ---------------------------------------------------------------- the motion
RAISE = (-1.3, 1.9)            # thigh pitch (forward), knee flex (backward): ankle ~2.15 above the ground
SPINE_SHARE = {"spine_lo": 0.2, "spine_mid": 0.3, "spine_hi": 0.3, "chest": 0.2}   # sums to 1: the lean is spread


def leg_angles(t):
    """(thigh, knee, toe, abduction) of the lifted left leg; zero before the rise and after the landing."""
    if t < RAISE_START or t >= T_IMPACT:
        return 0.0, 0.0, 0.0, 0.0
    if t < SLAM_START:
        a = RAISE[0] * smooth_between(t, RAISE_START + 0.04, RAISE_TOP)   # the thigh follows the knee
        b = RAISE[1] * smooth_between(t, RAISE_START, RAISE_START + 0.30)  # the knee leads
        toe = 0.30 * smooth_between(t, RAISE_START, RAISE_START + 0.45)
        abd = -0.10 * smooth_between(t, RAISE_START, RAISE_TOP)           # the leg swings out a little
    else:
        e = ((t - SLAM_START) / (T_IMPACT - SLAM_START)) ** 2             # accelerates into the ground
        a = RAISE[0] * (1 - e)
        b = RAISE[1] * (1 - e)
        toe = 0.30 * (1 - smooth_between(t, SLAM_START, T_IMPACT))
        abd = -0.10 * (1 - e)
    return a, b, toe, abd


def roar_env(t):
    return smooth_between(t, T_OPEN, T_OPEN + 0.22) * (1 - smooth_between(t, T_CLOSE - 0.25, T_CLOSE))


def pose(t):
    """World matrix of every joint at time t, built down the parent chains."""
    roar = roar_env(t)
    s = t - T_IMPACT
    tremble = math.sin(2 * math.pi * 10.5 * t) * roar
    breath = math.sin(2 * math.pi * t / 2.4)
    # the weight moves onto the planted right leg while the left one is up: the upper body rolls toward it
    shift = smooth_between(t, RAISE_START, 2.25) * (1 - smooth_between(t, 2.45, T_IMPACT))
    lean = -0.10 * roar - 0.10 * shift + 0.012 * breath + 0.008 * tremble + osc(s, 2.2, 0.35, 0.09)
    roll = -0.05 * shift + osc(s, 1.6, 0.5, 0.03)
    head = (-0.16 * smooth_between(t, 0.10, T_OPEN + 0.22) * (1 - smooth_between(t, T_CLOSE - 0.25, T_CLOSE + 0.1))
            + 0.012 * tremble + 0.08 * shift + osc(s, 4.5, 0.2, 0.06))
    jaw = 0.62 * roar + 0.035 * tremble
    s_open = jaw / 0.62                       # 0 closed .. 1 wide open
    shrug = 0.10 * roar + 0.05 * shift + osc(s, 2.2, 0.35, 0.04)
    arm = {"L": 0.55 * roar + 0.10 * shift + 0.20 * shift + osc(s, 2.4, 0.5, 0.25),
           "R": 0.55 * roar + 0.10 * shift - 0.08 * shift + osc(s, 2.4, 0.5, 0.25)}
    fore = {"L": 0.30 * roar + 0.10 * shift + osc(s, 3.2, 0.3, 0.15),
            "R": 0.30 * roar + osc(s, 3.2, 0.3, 0.15)}
    hand_ang = {k: 0.25 * fore[k] + osc(s, 3.0, 0.5, 0.10) for k in "LR"}   # the hand lags the forearm
    twist = 0.15 * shift + osc(s, 2.6, 0.4, 0.05)
    crown = osc(s, 4.0, 0.25, 0.03)
    ta, kn, toe, abd = leg_angles(t)

    M = {"pelvis": np.eye(4)}
    for name, share in SPINE_SHARE.items():
        M[name] = M[BONE_PARENT[name]] @ local(name, rot_x(share * lean) @ rot_y(share * roll))
    M["neck"] = M["chest"] @ local("neck", rot_x(0.5 * head))
    M["head"] = M["neck"] @ local("head", rot_x(0.5 * head))
    M["crown"] = M["head"] @ local("crown", rot_x(crown))
    # the lower jaw drops straight down and swings a little forward (the chin must not sink into the chest)
    M["jaw"] = M["head"] @ translate((0.0, -0.25 * s_open, -0.85 * s_open)) @ local("jaw", rot_x(0.10 * s_open))
    for k, sg in (("L", 1), ("R", -1)):
        M["clavicle" + k] = M["chest"] @ local("clavicle" + k, rot_y(-sg * shrug))
        M["upperarm" + k] = M["clavicle" + k] @ local("upperarm" + k, rot_y(-sg * arm[k]))
        M["twist" + k] = M["upperarm" + k] @ local("twist" + k, rot_x(twist))
        M["forearm" + k] = M["twist" + k] @ local("forearm" + k, rot_y(-sg * fore[k]))
        M["hand" + k] = M["forearm" + k] @ local("hand" + k, rot_y(-sg * hand_ang[k]))
    # the lifted left leg: explicit angles; the planted right leg stays at rest
    M["thighL"] = M["pelvis"] @ local("thighL", rot_x(ta) @ rot_y(abd))
    M["shinL"] = M["thighL"] @ local("shinL", rot_x(kn))
    M["footL"] = M["shinL"] @ local("footL", rot_x(toe - ta - kn))   # the sole keeps its pitch in world space
    M["toeL"] = M["footL"] @ local("toeL", rot_x(0.5 * toe))
    M["thighR"] = M["pelvis"] @ local("thighR", np.eye(3))
    M["shinR"] = M["thighR"] @ local("shinR", np.eye(3))
    M["footR"] = M["shinR"] @ local("footR", np.eye(3))
    M["toeR"] = M["footR"] @ local("toeR", np.eye(3))
    return M


FOOT_L = np.where(W[:, BONES.index("footL")] + W[:, BONES.index("toeL")] > 0.5)[0]


def deform(t):
    M = pose(t)
    out = np.zeros((N, 3))
    for b, name in enumerate(BONES):
        out += W[:, b:b + 1] * (Vh @ M[name].T)[:, :3]
    me.vertices.foreach_set("co", out.astype(np.float32).ravel())
    me.update()
    return out


# ---------------------------------------------------------------- the ground: a displaced mesh
def ground_height(X, Y, t):
    """Height of the ground at (X, Y) at time t. Works on arrays and on single numbers."""
    s = t - T_IMPACT
    if s <= 0:
        return np.zeros(np.shape(X))
    r = np.hypot(X - IMPACT_XY.x, Y - IMPACT_XY.y)
    R = FRONT_R0 + V_WAVE * s                                 # the shock front
    amp = 1.2 * smooth(s / 0.25) * math.exp(-s / 1.1) / (1.0 + r / 40.0)
    crest = np.exp(-((r - R) / 2.2) ** 2)
    trough = 0.35 * np.exp(-((r - (R - 7.0)) / 3.5) ** 2)     # the ground dips just behind the crest
    m = np.clip((r - 2.0) / 1.0, 0.0, 1.0)                    # the footprint itself stays flat
    m = m * m * (3 - 2 * m)
    return amp * (crest - trough) * m


TERRAIN_HALF = 150.0
GRID = np.arange(-TERRAIN_HALF, TERRAIN_HALF + 0.5, 1.0)
NG = len(GRID)
GX, GY = np.meshgrid(GRID, GRID, indexing="ij")
GXf, GYf = GX.ravel(), GY.ravel()
_idx = (np.arange(NG - 1)[:, None] * NG + np.arange(NG - 1)[None, :]).ravel()
GFACES = np.stack([_idx, _idx + 1, _idx + NG + 1, _idx + NG], axis=1).tolist()


def terrain_update(t):
    z = ground_height(GXf, GYf, t)
    TERRAIN_MESH.vertices.foreach_set("co", np.column_stack([GXf, GYf, z]).astype(np.float32).ravel())
    TERRAIN_MESH.update()


# ---------------------------------------------------------------- materials
def emissive(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.7
    return m


def rock(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.9
    return m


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
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 3.0
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = 0.5
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.008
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
    lava.outputs[0].default_value = (1.0, 0.34, 0.06, 1)
    strength = nt.nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = 7.0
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


def smoke_material(name, tint, strength):
    """A soft puff: noise inside a round falloff, transparent outside (blended)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    off = nt.nodes.new("ShaderNodeVectorMath")
    off.operation = "SUBTRACT"
    off.inputs[1].default_value = (0.5, 0.5, 0.0)
    dist = nt.nodes.new("ShaderNodeVectorMath")
    dist.operation = "LENGTH"
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "SUBTRACT"
    edge.inputs[0].default_value = 0.5
    edge_gain = nt.nodes.new("ShaderNodeMath")
    edge_gain.operation = "MULTIPLY"
    edge_gain.inputs[1].default_value = 3.0
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.5
    noise.inputs["Detail"].default_value = 6.0
    mask = nt.nodes.new("ShaderNodeMath")
    mask.operation = "MULTIPLY"
    mask_gain = nt.nodes.new("ShaderNodeMath")
    mask_gain.operation = "MULTIPLY"
    mask_gain.inputs[1].default_value = 2.0
    clamp = nt.nodes.new("ShaderNodeMath")
    clamp.operation = "MINIMUM"
    clamp.inputs[1].default_value = 1.0
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Color"].default_value = (*tint, 1)
    emis.inputs["Strength"].default_value = strength
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(uv.outputs["UV"], off.inputs[0])
    nt.links.new(off.outputs["Vector"], dist.inputs[0])
    nt.links.new(dist.outputs["Value"], edge.inputs[1])
    nt.links.new(edge.outputs["Value"], edge_gain.inputs[0])
    nt.links.new(uv.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(edge_gain.outputs["Value"], mask.inputs[0])
    nt.links.new(noise.outputs["Fac"], mask.inputs[1])
    nt.links.new(mask.outputs["Value"], mask_gain.inputs[0])
    nt.links.new(mask_gain.outputs["Value"], clamp.inputs[0])
    nt.links.new(clamp.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


def shard_mesh(name, size):
    """An irregular tetrahedron: a rock, not a ball."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    pts = [Vector((1.0, 0.0, 0.0)), Vector((-0.5, 0.9, 0.1)), Vector((-0.4, -0.8, 0.0)), Vector((0.1, 0.1, 1.5))]
    vs = [bm.verts.new(p * size + Vector((rnd(-0.18, 0.18), rnd(-0.18, 0.18), rnd(-0.18, 0.18))) * size) for p in pts]
    for tri in ((0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)):
        bm.faces.new([vs[i] for i in tri])
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def volcano_mesh(name, rock_mat, glow_mat):
    """A cone of unit size (base radius 1, height 1), jagged, with a glowing crater cap as material 1."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=18, radius1=1.0, radius2=0.42, depth=1.0)
    for v in bm.verts:
        v.co.z += 0.5
        ang = math.atan2(v.co.y, v.co.x)
        jitter = 1.0 + 0.10 * math.sin(3 * ang + random.random()) + rnd(-0.05, 0.05)
        v.co.x *= jitter
        v.co.y *= jitter
        v.co.z *= 1.0 + rnd(-0.03, 0.03)
    for f in bm.faces:
        if f.calc_center_median().z > 0.97:
            f.material_index = 1
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(rock_mat)
    mesh.materials.append(glow_mat)
    return mesh


def quad_mesh(name, material):
    """A unit quad in the XY plane with a 0..1 UV map (the smoke falloff reads the UVs)."""
    m = bpy.data.meshes.new(name)
    m.from_pydata([(-0.5, -0.5, 0.0), (0.5, -0.5, 0.0), (0.5, 0.5, 0.0), (-0.5, 0.5, 0.0)], [], [(0, 1, 2, 3)])
    uv = m.uv_layers.new(name="UVMap")
    corners = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop in m.loops:
        uv.data[loop.index].uv = corners[loop.vertex_index]
    m.materials.append(material)
    return m


# ---------------------------------------------------------------- stage
GROUND_MAT = cracks_ground_material()
CRACK_NODE = GROUND_MAT.node_tree.nodes["CrackRadius"]
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -0.6))   # the far ground, under the displaced mesh
ground = bpy.context.active_object
ground.name = "GroundFar"
ground.data.materials.append(GROUND_MAT)

TERRAIN_MESH = bpy.data.meshes.new("TerrainMesh")
TERRAIN_MESH.from_pydata(np.stack([GXf, GYf, np.zeros_like(GXf)], axis=1).tolist(), [], GFACES)
TERRAIN_MESH.update()
TERRAIN_MESH.materials.append(GROUND_MAT)
TERRAIN = bpy.data.objects.new("Terrain", TERRAIN_MESH)
scene.collection.objects.link(TERRAIN)

ROCK_DARK = rock("VolcanicRock", (0.07, 0.06, 0.055))
SHARD_MESH = shard_mesh("ShardMesh", 1.0)
SHARD_MESH.materials.append(rock("ShardRock", (0.12, 0.08, 0.07)))
BLOB_MESH = bpy.data.meshes.new("LavaBlobMesh")
_bm = bmesh.new()
bmesh.ops.create_icosphere(_bm, subdivisions=1, radius=0.3)
_bm.to_mesh(BLOB_MESH)
_bm.free()
BLOB_MESH.materials.append(emissive("LavaBlob", (1.0, 0.42, 0.1), 9.0))
RING_MAT = emissive("ShockRing", (1.0, 0.6, 0.25), 6.0)
SMOKE_MAT = smoke_material("VolcanicSmoke", (0.30, 0.25, 0.23), 1.1)
DUST_MAT = smoke_material("ImpactDust", (0.20, 0.19, 0.18), 0.35)
SMOKE_MESH = quad_mesh("SmokePlane", SMOKE_MAT)
DUST_MESH = quad_mesh("DustPlane", DUST_MAT)
# a flat annulus on the ground, 1 unit radius, the emissive shock ring
RING_MESH = bpy.data.meshes.new("ShockRingMesh")
_bm = bmesh.new()
_n = 64
_outer = [_bm.verts.new((math.cos(2 * math.pi * i / _n), math.sin(2 * math.pi * i / _n), 0.0)) for i in range(_n)]
_inner = [_bm.verts.new((0.975 * math.cos(2 * math.pi * i / _n), 0.975 * math.sin(2 * math.pi * i / _n), 0.0)) for i in range(_n)]
for _i in range(_n):
    _j = (_i + 1) % _n
    _bm.faces.new((_outer[_i], _outer[_j], _inner[_j], _inner[_i]))
_bm.normal_update()
_bm.to_mesh(RING_MESH)
_bm.free()
RING_MESH.materials.append(RING_MAT)


class Pool:
    """Reusable objects: spawn() takes the next slot, each() moves the live ones and frees the finished."""

    def __init__(self, name, n, mesh, shadow=False):
        self.objs = []
        self.live = [None] * n
        self.cursor = 0
        for i in range(n):
            o = bpy.data.objects.new(f"{name}{i:03d}", mesh)
            scene.collection.objects.link(o)
            o.hide_render = True
            o.visible_shadow = shadow
            self.objs.append(o)

    def spawn(self, state):
        i = self.cursor
        self.cursor = (self.cursor + 1) % len(self.objs)
        self.live[i] = state
        self.objs[i].hide_render = False
        return state

    def each(self, step):
        for i, st in enumerate(self.live):
            if st is None:
                continue
            if not step(self.objs[i], st):
                self.objs[i].hide_render = True
                self.live[i] = None


LAVA = Pool("Lava", 240, BLOB_MESH)
ROCKS = Pool("VolcRock", 80, SHARD_MESH)
SHARDS = Pool("Shard", 40, SHARD_MESH)
SMOKE = Pool("Smoke", 110, SMOKE_MESH)
DUST = Pool("Dust", 60, DUST_MESH)
RINGS = Pool("Ring", 1, RING_MESH)

# six volcanoes, all behind the figure (y > 0); heights are low on purpose: the frame's top edge is
# about 0.29 x the distance above the camera, so taller cones push their plumes out of frame
VOLCANOES = [
    {"pos": (-11.0, 52.0), "h": 16.0, "r": 18.0},
    {"pos": (4.0, 40.0), "h": 14.0, "r": 16.0},
    {"pos": (14.0, 66.0), "h": 18.0, "r": 20.0},
    {"pos": (-24.0, 74.0), "h": 17.0, "r": 19.0},
    {"pos": (24.0, 92.0), "h": 20.0, "r": 22.0},
    {"pos": (-6.0, 100.0), "h": 22.0, "r": 24.0},
]
for i, v in enumerate(VOLCANOES):
    glow = emissive(f"CraterGlow{i}", (1.0, 0.5, 0.12), 8.0)
    mesh = volcano_mesh(f"VolcanoMesh{i}", ROCK_DARK, glow)
    o = bpy.data.objects.new(f"Volcano{i}", mesh)
    scene.collection.objects.link(o)
    o.location = (v["pos"][0], v["pos"][1], 0.0)
    o.scale = (v["r"], v["r"], v["h"])
    o.rotation_euler = (0.0, 0.0, rnd(0, 6.28))
    v["glow"] = glow
    v["crater"] = Vector((v["pos"][0], v["pos"][1], v["h"]))
    # the shock front leaves the foot at V_WAVE and reaches the volcano; it erupts a moment later
    dist_to_impact = (Vector((v["pos"][0], v["pos"][1], 0.0)) - IMPACT_XY).length
    v["dist"] = dist_to_impact
    v["t0"] = T_IMPACT + 0.08 + dist_to_impact / V_WAVE
    v["acc"] = {"lava": 0.0, "smoke": 0.0, "rock": 0.0}
    light = bpy.data.lights.new(f"CraterLight{i}", "POINT")
    light.color = (1.0, 0.45, 0.13)
    light.energy = 0.0
    light.shadow_soft_size = 4.0
    light.use_shadow = False
    lo = bpy.data.objects.new(f"CraterLight{i}", light)
    scene.collection.objects.link(lo)
    lo.location = (v["pos"][0], v["pos"][1], v["h"] + 1.5)
    v["light"] = light

# lights: key from the camera side (casts the only shadows), fill, warm rim from the volcanoes behind
bpy.ops.object.light_add(type="AREA", location=(12, -40, 30))
key = bpy.context.active_object
key.data.energy = 5200
key.data.size = 24
key.data.use_shadow = True
key.rotation_euler = (math.radians(44), 0, math.radians(18))
bpy.ops.object.light_add(type="AREA", location=(-20, -30, 10))
fill = bpy.context.active_object
fill.data.energy = 1800
fill.data.size = 14
fill.data.use_shadow = False
fill.rotation_euler = (math.radians(70), 0, math.radians(-40))
bpy.ops.object.light_add(type="AREA", location=(0, 40, 14))
rim = bpy.context.active_object
rim.data.energy = 2600
rim.data.size = 20
rim.data.color = (1.0, 0.55, 0.3)
rim.data.use_shadow = False
rim.rotation_euler = (math.radians(-75), 0, 0)   # emits toward -Y, down onto the figure
bpy.ops.object.light_add(type="POINT", location=(IMPACT_XY.x, IMPACT_XY.y - 1.5, 1.8))
flash = bpy.context.active_object
flash.data.energy = 0.0
flash.data.color = (1.0, 0.5, 0.2)
flash.data.shadow_soft_size = 2.0
flash.data.use_shadow = False

world = bpy.data.worlds.new("Sky")
world.use_nodes = True
scene.world = world
sky_bg = world.node_tree.nodes["Background"]
sky_bg.inputs["Color"].default_value = (0.02, 0.016, 0.022, 1)

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 50
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 24
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.rotation_mode = "QUATERNION"

scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = RW
scene.render.resolution_y = RH
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
scene.eevee.taa_render_samples = SAMPLES
scene.view_settings.view_transform = "Standard"


# ---------------------------------------------------------------- camera and per-frame world
def cam_distance(t):
    if t < 2.0:
        return D_START + (D_PUSH - D_START) * smooth_between(t, 0.0, 2.0)
    if t < 6.0:
        return D_PUSH
    return D_PUSH + (D_START - D_PUSH) * smooth_between(t, 6.0, 8.0)


def jitter(t, k):
    return math.sin(t * 47.0 + k) * 0.5 + math.sin(t * 19.0 + 2 * k) * 0.5


def shake_amp(t):
    if t < T_IMPACT or t > 5.5:
        return 0.0
    return 0.42 * math.exp(-(t - T_IMPACT) / 0.45)


def camera_pose(t):
    d = cam_distance(t)
    amp = shake_amp(t) + 0.03 * roar_env(t)
    ox = amp * jitter(t, 7)
    oz = amp * 0.8 * jitter(t, 8)
    loc = TARGET + Vector((ox, -d, CAM_Z - TARGET.z + oz))
    q = (TARGET - loc).to_track_quat("-Z", "Y")
    roll = 0.012 * shake_amp(t) * jitter(t, 9)
    q = q @ Quaternion((0.0, 0.0, 1.0), roll)
    return loc, q


def crack_radius(t):
    """The cracks grow behind the front, not with it."""
    s = t - T_IMPACT
    if s < 0:
        return 0.0
    return min(38.0 * s + 2.0, 175.0)


def eruption(v, t):
    """0..1: the volcano wakes when the front reaches it (a sharp onset, then it builds)."""
    since = t - v["t0"]
    if since < 0:
        return 0.0
    return smooth(since / 0.35) * (0.85 + 0.15 * clamp01(since / 3.0))


NOW = {"t": 0.0}
DUST_ACC = {"n": 0.0}


def lava_step(o, st, dt):
    st["t"] += dt
    if st["land"] is None:
        st["v"].z -= 22.0 * dt
        st["p"] += st["v"] * dt
        if st["p"].z <= 0.0:
            st["p"].z = 0.0
            st["land"] = st["t"]
            st["v"] = Vector((0.0, 0.0, 0.0))
    o.location = st["p"]
    fade = 1.0 if st["land"] is None else max(0.0, 1.0 - (st["t"] - st["land"]) / 1.0)
    o.scale = Vector((1, 1, 1)) * st["size"] * fade * (0.8 + 0.2 * math.sin(st["t"] * 30 + st["ph"]))
    return fade > 0.0 and st["t"] < 12.0


def rock_step(o, st, dt):
    """A rock falls and bounces on the ground as it is at this moment (the front may be under it)."""
    st["t"] += dt
    st["v"].z -= 24.0 * dt
    st["p"] += st["v"] * dt
    floor = float(ground_height(st["p"].x, st["p"].y, NOW["t"])) + st["size"] * 0.4
    if st["p"].z < floor:
        st["p"].z = floor
        st["v"].z *= -0.3
        st["v"].x *= 0.6
        st["v"].y *= 0.6
        st["spin"] *= 0.5
        st["bounces"] += 1
    st["rot"] += st["spin"] * dt
    o.location = st["p"]
    o.rotation_euler = (st["rot"].x, st["rot"].y, st["rot"].z)
    o.scale = Vector((st["size"], st["size"] * 0.8, st["size"] * 0.7)) * clamp01((st["life"] - st["t"]) / 0.8)
    return st["t"] < st["life"]


def smoke_step(o, st, dt):
    st["t"] += dt
    st["p"] += st["v"] * dt
    st["v"].x += 0.4 * dt
    k = clamp01(st["t"] / st["life"])
    s = st["s0"] + (st["s1"] - st["s0"]) * (1 - (1 - k) ** 2)
    o.location = st["p"]
    o.rotation_euler = (math.radians(90), 0.0, st["spin"] * st["t"])
    o.scale = Vector((s, s, s)) * (1.0 if k < 0.85 else (1.0 - k) / 0.15)
    return st["t"] < st["life"]


def dust_step(o, st, dt):
    st["t"] += dt
    st["p"] += st["v"] * dt
    st["v"] *= (1 - 1.6 * dt)
    st["p"].z = max(st["p"].z, 0.6)
    k = clamp01(st["t"] / st["life"])
    s = st["s0"] + (st["s1"] - st["s0"]) * k
    o.location = st["p"]
    o.rotation_euler = (math.radians(90), 0.0, st["spin"] * st["t"])
    o.scale = Vector((s, s, s)) * (1.0 - k)
    return st["t"] < st["life"]


def ring_step(o, st, dt):
    """The shock ring rides the front: it is centred on the foot and grows at V_WAVE."""
    st["t"] += dt
    o.location = Vector((IMPACT_XY.x, IMPACT_XY.y, 0.25))
    k = st["t"] / st["life"]
    sc = st["r0"] + (st["r1"] - st["r0"]) * (1 - (1 - clamp01(k)) ** 3)
    o.scale = (sc, sc, 0.2)
    return st["t"] < st["life"]


def spawn_impact():
    # shards and a little dust, once, from the point the foot lands
    for _ in range(28):
        size = rnd(0.12, 0.32)
        d = Vector((rnd(-1, 1), rnd(-1, 1), 0.0)).normalized()
        vel = d * rnd(3.0, 8.0) + Vector((0, 0, rnd(6.0, 10.0)))
        SHARDS.spawn({"p": IMPACT_XY + Vector((rnd(-0.6, 0.6), rnd(-0.6, 0.6), rnd(0.2, 0.8))), "v": vel,
                      "t": 0.0, "life": rnd(3.0, 4.2), "size": size, "bounces": 0,
                      "spin": Vector((rnd(-9, 9), rnd(-9, 9), rnd(-9, 9))),
                      "rot": Vector((rnd(0, 6), rnd(0, 6), rnd(0, 6)))})
    for _ in range(10):
        ang = rnd(0, 2 * math.pi)
        r = rnd(1.0, 2.2)
        DUST.spawn({"p": IMPACT_XY + Vector((r * math.cos(ang), r * math.sin(ang), rnd(0.2, 0.8))),
                    "v": Vector((math.cos(ang), math.sin(ang), 0.15)) * rnd(8.0, 13.0),
                    "t": 0.0, "life": rnd(2.2, 3.0), "s0": 1.5, "s1": rnd(6.0, 9.0), "spin": rnd(-0.6, 0.6)})
    RINGS.spawn({"t": 0.0, "life": 1.1, "r0": FRONT_R0, "r1": FRONT_R0 + V_WAVE * 1.1})


def spawn_front_dust(s):
    """Dust thrown up where the front is at this moment, so the wave is seen travelling."""
    R = FRONT_R0 + V_WAVE * s + rnd(-2.0, 2.0)
    a = rnd(0, 2 * math.pi)
    p = IMPACT_XY + Vector((R * math.cos(a), R * math.sin(a), 0.0))
    p.z = float(ground_height(p.x, p.y, NOW["t"])) + 0.6
    DUST.spawn({"p": p, "v": Vector((math.cos(a), math.sin(a), 0.0)) * rnd(3.0, 6.0) + Vector((0, 0, rnd(1.0, 2.0))),
                "t": 0.0, "life": rnd(2.2, 3.2), "s0": 2.0, "s1": rnd(6.0, 9.0), "spin": rnd(-0.5, 0.5)})


def set_world(t, dt):
    NOW["t"] = t
    s = t - T_IMPACT
    if s >= 0 and not getattr(set_world, "impact_spawned", False):
        set_world.impact_spawned = True
        spawn_impact()
    if 0.0 <= s < 1.6:
        DUST_ACC["n"] += 14.0 * dt
        while DUST_ACC["n"] >= 1.0:
            DUST_ACC["n"] -= 1.0
            spawn_front_dust(s)

    CRACK_NODE.outputs[0].default_value = crack_radius(t)
    flash.data.energy = 1800.0 * math.exp(-s / 0.12) if s >= 0 else 0.0

    glow_sum = 0.0
    for i, v in enumerate(VOLCANOES):
        e = eruption(v, t)
        glow_sum += e
        since = t - v["t0"]
        flare = 1.0 + 2.0 * math.exp(-since / 0.25) if since >= 0 else 1.0   # the burst at the onset
        flick = 0.85 + 0.15 * math.sin(t * 9.0 + i * 1.7)
        v["glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0 * e * flare * flick
        v["light"].energy = 9000.0 * e * flare * flick
        if e <= 0.0:
            continue
        cr = v["crater"]
        v["acc"]["lava"] += 60.0 * e * dt
        v["acc"]["rock"] += 8.0 * e * dt
        v["acc"]["smoke"] += 6.5 * e * dt
        for _ in range(int(v["acc"]["lava"])):
            v["acc"]["lava"] -= 1.0
            LAVA.spawn({"p": cr + Vector((rnd(-0.6, 0.6) * v["r"] * 0.12, rnd(-0.6, 0.6) * v["r"] * 0.12, 0.3)),
                        "v": Vector((rnd(-5, 5), rnd(-5, 5), rnd(18, 28) * (0.75 + 0.25 * e))),
                        "t": 0.0, "land": None, "size": rnd(0.25, 0.55), "ph": rnd(0, 6)})
        for _ in range(int(v["acc"]["rock"])):
            v["acc"]["rock"] -= 1.0
            ROCKS.spawn({"p": cr + Vector((0, 0, 0.5)),
                         "v": Vector((rnd(-7, 7), rnd(-7, 7), rnd(20, 32) * (0.8 + 0.2 * e))),
                         "t": 0.0, "life": rnd(4.0, 6.0), "size": rnd(0.5, 1.3), "bounces": 0,
                         "spin": Vector((rnd(-6, 6), rnd(-6, 6), rnd(-6, 6))),
                         "rot": Vector((rnd(0, 6), rnd(0, 6), rnd(0, 6)))})
        for _ in range(int(v["acc"]["smoke"])):
            v["acc"]["smoke"] -= 1.0
            SMOKE.spawn({"p": cr + Vector((rnd(-1.0, 1.0), rnd(-1.0, 1.0), 0.5)),
                         "v": Vector((rnd(1.5, 3.5), rnd(-0.6, 0.6), rnd(3.5, 5.5))),
                         "t": 0.0, "life": rnd(5.0, 7.0), "s0": rnd(3.0, 4.0), "s1": rnd(14.0, 20.0),
                         "spin": rnd(-0.3, 0.3)})

    LAVA.each(lambda o, st: lava_step(o, st, dt))
    ROCKS.each(lambda o, st: rock_step(o, st, dt))
    SHARDS.each(lambda o, st: rock_step(o, st, dt))
    SMOKE.each(lambda o, st: smoke_step(o, st, dt))
    DUST.each(lambda o, st: dust_step(o, st, dt))
    RINGS.each(lambda o, st: ring_step(o, st, dt))

    G = clamp01(0.55 * glow_sum / len(VOLCANOES) + 0.9 * math.exp(-max(0.0, s) / 0.15) * (1 if s >= 0 else 0))
    sky_bg.inputs["Color"].default_value = (0.02 + 0.2 * G, 0.014 + 0.065 * G, 0.02 + 0.02 * G, 1)


DT_STEP = 1.0 / FPS
SOLE_MIN = {"before": 9.0, "at_impact": 9.0, "now": 0.0}


def set_frame(t):
    out = deform(t)
    sole = float(out[FOOT_L, 2].min())
    SOLE_MIN["now"] = sole
    if t < T_IMPACT - 1e-6:
        SOLE_MIN["before"] = min(SOLE_MIN["before"], sole)
    elif t < T_IMPACT + 1 / FPS:
        SOLE_MIN["at_impact"] = sole
    terrain_update(t)
    set_world(t, DT_STEP)
    loc, q = camera_pose(t)
    cam.location = loc
    cam.rotation_quaternion = q
    bpy.context.view_layer.update()


# the framing must return exactly to the start
loc0, q0 = camera_pose(0.0)
loc_end, q_end = camera_pose(8.0)
assert (loc0 - loc_end).length < 1e-9 and abs(q0.dot(q_end)) > 1 - 1e-9, "the last frame must match the first"
print("CAM start", tuple(round(c, 6) for c in loc0), "end", tuple(round(c, 6) for c in loc_end))
assert abs(cam_distance(0.0) - cam_distance(8.0)) < 1e-9, "camera must return to its start distance"
print("VOLCANO onsets", [round(v["t0"], 2) for v in VOLCANOES], "distances", [round(v["dist"], 1) for v in VOLCANOES])

# ---------------------------------------------------------------- render
if STILLS:
    targets = {round(x * FPS): x for x in STILLS}
    last = max(targets)
else:
    targets = {f: f / FPS for f in range(NFRAMES)}
    last = NFRAMES - 1

rest_err = float(np.abs(deform(0.0) - V0).max())
assert rest_err < 1e-6, f"the rig must leave the figure untouched at rest (err {rest_err})"
terrain_update(0.0)

if "--weight-debug" in argv:
    # paint every vertex with its strongest bone (rest pose), to check the weights by eye and by numbers
    dominant = W.argmax(axis=1)
    palette = np.random.RandomState(3).rand(len(BONES), 3) * 0.8 + 0.2
    for b, name in enumerate(BONES):
        pts = V0[dominant == b]
        if len(pts) == 0:
            print("WEIGHT", f"{name:12s}", "n 0")
            continue
        print("WEIGHT", f"{name:12s}", "n", len(pts),
              "x", round(pts[:, 0].min(), 2), round(pts[:, 0].max(), 2),
              "y", round(pts[:, 1].min(), 2), round(pts[:, 1].max(), 2),
              "z", round(pts[:, 2].min(), 2), round(pts[:, 2].max(), 2))
    colour = me.color_attributes.new("bonecolor", "FLOAT_COLOR", "POINT")
    for i in range(N):
        colour.data[i].color = (*palette[dominant[i]], 1.0)
    dmat = bpy.data.materials.new("BoneDebug")
    dmat.use_nodes = True
    dnt = dmat.node_tree
    attr = dnt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "bonecolor"
    dnt.links.new(attr.outputs["Color"], dnt.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.clear()
    me.materials.append(dmat)
    for o in bpy.data.objects:
        if o.name.startswith(("Volcano", "Terrain", "GroundFar")):
            o.hide_render = True
    deform(0.0)
    loc0, q0 = camera_pose(0.0)                 # the normal loop places the camera in set_frame; do it here too
    cam.location = loc0
    cam.rotation_quaternion = q0
    bpy.context.view_layer.update()
    scene.render.filepath = str(FRAMES / "weights_front.png")
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("WEIGHT DEBUG written", FRAMES / "weights_front.png", flush=True)
    sys.exit(0)

for f in range(last + 1):
    t = f / FPS
    set_frame(t)
    if f in targets:
        name = f"still_{targets[f]:.2f}s.jpg" if STILLS else f"f{f:04d}.jpg"
        scene.render.filepath = str(FRAMES / name)
        bpy.ops.render.render(write_still=True)
        print("rendered", name, f"sole_min={SOLE_MIN['now']:.3f}", flush=True)
print("SOLE before impact (min z of the lifted foot)", round(SOLE_MIN["before"], 4),
      "at impact", round(SOLE_MIN["at_impact"], 4))
print("done", FRAMES)
