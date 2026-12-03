"""Flight clip: an original Mario-style hero flies Superman-style through a storm. 9:16, 8 s.

2.5D here means a solid 3D character shot from the side by a long-lens camera that tracks him,
with the clouds in real depth layers so the parallax does the work a flat sprite stack would.

Run (look check, half size):
    blender -b -P tools/blender/flight_clip.py -- --still 60 --out DIR --scale 50 --samples 16
Run (everything):
    blender -b -P tools/blender/flight_clip.py -- --render --out DIR

Every motion is computed here, not hand-keyed: the flight path, a spring-damped camera, a
position-based cape (baked to shape keys so motion blur sees it), and a lightning schedule that
drives the bolts, the flash lights, the cloud glow and the sky together.
"""
import argparse
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

FPS = 30
FRAMES = 240                       # 8.0 s
RES = (1080, 1920)
LENS = 50.0
SENSOR_H = 36.0                    # sensor_fit VERTICAL: vertical field is 36/50 of the depth
HALF_H = 0.5 * SENSOR_H / LENS     # half frame height per unit of depth (0.36)
HALF_W = HALF_H * RES[0] / RES[1]  # half frame width per unit of depth (0.2025)
CAM_Y = -14.0
CLOSEUP = False
OPT = dict(blur=True, bloom=True, shadow=True)


# ----------------------------------------------------------------------------- small maths

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def mixc(c1, c2, t):
    return tuple(lerp(a, b, t) for a, b in zip(c1, c2))


def tof(frame):
    return (frame - 1) / FPS


# ----------------------------------------------------------------------------- the story clock

def storm(t):
    """0 in the open sky, 1 inside the thunderhead, back to 0 as he climbs out of it."""
    return smooth(1.5, 3.0, t) * (1.0 - smooth(5.8, 6.8, t))


def gold(t):
    """The sun he breaks out into."""
    return smooth(6.1, 7.4, t)


def mist_amount(t):
    """How much cloud is between the lens and the hero: two walls he punches through."""
    a = math.exp(-((t - 2.35) / 0.30) ** 2) * 0.92
    b = math.exp(-((t - 6.55) / 0.32) ** 2) * 0.78
    c = 0.12 * storm(t)
    return max(a, b, c)


# lightning: time, screen x (fraction of frame width from centre), distance from the camera,
# top / bottom of the bolt as a fraction of frame height, core radius, power, visible bolt?
BOLTS = [
    dict(t=2.12, sx=0.05, d=24.0, top=0.50, bot=0.05, th=0.0, power=0.35, show=False),
    dict(t=3.00, sx=0.31, d=30.0, top=0.60, bot=-0.10, th=0.07, power=0.45),
    dict(t=3.68, sx=-0.30, d=15.0, top=0.60, bot=-0.30, th=0.11, power=0.65, branches=3),
    dict(t=4.40, sx=0.22, d=17.5, top=0.62, bot=-0.50, th=0.20, power=1.00, branches=4, big=True),
    dict(t=5.12, sx=-0.33, d=24.0, top=0.60, bot=-0.05, th=0.08, power=0.50),
    dict(t=5.24, sx=0.36, d=20.0, top=0.60, bot=-0.20, th=0.09, power=0.55),
    dict(t=5.86, sx=-0.04, d=19.0, top=0.62, bot=-0.55, th=0.13, power=0.80, branches=3),
]
PAT_SMALL = [1.0, 0.35, 0.85, 0.5, 0.25, 0.12, 0.05]
PAT_BIG = [1.0, 0.45, 1.0, 0.85, 0.55, 0.95, 0.5, 0.35, 0.22, 0.12, 0.06, 0.02]
T_HIT = 4.40                       # the close strike the hero reacts to


def bolt_amp(i, frame):
    ev = BOLTS[i]
    k = frame - (round(ev["t"] * FPS) + 1)
    pat = PAT_BIG if ev.get("big") else PAT_SMALL
    return pat[k] if 0 <= k < len(pat) else 0.0


def flash_at(frame):
    return min(1.3, sum(BOLTS[i]["power"] * bolt_amp(i, frame) for i in range(len(BOLTS))))


# ----------------------------------------------------------------------------- flight path

SUB = 10
DT = 1.0 / (FPS * SUB)


def speed(t):
    return 9.0 + 1.0 * smooth(0, 1.2, t) + 3.4 * smooth(5.9, 6.7, t)


def climb(t):
    deg = 13 + 3 * math.sin(2 * math.pi * t / 2.4) + 12 * smooth(5.7, 6.7, t) - 4 * smooth(7.3, 8.0, t)
    return math.radians(deg)


def _integrate():
    n = FRAMES * SUB + 2
    xs, zs = [0.0], [0.0]
    for k in range(n):
        t = k * DT
        xs.append(xs[-1] + speed(t) * math.cos(climb(t)) * DT)
        zs.append(zs[-1] + speed(t) * math.sin(climb(t)) * DT)
    return xs, zs


PX, PZ = _integrate()


def _at(arr, t):
    u = clamp(t, 0.0, (len(arr) - 2) * DT) / DT
    i = int(u)
    return lerp(arr[i], arr[i + 1], u - i)


def hero_xz(t):
    bob = 0.20 * math.sin(2 * math.pi * t / 1.15) + 0.07 * math.sin(2 * math.pi * t / 0.43 + 1.0)
    tau = t - T_HIT
    flinch = -0.28 * math.exp(-tau / 0.16) if tau > 0 else 0.0
    return _at(PX, t), _at(PZ, t) + bob + flinch


def _camera_track():
    """Critically damped follow with velocity feed-forward: no steady lag, but it still trails
    his changes of speed instead of being nailed to him."""
    w = 5.0
    cx = hero_xz(0)[0] + 0.95 + 1.0
    cz = hero_xz(0)[1] + 0.55
    vx = vz = 0.0
    xs, zs = [], []
    for k in range(FRAMES * SUB + 2):
        t = k * DT
        v, c = speed(t), climb(t)
        tx = _at(PX, t) + 0.95 + (2 / w) * v * math.cos(c)
        tz = _at(PZ, t) + 0.55 - 1.9 * smooth(6.2, 7.6, t) + (2 / (w * 0.9)) * v * math.sin(c)
        ax = w * w * (tx - cx) - 2 * w * vx
        az = (w * 0.9) ** 2 * (tz - cz) - 2 * (w * 0.9) * vz
        vx += ax * DT
        vz += az * DT
        cx += vx * DT
        cz += vz * DT
        xs.append(cx)
        zs.append(cz)
    xs.append(xs[-1])
    zs.append(zs[-1])
    return xs, zs


CX, CZ = _camera_track()


def cam_dist(t):
    return -CAM_Y + 2.2 * smooth(6.3, 7.9, t)


def cam_shake(t):
    """Small rattle on every strike, big on the close one."""
    dx = dz = roll = 0.0
    for ev in BOLTS:
        tau = t - ev["t"]
        if tau < 0 or tau > 1.2:
            continue
        amp = 0.30 * ev["power"] ** 2 if ev.get("big") else 0.05 * ev["power"]
        env = amp * math.exp(-tau / 0.16)
        dx += env * math.sin(tau * 62 + 1.0)
        dz += env * math.sin(tau * 71)
        roll += env * 0.6 * math.sin(tau * 53 + 2.0)
    return dx, dz, roll


def cam_state(t):
    sx, sz, sr = cam_shake(t)
    return _at(CX, t) + sx, _at(CZ, t) + sz, cam_dist(t), sr


def world_pt(t, sx, sy, d):
    """The world point that lands at (sx, sy) of the frame, d in front of the lens, at time t."""
    cx, cz, _, _ = cam_state(t)
    return Vector((cx + sx * 2 * HALF_W * d, CAM_Y + d, cz + sy * 2 * HALF_H * d))


# ----------------------------------------------------------------------------- hero motion

def hero_pose(t):
    """Everything about how he moves, as plain numbers. Angles in radians."""
    tau = t - T_HIT
    hit = math.exp(-tau / 0.14) * math.cos(tau * 34) if tau > 0 else 0.0   # damped shudder
    glance = smooth(T_HIT - 0.02, T_HIT + 0.10, t) * (1 - smooth(T_HIT + 0.50, T_HIT + 1.05, t))
    barrel = 2 * math.pi * smooth(6.55, 7.45, t)
    launch = math.exp(-t / 0.35)
    hx, hz = hero_xz(t)
    p = dict(
        loc=(hx, 0.12 * math.sin(2 * math.pi * t / 2.2), hz),
        roll=math.radians(9 + 5 * math.sin(2 * math.pi * t / 1.9 + 0.5) + 15 * hit) + barrel,
        pitch=-climb(t) + math.radians(2.5 * math.sin(2 * math.pi * t / 1.15 + 0.6)),
        yaw=math.radians(3 * math.sin(2 * math.pi * t / 2.6)),
        scale=(1 + 0.12 * launch - 0.09 * hit, 1 - 0.05 * launch + 0.045 * hit, 1 - 0.05 * launch + 0.045 * hit),
        head_yaw=math.radians(-24 + 7 * math.sin(2 * math.pi * t / 1.7) + 62 * glance
                              - 10 * smooth(6.2, 7.2, t) * (1 - smooth(7.2, 7.9, t))),
        head_pitch=math.radians(2 + 4 * math.sin(2 * math.pi * t / 1.15 + 1.2) - 8 * smooth(5.8, 6.9, t)
                                + 12 * glance),
        head_roll=math.radians(-7),
        eye=1.0 + 0.55 * glance,
    )
    flutter = 2 * math.pi * t / 0.62
    p["lead_sh"] = (0.0, math.radians(-41 + 3 * math.sin(2 * math.pi * t / 1.3) - 8 * smooth(5.8, 6.6, t)), math.radians(-5))
    p["lead_el"] = (0.0, math.radians(20 + 4 * math.sin(2 * math.pi * t / 1.3 + 0.8)), 0.0)
    p["trail_sh"] = (0.0, math.radians(18 + 5 * math.sin(2 * math.pi * t / 1.6 + 1.5)), math.pi - math.radians(16))
    p["trail_el"] = (0.0, math.radians(-30 + 8 * math.sin(2 * math.pi * t / 1.6 + 2.0)), 0.0)
    p["hip_n"] = (0.0, math.radians(10 + 6 * math.sin(flutter)), math.pi + math.radians(7))
    p["kn_n"] = (0.0, math.radians(-26 + 14 * math.sin(flutter + 1.0)), 0.0)
    p["hip_f"] = (0.0, math.radians(4 + 5 * math.sin(flutter + 2.4)), math.pi - math.radians(9))
    p["kn_f"] = (0.0, math.radians(-38 + 12 * math.sin(flutter + 3.3)), 0.0)
    return p


def hero_matrix(t):
    p = hero_pose(t)
    m = Euler((p["roll"], p["pitch"], p["yaw"]), "XYZ").to_matrix().to_4x4()
    m.translation = Vector(p["loc"])
    return m


# ----------------------------------------------------------------------------- scene plumbing

def setup_scene(scale, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    r = sc.render
    r.engine = "BLENDER_EEVEE_NEXT"
    r.fps = FPS
    sc.frame_start, sc.frame_end = 1, FRAMES
    r.resolution_x, r.resolution_y = RES
    r.resolution_percentage = scale
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    sc.eevee.taa_render_samples = samples
    if hasattr(sc.eevee, "use_raytracing"):
        sc.eevee.use_raytracing = False
    if hasattr(r, "use_motion_blur"):
        r.use_motion_blur = OPT["blur"]
        r.motion_blur_shutter = 0.16
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    return sc


def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def joint(name, parent, loc, rot=(0, 0, 0)):
    ob = link(bpy.data.objects.new(name, None), parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def principled(name, color, rough=0.55, metallic=0.0, emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


def set_blended(m):
    """Soft transparency. DITHERED, not BLENDED: blended surfaces get no motion vectors, so with
    motion blur on they smear (the sun came out as a pill). TAA averages the dither away."""
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "DITHERED"
    m.use_backface_culling = False


def mesh_obj(name, bm, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth_shade=True):
    if smooth_shade:
        for f in bm.faces:
            f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        me.materials.append(mat)
    link(ob, parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def ellipsoid(name, radii, mat, parent, loc, rot=(0, 0, 0), seg=24):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1.0,
                              matrix=Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0)))
    return mesh_obj(name, bm, mat, parent, loc, rot)


def capsule_x(name, length, r0, r1, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    """A rounded limb from x=0 to x=length in its own frame, so a joint at its end bends it."""
    bm = bmesh.new()
    m = Matrix.Translation((length / 2, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=r0, radius2=r1,
                          depth=length, matrix=m)
    for x, r in ((0.0, r0), (length, r1)):
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=r,
                                  matrix=Matrix.Translation((x, 0, 0)))
    return mesh_obj(name, bm, mat, parent, loc, rot)


def key_xform(ob, frame, loc=True, rot=True, scale=False):
    if loc:
        ob.keyframe_insert("location", frame=frame)
    if rot:
        ob.keyframe_insert("rotation_euler", frame=frame)
    if scale:
        ob.keyframe_insert("scale", frame=frame)


# ----------------------------------------------------------------------------- the hero

def build_hero():
    M = dict(
        skin=principled("skin", (0.80, 0.40, 0.26), 0.5),
        nose=principled("nose", (0.86, 0.30, 0.20), 0.45),
        shirt=principled("shirt", (0.90, 0.90, 0.92), 0.65),
        blue=principled("overalls", (0.012, 0.075, 0.62), 0.6),
        cap=principled("cap", (1.0, 0.58, 0.02), 0.5),
        white=principled("glove", (0.95, 0.95, 0.95), 0.55),
        boot=principled("boot", (0.16, 0.06, 0.02), 0.55),
        hair=principled("hair", (0.04, 0.016, 0.008), 0.6),
        eye=principled("eye", (0.95, 0.95, 0.95), 0.2),
        pupil=principled("pupil", (0.01, 0.015, 0.03), 0.2),
        button=principled("button", (1.0, 0.7, 0.05), 0.35, emit=(1.0, 0.6, 0.05), emit_strength=0.4),
        bolt=principled("emblem", (0.85, 0.02, 0.02), 0.4),
    )
    root = joint("hero", None, (0, 0, 0))
    ellipsoid("torso", (0.62, 0.40, 0.38), M["shirt"], root, (0.05, 0, 0))
    ellipsoid("overalls", (0.50, 0.435, 0.415), M["blue"], root, (-0.20, 0, -0.005))
    for s in (-1, 1):
        ellipsoid(f"strap{s}", (0.34, 0.05, 0.43), M["blue"], root, (0.22, 0.23 * s, 0), (0, math.radians(-6), 0))
        ellipsoid(f"button{s}", (0.07, 0.04, 0.07), M["button"], root, (0.30, 0.23 * s, -0.40), (0, 0, 0), 12)

    head = joint("head", root, (0.84, 0, 0.04))
    ellipsoid("skull", (0.50, 0.48, 0.47), M["skin"], head, (0, 0, 0), seg=32)
    ellipsoid("nose", (0.17, 0.15, 0.15), M["nose"], head, (0.47, 0, -0.04), seg=20)
    for s in (-1, 1):
        ellipsoid(f"stache{s}", (0.10, 0.15, 0.075), M["hair"], head, (0.43, 0.115 * s, -0.17),
                  (math.radians(18 * s), 0, math.radians(-10 * s)), 16)
        ellipsoid(f"eye{s}", (0.05, 0.085, 0.125), M["eye"], head, (0.455, 0.165 * s, 0.10), seg=16)
        ellipsoid(f"brow{s}", (0.035, 0.11, 0.035), M["hair"], head, (0.44, 0.165 * s, 0.265),
                  (math.radians(-16 * s), 0, 0), 12)
        ellipsoid(f"ear{s}", (0.07, 0.06, 0.11), M["skin"], head, (-0.02, 0.485 * s, -0.02), seg=14)
        ellipsoid(f"burn{s}", (0.13, 0.07, 0.17), M["hair"], head, (-0.12, 0.43 * s, -0.10), seg=14)
    ellipsoid("napehair", (0.26, 0.34, 0.20), M["hair"], head, (-0.30, 0, -0.18), seg=16)
    ellipsoid("cap-dome", (0.54, 0.52, 0.42), M["cap"], head, (-0.02, 0, 0.14), seg=32)
    ellipsoid("cap-brim", (0.36, 0.38, 0.045), M["cap"], head, (0.40, 0, 0.24), (0, math.radians(7), 0), 28)
    ellipsoid("cap-disc", (0.025, 0.155, 0.155), M["eye"], head, (0.435, 0, 0.385), (0, math.radians(-32), 0), 24)
    # the emblem: a red lightning bolt standing on the white disc
    bm = bmesh.new()
    pts = [(0.05, 0.16), (-0.09, -0.01), (-0.01, -0.01), (-0.07, -0.17), (0.09, 0.02), (0.01, 0.02), (0.08, 0.16)]
    verts = [bm.verts.new((0.0, -u * 0.9, v * 0.9)) for u, v in pts]
    face = bm.faces.new(verts)
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    moved = [e for e in res["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0.03, 0, 0), verts=moved)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh_obj("cap-bolt", bm, M["bolt"], head, (0.455, 0, 0.386), (0, math.radians(-32), 0), smooth_shade=False)
    pupils = []
    for s in (-1, 1):
        pupils.append(ellipsoid(f"pupil{s}", (0.028, 0.05, 0.08), M["pupil"], head, (0.495, 0.165 * s, 0.10), seg=14))

    arm = {}
    for tag, y, rot in (("lead", -0.46, (0, 0, 0)), ("trail", 0.46, (0, 0, math.pi))):
        sh = joint(f"sh_{tag}", root, (0.32, y, 0.02), rot)
        capsule_x(f"arm-{tag}", 0.62, 0.145, 0.13, M["shirt"], sh)
        el = joint(f"el_{tag}", sh, (0.62, 0, 0))
        capsule_x(f"fore-{tag}", 0.48, 0.125, 0.115, M["shirt"], el)
        ellipsoid(f"glove-{tag}", (0.20, 0.19, 0.19), M["white"], el, (0.58, 0, 0), seg=20)
        ellipsoid(f"thumb-{tag}", (0.09, 0.07, 0.07), M["white"], el, (0.54, 0, 0.17), seg=12)
        arm[tag] = (sh, el)
    leg = {}
    for tag, y in (("n", -0.20), ("f", 0.20)):
        hip = joint(f"hip_{tag}", root, (-0.58, y, -0.04), (0, 0, math.pi))
        capsule_x(f"thigh-{tag}", 0.48, 0.175, 0.155, M["blue"], hip)
        kn = joint(f"kn_{tag}", hip, (0.48, 0, 0))
        capsule_x(f"shin-{tag}", 0.46, 0.155, 0.135, M["blue"], kn)
        ellipsoid(f"boot-{tag}", (0.30, 0.17, 0.15), M["boot"], kn, (0.58, 0, -0.02), seg=20)
        leg[tag] = (hip, kn)
    return dict(root=root, head=head, arm=arm, leg=leg, pupils=pupils)


def animate_hero(h):
    for f in range(1, FRAMES + 1):
        t = tof(f)
        p = hero_pose(t)
        r = h["root"]
        r.location = p["loc"]
        r.rotation_euler = (p["roll"], p["pitch"], p["yaw"])
        r.scale = p["scale"]
        key_xform(r, f, scale=True)
        hd = h["head"]
        hd.rotation_euler = (p["head_roll"], p["head_pitch"], p["head_yaw"])
        key_xform(hd, f, loc=False)
        for tag, key_sh, key_el in (("lead", "lead_sh", "lead_el"), ("trail", "trail_sh", "trail_el")):
            sh, el = h["arm"][tag]
            sh.rotation_euler = p[key_sh]
            el.rotation_euler = p[key_el]
            key_xform(sh, f, loc=False)
            key_xform(el, f, loc=False)
        for tag in ("n", "f"):
            hip, kn = h["leg"][tag]
            hip.rotation_euler = p[f"hip_{tag}"]
            kn.rotation_euler = p[f"kn_{tag}"]
            key_xform(hip, f, loc=False)
            key_xform(kn, f, loc=False)
        for pu in h["pupils"]:
            pu.scale = (1.0, p["eye"], p["eye"])
            pu.keyframe_insert("scale", frame=f)


# ----------------------------------------------------------------------------- the cape

def build_cape():
    cols, rows = 7, 12
    width, seg = 0.98, 0.19
    col_w = width / (cols - 1)

    def anchors(t):
        m = hero_matrix(t)
        return [m @ Vector((0.34, (c / (cols - 1) - 0.5) * width, 0.36 - 0.6 * (c / (cols - 1) - 0.5) * width)) for c in range(cols)]

    # simulate: position-based dynamics in world space
    sub, iters = 4, 6
    dt = 1.0 / (FPS * sub)
    a0 = anchors(0.0)
    pos = [[a0[c] + Vector((-seg * r, 0.0, -0.04 * r)) for c in range(cols)] for r in range(rows)]
    prev = [[v.copy() for v in row] for row in pos]
    frames_pos = []
    for f in range(1, FRAMES + 1):
        for s in range(sub):
            t = tof(f) + s * dt
            anc = anchors(t)
            for r in range(1, rows):
                for c in range(cols):
                    p, q = pos[r][c], prev[r][c]
                    vel = (p - q) * 0.985
                    # a little weight, and flutter that grows toward the free end
                    wob = Vector((noise.noise((c * 0.7, r * 0.5, t * 2.3)),
                                  noise.noise((c * 0.7 + 9, r * 0.5, t * 2.9)),
                                  noise.noise((c * 0.7 - 9, r * 0.5, t * 2.6)))) * (1.5 * r / rows)
                    ph = 2 * math.pi * (r / rows * 1.3 - t * 0.95 + c * 0.04)
                    acc = Vector((0, 0.6 * math.sin(ph + 1.3), -1.2 + 1.4 * math.sin(ph))) * (r / rows) * 5.0 + Vector((0, 0, -1.2)) + wob * 12.0
                    prev[r][c] = p.copy()
                    pos[r][c] = p + vel + acc * dt * dt
            for c in range(cols):
                pos[0][c] = anc[c].copy()
                prev[0][c] = anc[c].copy()
            for _ in range(iters):
                for r in range(rows):
                    for c in range(cols):
                        for dr, dc, rest in ((1, 0, seg), (0, 1, col_w), (1, 1, math.hypot(seg, col_w)),
                                             (1, -1, math.hypot(seg, col_w)), (2, 0, seg * 2)):
                            r2, c2 = r + dr, c + dc
                            if not (0 <= r2 < rows and 0 <= c2 < cols):
                                continue
                            a, b = pos[r][c], pos[r2][c2]
                            d = b - a
                            L = d.length
                            if L < 1e-6:
                                continue
                            k = (L - rest) / L
                            wa = 0.0 if r == 0 else 0.5
                            wb = 0.5
                            if r == 0:
                                wb = 1.0
                            pos[r][c] = a + d * k * wa
                            pos[r2][c2] = b - d * k * wb
                for c in range(cols):
                    pos[0][c] = anc[c].copy()
        frames_pos.append([[v.copy() for v in row] for row in pos])

    me = bpy.data.meshes.new("cape")
    verts = [v for row in frames_pos[0] for v in row]
    faces = [(r * cols + c, r * cols + c + 1, (r + 1) * cols + c + 1, (r + 1) * cols + c)
             for r in range(rows - 1) for c in range(cols - 1)]
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for poly in me.polygons:
        poly.use_smooth = True
    mat = bpy.data.materials.new("cape")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    red = nt.nodes.new("ShaderNodeBsdfPrincipled")
    red.inputs["Base Color"].default_value = (0.80, 0.012, 0.02, 1)
    red.inputs["Roughness"].default_value = 0.5
    red.inputs["Emission Color"].default_value = (0.8, 0.01, 0.015, 1)
    red.inputs["Emission Strength"].default_value = 0.25
    inner = nt.nodes.new("ShaderNodeBsdfPrincipled")
    inner.inputs["Base Color"].default_value = (1.0, 0.50, 0.03, 1)
    inner.inputs["Roughness"].default_value = 0.5
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mixer = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mixer.inputs["Fac"])
    nt.links.new(inner.outputs["BSDF"], mixer.inputs[1])
    nt.links.new(red.outputs["BSDF"], mixer.inputs[2])
    nt.links.new(mixer.outputs["Shader"], out.inputs["Surface"])
    me.materials.append(mat)
    ob = link(bpy.data.objects.new("cape", me))
    ob.shape_key_add(name="basis", from_mix=False)
    blocks = []
    for i, fp in enumerate(frames_pos):
        kb = ob.shape_key_add(name=f"f{i + 1:03d}", from_mix=False)
        for j, v in enumerate(v for row in fp for v in row):
            kb.data[j].co = v
        blocks.append(kb)
    for i, kb in enumerate(blocks):
        f = i + 1
        for ff, val in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
            if ff < 1 or ff > FRAMES:
                continue
            kb.value = val
            kb.keyframe_insert("value", frame=ff)
    return ob


# ----------------------------------------------------------------------------- clouds

TINT = {
    "calm": dict(light=(0.95, 0.96, 1.0), shade=(0.50, 0.64, 0.92), emit=0.38),
    "storm": dict(light=(0.30, 0.31, 0.40), shade=(0.035, 0.04, 0.065), emit=0.50),
    "gold": dict(light=(1.0, 0.66, 0.34), shade=(0.46, 0.26, 0.42), emit=0.55),
}
FLASH_RGB = (0.62, 0.74, 1.0)


def tint(t, flash):
    s, g = storm(t), gold(t)
    c = {k: mixc(mixc(TINT["calm"][k], TINT["storm"][k], s) if k != "emit" else (lerp(TINT["calm"]["emit"], TINT["storm"]["emit"], s),),
                 TINT["gold"][k] if k != "emit" else (TINT["gold"]["emit"],), g)
         for k in ("light", "shade", "emit")}
    light = mixc(c["light"], FLASH_RGB, clamp(flash * 0.45))
    shade = mixc(c["shade"], tuple(v * 0.7 for v in FLASH_RGB), clamp(flash * 0.40))
    return light, shade, c["emit"][0] * (1 + 1.3 * flash)


def sky(t, flash):
    s, g = storm(t), gold(t)
    top = mixc(mixc((0.07, 0.27, 0.78), (0.012, 0.014, 0.03), s), (0.10, 0.20, 0.52), g)
    bot = mixc(mixc((0.55, 0.76, 1.0), (0.07, 0.08, 0.12), s), (1.0, 0.52, 0.16), g)
    return mixc(top, FLASH_RGB, clamp(flash * 0.35)), mixc(bot, FLASH_RGB, clamp(flash * 0.5))


def cloud_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    light = nt.nodes.new("ShaderNodeRGB")
    light.name = "cl_light"
    shade = nt.nodes.new("ShaderNodeRGB")
    shade.name = "cl_shade"
    emit = nt.nodes.new("ShaderNodeValue")
    emit.name = "cl_emit"
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = -0.65
    rng.inputs["From Max"].default_value = 0.95
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    info = nt.nodes.new("ShaderNodeObjectInfo")
    jitter = nt.nodes.new("ShaderNodeMapRange")
    jitter.inputs["To Min"].default_value = 0.88
    jitter.inputs["To Max"].default_value = 1.06
    dark = nt.nodes.new("ShaderNodeMapRange")          # object colour R = how thunderous this cloud is
    dark.inputs["To Min"].default_value = 1.0
    dark.inputs["To Max"].default_value = 0.34
    mul2 = nt.nodes.new("ShaderNodeMix")
    mul2.data_type = "RGBA"
    mul2.blend_type = "MULTIPLY"
    mul2.inputs["Factor"].default_value = 1.0
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L = nt.links.new
    L(geo.outputs["Normal"], sep.inputs["Vector"])
    L(sep.outputs["Z"], rng.inputs["Value"])
    L(rng.outputs["Result"], mix.inputs["Factor"])
    L(shade.outputs[0], mix.inputs["A"])
    L(light.outputs[0], mix.inputs["B"])
    L(info.outputs["Random"], jitter.inputs["Value"])
    L(mix.outputs["Result"], mul.inputs["A"])
    L(jitter.outputs["Result"], mul.inputs["B"])
    L(info.outputs["Color"], dark.inputs["Value"])
    L(mul.outputs["Result"], mul2.inputs["A"])
    L(dark.outputs["Result"], mul2.inputs["B"])
    L(mul2.outputs["Result"], bsdf.inputs["Base Color"])
    L(mul2.outputs["Result"], bsdf.inputs["Emission Color"])
    L(emit.outputs[0], bsdf.inputs["Emission Strength"])
    bsdf.inputs["Roughness"].default_value = 1.0
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def wisp_material(name, seed):
    """A soft, noisy sheet of cloud for the hero to fly through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    set_blended(m)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    light = nt.nodes.new("ShaderNodeRGB")
    light.name = "cl_light"
    shade = nt.nodes.new("ShaderNodeRGB")
    shade.name = "cl_shade"
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = (seed, seed * 0.7, 0)
    mapping.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.2
    nz.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.40
    ramp.color_ramp.elements[1].position = 0.74
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "QUADRATIC_SPHERE"
    ramp2 = nt.nodes.new("ShaderNodeValToRGB")
    ramp2.color_ramp.elements[0].position = 0.0
    ramp2.color_ramp.elements[1].position = 0.55
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.0
    gain = nt.nodes.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    gain.inputs[1].default_value = 0.85
    tone = nt.nodes.new("ShaderNodeMix")
    tone.data_type = "RGBA"
    tone.inputs["Factor"].default_value = 0.3
    emi = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mixer = nt.nodes.new("ShaderNodeMixShader")
    L = nt.links.new
    L(coord.outputs["Generated"], mapping.inputs["Vector"])
    L(mapping.outputs["Vector"], nz.inputs["Vector"])
    L(nz.outputs["Fac"], ramp.inputs["Fac"])
    L(coord.outputs["Generated"], grad.inputs["Vector"])
    L(grad.outputs["Fac"], ramp2.inputs["Fac"])
    L(ramp.outputs["Color"], mul.inputs[0])
    # radial falloff keeps the sheet's rectangle from ever showing
    rad = nt.nodes.new("ShaderNodeMath")
    rad.operation = "MULTIPLY"
    L(mul.outputs[0], rad.inputs[0])
    L(ramp2.outputs["Color"], rad.inputs[1])
    mul.inputs[1].default_value = 1.0
    L(ramp.outputs["Color"], mul.inputs[0])
    L(rad.outputs[0], gain.inputs[0])
    L(gain.outputs[0], mixer.inputs["Fac"])
    L(shade.outputs[0], tone.inputs["A"])
    L(light.outputs[0], tone.inputs["B"])
    L(tone.outputs["Result"], emi.inputs["Color"])
    L(tr.outputs["BSDF"], mixer.inputs[1])
    L(emi.outputs["Emission"], mixer.inputs[2])
    L(mixer.outputs["Shader"], out.inputs["Surface"])
    return m


def make_cloud(name, loc, radius, rng, mat, detail=2, flat=True, dark=0.0):
    bm = bmesh.new()
    n = rng.randint(5, 9)
    for k in range(n):
        u = (k / (n - 1) - 0.5) * 2
        r = radius * (0.50 + 0.50 * (1 - abs(u) ** 1.6)) * rng.uniform(0.78, 1.08)
        off = Vector((u * radius * 1.35, rng.uniform(-0.3, 0.3) * radius,
                      rng.uniform(-0.05, 0.42) * radius * (1 - abs(u) * 0.55)))
        sq = rng.uniform(0.78, 0.98)
        m = Matrix.Translation(off) @ Matrix.Diagonal((r, r * rng.uniform(0.85, 1.0), r * sq, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1.0, matrix=m)
    if flat:
        floor = -0.42 * radius
        for v in bm.verts:
            v.co.z = max(v.co.z, floor)
    ob = mesh_obj(name, bm, mat, None, loc, (0, 0, rng.uniform(-0.1, 0.1)))
    ob.color = (dark, 0.0, 0.0, 1.0)
    return ob


def build_clouds(rng):
    mat = cloud_material("cloud")
    obs = []
    x_end = PX[-2]
    X1 = _at(PX, 1.6)           # the thunderhead's front wall
    X2 = _at(PX, 6.5)           # he is out of it here
    Z_TOP = _at(PZ, 6.4) + 0.5  # flat top of the mass, in world height: he climbs out through it
    Z_BOT = _at(PZ, 1.5) - 1.5

    def zline(x):
        lo, hi = 0, len(PX) - 2
        while lo < hi:
            mid = (lo + hi) // 2
            if PX[mid] < x:
                lo = mid + 1
            else:
                hi = mid
        return PZ[lo]

    specs = []   # x, y, z, radius, detail, darkness

    def put(n, xr, yr, rr, zfn, det, dark=0.0):
        for _ in range(n):
            x = rng.uniform(*xr)
            r = rng.uniform(*rr)
            specs.append((x, rng.uniform(*yr), zfn(x, r), r, det, dark))

    below = lambda lo, hi: (lambda x, r: zline(x) - rng.uniform(lo, hi))
    mass = lambda x, r: rng.uniform(Z_BOT, Z_TOP - 0.45 * r)
    # open sky: a few white cumulus beneath him
    put(12, (-12, X1 + 4), (7, 18), (1.5, 2.6), below(4.5, 12), 4)
    put(9, (-14, X1 + 8), (20, 55), (4, 7), below(7, 20), 3)
    # the thunderhead: dark from the start, so it stands on the horizon before he reaches it
    put(34, (X1 + 2, X2 + 4), (4.5, 11), (2.2, 3.8), mass, 4, 1.0)
    put(56, (X1 + 4, X2 + 8), (12, 42), (4, 8.5), mass, 3, 1.0)
    put(22, (X1 + 14, X2 + 12), (42, 88), (10, 18), mass, 3, 1.0)
    # cloud on his own line, in front of him, so he visibly passes through it
    for x, dz in ((X1 + 2.0, 1.9), (_at(PX, 4.05), -1.7), (X2 - 2.0, 1.8)):
        specs.append((x, rng.uniform(-4.6, -3.6), zline(x) + dz, rng.uniform(0.9, 1.3), 3, 1.0))
    # a few big puffs close to the lens, only where he plunges in and out
    for xc in (_at(PX, 2.3), _at(PX, 6.5)):
        for _ in range(3):
            specs.append((xc + rng.uniform(-2.5, 3.0), rng.uniform(-8.0, -5.5),
                          zline(xc) + rng.uniform(-3.5, 4.5), rng.uniform(1.2, 2.2), 3, 0.6))
    # the sea he climbs out of, lit gold from above
    put(44, (X2 - 8, x_end + 30), (6, 64), (4.5, 9.0), lambda x, r: Z_TOP - rng.uniform(3.5, 12) - 0.3 * r, 3, 0.0)
    for i, (x, y, z, r, det, dk) in enumerate(specs):
        obs.append(make_cloud(f"cloud{i:03d}", (x, y, z), r, rng, mat, detail=det, dark=dk))
    print("CLOUDS", len(specs), "Z_BOT", round(Z_BOT, 1), "Z_TOP", round(Z_TOP, 1), "X1", round(X1, 1), "X2", round(X2, 1))
    return mat, obs


def build_wisps():
    """Soft sheets on both sides of the hero's plane, so cloud really does pass in front of and behind him."""
    mats, obs = [], []
    plan = [(2.05, -0.9), (2.35, 0.9), (2.55, -1.3), (3.9, -1.0), (4.8, 1.0), (6.25, -0.9), (6.55, 0.9), (6.75, -1.2)]
    for i, (t, y) in enumerate(plan):
        m = wisp_material(f"wisp{i}", i * 0.37)
        mats.append(m)
        hx, hz = hero_xz(t)
        me = bpy.data.meshes.new(f"wisp{i}")
        s = 6.5 + (i % 3)
        me.from_pydata([(-s, 0, -s * 0.55), (s, 0, -s * 0.55), (s, 0, s * 0.55), (-s, 0, s * 0.55)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UV")
        for loop, co in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[loop.index].uv = co
        me.materials.append(m)
        ob = link(bpy.data.objects.new(f"wisp{i}", me))
        ob.location = (hx + 0.6, y, hz + 0.2)
        ob.rotation_euler = (math.pi / 2, 0, 0)
        # the sheet must read as generated 0..1 in its own plane: scale does it
        obs.append(ob)
    return mats, obs


def build_mist(cam):
    """A cloud-coloured veil parked just in front of the lens: the picture whiting out as he plunges in."""
    m = wisp_material("mist", 3.3)
    nt = m.node_tree
    # rebuild falloff: the veil should fill the frame, so loosen the radial mask
    for n in nt.nodes:
        if n.type == "VALTORGB" and n.color_ramp.elements[0].position == 0.0:
            n.color_ramp.elements[1].position = 0.12
    me = bpy.data.meshes.new("mist")
    s = 3.4
    me.from_pydata([(-s, -s * 1.8, 0), (s, -s * 1.8, 0), (s, s * 1.8, 0), (-s, s * 1.8, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UV")
    for loop, co in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[loop.index].uv = co
    me.materials.append(m)
    ob = link(bpy.data.objects.new("mist", me), cam)
    ob.location = (0, 0, -3.0)
    ob.visible_shadow = False
    # the mist's gain node is the "amount": find it and animate the multiplier
    gain = [n for n in nt.nodes if n.type == "MATH" and abs(n.inputs[1].default_value - 0.85) < 1e-6][0]
    gain.name = "mist_gain"
    mapping = [n for n in nt.nodes if n.type == "MAPPING"][0]
    mapping.name = "mist_map"
    return m, ob


# ----------------------------------------------------------------------------- lightning

def bolt_points(p0, p1, rng, jitter=0.17, levels=6):
    pts = [p0, p1]
    amp = (p1 - p0).length * jitter
    for _ in range(levels):
        new = []
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            perp = Vector((-d.z, 0, d.x))
            perp = perp.normalized() if perp.length > 1e-6 else Vector((1, 0, 0))
            mid = (a + b) / 2 + perp * rng.uniform(-1, 1) * amp
            mid.y += rng.uniform(-1, 1) * amp * 0.15
            new += [a, mid]
        new.append(pts[-1])
        pts = new
        amp *= 0.56
    return pts


def add_tube(bm, pts, r0, r1):
    n = len(pts) - 1
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        d = b - a
        if d.length < 1e-6:
            continue
        ra = lerp(r0, r1, i / n)
        rb = lerp(r0, r1, (i + 1) / n)
        rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation((a + b) / 2) @ rot
        bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=ra, radius2=rb, depth=d.length, matrix=m)
        bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=ra, matrix=Matrix.Translation(a))


def build_bolts(rng):
    core = bpy.data.materials.new("bolt-core")
    core.use_nodes = True
    nt = core.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.82, 0.90, 1.0, 1)
    em.inputs["Strength"].default_value = 22.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    halo = bpy.data.materials.new("bolt-halo")
    halo.use_nodes = True
    set_blended(halo)
    nt = halo.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.45, 0.62, 1.0, 1)
    em.inputs["Strength"].default_value = 4.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = 0.26
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])

    made = []
    for i, ev in enumerate(BOLTS):
        if not ev.get("show", True):
            made.append(None)
            continue
        top = world_pt(ev["t"], ev["sx"], ev["top"], ev["d"])
        bot = world_pt(ev["t"], ev["sx"] + rng.uniform(-0.04, 0.04), ev["bot"], ev["d"])
        scale = ev["d"] / 14.0
        pts = bolt_points(top, bot, rng)
        bm = bmesh.new()
        bm2 = bmesh.new()
        th = ev["th"] * scale
        add_tube(bm, pts, th * 1.3, th * 0.6)
        add_tube(bm2, pts, th * 4.0, th * 2.4)
        for _ in range(ev.get("branches", 0)):
            k = rng.randint(len(pts) // 5, len(pts) * 3 // 4)
            start = pts[k]
            side = rng.choice((-1, 1))
            end = start + Vector((side * rng.uniform(0.4, 1.0), 0, -rng.uniform(0.6, 1.2))) * (top - bot).length * 0.34
            bp = bolt_points(start, end, rng, jitter=0.2, levels=4)
            add_tube(bm, bp, th * 0.6, th * 0.15)
            add_tube(bm2, bp, th * 2.0, th * 0.6)
        a = mesh_obj(f"bolt{i}", bm, core, smooth_shade=False)
        b = mesh_obj(f"bolt{i}-halo", bm2, halo, smooth_shade=False)
        for ob in (a, b):
            ob.visible_shadow = False
        made.append((a, b))
    return made


def animate_bolts(made):
    for i, pair in enumerate(made):
        if pair is None:
            continue
        for f in range(1, FRAMES + 1):
            vis = bolt_amp(i, f) > 0.2
            for ob in pair:
                ob.hide_render = not vis
                ob.keyframe_insert("hide_render", frame=f)


# ----------------------------------------------------------------------------- lights, sky, camera

def build_world():
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = -0.34
    rng.inputs["From Max"].default_value = 0.34
    top = nt.nodes.new("ShaderNodeRGB")
    top.name = "sky_top"
    bot = nt.nodes.new("ShaderNodeRGB")
    bot.name = "sky_bot"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L = nt.links.new
    L(coord.outputs["Generated"], sep.inputs["Vector"])
    L(sep.outputs["Z"], rng.inputs["Value"])
    L(rng.outputs["Result"], mix.inputs["Factor"])
    L(bot.outputs[0], mix.inputs["A"])
    L(top.outputs[0], mix.inputs["B"])
    L(mix.outputs["Result"], bg.inputs["Color"])
    L(bg.outputs["Background"], out.inputs["Surface"])
    bpy.context.scene.world = w
    return w


def sun(name, direction, energy, color, angle=3.0):
    data = bpy.data.lights.new(name, "SUN")
    data.energy = energy
    data.color = color
    data.angle = math.radians(angle)
    ob = link(bpy.data.objects.new(name, data))
    d = Vector(direction).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def build_lights():
    return dict(
        key=sun("key", (-0.40, 0.55, -0.70), 3.0, (1.0, 0.96, 0.9)),         # from upper front-right
        rim=sun("rim", (0.35, -0.80, -0.45), 0.0, (0.55, 0.65, 1.0), angle=8),  # from behind him
        fill=sun("fill", (0.10, 0.90, -0.15), 0.6, (0.80, 0.88, 1.0), angle=12),  # from the lens side
        gold=sun("gold", (-0.85, 0.25, -0.35), 0.0, (1.0, 0.70, 0.40), angle=4),  # the low sun ahead
    )


def build_flash_lights():
    out = []
    for i, ev in enumerate(BOLTS):
        data = bpy.data.lights.new(f"flash{i}", "POINT")
        data.color = (0.65, 0.78, 1.0)
        data.shadow_soft_size = 1.2
        data.use_shadow = False
        ob = link(bpy.data.objects.new(f"flash{i}", data))
        hx, hz = hero_xz(ev["t"])
        p = world_pt(ev["t"], ev["sx"], (ev["top"] + ev["bot"]) / 2, ev["d"])
        ob.location = (p.x, CAM_Y + 6.0, p.z)
        out.append(ob)
    return out


def build_sun_disc():
    m = bpy.data.materials.new("sun")
    m.use_nodes = True
    set_blended(m)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.82, 0.5, 1)
    em.inputs["Strength"].default_value = 26.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.name = "sun_vis"
    L = nt.links.new
    L(tr.outputs["BSDF"], mx.inputs[1])
    L(em.outputs["Emission"], mx.inputs[2])
    L(mx.outputs["Shader"], out.inputs["Surface"])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=4.6)
    p = world_pt(tof(FRAMES), 0.22, 0.17, 130.0)
    ob = mesh_obj("sun-disc", bm, m, None, tuple(p))
    ob.visible_shadow = False
    return m, ob


def build_camera():
    data = bpy.data.cameras.new("cam")
    data.lens = LENS
    data.sensor_fit = "VERTICAL"
    data.sensor_height = SENSOR_H
    data.clip_start, data.clip_end = 0.1, 400.0
    ob = link(bpy.data.objects.new("cam", data))
    bpy.context.scene.camera = ob
    return ob


def animate_scene(cam, lights, flash_lights, cloud_mat, wisp_mats, mist_mat, sky_world, sun_mat):
    sc = bpy.context.scene
    tinted = [cloud_mat] + wisp_mats + [mist_mat]
    wnt = sky_world.node_tree
    for f in range(1, FRAMES + 1):
        t = tof(f)
        fl = flash_at(f)
        # camera
        cx, cz, dist, roll = cam_state(t)
        cam.location = (cx, -dist, cz)
        if CLOSEUP == "side":
            hx, hz = hero_xz(t)
            cam.location = (hx + 0.3, -5.2, hz + 0.1)
        elif CLOSEUP == "front":
            hx, hz = hero_xz(t)
            cam.location = (hx + 4.2, -3.2, hz + 0.9)
        cam.rotation_euler = (math.pi / 2, math.radians(1.1 * math.sin(2 * math.pi * t / 2.9)) + roll, 0)
        if CLOSEUP == "front":
            aim = Vector((hero_xz(t)[0] + 0.9, 0.0, hero_xz(t)[1] + 0.2)) - Vector(cam.location)
            cam.rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()
        key_xform(cam, f)
        # tint
        light, shade, emit = tint(t, fl)
        for m in tinted:
            nt = m.node_tree
            for nm, col in (("cl_light", light), ("cl_shade", shade)):
                n = nt.nodes.get(nm)
                if n:
                    n.outputs[0].default_value = (*col, 1)
                    n.outputs[0].keyframe_insert("default_value", frame=f)
            n = nt.nodes.get("cl_emit")
            if n:
                n.outputs[0].default_value = emit
                n.outputs[0].keyframe_insert("default_value", frame=f)
        # mist
        amt = mist_amount(t)
        nt = mist_mat.node_tree
        nt.nodes["mist_gain"].inputs[1].default_value = amt * 1.15
        nt.nodes["mist_gain"].inputs[1].keyframe_insert("default_value", frame=f)
        nt.nodes["mist_map"].inputs["Location"].default_value = (-t * 0.9, 0.3 * math.sin(t), 0)
        nt.nodes["mist_map"].inputs["Location"].keyframe_insert("default_value", frame=f)
        # sky
        top, bot = sky(t, fl)
        for nm, col in (("sky_top", top), ("sky_bot", bot)):
            n = wnt.nodes[nm]
            n.outputs[0].default_value = (*col, 1)
            n.outputs[0].keyframe_insert("default_value", frame=f)
        # sun disc fades in as he breaks through
        sv = sun_mat.node_tree.nodes["sun_vis"].inputs["Fac"]
        sv.default_value = smooth(5.9, 6.9, t)
        sv.keyframe_insert("default_value", frame=f)
        # suns
        s, g = storm(t), gold(t)
        for nm, lt in lights.items():
            lt.data.use_shadow = OPT["shadow"] and nm == "key"
        lights["key"].data.energy = lerp(lerp(3.0, 0.5, s), 0.9, g)
        lights["key"].data.color = mixc((1.0, 0.96, 0.9), (0.7, 0.78, 1.0), s)
        lights["rim"].data.energy = lerp(0.9, 2.4, s) * (1 - 0.4 * g) + 2.8 * fl
        lights["fill"].data.energy = lerp(0.55, 1.1, s) + 0.5 * fl
        lights["gold"].data.energy = 4.6 * g
        for lt in lights.values():
            lt.data.keyframe_insert("energy", frame=f)
            lt.data.keyframe_insert("color", frame=f)
        for i, ob in enumerate(flash_lights):
            ob.data.energy = 3800.0 * BOLTS[i]["power"] * bolt_amp(i, f)
            ob.data.keyframe_insert("energy", frame=f)


def add_glare(sc):
    sc.use_nodes = True
    tree = sc.node_tree
    for n in list(tree.nodes):
        tree.nodes.remove(n)
    rl = tree.nodes.new("CompositorNodeRLayers")
    gl = tree.nodes.new("CompositorNodeGlare")
    co = tree.nodes.new("CompositorNodeComposite")
    gl.glare_type = "BLOOM"
    gl.quality = "HIGH"
    gl.threshold = 1.6
    gl.size = 7
    gl.mix = 0.0
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    tree.links.new(gl.outputs["Image"], co.inputs["Image"])


# ----------------------------------------------------------------------------- main

def build(scale, samples):
    t0 = time.time()
    sc = setup_scene(scale, samples)
    rng = random.Random(7)
    world = build_world()
    lights = build_lights()
    cam = build_camera()
    hero = build_hero()
    animate_hero(hero)
    build_cape()
    cloud_mat, _ = build_clouds(rng)
    wisp_mats, _ = build_wisps()
    mist_mat, _ = build_mist(cam)
    bolts = build_bolts(rng)
    animate_bolts(bolts)
    flash_lights = build_flash_lights()
    sun_mat, _ = build_sun_disc()
    animate_scene(cam, lights, flash_lights, cloud_mat, wisp_mats, mist_mat, world, sun_mat)
    if OPT["bloom"]:
        add_glare(sc)
    print(f"BUILD {time.time() - t0:.1f}s")
    return sc


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--still", type=int, nargs="*")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--save", help="also save a .blend here")
    ap.add_argument("--closeup", choices=["side", "front"])
    ap.add_argument("--probe", type=int)
    ap.add_argument("--no-blur", action="store_true")
    ap.add_argument("--no-bloom", action="store_true")
    ap.add_argument("--no-shadow", action="store_true")
    a = ap.parse_args(argv)
    global CLOSEUP
    CLOSEUP = a.closeup
    OPT.update(blur=not a.no_blur, bloom=not a.no_bloom, shadow=not a.no_shadow)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sc = build(a.scale, a.samples)
    if a.probe:
        sc.frame_set(a.probe)
        for nm in ("hero", "head", "skull", "sh_lead", "el_lead", "glove-lead", "glove-trail", "nose"):
            ob = bpy.data.objects.get(nm)
            if ob:
                w = ob.matrix_world.translation
                print(f"PROBE {nm:12s} {w.x:7.2f} {w.y:7.2f} {w.z:7.2f}")
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=a.save)
    if a.still:
        for f in a.still:
            sc.frame_set(f)
            sc.render.filepath = str(out / f"still_{f:03d}.png")
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"STILL {f} {time.time() - t0:.1f}s")
    if a.render:
        sc.render.filepath = str(out / "f_")
        t0 = time.time()
        bpy.ops.render.render(animation=True)
        print(f"RENDER {time.time() - t0:.1f}s")


main()
