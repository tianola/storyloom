"""Storyloom v14 Wi-Fi: audit-defect repair only (animation/sound).

v14 fixes only defects measured in the v13 audio/animation audits:
stepped turns, walk/idle acting amplitude, furniture-clear lanes,
field washout gain cap, chest framing/breath, skeleton/region
registration, wide-chapter motivated camera/gesture, timeline and
document light.  Script/voice/timing/story/HUD text/scales and
the analytic field model are protected.  v13 was:

v13 changes ONLY the script-dependent label (P1 -> RIPPLE, same
place/visibility shots V7-01/V7-22) and rebases three hardcoded
face-beat times to anchors.  Character acting, analytic signal
field, scales, explainer, camera and materials are v12 intact;
all event times retime through timing.json anchors.

v12 was: character acting + analytic signal field only.

Thanasis 2026-12-21: character moved weirdly/aimlessly, frequencies
were stupid glowing lines.  v12 changes ONLY (1) character animation
(intention cue sheet in v7_core.ACTING_KEYS, keyframed acting action,
IK planted feet, weight/COM, gaze/blink/breath, no sine wiggle) and
(2) signal (volumetric |E|^2 interference field, Gaussian packet
envelope, body/wall shadow, CSI from same multipath; dotted particle
lines, packet ball and flattened Fresnel fog band removed).
Voice/script/HUD/story/scales/explainer/sound/captions untouched.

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
                            emit=(1.0, 0.62, 0.25, 1), emit_strength=0.75,
                            noise_scale=12, noise_amt=0.08, bump=0.02, seed=74)
        P['bone'] = se.mat('v5_bone', (0.65, 0.78, 0.85, 1), 0.35,
                           emit=(0.10, 0.65, 0.95, 1), emit_strength=0.85,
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
        # v12: dotted particle lines, packet ball, beam tubes and the
        # flattened Fresnel fog band are deleted as signal language;
        # objects stay hidden so groups/framing code is untouched.
        for o in (list(self.particles) + list(self.beams.values()) +
                  [self.packet, self.fresnel]):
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
        S.box('csi_plinth', (1.62, 1.87, 0.98), (1.55, 0.85, 0.09),
              P['pcb'], 'internal', 'midground', bevel=0.02)
        self.csi_bars = []
        for row in range(4):
            for k in range(24):
                x = 0.95 + k * 0.058
                y = 1.63 + row * 0.17  # v14 F-13: shelf behind body lane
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
        # v14 F-14: markers on body regions (head above mouth,
        # hands on hands, nothing outside the silhouette)
        region_xy = [(0,1.74),(-0.09,1.56),(0.09,1.56),(-0.24,1.47),(0.24,1.47),
                     (-0.30,1.22),(0.30,1.22),(-0.31,0.96),(0.31,0.96),
                     (-0.13,1.38),(0.13,1.38),(-0.15,1.18),(0.15,1.18),
                     (-0.14,0.98),(0.14,0.98),(0,1.28),(0,1.08),
                     (-0.13,0.82),(0.13,0.82),(-0.15,0.58),(0.15,0.58),
                     (-0.16,0.34),(0.16,0.34),(0,0.88)]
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
        self.build_field_volume()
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
        self.csi_label = _label('csi_label', 'CSI', (1.62, 1.45, 1.72), 0.20, 'region')
        self.doc_label = _label('doc_label', 'IEEE 802.11bf', (-1.92, -0.50, 1.84), 0.10, 'alu')
        self.doc_sub = _label('doc_sub', 'Wi-Fi Sensing', (-1.92, -0.50, 1.64), 0.085, 'region')
        self.sep_label = _label('sep_label', 'SEP 2025', (-1.92, -0.50, 2.02), 0.11, 'region')
        self.weaker_label = _label('weaker_label', '1000x weaker', (2.42, -0.60, 1.72), 0.09, 'region')
        self.tx_label = _label('tx_label', '3 TX', (-1.94, 0.92, 2.60), 0.15, 'region')
        self.rx_label = _label('rx_label', '3 RX', (1.94, 0.92, 2.60), 0.15, 'region')
        # v13 protagonist: the ripple, planted inside the router
        # signal at frame 0 (V7-01), payoff return V7-22.  Same
        # place as the v12 P1 label; size scaled for the word.
        self.ripple_label = _label('ripple_label', 'RIPPLE', (-1.45, 0.30, 1.32), 0.075, 'alert')
        # v14 F-16/F-21: named plates/timeline carry their word
        self.cond_labels = [
            _label(f'cond_label_{i}', word,
                   (-2.05 + i * 0.66, 2.30, 2.02), 0.085, 'region')
            for i, word in enumerate(('TRAINING', 'PLACEMENT', 'ACCESS'))]
        self.timeline_labels = [
            _label(f'timeline_label_{i}', word, (x, 2.34, 2.58),
                   0.13, 'alert')
            for i, (word, x) in enumerate(
                (('SLEEP', -1.45), ('LEAVE', 0.0), ('RETURN', 1.45)))]
        self.build_body(human_dir)
        self.build_groups()


    def build_field_volume(self):
        """v12 signal: volumetric interference field |E|^2.

        One room-sized volume whose density/emission are computed in
        the shader from the same complex spherical-wave sum as
        v7_core.field_complex (direct + image sources for wall/floor/
        ceiling reflections + sofa/body scatterers), modulated by a
        thick Gaussian packet envelope and body/wall radio shadow.
        Nodes/antinodes come from the mathematics, not decoration.
        Uniforms (Value/Vector nodes) are driven per frame in apply:
        time, body position, wall visibility, gain, envelope centre
        and radius.  No lines, rings, circles or particle spheres."""
        S, P = self.S, self.S.P
        box = S.box('field_volume', (0, 1.18, 1.52), (6.0, 2.6, 3.0),
                    P['beam_dim'], 'signal', 'midground', bevel=0.0,
                    animated=True)
        vm = bpy.data.materials.new('v12_field_volume')
        vm.use_nodes = True
        nt = vm.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        vol = nt.nodes.new('ShaderNodeVolumePrincipled')
        vol.inputs['Color'].default_value = (0.10, 0.50, 0.58, 1)
        if 'Anisotropy' in vol.inputs:
            vol.inputs['Anisotropy'].default_value = 0.35
        if 'Emission Color' in vol.inputs:
            vol.inputs['Emission Color'].default_value = (0.04, 0.62, 0.74, 1)
        nt.links.new(vol.outputs[0], out.inputs['Volume'])
        box.data.materials.clear(); box.data.materials.append(vm)
        self.field_volume = box
        self.field_vol = vol

        def val(x, name=None):
            n = nt.nodes.new('ShaderNodeValue')
            n.outputs[0].default_value = float(x)
            if name:
                n.label = name
            return n.outputs[0]

        def vec(x, y, z, name=None):
            n = nt.nodes.new('ShaderNodeCombineXYZ')
            n.inputs['X'].default_value = float(x)
            n.inputs['Y'].default_value = float(y)
            n.inputs['Z'].default_value = float(z)
            if name:
                n.label = name
            return n

        def math1(op, a, b=None):
            n = nt.nodes.new('ShaderNodeMath')
            n.operation = op
            nt.links.new(a, n.inputs[0])
            if b is not None:
                if hasattr(b, 'name') or hasattr(b, 'type'):
                    nt.links.new(b, n.inputs[1])
                else:
                    n.inputs[1].default_value = float(b)
            return n.outputs[0]

        def vmath(op, a, b=None):
            n = nt.nodes.new('ShaderNodeVectorMath')
            n.operation = op
            nt.links.new(a, n.inputs[0])
            if b is not None:
                nt.links.new(b, n.inputs[1])
            return n

        geo = nt.nodes.new('ShaderNodeNewGeometry')
        pos = geo.outputs['Position']
        # uniforms driven from apply()
        self.fu_time = nt.nodes.new('ShaderNodeValue'); self.fu_time.label = 'fu_time'
        self.fu_gain = nt.nodes.new('ShaderNodeValue'); self.fu_gain.label = 'fu_gain'
        self.fu_gain.outputs[0].default_value = 1.0
        self.fu_wall = nt.nodes.new('ShaderNodeValue'); self.fu_wall.label = 'fu_wall'
        self.fu_env_r = nt.nodes.new('ShaderNodeValue'); self.fu_env_r.label = 'fu_env_r'
        self.fu_body = vec(0.45, 0.90, 1.25, 'fu_body')
        self.fu_env_c = vec(self.tx[0], self.tx[1], self.tx[2], 'fu_env_c')
        t_sock = self.fu_time.outputs[0]
        omega = core.K_VIS * core.PHASE_SPEED
        re = val(0.0); im = val(0.0)
        body0 = (0.45, 0.90, 1.25)
        for name, spos, amp, phase, _p0 in core.field_sources(self.tx, body0):
            if name == 'body':
                src = self.fu_body.outputs[0]
                # phase = k*|TX-body| + pi, computed live
                d_tx_body = vmath('DISTANCE', src,
                                  vec(*self.tx).outputs[0]).outputs['Value']
                phase_sock = math1('ADD', math1('MULTIPLY', d_tx_body,
                                                core.K_VIS), math.pi)
            else:
                src = vec(*spos).outputs[0]
                phase_sock = val(phase)
            d = vmath('DISTANCE', pos, src).outputs['Value']
            amp_d = math1('DIVIDE', val(amp), math1('ADD', d, 0.30))
            ph = math1('ADD', math1('SUBTRACT',
                                    math1('MULTIPLY', d, core.K_VIS),
                                    math1('MULTIPLY', t_sock, omega)),
                       phase_sock)
            re = math1('ADD', re, math1('MULTIPLY', amp_d, math1('COSINE', ph)))
            im = math1('ADD', im, math1('MULTIPLY', amp_d, math1('SINE', ph)))
        # Gaussian packet envelope (thick front, decays into field)
        d_env = vmath('DISTANCE', pos, self.fu_env_c.outputs[0]).outputs['Value']
        env_arg = math1('DIVIDE',
                        math1('SUBTRACT', d_env, self.fu_env_r.outputs[0]),
                        core.ENVELOPE_SIGMA_M)
        env = math1('ADD', val(0.45),
                    math1('MULTIPLY',
                          math1('EXPONENT', math1('MULTIPLY',
                                                  math1('POWER', env_arg, 2.0),
                                                  -1.0)), 0.55))
        # body radio shadow cone + partition wall shadow
        txv = vec(*self.tx).outputs[0]
        ap = vmath('SUBTRACT', pos, txv).outputs[0]
        ab = vmath('SUBTRACT', self.fu_body.outputs[0], txv).outputs[0]
        dap = vmath('LENGTH', ap).outputs['Value']
        dab = vmath('LENGTH', ab).outputs['Value']
        cosang = math1('DIVIDE', vmath('DOT_PRODUCT', ap, ab).outputs['Value'],
                       math1('MULTIPLY', dap, dab))
        def smoothstep_sock(a, b, x):
            u = math1('DIVIDE', math1('SUBTRACT', x, a), (b - a))
            u = math1('MINIMUM', math1('MAXIMUM', u, 0.0), 1.0)
            return math1('MULTIPLY', math1('MULTIPLY', u, u),
                         math1('SUBTRACT', val(3.0),
                               math1('MULTIPLY', u, 2.0)))
        cone = math1('MULTIPLY', smoothstep_sock(0.965, 0.995, cosang),
                     smoothstep_sock(0.0, 0.25,
                                     math1('SUBTRACT', dap, dab)))
        body_depth = 1.0 - 10.0 ** (-core.BODY_SHADOW_DB / 20.0)
        shadow = math1('SUBTRACT', val(1.0),
                       math1('MULTIPLY', cone, body_depth))
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(pos, sep.inputs[0])
        behind = smoothstep_sock(0.02, 0.45, sep.outputs['Y'])
        xmask = math1('MULTIPLY', smoothstep_sock(-0.85, -0.45, sep.outputs['X']),
                      math1('SUBTRACT', val(1.0),
                            smoothstep_sock(1.55, 1.95, sep.outputs['X'])))
        zmask = math1('SUBTRACT', val(1.0),
                      smoothstep_sock(3.05, 3.35, sep.outputs['Z']))
        wall_w = math1('MULTIPLY', self.fu_wall.outputs[0],
                       math1('MULTIPLY', behind,
                             math1('MULTIPLY', xmask, zmask)))
        wall_depth = 1.0 - 10.0 ** (-core.WALL_SHADOW_DB / 20.0)
        shadow = math1('MULTIPLY', shadow,
                       math1('SUBTRACT', val(1.0),
                             math1('MULTIPLY', wall_w, wall_depth)))
        # intensity |E|^2 * envelope^2 * shadow^2, monotone transfer
        inten = math1('MULTIPLY',
                      math1('ADD', math1('POWER', re, 2.0),
                            math1('POWER', im, 2.0)),
                      math1('MULTIPLY', math1('POWER', env, 2.0),
                            math1('POWER', shadow, 2.0)))
        dens = math1('DIVIDE',
                     math1('SUBTRACT', math1('SQRT', inten), 0.13), 0.44)
        dens = math1('POWER',
                     math1('MINIMUM', math1('MAXIMUM', dens, 0.0), 1.0), 1.55)
        # v14 F-17: feather the volume boundary so the field is
        # waves in the room, not a hard cyan rectangle on the wall
        edge = math1('MULTIPLY',
                     smoothstep_sock(-3.0, -2.15, sep.outputs['X']),
                     math1('SUBTRACT', val(1.0),
                           smoothstep_sock(2.15, 3.0, sep.outputs['X'])))
        edge = math1('MULTIPLY', edge,
                     smoothstep_sock(-0.12, 0.55, sep.outputs['Y']))
        edge = math1('MULTIPLY', edge,
                     math1('SUBTRACT', val(1.0),
                           smoothstep_sock(2.0, 2.48, sep.outputs['Y'])))
        edge = math1('MULTIPLY', edge,
                     math1('SUBTRACT', val(1.0),
                           smoothstep_sock(2.55, 3.02, sep.outputs['Z'])))
        dens = math1('MULTIPLY', dens, edge)
        gain = self.fu_gain.outputs[0]
        nt.links.new(math1('MULTIPLY', dens, math1('MULTIPLY', gain, 0.013)),
                      vol.inputs['Density'])
        if 'Emission Strength' in vol.inputs:
            nt.links.new(math1('MULTIPLY', dens,
                               math1('MULTIPLY', gain, 0.13)),
                         vol.inputs['Emission Strength'])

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
        # v12 acting: intention keyframes, relaxed fingers, blinks on
        # gaze/thought changes, subtle face beats.  No noise idle.
        import human3d as _h3
        gaze_frames = [int(round(t * FPS)) + 1
                       for t, _w, v in core.ACTING_KEYS
                       if 'gaze_yaw' in v]
        stand = self.people['stand']
        _h3.relax_hands(stand, 12)
        for face, tt in [('neutral', 0.0), ('worried', W['alerts'] - 0.2),
                         ('neutral', W['alerts'] + 1.0),
                         ('worried', W['disrupted']),
                         ('neutral', W['but_researchers']),
                         ('smile', W['ripple_payoff'] - 0.3),
                         ('neutral', W['fingerprint'])]:
            _h3.set_face(stand, face, max(1, int(round(tt * FPS)) + 1))
        _h3.blinks(stand, int(DUR * FPS), 12, FPS, extra=gaze_frames)
        self._key_acting(stand, 0.0, DUR)
        for seg in core.WALK_SEGMENTS:
            inst = self.people[seg[0]]
            _h3.relax_hands(inst, 20 + int(seg[1]))
            _h3.set_face(inst, 'neutral', 1)
            _h3.blinks(inst, int(DUR * FPS), 20 + int(seg[1]), FPS,
                       extra=gaze_frames)
            self._key_acting(inst, seg[1], seg[2], walk_seg=seg)


    # ------------------------------------------------ v12 acting
    ACTING_BONES = ['hips', 'chest', 'spine_fk.002', 'neck', 'head',
                    'shoulder.L', 'shoulder.R', 'upper_arm_fk.L',
                    'upper_arm_fk.R', 'forearm_fk.L', 'forearm_fk.R',
                    'hand_fk.L', 'hand_fk.R']

    def _acting_deltas(self, t, walk_seg=None):
        """Per-bone delta euler (deg, local pitch/yaw/roll axes probed
        on the rig) from the intention cue sheet + breath.  During a
        walk: gaze ahead to destination, asymmetric arm counter-swing
        delta over the clip, head stabilised against pelvis motion."""
        st = core.acting_state(t)
        breath = core.breath_curve(t)
        breath_lag = core.breath_curve(t - 0.18)
        if walk_seg is not None:
            ph = core.walk_phase(t, walk_seg[1])
            # blend gaze to destination-ahead inside the walk
            edge = min(seg(t, walk_seg[1], walk_seg[1] + 0.30),
                       1 - seg(t, walk_seg[2] - 0.30, walk_seg[2]))
            gy = lerp(st['gaze_yaw'], 0.0, edge)
            gp = lerp(st['gaze_pitch'], 5.0, edge)
            swing = 2 * math.pi * (ph - 0.182)   # L leg fwd at ph .182
            # v14 F-02/F-26: readable counter-swing, eased in/out
            # at walk start/stop (anticipation/settle, no snap)
            edge_amp = 0.45 + 0.55 * min(
                seg(t, walk_seg[1], walk_seg[1] + 0.38),
                1 - seg(t, walk_seg[2] - 0.38, walk_seg[2]))
            arm_r = 11.0 * edge_amp * math.cos(swing)
            arm_l = 9.5 * edge_amp * math.cos(swing - math.pi)
            elb_r = 10.0 + 6.0 * edge_amp * math.cos(swing - 0.45)
            elb_l = 12.0 + 5.0 * edge_amp * math.cos(swing - math.pi - 0.45)
            return {
                'hips': (0, -5.5 * edge_amp * math.sin(2 * math.pi * ph),
                         3.5 * edge_amp * math.sin(2 * math.pi * ph)),
                'chest': (2.8 + 0.8 * breath,
                          -4.5 * edge_amp * math.sin(2 * math.pi * ph),
                          -4.0 * edge_amp * math.sin(2 * math.pi * ph)),
                'spine_fk.002': (1.2 + 0.4 * breath, 0,
                                 -2.4 * edge_amp * math.sin(2 * math.pi * ph)),
                'neck': (gp * 0.22, gy * 0.18,
                         -1.8 * edge_amp * math.sin(2 * math.pi * ph)),
                'head': (gp * 0.62 - 2.4 * edge_amp * math.sin(4 * math.pi * ph + 0.6),
                         gy * 0.62, -2.6 * edge_amp * math.sin(2 * math.pi * ph)),
                'shoulder.R': (arm_r * 0.20, 0, -2.0),
                'shoulder.L': (arm_l * 0.20, 0, 2.5),
                'upper_arm_fk.R': (arm_r, 0, -3.0),
                'upper_arm_fk.L': (arm_l, 0, 4.0),
                'forearm_fk.R': (elb_r, 0, -1.0),
                'forearm_fk.L': (elb_l, 0, 1.5),
                'hand_fk.R': (3.0 * math.cos(swing - 0.8), 0, -3.0),
                'hand_fk.L': (2.5 * math.cos(swing - math.pi - 0.8), 0, 3.5),
            }, gy, gp
        gy, gp = st['gaze_yaw'], st['gaze_pitch']
        return {
            'hips': (0, -st['weight'] * 55.0, st['torso_yaw'] * 0.45),
            'chest': (st['torso_pitch'] + 2.1 * breath,
                      st['weight'] * 60.0, st['torso_yaw'] * 0.85),
            'spine_fk.002': (st['torso_pitch'] * 0.5 + 0.5 * breath, 0,
                             st['torso_yaw'] * 0.5),
            'neck': (gp * 0.22 + 0.3 * breath_lag, gy * 0.18,
                     st['head_roll'] * 0.4),
            'head': (gp * 0.75 + 0.6 * breath_lag, gy * 0.68,
                     st['head_roll']),
            'shoulder.R': (st['armR'] * 0.18 + 1.5 * breath, 0,
                           -(st['spreadR'] - 12.0) * 0.25),
            'shoulder.L': (st['armL'] * 0.18 + 1.2 * breath_lag, 0,
                           (st['spreadL'] - 12.0) * 0.25),
            # v14 F-05: arms hang closer to the body (no A-pose
            # statue), elbows softly bent even in holds
            'upper_arm_fk.R': (st['armR'], 0, -(st['spreadR'] - 12.0)),
            'upper_arm_fk.L': (st['armL'], 0, st['spreadL'] - 12.0),
            'forearm_fk.R': (st['elbowR'] + 6.0, 0,
                             -(st['spreadR'] - 12.0) * 0.3),
            'forearm_fk.L': (st['elbowL'] + 6.0, 0,
                             (st['spreadL'] - 12.0) * 0.3),
            'hand_fk.R': (st['elbowR'] * 0.18, 0, -4.0),
            'hand_fk.L': (st['elbowL'] * 0.18, 0, 5.0),
        }, gy, gp

    def _key_acting(self, inst, t0, t1, walk_seg=None):
        """Bake acting as real keyframes (sampled every 2 frames,
        linear between dense smooth samples).  Stand: into the pose
        action.  Walk: NLA track above the walk clip, base = clip
        quaternions + acting delta, so counter-swing is preserved."""
        from mathutils import Quaternion, Euler
        rig = inst['rig']
        frames = list(range(int(round(t0 * FPS)) + 1,
                            int(round(t1 * FPS)) + 2, 2))
        if frames[-1] != int(round(t1 * FPS)) + 1:
            frames.append(int(round(t1 * FPS)) + 1)
        # collect samples
        samples = {b: [] for b in self.ACTING_BONES}
        eyes = []
        walk_fc = {}
        if walk_seg is not None and inst['walk'] is not None:
            for fc in inst['walk'].fcurves:
                if fc.data_path.endswith('.rotation_quaternion'):
                    bone = fc.data_path.split('"')[1]
                    walk_fc.setdefault(bone, {})[fc.array_index] = fc
        start_f = int(round(walk_seg[1] * FPS)) + 1 if walk_seg else 1
        for f in frames:
            t = (f - 1) / FPS
            deltas, gy, gp = self._acting_deltas(t, walk_seg)
            for bone in self.ACTING_BONES:
                if walk_seg is not None and bone in walk_fc:
                    cyc = 1 + ((f - start_f) % 33)
                    base = [walk_fc[bone][i].evaluate(cyc)
                            if i in walk_fc[bone] else (1.0 if i == 0 else 0.0)
                            for i in range(4)]
                else:
                    base = inst['poses']['stand'].get(bone, [1, 0, 0, 0])
                dq = Euler(tuple(math.radians(a)
                                 for a in deltas[bone]), 'XYZ').to_quaternion()
                q = Quaternion(base) @ dq
                samples[bone].append((f, tuple(q)))
            eyes.append((f, (math.tan(math.radians(gy * 0.38)) * 0.13, 0.0,
                             -math.tan(math.radians(gp * 0.35)) * 0.13)))
        if walk_seg is not None:
            act = bpy.data.actions.new(f"v12_acting_{walk_seg[0]}")
            act.use_fake_user = True
            track = rig.animation_data.nla_tracks.new()
            track.name = 'v12_acting'
            strip = track.strips.new('v12_acting', frames[0], act)
            strip.extrapolation = 'HOLD_FORWARD'
            local = [(f - frames[0] + 1) for f in frames]
        else:
            act = rig.animation_data.action
            local = frames
            # replace pose-action channels for acting bones/eyes
            paths = {f'pose.bones["{b}"].rotation_quaternion'
                     for b in self.ACTING_BONES}
            paths |= {'pose.bones["eye.L"].location',
                      'pose.bones["eye.R"].location'}
            for fc in list(act.fcurves):
                if fc.data_path in paths:
                    act.fcurves.remove(fc)
        def write(path, index, pts):
            fc = act.fcurves.new(path, index=index)
            fc.keyframe_points.add(len(pts))
            co = []
            for f, v in pts:
                co += [float(f), float(v)]
            fc.keyframe_points.foreach_set('co', co)
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
            fc.update()
        for bone in self.ACTING_BONES:
            for i in range(4):
                write(f'pose.bones["{bone}"].rotation_quaternion', i,
                      [(local[j], samples[bone][j][1][i])
                       for j in range(len(frames))])
        for side in 'LR':
            for i in range(3):
                write(f'pose.bones["eye.{side}"].location', i,
                      [(local[j], eyes[j][1][i])
                       for j in range(len(frames))])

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
    # v14 F-03/F-04: furniture-clear lanes.  Hook/body/room walks
    # pass behind the RX table (y=1.22, table ends y=1.03);
    # MIT/wall walks pass in front of the TX table (y=0.62, table
    # ends y=0.40) and behind the partition.  No foot volume
    # intersects furniture in any phase.
    WALK_LANE = {'walk_hook': 1.22, 'walk_body': 1.22,
                 'walk_room': 1.22, 'walk_mit': 0.62,
                 'walk_wall': 0.62}
    STAND_LANE = [1.22, 1.22, 1.22, 1.22, 0.62, 0.62, 0.95, 0.95]
    # v14 F-01: facing before/after each walk; the turn happens
    # with steps during the first/last part of the walk itself
    # (head/torso lead via acting gaze), never as a 1-frame snap.
    WALK_TURN = {'walk_hook': (-68, -68), 'walk_body': (-68, 0),
                 'walk_room': (0, 0), 'walk_mit': (90, 90),
                 'walk_wall': (90, 90)}

    def body_state(self, t):
        """(instance, x, y, rot_z_deg, walk_segment|None)."""
        for wseg in core.WALK_SEGMENTS:
            if wseg[1] <= t < wseg[2]:
                rz_walk = -90 if wseg[4] < 0 else 90
                rz0, rz1 = self.WALK_TURN[wseg[0]]
                dur = wseg[2] - wseg[1]
                turn_in = min(0.55, dur * 0.45)
                turn_out = min(0.65, dur * 0.55)
                if t < wseg[1] + turn_in:
                    rz = lerp(rz0, rz_walk,
                              seg(t, wseg[1], wseg[1] + turn_in))
                elif t > wseg[2] - turn_out:
                    rz = lerp(rz_walk, rz1,
                              seg(t, wseg[2] - turn_out, wseg[2]))
                else:
                    rz = rz_walk
                return (wseg[0], core.walk_x(wseg, t),
                        self.WALK_LANE[wseg[0]], rz, wseg)
        for i, (t0, t1, x, rz, _note) in enumerate(core.STAND_SPANS):
            if t0 <= t < t1:
                return 'stand', x, self.STAND_LANE[i], rz, None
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
        'V7-07': ((1.62, -1.90, 1.55), (1.62, 1.75, 1.25), 38),
        'V7-08': (None, None, 40),          # track body, CSI behind
        'V7-09': ((1.85, -1.55, 1.42), (1.85, 1.18, 1.12), 48),  # v14 F-10 head below HUD
        'V7-10': ((1.55, -3.55, 1.80), (1.75, -0.70, 1.25), 30),  # v14 F-09 scale reference
        'V7-11': ((-3.30, -3.30, 2.20), (0.90, 0.85, 1.25), 22),
        'V7-12': (None, None, 41),          # track body
        'V7-13': ((0.62, -2.40, 1.55), (0.42, 0.95, 0.82), 41),
        'V7-14': ((0.95, -2.80, 1.70), (0.95, 0.20, 0.85), 37),
        'V7-15': ((0.15, -2.35, 1.55), (0.15, 0.95, 0.82), 41),
        'V7-16': ((-1.94, -2.60, 1.75), (-1.94, 1.15, 1.30), 32),
        'V7-17': ((-0.95, -4.40, 2.00), (-1.40, 0.35, 1.45), 22),
        'V7-18': ((-1.45, -3.15, 1.85), (-1.65, -0.20, 1.35), 38),  # v14 F-09
        'V7-19': ((-3.20, -3.20, 2.25), (0.90, 0.80, 1.35), 22),
        'V7-20': ((0.45, -2.35, 1.55), (0.45, 0.95, 0.82), 41),
        'V7-21': ((0.00, -2.15, 2.95), (0.00, 2.42, 3.02), 24),
        'V7-22': ((0.30, -2.60, 1.90), (0.35, 0.80, 0.82), 35),
        'V7-23': ((1.60, -3.50, 1.75), (1.80, -0.75, 1.25), 28),  # v14 F-09
    }
    # sub-framings inside a shot, each on its naming word:
    # (t_start, pos, look, lens) dolly 0.4 s from previous sub-frame
    SUBCAM = {
        # explainer entry: zoom INTO the machine on its naming
        # word, internal exploded analysis inside, exit to wide
        # realistic scale next shot (Thanasis 2026-12-20 13:40)
        'V7-01': [(W['router'], (-1.45, -0.95, 1.45), (-1.45, 0.08, 1.00), 40)],
        'V7-06': [(W['measures'] - 0.85, (1.98, -0.45, 0.98), (1.98, 0.66, 0.68), 40)],  # explainer entry at shot start, measures-0.85 (was hardcoded v12 10.95)
        'V7-04': [(W['furniture'], (1.55, -2.15, 1.75), (2.15, 1.80, 1.15), 30)],
        'V7-05': [(W['people'], (-0.10, -2.35, 1.55), (-0.35, 0.95, 0.80), 41)],
        'V7-16': [(W['receivers'], (1.94, -2.60, 1.75), (1.94, 1.15, 1.30), 32)],
        'V7-20': [(W['security'], (-0.40, -2.60, 1.65), (-0.20, 1.00, 1.00), 34),
                  (W['occupancy'], (0.45, -2.60, 1.65), (0.55, 0.95, 0.80), 41)],
        # v14 F-18: wide chapters get a motivated push-in on the
        # sentence that changes meaning, never decorative drift
        'V7-17': [(W['training'], (-0.20, -3.20, 1.85), (-0.60, 1.20, 1.25), 28),
                  (67.684, (0.10, -2.70, 1.70), (0.15, 0.95, 0.90), 34)],
        'V7-19': [(W['presence'], (-0.60, -2.90, 1.80), (0.45, 0.95, 0.95), 32)],
        'V7-22': [(W['ripple_payoff'], (0.30, -2.15, 1.75), (0.45, 0.95, 0.90), 38)],
    }
    TRACK_SHOTS = {'V7-03', 'V7-08', 'V7-12', 'V7-13', 'V7-14'}

    def _cam_for_shot(self, shot_id, t, bx):
        if shot_id in self.TRACK_SHOTS:
            lens = self.CAM[shot_id][2]
            _n, _x, by, _rz, _s = self.body_state(t)
            return ((bx + 0.25, by - 3.70, 1.45), (bx, by, 0.78), lens)
        pos, look, lens = self.CAM[shot_id]
        cur = (pos, look, lens)
        for t0, p2, l2, lens2 in self.SUBCAM.get(shot_id, []):
            if t >= t0:
                u = seg(t, t0, t0 + 0.65)  # v14 F-24 eased moves
                cur = (lerp3(cur[0], p2, u), lerp3(cur[1], l2, u),
                       lerp(cur[2], lens2, u))
        return cur

    def cam_at(self, t, bx=0.45):
        shot = core.shot_at(t)
        pos, look, lens = self._cam_for_shot(shot[0], t, bx)
        # motivated arrival: 0.45 s dolly from previous shot framing,
        # unless this shot is a declared hard cut (then it cuts)
        idx = core.SHOTS.index(shot)
        if idx > 0 and shot[6] != 'cut' and shot[0] not in {'V7-10','V7-23'} and t - shot[1] < 0.65:
            prev = core.SHOTS[idx - 1]
            ppos, plook, plens = self._cam_for_shot(prev[0], shot[1] - 0.01, bx)
            u = seg(t, shot[1], shot[1] + 0.65)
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
        """Estimation skeleton from the SAME gait model as the body
        (foot_target contacts, counter-swing arms, stabilised head),
        lagging by SKELETON_LAG_S.  Readout plane in front of wall."""
        seg4 = core.WALK_SEGMENTS[4]
        lag_x = body_x - core.ROOT_SPEED * core.SKELETON_LAG_S * 0.55
        # v14 F-11: readout plane just in front of the partition
        # (body lane y=0.62), heights matched to the body so it
        # reads as the body's estimate, not a taller tripod
        y = 0.30
        phase = core.walk_phase(t, seg4[1])
        bob = core.bob_z(t, seg4[1]) * 0.8
        pelvis = (lag_x, y, 0.97 + bob)
        chest = (lag_x + 0.03, y, 1.36 + bob)
        neck = (lag_x + 0.05, y, 1.52 + bob * 0.5)
        head = (lag_x + 0.06, y, 1.64 + bob * 0.4)
        joints = dict(pelvis=pelvis, chest=chest, neck=neck, head=head)
        for side, tag, yoff in (('L', 'n', -0.03), ('R', 'f', 0.05)):
            fx, fy, fz, _pitch = core.foot_target(phase, side)
            ank = (lag_x - fy * core.RIG_SCALE * 0.88, y + yoff,
                   0.07 + fz * core.RIG_SCALE)
            hip = (lag_x, y + yoff, 0.94 + bob)
            # knee: midpoint pushed forward (walking +x), bend from
            # swing lift so stance knee is near-straight
            knee = ((hip[0] + ank[0]) / 2 + 0.06 + fz * 1.2,
                    y + yoff, (hip[2] + ank[2]) / 2)
            joints[f'hip_{tag}'] = hip
            joints[f'knee_{tag}'] = knee
            joints[f'ank_{tag}'] = ank
        swing = 2 * math.pi * (phase - 0.182)
        for tag, yoff, amp, lag in (('n', -0.03, 0.17, 0.0),
                                    ('f', 0.05, 0.15, math.pi)):
            sh = (chest[0], y + yoff, 1.46 + bob)
            el = (sh[0] + amp * math.cos(swing - lag), y + yoff,
                  1.18 + bob)
            wr = (el[0] + amp * 0.7 * math.cos(swing - lag - 0.45),
                  y + yoff, 0.93 + bob)
            joints[f'sh_{tag}'] = sh
            joints[f'el_{tag}'] = el
            joints[f'wr_{tag}'] = wr
        return joints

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
                    # v12: rig carries translation only.  Pelvis yaw/
                    # roll, chest counter-rotation, head stabilisation
                    # and arm counter-swing live in the acting action;
                    # whole-rig roll/lean/breath-scale wiggle deleted.
                    rig.location = (bx, by + sway * direction, bob)
                    rig.scale = (core.RIG_SCALE,) * 3
                    rig.rotation_euler = (0, 0, math.radians(rz))
                    # IK foot planting: stance foot world-stationary,
                    # swing arc with clearance, heel-toe roll.  Feet
                    # under hips (v12 step width), sway compensated.
                    phase = core.walk_phase(t, t0)
                    for side in 'LR':
                        rig.pose.bones[f'thigh_parent.{side}']['IK_FK'] = 0.0
                        fx, fy, fz, pitch = core.foot_target(phase, side)
                        rest_x = 0.195 if side == 'L' else -0.195
                        pb = rig.pose.bones[f'foot_ik.{side}']
                        pb.location = ((fx - rest_x)
                                       - sway / core.RIG_SCALE,
                                       fy + 0.012,
                                       fz - bob / core.RIG_SCALE
                                       + max(0.0, math.sin(math.radians(pitch))) * 0.14)
                        pb.rotation_mode = 'XYZ'
                        pb.rotation_euler = (math.radians(pitch), 0,
                                             math.radians(5 if side == 'L' else -6))
                else:
                    # v12 standing: feet planted asymmetric stagger,
                    # COM weight shift + pelvis settle from the cue
                    # sheet, compensated at the IK feet so contacts
                    # never slide; breath is in chest/shoulders/head
                    # acting keys, never whole-body scale.
                    st = core.acting_state(t)
                    weight, drop = st['weight'], st['drop'] + 0.002 * breath
                    rzr = math.radians(rz)
                    rig.location = (bx + weight * math.cos(rzr),
                                    by + weight * math.sin(rzr), -drop)
                    rig.scale = (core.RIG_SCALE,) * 3
                    rig.rotation_euler = (0, 0, rzr)
                    for side, fx, fy, toe in (('L', 0.130, -0.060, 6),
                                              ('R', -0.160, 0.050, -7)):
                        rig.pose.bones[f'thigh_parent.{side}']['IK_FK'] = 0.0
                        rest_x = 0.195 if side == 'L' else -0.195
                        pb = rig.pose.bones[f'foot_ik.{side}']
                        pb.location = ((fx - rest_x)
                                       - weight / core.RIG_SCALE,
                                       fy + 0.012,
                                       drop / core.RIG_SCALE)
                        pb.rotation_mode = 'XYZ'
                        pb.rotation_euler = (0, 0, math.radians(toe))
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
        # v14 F-21: privacy stays dark in mood, never unreadable;
        # timeline shot gets a readable base, ramped not stepped
        tl = seg(t, SHOT_T['V7-21'], SHOT_T['V7-21'] + 0.8) * \
            (1 - seg(t, SHOT_T['V7-22'], SHOT_T['V7-22'] + 0.8))
        self._set(self.lights['key'].data, 'energy', se.RIG['key'][1] * 0.95 * (1 - 0.12 * privacy) * (1 - 0.08 * caveat) * (1 + 2.20 * tl))
        self._set(self.lights['fill'].data, 'energy', se.RIG['fill'][1] * 1.05 * (1 - 0.15 * privacy) * (1 + 2.60 * tl))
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
                cue = max(cue, dt / 0.12 if dt < 0.12
                          else math.exp(-(dt - 0.12) / 0.22))
        self.lights['cue'].location = (look[0] + (pos[0] - look[0]) * 0.30,
                                       look[1] + (pos[1] - look[1]) * 0.30,
                                       look[2] + 0.55)
        self._set(self.lights['cue'].data, 'energy', 40.0 * cue)  # v14 F-19 no flash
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
        # ---- v12 signal: volumetric |E|^2 interference field.
        # Same multipath set feeds the volume shader and CSI bars.
        # No beam tubes, dotted particles or packet ball.
        surfaces = {'walls': (-1.85, 2.42, 2.15),
                    'furniture': (2.15, 1.80, 1.38),
                    'floors': (0.15, -0.55, 0.06),
                    'people': torso}
        ray_set = core.ray_paths(self.tx, self.rx, torso, surfaces)
        wall_vis = seg(t, W['wall'] - 0.78, W['wall']) * \
            (1 - seg(t, SHOT_T['V7-15'], SHOT_T['V7-15'] + 0.25))
        field_shots = {'V7-01', 'V7-02', 'V7-03', 'V7-04', 'V7-05', 'V7-06',
                       'V7-08', 'V7-11', 'V7-12', 'V7-13', 'V7-14', 'V7-15',
                       'V7-16', 'V7-17', 'V7-19', 'V7-20', 'V7-22'}
        if shot[0] in field_shots:
            self._hide(self.field_volume, False)
            self.field_volume.hide_viewport = False
            # gain: field is subject in field shots, stronger in
            # explainer close-ups and through-wall, quieter behind
            # the breathing chest macro so the body stays subject
            # v14 F-06: explainer gain capped (was 10.0 -> cyan
            # washout erasing the subtitle) and blended across
            # shot boundaries so gain never steps in one frame
            gain = 1.0
            if shot[0] == 'V7-01':
                gain = 1.05 + 0.25 * pulse(t, W['camera'], W['camera'] + 0.75)
            elif shot[0] == 'V7-06':
                gain = 3.0
            elif shot[0] == 'V7-02':
                gain = 1.9
            elif shot[0] in {'V7-03', 'V7-05'}:
                # v13 timing calibration: same field model, but the
                # body/floor shots now sample the envelope phase
                # where gain 1.0 fell under the cyan measurement
                # threshold (QC S1 core 4/12px).  Gain 1.9 overshot
                # the share band in stills (V7-03 median 0.246 >
                # 0.20); 1.30 is the calibrated value.
                gain = 1.30
            elif shot[0] == 'V7-08':
                gain = 1.7
            elif shot[0] == 'V7-14':
                gain = 1.9
            elif shot[0] == 'V7-15':
                gain = 1.1
            elif shot[0] == 'V7-16':
                gain = 1.5
            elif shot[0] in {'V7-13', 'V7-17'}:
                gain = 1.4
            elif shot[0] == 'V7-22':
                gain = 1.10
            _idx = core.SHOTS.index(shot)
            if _idx > 0 and t - shot[1] < 0.6:
                _prev_gain = {'V7-06': 1.30, 'V7-02': 1.05,
                              'V7-03': 1.9, 'V7-13': 1.0,
                              'V7-14': 1.4, 'V7-17': 1.5}.get(
                                  shot[0], gain)
                gain = lerp(_prev_gain, gain,
                            seg(t, shot[1], shot[1] + 0.6))
            # named-surface emphasis: envelope bursts keep arriving;
            # the named reflection is already in the field as an
            # image source, so no line is drawn to it
            gain *= 1.35  # v14 feather compensation, washout-capped
            gain *= 1.0 + 1.8 * pulse(t, W['sensor'], W['sensor'] + 0.8)
            self.fu_time.outputs[0].default_value = t
            self.fu_gain.outputs[0].default_value = gain
            self.fu_wall.outputs[0].default_value = wall_vis
            self.fu_body.inputs['X'].default_value = torso[0]
            self.fu_body.inputs['Y'].default_value = torso[1]
            self.fu_body.inputs['Z'].default_value = torso[2]
            # packet envelope: request leaves TX, feedback leaves RX
            if W['feedback'] <= t < W['presence'] + 0.5:
                centre = self.rx
                env_t = t - W['feedback']
            elif W['request'] <= t < W['feedback']:
                centre = self.tx
                env_t = t - W['request']
            else:
                centre = self.tx
                env_t = t
            self.fu_env_c.inputs['X'].default_value = centre[0]
            self.fu_env_c.inputs['Y'].default_value = centre[1]
            self.fu_env_c.inputs['Z'].default_value = centre[2]
            self.fu_env_r.outputs[0].default_value = \
                core.envelope_radius(env_t)
        else:
            self._hide(self.field_volume, True)
        # ---- CSI bars: |H(f_k)| from the SAME multipath set.
        # Breath rotates the body-scatter phase; walking moves the
        # scatterer.  No painted pulse, no per-call normalisation.
        csi_shots = {'V7-07', 'V7-08', 'V7-09', 'V7-22'}
        csi_on = 1.0 if shot[0] in csi_shots else 0.0
        if shot[0] == 'V7-20' and t < W['security']:
            csi_on = 1.0
        if csi_on > 0.02:
            heights = core.csi_heights(self.tx, self.rx, torso,
                                       breath=breath)
            for bar, row, k in self.csi_bars:
                h = (0.08 + 0.42 * heights[k] * (0.82 + 0.06 * row)) * (1.0 + 2.4 * pulse(t, W['csi'], W['csi'] + 0.8))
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
        self.alert_bar.scale = (alert * 2.6, 3.6, 3.6)
        self.alert_dot.scale = (3.6 * alert, 3.6 * alert, 3.6 * alert)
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
            s = 0.22 + 0.34 * shown[n]  # v14 F-11 joint size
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
            o.scale = (0.010, 0.010, max(d.length, 0.001))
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
            appear = seg(t, W['twentyfour'] + i * 0.028,
                         W['twentyfour'] + i * 0.028 + 0.08)
            vis = appear * (1 - seg(t, SHOT_T['V7-17'], SHOT_T['V7-17'] + 0.73))
            self._hide(m, vis <= 0.02)
            if vis <= 0.02:
                continue
            m.location = (bx + dx + core.acting_state(t)['weight'],
                          by - 0.16, z + (0.012 * breath if z > 0.9 else 0.0))
            s = 0.50 + 0.95 * vis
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
            s = 0.5 + 1.0 * lit  # v14 F-15 tip stays in frame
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
            self._hide(self.cond_labels[i], vis <= 0.02)
            if vis <= 0.02:
                continue
            pl.scale = (vis, 1, vis)
            bar.scale = (vis, 1, 1)
        # document / stamp / seal
        doc_vis = 0.55 + 0.45 * seg(t, SHOT_T['V7-18'], SHOT_T['V7-18'] + 0.50)  # v14 F-19 no dark dip
        self._hide(self.doc, doc_vis <= 0.02)
        for ln in self.doc_lines:
            self._hide(ln, doc_vis <= 0.02)
        stamp_down = pulse(t, W['standard'] - 0.28, W['standard'] + 0.42)
        stamp_vis = seg(t, W['standard'] - 1.15, W['standard'] - 0.15) * (1 - seg(t, SHOT_T['V7-19'] - 1.0, SHOT_T['V7-19'] - 0.4))
        self._hide(self.stamp, stamp_vis <= 0.02)
        self._hide(self.stamp_handle, stamp_vis <= 0.02)
        # v14 F-19: stamp enters by descending, scaling in with
        # its approach instead of popping at full size
        _ss = 0.35 + 0.65 * stamp_vis
        self.stamp.scale = (_ss, _ss, _ss)
        self.stamp_handle.scale = (_ss, _ss, _ss)
        sz = lerp(1.62, 1.30, seg(t, W['standard'] - 0.28, W['standard'])) \
            + 0.32 * seg(t, W['standard'] + 0.08, W['standard'] + 0.42)
        self.stamp.location.z = sz
        self.stamp_handle.location.z = sz + 0.27
        seal_vis = seg(t, W['standard'], W['standard'] + 0.2) * (1 - seg(t, SHOT_T['V7-19'] - 1.0, SHOT_T['V7-19'] - 0.4))
        for s in self.seal:
            self._hide(s, seal_vis <= 0.02)
            if seal_vis > 0.02:
                s.scale = (seal_vis, 1, seal_vis)
        # routine timeline writes itself on 'routines'; labels
        # land on sleep/leave/return themselves (v14 F-21)
        for i, tick in enumerate(self.timeline):
            vis = seg(t, W['routines'] + i * 0.11, W['routines'] + i * 0.11 + 0.15) \
                * (1 - seg(t, SHOT_T['V7-22'], SHOT_T['V7-22'] + 0.63))
            self._hide(tick, vis <= 0.02)
            if vis <= 0.02:
                continue
            tick.scale = (1.35, 1, max(vis, 0.02) * 1.25)
        self._hide(self.timeline_base, not (W['routines'] <= t < SHOT_T['V7-22'] + 0.63))
        for lab, t0 in zip(self.timeline_labels,
                           (W['routines'], W['routines'] + 0.75,
                            W['routines'] + 1.325)):
            self._hide(lab, not (t0 <= t < SHOT_T['V7-22'] + 0.63))
        # toggle flips on 'enabled', glow confirms state
        flip = seg(t, W['enabled'], W['enabled'] + 0.16)
        self.toggle_knob.location.x = lerp(1.94, 2.22, flip)
        self._hide(self.toggle_glow, flip <= 0.02)
        self.toggle_glow.scale = (flip, 4.2, 4.2)
        self.toggle_knob.scale = (1.6, 1.6, 1.6)
        # PC v5 profile (Thanasis 2026-12-20 04:45: same as RX580
        # PC render, slightly better 1080p, nothing crazy, no extra
        # motion blur/ray tracing): Eevee TAA16, RT off, soft shadows
        # default, DOF f/5.6, volumetrics only for v6 signal field.
        ee = self.sc.eevee
        self._set(ee, 'volumetric_samples',
                  (24 if LEAN else 32) if shot[0] in field_shots else 1)
        if not getattr(self, '_eevee_tail_done', False):
            self._eevee_tail_done = True
            ee.volumetric_tile_size = '8'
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
        'V7-20': ['lamp', 'sofa', 'gateway', 'lab', 'cond', 'doc', 'timeline',
                  'wallpart', 'regions', 'skeleton'],
        'V7-21': ['lamp', 'sofa', 'gateway', 'csi', 'csi_plinth', 'lab',
                  'cond', 'doc', 'wallpart', 'regions', 'skeleton', 'router', 'rx'],
        'V7-22': ['lamp', 'gateway', 'lab', 'cond', 'doc', 'timeline', 'wallpart',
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
        self._hide(self.ripple_label, shot_id not in {'V7-01', 'V7-22'})
        self._hide(self.sep_label, not (shot_id == 'V7-18' and t >= W['september']))
        self._hide(self.weaker_label, not (shot_id == 'V7-14' and t >= W['thousand']))
        self._hide(self.tx_label, shot_id != 'V7-16')
        self._hide(self.rx_label, shot_id != 'V7-16')
        if shot_id != 'V7-17':
            for lab in self.cond_labels:
                self._hide(lab, True)
        if shot_id != 'V7-21':
            for lab in self.timeline_labels:
                self._hide(lab, True)
        # v14 F-08: no isolated arm at frame edge in V7-04;
        # the named wall/furniture is the subject there
        body_hidden = shot_id in {'V7-01', 'V7-04', 'V7-07', 'V7-18',
                                  'V7-21', 'V7-23', 'V7-10'}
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
        _n, _x, _by, _rz, _s = self.body_state(t)
        person = ((bx, _by, core.HEIGHT_M / 2), (0.58, 0.45, core.HEIGHT_M))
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
