"""Blender gait/contact probe (no render): sample the real MPFB rig
during walk_room with v6 root motion and measure foot slide during
stance, pelvis bob, arm/leg counter-swing. Prints GAIT_JSON {...}.
Run: blender -b --factory-startup -noaudio --python probe_gait.py -- \
        --human-dir work/wifi-sensing-v5/human3d
"""
import argparse, json, math, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v6_core as core  # noqa: E402
import bpy  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--human-dir', required=True)
args = ap.parse_args(argv)

# build the v6 scene (same code path as render, no rendering)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util
spec = importlib.util.spec_from_file_location(
    'blender_scene_v6', Path(__file__).resolve().parent / 'blender_scene_v6.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
scene = mod.V6(args.human_dir)

seg = [s for s in core.WALK_SEGMENTS if s[0] == 'walk_room'][0]
inst = scene.people['walk_room']
rig = inst['rig']
names = ['DEF-foot.L', 'DEF-toe.L', 'DEF-foot.R', 'DEF-toe.R',
         'DEF-hand.L', 'DEF-hand.R', 'torso', 'head']
samples = []
f0, f1 = int(seg[1] * core.FPS) + 1, int(seg[2] * core.FPS)
for frame in range(f0, f1 + 1):
    t = (frame - 1) / core.FPS
    scene.sc.frame_set(frame)
    scene.apply(t)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    er = rig.evaluated_get(dg)
    row = {'t': round(t, 3)}
    for n in names:
        p = er.matrix_world @ er.pose.bones[n].head
        row[n] = [round(v, 4) for v in p]
    samples.append(row)

def stance_slide(foot, toe, side):
    """Foot travel during the declared stance phase (core model),
    excluding heel-strike/toe-off roll frames. Gate <= 0.008 m."""
    worst = 0.0
    intervals = []
    cur = []
    for s in samples[1:]:
        phase = core.walk_phase(s['t'], seg[1])
        u = (phase + core.FOOT_PHASE_OFFSET +
             (0.0 if side == 'L' else 0.5)) % 1.0
        if 0.08 < u < core.STANCE_FRAC - 0.08:
            cur.append(s)
        elif cur:
            intervals.append(cur); cur = []
    if cur:
        intervals.append(cur)
    speeds = []
    for iv in intervals:
        if len(iv) >= 3:
            dx = iv[-1][foot][0] - iv[0][foot][0]
            dy = iv[-1][foot][1] - iv[0][foot][1]
            worst = max(worst, math.hypot(dx, dy))
            for a, b in zip(iv, iv[1:]):
                speeds.append(math.hypot(b[foot][0] - a[foot][0],
                                         b[foot][1] - a[foot][1]) * core.FPS)
    rms = math.sqrt(sum(v * v for v in speeds) / len(speeds)) if speeds else 9
    return (round(worst, 4), [len(i) for i in intervals], round(rms, 4))

slide_l, iv_l, rms_l = stance_slide('DEF-foot.L', 'DEF-toe.L', 'L')
slide_r, iv_r, rms_r = stance_slide('DEF-foot.R', 'DEF-toe.R', 'R')
torso_z = [s['torso'][2] for s in samples]
hand_l = [s['DEF-hand.L'][0] - s['torso'][0] for s in samples]
foot_l = [s['DEF-foot.L'][0] - s['torso'][0] for s in samples]
def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) *
                    sum((y - mb) ** 2 for y in b))
    return round(num / den, 3) if den else 0.0
result = {
    'segment': seg[0], 'frames': len(samples),
    'root_speed_m_s': round(core.ROOT_SPEED, 3),
    'cadence_spm': round(core.CADENCE_SPM, 1),
    'height_m': round(core.HEIGHT_M, 3),
    'foot_slide_L_m': slide_l, 'foot_slide_R_m': slide_r,
    'stance_intervals_L': iv_l, 'stance_intervals_R': iv_r,
    'slide_rms_L_m_s': rms_l, 'slide_rms_R_m_s': rms_r,
    'torso_bob_pp_m': round(max(torso_z) - min(torso_z), 4),
    'arm_leg_corr_L': corr(hand_l, foot_l),
    'min_toe_z': round(min(min(s['DEF-toe.L'][2], s['DEF-toe.R'][2])
                           for s in samples), 4),
    'contacts': core.contact_times(seg[1], seg[2]),
}
print('GAIT_JSON ' + json.dumps(result))
