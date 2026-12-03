"""Flight clip v2: the hero catches the lightning, charges up and blasts out of the storm. 9:16, 8 s.

v1 was a flyby; v2 makes the world answer him: clouds shoved aside and wobbling back, vapour
wake, the bolt landing on his raised fist (slow motion, hit-flash, arcs, sparks), a shock ring
when he launches, rain, depth of field, a moving camera and a graded finish.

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
import json
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector, noise

FPS = 30
FRAMES = 240                       # 8.0 s
RES = (1080, 1920)
LENS = 50.0
SENSOR_H = 36.0                    # sensor_fit VERTICAL: vertical field is 36/50 of the depth
HALF_H = 0.5 * SENSOR_H / LENS     # half frame height per unit of depth (0.36)
HALF_W = HALF_H * RES[0] / RES[1]  # half frame width per unit of depth (0.2025)
CAM_Y = -14.0
CLOSEUP = False
OPT = dict(blur=True, bloom=True, shadow=True, rain="emblems", emblem="photo", pill=True)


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


# ----------------------------------------------------------------------------- story time
F_HIT = 100                        # output frame on which the bolt lands on his fist (early: the hero pill owns frames 148+)


def _warp():
    """Story time of each output frame: normal speed, with a slow-motion beat around the strike."""
    speeds = []
    for f in range(1, FRAMES + 1):
        a = smooth(F_HIT - 5, F_HIT - 1, f) * (1.0 - smooth(F_HIT + 10, F_HIT + 17, f))
        speeds.append(1.0 - 0.75 * a)
    tw = [0.0]
    for sp in speeds[:-1]:
        tw.append(tw[-1] + sp / FPS)
    k = ((FRAMES - 1) / FPS) / tw[-1]          # the story still ends on the last frame
    return [t * k for t in tw]


TW = _warp()


def tof(frame):
    return TW[min(max(frame, 1), FRAMES) - 1]


def fof(t):
    """First output frame whose story time has reached t."""
    lo, hi = 0, FRAMES - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if TW[mid] < t - 1e-9:
            lo = mid + 1
        else:
            hi = mid
    return lo + 1


T_HIT = tof(F_HIT)
T_END = TW[-1]


def per(P):
    """A period close to P that divides the whole clip: sin(2 pi t / per(P)) is the same at t=0 and t=T_END."""
    return T_END / max(1, round(T_END / P))


def _ret(t):
    """0 until the launch is over, 1 on the last frame: the whole look eases back to how the film opens, so
    that the last frame joins the first (a loop)."""
    return smooth(6.95, T_END, t)


# ----------------------------------------------------------------------------- the story clock

def storm(t):
    """0 in the open sky, 1 inside the thunderhead, back to 0 as he climbs out of it."""
    return smooth(1.5, 3.0, t) * (1.0 - smooth(5.8, 6.8, t))


def gold(t):
    """The sun he breaks out into."""
    return smooth(6.1, 7.4, t) * (1.0 - _ret(t))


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
    dict(t=4.30, sx=-0.30, d=15.0, top=0.60, bot=-0.30, th=0.11, power=0.65, branches=3),
    dict(t=T_HIT, sx=0.22, d=17.5, top=0.62, bot=-0.50, th=0.20, power=0.85, big=True, show=False),
    dict(t=5.12, sx=-0.33, d=24.0, top=0.60, bot=-0.05, th=0.08, power=0.50),
    dict(t=5.24, sx=0.36, d=20.0, top=0.60, bot=-0.20, th=0.09, power=0.55),
    dict(t=5.86, sx=-0.04, d=19.0, top=0.62, bot=-0.55, th=0.13, power=0.80, branches=3),
]
PAT_SMALL = [1.0, 0.35, 0.85, 0.5, 0.25, 0.12, 0.05]
PAT_BIG = [1.0, 0.4, 0.9, 0.55, 0.7, 0.35, 0.3, 0.2, 0.12, 0.06, 0.03, 0.0]


def bolt_amp(i, frame):
    ev = BOLTS[i]
    k = frame - fof(ev["t"])
    pat = PAT_BIG if ev.get("big") else PAT_SMALL
    return pat[k] if 0 <= k < len(pat) else 0.0


def flash_at(frame):
    return min(1.3, sum(BOLTS[i]["power"] * bolt_amp(i, frame) for i in range(len(BOLTS))))


# ----------------------------------------------------------------------------- flight path

SUB = 10
DT = 1.0 / (FPS * SUB)


def speed(t):
    return 9.0 + 1.0 * smooth(0, 1.2, t) + 3.4 * smooth(5.9, 6.7, t) * (1.0 - _ret(t))


def climb(t):
    deg = 13 + 3 * math.sin(2 * math.pi * t / per(2.4)) + 12 * smooth(5.7, 6.7, t) * (1.0 - _ret(t))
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
    bob = 0.20 * math.sin(2 * math.pi * t / per(1.15)) + 0.07 * math.sin(2 * math.pi * t / per(0.43) + 1.0)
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
        tz = _at(PZ, t) + 0.55 - 1.9 * smooth(6.2, 7.6, t) * (1.0 - _ret(t)) + (2 / (w * 0.9)) * v * math.sin(c)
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


def cam_shake(t):
    """Small rattle on every strike, a big one on the close one."""
    dx = dz = roll = 0.0
    for ev in BOLTS:
        tau = t - ev["t"]
        if tau < 0 or tau > 1.2:
            continue
        amp = 0.34 * ev["power"] ** 2 if ev.get("big") else 0.05 * ev["power"]
        env = amp * math.exp(-tau / 0.16)
        dx += env * math.sin(tau * 62 + 1.0)
        dz += env * math.sin(tau * 71)
        roll += env * 0.05 * math.sin(tau * 53 + 2.0)
    return dx, dz, roll


def cam_rig(t):
    """The camera as a director would plan it: where it sits and what it looks at.

    Opens low and wide from ahead of him and pushes in; settles to the side-on tracking shot;
    dollies in and swings ahead of him for the strike, with a dutch tilt; then pulls back and
    looks up at him against the sun as he launches.
    """
    tx, tz = _at(CX, t), _at(CZ, t)
    hx, hz = hero_xz(t)
    hx0, hz0 = hero_xz(0.0)
    w = _ret(t)
    tx = hx + lerp(tx - hx, _at(CX, 0.0) - hx0, w)
    tz = hz + lerp(tz - hz, _at(CZ, 0.0) - hz0, w)
    o = (1 - smooth(0.0, 1.3, t)) + _ret(t)       # back to the opening set-up on the last frame
    s = smooth(T_HIT - 0.22, T_HIT + 0.04, t) * (1 - smooth(T_HIT + 0.55, T_HIT + 1.25, t))
    b = smooth(6.2, 7.5, t) * (1.0 - _ret(t))
    dist = 14.0 + 2.6 * o - 3.4 * s + 3.4 * b
    az = math.radians(30 * o + 26 * s)
    el = -1.7 * o - 0.4 * s - 2.8 * b
    dx, dz, roll = cam_shake(t)
    ang = 2 * math.pi * t / T_END
    sway = (noise.noise((0.70 * math.cos(ang), 0.70 * math.sin(ang), 3.1)), noise.noise((0.64 * math.cos(ang), 0.64 * math.sin(ang), 7.7)))
    pos = Vector((tx + dist * math.sin(az) + dx + 0.10 * sway[0], -dist * math.cos(az), tz + el + dz + 0.08 * sway[1]))
    q = (Vector((tx, 0.0, tz)) - pos).to_track_quat("-Z", "Y")
    q = q @ Quaternion((0, 0, 1), roll + math.radians(1.0 * math.sin(2 * math.pi * t / per(2.9)) + 4.5 * s))
    return pos, q


def world_pt(t, sx, sy, d):
    """The world point that lands at (sx, sy) of the frame, d in front of the lens, at time t."""
    pos, q = cam_rig(t)
    return pos + q @ Vector((sx * 2 * HALF_W * d, sy * 2 * HALF_H * d, -d))


# ----------------------------------------------------------------------------- hero motion

BLINKS = (0.85, 2.55, 3.45, 5.05, 7.1)


def _blink(t):
    return max([1 - abs(t - tb) / 0.07 for tb in BLINKS if abs(t - tb) < 0.07] or [0.0])


def hero_pose(t):
    """Everything about how he moves, as plain numbers. Angles in radians."""
    tau = t - T_HIT
    hit = math.exp(-tau / 0.14) * math.cos(tau * 34) if tau > 0 else 0.0   # damped shudder
    glance = smooth(T_HIT - 0.02, T_HIT + 0.10, t) * (1 - smooth(T_HIT + 0.50, T_HIT + 1.05, t))
    barrel = 2 * math.pi * smooth(6.55, 7.45, t)
    launch = math.exp(-t / 0.35) * smooth(0.0, 0.2, t)
    gasp = smooth(T_HIT, T_HIT + 0.05, t) * (1 - smooth(T_HIT + 0.28, T_HIT + 0.7, t))
    grin = smooth(5.95, 6.3, t) * (1.0 - _ret(t))
    wind = smooth(5.45, 5.85, t) * (1 - smooth(5.85, 5.98, t))        # anticipation: coil up before the launch
    boost = smooth(5.95, 6.1, t) * (1 - smooth(6.3, 6.9, t))          # then stretch out
    charge = smooth(T_HIT + 0.1, T_HIT + 0.4, t) * (1 - smooth(5.6, 5.9, t))
    hx, hz = hero_xz(t)
    p = dict(
        loc=(hx, 0.12 * math.sin(2 * math.pi * t / per(2.2)), hz + 0.04 * charge * math.sin(t * 83)),
        roll=math.radians(9 + 5 * math.sin(2 * math.pi * t / per(1.9) + 0.5) + 15 * hit) + barrel,
        pitch=-climb(t) + math.radians(2.5 * math.sin(2 * math.pi * t / per(1.15) + 0.6)),
        yaw=math.radians(3 * math.sin(2 * math.pi * t / per(2.6))),
        scale=((1 + 0.12 * launch - 0.09 * hit) * (1 - 0.07 * wind + 0.15 * boost),
               (1 - 0.05 * launch + 0.045 * hit) * (1 + 0.05 * wind - 0.06 * boost),
               (1 - 0.05 * launch + 0.045 * hit) * (1 + 0.05 * wind - 0.06 * boost)),
        head_yaw=math.radians(-24 + 7 * math.sin(2 * math.pi * t / per(1.7)) + 62 * glance
                              - 10 * smooth(6.2, 7.2, t) * (1 - smooth(7.2, 7.9, t))),
        head_pitch=math.radians(2 + 4 * math.sin(2 * math.pi * t / per(1.15) + 1.2) - 8 * smooth(5.8, 6.9, t) * (1.0 - _ret(t))
                                + 12 * glance),
        head_roll=math.radians(-7),
        eye=1.0 + 0.55 * glance,
        blink=_blink(t), gasp=gasp, grin=grin,
    )
    flutter = 2 * math.pi * t / per(0.62)
    p["lead_sh"] = (0.0, math.radians(-41 + 3 * math.sin(2 * math.pi * t / per(1.3)) - 8 * smooth(5.8, 6.6, t) * (1.0 - _ret(t)) + 16 * wind - 14 * boost), math.radians(-5))
    p["lead_el"] = (0.0, math.radians(20 + 4 * math.sin(2 * math.pi * t / per(1.3) + 0.8)), 0.0)
    p["trail_sh"] = (0.0, math.radians(18 + 5 * math.sin(2 * math.pi * t / per(1.6) + 1.5)), math.pi - math.radians(16))
    p["trail_el"] = (0.0, math.radians(-30 + 8 * math.sin(2 * math.pi * t / per(1.6) + 2.0)), 0.0)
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
        mouth=principled("mouth", (0.22, 0.01, 0.015), 0.4),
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
    eyes, brows = [], []
    for s in (-1, 1):
        ellipsoid(f"stache{s}", (0.10, 0.15, 0.075), M["hair"], head, (0.43, 0.115 * s, -0.17),
                  (math.radians(18 * s), 0, math.radians(-10 * s)), 16)
        eyes.append(ellipsoid(f"eye{s}", (0.05, 0.085, 0.125), M["eye"], head, (0.455, 0.165 * s, 0.10), seg=16))
        brows.append(ellipsoid(f"brow{s}", (0.035, 0.11, 0.035), M["hair"], head, (0.44, 0.165 * s, 0.265),
                               (math.radians(-16 * s), 0, 0), 12))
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

    mouth = ellipsoid("mouth", (0.03, 0.085, 0.035), M["mouth"], head, (0.385, 0.0, -0.315), seg=14)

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
    return dict(root=root, head=head, arm=arm, leg=leg, pupils=pupils, eyes=eyes, brows=brows, mouth=mouth,
                mats=list(M.values()))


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
        lid = 1 - 0.92 * p["blink"]
        for pu in h["pupils"]:
            pu.scale = (1.0, p["eye"], p["eye"] * lid)
            pu.keyframe_insert("scale", frame=f)
        for e in h["eyes"]:
            e.scale = (1.0, 1.0, lid * (1 + 0.22 * p["gasp"]))
            e.keyframe_insert("scale", frame=f)
        for sgn, b in zip((-1, 1), h["brows"]):
            b.location = (0.44, 0.165 * sgn, 0.265 + 0.05 * p["gasp"])
            b.rotation_euler = (math.radians(-(16 - 30 * p["gasp"] + 14 * p["grin"]) * sgn), 0, 0)
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)
        m = mixc(mixc((1.0, 1.0, 0.35), (1.2, 0.85, 1.9), p["gasp"]), (1.0, 1.7, 0.9), p["grin"])
        h["mouth"].scale = m
        h["mouth"].keyframe_insert("scale", frame=f)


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

    # loop: over the last frames the cape relaxes, in his own frame of reference, into the shape it has on frame 1
    m1 = hero_matrix(tof(1))
    loc1 = [[m1.inverted() @ v for v in row] for row in frames_pos[0]]
    for i, fp in enumerate(frames_pos):
        w = smooth(214, FRAMES, i + 1)
        if w <= 0.0:
            continue
        mh = hero_matrix(tof(i + 1))
        inv = mh.inverted()
        for r in range(rows):
            for c in range(cols):
                fp[r][c] = mh @ (inv @ fp[r][c]).lerp(loc1[r][c], w)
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
    return ob, mat, frames_pos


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
    # cloud right on his line: he flies into these and they part around him
    for tl in (1.75, 2.3, 2.95, 3.4, 3.9, 4.85, 5.35, 5.8):
        x = _at(PX, tl) + 1.5
        specs.append((x, rng.uniform(-0.9, 0.9), zline(x) + rng.uniform(-0.7, 0.7), rng.uniform(1.25, 1.9), 3, 1.0))
    # a few big puffs close to the lens, only where he plunges in and out
    for xc in (_at(PX, 2.3), _at(PX, 6.5)):
        for _ in range(3):
            specs.append((xc + rng.uniform(-2.5, 3.0), rng.uniform(-8.0, -5.5),
                          zline(xc) + rng.uniform(-3.5, 4.5), rng.uniform(1.2, 2.2), 3, 0.6))
    # the sea he climbs out of, lit gold from above
    put(44, (X2 - 8, x_end + 30), (6, 64), (4.5, 9.0), lambda x, r: Z_TOP - rng.uniform(3.5, 12) - 0.3 * r, 3, 0.0)
    items = []
    for i, (x, y, z, r, det, dk) in enumerate(specs):
        ob = make_cloud(f"cloud{i:03d}", (x, y, z), r, rng, mat, detail=det, dark=dk)
        obs.append(ob)
        if y <= 12.0:
            items.append((ob, Vector((x, y, z)), r))
    # loop: the open-sky cumulus of the first frame come back around the camera of the last frame, and the
    # cloud sea he climbed out of shrinks away, so the last frame is the first frame
    lrng = random.Random(11)
    n_open = 21                                    # the two "open sky" put() groups above
    dx = hero_xz(T_END)[0] - hero_xz(0.0)[0]       # same offset to the hero as on frame 1
    dz = hero_xz(T_END)[1] - hero_xz(0.0)[1]
    sea = obs[n_open:]                             # the thunderhead, the lane clouds and the sea: everything but the open sky
    for ob in sea:
        st = lrng.uniform(0.0, 8.0)
        for f in (1, 200):
            ob.scale = (1.0, 1.0, 1.0)
            ob.keyframe_insert("scale", frame=f)
        for f in range(204, FRAMES + 1, 4):
            v = 1.0 - smooth(204 + st, 228 + st, f)
            ob.scale = (v, v, v)
            ob.keyframe_insert("scale", frame=f)
    for i in range(n_open):
        src = obs[i]
        x, y, z = specs[i][0], specs[i][1], specs[i][2]
        cp = src.copy()
        cp.animation_data_clear()
        link(cp)
        cp.name = f"loopcloud{i:03d}"
        cp.location = (x + dx, y, z + dz)
        st = lrng.uniform(0.0, 8.0)
        cp.scale = (0.0, 0.0, 0.0)
        cp.keyframe_insert("scale", frame=1)
        cp.keyframe_insert("scale", frame=206)
        for f in range(210, FRAMES + 1, 4):
            v = smooth(206 + st, 238, f)
            cp.scale = (v, v, v)
            cp.keyframe_insert("scale", frame=f)
        cp.scale = (1.0, 1.0, 1.0)
        cp.keyframe_insert("scale", frame=FRAMES)
        obs.append(cp)
    print("CLOUDS", len(specs), "Z_BOT", round(Z_BOT, 1), "Z_TOP", round(Z_TOP, 1), "X1", round(X1, 1), "X2", round(X2, 1))
    return mat, obs, items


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
    data.dof.use_dof = True
    data.dof.aperture_fstop = 2.6
    ob = link(bpy.data.objects.new("cam", data))
    bpy.context.scene.camera = ob
    return ob


_PREVQ = [Quaternion()]


def animate_scene(cam, lights, flash_lights, cloud_mat, wisp_mats, mist_mat, sky_world, sun_mat, extra_mats=()):
    sc = bpy.context.scene
    tinted = [cloud_mat] + wisp_mats + [mist_mat] + list(extra_mats)
    wnt = sky_world.node_tree
    for f in range(1, FRAMES + 1):
        t = tof(f)
        fl = flash_at(f)
        # camera
        pos, q = cam_rig(t)
        if CLOSEUP == "side":
            hx, hz = hero_xz(t)
            pos = Vector((hx + 0.3, -5.2, hz + 0.1))
            q = Euler((math.pi / 2, 0, 0)).to_quaternion()
        elif CLOSEUP == "front":
            hx, hz = hero_xz(t)
            pos = Vector((hx + 4.2, -3.2, hz + 0.9))
            q = (Vector((hx + 0.9, 0.0, hz + 0.2)) - pos).to_track_quat("-Z", "Y")
        if f > 1 and q.dot(_PREVQ[0]) < 0:
            q.negate()
        _PREVQ[0] = q.copy()
        cam.rotation_mode = "QUATERNION"
        cam.location = pos
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        # tint
        light, shade, emit = tint(t, fl)
        for m in tinted:
            nt = m.node_tree
            gain_ = 1.5 if m.name == "vapor" else 1.0
            for nm, col in (("cl_light", light), ("cl_shade", shade)):
                n = nt.nodes.get(nm)
                if n:
                    n.outputs[0].default_value = (*(min(1.2, c * gain_) for c in col), 1)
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
        sv.default_value = smooth(5.9, 6.9, t) * (1.0 - smooth(7.0, 7.5, t))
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
    gl2 = tree.nodes.new("CompositorNodeGlare")
    gl2.glare_type = "STREAKS"
    for attr, val in (("quality", "MEDIUM"), ("threshold", 3.5), ("streaks", 2), ("angle_offset", 0.0),
                      ("fade", 0.86), ("mix", 0.0)):
        try:
            setattr(gl2, attr, val)
        except (AttributeError, TypeError):
            pass
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    tree.links.new(gl.outputs["Image"], gl2.inputs["Image"])
    tree.links.new(gl2.outputs["Image"], co.inputs["Image"])


# ----------------------------------------------------------------------------- the strike

def cache_world(names):
    """World position of named objects on every frame, read back from the evaluated scene."""
    sc = bpy.context.scene
    out = {n: [] for n in names}
    for f in range(1, FRAMES + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        for n in names:
            out[n].append(bpy.data.objects[n].matrix_world.translation.copy())
    sc.frame_set(1)
    return out


def bolt_materials():
    core = bpy.data.materials.new("strike-core")
    core.use_nodes = True
    nt = core.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1)
    em.inputs["Strength"].default_value = 26.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    halo = bpy.data.materials.new("strike-halo")
    halo.use_nodes = True
    set_blended(halo)
    nt = halo.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.45, 0.62, 1.0, 1)
    em.inputs["Strength"].default_value = 5.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = 0.30
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return core, halo


def zap_level(f):
    """(hit-flash, glow) on the hero: a white silhouette flash, a blue afterglow, then a steady charge."""
    k = f - F_HIT
    if k < 0:
        return 0.0, 0.0
    flash = 1.0 if k <= 1 else 0.0
    after = 0.8 * math.exp(-max(k - 2, 0) / 11.0)
    charge = 0.42 * smooth(F_HIT + 2, F_HIT + 9, f) * (1 - smooth(fof(6.05), fof(6.75), f))
    return flash, min(1.0, (after + charge) * (0.82 + 0.18 * math.sin(f * 1.9)))


def animate_zap(mats, root):
    """The bolt charges him: every body material glows, and a light on him lights the clouds around."""
    nodes = []
    for m in mats:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                nodes.append((n, tuple(n.inputs["Emission Color"].default_value[:3]), n.inputs["Emission Strength"].default_value))
    data = bpy.data.lights.new("zap", "POINT")
    data.color = (0.6, 0.78, 1.0)
    data.shadow_soft_size = 0.8
    data.use_shadow = False
    lamp = link(bpy.data.objects.new("zap", data), root)
    lamp.location = (0.4, 0.0, 0.5)
    for f in range(max(1, F_HIT - 1), FRAMES + 1):
        flash, glow = zap_level(f)
        w = min(1.0, flash + glow * 1.0)
        col = (1.0, 1.0, 1.0) if flash else (0.55, 0.78, 1.0)
        for n, base_col, base_str in nodes:
            n.inputs["Emission Color"].default_value = (*mixc(base_col, col, w), 1)
            n.inputs["Emission Strength"].default_value = lerp(base_str, 7.0 * flash + 1.7 * glow, w)
            n.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
            n.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        data.energy = 1500.0 * (flash * 1.5 + glow)
        data.keyframe_insert("energy", frame=f)


def _jit(rng, r):
    return Vector((rng.uniform(-r, r), rng.uniform(-r, r), rng.uniform(-r, r)))


def build_strike(rng, cache):
    """The bolt that comes down out of the cloud and lands on his raised fist, and follows it."""
    core, halo = bolt_materials()
    variants = []
    for v in range(3):
        top = Vector((rng.uniform(0.3, 1.0), rng.uniform(-0.2, 0.2), 16.0))
        pts = bolt_points(top, Vector((0, 0, 0)), rng, jitter=0.11, levels=6)
        bm, bm2 = bmesh.new(), bmesh.new()
        add_tube(bm, pts, 0.15, 0.07)
        add_tube(bm2, pts, 0.62, 0.30)
        for _ in range(3):
            k = rng.randint(len(pts) // 6, len(pts) * 2 // 3)
            side = rng.choice((-1, 1))
            end = pts[k] + Vector((side * rng.uniform(0.5, 1.2), 0, -rng.uniform(1.0, 2.0))) * 2.0
            bp = bolt_points(pts[k], end, rng, jitter=0.2, levels=4)
            add_tube(bm, bp, 0.06, 0.015)
            add_tube(bm2, bp, 0.25, 0.08)
        a = mesh_obj(f"strike{v}", bm, core, smooth_shade=False)
        b = mesh_obj(f"strike{v}-halo", bm2, halo, smooth_shade=False)
        a.visible_shadow = b.visible_shadow = False
        variants.append((a, b))
    for f in range(F_HIT - 1, F_HIT + len(PAT_BIG) + 1):
        k = f - F_HIT
        amp = PAT_BIG[k] if 0 <= k < len(PAT_BIG) else 0.0
        for v, pair in enumerate(variants):
            on = amp > 0.2 and (k % 3 == v)
            for ob in pair:
                ob.location = cache["glove-lead"][min(f, FRAMES) - 1]
                ob.hide_render = not on
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("hide_render", frame=f)


def build_arcs(rng, cache):
    """Electricity crawling over him: a few short arcs a frame, re-rolled every frame."""
    core, _ = bolt_materials()
    anchors = ["glove-lead", "glove-trail", "head", "boot-n", "boot-f", "sh_lead", "hero"]
    plan = [(f, 5) for f in range(F_HIT, F_HIT + 15)] + [(f, 2) for f in range(F_HIT + 15, fof(6.1), 3)]
    n = 0
    for f, count in plan:
        for _ in range(count):
            a, b = rng.sample(anchors, 2)
            pa = cache[a][f - 1] + _jit(rng, 0.15)
            if rng.random() < 0.65:
                pb = cache[b][f - 1] + _jit(rng, 0.2)
            else:
                pb = pa + Vector((rng.uniform(-1, 1), rng.uniform(-0.3, 0.3), rng.uniform(-1, 1))) * 1.6
            bm = bmesh.new()
            add_tube(bm, bolt_points(pa, pb, rng, jitter=0.3, levels=3), 0.038, 0.02)
            ob = mesh_obj(f"arc{n}", bm, core, smooth_shade=False)
            n += 1
            ob.visible_shadow = False
            for ff, hide in ((max(1, f - 1), True), (f, False), (min(FRAMES, f + 1), True)):
                ob.hide_render = hide
                ob.keyframe_insert("hide_render", frame=ff)


def build_sparks(rng, cache):
    """A shower of sparks thrown off the fist at the instant of impact, falling in slow motion."""
    m = bpy.data.materials.new("spark")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.82, 0.45, 1)
    em.inputs["Strength"].default_value = 10.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=1.0, matrix=Matrix.Diagonal((1.0, 0.12, 0.12, 1.0)))
    me = bpy.data.meshes.new("spark")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    p0 = cache["glove-lead"][F_HIT - 1]
    g = Vector((0.0, 0.0, -5.0))
    for i in range(72):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))
        d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
        v = d * rng.uniform(3.0, 11.0)
        life = rng.uniform(0.5, 1.1)
        L = rng.uniform(0.15, 0.34)
        ob = link(bpy.data.objects.new(f"spark{i}", me))
        ob.visible_shadow = False
        ob.rotation_euler = d.to_track_quat("X", "Z").to_euler()
        ob.scale = (0, 0, 0)
        ob.keyframe_insert("scale", frame=F_HIT - 1)
        f1 = min(FRAMES, fof(T_HIT + life) + 1)
        for f in range(F_HIT, f1 + 1):
            tau = tof(f) - T_HIT
            u = clamp(tau / life)
            ob.location = p0 + v * tau + g * (0.5 * tau * tau)
            sc_ = L * (1 - u) ** 0.7
            ob.scale = (sc_, sc_ * 0.9, sc_ * 0.9)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)


def build_flash_burst(cache):
    """The flash at the contact point: a ball of light that swells and is gone in seven frames."""
    m = bpy.data.materials.new("burst")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.9, 0.95, 1.0, 1)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
    ob = mesh_obj("burst", bm, m, None, tuple(cache["glove-lead"][F_HIT - 1]))
    ob.visible_shadow = False
    ob.scale = (0, 0, 0)
    ob.keyframe_insert("scale", frame=F_HIT - 1)
    for k, (size, strength) in enumerate(((0.3, 18), (0.62, 16), (0.85, 12), (0.85, 8), (0.65, 5), (0.45, 3), (0.2, 2))):
        f = F_HIT + k
        ob.location = cache["glove-lead"][f - 1]
        ob.scale = (size, size, size)
        em.inputs["Strength"].default_value = strength
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("scale", frame=f)
        em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    ob.scale = (0, 0, 0)
    ob.keyframe_insert("scale", frame=F_HIT + 7)


# ----------------------------------------------------------------------------- the world answers him

def simulate_clouds(items, shocks):
    """Clouds as heavy springs: he shoves them aside as he comes through, a shock blows them away,
    and they wobble back. Returns where each lane cloud was first hit, for the debris."""
    sub = 3
    st = [dict(ob=ob, rest=rest.copy(), r=r, pos=rest.copy(), vel=Vector((0, 0, 0)), hist=[], hit=False,
               side=(1.0 if (int(rest.x * 7.3) % 2) else -1.0), clear=1e9)
          for ob, rest, r in items]
    bursts, done = [], set()
    for f in range(1, FRAMES + 1):
        t0 = tof(f)
        t1 = tof(f + 1) if f < FRAMES else t0 + 1 / FPS
        dt = (t1 - t0) / sub
        for k in range(sub):
            t = t0 + k * dt
            hx, hz = hero_xz(t)
            H = Vector((hx, 0.0, hz))
            hv = Vector((speed(t), 0.0, speed(t) * 0.25))
            for si, (ts, c, strength, radius) in enumerate(shocks):
                if si in done or t < ts:
                    continue
                done.add(si)
                for q in st:
                    d = q["pos"] - c
                    dist = d.length
                    if 1e-3 < dist < radius:
                        dv = d / dist
                        dv.y = abs(dv.y)
                        q["vel"] += dv.normalized() * strength * (1 - dist / radius) ** 1.4 / (1 + 0.25 * q["r"])
            for q in st:
                m = 1.0 + 0.35 * q["r"]
                F = (q["rest"] - q["pos"]) * 11.0 - q["vel"] * 2.6
                rel = q["pos"] - H
                dist = rel.length
                rr = q["r"] * 0.95 + 1.0
                if q["rest"].y < 2.0:
                    q["clear"] = min(q["clear"], dist - rr)
                if 1e-3 < dist < rr + 3.0:
                    pen = 1 - max(dist - rr, 0.0) / 3.0
                    lat = Vector((0.0, rel.y, rel.z))
                    lat = lat.normalized() if lat.length > 0.4 else Vector((0.0, 0.35, q["side"])).normalized()
                    push = lat + rel.normalized() * 0.35
                    push.y = abs(push.y)
                    F += push.normalized() * 80.0 * pen * pen + hv * 0.5 * pen
                    if not q["hit"] and q["rest"].y < 2.0 and dist < rr + 1.2:
                        q["hit"] = True
                        bursts.append((t, q["pos"].copy(), q["r"], push.normalized()))
                q["vel"] += F / m * dt
                q["pos"] += q["vel"] * dt
        for q in st:
            q["hist"].append(q["pos"].copy())
    moved, worst = 0, 1e9
    for q in st:
        if max((h - q["rest"]).length for h in q["hist"]) < 0.03:
            continue
        moved += 1
        for f, pos in enumerate(q["hist"], start=1):
            q["ob"].location = pos
            q["ob"].keyframe_insert("location", frame=f)
        worst = min(worst, q["clear"])
    print("CLOUD SPRINGS", moved, "moved of", len(st), "| tightest lane clearance", round(worst, 2),
          "| debris bursts", len(bursts))
    return bursts


class Puffs:
    """Vapour puffs: each lives a short life, drifts, swirls and fades. One mesh, many objects."""

    def __init__(self, mat, rng):
        self.rng, self.n = rng, 0
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for fc in bm.faces:
            fc.smooth = True
        self.mesh = bpy.data.meshes.new("puff")
        bm.to_mesh(self.mesh)
        bm.free()
        self.mesh.materials.append(mat)

    def add(self, t0, p0, v, life, r, swirl=0.0, drag=1.6, g=(0.0, 0.0, 0.0)):
        f0 = fof(t0)
        f1 = min(FRAMES, fof(t0 + life) + 1)
        if f1 - f0 < 2:
            return
        ob = link(bpy.data.objects.new(f"puff{self.n}", self.mesh))
        self.n += 1
        ob.color = (0.0, 0.0, 0.0, 1.0)
        ob.visible_shadow = False
        g = Vector(g)
        ph = self.rng.uniform(0.0, 6.283)
        ob.scale = (0, 0, 0)
        if f0 > 1:
            ob.keyframe_insert("scale", frame=f0 - 1)
        for f in list(range(f0, f1, 2)) + [f1]:
            tau = tof(f) - t0
            u = clamp(tau / life)
            pos = Vector(p0) + v * ((1 - math.exp(-drag * tau)) / drag) + g * (0.5 * tau * tau)
            if swirl:
                pos += Vector((0.0, math.cos(7 * tau + ph), math.sin(7 * tau + ph))) * swirl * (1 - math.exp(-3 * tau))
            sz = r * (0.55 + 0.9 * u) * smooth(0.0, 0.2, u) * (1 - smooth(0.5, 1.0, u))
            ob.location = pos
            ob.scale = (sz, sz, sz)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        if f1 < FRAMES:
            ob.scale = (0, 0, 0)
            ob.keyframe_insert("scale", frame=f1 + 1)


def build_wake(puffs, cache, cape_pos, rng):
    """Vapour trailing off his boots, his fist and the tips of the cape: the air he has been through."""
    hum = lambda t: 0.45 + 0.55 * max(storm(t), mist_amount(t)) + 0.35 * gold(t)
    last = len(cape_pos[0]) - 1
    for f in range(2, FRAMES - 26):        # the trail runs out before the last frame (life < 0.9 s): it loops
        t, h = tof(f), hum(tof(f))
        for name in ("boot-n", "boot-f"):
            puffs.add(t, cache[name][f - 1] + _jit(rng, 0.08), Vector((rng.uniform(-.2, .2), rng.uniform(-.2, .2), rng.uniform(0, .35))),
                      life=0.85, r=(0.045 + 0.07 * h) * rng.uniform(0.75, 1.2), swirl=0.04)
        puffs.add(t, cache["glove-lead"][f - 1] + _jit(rng, 0.05), Vector((0, 0, 0.1)),
                  life=0.6, r=0.035 + 0.04 * h, swirl=0.24)
        if f % 2 == 0:
            for c in (2, 4):
                puffs.add(t, cape_pos[f - 1][last][c], Vector((0, 0, 0.2)), life=0.8, r=0.07 + 0.08 * h, swirl=0.1)


def build_shock(puffs, rng, t0):
    """The launch: a ring of vapour thrown out around him, and a cone that opens behind him as he accelerates."""
    hx, hz = hero_xz(t0)
    c = Vector((hx + 0.6, 0.0, hz))
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.1, 0.1)
        d = Vector((0.0, math.cos(a), math.sin(a)))
        puffs.add(t0, c + d * 0.7, d * (9.5 + rng.uniform(-1, 1)) + Vector((-1.5, 0, 0)), life=1.0, r=0.55, drag=2.6)
    for ff in range(fof(6.15), fof(6.95), 2):
        t = tof(ff)
        hx, hz = hero_xz(t)
        for i in range(8):
            a = 2 * math.pi * i / 8 + ff * 0.7
            d = Vector((0.0, math.cos(a), math.sin(a)))
            puffs.add(t, Vector((hx - 0.2, 0.0, hz)) + d * 0.5, d * 3.2, life=0.7, r=0.32, drag=1.8)


def _prism(bm, pts, z0, z1, mat):
    bot = [bm.verts.new((x, y, z0)) for x, y in pts]
    top = [bm.verts.new((x, y, z1)) for x, y in pts]
    faces = [bm.faces.new(bot[::-1]), bm.faces.new(top)]
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        faces.append(bm.faces.new((bot[i], bot[j], top[j], top[i])))
    for fc in faces:
        fc.material_index = mat


def _smooth_path(pts, n=12):
    """Catmull-Rom through the control points: a smooth centre line for the S."""
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1])
    return out


def _s_ribbon(bm, z0, z1, mat):
    """The Superman S as a ribbon of varying width: wedge-shaped ends, a heavy diagonal through the middle."""
    ctrl = [Vector(v) for v in ((0.23, 0.15), (0.10, 0.25), (-0.11, 0.25), (-0.20, 0.12), (-0.09, 0.015),
                                (0.10, -0.05), (0.20, -0.17), (0.07, -0.27), (-0.13, -0.26), (-0.23, -0.15))]
    path = [Vector((v.x * 0.80, v.y * 0.80 + 0.14)) for v in _smooth_path(ctrl)]   # sits high, in the wide part of the shield
    n = len(path)
    left, right = [], []
    for i, pnt in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        tan = (b - a).normalized()
        nor = Vector((-tan.y, tan.x))
        u = i / (n - 1)
        w = 0.010 + 0.050 * math.sin(math.pi * u) ** 0.6
        left.append(pnt + nor * w)
        right.append(pnt - nor * w)
    faces = []
    for z, flip in ((z1, False), (z0, True)):
        lv = [bm.verts.new((v.x, v.y, z)) for v in left]
        rv = [bm.verts.new((v.x, v.y, z)) for v in right]
        for i in range(n - 1):
            quad = (lv[i], rv[i], rv[i + 1], lv[i + 1])
            faces.append(bm.faces.new(quad[::-1] if flip else quad))
        if z == z1:
            top_l, top_r = lv, rv
        else:
            bot_l, bot_r = lv, rv
    for i in range(n - 1):
        faces.append(bm.faces.new((bot_l[i], bot_l[i + 1], top_l[i + 1], top_l[i])))
        faces.append(bm.faces.new((bot_r[i + 1], bot_r[i], top_r[i], top_r[i + 1])))
    faces.append(bm.faces.new((bot_l[0], top_l[0], top_r[0], bot_r[0])))
    faces.append(bm.faces.new((bot_l[-1], bot_r[-1], top_r[-1], top_l[-1])))
    for fc in faces:
        fc.material_index = mat


def emblem_mesh_classic():
    """A small Superman-style shield: flat top with sloped shoulders, straight sides down to a point,
    a red rim, a yellow field and the red S standing on it."""
    red = principled("emblem-red", (0.70, 0.02, 0.02), 0.45, emit=(0.8, 0.03, 0.03), emit_strength=0.6)
    yellow = principled("emblem-yellow", (1.0, 0.85, 0.10), 0.4, emit=(1.0, 0.82, 0.12), emit_strength=1.0)
    outer = [(-0.36, 0.48), (0.36, 0.48), (0.50, 0.32), (0.0, -0.56), (-0.50, 0.32)]
    cx, cy = 0.0, 0.03
    inner = [(cx + (x - cx) * 0.84, cy + (y - cy) * 0.84) for x, y in outer]
    bm = bmesh.new()
    _prism(bm, outer, 0.0, 0.07, 0)
    _prism(bm, inner, 0.07, 0.10, 1)
    _s_ribbon(bm, 0.10, 0.15, 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("emblem")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(red)
    me.materials.append(yellow)
    return me


PHOTO_POLY = [(83, 25), (217, 25), (232, 37), (243, 55), (250, 74), (150, 212), (50, 74), (57, 55), (68, 37)]
PHOTO_SIZE = (278.0, 240.0)


def emblem_mesh_photo():
    """The shield exactly as in the user's photo: its outline is the silhouette, its own pixels are the face
    (colour, a glow so it reads in the storm, and a bump so the engraved lines catch the light)."""
    try:
        here = Path(__file__).resolve().parent
    except NameError:
        here = Path(r"F:\AI-PROJECTS\longform-explainer\tools\blender")
    img = bpy.data.images.load(str(here / "assets" / "superman_emblem.png"), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    face = bpy.data.materials.new("emblem-photo")
    face.use_nodes = True
    nt = face.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.02
    L = nt.links.new
    # one blue body, as on the pressed tablets: the photo only decides light and dark (the relief of the S)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.01, 0.05, 0.16, 1)
    mid = els.new(0.5)
    mid.color = (0.05, 0.20, 0.50, 1)
    els[2].position, els[2].color = 1.0, (0.35, 0.65, 1.0, 1)
    L(bw.outputs["Val"], ramp.inputs["Fac"])
    L(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    L(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.7
    bsdf.inputs["Roughness"].default_value = 0.7
    bsdf.inputs["Metallic"].default_value = 0.0
    L(tex.outputs["Color"], bw.inputs["Color"])
    L(bw.outputs["Val"], bump.inputs["Height"])
    L(bump.outputs["Normal"], bsdf.inputs["Normal"])
    side = principled("emblem-photo-side", (0.03, 0.12, 0.32), 0.75, emit=(0.04, 0.14, 0.36), emit_strength=0.5)
    cx, cy, sc, inset = 150.0, 117.0, 200.0, 0.975
    pts = [(cx + (x - cx) * inset, cy + (y - cy) * inset) for x, y in PHOTO_POLY]
    bm = bmesh.new()
    top = [bm.verts.new(((x - cx) / sc, -(y - cy) / sc, 0.20)) for x, y in pts]
    bot = [bm.verts.new(((x - cx) / sc, -(y - cy) / sc, 0.0)) for x, y in pts]
    uv_layer = bm.loops.layers.uv.new("UVMap")
    ftop = bm.faces.new(top[::-1])
    others = [bm.faces.new(bot)]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        others.append(bm.faces.new((bot[i], bot[j], top[j], top[i])))
    ftop.material_index = 0
    for fc in others:
        fc.material_index = 1
    fback = others[0]
    res = bmesh.ops.bevel(bm, geom=list(ftop.edges) + list(fback.edges), offset=0.045, segments=2, profile=0.55, affect="EDGES")
    for fc in res["faces"]:
        fc.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for fc in bm.faces:
        if fc.normal.z > 0.98 and fc.calc_center_median().z > 0.19:
            fc.material_index = 0
            for loop in fc.loops:        # texture follows the final outline of the top face
                X, Y = loop.vert.co.x, loop.vert.co.y
                loop[uv_layer].uv = ((cx + X * sc) / PHOTO_SIZE[0], 1.0 - (cy - Y * sc) / PHOTO_SIZE[1])
        elif fc.normal.z < -0.98 and fc.calc_center_median().z < 0.01:
            fc.material_index = 0        # the S on the back too, mirrored so it reads right seen from behind
            for loop in fc.loops:
                X, Y = loop.vert.co.x, loop.vert.co.y
                loop[uv_layer].uv = ((cx - X * sc) / PHOTO_SIZE[0], 1.0 - (cy - Y * sc) / PHOTO_SIZE[1])
    me = bpy.data.meshes.new("emblem")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(face)
    me.materials.append(side)
    return me


def emblem_mesh():
    return emblem_mesh_photo() if OPT["emblem"] == "photo" else emblem_mesh_classic()


def build_emblem_rain(cam, rng):
    """It rains little Superman shields: they drift down the frame like falling leaves, rocking side to
    side so they mostly face the lens, on three depths, only in the storm."""
    me = emblem_mesh()
    n = 0
    for d, count, cycle, width in ((3.2, 4, 40, 0.15), (6.0, 9, 54, 0.11), (10.5, 14, 72, 0.08)):   # a slow drift: long enough to read the S
        hw, hh = HALF_W * d, HALF_H * d
        size = width * 2 * HALF_W * d
        for _ in range(count):
            ob = link(bpy.data.objects.new(f"shield{n}", me), cam)
            n += 1
            ob.visible_shadow = False
            ph = rng.uniform(0, 6.283)
            rock = rng.uniform(0.9, 1.4)
            spin_dir = rng.choice((-1.0, 1.0))
            f = rng.randint(1, cycle)
            while f < FRAMES:
                on = rng.random() < 0.95 * storm(tof(f))
                x0 = rng.uniform(-hw * 1.3, hw * 1.5)
                y0, y1 = hh * 1.1, -hh * 1.1
                x1 = x0 - 0.18 * (y0 - y1)
                vis = size if on else 0.0
                last = min(FRAMES, f + cycle - 1)
                for ff in list(range(f, last, 4)) + [last]:
                    u = (ff - f) / max(1, cycle - 1)
                    w = 2 * math.pi * rock * u * cycle / 30.0
                    ob.location = (lerp(x0, x1, u), lerp(y0, y1, u), -d)
                    ob.rotation_euler = (math.radians(38) * math.sin(0.7 * w + 3 * ph), ph + spin_dir * w * 0.5, math.radians(20) * math.sin(0.8 * w + 2 * ph))
                    vv = vis * min(1.0, storm(tof(ff)) * 2.0)      # they leave with the storm (the loop must end clean)
                    ob.scale = (vv, vv, vv)
                    ob.keyframe_insert("location", frame=ff)
                    ob.keyframe_insert("rotation_euler", frame=ff)
                    ob.keyframe_insert("scale", frame=ff)
                if last < FRAMES:
                    ob.scale = (0.0, 0.0, 0.0)
                    ob.keyframe_insert("scale", frame=last + 1)
                f += cycle + 1
    print("SHIELDS", n)


# ----------------------------------------------------------------------------- the one that comes close
# One emblem breaks from the rain: it flies right past the lens, turns face-on and catches the lightning,
# then falls in slow motion of its own (the film around it stays at speed) and goes on falling normally.
PILL_F0 = 148                                    # it enters from the right, above him
PILL_GLINT = 160                                 # face-on, lit by the bolt of 5.12 s
PILL_SLOW = (PILL_GLINT + 1, PILL_GLINT + 23)    # its own slow motion
PILL_RATE = 0.25                                 # speed of its own clock inside that window
PILL_SIZE = 0.25                                 # world units: ~40 % of the frame width at the pass


def pill_rate(f):
    a, b = PILL_SLOW
    w = smooth(a - 2, a + 3, f) * (1.0 - smooth(b - 1, b + 5, f))
    return 1.0 - (1.0 - PILL_RATE) * w


def pill_track():
    """Per output frame: (s, x, y). s is the pill's own clock (1 per frame at normal speed); x, y are screen
    fractions from the centre of the frame. Fast and straight on the pass, then it settles into a fall."""
    v_pass, v_fall = Vector((-0.0733, -0.0083)), Vector((-0.004, -0.0275))
    p = Vector((0.82, 0.40))
    s = 0.0
    rows = {}
    f = PILL_F0
    while True:
        rows[f] = (s, p.x + 0.014 * math.sin(0.55 * s), p.y)
        if p.y < -0.66 or f >= FRAMES:
            break
        rate = pill_rate(f)
        for _ in range(8):
            bw = smooth(9.0, 16.0, s)
            p += (v_pass * (1.0 - bw) + v_fall * bw) * (rate / 8)
            s += rate / 8
        f += 1
    return rows


def _pill_shine(mat):
    """A diagonal band of light that sweeps over the face (white-hot in the middle). Returns the two
    nodes to key: where the band is, and how strong."""
    nt = mat.node_tree
    N = nt.nodes
    bsdf = N["Principled BSDF"]
    ramp = next(n for n in N if n.bl_idname == "ShaderNodeValToRGB")
    for lk in list(nt.links):
        if lk.to_socket in (bsdf.inputs["Emission Color"], bsdf.inputs["Emission Strength"]):
            nt.links.remove(lk)

    def mth(op, a, b, clamp=False):
        n = N.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        for i, v in ((0, a), (1, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    xc, amp = N.new("ShaderNodeValue"), N.new("ShaderNodeValue")
    d = mth("ADD", sep.outputs["X"], mth("MULTIPLY", sep.outputs["Y"], 0.35))
    off = mth("ABSOLUTE", mth("SUBTRACT", d, xc.outputs[0]), 0.0)
    band = mth("POWER", mth("SUBTRACT", 1.0, mth("DIVIDE", off, 0.18), clamp=True), 2.0)
    mask = mth("MULTIPLY", band, amp.outputs[0])
    strength = mth("ADD", mth("MULTIPLY", mask, 7.0), 1.4)
    mix = N.new("ShaderNodeMixRGB")
    mix.blend_type = "MIX"
    nt.links.new(mth("MULTIPLY", mask, 1.4, clamp=True), mix.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Color1"])
    mix.inputs["Color2"].default_value = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(mix.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(strength, bsdf.inputs["Emission Strength"])
    return xc, amp


def build_hero_pill(cam, hero_root):
    rows = pill_track()
    last = max(rows)
    me = emblem_mesh()
    ob = link(bpy.data.objects.new("pill-hero", me), cam)
    ob.visible_shadow = False
    xc = amp = None
    if OPT["emblem"] == "photo":
        xc, amp = _pill_shine(me.materials[0])
    # the spark that rides the glint: a small white-hot bead on the shoulder, the glare turns it into a star
    spm = bpy.data.materials.new("pill-spark")
    spm.use_nodes = True
    snt = spm.node_tree
    snt.nodes.clear()
    so, se = snt.nodes.new("ShaderNodeOutputMaterial"), snt.nodes.new("ShaderNodeEmission")
    se.inputs["Color"].default_value = (0.85, 0.95, 1.0, 1)
    se.inputs["Strength"].default_value = 40.0
    snt.links.new(se.outputs["Emission"], so.inputs["Surface"])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.05)
    sme = bpy.data.meshes.new("pill-spark")
    bm.to_mesh(sme)
    bm.free()
    sme.materials.append(spm)
    spark = link(bpy.data.objects.new("pill-spark", sme), ob)
    spark.location = (-0.46, 0.36, 0.23)
    spark.visible_shadow = False
    # rack focus: the lens leaves him for the pill while it is close, then goes back
    foc = link(bpy.data.objects.new("pill-focus", None))
    c1 = foc.constraints.new("COPY_LOCATION")
    c1.target = hero_root
    c2 = foc.constraints.new("COPY_LOCATION")
    c2.target = ob
    cam.data.dof.focus_object = foc

    def key(o, f, loc=None, rot=None, scale=None):
        if loc is not None:
            o.location = loc
            o.keyframe_insert("location", frame=f)
        if rot is not None:
            o.rotation_euler = rot
            o.keyframe_insert("rotation_euler", frame=f)
        if scale is not None:
            o.scale = (scale, scale, scale)
            o.keyframe_insert("scale", frame=f)

    for f in (1, PILL_F0 - 1):
        key(ob, f, loc=(0, 0, -2.0), rot=(0, 0, 0), scale=0.0)
        key(spark, f, scale=0.0)
        c2.influence = 0.0
        c2.keyframe_insert("influence", frame=f)
    s_end = None
    for f in range(PILL_F0, last + 1):
        s, x, y = rows[f]
        d = 1.15 + 0.045 * min(s, 12.0) + 0.028 * max(s - 12.0, 0.0)      # close to the glass on the pass, then it settles back
        key(ob, f,
            loc=(x * 2 * HALF_W * d, y * 2 * HALF_H * d, -d),
            rot=(math.radians(14 * math.sin(0.09 * s + 0.5) + 8), math.radians(-92 + 7 * s),
                 math.radians(10 * math.sin(0.07 * s + 1.2) - 8)),
            scale=PILL_SIZE)
        pulse = math.exp(-((f - (PILL_GLINT + 1.5)) / 2.3) ** 2) + 0.4 * math.exp(-((f - (PILL_GLINT + 12)) / 3.5) ** 2)
        key(spark, f, scale=2.6 * pulse)
        if xc is not None:
            xc.outputs[0].default_value = -0.80 + 1.60 * smooth(10.0, 21.0, s)
            xc.outputs[0].keyframe_insert("default_value", frame=f)
            if s_end is None and s >= 21.0:
                s_end = f
            amp.outputs[0].default_value = smooth(PILL_GLINT - 3, PILL_GLINT, f) * (1.0 - (smooth(s_end - 3, s_end, f) if s_end else 0.0))
            amp.outputs[0].keyframe_insert("default_value", frame=f)
        c2.influence = smooth(PILL_F0 + 1, PILL_F0 + 7, f) * (1.0 - smooth(PILL_SLOW[1] + 1, PILL_SLOW[1] + 9, f))
        c2.keyframe_insert("influence", frame=f)
    if last < FRAMES:
        key(ob, last + 1, loc=(0, 0, -2.0), scale=0.0)
        key(spark, last + 1, scale=0.0)
        c2.influence = 0.0
        c2.keyframe_insert("influence", frame=last + 1)
    print("PILL", PILL_F0, "->", last)


def build_rain2(cam, rng):
    """Rain as real streaks: thin emissive needles hung off the camera at three depths, each falling
    across the frame in a few frames and being re-thrown. Opaque, so depth of field and motion blur
    treat them like anything else (a transparent rain plane smeared and greyed the whole picture)."""
    m = bpy.data.materials.new("rain")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.78, 0.88, 1.0, 1)
    em.inputs["Strength"].default_value = 2.2
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=1.0,
                              matrix=Matrix.Diagonal((0.0012, 0.040, 0.0012, 1.0)))
    me = bpy.data.meshes.new("rain")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    tilt = math.radians(-14)
    n = 0
    for d, count, cycle in ((3.2, 26, 5), (6.0, 40, 6), (10.5, 54, 8)):
        hw, hh = HALF_W * d, HALF_H * d
        for _ in range(count):
            ob = link(bpy.data.objects.new(f"rain{n}", me), cam)
            n += 1
            ob.rotation_euler = (0.0, 0.0, tilt)
            ob.visible_shadow = False
            x0 = rng.uniform(-hw * 1.2, hw * 1.2)
            f = rng.randint(1, cycle)
            while f < FRAMES:
                t = tof(f)
                on = rng.random() < 0.95 * storm(t)
                x_start = rng.uniform(-hw * 1.3, hw * 1.5)
                y_top, y_bot = hh * 1.1, -hh * 1.1
                x_end = x_start - 0.25 * (y_top - y_bot)
                z = -d
                for ff, (x, y), vis in ((f, (x_start, y_top), 1.0 if on else 0.0),
                                        (min(FRAMES, f + cycle - 1), (x_end, y_bot), 1.0 if on else 0.0),
                                        (min(FRAMES, f + cycle), (x_end, y_bot), 0.0)):
                    ob.location = (x, y, z)
                    ob.scale = (d * vis, d * vis, d * vis)
                    ob.keyframe_insert("location", frame=ff)
                    ob.keyframe_insert("scale", frame=ff)
                f += cycle + 1
    print("RAIN streaks", n)


def build_rain(cam):
    """Sheets of rain on the lens side, three depths, falling in story time (so it slows in slow motion)."""
    for i, (d, strength, sx, sy, spd) in enumerate(((2.4, 0.9, 500, 11, 1.15), (5.0, 0.7, 650, 14, 1.0), (9.5, 0.55, 800, 18, 0.85))):
        m = bpy.data.materials.new(f"rain{i}")
        m.use_nodes = True
        set_blended(m)
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        coord = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (sx, sy, 1.0)
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(14))
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 0.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.66
        ramp.color_ramp.elements[1].position = 0.74
        gain = nt.nodes.new("ShaderNodeMath")
        gain.operation = "MULTIPLY"
        gain.inputs[1].default_value = 0.0
        emi = nt.nodes.new("ShaderNodeEmission")
        emi.inputs["Color"].default_value = (0.74, 0.86, 1.0, 1)
        emi.inputs["Strength"].default_value = 2.4
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        L = nt.links.new
        L(coord.outputs["Generated"], mp.inputs["Vector"])
        L(mp.outputs["Vector"], nz.inputs["Vector"])
        L(nz.outputs["Fac"], ramp.inputs["Fac"])
        L(ramp.outputs["Color"], gain.inputs[0])
        L(gain.outputs[0], mix.inputs["Fac"])
        L(tr.outputs["BSDF"], mix.inputs[1])
        L(emi.outputs["Emission"], mix.inputs[2])
        L(mix.outputs["Shader"], out.inputs["Surface"])
        me = bpy.data.meshes.new(f"rain{i}")
        w, h = 2 * HALF_W * d * 1.6, 2 * HALF_H * d * 1.6
        me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(m)
        ob = link(bpy.data.objects.new(f"rain{i}", me), cam)
        ob.location = (0, 0, -d)
        ob.visible_shadow = False
        for f in range(1, FRAMES + 1, 2):
            t = tof(f)
            mp.inputs["Location"].default_value = (0.0, 2.6 * sy * spd * t + i * 7.3, 0.0)
            gain.inputs[1].default_value = strength * 0.5 * storm(t)
            mp.inputs["Location"].keyframe_insert("default_value", frame=f)
            gain.inputs[1].keyframe_insert("default_value", frame=f)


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
    cam.data.dof.focus_object = hero["root"]
    cape_ob, cape_mat, cape_pos = build_cape()
    cache = cache_world(("hero", "head", "glove-lead", "glove-trail", "boot-n", "boot-f", "sh_lead"))
    animate_zap(hero["mats"] + [cape_mat], hero["root"])
    build_strike(rng, cache)
    build_arcs(rng, cache)
    build_sparks(rng, cache)
    build_flash_burst(cache)
    cloud_mat, _, cloud_items = build_clouds(rng)
    shocks = [(T_HIT, cache["glove-lead"][F_HIT - 1].copy(), 5.0, 9.0),
              (6.4, Vector((hero_xz(6.4)[0], 0.0, hero_xz(6.4)[1])), 12.0, 16.0)]
    bursts = simulate_clouds(cloud_items, shocks)
    vapor_mat = cloud_material("vapor")
    puffs = Puffs(vapor_mat, rng)
    build_wake(puffs, cache, cape_pos, rng)
    build_shock(puffs, rng, 6.4)
    for tb, pos, rad, dirv in bursts:
        for _ in range(11):
            d = (dirv * 1.3 + _jit(rng, 1.0)).normalized()
            puffs.add(tb, pos + d * rad * 0.4, d * rng.uniform(2.5, 6.0), life=0.9, r=rng.uniform(0.25, 0.5), drag=2.0)
    print("PUFFS", puffs.n)
    wisp_mats, _ = build_wisps()
    mist_mat, _ = build_mist(cam)
    bolts = build_bolts(rng)
    animate_bolts(bolts)
    flash_lights = build_flash_lights()
    sun_mat, _ = build_sun_disc()
    (build_emblem_rain if OPT["rain"] == "emblems" else build_rain2)(cam, rng)
    if OPT["rain"] == "emblems" and OPT["pill"]:
        build_hero_pill(cam, hero["root"])
    animate_scene(cam, lights, flash_lights, cloud_mat, wisp_mats, mist_mat, world, sun_mat, extra_mats=[vapor_mat])
    if OPT["bloom"]:
        add_glare(sc)
    print(f"BUILD {time.time() - t0:.1f}s")
    return sc


def write_events(out):
    """Output-time of every beat, so the sound lands on the picture, slow motion included."""
    real = lambda t: (fof(t) - 1) / FPS
    ev = dict(
        bolts=[dict(t=real(b["t"]), power=b["power"], d=b["d"], big=bool(b.get("big"))) for b in BOLTS],
        hit=(F_HIT - 1) / FPS, slow=[(F_HIT - 5 - 1) / FPS, (F_HIT + 17 - 1) / FPS],
        launch=real(5.95), breakout=real(6.4), roll=[real(6.55), real(7.45)])
    if OPT["rain"] == "emblems" and OPT["pill"]:
        last = max(pill_track())
        ev["pill"] = dict(enter=(PILL_F0 - 1) / FPS, glint=(PILL_GLINT - 1) / FPS,
                          slow=[(PILL_SLOW[0] - 1) / FPS, (PILL_SLOW[1] - 1) / FPS], exit=(last - 1) / FPS)
    (out / "events.json").write_text(json.dumps(ev, indent=1))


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
    ap.add_argument("--emblem-test", action="store_true")
    ap.add_argument("--rain", choices=["emblems", "streaks"], default="emblems")
    ap.add_argument("--emblem", choices=["photo", "classic"], default="photo")
    ap.add_argument("--no-blur", action="store_true")
    ap.add_argument("--no-pill", action="store_true")
    ap.add_argument("--no-bloom", action="store_true")
    ap.add_argument("--no-shadow", action="store_true")
    a = ap.parse_args(argv)
    global CLOSEUP
    CLOSEUP = a.closeup
    OPT.update(blur=not a.no_blur, bloom=not a.no_bloom, shadow=not a.no_shadow, rain=a.rain, emblem=a.emblem, pill=not a.no_pill)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sc = build(a.scale, a.samples)
    write_events(out)
    if a.emblem_test:
        cam = bpy.context.scene.camera
        cam.data.dof.use_dof = False
        ob = link(bpy.data.objects.new("emblem-test", emblem_mesh()), cam)
        ob.location = (0, 0, -2.4)
        ob.scale = (0.8, 0.8, 0.8)
        for f in range(1, FRAMES + 1):
            ob.rotation_euler = (math.radians(25), math.radians(-40 if f <= 100 else 150), 0.0)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)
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
