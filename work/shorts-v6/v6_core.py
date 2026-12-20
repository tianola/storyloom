"""Storyloom v6 Wi-Fi — pure-Python core (no bpy): framing storyboard,
gait/contacts model, signal ray model. Shared by the Blender scene, the
gates and the unit tests so every number has one source of truth.

Scope (Thanasis): good parts untouched. This module only carries the
v6 changes: animation/rig/gait, physics contacts, framing/camera,
signal asset. Narration, captions, hook, sound, materials, grade and
the v5 motivation logic are not redefined here.
"""
from __future__ import annotations
import cmath
import math

FPS = 30
DUR = 73.041
WIDTH, HEIGHT = 1080, 1920

# ---------------------------------------------------------------- framing
# 23 shots from the v5 audit storyboard (one named subject per shot).
# transition: how we ARRIVE at the shot. Hard cuts stay <=6 (v5 gate,
# unrelaxed): MIT, CMU, standard, privacy-darken, CTA. Every other
# reframing is a motivated dolly/track that starts on the naming word
# and settles (hold) inside the shot -- the cause is the new noun.
# subject_kind drives the visibility target table (camera/signal
# research section 2.3 + audit section 8):
#   person 55-70% of frame height, object 50-75% of frame width,
#   macro 70-95% width, payoff person >=45% height.
# cy = subject centre as a fraction of frame height FROM THE TOP,
# target band 0.42-0.54 (Keyframes measured 46-54%, v5 was 60%).
SHOTS = [
    # id, start, end, subject, kind, word, transition, cause
    ("V6-01", 0.0, 2.5, "router", "object", "router", "open",
     "the router is the named subject, so it fills the frame alone"),
    ("V6-02", 2.5, 4.4, "signal_field", "object", "moving", "dolly",
     "moving is named before any body, so the field disturbance is shown"),
    ("V6-03", 4.4, 5.8, "body", "person", "body", "track",
     "the body is named, so the body enters large in profile"),
    ("V6-04", 5.8, 8.5, "wall_sofa", "object", "walls", "dolly",
     "walls and furniture are named, so one reflection surface fills frame"),
    ("V6-05", 8.5, 9.4, "floor_body", "person", "floors", "dolly",
     "floors then people are named, so the path lands on the body"),
    ("V6-06", 9.4, 12.6, "receiver", "object", "measures", "track",
     "the receiver measures, so the receiver is the subject"),
    ("V6-07", 12.6, 15.7, "csi", "macro", "CSI", "dolly",
     "CSI is named, so the bars fill the frame with nothing in front"),
    ("V6-08", 15.7, 18.1, "body_walk", "person", "Walk", "dolly",
     "walking changes the pattern, so body large with CSI behind it"),
    ("V6-09", 18.1, 20.7, "chest", "macro", "breathing", "dolly",
     "breathing is the event, so the torso fills the frame"),
    ("V6-10", 20.7, 23.8, "gateway_alert", "object", "alerts", "dolly",
     "gateways turn changes into alerts, so the alert UI is the subject"),
    ("V6-11", 23.8, 27.3, "tx_body_rx", "object", "disrupted", "dolly",
     "disrupted signals between devices, so TX body RX in depth"),
    ("V6-12", 27.3, 30.1, "body_lab", "person", "further", "cut",
     "researchers pushed further is a change of world, hard cut to lab"),
    ("V6-13", 30.1, 33.7, "skeleton", "person", "skeleton", "track",
     "reflections became a walking skeleton, built on the body"),
    ("V6-14", 33.7, 36.0, "wall_skeleton", "person", "wall", "track",
     "it kept working through a wall, skeleton behind the partition"),
    ("V6-15", 36.0, 39.3, "body_regions", "person", "twenty-four", "cut",
     "Carnegie Mellon is a different study, hard cut to the mapped body"),
    ("V6-16", 39.3, 42.1, "lab_array", "person", "transmitters", "dolly",
     "three transmitters and three receivers must be countable"),
    ("V6-17", 42.1, 49.3, "router_home", "object", "lab", "dolly",
     "a controlled lab not a living room, lab withdraws to the router"),
    ("V6-18", 49.3, 55.4, "document", "macro", "standard", "cut",
     "the official standard is a new act, hard cut to the document"),
    ("V6-19", 55.4, 59.0, "devices", "object", "request", "dolly",
     "devices request and exchange feedback, two devices in depth"),
    ("V6-20", 59.0, 62.4, "uses", "person", "wellness", "dolly",
     "wellness security occupancy are three states, shown in turn"),
    ("V6-21", 62.4, 65.4, "timeline", "object", "routines", "cut",
     "routines become data in private spaces, privacy darken cut"),
    ("V6-22", 65.4, 69.7, "room", "payoff", "sensor", "dolly",
     "the room itself becomes the sensor, the one wide payoff"),
    ("V6-23", 69.7, 73.041, "gateway_toggle", "object", "enabled", "cut",
     "check whether sensing is enabled, locked on the real toggle"),
]

CY_BAND = (0.42, 0.54)
# (min, max) subject size fraction: person/payoff = frame height,
# object/macro = frame width. Audit targets, not v5 relaxations.
SIZE_BAND = {
    "person": (0.55, 0.70),
    "object": (0.50, 0.75),
    "macro": (0.70, 0.95),
    "payoff": (0.45, 0.70),
}
MAX_HARD_CUTS = 6          # v5 motivation gate, unrelaxed
MIN_LOCKED_SHARE = 0.25    # v5 motivation gate, unrelaxed
MIN_SCALE_RATIO = 1.5      # Keyframes median 1.55x, v5 was 1.10x


def shot_at(t):
    for s in SHOTS:
        if s[1] <= t < s[2]:
            return s
    return SHOTS[-1]


def hard_cuts():
    return [s for s in SHOTS if s[6] == "cut"]


def frame_range(shot):
    """Inclusive 1-based frame range for a shot (cloud sharding)."""
    f0 = int(round(shot[1] * FPS)) + 1
    f1 = int(round(shot[2] * FPS))
    return f0, max(f0, f1)


# ---------------------------------------------------------------- gait
# Measured on the PC 2026-12-20 from the actual MPFB rig in
# work/wifi-sensing-v5/human3d/student.blend (Blender 4.5.15 headless,
# no render): stature 1.661 m at rig scale 1; v5 scaled the rig 1.34x
# (2.23 m giant). The baked walk action is one procedural cycle,
# 33 frames at 30 fps = 1.10 s, arms counter-swing against the legs,
# knees bend on the passing leg. Stance foot travel relative to the
# root is ~0.49 m in ~0.43 s, so the root speed that plants the foot
# is ~1.12 m/s at scale 1. v5 moved the root at 0.23-0.91 m/s while
# the clip demanded ~1.50 m/s at scale 1.34: that mismatch is the
# foot skating Thanasis saw. v6: rig scale 1.07 (1.78 m), root speed
# locked to stride x cadence, bob/sway/counter-rotation added back
# (the clip drops torso translation), breathing coupled to CSI.
STATURE_M = 1.661
RIG_SCALE = 1.07
HEIGHT_M = STATURE_M * RIG_SCALE          # 1.777 m
WALK_CYCLE_S = 33.0 / FPS                 # 1.10 s, two steps
CADENCE_SPM = 120.0 / WALK_CYCLE_S        # 109 steps/min
STEP_M = 0.616                            # measured stance travel/step
ROOT_SPEED = STEP_M * CADENCE_SPM / 60.0 * RIG_SCALE   # ~1.20 m/s
STANCE_FRAC = 0.60                        # gait reference 60/40
BOB_M = 0.04                              # pelvis peak-to-peak 3-5 cm
SWAY_M = 0.03                             # lateral peak-to-peak 2-5 cm
BREATH_PER_MIN = 14.0                     # 12-16/min, readable period
BREATH_PERIOD_S = 60.0 / BREATH_PER_MIN
SKELETON_LAG_S = 0.10                     # estimation lag 80-150 ms


def walk_phase(t, t_start):
    """Gait phase 0..1 (one full two-step cycle) for a walk segment."""
    return ((t - t_start) / WALK_CYCLE_S) % 1.0


def bob_z(t, t_start):
    """Pelvis bob, peak-to-peak BOB_M*0.75, zero at contacts,
    peak at passing. IK legs absorb it; stance target compensates."""
    ph = walk_phase(t, t_start)
    return 0.015 * (1.0 - math.cos(4 * math.pi * ph))


def sway_x(t, t_start):
    """Lateral weight shift toward the stance foot, once per cycle."""
    ph = walk_phase(t, t_start)
    return (SWAY_M / 2.0) * math.sin(2 * math.pi * ph)


def pelvis_yaw_deg(t, t_start):
    ph = walk_phase(t, t_start)
    return 5.0 * math.sin(2 * math.pi * ph)      # +-3..8 deg reference


def shoulder_yaw_deg(t, t_start):
    return -pelvis_yaw_deg(t, t_start)           # counter-rotation


def breath_curve(t, t0=19.409):
    """One breathing curve drives chest, CSI pulse and (existing) sound.

    Inhale slightly longer than exhale; value in -1..1, phase-locked
    so corr(chest, CSI) = 1 by construction (gate needs >= 0.90).
    """
    u = ((t - t0) / BREATH_PERIOD_S) % 1.0
    # asymmetric: rise over 45% of the cycle, fall over 55%
    if u < 0.45:
        v = math.sin(math.pi * u / 0.45)
    else:
        v = math.sin(math.pi * (1.0 - (u - 0.45) / 0.55))
    return 2.0 * v - 1.0


def foot_plant_slide_m(root_speed, duration_s=None):
    """Slide per stance if root speed differs from the clip's stride
    speed. Gate: <= 0.008 m per stance (research section 6.4)."""
    stance_s = STANCE_FRAC * WALK_CYCLE_S  # per-foot stance duration
    return abs(root_speed - ROOT_SPEED) * stance_s


def contact_times(t_start, t_end):
    """Heel-strike times inside a walk segment (for sound/CSI sync).
    Contacts at phase 0.0 and 0.5 of each cycle."""
    out = []
    k = 0
    while True:
        for frac in (0.0, 0.5):
            tc = t_start + (k + frac - FOOT_PHASE_OFFSET) * WALK_CYCLE_S
            if tc > t_end:
                return out
            if tc >= t_start:
                out.append(round(tc, 3))
        k += 1


# Walk segments: (instance, t_start, t_end, x_start, direction).
# Distance is DERIVED from ROOT_SPEED x duration -- never guessed --
# so the planted foot cannot skate. Positions keep the body inside
# the room geography (TX left, RX right) and inside its shot framing.
WALK_SEGMENTS = [
    ("walk_hook", 2.140, 2.90, 2.11, -1),    # one step on 'moving'
    ("walk_body", 4.407, 5.70, 1.20, -1),    # body reveal on 'body'
    ("walk_room", 15.763, 17.60, -0.35, +1),  # walk through the room
    ("walk_mit", 27.386, 29.00, -1.55, +1),  # MIT lab entrance
    ("walk_wall", 33.30, 35.00, 0.38, +1),   # behind the wall
]


def walk_x(seg, t):
    _name, t0, t1, x0, direction = seg
    tt = min(max(t, t0), t1)
    return x0 + direction * ROOT_SPEED * (tt - t0)


def walk_end_x(seg):
    return walk_x(seg, seg[2])


# ---------------------------------------------------------------- signal
# One deterministic ray set feeds all three layers and the CSI bars:
#   A volumetric Fresnel ellipsoid TX->RX (density cut by body/wall)
#   B particle wave packets travelling the paths (direction visible)
#   C ray tubes only where surfaces/antennas are named (<=1 path,
#     payoff <=4), attenuated after every bounce/body/wall
# No circles, no rings, no line overlay. Declared exaggerations for
# readability (in the manifest): wavelength x3-4, Fresnel radius
# x1.5, packet speed 2.5 m/s instead of c.
FREQ_HZ = 2.4e9
WAVELENGTH_M = 0.125
PACKET_SPEED = 2.5            # m/s visual, declared slowdown
PACKET_BURST_HZ = 2.5         # visual packet rate
SIGNAL_SHARE_BAND = (0.02, 0.08)   # signal pixels 2-8% of frame
MATERIAL_DB = {               # one-way attenuation, indoor propagation
    "drywall": 3.0,
    "brick": 10.0,
    "concrete": 18.0,
    "body": 6.0,
    "sofa": 4.0,
    "floor": 2.0,
    "reflection": 3.0,
}


def fresnel_radius_m(tx, rx, at_frac=0.5):
    """First Fresnel zone radius at a point along TX->RX (x1.5 visual)."""
    d = math.dist(tx, rx)
    d1, d2 = d * at_frac, d * (1.0 - at_frac)
    if d <= 0:
        return 0.0
    return 1.5 * math.sqrt(WAVELENGTH_M * d1 * d2 / d)


def attenuation(amplitude, *materials):
    """Amplitude after passing materials: strictly decreasing."""
    a = amplitude
    for m in materials:
        a *= 10.0 ** (-MATERIAL_DB[m] / 20.0)
    return a


def ray_paths(tx, rx, body, surfaces):
    """Deterministic multipath set. surfaces: {name: point}.
    Returns [{name, points, amplitude, length}] with the direct path
    disturbed by the body (amplitude cut + bend point at the torso)
    and every reflected path attenuated by its surface."""
    paths = []
    direct_amp = attenuation(1.0, "body")
    paths.append({"name": "direct", "points": [tx, body, rx],
                  "amplitude": direct_amp,
                  "length": math.dist(tx, body) + math.dist(body, rx)})
    for name, pt in surfaces.items():
        mat = {"walls": "drywall", "furniture": "sofa",
               "floors": "floor", "people": "body"}.get(name, "reflection")
        paths.append({"name": name, "points": [tx, pt, rx],
                      "amplitude": attenuation(0.8, mat, "reflection"),
                      "length": math.dist(tx, pt) + math.dist(pt, rx)})
    return paths


def csi_bars(paths, n_bars=24, breath=0.0, walk_amp=0.0, t=0.0):
    """CSI bar heights |H(f_k)| from the SAME ray set as the beams.
    H(f) = sum_i a_i * exp(-j 2 pi f tau_i). Body motion changes path
    lengths, so bars rearrange when walking and pulse with the breath
    curve; a still body gives still bars (gate G7)."""
    out = []
    for k in range(n_bars):
        f = 2.4e9 + (k - n_bars / 2) * 0.83e6   # 20 MHz / 24 subcarriers
        h = 0j
        for p in paths:
            tau = p["length"] / 3.0e8
            # visual phase scale: real tau makes phase spin invisibly
            # fast across subcarriers; scale so structure is readable
            h += p["amplitude"] * cmath.exp(-2j * math.pi * f * tau * 40.0)
        v = abs(h)
        if walk_amp:
            v *= 1.0 + walk_amp * 0.55 * math.sin(t * 9.0 + k * 0.9)
        if 8 <= k <= 15:
            v *= 1.0 + 0.30 * breath
        out.append(max(0.03, v))
    # fixed scale, NOT per-call peak normalisation: normalising each
    # call would destroy the breath/walk modulation the gate measures
    return [min(1.0, v / 1.6) for v in out]


def packet_positions(points, t, count=14):
    """Wave-packet particle positions along a polyline at visual speed.
    Deterministic in t; packets are born at TX in bursts and die at RX."""
    pts = [tuple(p) for p in points]
    lengths = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(lengths)
    if total <= 0:
        return []
    spacing = PACKET_SPEED / PACKET_BURST_HZ    # ~1.0 m between fronts
    out = []
    base = (t * PACKET_SPEED) % spacing
    d = base
    while d < total and len(out) < count:
        # jitter inside the packet front, deterministic per index
        for j in range(6):
            dd = d + (j - 2.5) * 0.035
            if 0 <= dd < total:
                out.append(_point_along(pts, lengths, dd))
        d += spacing
    return out


def _point_along(pts, lengths, dist):
    for i, ln in enumerate(lengths):
        if dist <= ln:
            u = dist / max(ln, 1e-9)
            return tuple(pts[i][k] + (pts[i + 1][k] - pts[i][k]) * u
                         for k in range(3))
        dist -= ln
    return pts[-1]


# Body continuity: stand positions between walk segments. Position may
# change only across a declared hard cut (MIT/CMU/standard) -- the v5
# audit found teleports at 27.3s/48s/56s; v6 forbids them by gate.
# (t_start, t_end, x, rot_z_deg, note)
STAND_SPANS = [
    (0.0, 2.140, 2.11, -68, "edge of field, router shot"),
    (2.90, 4.407, 1.20, -68, "after the step on 'moving'"),
    (5.70, 15.763, -0.35, 0, "centre of TX-RX path, mechanism+CSI"),
    (17.60, 27.386, 1.85, 0, "walk stop, breathing, alert, recap"),
    (29.00, 33.30, 0.38, 90, "MIT stand, skeleton builds"),
    (35.00, 36.051, 2.42, 90, "behind wall, walk stop"),
    (36.051, 49.295, 0.15, 0, "CMU cut: regions, array, caveat"),
    (49.295, 73.041, 0.45, 0, "standard cut: devices, uses, payoff"),
]


# IK foot planting: the FK walk clip's foot speed is sinusoidal, so no
# root speed can plant it (measured stance slide ~0.77 m/s at matched
# average speed). v6 therefore drives the Rigify IK foot targets
# procedurally: stance foot travels backward at exactly root speed
# (world-stationary), swing foot arcs forward with toe clearance.
# Arms/torso keep the FK clip (counter-swing measured corr -0.71).
STRIDE_M = ROOT_SPEED / RIG_SCALE * STANCE_FRAC * WALK_CYCLE_S  # local
TOE_CLEARANCE_M = 0.07
FOOT_PHASE_OFFSET = -0.182  # measured: arm clip lags foot by 6 frames


def foot_target(phase, side):
    """Local (x, y, z_lift, pitch_deg) IK target for one foot.
    phase 0 = left heel strike; right foot offset by half a cycle.
    Local forward is -Y (MPFB rig), floor at z_lift 0."""
    u = (phase + FOOT_PHASE_OFFSET + (0.0 if side == 'L' else 0.5)) % 1.0
    x = 0.195 if side == 'L' else -0.195
    half = STRIDE_M / 2.0
    if u < STANCE_FRAC:
        v = u / STANCE_FRAC
        y = -half + STRIDE_M * v            # constant speed = root speed
        z = 0.0
        # heel strike toe-up -> flat -> toe-off heel-up
        pitch = -18.0 + 36.0 * v if v < 0.5 else 18.0 * (v - 0.5) * 2
        pitch = max(-18.0, min(24.0, pitch))
    else:
        v = (u - STANCE_FRAC) / (1.0 - STANCE_FRAC)
        s = v * v * (3 - 2 * v)
        y = half - STRIDE_M * s
        z = TOE_CLEARANCE_M * math.sin(math.pi * v)
        pitch = 24.0 - 42.0 * s
    return x, y, z, pitch
