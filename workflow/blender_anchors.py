#!/usr/bin/env python3
"""Storyloom Blender anchor scene templates (procedural only, no external assets).

Run inside Blender 4.5.15 LTS:
  blender.exe -b --factory-startup -noaudio --python build_anchors.py -- \
      --anchor router --out DIR [--frames 1,45] [--width 1080 --height 1920]
      [--samples 64] [--save-blend]

Each scene: PBR procedural node materials, 4-point lighting rig
(key/fill/rim/practical), camera parallax dolly, anchor anatomy that opens
(shell -> internal parts -> hidden #d9822b layer), set dressing in
foreground/midground/background, micro-animation on frames 1..90.
Grade: AgX, exposure headroom left for the shared finish.py pass
(vignette/grain/grade are NOT baked here, by design).
Writes <anchor>_f<frame>.png + <anchor>_manifest.json with measured
render seconds per frame.
"""
import argparse, json, math, os, random, sys, time
import bpy
from mathutils import Vector

ACCENT = (0.70, 0.22, 0.024, 1.0)  # #d9822b in linear   # canonical #d9822b hidden layer
WARM = (0.75, 0.38, 0.10, 1.0)  # #e0a458 in linear     # #e0a458 practical light only
FPS = 30
FRAME_END = 90

# ---------------------------------------------------------------- materials
_MATS = {}

def _principled(nt):
    return next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

def mat(name, base, rough=0.55, metal=0.0, *, noise_scale=6.0, noise_amt=0.18,
        bump=0.25, pattern=None, emit=None, emit_strength=0.0, alpha=1.0,
        clearcoat=0.0, transmission=0.0, seed=0):
    """Procedural PBR material: noise/brick/wave/checker driven albedo,
    roughness variation and bump. Deterministic per (name, seed)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = _principled(nt)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = clearcoat
    if transmission and 'Transmission Weight' in bsdf.inputs:
        bsdf.inputs['Transmission Weight'].default_value = transmission
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'DITHERED' if hasattr(m, 'surface_render_method') else m.surface_render_method
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    if emit is not None:
        bsdf.inputs['Emission Color'].default_value = emit
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    # procedural variation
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
    if pattern == 'brick':
        src = nt.nodes.new('ShaderNodeTexBrick'); src.location = (-560, 120)
        src.inputs['Scale'].default_value = noise_scale
        src.inputs['Mortar Size'].default_value = 0.012
        src.inputs['Brick Width'].default_value = 0.42
        src.inputs['Row Height'].default_value = 0.16
        nt.links.new(mapping.outputs['Vector'], src.inputs['Vector'])
        nt.links.new(src.outputs['Fac'], ramp.inputs['Fac'])
        height_out = src.outputs['Fac']
    elif pattern == 'wave':
        src = nt.nodes.new('ShaderNodeTexWave'); src.location = (-560, 120)
        src.wave_type = 'BANDS'; src.bands_direction = 'X'
        src.inputs['Scale'].default_value = noise_scale
        src.inputs['Distortion'].default_value = 2.2
        src.inputs['Detail'].default_value = 4.0
        nt.links.new(mapping.outputs['Vector'], src.inputs['Vector'])
        nt.links.new(src.outputs['Fac'], ramp.inputs['Fac'])
        height_out = src.outputs['Fac']
    elif pattern == 'checker':
        src = nt.nodes.new('ShaderNodeTexChecker'); src.location = (-560, 120)
        src.inputs['Scale'].default_value = noise_scale
        nt.links.new(mapping.outputs['Vector'], src.inputs['Vector'])
        nt.links.new(src.outputs['Fac'], ramp.inputs['Fac'])
        height_out = src.outputs['Fac']
    elif pattern == 'voronoi':
        src = nt.nodes.new('ShaderNodeTexVoronoi'); src.location = (-560, 120)
        src.feature = 'DISTANCE_TO_EDGE'
        src.inputs['Scale'].default_value = noise_scale
        nt.links.new(mapping.outputs['Vector'], src.inputs['Vector'])
        nt.links.new(src.outputs['Distance'], ramp.inputs['Fac'])
        height_out = src.outputs['Distance']
    else:
        src = nt.nodes.new('ShaderNodeTexNoise'); src.location = (-560, 120)
        src.inputs['Scale'].default_value = noise_scale
        src.inputs['Detail'].default_value = 5.0
        src.inputs['Roughness'].default_value = 0.75
        nt.links.new(mapping.outputs['Vector'], src.inputs['Vector'])
        nt.links.new(src.outputs['Fac'], ramp.inputs['Fac'])
        height_out = src.outputs['Fac']
    # roughness variation from same field (never flat roughness)
    rramp = nt.nodes.new('ShaderNodeMapRange'); rramp.location = (-380, -160)
    rramp.inputs['From Min'].default_value = 0.0
    rramp.inputs['From Max'].default_value = 1.0
    rramp.inputs['To Min'].default_value = max(0.03, rough - 0.18)
    rramp.inputs['To Max'].default_value = min(1.0, rough + 0.18)
    nt.links.new(height_out, rramp.inputs['Value'])
    nt.links.new(rramp.outputs['Result'], bsdf.inputs['Roughness'])
    if bump > 0:
        bmp = nt.nodes.new('ShaderNodeBump'); bmp.location = (-200, -320)
        bmp.inputs['Strength'].default_value = bump
        bmp.inputs['Distance'].default_value = 0.02
        nt.links.new(height_out, bmp.inputs['Height'])
        nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    _MATS[name] = m
    return m

def palette():
    P = {}
    P['plastic_black'] = mat('plastic_black', (0.035, 0.037, 0.045, 1), 0.42, noise_scale=18, noise_amt=0.35, bump=0.12, seed=1)
    P['plastic_white'] = mat('plastic_white', (0.55, 0.53, 0.50, 1), 0.38, noise_scale=14, noise_amt=0.10, bump=0.08, seed=2)
    P['enamel_cream'] = mat('enamel_cream', (0.50, 0.44, 0.36, 1), 0.30, noise_scale=9, noise_amt=0.14, clearcoat=0.5, seed=3)
    P['enamel_teal'] = mat('enamel_teal', (0.05, 0.30, 0.32, 1), 0.32, noise_scale=9, noise_amt=0.16, clearcoat=0.6, seed=4)
    P['alu'] = mat('brushed_alu', (0.55, 0.57, 0.60, 1), 0.34, 0.95, noise_scale=40, noise_amt=0.12, bump=0.06, seed=5)
    P['steel_dark'] = mat('dark_steel', (0.16, 0.17, 0.19, 1), 0.42, 0.9, noise_scale=22, noise_amt=0.25, seed=6)
    P['copper'] = mat('copper', (0.62, 0.30, 0.14, 1), 0.32, 1.0, noise_scale=16, noise_amt=0.22, seed=7)
    P['gold_foil'] = mat('thermal_foil', (0.72, 0.45, 0.12, 1), 0.38, 1.0, noise_scale=7, noise_amt=0.45, bump=0.7, seed=8)
    P['pcb'] = mat('pcb', (0.02, 0.22, 0.10, 1), 0.45, 0.15, pattern='voronoi', noise_scale=26, noise_amt=0.5, bump=0.3, seed=9)
    P['pcb_blue'] = mat('pcb_blue', (0.02, 0.10, 0.30, 1), 0.45, 0.15, pattern='voronoi', noise_scale=26, noise_amt=0.5, bump=0.3, seed=10)
    P['chip'] = mat('chip', (0.02, 0.02, 0.025, 1), 0.5, noise_scale=30, noise_amt=0.3, bump=0.05, seed=11)
    P['wood_oak'] = mat('oak', (0.26, 0.16, 0.08, 1), 0.62, noise_scale=2.6, noise_amt=0.30, bump=0.35, seed=12)
    P['wood_walnut'] = mat('walnut', (0.13, 0.075, 0.04, 1), 0.58, noise_scale=2.8, noise_amt=0.32, bump=0.35, seed=13)
    P['wall_warm'] = mat('wall_warm', (0.145, 0.12, 0.10, 1), 0.9, noise_scale=4, noise_amt=0.22, bump=0.4, seed=14)
    P['wall_cool'] = mat('wall_cool', (0.075, 0.09, 0.12, 1), 0.9, noise_scale=4, noise_amt=0.22, bump=0.4, seed=15)
    P['concrete'] = mat('concrete', (0.17, 0.17, 0.18, 1), 0.88, noise_scale=5, noise_amt=0.3, bump=0.55, seed=16)
    P['tile'] = mat('tile', (0.28, 0.34, 0.34, 1), 0.28, pattern='brick', noise_scale=2.4, noise_amt=0.35, bump=0.25, clearcoat=0.4, seed=17)
    P['ceramic'] = mat('ceramic', (0.58, 0.55, 0.51, 1), 0.22, noise_scale=20, noise_amt=0.07, clearcoat=0.7, seed=18)
    P['ceramic_red'] = mat('ceramic_red', (0.48, 0.08, 0.05, 1), 0.24, noise_scale=20, noise_amt=0.12, clearcoat=0.7, seed=19)
    P['coffee'] = mat('coffee', (0.10, 0.045, 0.02, 1), 0.08, noise_scale=8, noise_amt=0.5, bump=0.05, seed=20)
    P['caramel'] = mat('caramel', (0.45, 0.20, 0.05, 1), 0.15, noise_scale=6, noise_amt=0.45, bump=0.2, seed=21)
    P['chocolate'] = mat('chocolate', (0.16, 0.07, 0.035, 1), 0.35, noise_scale=10, noise_amt=0.3, seed=22)
    P['rubber'] = mat('rubber', (0.025, 0.025, 0.03, 1), 0.92, noise_scale=26, noise_amt=0.3, bump=0.5, seed=23)
    P['fabric'] = mat('fabric', (0.07, 0.09, 0.13, 1), 0.95, pattern='checker', noise_scale=60, noise_amt=0.25, bump=0.6, seed=24)
    P['fabric_warm'] = mat('fabric_warm', (0.20, 0.11, 0.07, 1), 0.95, pattern='checker', noise_scale=60, noise_amt=0.25, bump=0.6, seed=25)
    P['paper'] = mat('paper', (0.56, 0.53, 0.47, 1), 0.85, noise_scale=12, noise_amt=0.08, bump=0.1, seed=26)
    P['cardboard'] = mat('cardboard', (0.45, 0.33, 0.20, 1), 0.9, noise_scale=9, noise_amt=0.25, bump=0.4, seed=27)
    P['solar'] = mat('solar_cell', (0.02, 0.07, 0.28, 1), 0.22, 0.6, pattern='brick', noise_scale=6, noise_amt=0.55, bump=0.15, clearcoat=0.6, seed=28)
    P['earth'] = mat('earth', (0.015, 0.07, 0.20, 1), 0.5, noise_scale=3, noise_amt=0.65, bump=0.3, clearcoat=0.3, seed=29)
    P['land'] = mat('land', (0.045, 0.16, 0.07, 1), 0.8, noise_scale=6, noise_amt=0.5, bump=0.5, seed=30)
    P['car_paint'] = mat('car_paint', (0.30, 0.03, 0.025, 1), 0.18, 0.25, noise_scale=24, noise_amt=0.10, bump=0.04, clearcoat=1.0, seed=31)
    P['glass'] = mat('glass', (0.55, 0.70, 0.80, 1), 0.06, 0.0, noise_scale=30, noise_amt=0.1, bump=0.02, alpha=0.28, seed=32)
    P['glass_dark'] = mat('glass_dark', (0.04, 0.06, 0.09, 1), 0.08, 0.4, noise_scale=30, noise_amt=0.2, bump=0.02, alpha=0.72, seed=33)
    P['lens'] = mat('lens_glass', (0.05, 0.10, 0.30, 1), 0.05, 0.2, noise_scale=8, noise_amt=0.6, bump=0.02,
                    emit=(0.10, 0.25, 0.85, 1), emit_strength=0.55, clearcoat=1.0, seed=34)
    P['screen'] = mat('screen', (0.02, 0.05, 0.09, 1), 0.25, pattern='brick', noise_scale=9, noise_amt=0.6,
                      emit=(0.06, 0.18, 0.38, 1), emit_strength=0.7, seed=35)
    P['screen_map'] = mat('screen_map', (0.05, 0.09, 0.07, 1), 0.25, pattern='brick', noise_scale=7, noise_amt=0.65,
                          emit=(0.10, 0.30, 0.16, 1), emit_strength=0.55, seed=36)
    P['hidden'] = mat('hidden_accent', ACCENT, 0.35, 0.1, noise_scale=12, noise_amt=0.2,
                      emit=ACCENT, emit_strength=1.35, seed=37)
    P['led_green'] = mat('led_green', (0.05, 0.5, 0.12, 1), 0.3, emit=(0.1, 1.0, 0.25, 1), emit_strength=2.0, seed=38)
    P['led_blue'] = mat('led_blue', (0.05, 0.2, 0.6, 1), 0.3, emit=(0.15, 0.45, 1.0, 1), emit_strength=2.0, seed=39)
    P['led_red'] = mat('led_red', (0.5, 0.04, 0.03, 1), 0.3, emit=(1.0, 0.12, 0.08, 1), emit_strength=1.9, seed=40)
    P['lamp_glow'] = mat('lamp_glow', WARM, 0.6, emit=WARM, emit_strength=1.5, seed=41)
    P['beam'] = mat('beam', ACCENT, 0.5, emit=ACCENT, emit_strength=0.7, alpha=0.10, seed=42)
    P['beam_blue'] = mat('beam_blue', (0.2, 0.5, 1.0, 1), 0.5, emit=(0.2, 0.5, 1.0, 1), emit_strength=0.8, alpha=0.16, seed=43)
    P['plant'] = mat('plant', (0.05, 0.22, 0.08, 1), 0.8, noise_scale=14, noise_amt=0.5, bump=0.5, seed=44)
    P['skin'] = mat('skin_stylized', (0.62, 0.42, 0.30, 1), 0.55, noise_scale=16, noise_amt=0.15, bump=0.15, seed=45)
    P['white_paint'] = mat('white_paint', (0.58, 0.58, 0.56, 1), 0.5, noise_scale=18, noise_amt=0.08, seed=46)
    P['yellow_paint'] = mat('yellow_paint', (0.42, 0.30, 0.03, 1), 0.55, noise_scale=14, noise_amt=0.2, seed=47)
    return P

# ---------------------------------------------------------------- geometry
class Scene:
    def __init__(self, name):
        self.name = name
        self.P = palette()
        self.parts = []       # dicts: name, role, layer, animated
        self.rng = random.Random(hash(name) & 0xffff)

    def tag(self, obj, role, layer, animated=False):
        obj['storyloom_role'] = role
        obj['storyloom_layer'] = layer
        self.parts.append({'name': obj.name, 'role': role, 'layer': layer,
                           'animated': bool(animated)})
        return obj

    def box(self, name, loc, dims, material, role='dressing', layer='midground',
            rot=(0, 0, 0), bevel=0.015, animated=False):
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
        o = bpy.context.active_object; o.name = name
        o.dimensions = dims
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
                                            depth=depth, location=loc, rotation=rot)
        o = bpy.context.active_object; o.name = name
        bpy.ops.object.shade_smooth()
        o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    def cone(self, name, loc, r1, r2, depth, material, role='dressing',
             layer='midground', rot=(0, 0, 0), verts=40, animated=False):
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2,
                                        depth=depth, location=loc, rotation=rot)
        o = bpy.context.active_object; o.name = name
        bpy.ops.object.shade_smooth()
        o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    def sphere(self, name, loc, radius, material, role='dressing',
               layer='midground', scale=(1, 1, 1), animated=False):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc,
                                             segments=40, ring_count=24)
        o = bpy.context.active_object; o.name = name; o.scale = scale
        bpy.ops.object.shade_smooth()
        o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    # v3 (Thanasis 19/12): flat concentric signal rings abolished.
    # STORYLOOM_NO_FLAT_RINGS=1 renders them as invisible micro-spheres
    # (animation keys still bind); 3D signal structure lives in
    # workflow/blender_signal instead. Physical tori (handles, coils,
    # lens rings) are untouched.
    FLAT_RINGS = ('wifi_ring', 'radar_ring', 'orbit_ring',
                  'blue_dot_ring', 'scanner_ring')

    def torus(self, name, loc, major, minor, material, role='dressing',
              layer='midground', rot=(0, 0, 0), animated=False):
        if os.environ.get('STORYLOOM_NO_FLAT_RINGS') == '1' and \
                name.startswith(self.FLAT_RINGS):
            return self.sphere(name + '_removed', loc, 0.001, material,
                               role, layer, animated=animated)
        bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                         major_segments=64, minor_segments=12,
                                         location=loc, rotation=rot)
        o = bpy.context.active_object; o.name = name
        bpy.ops.object.shade_smooth()
        o.data.materials.append(material)
        return self.tag(o, role, layer, animated)

    def tube(self, name, points, radius, material, role='dressing',
             layer='midground', animated=False):
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = radius; cu.bevel_resolution = 3
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points) - 1)
        for bp, co in zip(sp.bezier_points, points):
            bp.co = co; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        o = bpy.data.objects.new(name, cu)
        bpy.context.collection.objects.link(o)
        cu.materials.append(material)
        return self.tag(o, role, layer, animated)

    # ---- shared set pieces -------------------------------------------------
    def room(self, floor_mat, wall_mat, floor_y=2.2, wall_y=2.6):
        P = self.P
        self.box('floor', (0, floor_y - 3.4, -0.06), (16, 12, 0.12), floor_mat, 'set', 'background', bevel=0)
        self.box('back_wall', (0, wall_y, 3.2), (16, 0.2, 8.5), wall_mat, 'set', 'background', bevel=0)
        self.box('skirting', (0, wall_y - 0.14, 0.12), (16, 0.08, 0.24), P['plastic_white'], 'set', 'background', bevel=0.01)

    def window(self, x, y, z, w=1.7, h=2.5, night=True):
        P = self.P
        pane = mat(f'window_pane_{x}', (0.03, 0.07, 0.16, 1) if night else (0.55, 0.68, 0.80, 1),
                   0.2, emit=(0.15, 0.30, 0.65, 1) if night else (0.75, 0.85, 1.0, 1),
                   emit_strength=0.4 if night else 0.38, seed=int(abs(x * 10)))
        self.box('window_pane', (x, y, z), (w, 0.05, h), pane, 'set', 'background', bevel=0.01)
        for dx in (-w/2, 0, w/2):
            self.box('window_mullion_v', (x + dx, y - 0.04, z), (0.07, 0.07, h + 0.1), P['wood_walnut'], 'set', 'background')
        for dz in (-h/2, 0, h/2):
            self.box('window_mullion_h', (x, y - 0.04, z + dz), (w + 0.1, 0.07, 0.07), P['wood_walnut'], 'set', 'background')
        if night:
            self.sphere('moon', (x + w * 0.28, y - 0.08, z + h * 0.30), 0.13, P['lamp_glow'], 'set', 'background')
            for i in range(14):
                self.sphere('star', (x + self.rng.uniform(-w/2, w/2), y - 0.06,
                                     z + self.rng.uniform(-h/2, h/2)), 0.012,
                            P['white_paint'], 'set', 'background')

    def plant(self, x, y, z, s=1.0, layer='foreground'):
        P = self.P
        self.cyl('plant_pot', (x, y, z + 0.22 * s), 0.24 * s, 0.44 * s, P['ceramic_red'], 'dressing', layer)
        self.cyl('plant_stem', (x, y, z + 0.65 * s), 0.03 * s, 0.55 * s, P['plant'], 'dressing', layer)
        for i in range(11):
            a = i / 11 * math.tau
            lx, ly = x + math.cos(a) * 0.30 * s, y + math.sin(a) * 0.22 * s
            leaf = self.cone('leaf', (lx, ly, z + (0.95 + 0.18 * math.sin(i * 2.3)) * s),
                             0.10 * s, 0.01, 0.62 * s, P['plant'], 'dressing', layer,
                             rot=(math.radians(38) * math.sin(a), math.radians(38) * math.cos(a), 0))
            leaf.scale = (1, 0.35, 1)

    def books(self, x, y, z, n=7, layer='background'):
        cols = [(0.45, 0.10, 0.08), (0.08, 0.22, 0.35), (0.55, 0.42, 0.18),
                (0.12, 0.30, 0.18), (0.35, 0.16, 0.30), (0.65, 0.55, 0.42)]
        cx = x
        for i in range(n):
            w = self.rng.uniform(0.07, 0.13); h = self.rng.uniform(0.42, 0.62)
            m = mat(f'book_{self.name}_{i}_{int(x*10)}', cols[i % len(cols)] + (1,), 0.8,
                    noise_scale=14, noise_amt=0.2, seed=60 + i)
            self.box('book', (cx + w/2, y, z + h/2), (w, 0.30, h), m, 'dressing', layer,
                     rot=(0, math.radians(self.rng.uniform(-2, 2)), 0))
            cx += w + 0.012

    def pcb_assembly(self, cx, cy, cz, w=1.9, d=1.05, board='pcb', tilt=0.0):
        """Internal electronics: board, chips, caps, copper heatsink, hidden SoC."""
        P = self.P
        g = []
        g.append(self.box('pcb_board', (cx, cy, cz), (w, d, 0.045), P[board],
                          'internal', 'midground', rot=(tilt, 0, 0), bevel=0.01))
        # hidden-layer SoC (canonical accent) + smaller chips
        g.append(self.box('hidden_soc', (cx - w * 0.18, cy - 0.05, cz + 0.075),
                          (0.42, 0.42, 0.07), P['hidden'], 'hidden', 'midground', bevel=0.012))
        for i, (dx, dy, s) in enumerate([(0.42, -0.22, 0.30), (0.55, 0.24, 0.22),
                                         (-0.68, 0.28, 0.24), (0.05, 0.34, 0.18)]):
            g.append(self.box(f'chip_{i}', (cx + dx * w * 0.8, cy + dy, cz + 0.06),
                              (s, s * 0.8, 0.055), P['chip'], 'internal', 'midground', bevel=0.008))
            for p in range(5):  # pins
                g.append(self.box('chip_pin', (cx + dx * w * 0.8 - s/2 + p * s/4,
                                               cy + dy - s * 0.48, cz + 0.045),
                                  (0.025, 0.07, 0.02), P['alu'], 'internal', 'midground', bevel=0.004))
        for i in range(7):  # capacitors
            dx = -w/2 + 0.16 + i * (w - 0.32) / 6
            g.append(self.cyl(f'capacitor_{i}', (cx + dx, cy + d/2 - 0.14, cz + 0.11),
                              0.055, 0.19, P['pcb_blue'] if i % 2 else P['alu'],
                              'internal', 'midground', verts=24))
        for i in range(6):  # copper heatsink fins over hidden SoC
            g.append(self.box('heatsink_fin', (cx - w * 0.18 - 0.20 + i * 0.08, cy - 0.05, cz + 0.20),
                              (0.035, 0.44, 0.20), P['copper'], 'internal', 'midground', bevel=0.006))
        for i in range(10):  # resistors / SMD scatter
            g.append(self.box('smd', (cx + self.rng.uniform(-w/2 + 0.1, w/2 - 0.1),
                                      cy + self.rng.uniform(-d/2 + 0.1, d/2 - 0.1), cz + 0.045),
                              (0.07, 0.04, 0.03), P['chip'] if i % 3 else P['copper'],
                              'internal', 'midground', bevel=0.005))
        return g

# ---------------------------------------------------------------- animation
def key(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc; obj.keyframe_insert('location', frame=frame)
    if rot is not None:
        obj.rotation_euler = rot; obj.keyframe_insert('rotation_euler', frame=frame)
    if scale is not None:
        obj.scale = scale; obj.keyframe_insert('scale', frame=frame)

def explode(obj, dx, dy, dz, drot=(0, 0, 0), f0=8, f1=52):
    """Closed (f0) -> exploded (f1) -> hold with micro drift to FRAME_END."""
    loc0 = tuple(obj.location); rot0 = tuple(obj.rotation_euler)
    loc1 = (loc0[0] + dx, loc0[1] + dy, loc0[2] + dz)
    rot1 = tuple(r + d for r, d in zip(rot0, drot))
    key(obj, 1, loc0, rot0); key(obj, f0, loc0, rot0)
    key(obj, f1, loc1, rot1)
    key(obj, FRAME_END, (loc1[0], loc1[1], loc1[2] + 0.035), rot1)
    for p in _SCENE.parts:
        if p['name'] == obj.name:
            p['animated'] = True

def pulse_material(material, lo=0.9, hi=1.9):
    bsdf = _principled(material.node_tree)
    inp = bsdf.inputs['Emission Strength']
    for f, v in [(1, lo), (30, hi), (55, lo), (80, hi), (FRAME_END, lo)]:
        inp.default_value = v
        inp.keyframe_insert('default_value', frame=f)

_SCENE = None

# ---------------------------------------------------------------- anchors
def build_router(S):
    P = S.P
    S.room(P['wood_oak'], P['wall_warm'])
    S.window(-2.35, 2.48, 2.75, 1.8, 2.6, night=True)
    # sofa silhouette + cushions (background), floor lamp practical (right)
    S.box('sofa_base', (2.15, 1.95, 0.55), (2.5, 0.95, 0.75), P['fabric'], 'set', 'background', bevel=0.09)
    S.box('sofa_back', (2.15, 2.32, 1.25), (2.5, 0.35, 0.95), P['fabric'], 'set', 'background', bevel=0.09)
    for dx in (-0.62, 0.62):
        S.box('sofa_cushion', (2.15 + dx, 1.88, 0.98), (1.12, 0.8, 0.22), P['fabric_warm'], 'set', 'background', bevel=0.08)
    S.cyl('lamp_pole', (3.05, 1.35, 1.05), 0.035, 2.1, P['steel_dark'], 'practical', 'background')
    S.cone('lamp_shade', (3.05, 1.35, 2.28), 0.42, 0.27, 0.55, P['lamp_glow'], 'practical', 'background')
    S.box('shelf', (-2.5, 2.42, 1.28), (1.9, 0.34, 0.06), P['wood_walnut'], 'set', 'background')
    S.books(-3.32, 2.40, 1.31, 8)
    S.box('picture_frame', (0.55, 2.47, 3.35), (1.25, 0.06, 0.95), P['wood_walnut'], 'set', 'background')
    S.box('picture_art', (0.55, 2.43, 3.35), (1.08, 0.04, 0.78), P['enamel_teal'], 'set', 'background')
    S.sphere('picture_sun', (0.35, 2.40, 3.55), 0.16, P['lamp_glow'], 'set', 'background', scale=(1, 0.25, 1))
    # rug + table (midground)
    S.box('rug', (0, 0.15, 0.015), (4.6, 3.0, 0.03), P['fabric_warm'], 'set', 'midground', bevel=0.01)
    S.box('table_top', (0, 0.25, 0.92), (3.3, 1.55, 0.09), P['wood_walnut'], 'set', 'midground', bevel=0.02)
    for dx, dy in [(-1.5, -0.35), (1.5, -0.35), (-1.5, 0.85), (1.5, 0.85)]:
        S.cyl('table_leg', (dx, dy, 0.45), 0.05, 0.9, P['steel_dark'], 'set', 'midground')
    S.books(1.18, 0.62, 0.97, 4, layer='midground')
    S.cyl('mug', (-1.32, -0.12, 1.10), 0.13, 0.26, P['ceramic_red'], 'dressing', 'midground')
    S.torus('mug_handle', (-1.47, -0.12, 1.10), 0.085, 0.022, P['ceramic_red'], 'dressing', 'midground', rot=(0, math.radians(90), 0))
    # ---- anchor: router, lid explodes up revealing PCB anatomy
    base = S.box('router_base', (0, 0.28, 1.13), (2.35, 1.30, 0.34), P['plastic_black'], 'shell', 'midground', bevel=0.07)
    S.box('router_front_strip', (0, -0.385, 1.10), (2.1, 0.04, 0.16), P['steel_dark'], 'shell', 'midground', bevel=0.015)
    leds = []
    for i in range(6):
        leds.append(S.sphere(f'router_led_{i}', (-0.75 + i * 0.30, -0.42, 1.10), 0.032,
                             P['led_green'] if i % 3 else P['hidden'], 'internal', 'midground', animated=True))
    for i in range(4):  # ethernet ports on back edge
        S.box(f'eth_port_{i}', (-0.66 + i * 0.44, 0.95, 1.16), (0.32, 0.10, 0.22), P['chip'], 'internal', 'midground', bevel=0.015)
        S.box(f'eth_glow_{i}', (-0.66 + i * 0.44, 1.01, 1.24), (0.26, 0.03, 0.05), P['led_green'], 'internal', 'midground')
    pcb = S.pcb_assembly(0, 0.28, 1.36, w=2.0, d=1.02)
    lid = S.box('router_lid', (0, 0.28, 1.42), (2.35, 1.30, 0.16), P['plastic_black'], 'shell', 'midground', bevel=0.06)
    for i in range(7):  # lid vents
        S.box('lid_vent', (-0.84 + i * 0.28, 0.28, 1.505), (0.15, 0.85, 0.02), P['steel_dark'], 'shell', 'midground', bevel=0.008)
    # vents parented visually by exploding together
    vents = [o for o in bpy.data.objects if o.name.startswith('lid_vent')]
    antennas = []
    for i, dx in enumerate((-1.25, 0.0, 1.25)):
        a = S.cyl(f'antenna_{i}', (dx, 0.88, 2.10), 0.045, 1.65, P['plastic_black'],
                  'shell', 'midground', rot=(math.radians(-14), 0, math.radians((i - 1) * 16)), animated=True)
        S.sphere(f'antenna_joint_{i}', (dx, 0.90, 1.30), 0.085, P['steel_dark'], 'shell', 'midground')
        S.cyl(f'antenna_tip_{i}', (dx + (i - 1) * 0.19, 1.04, 2.60), 0.055, 0.10, P['hidden'],
              'hidden', 'midground', rot=(math.radians(-14), 0, math.radians((i - 1) * 16)))
        antennas.append(a)
    # cables drooping off table
    S.tube('cable_power', [(0.8, 0.95, 1.12), (1.35, 1.15, 0.95), (1.55, 0.9, 0.45), (1.45, 0.7, 0.03)],
           0.032, P['rubber'], 'dressing', 'midground')
    S.tube('cable_eth', [(-0.66, 0.98, 1.14), (-1.25, 1.2, 0.9), (-1.6, 0.8, 0.4), (-1.75, 0.55, 0.03)],
           0.036, P['enamel_teal'], 'dressing', 'midground')
    # Wi-Fi signal arcs (hidden layer) rising from antennas
    rings = []
    for i, r in enumerate((0.42, 0.74, 1.08)):
        ring = S.torus(f'wifi_ring_{i}', (0, 0.55, 2.95 + i * 0.10), r, 0.016, P['hidden'],
                       'hidden', 'midground', rot=(math.radians(72), 0, 0), animated=True)
        rings.append(ring)
    # foreground plant + blurred sofa arm for parallax
    S.plant(-2.15, -1.55, 0, 1.25, 'foreground')
    S.box('fg_sofa_arm', (2.35, -1.85, 0.55), (1.15, 0.8, 1.1), P['fabric'], 'set', 'foreground', bevel=0.12)
    # animation
    explode(lid, 0, 1.05, 0.48, drot=(math.radians(-62), 0, 0))
    for v in vents:
        explode(v, 0, 1.05, 0.48 + 0.085, drot=(math.radians(-62), 0, 0))
    for i, ring in enumerate(rings):
        s0 = 0.55 + i * 0.1
        key(ring, 1, scale=(s0, s0, s0)); key(ring, 45, scale=(1, 1, 1))
        key(ring, FRAME_END, scale=(1.18, 1.18, 1.18))
    pulse_material(P['hidden'])
    return {'key': ((3.6, -3.4, 5.2), 900, (1.0, 0.88, 0.72)),
            'fill': ((-4.2, -3.0, 2.6), 260, (0.72, 0.82, 1.0)),
            'rim': ((-1.5, 3.4, 4.6), 700, (0.55, 0.75, 1.0)),
            'practical': ((3.05, 1.1, 2.3), 180, WARM[:3]),
            'world': (0.015, 0.02, 0.035), 'cam': (0, -8.6, 2.75), 'look': (0, 0.35, 1.55)}

def build_gps(S):
    P = S.P
    # space: Earth limb below, stars, satellite hero, phone foreground
    earth = S.sphere('earth', (0.4, 5.6, -3.4), 4.6, P['earth'], 'set', 'background', animated=True)
    for i in range(16):  # continent blobs on the visible limb
        a = S.rng.uniform(-1.1, 1.1); b = S.rng.uniform(-0.5, 1.15)
        x = 0.4 + math.sin(a) * 4.35; z = -3.4 + math.cos(b) * 4.35
        y = 5.6 - math.sqrt(max(0.2, 4.6**2 - (x - 0.4)**2 - (z + 3.4)**2)) + 0.06
        S.sphere('continent', (x, y, z), S.rng.uniform(0.35, 0.85), P['land'], 'set', 'background',
                 scale=(1, 0.22, 0.7))
    S.torus('atmosphere_rim', (0.4, 4.9, -3.4), 4.62, 0.045, P['beam_blue'], 'set', 'background',
            rot=(math.radians(90), 0, 0))
    for i in range(90):
        S.sphere('star', (S.rng.uniform(-5.5, 5.5), S.rng.uniform(2.5, 6.5),
                          S.rng.uniform(-0.5, 6.5)), S.rng.uniform(0.012, 0.035),
                 P['white_paint'], 'set', 'background')
    S.sphere('moon', (-2.9, 4.6, 4.9), 0.34, P['concrete'], 'set', 'background')
    # orbit ring
    S.torus('orbit_ring', (0, 1.6, 2.2), 3.1, 0.016, P['beam'], 'hidden', 'background',
            rot=(math.radians(68), 0, math.radians(-18)), animated=True)
    # ---- satellite anchor (upper centre), side panel opens to atomic clock
    sat = []
    sat.append(S.box('sat_bus', (0, 0.55, 3.15), (1.25, 1.05, 1.45), P['gold_foil'], 'shell', 'midground', bevel=0.06, animated=True))
    panel_l = S.box('solar_panel_l', (-1.85, 0.55, 3.25), (2.35, 0.06, 1.05), P['solar'], 'shell', 'midground', bevel=0.02, animated=True)
    panel_r = S.box('solar_panel_r', (1.85, 0.55, 3.25), (2.35, 0.06, 1.05), P['solar'], 'shell', 'midground', bevel=0.02, animated=True)
    for dx in (-0.72, 0.72):
        S.cyl('panel_boom', (dx, 0.55, 3.25), 0.05, 0.55, P['alu'], 'shell', 'midground', rot=(0, math.radians(90), 0))
    for sx in (-1.85, 1.85):  # panel frames
        for dz in (-0.55, 0.55):
            S.box('panel_frame', (sx, 0.50, 3.25 + dz), (2.4, 0.09, 0.06), P['alu'], 'shell', 'midground')
    dish = S.cone('sat_dish', (0, 0.30, 4.28), 0.62, 0.10, 0.34, P['plastic_white'], 'shell', 'midground',
                  rot=(math.radians(180), 0, 0), animated=True)
    S.cyl('dish_mast', (0, 0.48, 3.95), 0.04, 0.35, P['alu'], 'shell', 'midground')
    S.sphere('dish_feed', (0, 0.30, 4.05), 0.09, P['hidden'], 'hidden', 'midground')
    # opened front panel + atomic clock anatomy
    front = S.box('sat_front_panel', (0, -0.02, 3.15), (1.05, 0.07, 1.25), P['alu'], 'shell', 'midground', bevel=0.03)
    clock_body = S.cyl('atomic_clock', (0, 0.18, 3.30), 0.34, 0.30, P['steel_dark'], 'internal', 'midground',
                       rot=(math.radians(90), 0, 0))
    S.cyl('clock_face', (0, 0.015, 3.30), 0.29, 0.03, P['ceramic'], 'internal', 'midground', rot=(math.radians(90), 0, 0))
    for i in range(12):
        a = i / 12 * math.tau
        S.box('clock_tick', (math.sin(a) * 0.24, -0.005, 3.30 + math.cos(a) * 0.24),
              (0.025, 0.02, 0.07), P['chip'], 'internal', 'midground', rot=(0, 0, -a))
    hand_h = S.box('clock_hand_h', (0.07, -0.02, 3.36), (0.035, 0.02, 0.20), P['chip'], 'internal', 'midground',
                   rot=(0, 0, math.radians(-50)), animated=True)
    hand_m = S.box('clock_hand_m', (-0.03, -0.025, 3.42), (0.025, 0.02, 0.27), P['hidden'], 'hidden', 'midground',
                   rot=(0, 0, math.radians(18)), animated=True)
    S.box('clock_module', (0, 0.22, 2.72), (0.72, 0.34, 0.30), P['hidden'], 'hidden', 'midground', bevel=0.03)
    for i in range(5):
        S.cyl('sat_tank', (-0.42 + i * 0.21, 0.30, 2.48), 0.085, 0.26, P['copper'], 'internal', 'midground', verts=24)
    # signal beams satellite -> phone
    for i, dx in enumerate((-0.35, 0.0, 0.35)):
        beam = S.cone(f'signal_beam_{i}', (0.55 + dx * 0.4, -0.55, 2.15), 0.17, 0.03, 2.1,
                      P['beam'] if i == 1 else P['beam_blue'], 'hidden', 'midground',
                      rot=(math.radians(168), 0, math.radians(-16)), animated=True)
    # ---- phone (foreground right), screen map + blue dot, back opens
    phone = S.box('phone_body', (1.05, -1.55, 0.95), (1.15, 0.11, 2.35), P['plastic_black'],
                  'shell', 'foreground', rot=(math.radians(-8), 0, math.radians(-7)), bevel=0.09, animated=True)
    S.box('phone_screen', (1.02, -1.63, 0.98), (1.0, 0.03, 2.16), P['screen_map'], 'internal', 'foreground',
          rot=(math.radians(-8), 0, math.radians(-7)), bevel=0.04)
    # map streets + route + blue dot (thin emissive geometry on screen plane)
    for i in range(5):
        S.box('map_street_h', (1.02, -1.66, 0.28 + i * 0.36), (0.92, 0.015, 0.022), P['alu'],
              'internal', 'foreground', rot=(math.radians(-8), 0, math.radians(-7)))
    for i in range(4):
        S.box('map_street_v', (0.68 + i * 0.24, -1.66, 0.98), (0.022, 0.015, 2.0), P['alu'],
              'internal', 'foreground', rot=(math.radians(-8), 0, math.radians(-7)))
    for i in range(6):
        S.box('map_route', (0.72 + i * 0.11, -1.68, 0.45 + i * 0.17), (0.13, 0.02, 0.05), P['hidden'],
              'hidden', 'foreground', rot=(math.radians(-8), 0, math.radians(-38)))
    dot = S.sphere('blue_dot', (1.28, -1.72, 1.42), 0.085, P['led_blue'], 'hidden', 'foreground', animated=True)
    S.torus('blue_dot_ring', (1.28, -1.72, 1.42), 0.17, 0.018, P['led_blue'], 'hidden', 'foreground',
            rot=(math.radians(82), 0, 0))
    # city silhouette bottom-left foreground
    for i in range(9):
        h = S.rng.uniform(0.5, 1.5)
        bx = -3.1 + i * 0.42
        S.box('city_block', (bx, -0.6, h / 2 - 0.25), (0.36, 0.5, h), P['wall_cool'], 'set', 'foreground', bevel=0.01)
        for wnd in range(int(h * 7)):
            S.box('city_window', (bx + S.rng.uniform(-0.11, 0.11), -0.87,
                                  S.rng.uniform(0.0, h - 0.35)), (0.055, 0.02, 0.075),
                  P['lamp_glow'], 'set', 'foreground')
    # animation
    explode(front, -1.35, 0.60, -0.85, drot=(0, math.radians(72), math.radians(4)))
    key(earth, 1, rot=(0, 0, 0)); key(earth, FRAME_END, rot=(0, 0, math.radians(4)))
    key(dot, 1, scale=(0.7, 0.7, 0.7)); key(dot, 45, scale=(1.25, 1.25, 1.25)); key(dot, FRAME_END, scale=(0.85, 0.85, 0.85))
    for o in sat + [panel_l, panel_r, dish]:
        loc = tuple(o.location)
        key(o, 1, loc); key(o, 45, (loc[0], loc[1], loc[2] + 0.10)); key(o, FRAME_END, loc)
    pulse_material(P['hidden'])
    return {'key': ((4.5, -3.0, 6.0), 1100, (1.0, 0.95, 0.85)),
            'fill': ((-4.5, -2.5, 1.5), 220, (0.55, 0.70, 1.0)),
            'rim': ((0.5, 4.0, 5.5), 800, (0.45, 0.65, 1.0)),
            'practical': ((1.05, -2.6, 1.2), 90, (0.5, 0.75, 1.0)),
            'world': (0.004, 0.006, 0.014), 'cam': (0, -8.8, 2.6), 'look': (0, 0.2, 2.15)}

def build_radar(S):
    P = S.P
    S.room(P['concrete'], P['tile'])
    # wall shelf with jars, hanging lamp practical
    S.box('shelf', (-2.2, 2.35, 2.9), (2.2, 0.4, 0.07), P['wood_oak'], 'set', 'background')
    for i in range(5):
        S.cyl('jar', (-3.05 + i * 0.44, 2.35, 3.18), 0.15, 0.48,
              P['glass'] if i % 2 else P['ceramic'], 'dressing', 'background')
        S.cyl('jar_lid', (-3.05 + i * 0.44, 2.35, 3.45), 0.16, 0.07, P['copper'], 'dressing', 'background')
    S.cyl('lamp_cord', (1.9, 0.9, 4.6), 0.02, 1.6, P['rubber'], 'practical', 'background')
    S.cone('lamp_shade', (1.9, 0.9, 3.72), 0.55, 0.16, 0.5, P['enamel_teal'], 'practical', 'background')
    S.sphere('lamp_bulb', (1.9, 0.9, 3.52), 0.11, P['lamp_glow'], 'practical', 'background')
    # radar dish background-left on stand, sweeping
    S.cyl('radar_stand', (-2.55, 1.55, 0.75), 0.09, 1.5, P['steel_dark'], 'set', 'background')
    S.box('radar_base', (-2.55, 1.55, 0.12), (0.85, 0.85, 0.24), P['concrete'], 'set', 'background', bevel=0.03)
    dish = S.cone('radar_dish', (-2.35, 1.55, 1.95), 0.78, 0.12, 0.42, P['plastic_white'], 'shell', 'background',
                  rot=(math.radians(115), 0, 0), animated=True)
    S.cyl('radar_feed_arm', (-2.55, 1.02, 2.12), 0.03, 0.65, P['steel_dark'], 'internal', 'background',
          rot=(math.radians(65), 0, 0))
    S.sphere('radar_feed', (-2.55, 0.82, 2.28), 0.09, P['hidden'], 'hidden', 'background')
    sweep = S.cone('radar_sweep', (-2.15, 0.35, 2.55), 0.85, 0.05, 2.6, P['beam'], 'hidden', 'background',
                   rot=(math.radians(112), 0, math.radians(-24)), animated=True)
    for i, r in enumerate((0.5, 0.9, 1.3)):
        S.torus(f'radar_ring_{i}', (-2.55, 0.55 - i * 0.28, 2.35 + i * 0.22), r, 0.018, P['hidden'],
                'hidden', 'background', rot=(math.radians(68), 0, 0), animated=True)
    # counter
    S.box('counter_top', (0.35, 0.35, 0.86), (4.6, 1.9, 0.10), P['wood_oak'], 'set', 'midground', bevel=0.02)
    S.box('counter_body', (0.35, 0.55, 0.40), (4.4, 1.5, 0.82), P['enamel_teal'], 'set', 'midground', bevel=0.02)
    for dx in (-1.5, 0.35, 2.2):
        S.box('cabinet_door', (dx, -0.22, 0.42), (1.25, 0.05, 0.66), P['enamel_cream'], 'set', 'midground', bevel=0.015)
        S.cyl('cabinet_knob', (dx + 0.45, -0.28, 0.42), 0.035, 0.07, P['copper'], 'set', 'midground', rot=(math.radians(90), 0, 0))
    # ---- microwave anchor: door open, top lifted, magnetron exposed
    # body as panels around a real open cavity (never a solid slab)
    S.box('microwave_back', (0.45, 1.28, 1.62), (2.85, 0.10, 1.42), P['enamel_cream'], 'shell', 'midground', bevel=0.03)
    S.box('microwave_bottom', (0.45, 0.55, 0.96), (2.85, 1.55, 0.12), P['enamel_cream'], 'shell', 'midground', bevel=0.03)
    S.box('microwave_left', (-0.92, 0.55, 1.62), (0.12, 1.55, 1.42), P['enamel_cream'], 'shell', 'midground', bevel=0.03)
    S.box('microwave_right', (1.82, 0.55, 1.62), (0.12, 1.55, 1.42), P['enamel_cream'], 'shell', 'midground', bevel=0.03)
    S.box('microwave_cavity_back', (-0.05, 1.18, 1.62), (1.85, 0.06, 1.12), P['steel_dark'], 'internal', 'midground', bevel=0.02)
    S.box('cavity_glow', (-0.05, 1.12, 1.62), (1.70, 0.04, 0.98), P['enamel_cream'], 'internal', 'midground', bevel=0.02)
    S.box('cavity_floor', (-0.05, 0.45, 1.05), (1.80, 1.45, 0.06), P['alu'], 'internal', 'midground', bevel=0.01)
    S.box('cavity_ceiling', (-0.05, 0.45, 2.20), (1.80, 1.45, 0.06), P['steel_dark'], 'internal', 'midground', bevel=0.01)
    S.cyl('turntable', (-0.05, 0.28, 1.14), 0.52, 0.045, P['glass'], 'internal', 'midground', animated=True)
    # melted candy bar on a plate inside
    S.cyl('plate', (-0.05, 0.26, 1.20), 0.46, 0.05, P['ceramic'], 'internal', 'midground')
    S.box('candy_bar', (-0.08, 0.24, 1.29), (0.62, 0.34, 0.10), P['chocolate'], 'internal', 'midground',
          rot=(0, 0, math.radians(14)), bevel=0.03)
    for i in range(4):
        S.box('candy_segment', (-0.30 + i * 0.16, 0.23, 1.35), (0.12, 0.28, 0.05), P['chocolate'],
              'internal', 'midground', rot=(0, 0, math.radians(14)), bevel=0.02)
    S.sphere('caramel_puddle', (0.22, 0.26, 1.235), 0.30, P['caramel'], 'hidden', 'midground', scale=(1.25, 0.9, 0.16))
    S.tube('caramel_drip', [(0.05, 0.12, 1.32), (0.16, 0.06, 1.25), (0.26, 0.10, 1.22)],
           0.035, P['caramel'], 'hidden', 'midground')
    # door swung open (hinge left), mesh grid
    door = S.box('microwave_door', (-1.42, -0.72, 1.62), (0.09, 1.55, 1.30), P['enamel_cream'], 'shell', 'midground',
                 rot=(0, 0, 0), bevel=0.03, animated=True)
    S.box('door_glass', (-1.37, -0.72, 1.62), (0.04, 1.30, 1.05), P['glass_dark'], 'shell', 'midground', bevel=0.01)
    for i in range(7):
        S.box('door_mesh_h', (-1.34, -0.72, 1.18 + i * 0.15), (0.02, 1.28, 0.018), P['alu'], 'internal', 'midground')
    for i in range(6):
        S.box('door_mesh_v', (-1.34, -1.25 + i * 0.21, 1.62), (0.02, 0.018, 1.02), P['alu'], 'internal', 'midground')
    S.cyl('door_handle', (-1.42, -1.55, 1.62), 0.045, 0.95, P['alu'], 'shell', 'midground')
    # control panel right: display + buttons + dial
    S.box('control_panel', (1.52, -0.20, 1.62), (0.62, 0.08, 1.28), P['plastic_black'], 'shell', 'midground', bevel=0.025)
    S.box('display', (1.52, -0.26, 2.05), (0.46, 0.03, 0.24), P['screen'], 'internal', 'midground')
    for r in range(4):
        for c in range(3):
            S.cyl('button', (1.36 + c * 0.16, -0.26, 1.78 - r * 0.15), 0.045, 0.035,
                  P['plastic_white'] if (r + c) % 4 else P['hidden'], 'internal', 'midground',
                  rot=(math.radians(90), 0, 0), verts=20)
    S.cyl('dial', (1.52, -0.28, 1.08), 0.14, 0.09, P['alu'], 'internal', 'midground', rot=(math.radians(90), 0, 0))
    # top cover lifted: magnetron + waveguide + capacitor + fan anatomy
    top = S.box('microwave_top', (0.45, 0.55, 2.40), (2.85, 1.55, 0.14), P['enamel_cream'], 'shell', 'midground', bevel=0.04)
    for i in range(8):
        S.box('top_vent', (-0.65 + i * 0.30, 0.55, 2.48), (0.17, 1.1, 0.02), P['steel_dark'], 'shell', 'midground')
    vents = [o for o in bpy.data.objects if o.name.startswith('top_vent')]
    magnetron = S.cyl('magnetron', (1.15, 0.75, 2.62), 0.30, 0.52, P['copper'], 'hidden', 'midground', animated=True)
    for i in range(6):
        S.torus('magnetron_fin', (1.15, 0.75, 2.44 + i * 0.075), 0.335, 0.022, P['copper'], 'internal', 'midground')
    S.box('waveguide', (0.55, 0.75, 2.55), (0.75, 0.42, 0.30), P['alu'], 'internal', 'midground', bevel=0.02)
    S.cyl('capacitor_big', (1.62, 0.30, 2.58), 0.14, 0.42, P['alu'], 'internal', 'midground')
    S.box('transformer', (0.05, 0.85, 2.56), (0.55, 0.5, 0.38), P['steel_dark'], 'internal', 'midground', bevel=0.02)
    for i in range(5):
        S.torus('transformer_coil', (0.05, 0.85, 2.44 + i * 0.07), 0.30, 0.028, P['copper'], 'internal', 'midground')
    fan = S.cyl('cooling_fan', (-0.72, 0.80, 2.58), 0.30, 0.08, P['plastic_black'], 'internal', 'midground', animated=True)
    for i in range(6):
        a = i / 6 * math.tau
        S.box('fan_blade', (-0.72 + math.cos(a) * 0.17, 0.80 + math.sin(a) * 0.17, 2.63),
              (0.20, 0.10, 0.02), P['plastic_white'], 'internal', 'midground', rot=(0, 0, a + 0.6))
    S.tube('hv_cable', [(1.15, 0.75, 2.85), (1.45, 0.5, 2.95), (1.62, 0.32, 2.80)], 0.03, P['led_red'], 'internal', 'midground')
    # dressing: kettle, fruit bowl, foreground utensils
    S.cyl('kettle', (2.35, 0.75, 1.22), 0.30, 0.62, P['alu'], 'dressing', 'midground')
    S.cone('kettle_top', (2.35, 0.75, 1.60), 0.30, 0.12, 0.16, P['alu'], 'dressing', 'midground')
    S.torus('kettle_handle', (2.35, 0.75, 1.72), 0.22, 0.03, P['plastic_black'], 'dressing', 'midground', rot=(0, math.radians(90), 0))
    S.cyl('fruit_bowl', (-2.15, -0.25, 0.99), 0.42, 0.16, P['ceramic_red'], 'dressing', 'foreground')
    for i, (dx, dy) in enumerate([(-0.15, 0), (0.14, 0.08), (0, -0.14), (0.05, 0.16)]):
        S.sphere('fruit', (-2.15 + dx, -0.25 + dy, 1.14), 0.13,
                 mat(f'fruit_{i}', [(0.75, 0.35, 0.05), (0.65, 0.08, 0.06), (0.55, 0.65, 0.12), (0.80, 0.60, 0.10)][i] + (1,),
                     0.45, noise_scale=16, noise_amt=0.2, seed=70 + i), 'dressing', 'foreground')
    S.box('fg_cutting_board', (2.5, -1.7, 0.55), (1.15, 0.07, 1.1), P['wood_oak'], 'dressing', 'foreground',
          rot=(math.radians(-12), 0, math.radians(8)), bevel=0.02)
    # animation
    explode(top, 0, 1.05, 0.50, drot=(math.radians(-48), 0, 0))
    for v in vents:
        explode(v, 0, 1.05, 0.58, drot=(math.radians(-48), 0, 0))
    key(dish, 1, rot=(math.radians(115), 0, math.radians(-22)))
    key(dish, 45, rot=(math.radians(115), 0, math.radians(14)))
    key(dish, FRAME_END, rot=(math.radians(115), 0, math.radians(-22)))
    key(fan, 1, rot=(0, 0, 0)); key(fan, FRAME_END, rot=(0, 0, math.radians(720)))
    pulse_material(P['hidden'])
    return {'key': ((3.8, -3.6, 5.4), 950, (1.0, 0.90, 0.75)),
            'fill': ((-4.4, -3.0, 2.8), 300, (0.75, 0.85, 1.0)),
            'rim': ((-2.0, 3.2, 4.8), 650, (0.60, 0.80, 1.0)),
            'practical': ((1.9, 0.7, 3.5), 200, WARM[:3]),
            'world': (0.02, 0.025, 0.03), 'cam': (0.15, -8.8, 2.85), 'look': (0.1, 0.3, 1.75)}

def build_webcam(S):
    P = S.P
    S.room(P['wood_walnut'], P['wall_cool'])
    S.window(-2.55, 2.48, 2.9, 1.9, 2.7, night=False)
    # blinds slats (morning light stripes)
    for i in range(9):
        S.box('blind_slat', (-2.55, 2.38, 1.75 + i * 0.27), (1.8, 0.03, 0.16), P['plastic_white'],
              'set', 'background', rot=(math.radians(32), 0, 0))
    # monitor background-right with code-window screen
    S.box('monitor', (1.95, 1.55, 2.05), (2.3, 0.10, 1.45), P['plastic_black'], 'set', 'background', bevel=0.03)
    S.box('monitor_screen', (1.95, 1.49, 2.05), (2.12, 0.03, 1.28), P['screen'], 'set', 'background')
    for i in range(7):
        S.box('code_line', (1.45 + (i % 3) * 0.28, 1.46, 2.52 - i * 0.15),
              (0.85 - (i % 3) * 0.22, 0.02, 0.055),
              P['led_green'] if i % 3 else P['hidden'], 'set', 'background')
    S.box('monitor_stand', (1.95, 1.60, 1.12), (0.16, 0.3, 0.5), P['steel_dark'], 'set', 'background')
    S.box('poster', (0.15, 2.47, 3.55), (1.05, 0.05, 1.35), P['paper'], 'set', 'background')
    S.sphere('poster_circle', (0.15, 2.43, 3.75), 0.30, P['hidden'], 'set', 'background', scale=(1, 0.2, 1))
    S.box('poster_bar', (0.15, 2.43, 3.18), (0.75, 0.03, 0.10), P['chip'], 'set', 'background')
    # desk
    S.box('desk_top', (0, 0.35, 0.88), (5.2, 2.2, 0.10), P['wood_oak'], 'set', 'midground', bevel=0.02)
    for dx in (-2.4, 2.4):
        S.box('desk_leg', (dx, 0.9, 0.42), (0.12, 1.4, 0.84), P['steel_dark'], 'set', 'midground')
    # keyboard foreground with key grid
    S.box('keyboard', (0.15, -0.95, 0.97), (2.5, 0.85, 0.07), P['plastic_black'], 'dressing', 'foreground',
          rot=(0, 0, math.radians(-4)), bevel=0.02)
    for r in range(4):
        for c in range(13):
            S.box('key_cap', (-0.92 + c * 0.175, -1.22 + r * 0.18, 1.03), (0.145, 0.145, 0.045),
                  P['plastic_white'] if (r * 13 + c) % 11 else P['hidden'], 'dressing', 'foreground',
                  rot=(0, 0, math.radians(-4)), bevel=0.012)
    S.sphere('mouse', (1.85, -0.95, 1.02), 0.17, P['plastic_black'], 'dressing', 'foreground', scale=(0.85, 1.25, 0.55))
    S.box('notebook', (-1.85, -0.55, 0.96), (1.05, 1.4, 0.045), P['paper'], 'dressing', 'foreground',
          rot=(0, 0, math.radians(12)), bevel=0.01)
    for i in range(6):
        S.box('note_line', (-1.85, -0.95 + i * 0.17, 0.99), (0.8, 0.03, 0.012), P['steel_dark'],
              'dressing', 'foreground', rot=(0, 0, math.radians(12)))
    S.cyl('pen', (-1.35, -0.35, 1.01), 0.028, 0.72, P['hidden'], 'dressing', 'foreground',
          rot=(math.radians(90), 0, math.radians(28)))
    # ---- webcam anchor centre on mini tripod, shell opens to sensor stack
    for i, a in enumerate((90, 210, 330)):
        rad = math.radians(a)
        S.cyl(f'tripod_leg_{i}', (-0.55 + math.cos(rad) * 0.30, 0.30 + math.sin(rad) * 0.30, 1.22),
              0.032, 0.75, P['steel_dark'], 'shell', 'midground',
              rot=(math.radians(24) * math.sin(rad), math.radians(-24) * math.cos(rad), 0))
    S.cyl('tripod_head', (-0.55, 0.30, 1.62), 0.11, 0.18, P['plastic_black'], 'shell', 'midground')
    body = S.box('webcam_body', (-0.55, 0.30, 2.02), (1.55, 0.72, 0.68), P['plastic_black'], 'shell', 'midground', bevel=0.14)
    shell_top = S.box('webcam_shell_top', (-0.55, 0.30, 2.42), (1.55, 0.72, 0.16), P['plastic_black'], 'shell', 'midground', bevel=0.07)
    # lens barrel + focus ridges + glass elements
    S.cyl('lens_barrel', (-0.55, -0.18, 2.02), 0.30, 0.42, P['steel_dark'], 'shell', 'midground', rot=(math.radians(90), 0, 0))
    for i in range(18):
        a = i / 18 * math.tau
        S.box('focus_ridge', (-0.55 + math.cos(a) * 0.315, -0.30, 2.02 + math.sin(a) * 0.315),
              (0.045, 0.20, 0.045), P['rubber'], 'shell', 'midground', rot=(0, 0, a))
    S.cyl('lens_ring_accent', (-0.55, -0.40, 2.02), 0.27, 0.05, P['hidden'], 'hidden', 'midground', rot=(math.radians(90), 0, 0))
    S.sphere('lens_glass', (-0.55, -0.42, 2.02), 0.225, P['lens'], 'internal', 'midground', scale=(1, 0.45, 1))
    S.sphere('lens_pupil', (-0.55, -0.50, 2.02), 0.10, P['chip'], 'internal', 'midground', scale=(1, 0.4, 1))
    S.sphere('lens_glint', (-0.64, -0.53, 2.13), 0.035, P['white_paint'], 'internal', 'midground')
    # mic holes + LED + logo dot
    for i in range(5):
        S.cyl('mic_hole', (-1.12 + i * 0.09, -0.075, 1.82), 0.018, 0.03, P['chip'], 'internal', 'midground',
              rot=(math.radians(90), 0, 0), verts=12)
    led = S.sphere('webcam_led', (0.02, -0.10, 2.22), 0.035, P['led_red'], 'hidden', 'midground', animated=True)
    # internal stack revealed: sensor PCB + lens elements floating in exploded view
    pcb = S.pcb_assembly(-0.55, 0.62, 2.78, w=1.25, d=0.62, board='pcb_blue')
    for i, (r, dz) in enumerate([(0.20, 0.0), (0.165, 0.16), (0.13, 0.30)]):
        el = S.cyl(f'lens_element_{i}', (-0.55, 0.05 - i * 0.02, 2.62 + dz), r * 0.62, 0.04, P['glass'],
                   'internal', 'midground', rot=(math.radians(90), 0, 0), animated=True)
        explode(el, 0, -0.18 * (i + 1), 0.10 * i)
    S.box('sensor_chip', (-0.55, 0.38, 2.52), (0.34, 0.06, 0.34), P['hidden'], 'hidden', 'midground', bevel=0.02)
    S.tube('webcam_cable', [(0.25, 0.55, 1.95), (0.95, 0.85, 1.45), (1.35, 0.55, 1.02), (1.9, 0.75, 0.95)],
           0.03, P['rubber'], 'dressing', 'midground')
    # ---- coffee cup right: ceramic, coffee surface, steam, saucer, spoon
    S.cyl('saucer', (1.55, -0.15, 0.96), 0.52, 0.055, P['ceramic'], 'dressing', 'midground')
    cup = S.cone('coffee_cup', (1.55, -0.15, 1.30), 0.34, 0.44, 0.62, P['ceramic_red'], 'shell', 'midground')
    S.cyl('coffee_surface', (1.55, -0.15, 1.585), 0.405, 0.03, P['coffee'], 'internal', 'midground')
    S.torus('crema_ring', (1.55, -0.15, 1.60), 0.30, 0.035, P['caramel'], 'internal', 'midground')
    S.sphere('crema_heart', (1.55, -0.15, 1.605), 0.11, P['caramel'], 'hidden', 'midground', scale=(1, 1, 0.18))
    S.torus('cup_handle', (2.02, -0.15, 1.32), 0.20, 0.045, P['ceramic_red'], 'shell', 'midground', rot=(0, math.radians(90), 0))
    steam = []
    for i in range(7):
        s = S.sphere(f'steam_{i}', (1.55 + math.sin(i * 1.4) * 0.13, -0.15, 1.85 + i * 0.17),
                     0.07 + i * 0.016, P['glass'], 'internal', 'midground', animated=True)
        steam.append(s)
    S.box('spoon', (1.15, -0.72, 0.96), (0.09, 0.62, 0.025), P['alu'], 'dressing', 'foreground',
          rot=(0, 0, math.radians(24)), bevel=0.01)
    S.sphere('spoon_bowl', (1.02, -0.98, 0.97), 0.10, P['alu'], 'dressing', 'foreground', scale=(0.8, 1.25, 0.25))
    for i in range(9):  # coffee beans scatter
        S.sphere('coffee_bean', (1.05 + S.rng.uniform(-0.35, 0.75), -0.75 + S.rng.uniform(-0.2, 0.25), 0.96),
                 0.045, P['chocolate'], 'dressing', 'foreground', scale=(1, 0.75, 0.6))
    S.plant(2.55, 0.95, 0.93, 0.85, 'midground')
    S.box('desk_lamp_arm', (-2.35, 0.95, 1.75), (0.07, 0.07, 1.65), P['steel_dark'], 'practical', 'background',
          rot=(0, math.radians(18), 0))
    S.cone('desk_lamp_shade', (-2.05, 0.80, 2.62), 0.34, 0.13, 0.42, P['enamel_teal'], 'practical', 'background',
           rot=(math.radians(28), 0, math.radians(-24)))
    S.sphere('desk_lamp_bulb', (-1.98, 0.68, 2.48), 0.09, P['lamp_glow'], 'practical', 'background')
    # animation
    explode(shell_top, 0, 0.55, 0.55, drot=(math.radians(-28), 0, 0))
    for i, s in enumerate(steam):
        loc = tuple(s.location)
        key(s, 1, loc, scale=(0.75, 0.75, 0.75))
        key(s, 45, (loc[0] + 0.10 * math.sin(i), loc[1], loc[2] + 0.16), scale=(1.1, 1.1, 1.1))
        key(s, FRAME_END, (loc[0], loc[1], loc[2] + 0.30), scale=(1.35, 1.35, 1.35))
    pulse_material(P['hidden'])
    return {'key': ((-3.9, -3.2, 5.0), 900, (1.0, 0.92, 0.80)),
            'fill': ((4.2, -3.0, 2.6), 280, (0.78, 0.86, 1.0)),
            'rim': ((1.8, 3.4, 4.8), 700, (0.65, 0.80, 1.0)),
            'practical': ((-1.98, 0.55, 2.5), 160, WARM[:3]),
            'world': (0.025, 0.03, 0.04), 'cam': (0, -8.6, 2.8), 'look': (0, 0.25, 1.80)}

def build_qr(S):
    P = S.P
    # factory: concrete floor + painted lines, big windows, gantry scanner, car
    S.box('factory_floor', (0, 0.4, -0.06), (17, 13, 0.12), P['concrete'], 'set', 'background', bevel=0)
    S.box('back_wall', (0, 3.4, 3.4), (17, 0.25, 8.6), P['wall_cool'], 'set', 'background', bevel=0)
    for i in range(4):
        S.window(-4.5 + i * 3.0, 3.24, 4.35, 2.3, 2.2, night=False)
    for dx in (-2.6, 2.6):
        S.box('floor_line', (dx, -0.6, 0.012), (0.16, 7.5, 0.025), P['yellow_paint'], 'set', 'midground')
    S.box('floor_line_h', (0, -2.9, 0.012), (5.4, 0.16, 0.025), P['yellow_paint'], 'set', 'foreground')
    # hanging factory lights (practicals)
    for dx in (-2.8, 0, 2.8):
        S.cyl('hang_cord', (dx, 1.4, 5.6), 0.02, 1.8, P['rubber'], 'practical', 'background')
        S.cone('hang_shade', (dx, 1.4, 4.62), 0.52, 0.15, 0.48, P['steel_dark'], 'practical', 'background')
        S.sphere('hang_bulb', (dx, 1.4, 4.42), 0.12, P['lamp_glow'], 'practical', 'background')
    # crates + barrels background
    for i, (x, z, s) in enumerate([(-3.6, 0.45, 0.9), (-3.5, 1.32, 0.8), (3.7, 0.5, 1.0), (3.55, 1.45, 0.85)]):
        S.box(f'crate_{i}', (x, 2.15, z), (s, s, s), P['cardboard'] if i % 2 else P['wood_oak'],
              'dressing', 'background', rot=(0, 0, math.radians(S.rng.uniform(-7, 7))), bevel=0.02)
        S.box(f'crate_label_{i}', (x, 2.15 - s/2 - 0.015, z), (s * 0.42, 0.02, s * 0.42), P['white_paint'], 'dressing', 'background')
    for i, x in enumerate((-2.75, 2.85)):
        S.cyl(f'barrel_{i}', (x, 2.3, 0.55), 0.36, 1.1, P['enamel_teal'] if i else P['steel_dark'], 'dressing', 'background')
        for dz in (-0.32, 0.0, 0.32):
            S.torus(f'barrel_rib_{i}', (x, 2.3, 0.55 + dz), 0.365, 0.02, P['alu'], 'dressing', 'background')
    # conveyor right with QR-labelled part
    S.box('conveyor_bed', (3.15, -0.55, 0.82), (1.15, 3.4, 0.14), P['steel_dark'], 'set', 'midground', bevel=0.02)
    for i in range(7):
        S.cyl('conveyor_roller', (3.15, -2.0 + i * 0.48, 0.93), 0.085, 1.0, P['alu'], 'set', 'midground',
              rot=(0, math.radians(90), 0), animated=True)
    for dx, dy in [(2.7, -2.0), (3.6, -2.0), (2.7, 0.9), (3.6, 0.9)]:
        S.cyl('conveyor_leg', (dx, dy, 0.4), 0.05, 0.8, P['steel_dark'], 'set', 'midground')
    part = S.box('engine_part', (3.15, -1.15, 1.28), (0.72, 0.72, 0.55), P['alu'], 'internal', 'midground', bevel=0.04, animated=True)
    # ---- car anchor centre-left, hood open, QR plate on door
    car = []
    car.append(S.box('car_body', (-0.55, 0.35, 0.78), (3.9, 1.65, 0.72), P['car_paint'], 'shell', 'midground', bevel=0.16))
    car.append(S.box('car_cabin', (-0.75, 0.38, 1.48), (2.05, 1.45, 0.72), P['glass_dark'], 'shell', 'midground', bevel=0.18))
    car.append(S.box('car_roof', (-0.75, 0.38, 1.88), (1.95, 1.38, 0.10), P['car_paint'], 'shell', 'midground', bevel=0.05))
    for dx in (-1.55, 0.05):  # pillars
        S.box('car_pillar', (dx, -0.32, 1.48), (0.12, 0.08, 0.72), P['car_paint'], 'shell', 'midground')
    S.box('car_grille', (1.42, -0.05, 0.72), (0.08, 1.15, 0.34), P['plastic_black'], 'shell', 'midground', bevel=0.03)
    for dy in (-0.55, 0.75):
        S.box('headlight', (1.40, dy - 0.18, 0.92), (0.07, 0.42, 0.20), P['lamp_glow'], 'internal', 'midground', bevel=0.03)
    S.box('car_bumper', (1.45, 0.35, 0.42), (0.18, 1.7, 0.30), P['plastic_black'], 'shell', 'midground', bevel=0.06)
    S.box('car_skirt', (-0.55, -0.50, 0.40), (3.7, 0.08, 0.28), P['plastic_black'], 'shell', 'midground', bevel=0.03)
    wheels = []
    for dx in (-1.85, 0.85):
        w = S.cyl(f'wheel_{dx}', (dx, -0.52, 0.42), 0.42, 0.30, P['rubber'], 'shell', 'midground',
                  rot=(math.radians(90), 0, 0), animated=True)
        wheels.append(w)
        S.cyl('hubcap', (dx, -0.69, 0.42), 0.24, 0.05, P['alu'], 'shell', 'midground', rot=(math.radians(90), 0, 0))
        for i in range(5):
            a = i / 5 * math.tau
            S.box('wheel_spoke', (dx + math.cos(a) * 0.13, -0.72, 0.42 + math.sin(a) * 0.13),
                  (0.20, 0.03, 0.07), P['steel_dark'], 'shell', 'midground', rot=(0, 0, a))
    S.box('door_handle', (-0.15, -0.52, 1.02), (0.34, 0.05, 0.07), P['alu'], 'shell', 'midground', bevel=0.02)
    S.box('mirror', (0.32, -0.62, 1.42), (0.30, 0.10, 0.20), P['car_paint'], 'shell', 'midground', bevel=0.04)
    # QR plate on door: white plate + deterministic module pattern + finders
    S.box('qr_plate', (-1.05, -0.53, 0.82), (0.95, 0.035, 0.95), P['white_paint'], 'hidden', 'midground', bevel=0.015)
    rng = random.Random(20261219)
    n = 13; cell = 0.80 / n
    def finder(cx, cz):
        S.box('qr_finder', (cx, -0.565, cz), (cell * 3, 0.02, cell * 3), P['chip'], 'hidden', 'midground')
        S.box('qr_finder_w', (cx, -0.578, cz), (cell * 2, 0.02, cell * 2), P['white_paint'], 'hidden', 'midground')
        S.box('qr_finder_c', (cx, -0.590, cz), (cell, 0.02, cell), P['hidden'], 'hidden', 'midground')
    for i in range(n):
        for j in range(n):
            if (i < 4 and j < 4) or (i > n - 5 and j < 4) or (i < 4 and j > n - 5):
                continue
            if rng.random() < 0.46:
                S.box('qr_module', (-1.05 - 0.40 + (i + 0.5) * cell, -0.56,
                                    0.82 - 0.40 + (j + 0.5) * cell),
                      (cell * 0.92, 0.02, cell * 0.92), P['chip'], 'hidden', 'midground')
    finder(-1.05 - 0.40 + 1.5 * cell, 0.82 + 0.40 - 1.5 * cell)
    finder(-1.05 + 0.40 - 1.5 * cell, 0.82 + 0.40 - 1.5 * cell)
    finder(-1.05 - 0.40 + 1.5 * cell, 0.82 - 0.40 + 1.5 * cell)
    # hood open revealing engine anatomy
    hood = S.box('car_hood', (1.05, 0.35, 1.62), (1.35, 1.5, 0.09), P['car_paint'], 'shell', 'midground',
                 rot=(0, math.radians(-38), 0), bevel=0.04, animated=True)
    S.box('engine_block', (0.95, 0.35, 1.02), (0.95, 1.05, 0.42), P['steel_dark'], 'internal', 'midground', bevel=0.04)
    for i in range(4):
        S.cyl('engine_cyl', (0.68 + i * 0.19, 0.35, 1.30), 0.075, 0.16, P['alu'], 'internal', 'midground', verts=20)
    S.box('battery', (1.28, -0.05, 1.10), (0.34, 0.42, 0.30), P['hidden'], 'hidden', 'midground', bevel=0.02)
    S.tube('engine_hose', [(0.65, 0.1, 1.25), (0.95, -0.15, 1.35), (1.28, -0.05, 1.28)], 0.045, P['rubber'], 'internal', 'midground')
    # ---- scanner gantry overhead + beam to QR plate
    for dx in (-2.45, 1.55):
        S.box('gantry_post', (dx, 0.9, 1.9), (0.22, 0.22, 3.8), P['yellow_paint'], 'set', 'background', bevel=0.02)
        S.box('gantry_foot', (dx, 0.9, 0.10), (0.7, 0.7, 0.2), P['steel_dark'], 'set', 'background', bevel=0.02)
    S.box('gantry_beam', (-0.45, 0.9, 3.85), (4.35, 0.26, 0.30), P['yellow_paint'], 'set', 'background', bevel=0.02)
    scanner = S.box('scanner_head', (-1.05, 0.55, 3.42), (0.85, 0.70, 0.55), P['plastic_black'], 'shell', 'midground', bevel=0.06, animated=True)
    S.cyl('scanner_lens', (-1.05, 0.30, 3.12), 0.17, 0.16, P['lens'], 'internal', 'midground')
    S.torus('scanner_ring', (-1.05, 0.30, 3.03), 0.20, 0.03, P['led_red'], 'hidden', 'midground')
    beam = S.cone('scanner_beam', (-1.05, -0.05, 2.02), 0.44, 0.08, 2.25, P['beam'], 'hidden', 'midground',
                  rot=(math.radians(-14), 0, 0), animated=True)
    scanline = S.box('scan_line', (-1.05, -0.60, 1.18), (0.92, 0.025, 0.045), P['led_red'], 'hidden', 'midground', animated=True)
    # robotic arm left background
    S.cyl('robot_base', (-3.15, 0.55, 0.45), 0.42, 0.9, P['yellow_paint'], 'set', 'background')
    S.cyl('robot_arm1', (-3.05, 0.55, 1.55), 0.16, 1.5, P['yellow_paint'], 'set', 'background', rot=(0, math.radians(22), 0))
    S.sphere('robot_joint', (-2.78, 0.55, 2.25), 0.24, P['steel_dark'], 'set', 'background')
    S.cyl('robot_arm2', (-2.35, 0.55, 2.55), 0.13, 1.15, P['yellow_paint'], 'set', 'background', rot=(0, math.radians(62), 0))
    S.box('robot_gripper', (-1.92, 0.55, 2.78), (0.34, 0.3, 0.3), P['steel_dark'], 'set', 'background', bevel=0.03)
    # foreground traffic cone + toolbox
    S.cone('traffic_cone', (2.35, -2.35, 0.42), 0.34, 0.07, 0.84, P['hidden'], 'dressing', 'foreground')
    S.cyl('cone_stripe', (2.35, -2.35, 0.48), 0.235, 0.16, P['white_paint'], 'dressing', 'foreground')
    S.box('toolbox', (-2.7, -2.2, 0.28), (1.05, 0.55, 0.52), P['ceramic_red'], 'dressing', 'foreground',
          rot=(0, 0, math.radians(14)), bevel=0.03)
    S.torus('toolbox_handle', (-2.7, -2.2, 0.62), 0.26, 0.035, P['steel_dark'], 'dressing', 'foreground',
            rot=(0, 0, math.radians(14)))
    # animation: scanner sweep + scanline travel + conveyor part + hood settle
    key(scanner, 1, loc=(-1.45, 0.55, 3.42)); key(scanner, 45, loc=(-1.05, 0.55, 3.42)); key(scanner, FRAME_END, loc=(-0.70, 0.55, 3.42))
    key(scanline, 1, loc=(-1.05, -0.60, 1.22)); key(scanline, 45, loc=(-1.05, -0.60, 0.82)); key(scanline, FRAME_END, loc=(-1.05, -0.60, 0.46))
    key(part, 1, loc=(3.15, -1.75, 1.28)); key(part, FRAME_END, loc=(3.15, -0.45, 1.28))
    pulse_material(P['hidden'])
    return {'key': ((4.0, -3.8, 5.6), 1050, (1.0, 0.93, 0.82)),
            'fill': ((-4.6, -3.2, 3.0), 320, (0.78, 0.86, 1.0)),
            'rim': ((-1.0, 3.8, 5.2), 750, (0.65, 0.82, 1.0)),
            'practical': ((0, 1.2, 4.4), 220, WARM[:3]),
            'world': (0.03, 0.035, 0.045), 'cam': (-0.2, -9.2, 2.9), 'look': (-0.2, 0.3, 1.55)}

BUILDERS = {'router': build_router, 'gps': build_gps, 'radar': build_radar,
            'webcam': build_webcam, 'qr': build_qr}

# ---------------------------------------------------------------- rig/render
def add_light(name, loc, energy, color, kind='AREA', size=3.0, target=(0, 0.3, 1.6)):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy; ld.color = color
    if kind == 'AREA':
        ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size * 0.7
    if kind == 'POINT':
        ld.shadow_soft_size = 0.35
    o = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(o)
    o.location = loc
    direction = Vector(target) - Vector(loc)
    o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return o

def setup_scene(anchor, width, height, samples, raytracing=True):
    global _SCENE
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
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = False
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
    if hasattr(ee, 'shadow_ray_count'):
        ee.shadow_ray_count = 2
    # colour management: AgX + headroom for finish.py grade/vignette/grain
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -0.55
    scene.view_settings.gamma = 1.0
    S = Scene(anchor)
    _SCENE = S
    rig = BUILDERS[anchor](S)
    world = bpy.data.worlds.new('world'); scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = rig['world'] + (1,)
    bg.inputs[1].default_value = 0.32
    add_light('key', rig['key'][0], rig['key'][1] * 0.42, rig['key'][2], 'AREA', 3.4, rig['look'])
    add_light('fill', rig['fill'][0], rig['fill'][1] * 0.5, rig['fill'][2], 'AREA', 4.2, rig['look'])
    add_light('rim', rig['rim'][0], rig['rim'][1] * 0.65, rig['rim'][2], 'AREA', 2.6, rig['look'])
    add_light('practical', rig['practical'][0], rig['practical'][1], rig['practical'][2], 'POINT', target=rig['look'])
    # camera with parallax dolly: focal locked on anchor, fg/bg slide
    cam_data = bpy.data.cameras.new('cam'); cam_data.lens = 52
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = (Vector(rig['cam']) - Vector(rig['look'])).length
    cam_data.dof.aperture_fstop = 5.6
    cam = bpy.data.objects.new('cam', cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    look = Vector(rig['look']) + Vector((0, 0, 0.32))
    for frame, dx, dy in [(1, -0.45, 0.35), (45, 0.0, 0.0), (FRAME_END, 0.45, -0.25)]:
        cam.location = (rig['cam'][0] + dx, rig['cam'][1] + dy, rig['cam'][2] + 0.32 + dx * 0.12)
        cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.keyframe_insert('location', frame=frame)
        cam.keyframe_insert('rotation_euler', frame=frame)
    return S, rig

def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--anchor', required=True, choices=sorted(BUILDERS))
    ap.add_argument('--out', required=True)
    ap.add_argument('--frames', default='1,45')
    ap.add_argument('--width', type=int, default=1080)
    ap.add_argument('--height', type=int, default=1920)
    ap.add_argument('--samples', type=int, default=64)
    ap.add_argument('--save-blend', action='store_true')
    ap.add_argument('--no-raytracing', action='store_true')
    args = ap.parse_args(argv)
    # Blender resolves relative render paths against the .blend dir
    # (none here -> C:\), so --out must be absolute before any render.
    args.out = os.path.abspath(args.out)
    os.makedirs(args.out, exist_ok=True)
    t0 = time.time()
    S, rig = setup_scene(args.anchor, args.width, args.height, args.samples, not args.no_raytracing)
    build_s = time.time() - t0
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, f'{args.anchor}.blend'))
    renders = []
    for frame in [int(f) for f in args.frames.split(',') if f.strip()]:
        bpy.context.scene.frame_set(frame)
        path = os.path.join(args.out, f'{args.anchor}_f{frame:03d}.png')
        bpy.context.scene.render.filepath = path
        t = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t
        renders.append({'frame': frame, 'file': os.path.basename(path),
                        'render_seconds': round(dt, 3),
                        'bytes': os.path.getsize(path) if os.path.exists(path) else 0})
        print(f'RENDER {args.anchor} f{frame} {dt:.2f}s -> {path}', flush=True)
    layers = {}
    roles = {}
    for p in S.parts:
        layers[p['layer']] = layers.get(p['layer'], 0) + 1
        roles[p['role']] = roles.get(p['role'], 0) + 1
    manifest = {
        'anchor': args.anchor, 'engine': bpy.context.scene.render.engine,
        'blender_version': bpy.app.version_string,
        'resolution': [args.width, args.height], 'samples': args.samples, 'raytracing': not args.no_raytracing,
        'fps': FPS, 'frame_range': [1, FRAME_END],
        'build_seconds': round(build_s, 3), 'renders': renders,
        'object_count': len(S.parts), 'material_count': len(_MATS),
        'layers': layers, 'roles': roles,
        'animated_count': sum(1 for p in S.parts if p['animated']),
        'internal_parts': roles.get('internal', 0),
        'hidden_parts': roles.get('hidden', 0),
        'accent': '#d9822b', 'grade': 'AgX Medium High Contrast exposure +0.15; '
        'vignette/grain/final grade left to finish.py',
        'assets': '100% procedural (node materials + primitive geometry), no external files',
        'parts': S.parts,
    }
    with open(os.path.join(args.out, f'{args.anchor}_manifest.json'), 'w', encoding='utf-8') as fh:
        json.dump(manifest, fh, indent=1)
    print('MANIFEST', json.dumps({k: manifest[k] for k in
          ('anchor', 'object_count', 'material_count', 'layers', 'roles',
           'animated_count', 'build_seconds', 'renders')}), flush=True)

if __name__ == '__main__':
    main()
