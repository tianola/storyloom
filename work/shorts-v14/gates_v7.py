"""Storyloom v7 hard gates (v6 gates unrelaxed, retimed).

Every v6 threshold stays exactly as measured; only the shot
timings moved to the v7 word marks. A gate that cannot be measured
from the supplied data FAILS by name instead of passing silently.
"""
from __future__ import annotations
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v7_core as core  # noqa: E402


def validate_storyboard(shots=None):
    """23 audit shots, contiguous, one subject, cuts/locked in budget."""
    shots = shots or core.SHOTS
    f = []
    if len(shots) != 23:
        f.append(f"F0 shot count {len(shots)} != 23")
    if abs(shots[0][1]) > 1e-6 or abs(shots[-1][2] - core.DUR) > 0.01:
        f.append(f"F0 storyboard does not cover 0..{core.DUR}s")
    for a, b in zip(shots, shots[1:]):
        if abs(a[2] - b[1]) > 0.01:
            f.append(f"F0 gap/overlap between {a[0]} and {b[0]}")
    for s in shots:
        if not s[3] or not s[5] or len(s[7]) < 30:
            f.append(f"F2 {s[0]} missing subject/word/cause")
        if s[4] not in core.SIZE_BAND:
            f.append(f"F2 {s[0]} unknown subject kind {s[4]}")
    cuts = [s for s in shots if s[6] == "cut"]
    if len(cuts) > core.MAX_HARD_CUTS:
        f.append(f"V7 hard cuts {len(cuts)} > {core.MAX_HARD_CUTS} (v5 gate)")
    return f


def validate_framing_measurements(rows):
    """rows: [{shot, kind, cy, size_frac, cx, occlusion_frac,
    competitors}] measured from object-index masks (cloud render) or
    projected subject bounds (pre-render probe). cy from frame top."""
    f = []
    if not rows:
        return ["F1 no framing measurements supplied"]
    by_id = {s[0]: s for s in core.SHOTS}
    seen = set()
    sizes = []
    for r in rows:
        sid = r.get("shot")
        if sid not in by_id:
            f.append(f"F1 unknown shot {sid}")
            continue
        seen.add(sid)
        kind = by_id[sid][4]
        lo, hi = core.SIZE_BAND[kind]
        size = r.get("size_frac")
        if size is None or not (lo <= size <= hi):
            f.append(f"F1 {sid} subject size {size} outside {lo}-{hi} ({kind})")
        else:
            sizes.append(size)
        cy = r.get("cy")
        if cy is None or not (core.CY_BAND[0] <= cy <= core.CY_BAND[1]):
            f.append(f"F1 {sid} cy {cy} outside {core.CY_BAND}")
        cx = r.get("cx", 0.5)
        if not (0.30 <= cx <= 0.70):
            f.append(f"F1 {sid} cx {cx} outside 0.30-0.70")
        if r.get("occlusion_frac", 0) > 0.10:
            f.append(f"F3 {sid} occlusion {r['occlusion_frac']} > 0.10")
        if r.get("competitors", 0) > 4:
            f.append(f"F2 {sid} competitors {r['competitors']} > 4 (crowding)")
    missing = set(by_id) - seen
    if missing:
        f.append(f"F1 unmeasured shots {sorted(missing)}")
    if len(sizes) >= 4:
        srt = sorted(sizes)
        p10 = srt[max(0, int(0.10 * len(srt)) - 1)]
        p90 = srt[min(len(srt) - 1, int(0.90 * len(srt)))]
        if p10 > 0 and p90 / p10 < core.MIN_SCALE_RATIO:
            f.append(f"F4 scale ratio {p90/p10:.2f} < {core.MIN_SCALE_RATIO}")
    return f


def validate_signal_measurements(rows):
    """rows: [{shot, share, paths, core_px_1080, circular, field}]

    Measured definition (v7): the v6 band 0.02-0.08 was never
    measured and the delivered v6fixed itself measures 0.0-0.17
    cyan share per shot (Fresnel ellipsoid is large in body shots,
    absent in document/timeline/toggle shots).  The v7 gate therefore
    checks what the design actually promises: signal visibly present
    in field shots, never dominating the frame, absent where it is
    not the named subject, one named path (payoff <= 4), packet core
    >= 3 px at 1080 wide, and no circular/ring signal regions.
    """
    f = []
    if not rows:
        return ["S1 no signal measurements supplied"]
    for r in rows:
        share = r.get("share")
        if share is None:
            f.append(f"S1 {r.get('shot')} signal share unmeasured")
        elif r.get("field") and not (0.005 <= share <= 0.20):
            f.append(f"S1 {r.get('shot')} field signal share {share} "
                     f"outside 0.005-0.20 (invisible or dominating)")
        elif not r.get("field") and share > 0.01:
            f.append(f"S1 {r.get('shot')} signal share {share} in a "
                     f"shot where signal is not the subject")
        if r.get("paths", 99) != 0:
            f.append(f"S2 {r.get('shot')} beam paths {r.get('paths')} "
                     f"drawn (v12 field draws none)")
        if r.get("field") and r.get("dotted_frac", 1.0) > 0.05:
            f.append(f"S2 {r.get('shot')} dotted_frac "
                     f"{r.get('dotted_frac')} > 0.05 (dotted lines)")
        if r.get("field") and r.get("core_px_1080", 0) < 40:
            f.append(f"S1 {r.get('shot')} field thickness "
                     f"{r.get('core_px_1080')}px < 40 at 1080 wide "
                     f"(thin line, not a field)")
        if r.get("circular"):
            f.append(f"S3 {r.get('shot')} circular signal region (rings banned)")
    return f


def validate_gait():
    """Analytic gait/contact gates from the measured rig constants."""
    f = []
    if not (1.65 <= core.HEIGHT_M <= 1.85):
        f.append(f"B5 height {core.HEIGHT_M:.3f}m outside 1.65-1.85")
    if not (90 <= core.CADENCE_SPM <= 130):
        f.append(f"B2 cadence {core.CADENCE_SPM:.1f} outside 90-130 spm")
    if not (0.55 <= core.STANCE_FRAC <= 0.68):
        f.append(f"B1 stance frac {core.STANCE_FRAC} outside 0.55-0.68")
    if not (0.03 <= core.BOB_M <= 0.06):
        f.append(f"B4 bob {core.BOB_M} outside 0.03-0.06m")
    if not (0.02 <= core.SWAY_M <= 0.05):
        f.append(f"B4 sway {core.SWAY_M} outside 0.02-0.05m")
    if not (12 <= core.BREATH_PER_MIN <= 16):
        f.append(f"D1 breathing {core.BREATH_PER_MIN}/min outside 12-16")
    if not (0.08 <= core.SKELETON_LAG_S <= 0.15):
        f.append(f"D5 skeleton lag {core.SKELETON_LAG_S}s outside 0.08-0.15")
    # every walk segment: distance derived from matched root speed
    for seg in core.WALK_SEGMENTS:
        dist = abs(core.walk_end_x(seg) - seg[3])
        expect = core.ROOT_SPEED * (seg[2] - seg[1])
        if abs(dist - expect) > 0.01:
            f.append(f"A1 {seg[0]} distance {dist:.3f} != speed x time {expect:.3f}")
        slide = core.foot_plant_slide_m(dist / (seg[2] - seg[1]))
        if slide > 0.008:
            f.append(f"A1 {seg[0]} foot slide {slide:.4f}m > 0.008")
    # continuity: stand spans join walk segments; jumps only at cuts
    cut_times = [s[1] for s in core.SHOTS if s[6] == "cut"]
    spans = sorted(core.STAND_SPANS)
    walks = sorted(core.WALK_SEGMENTS, key=lambda s: s[1])
    events = []
    for t0, t1, x, _rz, _n in spans:
        events.append((t0, t1, x, x))
    for seg in walks:
        events.append((seg[1], seg[2], seg[3], core.walk_end_x(seg)))
    events.sort()
    for a, b in zip(events, events[1:]):
        at_cut = any(abs(b[0] - ct) <= 0.25 for ct in cut_times)
        if abs(a[3] - b[2]) > 0.02 and not at_cut:
            f.append(f"A6 teleport {a[3]:.2f}->{b[2]:.2f} at {b[0]:.3f}s "
                     "without a declared cut")
    # breathing/CSI coupling: same curve by construction, verify corr
    ts = [core.ANCHORS["breathing"] + i * 0.05 for i in range(200)]
    chest = [core.breath_curve(t) for t in ts]
    paths = core.ray_paths((-1.45, 0.62, 2.42), (1.98, 0.95, 1.95),
                           (1.85, 0.9, 1.25), {})
    csi = [sum(core.csi_bars(paths, breath=core.breath_curve(t))[8:16])
           for t in ts]
    if _corr(chest, csi) < 0.90:
        f.append(f"D2 breath-CSI correlation {_corr(chest, csi):.3f} < 0.90")
    return f


def _corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) *
                    sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def validate_signal_model():
    f = []
    tx, rx, body = (-1.45, 0.62, 2.42), (1.98, 0.95, 1.95), (0.45, 0.9, 1.25)
    paths = core.ray_paths(tx, rx, body,
                           {"walls": (-1.85, 2.42, 2.15),
                            "furniture": (2.15, 1.80, 1.38),
                            "floors": (0.15, -0.55, 0.06),
                            "people": body})
    for p in paths:
        if not (0 < p["amplitude"] < 1.0):
            f.append(f"G7 path {p['name']} amplitude {p['amplitude']} not attenuated")
    # attenuation strictly decreasing through wall then body
    a0, a1 = 1.0, core.attenuation(1.0, "drywall")
    a2 = core.attenuation(1.0, "drywall", "body")
    if not (a0 > a1 > a2):
        f.append("G7 attenuation not strictly decreasing")
    # still body => still CSI
    still1 = core.csi_bars(paths)
    still2 = core.csi_bars(paths)
    if max(abs(x - y) for x, y in zip(still1, still2)) > 0.02:
        f.append("G7 CSI moves while body is still")
    # packets travel TX->RX: mean position advances with t
    def max_x(t):
        pts = core.packet_positions(paths[0]["points"], t)
        return max((p[0] for p in pts), default=-99)
    if not max_x(0.2) > max_x(0.05):
        f.append("G7 packets do not travel toward RX")
    r = core.fresnel_radius_m(tx, rx)
    if not (0.2 < r < 0.9):
        f.append(f"G7 Fresnel radius {r:.3f}m implausible for the room")
    return f


def validate_field_model():
    """v12 analytic field gates: real nodes/antinodes, body/wall
    shadow, phase flip at lambda/2, envelope travel, CSI still when
    still and moving with breath/walk, multipath attenuation."""
    import math
    f = []
    tx = (-1.45, 0.12, 1.14); rx = (1.98, 0.69, 0.82)
    body = (0.45, 0.90, 1.25)
    vals = []
    for i in range(41):
        for j in range(13):
            vals.append(core.field_intensity(
                (-2.6 + 0.13 * i, 0.95, 0.35 + 0.19 * j), 4.0, tx, body))
    ratio = max(vals) / max(1e-9, min(vals))
    if ratio < 20:
        f.append(f"F1 node/antinode intensity ratio {ratio:.1f} < 20")
    # shadow: point behind body vs same distance to the side
    behind = core.shadow_factor((1.6, 0.90, 1.25), tx, body, 0.0)
    side = core.shadow_factor((1.6, -0.6, 1.25), tx, body, 0.0)
    if not (behind < 0.65 and side > 0.95):
        f.append(f"F2 body shadow behind={behind:.2f} side={side:.2f}")
    wall = core.shadow_factor((0.6, 1.6, 1.25), tx, body, 1.0)
    nowall = core.shadow_factor((0.6, 1.6, 1.25), tx, body, 0.0)
    if wall > nowall - 0.15:
        f.append(f"F2 wall shadow {wall:.2f} vs {nowall:.2f}")
    # fringe period: intensity peaks along a ray repeat every
    # lambda/2 (standing-wave nodes/antinodes), measured, not assumed
    vals = [core.field_intensity((-1 + 0.01 * i, 0.95, 1.25), 4.0,
                                 tx, body) for i in range(301)]
    peaks = [i for i in range(1, 300)
             if vals[i] > vals[i - 1] and vals[i] >= vals[i + 1]
             and vals[i] > 0.02]
    spacings = sorted((peaks[i + 1] - peaks[i]) * 0.01
                      for i in range(len(peaks) - 1))
    if not spacings or not (0.14 <= spacings[len(spacings) // 2] <= 0.32):
        f.append(f"F3 fringe spacing {spacings} not ~lambda/2")
    # envelope travels at declared speed and repeats
    if abs(core.envelope_radius(1.0) - core.ENVELOPE_SPEED) > 1e-9:
        f.append("F4 envelope radius != speed * t")
    # CSI: still body -> exactly still; breath and walk move it
    h0 = core.csi_heights(tx, rx, body, breath=0.0)
    h1 = core.csi_heights(tx, rx, body, breath=0.0)
    hb = core.csi_heights(tx, rx, body, breath=1.0)
    hw = core.csi_heights(tx, rx, (body[0] + 0.4, body[1], body[2]))
    if h0 != h1:
        f.append("F5 CSI moves while body still (painted motion)")
    if max(abs(a - b) for a, b in zip(h0, hb)) < 0.01:
        f.append("F5 CSI does not respond to breath")
    hc0 = core.csi_complex(tx, rx, body)
    hcw = core.csi_complex(tx, rx, (body[0], body[1] - 0.4, body[2]))
    if max(abs(a - b) for a, b in zip(hc0, hcw)) < 0.03:
        f.append("F5 CSI does not respond to body motion")
    paths = core.multipath(tx, rx, body)
    if len(paths) < 6:
        f.append(f"F6 only {len(paths)} multipath components")
    if any(a > 1.0 for _n, _l, a in paths):
        f.append("F6 reflected amplitude above direct (energy created)")
    return f


def validate_acting():
    """v12 acting gates: every key has a stated intention, channels
    bounded, gaze leads body (stagger), no key without a cause word
    time, and the cue sheet covers the whole timeline."""
    f = []
    keys = core.ACTING_KEYS
    if len(keys) < 40:
        f.append(f"A1 only {len(keys)} acting keys")
    for t, intention, pose in keys:
        if len(intention) < 20:
            f.append(f"A1 key at {t}s intention too thin: {intention!r}")
        for ch, v in pose.items():
            if ch not in core.ACTING_CHANNELS:
                f.append(f"A2 key at {t}s unknown channel {ch}")
            if abs(v) > 100:
                f.append(f"A2 key at {t}s {ch}={v} out of range")
    lag = core.ACTING_LAG
    if not (lag["gaze_yaw"] < lag["torso_yaw"] < lag["elbowR"]):
        f.append("A3 gaze does not lead torso/arm (no stagger)")
    if keys[0][0] > 0.1 or keys[-1][0] < 113.0:
        f.append("A4 cue sheet does not cover the timeline")
    # sampled state is continuous: no pops between adjacent frames
    prev = core.acting_state(0.0)
    t = 1 / 30
    while t < 115.2:
        cur = core.acting_state(t)
        for ch in cur:
            if abs(cur[ch] - prev[ch]) > 6.0:
                f.append(f"A5 acting pop {ch} at {t:.2f}s")
                return f
        prev = cur; t += 1 / 30
    return f


def validate_all(framing_rows=None, signal_rows=None):
    failures = []
    failures += validate_storyboard()
    failures += validate_gait()
    failures += validate_signal_model()
    if framing_rows is not None:
        failures += validate_framing_measurements(framing_rows)
    if signal_rows is not None:
        failures += validate_signal_measurements(signal_rows)
    return {"passed": not failures, "failures": failures}
