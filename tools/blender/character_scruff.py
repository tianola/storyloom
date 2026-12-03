"""Scruff: a crayon-style 3D character rig, built from the user's hand drawing (hunched, spiky
black hair, grey body, striped shorts, plate with two lines of flour).

Everything is procedural, so the look can be tuned from the constants and nothing depends on an
imported file. The result is a normal rigged model: one armature (ScruffRig), every part skinned
rigidly to its bone through a vertex group + Armature modifier (re-weight by hand if you want
softer joints), a toon material with crayon grain, and an inverted-hull outline per part.

Run (look check):
    blender -b -P tools/blender/character_scruff.py -- --still 1 --angle 25 --out DIR
Run (animation frames + .blend):
    blender -b -P tools/blender/character_scruff.py -- --render --out DIR --scale 50
Flags: --still FRAME, --angle DEG (0 = side view, positive swings the camera toward his face),
--render (all frames), --scale PCT, --samples N, --save (write scruff_rig.blend).

The clip is a 4 s loop at 24 fps: he stands bored over the pan (breathing, sizzle jitter), then
flicks the pan, the rashers tumble in the air, he watches them up and down, and catches them.
"""
import argparse
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

FPS = 24
FRAMES = 97  # frame 1 and frame 97 are the same pose, so the loop is seamless
RES = (1080, 1080)

GREY = (0.74, 0.74, 0.76)
PAN_DARK = (0.82, 0.82, 0.84)
PAN_IN = (0.5, 0.5, 0.53)
RED = (0.85, 0.12, 0.10)
BLACK = (0.0, 0.0, 0.0)


# ---------------------------------------------------------------- materials
def toon(name, base, grain=0.10):
    """Three-step toon shading with a crayon grain, output as flat emission."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out = N("ShaderNodeOutputMaterial")
    em = N("ShaderNodeEmission")
    dif = N("ShaderNodeBsdfDiffuse")
    s2r = N("ShaderNodeShaderToRGB")
    ramp = N("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.62, 0.62, 0.62, 1)
    el[1].position, el[1].color = 0.12, (0.82, 0.82, 0.82, 1)
    e3 = el.new(0.32)
    e3.color = (1.0, 1.0, 1.0, 1)
    tint = N("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = 1.0
    tint.inputs[7].default_value = (*base, 1.0)
    tc = N("ShaderNodeTexCoord")
    noise = N("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 90.0
    noise.inputs["Detail"].default_value = 3.0
    gr = N("ShaderNodeValToRGB")
    gr.color_ramp.elements[0].color = (1 - grain, 1 - grain, 1 - grain, 1)
    gr.color_ramp.elements[1].color = (1, 1, 1, 1)
    grainmix = N("ShaderNodeMix")
    grainmix.data_type = "RGBA"
    grainmix.blend_type = "MULTIPLY"
    grainmix.inputs[0].default_value = 1.0
    L = nt.links.new
    L(dif.outputs["BSDF"], s2r.inputs["Shader"])
    L(s2r.outputs["Color"], ramp.inputs["Fac"])
    L(ramp.outputs["Color"], tint.inputs[6])
    L(tc.outputs["Object"], noise.inputs["Vector"])
    L(noise.outputs["Fac"], gr.inputs["Fac"])
    L(tint.outputs[2], grainmix.inputs[6])
    L(gr.outputs["Color"], grainmix.inputs[7])
    L(grainmix.outputs[2], em.inputs["Color"])
    L(em.outputs["Emission"], out.inputs["Surface"])
    return m


def flat(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- geometry (world, rest pose)
def _xf(bm, verts, m):
    bmesh.ops.transform(bm, matrix=m, verts=verts)


def add_sphere(bm, c, radii, rot=(0, 0, 0), seg=20):
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    m = (Matrix.Translation(c) @ Euler(rot, "XYZ").to_matrix().to_4x4()
         @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0)))
    _xf(bm, res["verts"], m)


def add_limb(bm, p0, p1, r0, r1, seg=14):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    _xf(bm, res["verts"], Matrix.Translation((p0 + p1) / 2) @ rot)
    add_sphere(bm, p0, (r0, r0, r0), seg=14)
    add_sphere(bm, p1, (r1, r1, r1), seg=14)


def add_cyl_z(bm, c, r, h, seg=36):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    _xf(bm, res["verts"], Matrix.Translation(c))


def add_box(bm, c, size, rot=(0, 0, 0)):
    res = bmesh.ops.create_cube(bm, size=1.0)
    m = (Matrix.Translation(c) @ Euler(rot, "XYZ").to_matrix().to_4x4()
         @ Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    _xf(bm, res["verts"], m)


def add_spike(bm, base, tip, r, seg=6):
    add_limb_cone = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=0.0,
                                          depth=(Vector(tip) - Vector(base)).length)
    d = Vector(tip) - Vector(base)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    _xf(bm, add_limb_cone["verts"], Matrix.Translation((Vector(base) + Vector(tip)) / 2) @ rot)


# ---------------------------------------------------------------- rig
# name: (head, tail, parent)   (character faces +X, z up, camera looks along +Y)
BONES = {
    "Hips": ((0, 0, 0.92), (0, 0, 1.0), None),
    "Spine": ((0, 0, 1.0), (0.08, 0, 1.28), "Hips"),
    "Chest": ((0.08, 0, 1.28), (0.24, 0, 1.5), "Spine"),
    "Neck": ((0.24, 0, 1.5), (0.36, 0, 1.58), "Chest"),
    "Head": ((0.36, 0, 1.58), (0.47, 0, 1.8), "Neck"),
    "UpperArm.R": ((0.24, -0.22, 1.48), (0.38, -0.25, 1.18), "Chest"),
    "ForeArm.R": ((0.38, -0.25, 1.18), (0.7, -0.2, 1.05), "UpperArm.R"),
    "Hand.R": ((0.7, -0.2, 1.05), (0.8, -0.2, 1.03), "ForeArm.R"),
    "UpperArm.L": ((0.24, 0.22, 1.48), (0.3, 0.26, 1.15), "Chest"),
    "ForeArm.L": ((0.3, 0.26, 1.15), (0.36, 0.24, 0.9), "UpperArm.L"),
    "Hand.L": ((0.36, 0.24, 0.9), (0.37, 0.24, 0.8), "ForeArm.L"),
    "Thigh.R": ((0.0, -0.1, 0.9), (0.0, -0.1, 0.5), "Hips"),
    "Shin.R": ((0.0, -0.1, 0.5), (0.0, -0.1, 0.1), "Thigh.R"),
    "Foot.R": ((0.0, -0.1, 0.1), (0.2, -0.1, 0.05), "Shin.R"),
    "Thigh.L": ((0.0, 0.1, 0.9), (0.0, 0.1, 0.5), "Hips"),
    "Shin.L": ((0.0, 0.1, 0.5), (0.0, 0.1, 0.1), "Thigh.L"),
    "Foot.L": ((0.0, 0.1, 0.1), (0.2, 0.1, 0.05), "Shin.L"),
    "Pan": ((0.8, -0.2, 1.03), (1.0, -0.2, 1.03), "Hand.R"),
}


def build_rig():
    data = bpy.data.armatures.new("ScruffRig")
    arm = bpy.data.objects.new("ScruffRig", data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (h, t, par) in BONES.items():
        eb = data.edit_bones.new(name)
        eb.head, eb.tail = Vector(h), Vector(t)
        if par:
            eb.parent = data.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    data.display_type = "STICK"
    arm.show_in_front = True
    return arm


def skin(arm, name, bm, bone, mats, outline=0.0):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = arm
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    if outline:
        sol = ob.modifiers.new("Outline", "SOLIDIFY")
        sol.thickness = outline
        sol.offset = 1.0
        sol.use_flip_normals = True
        sol.material_offset = 1
    return ob


def build_character(arm, mats):
    body, black, pan_dark, pan_in = mats["body"], mats["black"], mats["pan_dark"], mats["pan_in"]
    bm = lambda: bmesh.new()  # noqa: E731
    OUT = 0.013

    # torso
    b = bm(); add_limb(b, (0, 0, 0.98), (0.1, 0, 1.3), 0.12, 0.125); skin(arm, "Torso", b, "Spine", [body, black], OUT)
    b = bm(); add_sphere(b, (0.19, 0, 1.42), (0.15, 0.2, 0.19), (0, math.radians(-25), 0)); skin(arm, "Chest", b, "Chest", [body, black], OUT)
    b = bm(); add_limb(b, (0.3, 0, 1.5), (0.4, 0, 1.58), 0.055, 0.05); skin(arm, "Neck", b, "Neck", [body, black], OUT)
    # pelvis and shorts (shorts belong to hips/thighs so they move with them)
    b = bm(); add_sphere(b, (0, 0, 0.93), (0.17, 0.21, 0.14)); skin(arm, "Pelvis", b, "Hips", [body, black], OUT)
    for side, y in (("R", -0.1), ("L", 0.1)):
        b = bm(); add_limb(b, (0, y, 0.93), (0, y, 0.62), 0.15, 0.145, seg=18)
        skin(arm, f"Shorts.{side}", b, f"Thigh.{side}", [body, black], OUT)
        b = bm()
        for x in (-0.06, 0.0, 0.06):
            add_limb(b, (x, y * 2.45, 0.9), (x, y * 2.45, 0.66), 0.008, 0.008, seg=6)
        skin(arm, f"ShortsLines.{side}", b, f"Thigh.{side}", [black, black])
        # legs
        b = bm(); add_limb(b, (0, y, 0.64), (0, y, 0.5), 0.055, 0.05); skin(arm, f"Thigh.{side}", b, f"Thigh.{side}", [body, black], OUT)
        b = bm(); add_limb(b, (0, y, 0.5), (0, y, 0.1), 0.05, 0.042); skin(arm, f"Shin.{side}", b, f"Shin.{side}", [body, black], OUT)
        b = bm(); add_sphere(b, (0.09, y, 0.05), (0.17, 0.07, 0.05)); skin(arm, f"Foot.{side}", b, f"Foot.{side}", [body, black], OUT)
    # arms and hands
    b = bm(); add_limb(b, (0.24, -0.22, 1.48), (0.38, -0.25, 1.18), 0.055, 0.048); skin(arm, "UpperArm.R", b, "UpperArm.R", [body, black], OUT)
    b = bm(); add_limb(b, (0.38, -0.25, 1.18), (0.7, -0.2, 1.05), 0.048, 0.042); skin(arm, "ForeArm.R", b, "ForeArm.R", [body, black], OUT)
    b = bm(); add_sphere(b, (0.78, -0.2, 1.03), (0.07, 0.06, 0.06)); skin(arm, "Hand.R", b, "Hand.R", [body, black], OUT)
    b = bm(); add_limb(b, (0.24, 0.22, 1.48), (0.3, 0.26, 1.15), 0.055, 0.048); skin(arm, "UpperArm.L", b, "UpperArm.L", [body, black], OUT)
    b = bm(); add_limb(b, (0.3, 0.26, 1.15), (0.36, 0.24, 0.9), 0.048, 0.042); skin(arm, "ForeArm.L", b, "ForeArm.L", [body, black], OUT)
    b = bm(); add_sphere(b, (0.37, 0.24, 0.85), (0.06, 0.06, 0.075)); skin(arm, "Hand.L", b, "Hand.L", [body, black], OUT)

    # head, face, hair
    H = Vector((0.47, 0, 1.58))
    b = bm(); add_sphere(b, H, (0.22, 0.19, 0.25), seg=28); skin(arm, "Head", b, "Head", [body, black], OUT)
    b = bm()
    for s in (-1, 1):  # sleepy slit eyes and heavy brows
        add_sphere(b, H + Vector((0.194, s * 0.088, 0.02)), (0.014, 0.04, 0.014), (0, 0, 0), seg=10)
        add_limb(b, H + Vector((0.186, s * 0.125, 0.08)), H + Vector((0.196, s * 0.055, 0.058)), 0.008, 0.008, seg=6)
    add_limb(b, H + Vector((0.198, -0.08, -0.125)), H + Vector((0.205, 0.0, -0.11)), 0.009, 0.009, seg=6)
    add_limb(b, H + Vector((0.205, 0.0, -0.11)), H + Vector((0.198, 0.08, -0.125)), 0.009, 0.009, seg=6)
    skin(arm, "Face", b, "Head", [black, black])
    rnd = random.Random(7)
    b = bm()
    add_sphere(b, H + Vector((-0.05, 0, 0.07)), (0.215, 0.2, 0.19), seg=18)  # hair mass
    for i in range(95):  # spikes over the top and back
        a = rnd.uniform(0, 2 * math.pi)
        e = rnd.uniform(0.15, 1.35)
        dv = Vector((-0.5 * math.cos(a) * math.cos(e) - 0.15, math.sin(a) * math.cos(e) * 1.1, math.sin(e) + 0.25)).normalized()
        base = H + Vector((-0.05, 0, 0.05)) + dv * 0.15
        add_spike(b, base, base + dv * rnd.uniform(0.14, 0.38), rnd.uniform(0.02, 0.04))
    for i in range(14):  # strands drooping over the face
        y = rnd.uniform(-0.12, 0.12)
        base = H + Vector((0.1, y, 0.17))
        tip = base + Vector((rnd.uniform(0.1, 0.2), y * 0.3, rnd.uniform(-0.38, -0.2)))
        add_spike(b, base, tip, rnd.uniform(0.02, 0.03))
    skin(arm, "Hair", b, "Head", [black, black])

    # plate with two lines of flour (the "Pan" bone is the plate)
    b = bm(); add_cyl_z(b, (1.0, -0.2, 1.03), 0.21, 0.025); skin(arm, "Plate", b, "Pan", [pan_dark, black], 0.01)
    b = bm(); add_cyl_z(b, (1.0, -0.2, 1.03), 0.16, 0.028); skin(arm, "PlateInside", b, "Pan", [pan_in, black])
    b = bm()
    add_box(b, (1.0, -0.25, 1.05), (0.24, 0.02, 0.008), (0, 0, math.radians(4)))
    add_box(b, (1.0, -0.15, 1.05), (0.24, 0.02, 0.008), (0, 0, math.radians(-3)))
    skin(arm, "FlourLines", b, "Pan", [mats["flour"], mats["flour"]])

    # ground blob so he does not float
    b = bm(); add_sphere(b, (0.4, 0, 0.0), (0.75, 0.42, 0.004), seg=24)
    skin(arm, "ShadowBlob", b, "Hips", [mats["shadow"], mats["shadow"]])


# ---------------------------------------------------------------- animation
def _B(arm, bone):
    return arm.data.bones[bone].matrix_local.to_3x3()


def key_rot(arm, bone, frames_deg):
    """frames_deg: [(frame, (rx, ry, rz))] in degrees about the GLOBAL axes at rest.
    Converted into the bone's own basis so the pose is the same whatever the bone roll is."""
    pb = arm.pose.bones[bone]
    pb.rotation_mode = "QUATERNION"
    B = _B(arm, bone)
    for f, (rx, ry, rz) in frames_deg:
        R = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()
        pb.rotation_quaternion = (B.inverted() @ R @ B).to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=f)


def key_loc(arm, bone, frames_vec):
    pb = arm.pose.bones[bone]
    B = _B(arm, bone)
    for f, v in frames_vec:
        pb.location = B.inverted() @ Vector(v)
        pb.keyframe_insert("location", frame=f)


def key_spin_y(arm, bone, frames_deg):
    """Continuous tumble about the global Y axis (more than 360 degrees allowed): Euler keys."""
    pb = arm.pose.bones[bone]
    pb.rotation_mode = "XYZ"
    a = _B(arm, bone).inverted() @ Vector((0, 1, 0))
    for f, deg in frames_deg:
        pb.rotation_euler = Euler(a * math.radians(deg), "XYZ")
        pb.keyframe_insert("rotation_euler", frame=f)
    for fc in arm.animation_data.action.fcurves:
        if fc.data_path == f'pose.bones["{bone}"].rotation_euler':
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def animate(arm):
    Y = lambda *vals: [(f, (0, v, 0)) for f, v in vals]  # noqa: E731  pitch about global Y
    L = 97
    breathe = lambda amp: [(1, 0), (25, -amp), (49, 0), (73, -amp), (L, 0)]  # noqa: E731

    key_loc(arm, "Hips", [(f, (0, 0, z)) for f, z in
                          [(1, 0), (25, .006), (28, -.025), (36, 0), (46, 0), (60, -.02), (72, 0), (85, .006), (L, 0)]])
    key_rot(arm, "Spine", Y((1, 0), (25, -1), (28, 3), (36, -4), (48, -2), (60, 3), (72, 0), (85, -1), (L, 0)))
    key_rot(arm, "Chest", Y((1, 0), (25, -1.5), (28, 5), (36, -6), (48, -3), (60, 4), (72, 0), (85, -1.5), (L, 0)))
    key_rot(arm, "Neck", Y((1, 0), (28, 2), (40, -6), (54, -2), (60, 3), (72, 0), (L, 0)))
    key_rot(arm, "Head", Y((1, 0), (25, 2), (28, 6), (36, -8), (44, -18), (54, -6), (60, 8), (72, 2), (85, 0), (L, 0)))
    key_rot(arm, "UpperArm.R", Y((1, 0), (28, 8), (36, -14), (46, -6), (58, 6), (72, 0), (L, 0)))
    key_rot(arm, "ForeArm.R", Y((1, 0), (28, 12), (36, -40), (46, -10), (58, 14), (66, 2), (72, 0), (L, 0)))
    key_rot(arm, "Hand.R", Y((1, 0), (36, -15), (46, 0), (58, 8), (72, 0), (L, 0)))
    key_rot(arm, "UpperArm.L", Y((1, 0), (36, -8), (50, 4), (72, 0), (L, 0)))
    key_rot(arm, "ForeArm.L", Y((1, 0), (36, -10), (50, 5), (72, 0), (L, 0)))
    for s in "RL":
        key_rot(arm, f"Thigh.{s}", Y((1, 0), (28, -14), (36, 0), (60, -10), (72, 0), (L, 0)))
        key_rot(arm, f"Shin.{s}", Y((1, 0), (28, 14), (36, 0), (60, 10), (72, 0), (L, 0)))
    jit = lambda frames: [(f, 1.5 * (1 if i % 2 else -1)) for i, f in enumerate(frames)]  # noqa: E731
    pan = [(1, 0)] + jit([5, 9, 13, 17, 21, 25]) + [(28, 0), (36, -12), (46, -4), (58, 10), (66, 0), (70, 0)] \
        + jit([74, 78, 82, 86, 90, 94]) + [(L, 0)]
    key_rot(arm, "Pan", Y(*pan))


# ---------------------------------------------------------------- scene
def setup_scene(scale, samples):
    sc = bpy.context.scene
    r = sc.render
    r.engine = "BLENDER_EEVEE_NEXT"
    r.fps = FPS
    sc.frame_start, sc.frame_end = 1, FRAMES
    r.resolution_x, r.resolution_y = RES
    r.resolution_percentage = scale
    r.image_settings.file_format = "PNG"
    sc.eevee.taa_render_samples = samples
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("paper")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Color"].default_value = (1, 1, 1, 1)
    bg_lit = nt.nodes.new("ShaderNodeBackground")
    bg_lit.inputs["Color"].default_value = (0.5, 0.5, 0.52, 1)
    bg_lit.inputs["Strength"].default_value = 0.6
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg_lit.outputs["Background"], mix.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    sc.world = w
    sun = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(55), math.radians(15), math.radians(-35))
    sc.collection.objects.link(sun)
    return sc


def setup_camera(sc, angle_deg):
    tgt = bpy.data.objects.new("CamTarget", None)
    tgt.location = (0.6, 0, 0.92)
    sc.collection.objects.link(tgt)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens = 60
    a, d = math.radians(angle_deg), 4.0
    cam.location = (0.6 + math.sin(a) * d, -math.cos(a) * d, 2.1)
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    sc.collection.objects.link(cam)
    sc.camera = cam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--still", type=int)
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--angle", type=float, default=25.0)
    ap.add_argument("--scale", type=int, default=50)
    ap.add_argument("--samples", type=int, default=16)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    os.makedirs(args.out, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = setup_scene(args.scale, args.samples)
    mats = {
        "body": toon("Body", GREY), "black": flat("Black", BLACK), "pan_dark": toon("PanDark", PAN_DARK, 0.06),
        "pan_in": toon("PanInside", PAN_IN), "flour": flat("Flour", (0.97, 0.96, 0.92)), "shadow": flat("Shadow", (0.82, 0.82, 0.84)),
    }
    mats["black"].use_backface_culling = True
    arm = build_rig()
    build_character(arm, mats)
    animate(arm)
    setup_camera(sc, args.angle)

    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, "scruff_rig.blend"))
    if args.still is not None:
        sc.frame_set(args.still)
        sc.render.filepath = os.path.join(args.out, f"still_{args.still:03d}_a{int(args.angle)}.png")
        bpy.ops.render.render(write_still=True)
    if args.render:
        sc.render.filepath = os.path.join(args.out, "f_")
        bpy.ops.render.render(animation=True)


main()
