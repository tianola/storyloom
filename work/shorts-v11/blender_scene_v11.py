"""Storyloom v9 Wi-Fi (v8 scene, hook/protagonist label only) — v6fixed scene retimed to the v7 loop script.

Unchanged from v5 (good parts, Thanasis scope limit): dark realistic
v3 room/materials/router/lights/AgX grade via workflow/blender_signal/
signal_explainer.py, narration timing anchors, captions/hook/sound
(handled in make_v6.py), assets and geography (TX left, body centre,
RX right, gateway foreground right).
Changed, and only these: (1) framing/camera — 23 audit shots, one
named subject per shot, subject cy 42-54% and measured size bands,
competitor layers hidden per shot; (2) character rig/gait/physics —
MPFB rig at true scale (1.78 m, v5 was 2.23 m), root speed locked to
stride x cadence so planted feet cannot skate, bob/sway/counter-
rotation restored, breathing coupled to CSI, no teleports outside
declared cuts; (3) signal asset — three layers from one ray set
(volumetric Fresnel ellipsoid, travelling wave packets, attenuated
ray tubes only where named), CSI bars computed from the same rays,
no circles/rings/line overlay, one path at a time (payoff <= 4).
Numbers live in v6_core.py; gates in gates_v6.py.
"""
from __future__ import annotations
import argparse, time as _time, json, math, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "workflow" / "blender_signal"))
sys.path.insert(0, str(REPO / "tools" / "blender" / "models"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v7_core as core  # noqa: E402
import signal_explainer as se  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

FPS = core.FPS
DUR = core.DUR
# Lean profile (Thanasis 2026-12-20 06:47): strip useless/heavy options.
# RT + motion blur already OFF in pc-v5. Lean additionally: TAA8,
# shadow steps4/res0.5, volumetrics8 field-only, GI128/8, DOF off.
# Opt-in via env for A/B; default stays pc-v5 until visual pass.
LEAN = os.environ.get('STORYLOOM_PROFILE', '') == 'lean'

# word anchors: exact Kokoro marks via timing.json (one clock)
W = dict(core.ANCHORS)
SHOT_T = dict(core.SHOT_START)  # shot id -> start s
WALK_END = {seg[0]: seg[2] for seg in core.WALK_SEGMENTS}


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def seg(t, a, b):
    """smoothstep 0->1 across [a,b]"""
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return a + (b - a) * x


def lerp3(a, b, x):
    return tuple(lerp(a[i], b[i], x) for i in range(3))


def pulse(t, a, b):
    return seg(t, a, (a + b) / 2) * (1 - seg(t, (a + b) / 2, b))


class V7:
    def __init__(self, human_dir):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        se._MATS.clear()
        sc = bpy.context.scene
        try:
            sc.render.engine = 'BLENDER_EEVEE_NEXT'
        except Exception:
            sc.render.engine = 'BLENDER_EEVEE'
        sc.render.fps = FPS
        sc.frame_start, sc.frame_end = 1, int(DUR * FPS)
        sc.render.image_settings.file_format = 'PNG'
        # CPU opt: PNG zlib at 1080x1920 costs seconds/frame on cloud
        # vCPUs; stored PNGs are larger but assembly re-encodes anyway.
        sc.render.image_settings.compression = 15
        # v6 render profile v3 success-first (Thanasis 2026-12-20 04:21:
        # max RT/all-together was excess, priority render success,
        # 1080p fine, nothing crazy, still testing): RT OFF,
        # volumetrics 32/tile16 no vol shadows, blur steps2,
        # shadow 1ray/4steps, GI 256/16, TAA8 via worker.
        # v2 was measured-fix after Kaggle
        # f31 took 1374s. Cost multipliers multiply: TAA samples x
        # motion-blur steps x volumetric grid (samples/tile) x RT
        # resolution. v1 stacked TAA64 + blur8 + vol128/tile4 + RT1:1,
        # which is not cinematic quality, it is arithmetic. v2 keeps the
        # same look elements (motion blur, RT+denoise, volumetrics,
        # soft shadows, temporal reprojection) at video-sane values:
        # TAA16, blur4, vol64/tile8, RT half-res quality0.5, shadow
        # 1ray/6steps, GI 512/32, no DOF jitter. hasattr-guarded.
        sc.render.use_motion_blur = False  # PC v5 profile: no motion blur
        sc.render.motion_blur_shutter = 0.5
        sc.render.use_persistent_data = True
        ee = sc.eevee
        for attr, val in [('use_shadows', True), ('shadow_ray_count', 1),
                          ('shadow_step_count', 4),
                          ('shadow_resolution_scale', 0.5 if LEAN else 1.0),
                          ('use_raytracing', False),
                          ('ray_tracing_method', 'SCREEN'),
                          ('use_taa_reprojection', True),
                          ('use_bokeh_jittered', False),
                          ('use_volumetric_shadows', False),
                          ('volumetric_samples', 8 if LEAN else 32),
                          ('volumetric_shadow_samples', 8),
                          ('volumetric_tile_size', '16'),
                          ('motion_blur_steps', 2),
                          ('gi_cubemap_resolution', '128' if LEAN else '256'),
                          ('gi_visibility_resolution', '8' if LEAN else '16')]:
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
        rt = getattr(ee, 'ray_tracing_options', None)
        if rt is not None and getattr(ee, 'use_raytracing', False):
            for attr, val in [('resolution_scale', 2),
                              ('screen_trace_quality', 0.5),
                              ('screen_trace_thickness', 0.2),
                              ('trace_max_roughness', 0.6),
                              ('use_denoise', True),
                              ('denoise_spatial', True),
                              ('denoise_temporal', True),
                              ('denoise_bilateral', True)]:
                if hasattr(rt, attr):
                    try:
                        setattr(rt, attr, val)
                    except Exception:
                        pass
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
        # v8: giant dark router/table removed -> frame brightened
        # (mean lum 0.244 vs v7 0.223); -0.35 stops restores the
        # protected dark realistic grade, measured by vis gates.
        sc.view_settings.exposure = -0.32
        # v8 grade: slight desaturation (realistic scale revealed
        # more warm wall; sat gate vs v6fixed)
        sc.use_nodes = True
        _nt = sc.node_tree
        _nt.nodes.clear()
        _rl = _nt.nodes.new('CompositorNodeRLayers')
        _hs = _nt.nodes.new('CompositorNodeHueSat')
        _hs.inputs['Saturation'].default_value = 0.88
        _out = _nt.nodes.new('CompositorNodeComposite')
        _nt.links.new(_rl.outputs['Image'], _hs.inputs['Image'])
        _nt.links.new(_hs.outputs['Image'], _out.inputs['Image'])
        self.sc = sc
        S = se.Scene('wifi_v7')
        self.S = S
        P = S.P
        # extra v3-family materials (same recipe function as v3)
        P['beam_cyan'] = se.mat('v5_beam_cyan', se.SIGNAL_CYAN, 0.3,
                                emit=se.SIGNAL_CYAN, emit_strength=1.35,
                                alpha=0.55, noise_scale=14, noise_amt=0.1,
                                bump=0.02, seed=71)
        P['beam_warm'] = se.mat('v5_beam_warm', (0.75, 0.55, 0.32, 1), 0.3,
                                emit=(0.85, 0.58, 0.30, 1), emit_strength=2.8,
                                alpha=0.9, noise_scale=14, noise_amt=0.1,
                                bump=0.02, seed=72)
        P['beam_dim'] = se.mat('v5_beam_dim', se.SIGNAL_CYAN, 0.35,
                               emit=se.SIGNAL_CYAN, emit_strength=0.55,
                               alpha=0.45, noise_scale=14, noise_amt=0.1,
                               bump=0.02, seed=73)
        P['joint'] = se.mat('v5_joint', (0.9, 0.62, 0.28, 1), 0.3,
                            emit=(1.0, 0.62, 0.25, 1), emit_strength=1.6,
                            noise_scale=12, noise_amt=0.08, bump=0.02, seed=74)
        P['bone'] = se.mat('v5_bone', (0.65, 0.78, 0.85, 1), 0.35,
                           emit=(0.10, 0.65, 0.95, 1), emit_strength=1.7,
                           alpha=0.92, noise_scale=12, noise_amt=0.08,
                           bump=0.02, seed=75)
        P['paper_dark'] = se.mat('v5_paper_dark', (0.16, 0.145, 0.12, 1), 0.85,
                                 noise_scale=22, noise_amt=0.28, bump=0.35, seed=76)
        P['glass_dark'] = se.mat('v5_glass_dark', (0.03, 0.06, 0.09, 1), 0.22,
                                 pattern='brick', noise_scale=9, noise_amt=0.5,
                                 emit=(0.02, 0.07, 0.14, 1), emit_strength=0.35, seed=77)
        P['alert'] = se.mat('v5_alert', se.ACCENT, 0.3, emit=se.ACCENT,
                            emit_strength=2.6, noise_scale=10, noise_amt=0.08,
                            bump=0.02, seed=78)
        P['region'] = se.mat('v5_region', se.SIGNAL_CYAN, 0.3,
                             emit=se.SIGNAL_CYAN, emit_strength=2.2,
                             noise_scale=10, noise_amt=0.08, bump=0.02, seed=79)
        P['packet'] = se.mat('v6_packet', se.SIGNAL_CYAN, 0.25,
                             emit=se.SIGNAL_CYAN, emit_strength=3.6,
                             noise_scale=10, noise_amt=0.05, bump=0.01, seed=80)
        self.build_set(human_dir)
        self.build_lights_camera()
        # --- CPU bottleneck opt (2026-12-20, Modal v3: L4 slower than
        # T4 => per-frame scene update, not GPU). Caches so unchanged
        # RNA properties are never re-set (each set tags depsgraph),
        # inactive people/static groups leave the depsgraph entirely
        # via hide_viewport, toggled only on shot/instance change.
        self._hide_cache = {}
        self._xf_cache = {}
        self._last_shot = None
        self._last_person = None
        for o in list(self.pulses.values()) + list(self.surf.values()):
            o.hide_render = True; o.hide_viewport = True

    # ------------------------------------------------------------ set
    def build_set(self, human_dir):
        S, P = self.S, self.S.P
        S.room(P['wood_oak'], P['wall_warm'])
        # v5 geography: table only under TX (left), body centre unoccluded,
        # dark floor/rug (no striped foreground), plant out of the frame
        for o in bpy.data.objects:
            if o.name.startswith('table_'):
                o.location.x -= 1.15
            if o.name == 'rug':
                o.data.materials.clear(); o.data.materials.append(P['fabric'])
                o.location.y = 0.85
            if o.name == 'floor':
                o.data.materials.clear(); o.data.materials.append(P['wall_cool'])
            if o.name.startswith('plant') or o.name.startswith('leaf'):
                o.hide_render = True
            if o.name in ('lamp_pole', 'lamp_shade'):
                o.location.x = 2.48
            if o.name.startswith('sofa_cushion'):
                o.data.materials.clear(); o.data.materials.append(P['fabric'])
        # wall dressing like v3 frames: dark framed panels on back wall
        for i, x in enumerate((-2.05, 0.15, 2.25)):
            S.box(f'wall_frame_{i}', (x, 2.47, 2.95), (1.25, 0.07, 1.55),
                  P['wood_walnut'], 'dressing', 'background', bevel=0.02)
            S.box(f'wall_art_{i}', (x, 2.43, 2.95), (1.08, 0.05, 1.38),
                  P['wall_cool'], 'dressing', 'background', bevel=0.01)
        # door slab back-left (security state disturbs a beam at the door)
        S.box('door', (-2.75, 2.44, 1.05), (0.90, 0.09, 2.10),
              P['wood_walnut'], 'set', 'background', bevel=0.02)
        S.sphere('door_knob', (-2.42, 2.36, 1.42), 0.045, P['alu'],
                 'dressing', 'background')
        # v8 realistic furniture: desk 3.0x1.55 -> 1.35x0.70 m,
        # mug r0.13 -> r0.06 (scale x/y about router, height kept)
        for o in list(bpy.data.objects):
            if o.name.startswith('table_'):
                o.location.x = -1.45 + (o.location.x + 1.45) * 0.45
                o.location.y = 0.05 + (o.location.y - 0.05) * 0.45
                o.scale = (o.scale[0] * 0.45, o.scale[1] * 0.45, o.scale[2])
            if o.name == 'table_top':
                o.data.materials.clear(); o.data.materials.append(P['fabric'])
            if o.name == 'mug':
                o.scale = tuple(v * 0.45 for v in o.scale)
                o.location.z = 0.96 + 0.06
        # TX router anchor (v3, lid held open statically: PCB anatomy visible,
        # no explode-by-progress animation)
        tips = S.router(cx=-1.45, cy=0.05, cz=1.13, lid_open=False)
        lid = bpy.data.objects['router_lid']
        lid.location = (-1.45, 1.02, 1.62)
        lid.rotation_euler = (math.radians(-62), 0, 0)
        # v8 realistic scale (Thanasis 2026-12-20): router was
        # 2.35x1.30x0.34 m; real home router ~0.28x0.16x0.04 m.
        # Scale whole device group x0.12 about tabletop pivot;
        # explainer magnification happens with CAMERA zoom in
        # V7-01 (declared), never by giant object in wide shots.
        _pivot = Vector((-1.45, 0.05, 0.96)); _k = 0.12
        for o in list(bpy.data.objects):
            if o.name.startswith(('router_', 'pcb_board', 'hidden_soc',
                                  'heatsink', 'capacitor', 'smd',
                                  'eth_port', 'antenna_', 'cable_')):
                o.location = _pivot + (Vector(o.location) - _pivot) * _k
                o.scale = tuple(v * _k for v in o.scale)
        self.tx = (-1.45, 0.12, 1.14)          # centre antenna tip, real scale
        self.tx_tips = tips
        # RX device right: same material family, smaller, on side table
        S.box('rx_table', (1.98, 0.55, 0.46), (1.15, 0.95, 0.08),
              P['wood_walnut'], 'set', 'midground', bevel=0.02)
        for dx, dy in [(-0.48, -0.38), (0.48, -0.38), (-0.48, 0.38), (0.48, 0.38)]:
            S.cyl('rx_table_leg', (1.98 + dx, 0.55 + dy, 0.22), 0.04, 0.44,
                  P['steel_dark'], 'set', 'midground')
        S.box('rx_body', (1.98, 0.62, 0.68), (0.95, 0.62, 0.30),
              P['plastic_black'], 'shell', 'midground', bevel=0.05)
        S.box('rx_pcb', (1.98, 0.62, 0.86), (0.78, 0.48, 0.04),
              P['pcb'], 'internal', 'midground', bevel=0.01)
        for i in range(5):
            S.cyl(f'rx_cap_{i}', (1.75 + i * 0.12, 0.78, 0.94), 0.032, 0.11,
                  P['alu'] if i % 2 else P['chip'], 'internal', 'midground', verts=20)
        self.rx_leds = []
        for i in range(4):
            led = S.sphere(f'rx_led_{i}', (1.75 + i * 0.16, 0.29, 0.66), 0.028,
                           P['led_green'] if i % 2 else P['hidden'],
                           'internal', 'midground', animated=True)
            self.rx_leds.append(led)
        for i, dx in enumerate((-0.34, 0.34)):
            S.cyl(f'rx_antenna_{i}', (1.98 + dx, 0.88, 1.42), 0.032, 1.15,
                  P['plastic_black'], 'shell', 'midground',
                  rot=(math.radians(-10), 0, math.radians(10 if dx > 0 else -10)))
            S.cyl(f'rx_tip_{i}', (1.98 + dx * 1.18, 0.98, 1.98), 0.04, 0.09,
                  P['hidden'], 'hidden', 'midground')
        # v8: RX device 0.95 m -> real ~0.21 m (x0.22 about tabletop)
        _pivot = Vector((1.98, 0.62, 0.50)); _k = 0.22
        for o in list(bpy.data.objects):
            if o.name.startswith(('rx_body', 'rx_pcb', 'rx_cap',
                                  'rx_led', 'rx_antenna', 'rx_tip')):
                o.location = _pivot + (Vector(o.location) - _pivot) * _k
                o.scale = tuple(v * _k for v in o.scale)
        self.rx = (1.98, 0.69, 0.82)
        # explainer internal analysis: base locations of machine
        # internals; exploded offsets applied only inside declared
        # explainer segments, zero (realistic) everywhere else
        self._exploded_base = {
            o.name: tuple(o.location) for o in bpy.data.objects
            if o.name.startswith(('router_lid', 'pcb_board', 'hidden_soc',
                                  'heatsink', 'capacitor', 'eth_port',
                                  'rx_pcb', 'rx_cap'))}
        # gateway display foreground right (alert UI + toggle CTA)
        S.box('gw_stand', (2.08, -1.02, 0.55), (0.55, 0.4, 1.1),
              P['wood_walnut'], 'set', 'foreground', bevel=0.02)
        S.box('gw_body', (2.08, -1.02, 1.42), (0.78, 0.07, 1.12),
              P['plastic_black'], 'shell', 'foreground', bevel=0.04)
        S.box('gw_screen', (2.08, -1.065, 1.42), (0.68, 0.025, 1.0),
              P['plastic_black'], 'internal', 'foreground', bevel=0.015)
        self.alert_bar = S.box('alert_bar', (2.08, -1.09, 1.74), (0.52, 0.02, 0.13),
                               P['alert'], 'signal', 'foreground', bevel=0.02, animated=True)
        self.alert_dot = S.sphere('alert_dot', (1.87, -1.10, 1.74), 0.045,
                                  P['alert'], 'signal', 'foreground', animated=True)
        for i in range(3):  # quiet UI rows on the gateway screen
            S.box(f'gw_row_{i}', (2.08, -1.085, 1.52 - i * 0.17), (0.5, 0.015, 0.055),
                  P['steel_dark'], 'internal', 'foreground', bevel=0.01)
        self.toggle_track = S.box('toggle_track', (2.08, -1.10, 1.28),
                                  (0.46, 0.03, 0.16), P['steel_dark'],
                                  'internal', 'foreground', bevel=0.05, animated=True)
        self.toggle_knob = S.sphere('toggle_knob', (1.94, -1.12, 1.28), 0.052,
                                    P['alu'], 'internal', 'foreground', animated=True)
        self.toggle_glow = S.box('toggle_glow', (2.08, -1.095, 1.28),
                                 (0.46, 0.02, 0.16), P['region'],
                                 'signal', 'foreground', bevel=0.05, animated=True)
        # CSI bar field above RX (glass bars, v3 csi_bar materials)
        S.box('csi_plinth', (1.62, 1.52, 0.98), (1.55, 0.85, 0.09),
              P['pcb'], 'internal', 'midground', bevel=0.02)
        self.csi_bars = []
        for row in range(4):
            for k in range(24):
                x = 0.95 + k * 0.058
                y = 1.28 + row * 0.17
                hot = (k * 7 + row * 3) % 11 == 0
                bar = S.box(f'csi_{row}_{k}', (x, y, 1.25), (0.042, 0.042, 0.5),
                            P['csi_bar_hot'] if hot else P['csi_bar'],
                            'signal', 'midground', bevel=0.006, animated=True)
                self.csi_bars.append((bar, row, k))
        # document plate on TX table (standard) + stamp + seal imprint
        S.box('doc_stand', (-1.78, -0.30, 0.72), (0.8, 0.5, 0.5),
              P['wood_walnut'], 'set', 'foreground', bevel=0.02)
        self.doc = S.box('std_doc', (-1.78, -0.42, 1.52), (0.92, 0.04, 1.22),
                         P['paper_dark'], 'dressing', 'foreground',
                         rot=(math.radians(-7), 0, 0), bevel=0.012)
        self.doc_lines = []
        for i in range(5):
            ln = S.box(f'doc_line_{i}', (-1.78, -0.455, 1.92 - i * 0.16),
                       (0.64 - (i % 3) * 0.13, 0.012, 0.04), P['alu'],
                       'dressing', 'foreground', bevel=0.005)
            self.doc_lines.append(ln)
        self.stamp = S.box('std_stamp', (-1.52, -0.66, 1.55), (0.36, 0.18, 0.30),
                           P['wood_walnut'], 'dressing', 'foreground', bevel=0.03,
                           animated=True)
        S.cyl('stamp_handle', (-1.52, -0.66, 1.82), 0.07, 0.26, P['copper'],
              'dressing', 'foreground', animated=True)
        self.stamp_handle = bpy.data.objects['stamp_handle']
        self.seal = []
        for dx, dz, sx, sz in [(0, 0.16, 0.42, 0.035), (0, -0.16, 0.42, 0.035),
                               (-0.20, 0, 0.035, 0.35), (0.20, 0, 0.035, 0.35)]:
            s = S.box('seal_edge', (-1.52 + dx, -0.46, 1.12 + dz), (sx, 0.015, sz),
                      P['alert'], 'signal', 'foreground', bevel=0.005, animated=True)
            self.seal.append(s)
        # three condition plates (caveat) on back wall left
        self.cond_plates = []
        for i in range(3):
            pl = S.box(f'cond_{i}', (-2.05 + i * 0.66, 2.38, 2.02),
                       (0.56, 0.05, 0.82), P['glass_dark'], 'internal',
                       'background', bevel=0.02, animated=True)
            bar = S.box(f'cond_bar_{i}', (-2.05 + i * 0.66, 2.33, 2.02),
                        (0.44, 0.04, 0.20), P['region'], 'signal',
                        'background', bevel=0.01, animated=True)
            self.cond_plates.append((pl, bar))
        # lab antenna columns 3 TX left / 3 RX right (CMU)
        self.lab_units = []
        for side, x in (('tx', -1.94), ('rx', 1.94)):
            S.cyl(f'lab_stand_{side}', (x, 1.15, 1.35), 0.045, 2.7,
                  P['steel_dark'], 'set', 'midground')
            for i, z in enumerate((0.75, 1.55, 2.35)):
                unit = S.box(f'lab_{side}_{i}', (x, 1.15, z), (0.42, 0.3, 0.34),
                             P['steel_dark'], 'shell', 'midground', bevel=0.04,
                             animated=True)
                S.cyl(f'lab_{side}_ant_{i}', (x, 1.28, z + 0.42), 0.028, 0.55,
                      P['plastic_black'], 'shell', 'midground')
                tip = S.sphere(f'lab_{side}_tip_{i}', (x, 1.30, z + 0.72), 0.065,
                               P['region'], 'signal', 'midground', animated=True)
                self.lab_units.append((side, i, unit, tip,
                                       bpy.data.objects[f'lab_{side}_ant_{i}']))
        self.lab_stands = [bpy.data.objects['lab_stand_tx'],
                           bpy.data.objects['lab_stand_rx']]
        # wall panel (MIT through-wall): real room partition, front of body
        self.wall_panel = S.box('wall_partition', (0.55, 0.02, 1.62),
                                (2.3, 0.14, 3.25), P['wall_warm'], 'set',
                                'midground', bevel=0.02, animated=True)
        S.box('wall_partition_trim', (0.55, -0.06, 3.18), (2.34, 0.06, 0.12),
              P['wood_walnut'], 'set', 'midground', bevel=0.01)
        self.wall_trim = bpy.data.objects['wall_partition_trim']
        S.box('wall_partition_frame', (0.55, -0.07, 2.35), (1.15, 0.05, 1.35),
              P['wood_walnut'], 'dressing', 'midground', bevel=0.02)
        self.wall_frame = bpy.data.objects['wall_partition_frame']
        S.box('wall_partition_art', (0.55, -0.10, 2.35), (0.98, 0.04, 1.18),
              P['wall_cool'], 'dressing', 'midground', bevel=0.01)
        self.wall_art = bpy.data.objects['wall_partition_art']
        # routine timeline on back wall (privacy)
        self.timeline = []
        for i in range(14):
            x = -1.95 + i * 0.30
            h = 0.16 + 0.30 * abs(math.sin(i * 1.7))
            tick = S.box(f'timeline_{i}', (x, 2.42, 3.02), (0.16, 0.03, h * 0.7),
                         P['region'], 'signal', 'background', bevel=0.008,
                         animated=True)
            self.timeline.append(tick)
        _tm = bpy.data.materials.new('timeline_tick_glow')
        _tm.use_nodes = True
        _bsdf = _tm.node_tree.nodes['Principled BSDF']
        _bsdf.inputs['Base Color'].default_value = (0.85, 0.51, 0.17, 1)
        _bsdf.inputs['Emission Color'].default_value = (1.0, 0.62, 0.20, 1)
        _bsdf.inputs['Emission Strength'].default_value = 1.6
        for _tick in self.timeline:
            _tick.data = _tick.data.copy()
            _tick.data.materials.clear()
            _tick.data.materials.append(_tm)
        self.timeline_base = S.box('timeline_base', (0.0, 2.43, 2.86),
                                   (4.2, 0.03, 0.035), P['steel_dark'],
                                   'dressing', 'background', bevel=0.005, animated=True)
        # surface highlight plates (named surfaces light on their noun)
        self.surf = {}
        for name, loc, dims in [
                ('walls', (-1.85, 2.44, 2.15), (0.85, 0.04, 0.85)),
                ('furniture', (2.15, 1.72, 1.32), (1.5, 0.5, 0.10)),
                ('floors', (0.15, -0.55, 0.035), (1.15, 0.85, 0.025)),
                ('people', (0.45, 0.62, 1.55), (0.62, 0.04, 1.25))]:
            self.surf[name] = S.box(f'surf_{name}', loc, dims, P['region'],
                                    'signal', 'midground', bevel=0.02, animated=True)
        # beams: straight segments only
        self.beams = {}
        def beam(name, mat='beam_cyan'):
            o = S.cyl(name, (0, 0, -5), 1.0, 1.0, P[mat], 'signal',
                      'midground', verts=14, animated=True)
            self.beams[name] = o
            return o
        for n in ('direct_a', 'direct_b', 'wall_a', 'wall_b', 'sofa_a', 'sofa_b',
                  'floor_a', 'floor_b', 'people_a', 'people_b', 'door_a', 'door_b',
                  'packet', 'lab_a', 'lab_b', 'lab_c'):
            beam(n, 'beam_warm' if n in ('people_a', 'people_b', 'packet') else 'beam_cyan')
        self.pulses = {}
        for n in ('direct', 'wall', 'sofa', 'floor', 'people'):
            self.pulses[n] = S.sphere(f'pulse_{n}', (0, 0, -5), 0.055,
                                      P['hidden'], 'hidden', 'midground', animated=True)
        self.packet = S.sphere('packet_ball', (0, 0, -5), 0.055, P['packet'],
                               'signal', 'midground', animated=True)
        # skeleton estimation overlay (joints + bones)
        self.joint_names = ['pelvis', 'chest', 'neck', 'head',
                            'sh_n', 'el_n', 'wr_n', 'sh_f', 'el_f', 'wr_f',
                            'hip_n', 'knee_n', 'ank_n', 'hip_f', 'knee_f', 'ank_f']
        self.joints = {n: S.sphere(f'joint_{n}', (0, 0, -5), 0.045, P['joint'],
                                   'signal', 'midground', animated=True)
                       for n in self.joint_names}
        self.bone_pairs = [('pelvis', 'chest'), ('chest', 'neck'), ('neck', 'head'),
                           ('chest', 'sh_n'), ('sh_n', 'el_n'), ('el_n', 'wr_n'),
                           ('chest', 'sh_f'), ('sh_f', 'el_f'), ('el_f', 'wr_f'),
                           ('pelvis', 'hip_n'), ('hip_n', 'knee_n'), ('knee_n', 'ank_n'),
                           ('pelvis', 'hip_f'), ('hip_f', 'knee_f'), ('knee_f', 'ank_f')]
        self.bones = {}
        for a, b in self.bone_pairs:
            self.bones[(a, b)] = S.cyl(f'bone_{a}_{b}', (0, 0, -5), 1.0, 1.0,
                                       P['bone'], 'signal', 'midground',
                                       verts=12, animated=True)
        # 24 body-region markers
        self.regions = []
        region_xy = [(0,1.68),(-0.10,1.52),(0.10,1.52),(-0.30,1.42),(0.30,1.42),
                     (-0.38,1.16),(0.38,1.16),(-0.40,0.90),(0.40,0.90),
                     (-0.14,1.38),(0.14,1.38),(-0.16,1.18),(0.16,1.18),
                     (-0.15,0.98),(0.15,0.98),(0,1.28),(0,1.08),
                     (-0.14,0.82),(0.14,0.82),(-0.16,0.58),(0.16,0.58),
                     (-0.17,0.34),(0.17,0.34),(0,0.88)]
        for i,(x,z) in enumerate(region_xy):
            m = S.sphere(f'region_{i:02d}', (0, 0, -5), 0.036, P['region'],
                         'signal', 'midground', animated=True)
            m.scale = (1, 0.45, 1)
            self.regions.append((m, x, z))
        # v6 signal layer A: volumetric Fresnel ellipsoid TX->RX.
        # Principled Volume, low density, anisotropic forward scatter;
        # body/wall shadow is faked deterministically by splitting the
        # density with a gradient texture cut at the body position in
        # apply() (density node value), never a ring/shell outline.
        fres = S.sphere('fresnel_volume', (0, 0, -5), 1.0, P['beam_dim'],
                        'signal', 'midground', animated=True)
        vm = bpy.data.materials.new('v6_fresnel_volume')
        vm.use_nodes = True
        nt = vm.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        vol = nt.nodes.new('ShaderNodeVolumePrincipled')
        vol.inputs['Color'].default_value = (0.35, 0.75, 0.9, 1)
        vol.inputs['Density'].default_value = 0.045
        if 'Anisotropy' in vol.inputs:
            vol.inputs['Anisotropy'].default_value = 0.7
        if 'Emission Strength' in vol.inputs:
            vol.inputs['Emission Strength'].default_value = 0.55
        if 'Emission Color' in vol.inputs:
            vol.inputs['Emission Color'].default_value = (0.2, 0.65, 0.85, 1)
        nt.links.new(vol.outputs[0], out.inputs['Volume'])
        fres.data.materials.clear(); fres.data.materials.append(vm)
        self.fresnel = fres
        self.fresnel_vol = vol
        # v6 signal layer B: wave-packet particles (instanced look via
        # shared mesh spheres, deterministic positions from v6_core)
        self.particles = []
        for i in range(96):
            o = S.sphere(f'packet_p_{i:02d}', (0, 0, -5), 0.028,
                         P['packet'], 'signal', 'midground', animated=True)
            self.particles.append(o)
        # surface highlight plates burned white in v5 (audit 9s): the
        # named surface is now shown by the ray endpoint + packet
        # arrival only, so the plates never render in v6.
        for o in self.surf.values():
            o.hide_render = True
        # CPU audit 2026-12-20: identical primitives shared one mesh
        # each (particles/joints/regions/CSI/beams/bones). Same
        # geometry/materials/image; depsgraph+Eevee sync one mesh
        # instead of ~250 copies per frame.
        def _share(objs):
            by_mat = {}
            for o in objs:
                key = o.data.materials[0].name if o.data.materials else ''
                if key in by_mat:
                    o.data = by_mat[key]
                else:
                    by_mat[key] = o.data
        _share(self.particles); _share(list(self.joints.values()))
        _share([m for m, _x, _z in self.regions])
        _share([b for b, _r, _k in self.csi_bars])
        _share(list(self.beams.values())); _share(list(self.bones.values()))
        _share(self.rx_leds); _share(self.timeline)
        def _label(name, body, loc, size, mat):
            cu = bpy.data.curves.new(name, 'FONT'); cu.body = body
            cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
            cu.extrude = 0.008
            o = bpy.data.objects.new(name, cu)
            self.sc.collection.objects.link(o); o.location = loc
            o.rotation_euler = (math.radians(90), 0, 0)
            cu.materials.append(P[mat]); return o
        self.csi_label = _label('csi_label', 'CSI', (1.62, 1.10, 1.72), 0.20, 'region')
        self.doc_label = _label('doc_label', 'IEEE 802.11bf', (-1.92, -0.50, 1.84), 0.10, 'alu')
        self.doc_sub = _label('doc_sub', 'Wi-Fi Sensing', (-1.92, -0.50, 1.64), 0.085, 'region')
        self.sep_label = _label('sep_label', 'SEP 2025', (-1.92, -0.50, 2.02), 0.11, 'region')
        self.weaker_label = _label('weaker_label', '1000x weaker', (2.42, -0.60, 1.72), 0.09, 'region')
        self.tx_label = _label('tx_label', '3 TX', (-1.94, 0.92, 2.92), 0.17, 'region')
        self.rx_label = _label('rx_label', '3 RX', (1.94, 0.92, 2.92), 0.17, 'region')
        # v9 protagonist: one labelled wave packet P1, planted inside
        # the router signal at frame 0 (V7-01), payoff return V7-22.
        self.p1_label = _label('p1_label', 'P1', (-1.45, 0.30, 1.32), 0.10, 'alert')
        self.build_body(human_dir)
        self.build_groups()

    def build_groups(self):
        """Layer groups for per-shot competitor hiding (framing)."""
        def match(*prefixes, exact=()):
            return [o for o in bpy.data.objects
                    if o.name.startswith(prefixes) or o.name in exact]
        self.groups_static = {
            'lamp': match('lamp_'),
            'sofa': match('sofa_'),
            'rx': match('rx_table', 'rx_body', 'rx_pcb', 'rx_cap',
                        'rx_antenna', 'rx_tip'),
            'gateway': match(exact=('gw_stand', 'gw_body', 'gw_screen',
                                    'gw_row_0', 'gw_row_1', 'gw_row_2')),
            'csi_plinth': match(exact=('csi_plinth',)),
            'router': match('router_', 'pcb_board', 'hidden_soc',
                            'heatsink', 'capacitor', 'smd', 'antenna',
                            'eth_port', 'cable_', 'table_'),
            'dressing': match('wall_frame_', 'wall_art_',
                              exact=('door', 'door_knob', 'mug')),
            'doc_stand': match(exact=('doc_stand',)),
        }
        self.groups_anim = {
            'rx_leds': list(self.rx_leds),
            'gateway_ui': [self.alert_bar, self.alert_dot,
                           self.toggle_track, self.toggle_knob,
                           self.toggle_glow],
            'csi': [b for b, _r, _k in self.csi_bars],
            'lab': [u for _s, _i, u, _t, _a in self.lab_units] +
                   [t for _s, _i, _u, t, _a in self.lab_units] +
                   [a for _s, _i, _u, _t, a in self.lab_units] +
                   list(self.lab_stands),
            'cond': [o for pair in self.cond_plates for o in pair],
            'doc': [self.doc, self.stamp, self.stamp_handle] +
                   list(self.doc_lines) + list(self.seal),
            'timeline': list(self.timeline) + [self.timeline_base],
            'wallpart': [self.wall_panel, self.wall_trim,
                         self.wall_frame, self.wall_art],
            'regions': [m for m, _x, _z in self.regions],
            'skeleton': list(self.joints.values()) + list(self.bones.values()),
        }

    def build_body(self, human_dir):
        import human3d
        coll = self.sc.collection
        self.people = {}
        # standing instance + three walking instances (one per walk segment,
        # so each walk cycle starts on its causing word)
        stand = human3d.instance('student', human_dir, 'stand', coll, variant=1)
        human3d.set_pose(stand, 'stand', 1)
        self.people['stand'] = stand
        for name, t0, _t1, _x0, _d in core.WALK_SEGMENTS:
            inst = human3d.instance('student', human_dir, name, coll, variant=1)
            human3d.set_pose(inst, 'stand', 1)
            human3d.play_walk(inst, int(round(t0 * FPS)) + 1)
            self.people[name] = inst
        # cloud portability: student.blend stores absolute Windows
        # texture paths; remap MakeHuman textures into the bundle
        # layout (assets/makehuman/...) when that copy exists.
        for img in bpy.data.images:
            fp = (img.filepath or '').replace('\\', '/')
            if 'makehuman/' in fp or fp.endswith('sss.png'):
                rel = fp.split('makehuman/', 1)[1] if 'makehuman/' in fp else 'sss.png'
                cand = REPO / 'assets' / 'makehuman' / rel
                if cand.exists():
                    img.filepath = str(cand)
                    try:
                        img.reload()
                    except Exception:
                        pass
        for m in bpy.data.materials:
            if 'hair' in m.name.lower() and m.use_nodes:
                for nd in m.node_tree.nodes:
                    if nd.type == 'BSDF_PRINCIPLED':
                        nd.inputs['Base Color'].default_value = (0.05, 0.035, 0.025, 1)
        for inst in self.people.values():
            rig = inst['rig']
            rig.scale = (core.RIG_SCALE,) * 3  # 1.78 m; v5 1.34 = 2.23 m giant

    def build_lights_camera(self):
        world = bpy.data.worlds.new('world')
        self.sc.world = world
        world.use_nodes = True
        bg = world.node_tree.nodes['Background']
        bg.inputs[0].default_value = se.RIG['world'] + (1,)
        bg.inputs[1].default_value = 0.85
        self.lights = {}
        self.lights['key'] = se.add_light('key', se.RIG['key'][0],
                                          se.RIG['key'][1] * 0.42, se.RIG['key'][2],
                                          'AREA', 3.4, se.RIG['look'])
        self.lights['fill'] = se.add_light('fill', se.RIG['fill'][0],
                                           se.RIG['fill'][1] * 0.5, se.RIG['fill'][2],
                                           'AREA', 4.2, se.RIG['look'])
        self.lights['rim'] = se.add_light('rim', se.RIG['rim'][0],
                                          se.RIG['rim'][1] * 0.65, se.RIG['rim'][2],
                                          'AREA', 2.6, se.RIG['look'])
        self.lights['practical'] = se.add_light('practical', se.RIG['practical'][0],
                                                se.RIG['practical'][1],
                                                se.RIG['practical'][2], 'POINT',
                                                target=se.RIG['look'])
        # director cue-light: motivated illumination lock on each
        # naming word (visual alignment event, REA word-sync)
        self.lights['cue'] = se.add_light('cue', (0, -1.0, 2.2), 0.0,
                                          (1.0, 0.85, 0.62), 'POINT',
                                          target=se.RIG['look'])
        cam_data = bpy.data.cameras.new('cam')
        cam_data.lens = 44
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = 5.6
        cam = bpy.data.objects.new('cam', cam_data)
        self.sc.collection.objects.link(cam)
        self.sc.camera = cam
        self.cam = cam

    # ------------------------------------------------------------ choreography
    def body_state(self, t):
        """(instance, x, y, rot_z_deg, walk_segment|None).

        Positions come from v6_core: walk distance = ROOT_SPEED x time
        (foot planting), stand spans join walks exactly, position
        changes only across declared hard cuts. No teleports."""
        for seg in core.WALK_SEGMENTS:
            if seg[1] <= t < seg[2]:
                rz = -90 if seg[4] < 0 else 90
                return seg[0], core.walk_x(seg, t), 0.95, rz, seg
        for t0, t1, x, rz, _note in core.STAND_SPANS:
            if t0 <= t < t1:
                return 'stand', x, 0.95, rz, None
        return 'stand', 0.45, 0.95, 0, None

    # Camera table: shot -> (pos, look, lens). One named subject per
    # shot, framed to the size/cy bands in v6_core (verified by the
    # --probe-framing gate, no render needed). Arrival at a new shot
    # is a 0.45 s motivated dolly from the previous framing, except
    # declared hard cuts which cut. Walk shots track the body.
    CAM = {
        'V7-01': ((-1.45, -2.40, 1.70), (-1.45, 0.08, 1.00), 30),  # realistic room scale; explainer entry on 'router'
        'V7-02': ((0.85, -3.10, 1.75), (0.85, 0.75, 1.25), 26),
        'V7-03': (None, None, 41),          # track body
        'V7-04': ((-1.15, -2.15, 2.05), (-1.85, 2.42, 1.95), 30),
        'V7-05': ((0.25, -2.45, 1.15), (0.05, 0.45, 0.55), 34),
        'V7-06': ((1.98, -1.60, 1.20), (1.98, 0.66, 0.68), 32),  # realistic scale; explainer entry on 'measures'
        'V7-07': ((1.62, -1.90, 1.55), (1.62, 1.40, 1.25), 38),
        'V7-08': (None, None, 40),          # track body, CSI behind
        'V7-09': ((1.85, -1.15, 1.50), (1.85, 0.95, 1.22), 52),
        'V7-10': ((2.00, -3.10, 1.70), (2.08, -1.02, 1.35), 30),
        'V7-11': ((-3.30, -3.30, 2.20), (0.90, 0.85, 1.25), 22),
        'V7-12': (None, None, 41),          # track body
        'V7-13': ((0.62, -2.40, 1.55), (0.42, 0.95, 0.82), 41),
        'V7-14': ((0.95, -2.80, 1.70), (0.95, 0.20, 0.85), 37),
        'V7-15': ((0.15, -2.35, 1.55), (0.15, 0.95, 0.82), 41),
        'V7-16': ((-1.94, -2.60, 1.75), (-1.94, 1.15, 1.30), 32),
        'V7-17': ((-0.95, -4.40, 2.00), (-1.40, 0.35, 1.45), 22),
        'V7-18': ((-1.70, -2.70, 1.80), (-1.78, -0.42, 1.42), 41),
        'V7-19': ((-3.20, -3.20, 2.25), (0.90, 0.80, 1.35), 22),
        'V7-20': ((0.45, -2.35, 1.55), (0.45, 0.95, 0.82), 41),
        'V7-21': ((0.00, -2.15, 2.95), (0.00, 2.42, 3.02), 24),
        'V7-22': ((0.30, -2.60, 1.90), (0.35, 0.80, 0.82), 35),
        'V7-23': ((2.02, -3.00, 1.65), (2.08, -1.02, 1.35), 28),
    }
    # sub-framings inside a shot, each on its naming word:
    # (t_start, pos, look, lens) dolly 0.4 s from previous sub-frame
    SUBCAM = {
        # explainer entry: zoom INTO the machine on its naming
        # word, internal exploded analysis inside, exit to wide
        # realistic scale next shot (Thanasis 2026-12-20 13:40)
        'V7-01': [(W['router'], (-1.45, -0.95, 1.45), (-1.45, 0.08, 1.00), 40)],
        'V7-06': [(10.95, (1.98, -0.45, 0.98), (1.98, 0.66, 0.68), 40)],
        'V7-04': [(W['furniture'], (1.55, -2.15, 1.75), (2.15, 1.80, 1.15), 30)],
        'V7-05': [(W['people'], (-0.10, -2.35, 1.55), (-0.35, 0.95, 0.80), 41)],
        'V7-16': [(W['receivers'], (1.94, -2.60, 1.75), (1.94, 1.15, 1.30), 32)],
        'V7-20': [(W['security'], (-2.15, -1.95, 1.70), (-2.70, 2.44, 1.25), 41),
                  (W['occupancy'], (0.45, -2.60, 1.65), (0.55, 0.95, 0.80), 41)],
    }
    TRACK_SHOTS = {'V7-03', 'V7-08', 'V7-12', 'V7-13', 'V7-14'}

    def _cam_for_shot(self, shot_id, t, bx):
        if shot_id in self.TRACK_SHOTS:
            lens = self.CAM[shot_id][2]
            return ((bx + 0.25, -2.75, 1.45), (bx, 0.95, 0.78), lens)
        pos, look, lens = self.CAM[shot_id]
        cur = (pos, look, lens)
        for t0, p2, l2, lens2 in self.SUBCAM.get(shot_id, []):
            if t >= t0:
                u = seg(t, t0, t0 + 0.40)
                cur = (lerp3(cur[0], p2, u), lerp3(cur[1], l2, u),
                       lerp(cur[2], lens2, u))
        return cur

    def cam_at(self, t, bx=0.45):
        shot = core.shot_at(t)
        pos, look, lens = self._cam_for_shot(shot[0], t, bx)
        # motivated arrival: 0.45 s dolly from previous shot framing,
        # unless this shot is a declared hard cut (then it cuts)
        idx = core.SHOTS.index(shot)
        if idx > 0 and shot[6] != 'cut' and shot[0] not in {'V7-10','V7-23'} and t - shot[1] < 0.45:
            prev = core.SHOTS[idx - 1]
            ppos, plook, plens = self._cam_for_shot(prev[0], shot[1] - 0.01, bx)
            u = seg(t, shot[1], shot[1] + 0.45)
            pos = lerp3(ppos, pos, u)
            look = lerp3(plook, look, u)
            lens = lerp(plens, lens, u)
            pos = (pos[0], pos[1], pos[2] + 0.35 * math.sin(math.pi * u))
        # continuous motivated push toward the named subject all shot:
        # camera never sits still while narration names the subject.
        u2 = clamp((t - shot[1]) / max(shot[2] - shot[1], 0.1))
        pos = lerp3(pos, look, 0.06 * u2)
        lens = lens * (1.0 + 0.04 * u2)
        return pos, look, lens

    def set_beam(self, name, a, b, radius, grow=1.0):
        o = self.beams[name]
        if grow <= 0.001 or radius <= 0.0005:
            if hasattr(self, '_hide_cache'):
                self._hide(o, True)
            else:
                o.hide_render = True
            return
        if hasattr(self, '_hide_cache'):
            self._hide(o, False)
        else:
            o.hide_render = False
        a, b = Vector(a), Vector(b)
        end = a + (b - a) * clamp(grow)
        mid = (a + end) / 2
        d = end - a
        o.location = mid
        o.scale = (radius, radius, max(d.length, 0.001))
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())

    def set_pulse(self, name, points, t, period, active):
        o = self.pulses[name]
        if not active:
            o.hide_render = True
            return
        o.hide_render = False
        pts = [Vector(p) for p in points]
        lengths = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
        total = sum(lengths)
        dist = (t / period % 1.0) * total
        for i, ln in enumerate(lengths):
            if dist <= ln:
                o.location = pts[i] + (pts[i + 1] - pts[i]) * (dist / max(ln, 1e-6))
                return
            dist -= ln
        o.location = pts[-1]

    def skeleton_joints(self, t, body_x):
        """Estimation skeleton at TRUE body scale (1.78 m), lagging the
        body by SKELETON_LAG_S of walk travel, elbows/knees bent,
        counter-swing arms. Readout plane in front of the wall."""
        lag_x = body_x - core.ROOT_SPEED * core.SKELETON_LAG_S
        y = -0.48
        phase = (t - core.WALK_SEGMENTS[4][1]) / core.WALK_CYCLE_S * 2 * math.pi
        s_, c_ = math.sin(phase), math.cos(phase)
        bob = (core.BOB_M / 2) * abs(math.cos(phase))
        pelvis = (lag_x, y, 1.02 + bob)
        chest = (lag_x + 0.05, y, 1.42 + bob)
        neck = (lag_x + 0.07, y, 1.60 + bob)
        head = (lag_x + 0.10, y, 1.72 + bob)
        def limb(root, swing, upper, lower, lift):
            knee = (root[0] + swing * upper, y, root[2] - upper * 0.92)
            ank = (knee[0] - swing * lower * 0.55, y,
                   max(0.05, root[2] - upper * 0.92 - lower * 0.92 + lift))
            return knee, ank
        hip_n = (lag_x, y - 0.02, 0.98 + bob)
        hip_f = (lag_x - 0.02, y + 0.08, 0.98 + bob)
        knee_n, ank_n = limb(hip_n, s_ * 0.40, 0.46, 0.46, 0.08 * max(0, c_))
        knee_f, ank_f = limb(hip_f, -s_ * 0.40, 0.46, 0.46, 0.08 * max(0, -c_))
        sh_n = (chest[0], y - 0.02, 1.52 + bob)
        sh_f = (chest[0] - 0.02, y + 0.09, 1.52 + bob)
        el_n = (sh_n[0] - s_ * 0.24, y - 0.02, 1.18 + bob)
        wr_n = (el_n[0] - s_ * 0.14 + 0.06, y - 0.02, 0.88 + bob)
        el_f = (sh_f[0] + s_ * 0.24, y + 0.09, 1.18 + bob)
        wr_f = (el_f[0] + s_ * 0.14 + 0.06, y + 0.09, 0.88 + bob)
        return dict(pelvis=pelvis, chest=chest, neck=neck, head=head,
                    sh_n=sh_n, el_n=el_n, wr_n=wr_n, sh_f=sh_f, el_f=el_f,
                    wr_f=wr_f, hip_n=hip_n, knee_n=knee_n, ank_n=ank_n,
                    hip_f=hip_f, knee_f=knee_f, ank_f=ank_f)

    def _hide(self, o, val):
        val = bool(val)
        if self._hide_cache.get(o.name) is not val:
            self._hide_cache[o.name] = val
            o.hide_render = val

    def _xf(self, o, attr, val):
        key = (o.name, attr)
        v = tuple(round(float(x), 5) for x in val)
        if self._xf_cache.get(key) != v:
            self._xf_cache[key] = v
            setattr(o, attr, val)

    def _set(self, o, attr, val):
        # cached scalar/vector RNA set: unchanged values never tag
        # the depsgraph (lights/eevee/camera were re-set every frame)
        key = (o.name if hasattr(o, 'name') else type(o).__name__, attr)
        v = tuple(round(float(x), 5) for x in val) if isinstance(
            val, (tuple, list)) else round(float(val), 5) \
            if isinstance(val, (int, float)) else val
        if self._xf_cache.get(key) != v:
            self._xf_cache[key] = v
            setattr(o, attr, val)

    def apply(self, t):
        S, P = self.S, self.S.P
        # body: gait physics from v6_core. Walking = bob + lateral
        # sway toward stance foot + pelvis yaw; standing = breathing
        # (same curve as CSI) + slow weight shift, never a statue.
        name, bx, by, rz, walk_seg = self.body_state(t)
        breath = core.breath_curve(t)
        if name != self._last_person:
            self._last_person = name
            for n, inst in self.people.items():
                active = (n == name)
                # inactive rigs leave the depsgraph: 3 of 4 armature+
                # garment evaluations per frame were pure CPU waste.
                inst['rig'].hide_viewport = not active
                self._hide(inst['rig'], not active)
                for p in inst['parts']:
                    p.hide_viewport = not active
                    self._hide(p, not active)
        for n, inst in self.people.items():
            rig = inst['rig']
            active = (n == name)
            if active:
                if walk_seg is not None:
                    t0 = walk_seg[1]
                    direction = walk_seg[4]
                    sway = core.sway_x(t, t0)
                    bob = core.bob_z(t, t0)
                    yaw = core.pelvis_yaw_deg(t, t0)
                    rig.location = (bx, by + sway * direction, bob)
                    # v8 biomechanics: pelvis roll toward stance leg
                    # (+-2.5 deg), forward lean 1.6 deg, breath-coupled
                    # chest rise; head stabilised by counter-roll on rig
                    roll = 2.5 * math.sin(2 * math.pi * core.walk_phase(t, t0))
                    rig.rotation_euler = (
                        math.radians(1.6 + 0.5 * breath),
                        math.radians(roll * 0.4),
                        math.radians(rz + yaw))
                    # IK foot planting (v6_core.foot_target): stance
                    # foot world-stationary, swing arc with clearance.
                    # Compensate bob/sway/yaw so the planted foot does
                    # not inherit pelvis motion. Arms stay FK clip.
                    phase = core.walk_phase(t, t0)
                    for side in 'LR':
                        rig.pose.bones[f'thigh_parent.{side}']['IK_FK'] = 0.0
                        fx, fy, fz, pitch = core.foot_target(phase, side)
                        # inverse pelvis yaw about rig origin
                        a = math.radians(-yaw)
                        rx = fx * math.cos(a) - fy * math.sin(a)
                        ry = fx * math.sin(a) + fy * math.cos(a)
                        pb = rig.pose.bones[f'foot_ik.{side}']
                        pb.location = (rx - fx - sway / core.RIG_SCALE,
                                       ry + 0.012,
                                       fz - bob / core.RIG_SCALE
                                       + max(0.0, math.sin(math.radians(pitch))) * 0.14)
                        pb.rotation_mode = 'XYZ'
                        pb.rotation_euler = (math.radians(pitch), 0, 0)
                else:
                    # idle: breathing lean + slow weight-shift roll,
                    # feet planted (rig origin does not translate)
                    for side in 'LR':
                        rig.pose.bones[f'thigh_parent.{side}']['IK_FK'] = 1.0
                    rig.location = (bx, by, 0.0)
                    rig.scale = (core.RIG_SCALE * (1 + 0.018 * breath),) * 3
                    rig.rotation_euler = (
                        math.radians(1.6 * breath),
                        math.radians(0.8 * math.sin(t * 2 * math.pi / 6.0)),
                        math.radians(rz))
        torso = (bx, by - 0.05, 1.25)
        shot = core.shot_at(t)
        # camera
        pos, look, lens = self.cam_at(t, bx)
        self.cam.location = pos
        self.cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
        self._set(self.cam.data, 'lens', lens)
        self._set(self.cam.data.dof, 'focus_distance', (Vector(look) - Vector(pos)).length)
        # lights: lab cooler, caveat warmer/dimmer, occupancy practical up,
        # privacy darken, payoff restore. Energy changes only on meaning turns.
        lab = seg(t, SHOT_T['V7-12'], SHOT_T['V7-12'] + 0.81) * (1 - seg(t, W['lab'], W['lab'] + 1.30))
        privacy = seg(t, SHOT_T['V7-21'], SHOT_T['V7-21'] + 0.68) * (1 - seg(t, SHOT_T['V7-22'], SHOT_T['V7-22'] + 0.73))
        caveat = seg(t, SHOT_T['V7-17'], SHOT_T['V7-17'] + 1.23) * (1 - seg(t, SHOT_T['V7-18'], SHOT_T['V7-18'] + 0.71))
        occ = seg(t, W['occupancy'], W['occupancy'] + 0.60) * (1 - seg(t, SHOT_T['V7-21'], SHOT_T['V7-21'] + 0.68))
        self._set(self.lights['key'].data, 'energy', se.RIG['key'][1] * 0.95 * (1 - 0.12 * privacy) * (1 - 0.08 * caveat))
        self._set(self.lights['fill'].data, 'energy', se.RIG['fill'][1] * 1.05 * (1 - 0.15 * privacy))
        self._set(self.lights['rim'].data, 'energy', se.RIG['rim'][1] * 1.15 * (1 + 0.35 * lab) * (1 - 0.15 * privacy))
        self._set(self.lights['practical'].data, 'energy', se.RIG['practical'][1] * 1.35 * (1 + 1.15 * occ) * (1 - 0.25 * privacy))
        self._set(self.lights['key'].data, 'color', lerp3((1.0, 0.93, 0.85), (0.88, 0.93, 1.0), lab))  # v8 desaturated key
        cue = 0.0
        for k in ('moving', 'body', 'csi', 'walk', 'alerts', 'skeleton',
                  'wall', 'twentyfour', 'standard', 'sensor', 'enabled',
                  'routines'):
            dt = t - W[k]
            if 0.0 <= dt < 0.65:
                # fast motivated lock-on (0.07 s rise) then settle;
                # a slow swell is not a visual event on the word
                cue = max(cue, dt / 0.07 if dt < 0.07
                          else math.exp(-(dt - 0.07) / 0.16))
        self.lights['cue'].location = (look[0] + (pos[0] - look[0]) * 0.30,
                                       look[1] + (pos[1] - look[1]) * 0.30,
                                       look[2] + 0.55)
        self._set(self.lights['cue'].data, 'energy', 150.0 * cue)
        # ---- explainer internal analysis (overengineered inside
        # the machine, word-bound steps; realistic outside)
        if hasattr(self, '_exploded_base'):
            for _name, _base in self._exploded_base.items():
                _o = bpy.data.objects.get(_name)
                if _o is None:
                    continue
                _dz = 0.0
                if shot[0] == 'V7-01':
                    if _name == 'router_lid':
                        _dz = 0.10 * seg(t, W['router'], W['router'] + 0.4)
                    elif _name == 'pcb_board':
                        _dz = 0.05 * seg(t, W['camera'] - 0.3, W['camera'] + 0.1)
                    elif _name == 'hidden_soc':
                        _dz = 0.11 * seg(t, W['camera'], W['camera'] + 0.4)
                    elif _name.startswith('heatsink'):
                        _dz = 0.15 * seg(t, W['camera'] + 0.15, W['camera'] + 0.55)
                    elif _name.startswith('capacitor'):
                        _dz = 0.08 * seg(t, W['camera'] - 0.15, W['camera'] + 0.25)
                    elif _name.startswith('eth_port'):
                        _dz = 0.03 * seg(t, W['router'] + 0.2, W['router'] + 0.6)
                elif shot[0] == 'V7-06':
                    if _name == 'rx_pcb':
                        _dz = 0.06 * seg(t, W['measures'] - 0.5, W['measures'])
                    elif _name.startswith('rx_cap'):
                        _dz = 0.10 * seg(t, W['measures'], W['measures'] + 0.4)
                _o.location = (_base[0], _base[1], _base[2] + _dz)
        # ---- signal asset v6: one ray set, three layers.
        # Layer C ray tubes: ONE named path at a time (payoff <=4),
        # core radius >=3px at 1080 wide in shot framing, attenuated
        # after the bounce/body/wall (second segment thinner).
        surfaces = {'walls': (-1.85, 2.42, 2.15),
                    'furniture': (2.15, 1.80, 1.38),
                    'floors': (0.15, -0.55, 0.06),
                    'people': torso}
        ray_set = core.ray_paths(self.tx, self.rx, torso, surfaces)
        payoff = seg(t, W['sensor'] - 1.53, W['sensor'])
        # which single path is named right now
        if t < W['walls']:
            active_paths = ['direct']
        elif t < W['furniture']:
            active_paths = ['walls']
        elif t < W['floors']:
            active_paths = ['walls']
        elif t < W['people']:
            active_paths = ['floors']
        elif t < SHOT_T['V7-07']:
            active_paths = ['people']
        elif t < SHOT_T['V7-12']:
            active_paths = ['direct']
        elif t < SHOT_T['V7-15']:
            active_paths = ['lab']
        elif t < SHOT_T['V7-17']:
            active_paths = ['lab_c']
        elif W['request'] <= t < W['presence'] + 0.5:
            active_paths = ['packet']
        elif W['security'] <= t < W['occupancy']:
            active_paths = ['door']
        elif payoff > 0.02:
            active_paths = ['direct', 'walls', 'floors', 'people']
        elif t >= SHOT_T['V7-22']:
            active_paths = ['direct']
        else:
            active_paths = []
        disturb = pulse(t, W['moving'], WALK_END['walk_hook']) + pulse(t, W['body'], WALK_END['walk_body'])
        bend = (torso[0], torso[1], torso[2] + 0.10 * disturb)
        beam_map = {'direct': ('direct_a', 'direct_b', self.tx, bend, self.rx),
                    'walls': ('wall_a', 'wall_b', self.tx, surfaces['walls'], self.rx),
                    'furniture': ('sofa_a', 'sofa_b', self.tx, surfaces['furniture'], self.rx),
                    'floors': ('floor_a', 'floor_b', self.tx, surfaces['floors'], self.rx),
                    'people': ('people_a', 'people_b', self.tx, torso, self.rx),
                    'door': ('door_a', 'door_b', self.tx, (-2.55, 2.38, 1.45), self.rx),
                    'lab': ('lab_a', 'lab_b', self.tx, torso, self.rx)}
        if W['furniture'] <= t < W['floors']:
            active_paths = ['furniture']
        for key, (ba, bb, pa, pm, pb) in beam_map.items():
            on = key in active_paths
            wall_att = 1.0
            if key == 'lab':
                wall_att = 1 - 0.45 * seg(t, W['wall'] - 0.78, W['wall'])
            r_a = 0  # audit fix: no line tubes; fresnel volume + particles carry signal
            self.set_beam(ba, pa, pm, r_a * wall_att)
            # attenuated after bounce/body/wall: thinner second segment
            self.set_beam(bb, pm, pb, 0)
        # CMU array path + packet direction reversal (existing events)
        cmu = seg(t, SHOT_T['V7-15'], SHOT_T['V7-15'] + 0.75) * (1 - seg(t, SHOT_T['V7-17'], SHOT_T['V7-17'] + 1.03))
        self.set_beam('lab_c', (-1.94, 1.30, 2.05), (0.15, 0.90, 1.25),
                      0)
        req = seg(t, W['request'], W['feedback'])
        fb = seg(t, W['feedback'], W['presence'])
        if W['request'] <= t < W['feedback']:
            p = lerp3(self.tx, self.rx, req)
            self._hide(self.packet, False)
            self.packet.location = (p[0], p[1] - 0.35, p[2] - 0.25)
            self.set_beam('packet', self.tx, self.packet.location, 0, 1)
        elif W['feedback'] <= t < W['presence'] + 0.5:
            p = lerp3(self.rx, self.tx, fb)
            self._hide(self.packet, False)
            self.packet.location = (p[0], p[1] - 0.35, p[2] - 0.25)
            self.set_beam('packet', self.rx, self.packet.location, 0, 1)
        elif shot[0] in {'V7-01', 'V7-06', 'V7-14'}:
            # device close-up: packet arrival/departure glow at the
            # antenna so the field is visible at real scale
            self._hide(self.packet, False)
            self.packet.hide_viewport = False
            _a = (self.tx if shot[0] == 'V7-01' else
                  self.rx if shot[0] == 'V7-06' else (0.45, 0.10, 1.35))
            self.packet.location = _a
            _p = 0.9 + 0.3 * math.sin(t * 2 * math.pi * 2.0)
            self.packet.scale = (_p, _p, _p)
            self.set_beam('packet', self.tx, self.rx, 0)
        else:
            self._hide(self.packet, True)
            self.set_beam('packet', self.tx, self.rx, 0)
        # Layer A: Fresnel volume ellipsoid TX->RX, density cut when
        # the body/wall is in the field (signal shadow), off in shots
        # where the field is not the named subject.
        field_shots = {'V7-01', 'V7-02', 'V7-03', 'V7-04', 'V7-05', 'V7-06',
                       'V7-08', 'V7-11', 'V7-12', 'V7-13', 'V7-14', 'V7-15',
                       'V7-16', 'V7-17', 'V7-19', 'V7-20', 'V7-22'}
        if shot[0] in field_shots:
            self._hide(self.fresnel, False)
            mid = lerp3(self.tx, self.rx, 0.5)
            d = Vector(self.rx) - Vector(self.tx)
            self.fresnel.location = mid
            r = core.fresnel_radius_m(self.tx, self.rx)
            self.fresnel.scale = (d.length / 2, r * 0.45, r * 0.45)
            self.fresnel.rotation_mode = 'QUATERNION'
            self.fresnel.rotation_quaternion = \
                Vector((1, 0, 0)).rotation_difference(d.normalized())
            shadow = 1 - 0.55 * disturb - 0.35 * seg(t, W['wall'] - 0.78, W['wall'])
            _dens = max(0.045, 0.13 * shadow)
            if shot[0] in {'V7-01', 'V7-06'}:
                _dens *= 3.2  # explainer close-up: field emanation visible
            if shot[0] == 'V7-14':
                _dens *= 6.0  # through-wall field must stay readable
            self.fresnel_vol.inputs['Density'].default_value = _dens
        else:
            self._hide(self.fresnel, True)
        # Layer B: wave packets travelling the active path(s) TX->RX
        packet_pts = []
        for key in active_paths:
            if key in beam_map:
                _ba, _bb, pa, pm, pb = beam_map[key]
                packet_pts += core.packet_positions([pa, pm, pb], t)
        n_pkt = len(packet_pts)
        for i in range(max(n_pkt, getattr(self, '_prev_pkt', 0))):
            o = self.particles[i]
            if i < n_pkt:
                self._hide(o, False)
                o.location = packet_pts[i]
                _ps = 3.0 if shot[0] == 'V7-14' else 1.0
                o.scale = (_ps, _ps, _ps)
            else:
                self._hide(o, True)
        self._prev_pkt = n_pkt
        # ---- CSI bars from the SAME ray set: present exactly when
        # the pattern changes (naming, walk, breathing, wellness,
        # payoff), absent otherwise. Heights = |H(f)|, breath-coupled.
        csi_shots = {'V7-07', 'V7-08', 'V7-09', 'V7-22'}
        csi_on = 1.0 if shot[0] in csi_shots else 0.0
        if shot[0] == 'V7-20' and t < W['security']:
            csi_on = 1.0
        walk_amp = 1.0 if walk_seg is not None and shot[0] == 'V7-08' else 0.0
        if csi_on > 0.02:
            heights = core.csi_bars(ray_set, breath=breath,
                                    walk_amp=walk_amp, t=t)
            for bar, row, k in self.csi_bars:
                h = 0.08 + 0.42 * heights[k] * (0.82 + 0.06 * row)
                self._hide(bar, False)
                self._xf(bar, 'scale', (1, 1, h / 0.5))
                bar.location.z = 1.02 + h / 2
        else:
            for bar, _row, _k in self.csi_bars:
                self._hide(bar, True)
        # RX LEDs respond when measurement locks / alert fires
        led_on = seg(t, W['measures'], W['measures'] + 0.4)
        for i, led in enumerate(self.rx_leds):
            s = 0.55 + 0.75 * led_on * (0.7 + 0.3 * math.sin(t * 5 + i * 1.7))
            led.scale = (s, s, s)
        # alert UI
        alert = seg(t, W['alerts'], W['alerts'] + 0.25) * (1 - seg(t, SHOT_T['V7-12'] - 0.59, SHOT_T['V7-12']))
        alert = max(alert, pulse(t, W['security'] + 0.35, W['occupancy']))
        self._hide(self.alert_bar, alert <= 0.02)
        self._hide(self.alert_dot, alert <= 0.02)
        self.alert_bar.scale = (alert, 1, 1)
        # skeleton builds joint-by-joint on 'skeleton', walks behind wall
        skel_on = seg(t, W['skeleton'], W['skeleton'] + 0.15) * (1 - seg(t, SHOT_T['V7-15'], SHOT_T['V7-15'] + 0.30))
        joints = self.skeleton_joints(t, bx)
        order = ['pelvis', 'chest', 'neck', 'head', 'sh_n', 'el_n', 'wr_n',
                 'sh_f', 'el_f', 'wr_f', 'hip_n', 'knee_n', 'ank_n',
                 'hip_f', 'knee_f', 'ank_f']
        shown = {}
        for i, n in enumerate(order):
            appear = seg(t, W['skeleton'] + i * 0.045, W['skeleton'] + i * 0.045 + 0.12)
            shown[n] = appear * skel_on
            o = self.joints[n]
            self._hide(o, shown[n] <= 0.02)
            if shown[n] <= 0.02:
                continue
            o.location = joints[n]
            s = 0.4 + 0.6 * shown[n]
            o.scale = (s, s, s)
        for (a, b), o in self.bones.items():
            vis = min(shown[a], shown[b])
            if vis <= 0.02:
                self._hide(o, True)
                continue
            self._hide(o, False)
            va, vb = Vector(joints[a]), Vector(joints[b])
            d = vb - va
            o.location = (va + vb) / 2
            o.scale = (0.024, 0.024, max(d.length, 0.001))
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
        # wall partition slides in; body hidden behind it, skeleton continues
        wall_vis = seg(t, W['wall'] - 0.78, W['wall']) * (1 - seg(t, SHOT_T['V7-15'], SHOT_T['V7-15'] + 0.25))
        self._hide(self.wall_panel, wall_vis <= 0.02)
        self._hide(self.wall_trim, wall_vis <= 0.02)
        wx = lerp(2.75, 0.55, seg(t, W['wall'] - 0.78, W['wall']))
        self.wall_panel.location.x = wx
        self.wall_trim.location.x = wx
        self._hide(self.wall_frame, wall_vis <= 0.02)
        self._hide(self.wall_art, wall_vis <= 0.02)
        self.wall_frame.location.x = wx - 0.45
        self.wall_art.location.x = wx - 0.45
        # 24 regions counted on the body, exact stop at 24
        for i, (m, dx, z) in enumerate(self.regions):
            appear = seg(t, W['twentyfour'] + i * 0.045,
                         W['twentyfour'] + i * 0.045 + 0.10)
            vis = appear * (1 - seg(t, SHOT_T['V7-17'], SHOT_T['V7-17'] + 0.73))
            self._hide(m, vis <= 0.02)
            if vis <= 0.02:
                continue
            m.location = (0.15 + dx, by - 0.27, z)
            s = 0.35 + 0.65 * vis
            m.scale = (s, 0.45 * s, s)
        # lab columns: CMU only, counted TX then RX, withdraw in caveat
        lab_vis = seg(t, SHOT_T['V7-15'], SHOT_T['V7-15'] + 0.65) * (1 - seg(t, W['lab'], W['lab'] + 1.30))
        for side, i, unit, tip, ant in self.lab_units:
            self._hide(unit, lab_vis <= 0.02)
            self._hide(ant, lab_vis <= 0.02)
            t0 = (W['transmitters'] + i * 0.22) if side == 'tx' else \
                 (W['receivers'] + i * 0.22)
            lit = seg(t, t0, t0 + 0.18) * lab_vis
            self._hide(tip, lit <= 0.02)
            if lab_vis <= 0.02:
                continue
            s = 0.5 + 1.6 * lit
            tip.scale = (s, s, s)
            unit.scale = (1, 1, max(lab_vis, 0.02))
        for st in self.lab_stands:
            self._hide(st, lab_vis <= 0.02)
        # condition plates appear only when named
        for i, (pl, bar) in enumerate(self.cond_plates):
            t0 = (W['training'], W['placement'], W['access'])[i]
            vis = seg(t, t0, t0 + 0.35) * (1 - seg(t, SHOT_T['V7-18'], SHOT_T['V7-18'] + 0.61))
            self._hide(pl, vis <= 0.02)
            self._hide(bar, vis <= 0.02)
            if vis <= 0.02:
                continue
            pl.scale = (vis, 1, vis)
            bar.scale = (vis, 1, 1)
        # document / stamp / seal
        doc_vis = seg(t, SHOT_T['V7-18'], SHOT_T['V7-18'] + 0.91)
        self._hide(self.doc, doc_vis <= 0.02)
        for ln in self.doc_lines:
            self._hide(ln, doc_vis <= 0.02)
        stamp_down = pulse(t, W['standard'] - 0.28, W['standard'] + 0.42)
        stamp_vis = seg(t, W['standard'] - 0.72, W['standard'] - 0.32) * (1 - seg(t, SHOT_T['V7-19'] - 1.0, SHOT_T['V7-19'] - 0.4))
        self._hide(self.stamp, stamp_vis <= 0.02)
        self._hide(self.stamp_handle, stamp_vis <= 0.02)
        sz = lerp(1.62, 1.30, seg(t, W['standard'] - 0.28, W['standard'])) \
            + 0.32 * seg(t, W['standard'] + 0.08, W['standard'] + 0.42)
        self.stamp.location.z = sz
        self.stamp_handle.location.z = sz + 0.27
        seal_vis = seg(t, W['standard'], W['standard'] + 0.2) * (1 - seg(t, SHOT_T['V7-19'] - 1.0, SHOT_T['V7-19'] - 0.4))
        for s in self.seal:
            self._hide(s, seal_vis <= 0.02)
            if seal_vis > 0.02:
                s.scale = (seal_vis, 1, seal_vis)
        # routine timeline writes itself on 'routines'
        for i, tick in enumerate(self.timeline):
            vis = seg(t, W['routines'] + i * 0.11, W['routines'] + i * 0.11 + 0.15) \
                * (1 - seg(t, SHOT_T['V7-22'], SHOT_T['V7-22'] + 0.63))
            self._hide(tick, vis <= 0.02)
            if vis <= 0.02:
                continue
            tick.scale = (1, 1, max(vis, 0.02))
        self._hide(self.timeline_base, not (W['routines'] <= t < SHOT_T['V7-22'] + 0.63))
        # toggle flips on 'enabled', glow confirms state
        flip = seg(t, W['enabled'], W['enabled'] + 0.35)
        self.toggle_knob.location.x = lerp(1.94, 2.22, flip)
        self._hide(self.toggle_glow, flip <= 0.02)
        self.toggle_glow.scale = (flip, 1, 1)
        # PC v5 profile (Thanasis 2026-12-20 04:45: same as RX580
        # PC render, slightly better 1080p, nothing crazy, no extra
        # motion blur/ray tracing): Eevee TAA16, RT off, soft shadows
        # default, DOF f/5.6, volumetrics only for v6 signal field.
        ee = self.sc.eevee
        self._set(ee, 'volumetric_samples',
                  (8 if LEAN else 16) if shot[0] in field_shots else 1)
        if not getattr(self, '_eevee_tail_done', False):
            self._eevee_tail_done = True
            ee.volumetric_tile_size = '16'
            ee.taa_render_samples = 8 if LEAN else 16
            ee.shadow_resolution_scale = 0.5 if LEAN else 1.0
            ee.shadow_step_count = 4 if LEAN else 6
            self.cam.data.dof.use_dof = not LEAN
        self.apply_layers(shot[0], t)

    # Competitor layers hidden per shot: one named subject, everything
    # else leaves the frame by hide (never deleted from the scene).
    SHOT_HIDE = {
        'V7-01': ['lamp', 'sofa', 'rx', 'gateway', 'csi', 'csi_plinth',
                  'lab', 'cond', 'doc', 'timeline', 'wallpart', 'regions',
                  'skeleton', 'rx_leds'],
        'V7-02': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'lab',
                  'cond', 'doc', 'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-03': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'lab',
                  'cond', 'doc', 'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-04': ['lamp', 'gateway', 'csi', 'csi_plinth', 'lab', 'cond',
                  'doc', 'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-05': ['lamp', 'gateway', 'csi', 'csi_plinth', 'lab', 'cond',
                  'doc', 'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-06': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'lab',
                  'cond', 'doc', 'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-07': ['lamp', 'sofa', 'gateway', 'lab', 'cond', 'doc',
                  'timeline', 'wallpart', 'regions', 'skeleton', 'rx'],
        'V7-08': ['lamp', 'sofa', 'gateway', 'lab', 'cond', 'doc',
                  'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-09': ['lamp', 'sofa', 'gateway', 'lab', 'cond', 'doc',
                  'timeline', 'wallpart', 'regions', 'skeleton', 'router', 'rx'],
        'V7-10': ['lamp', 'sofa', 'csi', 'csi_plinth', 'lab', 'cond', 'doc',
                  'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-11': ['lamp', 'sofa', 'csi', 'csi_plinth', 'lab', 'cond', 'doc',
                  'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-12': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'cond',
                  'doc', 'timeline', 'wallpart', 'regions'],
        'V7-13': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'cond',
                  'doc', 'timeline', 'wallpart', 'regions'],
        'V7-14': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'cond',
                  'doc', 'timeline', 'regions'],
        'V7-15': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'cond',
                  'doc', 'timeline', 'wallpart', 'skeleton'],
        'V7-16': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'cond',
                  'doc', 'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-17': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'lab',
                  'doc', 'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-18': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'lab',
                  'cond', 'timeline', 'wallpart', 'regions', 'skeleton', 'rx'],
        'V7-19': ['lamp', 'sofa', 'csi', 'csi_plinth', 'lab', 'cond', 'doc',
                  'timeline', 'wallpart', 'regions', 'skeleton'],
        'V7-20': ['sofa', 'gateway', 'lab', 'cond', 'doc', 'timeline',
                  'wallpart', 'regions', 'skeleton'],
        'V7-21': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'lab',
                  'cond', 'doc', 'wallpart', 'regions', 'skeleton', 'router', 'rx'],
        'V7-22': ['gateway', 'lab', 'cond', 'doc', 'timeline', 'wallpart',
                  'regions', 'skeleton'],
        'V7-23': ['lamp', 'sofa', 'csi', 'csi_plinth', 'lab', 'cond', 'doc',
                  'timeline', 'wallpart', 'regions', 'skeleton'],
    }

    def apply_layers(self, shot_id, t):
        shot_changed = shot_id != self._last_shot
        self._last_shot = shot_id
        hide = set(self.SHOT_HIDE.get(shot_id, []))
        for group, objs in self.groups_static.items():
            for o in objs:
                if shot_changed:
                    # static groups leave depsgraph for the whole shot
                    o.hide_viewport = group in hide
                self._hide(o, group in hide)
        for group, objs in self.groups_anim.items():
            # CPU audit: hidden anim groups (CSI 96, skeleton, lab,
            # regions...) were hide_render only => still evaluated
            # in depsgraph every frame. Leave depsgraph per shot,
            # exactly like static groups; transforms in apply() are
            # still settable while excluded.
            if shot_changed:
                for o in objs:
                    o.hide_viewport = group in hide
            if group in hide:
                for o in objs:
                    self._hide(o, True)
        # body itself leaves shots whose subject is an object it would
        # compete with (router hook, CSI macro, document, timeline,
        # gateway CTA); it is never deleted, only hidden per shot.
        # labels appear on their naming word (visual alignment):
        # CSI on 'CSI', IEEE/802.11bf on 'IEEE', SEP 2025 on
        # 'September', 1000x weaker on 'thousand'
        self._hide(self.csi_label, not (shot_id == 'V7-07' and t >= W['csi']))
        # v9 function-before-name: exchange shown (V7-19 packet)
        # before IEEE 802.11bf is named, so no document name label
        # may appear in V7-18 ahead of the function.
        self._hide(self.doc_label, True)
        self._hide(self.doc_sub, True)
        self._hide(self.p1_label, shot_id not in {'V7-01', 'V7-22'})
        self._hide(self.sep_label, not (shot_id == 'V7-18' and t >= W['september']))
        self._hide(self.weaker_label, not (shot_id == 'V7-14' and t >= W['thousand']))
        self._hide(self.tx_label, shot_id != 'V7-16')
        self._hide(self.rx_label, shot_id != 'V7-16')
        body_hidden = shot_id in {'V7-01', 'V7-07', 'V7-18', 'V7-21',
                                  'V7-23', 'V7-10'}
        if body_hidden:
            self._last_person = None  # force re-enable next visible shot
            for inst in self.people.values():
                if not inst['rig'].hide_viewport: inst['rig'].hide_viewport = True
                self._hide(inst['rig'], True)
                for p in inst['parts']:
                    if not p.hide_viewport: p.hide_viewport = True
                    self._hide(p, True)

    def subject_box(self, shot_id, t, bx):
        """(centre, size) of the named subject, for framing gates."""
        person = ((bx, 0.95, core.HEIGHT_M / 2), (0.58, 0.45, core.HEIGHT_M))
        boxes = {
            'V7-01': ((-1.45, 0.08, 1.05), (0.34, 0.22, 0.30)),
            'V7-02': ((0.95, 0.80, 1.45), (1.35, 0.80, 1.60)),
            'V7-03': person,
            'V7-04': (((-1.85, 2.42, 2.15) if t < W['furniture']
                       else (2.15, 1.80, 1.10)), (1.55, 0.60, 1.55)),
            'V7-05': (((0.10, -0.30, 0.35) if t < W['people']
                       else (bx, 0.95, core.HEIGHT_M / 2)),
                      ((1.30, 1.10, 0.70) if t < W['people']
                       else (0.58, 0.45, core.HEIGHT_M))),
            'V7-06': ((1.98, 0.66, 0.68), (0.30, 0.20, 0.36)),
            'V7-07': ((1.62, 1.40, 1.32), (1.40, 0.70, 0.85)),
            'V7-08': person,
            'V7-09': ((1.85, 0.95, 1.28), (0.62, 0.40, 0.85)),
            'V7-10': ((2.08, -1.02, 1.42), (0.80, 0.30, 1.15)),
            'V7-11': ((0.30, 0.80, 1.35), (3.60, 0.90, 1.90)),
            'V7-12': person,
            'V7-13': person,
            'V7-14': ((bx - 0.15, 0.30, 0.90), (0.85, 0.60, 1.80)),
            'V7-15': person,
            'V7-16': (((-1.94 if t < W['receivers'] else 1.94), 1.15, 1.55),
                      (0.55, 0.45, 2.45)),
            'V7-17': ((-1.45, 0.30, 1.60), (2.60, 1.30, 1.70)),
            'V7-18': ((-1.78, -0.42, 1.52), (0.95, 0.30, 1.25)),
            'V7-19': ((0.30, 0.75, 1.60), (3.60, 0.90, 1.90)),
            'V7-20': person if t < W['security'] or t >= W['occupancy']
                     else ((-2.70, 2.44, 1.45), (0.58, 0.45, 1.78)),
            'V7-21': ((0.00, 2.42, 3.00), (2.65, 0.30, 0.55)),
            'V7-22': person,
            'V7-23': ((2.08, -1.02, 1.42), (0.80, 0.30, 1.15)),
        }
        return boxes[shot_id]

    def probe_framing(self):
        """Measure subject size/cy/cx per shot by projecting the
        subject box through the actual camera. No render: this is
        the pre-render framing gate; the cloud mask gate re-measures
        the same schema on rendered frames."""
        from bpy_extras.object_utils import world_to_camera_view
        self.sc.render.resolution_x = core.WIDTH
        self.sc.render.resolution_y = core.HEIGHT
        self.sc.render.resolution_percentage = 100
        rows = []
        for shot in core.SHOTS:
            sid, t0, t1, _subj, kind, _word, _tr, _cause = shot
            # sample after the arrival dolly, inside the shot
            t = min(t0 + 0.70, (t0 + t1) / 2)
            if sid == 'V7-01':
                # v9 hook: router word lands later; sample after the
                # declared explainer entry zoom, as in v8 framing.
                t = W['router'] + 0.30
            if sid == 'V7-18':
                t = t0 + 0.10  # hard cut: framed at cut, before push-in
            if sid == 'V7-04':
                t = W['furniture'] + 0.45
            if sid == 'V7-05':
                t = min(W['people'] + 0.30, t1 - 0.10)
            if sid == 'V7-16':
                t = W['receivers'] + 0.65
            t = min(t, t1 - 0.05)
            frame = max(1, int(round(t * FPS)) + 1)
            self.sc.frame_set(frame)
            self.apply(t)
            bpy.context.view_layer.update()
            _name, bx, _by, _rz, _seg = self.body_state(t)
            centre, size = self.subject_box(sid, t, bx)
            pts = []
            for dx in (-0.5, 0.5):
                for dy in (-0.5, 0.5):
                    for dz in (-0.5, 0.5):
                        p = Vector((centre[0] + dx * size[0],
                                    centre[1] + dy * size[1],
                                    centre[2] + dz * size[2]))
                        v = world_to_camera_view(self.sc, self.cam, p)
                        pts.append(v)
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]      # 0 bottom, 1 top
            w_frac = max(xs) - min(xs)
            h_frac = max(ys) - min(ys)
            size_frac = h_frac if kind in ('person', 'payoff') else w_frac
            hide = set(self.SHOT_HIDE.get(sid, []))
            rows.append({
                'shot': sid, 'kind': kind, 't': round(t, 3),
                'cx': round((max(xs) + min(xs)) / 2, 4),
                'cy': round(1 - (max(ys) + min(ys)) / 2, 4),
                'size_frac': round(size_frac, 4),
                'w_frac': round(w_frac, 4), 'h_frac': round(h_frac, 4),
                'occlusion_frac': 0.0,
                'competitors': max(0, 12 - len(hide)),
            })
        return rows

    def render_stills(self, times, out, width, height, samples):
        self.sc.render.resolution_x = width
        self.sc.render.resolution_y = height
        self.sc.render.resolution_percentage = 100
        self.sc.eevee.taa_render_samples = min(samples, 8) if LEAN else samples
        os.makedirs(out, exist_ok=True)
        for t in times:
            frame = max(1, int(round(t * FPS)) + 1)
            self.sc.frame_set(frame)
            self.apply(t)
            path = os.path.join(out, f'still_{t:06.2f}.png')
            self.sc.render.filepath = path
            bpy.ops.render.render(write_still=True)
            print(f'STILL t={t} -> {path}', flush=True)

    def render_range(self, f0, f1, out, width, height, samples):
        self.sc.render.resolution_x = width
        self.sc.render.resolution_y = height
        self.sc.render.resolution_percentage = 100
        self.sc.eevee.taa_render_samples = min(samples, 8) if LEAN else samples
        os.makedirs(out, exist_ok=True)
        for frame in range(f0, f1 + 1):
            t = (frame - 1) / FPS
            path = os.path.join(out, f'f_{frame:04d}.png')
            if os.path.exists(path) and os.path.getsize(path) > 10000:
                continue
            _ta = _time.time()
            self.sc.frame_set(frame)
            self.apply(t)
            _apply_sec = _time.time() - _ta
            self.sc.render.filepath = path
            _t0 = _time.time()
            bpy.ops.render.render(write_still=True)
            print(f'FRAME_TIME frame={frame} sec={_time.time()-_t0:.3f} '
                  f'apply_sec={_apply_sec:.3f}', flush=True)
            if frame % 60 == 0:
                print(f'FRAME {frame}/{f1} t={t:.2f}', flush=True)
        print(f'RANGE_DONE {f0}-{f1}', flush=True)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='')
    ap.add_argument('--human-dir', required=True)
    ap.add_argument('--stills', default='')
    ap.add_argument('--range', default='')
    ap.add_argument('--frames', default='')  # comma list, one process
    ap.add_argument('--width', type=int, default=1080)
    ap.add_argument('--height', type=int, default=1920)
    ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--probe-framing', action='store_true')
    args = ap.parse_args(argv)
    v6 = V7(args.human_dir)
    print('PROFILE_JSON ' + json.dumps({
        'blender': bpy.app.version_string, 'lean': LEAN,
        'taa_render_samples': 8 if LEAN else 16,
        'engine': v6.sc.render.engine, 'fps': FPS, 'dur': DUR,
        'width': args.width, 'height': args.height}), flush=True)
    if args.probe_framing:
        print('FRAMING_JSON ' + json.dumps(v6.probe_framing()))
        return
    if args.stills:
        times = [float(x) for x in args.stills.split(',') if x.strip()]
        v6.render_stills(times, args.out, args.width, args.height, args.samples)
    if args.frames:
        for fr in [int(x) for x in args.frames.split(',') if x.strip()]:
            v6.render_range(fr, fr, args.out, args.width, args.height,
                            args.samples)
    if args.range:
        a, b = args.range.split(':')
        v6.render_range(int(a), int(b), args.out, args.width, args.height,
                        args.samples)


if __name__ == '__main__':
    main()
