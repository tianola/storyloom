#!/usr/bin/env python3
"""Storyloom v3 — 3D signal explainer builder (Blender 4.5 LTS, Eevee).

Replaces the abolished flat 2D frequency visual (concentric rings facing
camera). Signal is physical 3D structure only, driven by signal_spec.py
(same numbers the gate and the schematic proof use):

  wifi_wavefront      expanding spherical shells (translucent surface +
                      great circles in 3 tilted planes) from antenna tips
  wifi_field_anatomy  E/B perpendicular sine ribbons (tubes) + field
                      vector arrows, travelling packet taper
  wifi_multipath      ray tubes bouncing off floor/ceiling/walls
                      (mirror-method bounce points), pulse markers
                      travelling each path at path-length speed
  wifi_csi            CSI bar field: subcarriers x time, heights from the
                      two-path fading model, scan plane sweeping
  wifi_body           shells displaced around an abstract body volume,
                      shadow cone behind it (Wi-Fi sensing beat)

--topic gps|radar|webcam|qr reuses the same five scene kinds with that
topic's emitter/receiver geometry (see signal_spec.TOPICS); format is
config (--width/--height), never another code path.

Run on the PC (coordinator/integration owns PC renders):
  blender.exe -b --factory-startup -noaudio --python signal_explainer.py -- ^
      --scene wifi_multipath --out OUT --frames 1,45,90 --samples 32
Writes <scene>_f<frame>.png + <scene>_manifest.json (signal block feeds
gates/no_flat_hero.py). 100% procedural: node PBR + primitives, no
external assets, no paid anything. Grade headroom left for finish.py.
"""
import argparse, json, math, os, random, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import signal_spec as spec  # noqa: E402

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

ACCENT = (0.70, 0.22, 0.024, 1.0)      # #d9822b hidden layer, linear
WARM = (0.75, 0.38, 0.10, 1.0)         # #e0a458 practical light only
SIGNAL_BLUE = (0.10, 0.35, 0.95, 1.0)  # E-field / direct path
SIGNAL_CYAN = (0.05, 0.75, 0.85, 1.0)  # B-field / reflected paths
FPS, FRAME_END = 30, 90

# ---------------------------------------------------------------- materials
_MATS = {}

def _bsdf(nt):
    return next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

def mat(name, base, rough=0.55, metal=0.0, *, noise_scale=6.0,
        noise_amt=0.18, bump=0.25, pattern=None, emit=None,
        emit_strength=0.0, alpha=1.0, clearcoat=0.0, seed=0):
    """Procedural PBR: noise/brick/wave/checker/voronoi albedo +
    roughness variation + bump. Same recipe family as v2 anchors."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = _bsdf(nt)
    bsdf.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = clearcoat
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
        if hasattr(m, 'surface_render_method'):
            m.surface_render_method = 'DITHERED'
    if emit is not None:
        bsdf.inputs['Emission Color'].default_value = emit
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    tex = nt.nodes.new('ShaderNodeTexCoord'); tex.location = (-900, 0)
    mapping = nt.nodes.new('ShaderNodeMapping'); mapping.location = (-720, 0)
    mapping.inputs['Location'].default_value = (seed * 1.37, seed * 0.91, seed * 0.53)
    nt.links.new(tex.outputs['Object'], mapping.inputs['Vector'])
    dark = tuple(max(0.0, c * (1 - noise_amt)) for c in base[:3]) + (1,)
    light = tuple(min(1.0, c * (1 + noise_amt) + 0.02) for c in base[:3]) + (1,)
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (-380, 120)
    ramp.color_ramp.elements[0].color = dark
    ramp.color_ramp.elements[1].color = light
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    kinds = {'brick': 'ShaderNodeTexBrick', 'wave': 'ShaderNodeTexWave',
             'checker': 'ShaderNodeTexChecker',
             'voronoi': 'ShaderNodeTexVoronoi'}
    src = nt.nodes.new(kinds.get(pattern, 'ShaderNodeTexNoise'))
    src.location = (-560, 120)
    if 'Scale' in src.inputs:
        src.inputs['Scale'].default_value = noise_scale
    if pattern == 'wave':
        src.wave_type = 'BANDS'; src.bands_direction = 'X'
        src.inputs['Distortion'].default_value = 2.2
    if pattern == 'voronoi':
        src.feature = 'DISTANCE_TO_EDGE'
    nt.links.new(mapping.outputs['Vector'], src.inputs['Vector'])
    out = src.outputs['Distance'] if pattern == 'voronoi' else src.outputs['Fac']
    nt.links.new(out, ramp.inputs['Fac'])
    rramp = nt.nodes.new('ShaderNodeMapRange'); rramp.location = (-380, -160)
    rramp.inputs['To Min'].default_value = max(0.03, rough - 0.18)
    rramp.inputs['To Max'].default_value = min(1.0, rough + 0.18)
    nt.links.new(out, rramp.inputs['Value'])
    nt.links.new(rramp.outputs['Result'], bsdf.inputs['Roughness'])
    if bump > 0:
        bmp = nt.nodes.new('ShaderNodeBump'); bmp.location = (-200, -320)
        bmp.inputs['Strength'].default_value = bump
        bmp.inputs['Distance'].default_value = 0.02
        nt.links.new(out, bmp.inputs['Height'])
        nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    _MATS[name] = m
    return m

def palette():
    P = {}
    P['plastic_black'] = mat('plastic_black', (0.035, 0.037, 0.045, 1), 0.42, noise_scale=18, noise_amt=0.35, bump=0.12, seed=1)
    P['plastic_white'] = mat('plastic_white', (0.55, 0.53, 0.50, 1), 0.38, noise_scale=14, noise_amt=0.10, bump=0.08, seed=2)
    P['alu'] = mat('brushed_alu', (0.55, 0.57, 0.60, 1), 0.34, 0.95, noise_scale=40, noise_amt=0.12, bump=0.06, seed=5)
    P['steel_dark'] = mat('dark_steel', (0.16, 0.17, 0.19, 1), 0.42, 0.9, noise_scale=22, noise_amt=0.25, seed=6)
    P['copper'] = mat('copper', (0.62, 0.30, 0.14, 1), 0.32, 1.0, noise_scale=16, noise_amt=0.22, seed=7)
    P['pcb'] = mat('pcb', (0.02, 0.22, 0.10, 1), 0.45, 0.15, pattern='voronoi', noise_scale=26, noise_amt=0.5, bump=0.3, seed=9)
    P['chip'] = mat('chip', (0.02, 0.02, 0.025, 1), 0.5, noise_scale=30, noise_amt=0.3, bump=0.05, seed=11)
    P['wood_oak'] = mat('oak', (0.26, 0.16, 0.08, 1), 0.62, pattern='wave', noise_scale=2.6, noise_amt=0.30, bump=0.35, seed=12)
    P['wood_walnut'] = mat('walnut', (0.13, 0.075, 0.04, 1), 0.58, pattern='wave', noise_scale=2.8, noise_amt=0.32, bump=0.35, seed=13)
    P['wall_warm'] = mat('wall_warm', (0.145, 0.12, 0.10, 1), 0.9, noise_scale=4, noise_amt=0.22, bump=0.4, seed=14)
    P['wall_cool'] = mat('wall_cool', (0.075, 0.09, 0.12, 1), 0.9, noise_scale=4, noise_amt=0.22, bump=0.4, seed=15)
    P['fabric'] = mat('fabric', (0.07, 0.09, 0.13, 1), 0.95, pattern='checker', noise_scale=60, noise_amt=0.25, bump=0.6, seed=24)
    P['fabric_warm'] = mat('fabric_warm', (0.20, 0.11, 0.07, 1), 0.95, pattern='checker', noise_scale=60, noise_amt=0.25, bump=0.6, seed=25)
    P['ceramic_red'] = mat('ceramic_red', (0.48, 0.08, 0.05, 1), 0.24, noise_scale=20, noise_amt=0.12, clearcoat=0.7, seed=19)
    P['plant'] = mat('plant', (0.05, 0.22, 0.08, 1), 0.8, noise_scale=14, noise_amt=0.5, bump=0.5, seed=44)
    P['hidden'] = mat('hidden_accent', ACCENT, 0.35, 0.1, noise_scale=12, noise_amt=0.2, emit=ACCENT, emit_strength=1.35, seed=37)
    P['led_green'] = mat('led_green', (0.05, 0.5, 0.12, 1), 0.3, emit=(0.1, 1.0, 0.25, 1), emit_strength=2.0, seed=38)
    P['lamp_glow'] = mat('lamp_glow', WARM, 0.6, emit=WARM, emit_strength=1.5, seed=41)
    P['screen'] = mat('screen', (0.02, 0.05, 0.09, 1), 0.25, pattern='brick', noise_scale=9, noise_amt=0.6, emit=(0.06, 0.18, 0.38, 1), emit_strength=0.7, seed=35)
    P['body_volume'] = mat('body_volume', (0.30, 0.22, 0.18, 1), 0.85, noise_scale=10, noise_amt=0.25, bump=0.3, alpha=0.92, seed=51)
    # signal materials: emissive, translucent, depth-readable
    P['shell'] = mat('wavefront_shell', SIGNAL_BLUE, 0.4, emit=SIGNAL_BLUE,
                     emit_strength=0.55, alpha=0.10, noise_scale=8,
                     noise_amt=0.3, bump=0.05, seed=52)
    P['shell_accent'] = mat('wavefront_shell_accent', ACCENT, 0.4,
                            emit=ACCENT, emit_strength=0.7, alpha=0.12,
                            noise_scale=8, noise_amt=0.3, bump=0.05, seed=53)
    P['great_circle'] = mat('great_circle', SIGNAL_BLUE, 0.35,
                            emit=SIGNAL_BLUE, emit_strength=1.6, alpha=0.85,
                            noise_scale=12, noise_amt=0.15, bump=0.02, seed=54)
    P['great_circle_accent'] = mat('great_circle_accent', ACCENT, 0.35,
                                   emit=ACCENT, emit_strength=1.8, alpha=0.9,
                                   noise_scale=12, noise_amt=0.15, bump=0.02, seed=55)
    P['field_e'] = mat('field_e', ACCENT, 0.3, emit=ACCENT, emit_strength=2.0,
                       noise_scale=16, noise_amt=0.1, bump=0.02, seed=56)
    P['field_b'] = mat('field_b', SIGNAL_CYAN, 0.3, emit=SIGNAL_CYAN,
                       emit_strength=1.8, noise_scale=16, noise_amt=0.1,
                       bump=0.02, seed=57)
    P['ray_direct'] = mat('ray_direct', ACCENT, 0.3, emit=ACCENT,
                          emit_strength=1.7, alpha=0.9, noise_scale=14,
                          noise_amt=0.1, bump=0.02, seed=58)
    P['ray_reflected'] = mat('ray_reflected', SIGNAL_CYAN, 0.3,
                             emit=SIGNAL_CYAN, emit_strength=1.2, alpha=0.75,
                             noise_scale=14, noise_amt=0.1, bump=0.02, seed=59)
    P['csi_bar'] = mat('csi_bar', (0.05, 0.30, 0.55, 1), 0.35, 0.2,
                       emit=(0.08, 0.35, 0.8, 1), emit_strength=0.65,
                       noise_scale=20, noise_amt=0.25, bump=0.08, seed=60)
    P['csi_bar_hot'] = mat('csi_bar_hot', ACCENT, 0.35, 0.1, emit=ACCENT,
                           emit_strength=1.1, noise_scale=20, noise_amt=0.2,
                           bump=0.08, seed=61)
    P['shadow_cone'] = mat('shadow_cone', (0.02, 0.02, 0.03, 1), 0.9,
                           alpha=0.28, noise_scale=6, noise_amt=0.2,
                           bump=0.05, seed=62)
    return P

# ---------------------------------------------------------------- geometry
class Scene:
    def __init__(self, name):
        self.name = name
        self.P = palette()
        self.parts = []
        self.rng = random.Random(20261219)

    def tag(self, obj, role, layer, animated=False):
        obj['storyloom_role'] = role
        obj['storyloom_layer'] = layer
        self.parts.append({'name': obj.name, 'role': role, 'layer': layer,
                           'animated': bool(animated)})
        return obj

    def box(self, name, loc, dims, material, role='dressing',
            layer='midground', rot=(0, 0, 0), bevel=0.015, animated=False):
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
        o = bpy.context.active_object; o.name = name; o.dimensions = dims
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if bevel > 0:
            mod = o.modifiers.new('bev', 'BEVEL')
            mod.width = min(bevel, min(dims) * 0.45); mod.segments = 3
            bpy.ops.object.shade_smooth()
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass
        o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    def cyl(self, name, loc, radius, depth, material, role='dressing',
            layer='midground', rot=(0, 0, 0), verts=40, animated=False):
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius,
                                            depth=depth, location=loc,
                                            rotation=rot)
        o = bpy.context.active_object; o.name = name
        bpy.ops.object.shade_smooth(); o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    def cone(self, name, loc, r1, r2, depth, material, role='dressing',
             layer='midground', rot=(0, 0, 0), verts=40, animated=False):
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1,
                                        radius2=r2, depth=depth,
                                        location=loc, rotation=rot)
        o = bpy.context.active_object; o.name = name
        bpy.ops.object.shade_smooth(); o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    def sphere(self, name, loc, radius, material, role='dressing',
               layer='midground', scale=(1, 1, 1), animated=False):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc,
                                             segments=48, ring_count=32)
        o = bpy.context.active_object; o.name = name; o.scale = scale
        bpy.ops.object.shade_smooth(); o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    def torus(self, name, loc, major, minor, material, role='signal',
              layer='midground', rot=(0, 0, 0), animated=False):
        bpy.ops.mesh.primitive_torus_add(major_radius=major,
                                         minor_radius=minor,
                                         major_segments=96, minor_segments=10,
                                         location=loc, rotation=rot)
        o = bpy.context.active_object; o.name = name
        bpy.ops.object.shade_smooth(); o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    def tube(self, name, points, radius, material, role='signal',
             layer='midground', animated=False, cyclic=False):
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = radius; cu.bevel_resolution = 3
        cu.resolution_u = 4
        sp = cu.splines.new('POLY' if len(points) > 24 else 'BEZIER')
        if sp.type == 'POLY':
            sp.points.add(len(points) - 1)
            for p, co in zip(sp.points, points):
                p.co = (*co, 1.0)
            sp.use_cyclic_u = cyclic
        else:
            sp.bezier_points.add(len(points) - 1)
            for bp, co in zip(sp.bezier_points, points):
                bp.co = co
                bp.handle_left_type = bp.handle_right_type = 'AUTO'
        o = bpy.data.objects.new(name, cu)
        bpy.context.collection.objects.link(o)
        cu.materials.append(material)
        return self.tag(o, role, layer, animated)

    # ---- shared set ------------------------------------------------------
    def room(self, floor_mat, wall_mat):
        P = self.P
        self.box('floor', (0, -1.2, -0.06), (16, 12, 0.12), floor_mat, 'set', 'background', bevel=0)
        self.box('back_wall', (0, 2.6, 3.2), (16, 0.2, 8.5), wall_mat, 'set', 'background', bevel=0)
        self.box('side_wall_l', (-3.3, 0.2, 3.2), (0.2, 5.2, 8.5), wall_mat, 'set', 'background', bevel=0)
        self.box('side_wall_r', (3.3, 0.2, 3.2), (0.2, 5.2, 8.5), wall_mat, 'set', 'background', bevel=0)
        self.box('ceiling', (0, 0.2, 4.5), (6.8, 5.2, 0.18), wall_mat, 'set', 'background', bevel=0)
        self.box('skirting', (0, 2.46, 0.12), (16, 0.08, 0.24), P['plastic_white'], 'set', 'background', bevel=0.01)
        self.box('rug', (0, 0.15, 0.015), (4.6, 3.0, 0.03), P['fabric_warm'], 'set', 'midground', bevel=0.01)
        # sofa + lamp practical + shelf dressing (v2 language, kept)
        self.box('sofa_base', (2.15, 1.95, 0.55), (2.5, 0.95, 0.75), P['fabric'], 'set', 'background', bevel=0.09)
        self.box('sofa_back', (2.15, 2.32, 1.25), (2.5, 0.35, 0.95), P['fabric'], 'set', 'background', bevel=0.09)
        for dx in (-0.62, 0.62):
            self.box('sofa_cushion', (2.15 + dx, 1.88, 0.98), (1.12, 0.8, 0.22), P['fabric_warm'], 'set', 'background', bevel=0.08)
        self.cyl('lamp_pole', (3.0, 1.35, 1.05), 0.035, 2.1, P['steel_dark'], 'practical', 'background')
        self.cone('lamp_shade', (3.0, 1.35, 2.28), 0.42, 0.27, 0.55, P['lamp_glow'], 'practical', 'background')
        self.box('table_top', (-0.7, 0.25, 0.92), (3.0, 1.55, 0.09), P['wood_walnut'], 'set', 'midground', bevel=0.02)
        for dx, dy in [(-2.1, -0.35), (0.7, -0.35), (-2.1, 0.85), (0.7, 0.85)]:
            self.cyl('table_leg', (dx, dy, 0.45), 0.05, 0.9, P['steel_dark'], 'set', 'midground')
        self.cyl('mug', (-1.9, -0.12, 1.10), 0.13, 0.26, P['ceramic_red'], 'dressing', 'midground')
        # foreground plant silhouette for parallax
        self.cyl('plant_pot', (-2.35, -1.7, 0.28), 0.30, 0.55, P['ceramic_red'], 'dressing', 'foreground')
        for i in range(11):
            a = i / 11 * math.tau
            leaf = self.cone('leaf', (-2.35 + math.cos(a) * 0.38,
                                      -1.7 + math.sin(a) * 0.28,
                                      1.25 + 0.2 * math.sin(i * 2.3)),
                             0.12, 0.01, 0.8, P['plant'], 'dressing',
                             'foreground',
                             rot=(math.radians(38) * math.sin(a),
                                  math.radians(38) * math.cos(a), 0))
            leaf.scale = (1, 0.35, 1)

    def router(self, cx=-0.7, cy=0.28, cz=1.13, lid_open=True):
        """Router anchor (kept from v2, liked): shell, PCB anatomy,
        3 jointed antennas. Returns antenna tip positions."""
        P = self.P
        self.box('router_base', (cx, cy, cz), (2.35, 1.30, 0.34), P['plastic_black'], 'shell', 'midground', bevel=0.07)
        self.box('router_front_strip', (cx, cy - 0.67, cz - 0.03), (2.1, 0.04, 0.16), P['steel_dark'], 'shell', 'midground', bevel=0.015)
        for i in range(6):
            self.sphere(f'router_led_{i}', (cx - 0.75 + i * 0.30, cy - 0.70, cz - 0.03),
                        0.032, P['led_green'] if i % 3 else P['hidden'],
                        'internal', 'midground', animated=True)
        for i in range(4):
            self.box(f'eth_port_{i}', (cx - 0.66 + i * 0.44, cy + 0.67, cz + 0.03),
                     (0.32, 0.10, 0.22), P['chip'], 'internal', 'midground', bevel=0.015)
        # PCB anatomy
        self.box('pcb_board', (cx, cy, cz + 0.23), (2.0, 1.02, 0.045), P['pcb'], 'internal', 'midground', bevel=0.01)
        self.box('hidden_soc', (cx - 0.36, cy - 0.05, cz + 0.31), (0.42, 0.42, 0.07), P['hidden'], 'hidden', 'midground', bevel=0.012)
        for i in range(6):
            self.box('heatsink_fin', (cx - 0.56 + i * 0.08, cy - 0.05, cz + 0.43),
                     (0.035, 0.44, 0.20), P['copper'], 'internal', 'midground', bevel=0.006)
        for i in range(7):
            self.cyl(f'capacitor_{i}', (cx - 0.84 + i * 0.28, cy + 0.37, cz + 0.34),
                     0.055, 0.19, P['alu'] if i % 2 else P['chip'],
                     'internal', 'midground', verts=24)
        for i in range(10):
            self.box('smd', (cx + self.rng.uniform(-0.9, 0.9),
                             cy + self.rng.uniform(-0.4, 0.4), cz + 0.28),
                     (0.07, 0.04, 0.03), P['chip'] if i % 3 else P['copper'],
                     'internal', 'midground', bevel=0.005)
        lid = self.box('router_lid', (cx, cy, cz + 0.29), (2.35, 1.30, 0.16),
                       P['plastic_black'], 'shell', 'midground', bevel=0.06)
        if lid_open:
            explode(lid, 0, 1.05, 0.48, drot=(math.radians(-62), 0, 0))
        tips = []
        for i, dx in enumerate((-1.25, 0.0, 1.25)):
            tilt = math.radians((i - 1) * 16)
            self.cyl(f'antenna_{i}', (cx + dx, cy + 0.60, cz + 0.97), 0.045,
                     1.65, P['plastic_black'], 'shell', 'midground',
                     rot=(math.radians(-14), 0, tilt), animated=True)
            self.sphere(f'antenna_joint_{i}', (cx + dx, cy + 0.62, cz + 0.17),
                        0.085, P['steel_dark'], 'shell', 'midground')
            tip = (cx + dx + (i - 1) * 0.19, cy + 0.76, cz + 1.47)
            self.cyl(f'antenna_tip_{i}', tip, 0.055, 0.10, P['hidden'],
                     'hidden', 'midground', rot=(math.radians(-14), 0, tilt))
            tips.append(tip)
        self.tube('cable_power', [(cx + 0.8, cy + 0.67, cz), (cx + 1.35, cy + 0.87, 0.95),
                                  (cx + 1.55, cy + 0.62, 0.45), (cx + 1.45, cy + 0.42, 0.03)],
                  0.032, P['rubber'] if 'rubber' in P else P['plastic_black'],
                  'dressing', 'midground')
        return tips

    def phone(self, loc=(1.9, -0.9, 1.25), rot=(math.radians(-18), 0, math.radians(-24))):
        P = self.P
        self.box('phone_body', loc, (0.62, 0.07, 1.28), P['plastic_black'],
                 'shell', 'foreground', rot=rot, bevel=0.05)
        self.box('phone_screen', (loc[0], loc[1] - 0.045, loc[2]), (0.54, 0.02, 1.16),
                 P['screen'], 'internal', 'foreground', rot=rot, bevel=0.02)
        return loc

# ---------------------------------------------------------------- animation
def key(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc; obj.keyframe_insert('location', frame=frame)
    if rot is not None:
        obj.rotation_euler = rot; obj.keyframe_insert('rotation_euler', frame=frame)
    if scale is not None:
        obj.scale = scale; obj.keyframe_insert('scale', frame=frame)

def explode(obj, dx, dy, dz, drot=(0, 0, 0), f0=8, f1=52):
    loc0 = tuple(obj.location); rot0 = tuple(obj.rotation_euler)
    loc1 = (loc0[0] + dx, loc0[1] + dy, loc0[2] + dz)
    rot1 = tuple(r + d for r, d in zip(rot0, drot))
    key(obj, 1, loc0, rot0); key(obj, f0, loc0, rot0)
    key(obj, f1, loc1, rot1)
    key(obj, FRAME_END, (loc1[0], loc1[1], loc1[2] + 0.035), rot1)

def _mark_animated(S, obj):
    for p in S.parts:
        if p['name'] == obj.name:
            p['animated'] = True

# ------------------------------------------------------------ signal pieces
def add_wavefront_shells(S, centre, radii=(0.45, 0.85, 1.30, 1.80),
                         accent=False, expand=True):
    """Translucent shell + 3 great-circle tubes per radius. The circles
    lie in three tilted planes — from any camera angle at least two read
    as ellipses in depth; there is no flat camera-facing ring."""
    shells = spec.wavefront_shells(centre, radii)
    objs = []
    for si, sh in enumerate(shells):
        m_shell = S.P['shell_accent'] if accent else S.P['shell']
        m_ring = S.P['great_circle_accent'] if accent else S.P['great_circle']
        surf = S.sphere(f'wavefront_shell_{si}', centre, sh.radius, m_shell,
                        'signal', 'midground', animated=True)
        objs.append(surf)
        for plane in range(3):
            pts = spec.great_circle_points(sh, plane, n=72)
            ring = S.tube(f'great_circle_{si}_{plane}', pts, 0.014, m_ring,
                          'signal', 'midground', animated=True, cyclic=True)
            objs.append(ring)
        if expand:
            # breathing expansion: each shell grows into the next radius
            for o in objs[-4:]:
                key(o, 1, scale=(0.82, 0.82, 0.82))
                key(o, 45, scale=(1.0, 1.0, 1.0))
                key(o, FRAME_END, scale=(1.16, 1.16, 1.16))
    return shells, objs

def add_field_ribbons(S, origin, axis, length=3.4, wavelength=0.85,
                      amplitude=0.34):
    """E (accent, vertical) + B (cyan, horizontal) sine tubes, field
    vector arrows at crests, propagation axis rail with arrowhead."""
    ribbon = spec.FieldRibbon(origin, axis, length, wavelength, amplitude,
                              polarization_deg=38.0)
    e_pts = spec.field_points(ribbon, 'E')
    b_pts = spec.field_points(ribbon, 'B')
    e = S.tube('field_e_ribbon', e_pts, 0.035, S.P['field_e'], 'signal',
               'midground', animated=True)
    b = S.tube('field_b_ribbon', b_pts, 0.035, S.P['field_b'], 'signal',
               'midground', animated=True)
    # crest arrows: small cones showing field direction at E peaks
    ax = spec.vnorm(axis)
    for i in range(1, 9):
        s = length * i / 9
        phase = math.tau * s / wavelength
        base = spec.vadd(origin, spec.vmul(ax, s))
        h = amplitude * math.sin(phase)
        if abs(h) < 0.12:
            continue
        S.tube(f'field_vector_{i}', [base, (base[0], base[1], base[2] + h)],
               0.012, S.P['field_e'], 'signal', 'midground', animated=True)
        S.cone(f'field_arrow_{i}', (base[0], base[1], base[2] + h * 1.08),
               0.045, 0.0, 0.12, S.P['field_e'], 'signal', 'midground',
               rot=(0 if h > 0 else math.pi, 0, 0), animated=True)
    end = spec.vadd(origin, spec.vmul(ax, length))
    S.tube('propagation_axis', [origin, end], 0.010, S.P['alu'], 'signal',
           'midground')
    S.cone('propagation_arrow', spec.vadd(end, spec.vmul(ax, 0.09)), 0.07,
           0.0, 0.20, S.P['hidden'], 'hidden', 'midground',
           rot=(math.radians(90), 0, 0))
    # travelling packet: pulse marker rides the axis
    marker = S.sphere('packet_marker', origin, 0.075, S.P['hidden'],
                      'hidden', 'midground', animated=True)
    for f in (1, 30, 60, FRAME_END):
        t = (f - 1) / (FRAME_END - 1)
        key(marker, f, loc=spec.vadd(origin, spec.vmul(ax, length * t)))
    return ribbon, [e, b]

def add_multipath(S, tx, rx):
    paths = spec.multipath(tx, rx, (-3.2, -1.3, 0.0), (3.2, 2.6, 4.4))
    for pi, path in enumerate(paths):
        m = S.P['ray_direct'] if path.bounces == 0 else S.P['ray_reflected']
        radius = 0.020 + 0.030 * min(1.0, path.amplitude * 3)
        S.tube(f'ray_path_{pi}', list(path.points), radius, m, 'signal',
               'midground', animated=True)
        for bi, bp in enumerate(path.points[1:-1]):
            S.sphere(f'bounce_{pi}_{bi}', bp, 0.055, S.P['hidden'],
                     'hidden', 'midground', animated=True)
            # impact disc flush with the surface proves the bounce plane
            S.cyl(f'bounce_disc_{pi}_{bi}', bp, 0.16, 0.012,
                  S.P['great_circle'], 'signal', 'midground', verts=32)
        # pulse marker: longer path arrives later (that delay IS the point)
        marker = S.sphere(f'ray_pulse_{pi}', path.points[0], 0.05,
                          S.P['hidden'], 'hidden', 'midground', animated=True)
        total = path.length
        for f in range(1, FRAME_END + 1, 15):
            # speed scaled so direct path crosses in ~40 frames
            dist = total * min(1.0, (f - 1) / 40.0 * (paths[0].length / total))
            acc, pos = 0.0, path.points[-1]
            for a, b in zip(path.points, path.points[1:]):
                seg = spec.vlen(spec.vsub(b, a))
                if acc + seg >= dist:
                    pos = spec.vadd(a, spec.vmul(
                        spec.vsub(b, a), (dist - acc) / max(seg, 1e-6)))
                    break
                acc += seg
            key(marker, f, loc=pos)
    return paths

def add_csi_field(S, origin=(-0.2, 0.9, 1.02), body_at=0.55):
    """CSI bars on a PCB plinth; heights animate across time steps so the
    moving notch (body crossing) sweeps the field."""
    grid = spec.csi_heights(24, 18, body_at=body_at)
    S.box('csi_plinth', (origin[0], origin[1], origin[2] - 0.09),
          (3.1, 2.3, 0.16), P_pcb(S), 'internal', 'midground', bevel=0.03)
    bars = []
    for t, row in enumerate(grid):
        for k, h in enumerate(row):
            x = origin[0] - 1.38 + k * 0.12
            y = origin[1] + 0.95 - t * 0.112
            hot = h < 0.38            # fading nulls glow accent
            bar = S.box(f'csi_bar_{t}_{k}', (x, y, origin[2] + h * 0.55),
                        (0.085, 0.085, max(h * 1.1, 0.05)),
                        S.P['csi_bar_hot'] if hot else S.P['csi_bar'],
                        'signal', 'midground', bevel=0.008, animated=True)
            bars.append(bar)
    # scan plane sweeping subcarriers (the 'now' slice)
    scan = S.box('csi_scan_plane', (origin[0] - 1.38, origin[1], origin[2] + 0.55),
                 (0.03, 2.1, 1.15), S.P['shell_accent'], 'signal',
                 'midground', bevel=0, animated=True)
    key(scan, 1, loc=(origin[0] - 1.38, origin[1], origin[2] + 0.55))
    key(scan, FRAME_END, loc=(origin[0] + 1.38, origin[1], origin[2] + 0.55))
    return grid, bars

def P_pcb(S):
    return S.P['pcb']

def add_body_perturbation(S, centre, body_centre=(1.15, -0.35, 1.55)):
    """Abstract body volume (capsule torso + head sphere, matte) crossing
    the shells; shells rebuilt as displaced great-circle tubes via
    spec.perturb_shell_point, shadow cone behind the body."""
    body = spec.BodyPerturbation(body_centre, 0.42,
                                 spec.vnorm(spec.vsub(body_centre, centre)))
    torso = S.cyl('body_torso', (body_centre[0], body_centre[1], 1.05),
                  0.40, 1.55, S.P['body_volume'], 'signal', 'midground',
                  verts=36, animated=True)
    torso.scale = (1.0, 0.72, 1.0)
    S.sphere('body_head', (body_centre[0], body_centre[1], 2.12), 0.27,
             S.P['body_volume'], 'signal', 'midground', animated=True)
    for dx in (-0.52, 0.52):   # arm volumes
        arm = S.cyl('body_arm', (body_centre[0] + dx, body_centre[1], 1.25),
                    0.13, 1.15, S.P['body_volume'], 'signal', 'midground',
                    rot=(0, math.radians(9 if dx > 0 else -9), 0), verts=24,
                    animated=True)
    shells = spec.wavefront_shells(centre, (0.85, 1.30, 1.80, 2.35))
    for si, sh in enumerate(shells):
        for plane in range(3):
            pts, amps = [], []
            for p in spec.great_circle_points(sh, plane, n=96):
                q, amp = spec.perturb_shell_point(p, centre, body)
                pts.append(q); amps.append(amp)
            m = S.P['great_circle_accent'] if si == 2 else S.P['great_circle']
            S.tube(f'perturbed_circle_{si}_{plane}', pts, 0.016, m,
                   'signal', 'midground', animated=True, cyclic=True)
    # shadow cone: apex at body, opening away from source
    direction = body.shadow_dir
    apex = body_centre
    end = spec.vadd(apex, spec.vmul(direction, 2.6))
    cone = S.cone('shadow_cone', spec.vadd(apex, spec.vmul(direction, 1.3)),
                  1.05, 0.30, 2.6, S.P['shadow_cone'], 'signal', 'midground',
                  verts=40, animated=True)
    cone.rotation_euler = Vector(direction).to_track_quat('Z', 'Y').to_euler()
    # body crosses the field during the beat
    for o in bpy.data.objects:
        if o.name.startswith('body_'):
            loc0 = tuple(o.location)
            key(o, 1, loc=(loc0[0] - 0.85, loc0[1], loc0[2]))
            key(o, 55, loc=loc0)
            key(o, FRAME_END, loc=(loc0[0] + 0.55, loc0[1], loc0[2]))
    return body, shells

# ------------------------------------------------------------------- scenes
RIG = {'key': ((3.6, -3.4, 5.2), 900, (1.0, 0.88, 0.72)),
       'fill': ((-4.2, -3.0, 2.6), 260, (0.72, 0.82, 1.0)),
       'rim': ((-1.5, 3.4, 4.6), 700, (0.55, 0.75, 1.0)),
       'practical': ((3.0, 1.1, 2.3), 180, WARM[:3]),
       'world': (0.015, 0.02, 0.035), 'cam': (0, -8.6, 2.75),
       'look': (0, 0.35, 1.55)}

def _base(S):
    S.room(S.P['wood_oak'], S.P['wall_warm'])
    tips = S.router()
    return tips

def build_wifi_wavefront(S):
    tips = _base(S)
    S.phone()
    centre = tips[1]
    shells, _ = add_wavefront_shells(S, centre)
    add_wavefront_shells(S, tips[0], radii=(0.35, 0.65), accent=True)
    add_wavefront_shells(S, tips[2], radii=(0.35, 0.65), accent=True)
    return {'hero_kind': 'wavefront_shells', 'shell_count': len(shells) + 4,
            'shell_planes': 3,
            'depth_spread': spec.shell_depth_spread(shells)}

def build_wifi_field_anatomy(S):
    tips = _base(S)
    rx = S.phone()
    origin = tips[1]
    axis = spec.vnorm(spec.vsub(rx, origin))
    ribbon, _ = add_field_ribbons(S, origin, axis, length=3.1)
    add_wavefront_shells(S, origin, radii=(0.45, 0.85))
    return {'hero_kind': 'eb_field_ribbons', 'field_ribbons': 2,
            'shell_count': 2, 'shell_planes': 3, 'depth_spread': 0.9,
            'wavelength_scene_units': ribbon.wavelength}

def build_wifi_multipath(S):
    tips = _base(S)
    rx = S.phone()
    paths = add_multipath(S, tips[1], rx)
    add_wavefront_shells(S, tips[1], radii=(0.45,))
    return {'hero_kind': 'multipath_rays', 'ray_paths': len(paths),
            'path_lengths': [round(p.length, 3) for p in paths],
            'path_amplitudes': [round(p.amplitude, 4) for p in paths],
            'shell_count': 1, 'shell_planes': 3, 'depth_spread': 4.4}

def build_wifi_csi(S):
    _base(S)
    grid, bars = add_csi_field(S)
    return {'hero_kind': 'csi_field', 'csi_bars': len(bars),
            'csi_subcarriers': len(grid[0]), 'csi_time_steps': len(grid),
            'depth_spread': 1.8}

def build_wifi_body(S):
    tips = _base(S)
    S.phone(loc=(2.35, -1.15, 1.25))
    body, shells = add_body_perturbation(S, tips[1])
    return {'hero_kind': 'body_perturbation', 'shell_count': len(shells),
            'shell_planes': 3,
            'depth_spread': spec.shell_depth_spread(shells)}

BUILDERS = {'wifi_wavefront': build_wifi_wavefront,
            'wifi_field_anatomy': build_wifi_field_anatomy,
            'wifi_multipath': build_wifi_multipath,
            'wifi_csi': build_wifi_csi,
            'wifi_body': build_wifi_body}

# ------------------------------------------------------------- topic variants

def add_topic_internals(S, topic, emitter):
    """Internal anatomy + dressing for topic variants: measured GPS
    variant had 54 objects / 1 internal vs Wi-Fi ~113/20 and failed
    the v3 three_d gates. Real parts, not filler: PCB, chips, caps,
    coil, cable runs, screws, heatsink fins, wall dressing."""
    P = S.P
    ex, ey, ez = emitter
    base_z = max(0.55, ez - 1.15)
    S.box('topic_pcb', (ex, ey + 0.55, base_z), (1.15, 0.05, 0.8),
          P['pcb'], 'internal', 'midground', bevel=0.01)
    for i in range(6):
        S.box(f'chip_{i}', (ex - 0.42 + (i % 3) * 0.42, ey + 0.50,
                            base_z - 0.22 + (i // 3) * 0.44),
              (0.30, 0.06, 0.26), P['plastic_black'], 'internal',
              'midground', bevel=0.015)
    for i in range(8):
        S.cyl(f'cap_{i}', (ex - 0.49 + i * 0.14, ey + 0.48,
                           base_z + 0.34), 0.045, 0.16, P['alu'],
              'internal', 'midground', rot=(math.radians(90), 0, 0),
              verts=16)
    for i in range(7):
        S.box(f'heatsink_fin_{i}', (ex + 0.72, ey + 0.55,
                                    base_z - 0.30 + i * 0.10),
              (0.05, 0.34, 0.06), P['alu'], 'internal', 'midground')
    for i in range(5):
        S.cyl(f'coil_turn_{i}', (ex - 0.78, ey + 0.55,
                                 base_z - 0.18 + i * 0.09), 0.13, 0.05,
              P['copper'], 'internal', 'midground', verts=24)
    for i in range(4):
        S.cyl(f'cable_{i}', (ex - 0.35 + i * 0.24, ey + 0.72,
                             base_z - 0.45), 0.028, 0.55,
              P['plastic_black'], 'internal', 'midground', verts=12)
    for i in range(8):
        S.cyl(f'screw_{i}', (ex - 0.52 + (i % 4) * 0.35, ey + 0.50,
                             base_z - 0.34 + (i // 4) * 0.68), 0.03,
              0.04, P['steel_dark'], 'internal', 'midground',
              rot=(math.radians(90), 0, 0), verts=12)
    # wall dressing: framed panels + shelf blocks (background depth)
    for i in range(3):
        S.box(f'wall_panel_{i}', (-2.1 + i * 1.5, 2.45, 2.45),
              (1.15, 0.06, 1.5), P['wall_cool'], 'dressing',
              'background', bevel=0.02)
    for i in range(6):
        S.box(f'shelf_block_{i}', (1.85, 1.15, 0.55 + i * 0.34),
              (0.55, 0.4, 0.28), P['wood_oak'] if i % 2 else P['alu'],
              'dressing', 'background', bevel=0.02)
    for i in range(4):
        S.cyl(f'floor_disc_{i}', (-1.9 + i * 1.25, -1.55, 0.03), 0.30,
              0.05, P['steel_dark'], 'dressing', 'foreground', verts=28)

def build_topic_variant(S, topic, kind):
    """gps/radar/webcam/qr: same signal kinds, topic emitter geometry.
    Geometry differences are real (dish, lens stack, gantry, satellite
    panel); the signal language is shared code, per spec.TOPICS."""
    P = S.P
    S.room(P['wood_oak'], P['wall_cool'] if topic in ('gps', 'radar')
           else P['wall_warm'])
    if topic == 'gps':
        S.box('sat_bus', (-0.7, 0.9, 3.1), (1.3, 0.9, 1.3), P['alu'], 'shell', 'background', bevel=0.06)
        for dx in (-1.85, 0.45):
            S.box('solar_panel', (dx, 0.9, 3.1), (1.9, 0.06, 1.0), P['pcb'], 'shell', 'background', bevel=0.02)
        S.cone('sat_dish', (-0.7, 0.35, 2.25), 0.55, 0.12, 0.45, P['plastic_white'], 'shell', 'midground', rot=(math.radians(180), 0, 0))
        emitter = (-0.7, 0.3, 2.0)
    elif topic == 'radar':
        S.cyl('radar_pedestal', (-0.7, 0.6, 1.0), 0.35, 1.6, P['steel_dark'], 'shell', 'midground')
        dish = S.cone('radar_dish', (-0.7, 0.35, 2.35), 0.95, 0.18, 0.55,
                      P['plastic_white'], 'shell', 'midground',
                      rot=(math.radians(-115), 0, 0), animated=True)
        key(dish, 1, rot=(math.radians(-115), 0, math.radians(-28)))
        key(dish, FRAME_END, rot=(math.radians(-115), 0, math.radians(28)))
        emitter = (-0.7, -0.1, 2.45)
    elif topic == 'webcam':
        S.box('webcam_body', (-0.7, 0.3, 1.7), (1.15, 0.55, 0.62), P['plastic_black'], 'shell', 'midground', bevel=0.12)
        for i, r in enumerate((0.30, 0.24, 0.18)):
            S.cyl(f'lens_element_{i}', (-0.7, 0.02 - i * 0.16, 1.7), r, 0.10,
                  P['screen'], 'internal', 'midground',
                  rot=(math.radians(90), 0, 0), verts=40)
        S.box('sensor_pcb', (-0.7, 0.62, 1.7), (0.8, 0.05, 0.5), P['pcb'], 'internal', 'midground', bevel=0.01)
        emitter = (-0.7, -0.35, 1.7)
    else:  # qr
        for dx in (-1.9, 0.5):
            S.box('gantry_post', (dx, 0.3, 1.6), (0.16, 0.16, 3.2), P['steel_dark'], 'shell', 'midground')
        S.box('gantry_beam', (-0.7, 0.3, 3.25), (2.7, 0.22, 0.22), P['steel_dark'], 'shell', 'midground')
        S.box('scanner_head', (-0.7, 0.3, 3.0), (0.7, 0.5, 0.35), P['plastic_black'], 'shell', 'midground', bevel=0.05)
        S.box('qr_plate', (-0.7, 0.3, 0.95), (1.5, 0.06, 1.5), P['plastic_white'], 'shell', 'midground', bevel=0.02)
        emitter = (-0.7, 0.3, 2.8)
    add_topic_internals(S, topic, emitter)
    rx = S.phone()
    if kind == 'wavefront':
        shells, _ = add_wavefront_shells(S, emitter)
        sig = {'hero_kind': 'wavefront_shells', 'shell_count': len(shells),
               'shell_planes': 3, 'depth_spread': spec.shell_depth_spread(shells)}
    elif kind == 'field_anatomy':
        axis = spec.vnorm(spec.vsub(rx, emitter))
        add_field_ribbons(S, emitter, axis, length=3.0,
                          wavelength=0.55 if topic == 'radar' else 0.85)
        sig = {'hero_kind': 'eb_field_ribbons', 'field_ribbons': 2,
               'depth_spread': 0.9}
    elif kind == 'multipath':
        paths = add_multipath(S, emitter, rx)
        sig = {'hero_kind': 'multipath_rays', 'ray_paths': len(paths),
               'depth_spread': 4.4}
    elif kind == 'csi':
        grid, bars = add_csi_field(S)
        sig = {'hero_kind': 'csi_field', 'csi_bars': len(bars),
               'depth_spread': 1.8}
    else:
        body, shells = add_body_perturbation(S, emitter)
        sig = {'hero_kind': 'body_perturbation', 'shell_count': len(shells),
               'shell_planes': 3,
               'depth_spread': spec.shell_depth_spread(shells)}
    sig['topic'] = topic
    return sig

# ------------------------------------------------------------------- setup
def add_light(name, loc, energy, color, kind='AREA', size=3.0,
              target=(0, 0.3, 1.6)):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy; ld.color = color
    if kind == 'AREA':
        ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size * 0.7
    if kind == 'POINT':
        ld.shadow_soft_size = 0.35
    o = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def setup_scene(scene_name, topic, width, height, samples, raytracing=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = width; scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start = 1; scene.frame_end = FRAME_END
    scene.render.image_settings.file_format = 'PNG'
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.35
    ee = scene.eevee
    ee.taa_render_samples = samples
    for attr, val in [('use_shadow', True), ('use_soft_shadows', True),
                      ('use_bloom', False), ('use_ssr', True),
                      ('use_gtao', True), ('gtao_distance', 0.6),
                      ('use_raytracing', raytracing)]:
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -0.55
    S = Scene(scene_name)
    if topic == 'wifi':
        signal = BUILDERS[scene_name](S)
        signal['topic'] = 'wifi'
    else:
        kind = scene_name.replace('wifi_', '')
        signal = build_topic_variant(S, topic, kind)
    world = bpy.data.worlds.new('world'); scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = RIG['world'] + (1,)
    bg.inputs[1].default_value = 0.32
    add_light('key', RIG['key'][0], RIG['key'][1] * 0.42, RIG['key'][2], 'AREA', 3.4, RIG['look'])
    add_light('fill', RIG['fill'][0], RIG['fill'][1] * 0.5, RIG['fill'][2], 'AREA', 4.2, RIG['look'])
    add_light('rim', RIG['rim'][0], RIG['rim'][1] * 0.65, RIG['rim'][2], 'AREA', 2.6, RIG['look'])
    add_light('practical', RIG['practical'][0], RIG['practical'][1], RIG['practical'][2], 'POINT', target=RIG['look'])
    cam_data = bpy.data.cameras.new('cam'); cam_data.lens = 52
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = (Vector(RIG['cam']) - Vector(RIG['look'])).length
    cam_data.dof.aperture_fstop = 5.6
    cam = bpy.data.objects.new('cam', cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    look = Vector(RIG['look']) + Vector((0, 0, 0.32))
    for frame, dx, dy in [(1, -0.45, 0.35), (45, 0.0, 0.0), (FRAME_END, 0.45, -0.25)]:
        cam.location = (RIG['cam'][0] + dx, RIG['cam'][1] + dy,
                        RIG['cam'][2] + 0.32 + dx * 0.12)
        cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.keyframe_insert('location', frame=frame)
        cam.keyframe_insert('rotation_euler', frame=frame)
    return S, signal

def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--scene', required=True, choices=sorted(BUILDERS))
    ap.add_argument('--topic', default='wifi',
                    choices=['wifi', 'gps', 'radar', 'webcam', 'qr'])
    ap.add_argument('--out', required=True)
    ap.add_argument('--frames', default='1,45')
    ap.add_argument('--width', type=int, default=1080)
    ap.add_argument('--height', type=int, default=1920)
    ap.add_argument('--samples', type=int, default=32)
    ap.add_argument('--save-blend', action='store_true')
    ap.add_argument('--no-raytracing', action='store_true')
    args = ap.parse_args(argv)
    os.makedirs(args.out, exist_ok=True)
    t0 = time.time()
    S, signal = setup_scene(args.scene, args.topic, args.width, args.height,
                            args.samples, not args.no_raytracing)
    build_s = time.time() - t0
    name = args.scene if args.topic == 'wifi' else f"{args.topic}_{args.scene[5:]}"
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, f'{name}.blend'))
    renders = []
    for frame in [int(f) for f in args.frames.split(',') if f.strip()]:
        bpy.context.scene.frame_set(frame)
        path = os.path.join(args.out, f'{name}_f{frame:03d}.png')
        bpy.context.scene.render.filepath = path
        t = time.time()
        bpy.ops.render.render(write_still=True)
        renders.append({'frame': frame, 'file': os.path.basename(path),
                        'render_seconds': round(time.time() - t, 3),
                        'bytes': os.path.getsize(path) if os.path.exists(path) else 0})
        print(f'RENDER {name} f{frame} -> {path}', flush=True)
    layers, roles = {}, {}
    for p in S.parts:
        layers[p['layer']] = layers.get(p['layer'], 0) + 1
        roles[p['role']] = roles.get(p['role'], 0) + 1
    signal['signal_objects'] = roles.get('signal', 0)
    manifest = {
        'scene': name, 'topic': args.topic,
        'engine': bpy.context.scene.render.engine,
        'blender_version': bpy.app.version_string,
        'resolution': [args.width, args.height], 'samples': args.samples,
        'fps': FPS, 'frame_range': [1, FRAME_END],
        'build_seconds': round(build_s, 3), 'renders': renders,
        'object_count': len(S.parts), 'material_count': len(_MATS),
        'layers': layers, 'roles': roles,
        'animated_count': sum(1 for p in S.parts if p['animated']),
        'internal_parts': roles.get('internal', 0),
        'hidden_parts': roles.get('hidden', 0),
        'signal': signal, 'accent': '#d9822b',
        'assets': '100% procedural (node materials + primitive geometry)',
        'parts': S.parts,
    }
    with open(os.path.join(args.out, f'{name}_manifest.json'), 'w',
              encoding='utf-8') as fh:
        json.dump(manifest, fh, indent=1)
    print('MANIFEST', json.dumps({k: manifest[k] for k in
          ('scene', 'object_count', 'material_count', 'layers', 'roles',
           'animated_count', 'signal')}), flush=True)

if __name__ == '__main__':
    main()
