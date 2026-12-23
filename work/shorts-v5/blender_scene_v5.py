"""Storyloom v5 Wi-Fi — one dark room, v3 materials/set/router, causal choreography.

Image source of truth is v3: this scene imports workflow/blender_signal/
signal_explainer.py verbatim for palette(), Scene.room(), Scene.router(),
lights rig and AgX grade. No pastel, no low-poly mannequin, no signal
circles/rings/spheres: signal is straight multipath beam segments only.
Body is the repo MPFB human (dark suit), skeleton is an estimation overlay
with lag, wall occludes the body while the skeleton readout continues.

Choreography is a deterministic function of time apply(t): every state
change is bound to a named word/mechanism (see storyboard.json /
motivation-manifest.json). No modulo/parity/gap-filler/camera cycles.
Cuts only at MIT (27.386), Carnegie Mellon (36.051), standard (49.295)
and the privacy darken (62.419, same frame, light change only).
"""
from __future__ import annotations
import argparse, math, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "workflow" / "blender_signal"))
sys.path.insert(0, str(REPO / "tools" / "blender" / "models"))
import signal_explainer as se  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

FPS = 30
DUR = 73.041

# word anchors (v3 transcript, exact)
W = dict(moving=2.140, body=4.407, bounces=6.743, walls=7.293,
         furniture=7.893, floors=8.543, people=9.068, measures=10.219,
         csi=15.219, walk=15.763, changes=17.213, breathing=19.409,
         alerts=23.380, disrupted=25.680, further=28.611, mit=30.274,
         skeleton=33.299, wall=34.540, cmu=36.176, twentyfour=38.126,
         transmitters=39.540, receivers=40.540, lab=42.898,
         training=44.750, placement=45.325, access=46.725,
         standard=52.020, amendment=53.778, request=56.157,
         feedback=57.557, presence=58.532, wellness=59.548,
         security=60.623, occupancy=61.298, routines=63.744,
         sensor=69.320, check=69.754, enabled=71.254)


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


class V5:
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
        sc.render.use_motion_blur = False
        ee = sc.eevee
        for attr, val in [('use_shadow', True), ('use_soft_shadows', True),
                          ('use_ssr', True), ('use_gtao', True),
                          ('gtao_distance', 0.6), ('use_raytracing', True)]:
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
        sc.view_settings.exposure = -0.55
        self.sc = sc
        S = se.Scene('wifi_v5')
        self.S = S
        P = S.P
        # extra v3-family materials (same recipe function as v3)
        P['beam_cyan'] = se.mat('v5_beam_cyan', se.SIGNAL_CYAN, 0.3,
                                emit=se.SIGNAL_CYAN, emit_strength=1.9,
                                alpha=0.82, noise_scale=14, noise_amt=0.1,
                                bump=0.02, seed=71)
        P['beam_warm'] = se.mat('v5_beam_warm', (0.75, 0.55, 0.32, 1), 0.3,
                                emit=(0.85, 0.58, 0.30, 1), emit_strength=1.7,
                                alpha=0.9, noise_scale=14, noise_amt=0.1,
                                bump=0.02, seed=72)
        P['beam_dim'] = se.mat('v5_beam_dim', se.SIGNAL_CYAN, 0.35,
                               emit=se.SIGNAL_CYAN, emit_strength=0.55,
                               alpha=0.45, noise_scale=14, noise_amt=0.1,
                               bump=0.02, seed=73)
        P['joint'] = se.mat('v5_joint', (0.9, 0.62, 0.28, 1), 0.3,
                            emit=(1.0, 0.62, 0.25, 1), emit_strength=2.4,
                            noise_scale=12, noise_amt=0.08, bump=0.02, seed=74)
        P['bone'] = se.mat('v5_bone', (0.65, 0.78, 0.85, 1), 0.35,
                           emit=(0.45, 0.70, 0.85, 1), emit_strength=1.5,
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
        self.build_set(human_dir)
        self.build_lights_camera()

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
        S.box('door', (-2.75, 2.44, 1.45), (0.95, 0.09, 2.9),
              P['wood_walnut'], 'set', 'background', bevel=0.02)
        S.sphere('door_knob', (-2.42, 2.36, 1.42), 0.045, P['alu'],
                 'dressing', 'background')
        # TX router anchor (v3, lid held open statically: PCB anatomy visible,
        # no explode-by-progress animation)
        tips = S.router(cx=-1.45, cy=0.05, cz=1.13, lid_open=False)
        lid = bpy.data.objects['router_lid']
        lid.location = (-1.45, 1.02, 1.62)
        lid.rotation_euler = (math.radians(-62), 0, 0)
        self.tx = (-1.45, 0.62, 2.42)          # centre antenna tip area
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
        self.rx = (1.98, 0.95, 1.95)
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
        self.toggle_knob = S.sphere('toggle_knob', (1.94, -1.12, 1.28), 0.080,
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
        self.packet = S.sphere('packet_ball', (0, 0, -5), 0.085, P['hidden'],
                               'hidden', 'midground', animated=True)
        # skeleton estimation overlay (joints + bones)
        self.joint_names = ['pelvis', 'chest', 'neck', 'head',
                            'sh_n', 'el_n', 'wr_n', 'sh_f', 'el_f', 'wr_f',
                            'hip_n', 'knee_n', 'ank_n', 'hip_f', 'knee_f', 'ank_f']
        self.joints = {n: S.sphere(f'joint_{n}', (0, 0, -5), 0.075, P['joint'],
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
        region_xy = []
        for i in range(24):
            col = i % 4
            row = i // 4
            x = -0.27 + col * 0.18
            z = 2.02 - row * 0.30
            if row == 0:
                x *= 0.45
            if row >= 4:
                x = -0.16 + (col % 2) * 0.32 + (0.05 if col >= 2 else -0.05)
            region_xy.append((x, z))
            m = S.sphere(f'region_{i:02d}', (0, 0, -5), 0.042, P['region'],
                         'signal', 'midground', animated=True)
            m.scale = (1, 0.45, 1)
            self.regions.append((m, x, z))
        self.build_body(human_dir)

    def build_body(self, human_dir):
        import human3d
        coll = self.sc.collection
        self.people = {}
        # standing instance + three walking instances (one per walk segment,
        # so each walk cycle starts on its causing word)
        stand = human3d.instance('student', human_dir, 'stand', coll, variant=1)
        human3d.set_pose(stand, 'stand', 1)
        self.people['stand'] = stand
        for name, start_t in (('walk_hook', 2.0), ('walk_room', W['walk']),
                              ('walk_mit', 27.386)):
            inst = human3d.instance('student', human_dir, name, coll, variant=1)
            human3d.set_pose(inst, 'stand', 1)
            human3d.play_walk(inst, int(start_t * FPS) + 1)
            self.people[name] = inst
        for m in bpy.data.materials:
            if 'hair' in m.name.lower() and m.use_nodes:
                for nd in m.node_tree.nodes:
                    if nd.type == 'BSDF_PRINCIPLED':
                        nd.inputs['Base Color'].default_value = (0.05, 0.035, 0.025, 1)
        for inst in self.people.values():
            rig = inst['rig']
            rig.scale = (1.34, 1.34, 1.34)

    def build_lights_camera(self):
        world = bpy.data.worlds.new('world')
        self.sc.world = world
        world.use_nodes = True
        bg = world.node_tree.nodes['Background']
        bg.inputs[0].default_value = se.RIG['world'] + (1,)
        bg.inputs[1].default_value = 0.32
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
        """(instance, x, y, rot_z_deg) — position changes only on causing words."""
        if t < W['moving']:
            return 'stand', 1.95, 0.95, -68
        if t < 2.90:  # one step on 'moving'
            return 'walk_hook', lerp(1.95, 1.62, seg(t, W['moving'], 2.90)), 0.95, -90
        if t < W['body']:
            return 'stand', 1.62, 0.95, -68
        if t < 5.70:  # body reveal: enters the TX->RX path on 'body'
            return 'walk_hook', lerp(1.62, 0.45, seg(t, W['body'], 5.70)), 0.95, -90
        if t < W['walk']:
            return 'stand', 0.45, 0.95, 0
        if t < 18.109:  # walk through the room; pattern changes with steps
            return 'walk_room', lerp(0.45, 1.18, seg(t, W['walk'], 18.109)), 0.95, 90
        if t < 27.386:
            return 'stand', 1.18, 0.95, 0
        if t < 36.051:  # MIT lab walk (behind wall after 33.765)
            return 'walk_mit', lerp(-1.20, 0.80, seg(t, 27.386, 36.051)), 0.95, 90
        if t < 49.295:
            return 'stand', 0.15, 0.95, 0
        if t < 59.048:
            return 'stand', 1.30, 1.05, 0
        return 'stand', 0.45, 0.95, 0

    def cam_at(self, t):
        WS = ((0.10, -6.35, 2.55), (0.0, 0.65, 1.58), 56)
        if t < 5.843:
            return WS  # locked hook
        if t < 12.669:  # track along the signal path TX->surfaces->RX
            x = seg(t, 5.843, 12.669)
            return (lerp3((-0.80, -6.7, 2.68), (0.95, -6.7, 2.68), x),
                    lerp3((-0.85, 0.7, 1.55), (1.55, 0.8, 1.45), x), 46)
        if t < 15.763:  # push-in to CSI bars, stops on the naming
            x = seg(t, 12.669, W['csi'])
            return (lerp3((0.95, -6.7, 2.68), (1.50, -4.4, 2.42), x),
                    lerp3((1.55, 0.8, 1.45), (1.58, 1.35, 1.45), x), 50)
        if t < 16.60:  # one pull-back: body re-enters frame for walk/breath
            x = seg(t, 15.763, 16.60)
            return (lerp3((1.50, -4.4, 2.42), WS[0], x),
                    lerp3((1.58, 1.35, 1.45), WS[1], x), lerp(50, 44, x))
        if t < 27.386:
            return WS  # locked: walk/breath/alert contrast in one frame
        if t < 36.051:  # MIT lateral track locked to the walking body
            x = seg(t, 27.386, 36.051)
            return (lerp3((-0.80, -6.9, 2.72), (0.50, -6.9, 2.72), x),
                    lerp3((-0.75, 0.7, 1.42), (0.65, 0.7, 1.42), x), 44)
        if t < 39.315:
            return WS  # CMU locked, regions counted
        if t < 42.173:  # pull-back reveals 3 TX + 3 RX frame
            x = seg(t, 39.315, 41.0)
            return (lerp3(WS[0], (0.10, -7.9, 2.92), x), WS[1], 47)
        if t < 49.295:
            return ((0.10, -7.9, 2.92), WS[1], 47)  # caveat locked
        if t < 54.953:  # standard: push to document, hold on 802.11bf
            x = seg(t, 49.295, W['standard'])
            return (lerp3((-0.35, -6.6, 2.72), (-1.45, -3.9, 2.15), x),
                    lerp3((-0.9, 0.2, 1.35), (-1.76, -0.42, 1.48), x), 50)
        if t < 56.157:  # pull back to the two devices for request/feedback
            x = seg(t, 54.953, 56.157)
            return (lerp3((-1.45, -3.9, 2.15), WS[0], x),
                    lerp3((-1.76, -0.42, 1.48), WS[1], x), lerp(50, 47, x))
        if t < 67.795:
            return WS  # packets / uses / privacy locked; light changes, not camera
        if t < W['sensor'] + 0.45:  # payoff pull-back: whole room is the sensor
            x = seg(t, 67.795, W['sensor'] + 0.45)
            return (lerp3(WS[0], (0.10, -8.2, 3.02), x), WS[1], 47)
        if t < 71.30:  # final push to gateway toggle, then locked hold
            x = seg(t, W['check'], 71.30)
            return (lerp3((0.10, -8.2, 3.02), (1.86, -4.05, 1.98), x),
                    lerp3(WS[1], (2.08, -1.02, 1.30), x), lerp(47, 52, x))
        return ((1.86, -4.05, 1.98), (2.08, -1.02, 1.30), 52)

    def set_beam(self, name, a, b, radius, grow=1.0):
        o = self.beams[name]
        if grow <= 0.001 or radius <= 0.0005:
            o.hide_render = True
            return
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
        """Analytic walking skeleton, lagging the body (estimation, not camera)."""
        lag_x = body_x - 0.16
        y = -0.28  # readout plane in front of the wall
        phase = (t - 27.386) * 3.4
        s, c = math.sin(phase), math.cos(phase)
        bob = 0.035 * abs(math.cos(phase))
        pelvis = (lag_x, y, 1.28 + bob)
        chest = (lag_x + 0.06, y, 1.78 + bob)
        neck = (lag_x + 0.09, y, 2.02 + bob)
        head = (lag_x + 0.13, y, 2.28 + bob)
        def limb(root, swing, upper, lower, lift):
            knee = (root[0] + swing * upper, y, root[2] - upper * 0.92)
            ank = (knee[0] - swing * lower * 0.55, y,
                   max(0.06, root[2] - upper * 0.92 - lower * 0.92 + lift))
            return knee, ank
        hip_n = (lag_x, y - 0.02, 1.24 + bob)
        hip_f = (lag_x - 0.03, y + 0.10, 1.24 + bob)
        knee_n, ank_n = limb(hip_n, s * 0.42, 0.58, 0.58, 0.10 * max(0, c))
        knee_f, ank_f = limb(hip_f, -s * 0.42, 0.58, 0.58, 0.10 * max(0, -c))
        sh_n = (chest[0], y - 0.03, 1.92 + bob)
        sh_f = (chest[0] - 0.03, y + 0.11, 1.92 + bob)
        el_n = (sh_n[0] - s * 0.30, y - 0.03, 1.48 + bob)
        wr_n = (el_n[0] - s * 0.18 + 0.08, y - 0.03, 1.10 + bob)
        el_f = (sh_f[0] + s * 0.30, y + 0.11, 1.48 + bob)
        wr_f = (el_f[0] + s * 0.18 + 0.08, y + 0.11, 1.10 + bob)
        return dict(pelvis=pelvis, chest=chest, neck=neck, head=head,
                    sh_n=sh_n, el_n=el_n, wr_n=wr_n, sh_f=sh_f, el_f=el_f,
                    wr_f=wr_f, hip_n=hip_n, knee_n=knee_n, ank_n=ank_n,
                    hip_f=hip_f, knee_f=knee_f, ank_f=ank_f)

    def apply(self, t):
        S, P = self.S, self.S.P
        # body
        name, bx, by, rz = self.body_state(t)
        for n, inst in self.people.items():
            rig = inst['rig']
            active = (n == name)
            rig.hide_render = not active
            for p in inst['parts']:
                p.hide_render = not active
            if active:
                breath = 0.0
                if W['breathing'] <= t < 20.755:
                    breath = 0.012 * math.sin((t - W['breathing']) * 2 * math.pi / 1.55)
                rig.location = (bx, by, breath)
                rig.rotation_euler = (0, 0, math.radians(rz))
        torso = (bx, by - 0.05, 1.55)
        # camera
        pos, look, lens = self.cam_at(t)
        self.cam.location = pos
        self.cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens = lens
        self.cam.data.dof.focus_distance = (Vector(look) - Vector(pos)).length
        # lights: lab cooler, caveat warmer/dimmer, occupancy practical up,
        # privacy darken, payoff restore. Energy changes only on meaning turns.
        lab = seg(t, 27.386, 28.2) * (1 - seg(t, W['lab'], 44.2))
        privacy = seg(t, 62.419, 63.1) * (1 - seg(t, 65.466, 66.2))
        caveat = seg(t, 42.173, 43.4) * (1 - seg(t, 49.295, 50.0))
        occ = seg(t, W['occupancy'], 61.9) * (1 - seg(t, 62.419, 63.1))
        self.lights['key'].data.energy = se.RIG['key'][1] * 0.42 * (1 - 0.45 * privacy) * (1 - 0.18 * caveat)
        self.lights['fill'].data.energy = se.RIG['fill'][1] * 0.5 * (1 - 0.55 * privacy)
        self.lights['rim'].data.energy = se.RIG['rim'][1] * 0.65 * (1 + 0.35 * lab) * (1 - 0.3 * privacy)
        self.lights['practical'].data.energy = se.RIG['practical'][1] * (1 + 1.15 * occ) * (1 - 0.5 * privacy)
        self.lights['key'].data.color = lerp3((1.0, 0.88, 0.72), (0.82, 0.90, 1.0), lab)
        # ---- beams
        direct_on = (t < 27.386) or (t >= 65.466)
        disturb = pulse(t, W['moving'], 2.90) + pulse(t, W['body'], 5.70)
        bend = (torso[0], torso[1], torso[2] + 0.16 * disturb)
        r_direct = 0.020 + 0.012 * disturb
        if 23.830 <= t < 27.386:  # recap: beams calm, no new event
            r_direct *= 1 - 0.55 * seg(t, W['disrupted'], 26.8)
        self.set_beam('direct_a', self.tx, bend, r_direct if direct_on else 0)
        self.set_beam('direct_b', bend, self.rx, r_direct if direct_on else 0)
        self.set_pulse('direct', [self.tx, bend, self.rx], t, 1.15, direct_on)
        # multipath surfaces light on their nouns, paths grow to RX
        paths = {
            'wall': (W['walls'], (-1.85, 2.42, 2.15)),
            'sofa': (W['furniture'], (2.15, 1.80, 1.38)),
            'floor': (W['floors'], (0.15, -0.55, 0.06)),
            'people': (W['people'], torso),
        }
        payoff = seg(t, 67.795, W['sensor'])
        for key, (t0, pt) in paths.items():
            on = seg(t, t0, t0 + 0.45) if t < 27.386 else 0.0
            on = max(on, payoff)
            if 15.763 <= t < 27.386 and key != 'people':
                on *= 0.35  # mechanism paths recede; body/CSI take over
            grow_a = seg(t, t0, t0 + 0.35) if t < 27.386 else payoff
            grow_b = seg(t, t0 + 0.30, t0 + 0.70) if t < 27.386 else payoff
            self.set_beam(f'{key}_a', self.tx, pt, 0.016 * on, grow_a)
            self.set_beam(f'{key}_b', pt, self.rx, 0.013 * on, grow_b)
            self.set_pulse(key, [self.tx, pt, self.rx], t, 1.5, on > 0.25)
        for key, (t0, _pt) in paths.items():
            surf_key = {'wall': 'walls', 'sofa': 'furniture',
                        'floor': 'floors', 'people': 'people'}[key]
            o = self.surf[surf_key]
            a = pulse(t, t0, t0 + 1.15)
            o.hide_render = a <= 0.02
            if not o.hide_render:
                base = {'walls': (0.85, 0.04, 0.85), 'furniture': (1.5, 0.5, 0.10),
                        'floors': (1.15, 0.85, 0.025), 'people': (0.62, 0.04, 1.25)}[surf_key]
                o.scale = (0.35 + 0.65 * a, 1, 0.35 + 0.65 * a)
                if surf_key == 'people':
                    o.location = (bx, by - 0.33, 1.55)
        # door beam only for the security state
        sec = pulse(t, W['security'], 61.298)
        self.set_beam('door_a', self.tx, (-2.55, 2.38, 1.55), 0.017 * sec,
                      seg(t, W['security'], W['security'] + 0.3))
        self.set_beam('door_b', (-2.55, 2.38, 1.55), self.rx, 0.013 * sec,
                      seg(t, W['security'] + 0.25, W['security'] + 0.6))
        # lab beams: MIT single radio path + CMU array paths
        mit = seg(t, 27.386, 28.1) * (1 - seg(t, 36.051, 36.4))
        wall_in = seg(t, 33.765, W['wall'])
        self.set_beam('lab_a', self.tx, (bx, by, 1.55),
                      0.019 * mit * (1 - 0.45 * wall_in))
        self.set_beam('lab_b', (bx, by, 1.55), self.rx,
                      0.015 * mit * (1 - 0.45 * wall_in))
        cmu = seg(t, 36.051, 36.8) * (1 - seg(t, 42.173, 43.2))
        self.set_beam('lab_c', (-1.94, 1.30, 2.05), (0.15, 0.90, 1.55),
                      0.014 * cmu)
        # packet request -> feedback (direction reversal is the information)
        req = seg(t, W['request'], W['feedback'])
        fb = seg(t, W['feedback'], W['presence'])
        if W['request'] <= t < W['feedback']:
            p = lerp3(self.tx, self.rx, req)
            self.packet.hide_render = False
            self.packet.location = (p[0], p[1] - 0.55, p[2] + 0.35)
            self.set_beam('packet', self.tx, self.packet.location, 0.014, 1)
        elif W['feedback'] <= t < W['presence'] + 0.5:
            p = lerp3(self.rx, self.tx, fb)
            self.packet.hide_render = False
            self.packet.location = (p[0], p[1] - 0.55, p[2] + 0.35)
            self.set_beam('packet', self.rx, self.packet.location, 0.014, 1)
        else:
            self.packet.hide_render = True
            self.set_beam('packet', self.tx, self.rx, 0)
        # ---- CSI bars: rise/lock on naming, walk disturbance, breath pulse
        csi_on = seg(t, 12.669, W['csi'])
        if t >= 27.386:
            csi_on = seg(t, W['wellness'], 60.2) * (1 - seg(t, 62.419, 63.0))
            csi_on = max(csi_on, payoff)
        walk_amp = seg(t, W['walk'], W['changes']) * (1 - seg(t, 18.109, 18.8))
        breath_amp = seg(t, W['breathing'], 19.9) * (1 - seg(t, 20.755, 21.4))
        for bar, row, k in self.csi_bars:
            base = 0.30 + 0.42 * abs(math.sin(k * 0.55 + row * 0.8))
            h = base
            if walk_amp > 0:
                h *= 1 + walk_amp * 0.85 * math.sin(t * 9.0 + k * 0.9 + row)
            if breath_amp > 0 and 8 <= k <= 15:
                h *= 1 + breath_amp * 0.38 * math.sin(
                    (t - W['breathing']) * 2 * math.pi / 1.55)
            h *= 0.12 + 0.88 * csi_on
            bar.hide_render = csi_on <= 0.02
            bar.scale = (1, 1, max(h, 0.03) / 0.5)
            bar.location.z = 1.02 + max(h, 0.03) / 2
        # RX LEDs respond when measurement locks / alert fires
        led_on = seg(t, W['measures'], W['measures'] + 0.4)
        for i, led in enumerate(self.rx_leds):
            s = 0.55 + 0.75 * led_on * (0.7 + 0.3 * math.sin(t * 5 + i * 1.7))
            led.scale = (s, s, s)
        # alert UI
        alert = seg(t, W['alerts'], W['alerts'] + 0.25) * (1 - seg(t, 26.8, 27.386))
        alert = max(alert, pulse(t, W['security'] + 0.35, 61.298))
        self.alert_bar.hide_render = alert <= 0.02
        self.alert_dot.hide_render = alert <= 0.02
        self.alert_bar.scale = (alert, 1, 1)
        # skeleton builds joint-by-joint on 'skeleton', walks behind wall
        skel_on = seg(t, W['skeleton'], W['skeleton'] + 0.15) * (1 - seg(t, 36.051, 36.35))
        joints = self.skeleton_joints(t, bx)
        order = ['pelvis', 'chest', 'neck', 'head', 'sh_n', 'el_n', 'wr_n',
                 'sh_f', 'el_f', 'wr_f', 'hip_n', 'knee_n', 'ank_n',
                 'hip_f', 'knee_f', 'ank_f']
        shown = {}
        for i, n in enumerate(order):
            appear = seg(t, W['skeleton'] + i * 0.045, W['skeleton'] + i * 0.045 + 0.12)
            shown[n] = appear * skel_on
            o = self.joints[n]
            o.hide_render = shown[n] <= 0.02
            o.location = joints[n]
            s = 0.4 + 0.6 * shown[n]
            o.scale = (s, s, s)
        for (a, b), o in self.bones.items():
            vis = min(shown[a], shown[b])
            if vis <= 0.02:
                o.hide_render = True
                continue
            o.hide_render = False
            va, vb = Vector(joints[a]), Vector(joints[b])
            d = vb - va
            o.location = (va + vb) / 2
            o.scale = (0.040, 0.040, max(d.length, 0.001))
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
        # wall partition slides in; body hidden behind it, skeleton continues
        wall_vis = seg(t, 33.765, W['wall']) * (1 - seg(t, 36.051, 36.3))
        self.wall_panel.hide_render = wall_vis <= 0.02
        self.wall_trim.hide_render = wall_vis <= 0.02
        wx = lerp(2.75, 0.55, seg(t, 33.765, W['wall']))
        self.wall_panel.location.x = wx
        self.wall_trim.location.x = wx
        self.wall_frame.hide_render = wall_vis <= 0.02
        self.wall_art.hide_render = wall_vis <= 0.02
        self.wall_frame.location.x = wx - 0.45
        self.wall_art.location.x = wx - 0.45
        # 24 regions counted on the body, exact stop at 24
        for i, (m, dx, z) in enumerate(self.regions):
            appear = seg(t, W['twentyfour'] + i * 0.045,
                         W['twentyfour'] + i * 0.045 + 0.10)
            vis = appear * (1 - seg(t, 42.173, 42.9))
            m.hide_render = vis <= 0.02
            m.location = (0.15 + dx, by - 0.34, z)
            s = 0.35 + 0.65 * vis
            m.scale = (s, 0.45 * s, s)
        # lab columns: CMU only, counted TX then RX, withdraw in caveat
        lab_vis = seg(t, 36.051, 36.7) * (1 - seg(t, W['lab'], 44.2))
        for side, i, unit, tip, ant in self.lab_units:
            unit.hide_render = lab_vis <= 0.02
            ant.hide_render = lab_vis <= 0.02
            t0 = (W['transmitters'] + i * 0.22) if side == 'tx' else \
                 (W['receivers'] + i * 0.22)
            lit = seg(t, t0, t0 + 0.18) * lab_vis
            tip.hide_render = lit <= 0.02
            s = 0.5 + 1.6 * lit
            tip.scale = (s, s, s)
            unit.scale = (1, 1, max(lab_vis, 0.02))
        for st in self.lab_stands:
            st.hide_render = lab_vis <= 0.02
        # condition plates appear only when named
        for i, (pl, bar) in enumerate(self.cond_plates):
            t0 = (W['training'], W['placement'], W['access'])[i]
            vis = seg(t, t0, t0 + 0.35) * (1 - seg(t, 49.295, 49.9))
            pl.hide_render = vis <= 0.02
            bar.hide_render = vis <= 0.02
            pl.scale = (vis, 1, vis)
            bar.scale = (vis, 1, 1)
        # document / stamp / seal
        doc_vis = seg(t, 49.295, 50.2)
        self.doc.hide_render = doc_vis <= 0.02
        for ln in self.doc_lines:
            ln.hide_render = doc_vis <= 0.02
        stamp_down = pulse(t, W['standard'] - 0.28, W['standard'] + 0.42)
        stamp_vis = seg(t, 51.3, 51.7) * (1 - seg(t, 54.4, 55.0))
        self.stamp.hide_render = stamp_vis <= 0.02
        self.stamp_handle.hide_render = stamp_vis <= 0.02
        sz = lerp(1.62, 1.30, seg(t, W['standard'] - 0.28, W['standard'])) \
            + 0.32 * seg(t, W['standard'] + 0.08, W['standard'] + 0.42)
        self.stamp.location.z = sz
        self.stamp_handle.location.z = sz + 0.27
        seal_vis = seg(t, W['standard'], W['standard'] + 0.2) * (1 - seg(t, 54.4, 55.0))
        for s in self.seal:
            s.hide_render = seal_vis <= 0.02
            s.scale = (seal_vis, 1, seal_vis)
        # routine timeline writes itself on 'routines'
        for i, tick in enumerate(self.timeline):
            vis = seg(t, W['routines'] + i * 0.11, W['routines'] + i * 0.11 + 0.15) \
                * (1 - seg(t, 65.466, 66.1))
            tick.hide_render = vis <= 0.02
            tick.scale = (1, 1, max(vis, 0.02))
        self.timeline_base.hide_render = not (W['routines'] <= t < 66.1)
        # toggle flips on 'enabled', glow confirms state
        flip = seg(t, W['enabled'], W['enabled'] + 0.35)
        self.toggle_knob.location.x = lerp(1.94, 2.22, flip)
        self.toggle_glow.hide_render = flip <= 0.02
        self.toggle_glow.scale = (flip, 1, 1)

    def render_stills(self, times, out, width, height, samples):
        self.sc.render.resolution_x = width
        self.sc.render.resolution_y = height
        self.sc.render.resolution_percentage = 100
        self.sc.eevee.taa_render_samples = samples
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
        self.sc.eevee.taa_render_samples = samples
        os.makedirs(out, exist_ok=True)
        for frame in range(f0, f1 + 1):
            t = (frame - 1) / FPS
            path = os.path.join(out, f'f_{frame:04d}.png')
            if os.path.exists(path) and os.path.getsize(path) > 10000:
                continue
            self.sc.frame_set(frame)
            self.apply(t)
            self.sc.render.filepath = path
            bpy.ops.render.render(write_still=True)
            if frame % 60 == 0:
                print(f'FRAME {frame}/{f1} t={t:.2f}', flush=True)
        print(f'RANGE_DONE {f0}-{f1}', flush=True)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--human-dir', required=True)
    ap.add_argument('--stills', default='')
    ap.add_argument('--range', default='')
    ap.add_argument('--width', type=int, default=1080)
    ap.add_argument('--height', type=int, default=1920)
    ap.add_argument('--samples', type=int, default=16)
    args = ap.parse_args(argv)
    v5 = V5(args.human_dir)
    if args.stills:
        times = [float(x) for x in args.stills.split(',') if x.strip()]
        v5.render_stills(times, args.out, args.width, args.height, args.samples)
    if args.range:
        a, b = args.range.split(':')
        v5.render_range(int(a), int(b), args.out, args.width, args.height,
                        args.samples)


if __name__ == '__main__':
    main()
