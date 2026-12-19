#!/usr/bin/env python3
"""Storyloom v3 — pure-geometry spec for the 3D signal explainer.

No bpy, no numpy: this module is importable and unit-testable anywhere.
The Blender builder (signal_explainer.py) consumes exactly these numbers,
and the local schematic proof renderer projects exactly these points, so
spec / proof / PC render can never drift apart.

Design rule (Thanasis feedback, 19/12/2026): the flat 2D frequency visual
("one stupid 2D circle" — concentric rings facing camera) is ABOLISHED.
Signal is shown as physical 3D structure only:
  * expanding spherical wavefront shells (3 great-circle planes each,
    never one camera-facing ring),
  * E/B field ribbons: two perpendicular sine tubes along propagation,
  * multipath ray tubes bouncing off room surfaces (mirror method),
  * CSI as a 3D subcarrier x time bar field,
  * body perturbation: wavefront shells displaced around a body volume
    with an amplitude shadow behind it.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

# ------------------------------------------------------------------ vectors
Vec = tuple[float, float, float]

def vadd(a: Vec, b: Vec) -> Vec: return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def vsub(a: Vec, b: Vec) -> Vec: return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vmul(a: Vec, s: float) -> Vec: return (a[0] * s, a[1] * s, a[2] * s)
def vlen(a: Vec) -> float: return math.sqrt(sum(c * c for c in a))
def vnorm(a: Vec) -> Vec:
    n = vlen(a) or 1.0
    return vmul(a, 1.0 / n)
def vcross(a: Vec, b: Vec) -> Vec:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])

# ------------------------------------------------------------- wavefronts
@dataclass(frozen=True)
class WavefrontShell:
    """One expanding spherical wavefront. Rendered as a translucent shell
    plus great circles in THREE mutually tilted planes; a single
    camera-facing ring is exactly the abolished visual and the gate
    rejects shells whose circle planes are coplanar."""
    centre: Vec
    radius: float
    alpha: float            # shell opacity, falls with 1/r (energy spread)
    plane_normals: tuple[Vec, Vec, Vec]

def wavefront_shells(centre: Vec, radii=(0.45, 0.85, 1.30, 1.80),
                     tilt_deg: float = 24.0) -> list[WavefrontShell]:
    t = math.radians(tilt_deg)
    # three great-circle planes, pairwise far from coplanar
    normals = ((math.sin(t), math.cos(t), 0.0),
               (0.0, math.sin(t), math.cos(t)),
               (math.cos(t), 0.0, math.sin(t)))
    shells = []
    for r in radii:
        shells.append(WavefrontShell(
            centre=centre, radius=r,
            alpha=round(min(0.30, 0.16 / max(r, 0.2)), 4),
            plane_normals=tuple(vnorm(n) for n in normals)))
    return shells

def great_circle_points(shell: WavefrontShell, plane: int,
                        n: int = 72) -> list[Vec]:
    """Points of one great circle of a shell (for proof projection/tests)."""
    normal = shell.plane_normals[plane]
    seed = (0.0, 0.0, 1.0) if abs(normal[2]) < 0.9 else (1.0, 0.0, 0.0)
    u = vnorm(vcross(normal, seed))
    v = vcross(normal, u)
    return [vadd(shell.centre,
                 vmul(vadd(vmul(u, math.cos(a)), vmul(v, math.sin(a))),
                      shell.radius))
            for a in (i / n * math.tau for i in range(n))]

def shell_depth_spread(shells: list[WavefrontShell]) -> float:
    """Z extent of the shell family — a flat ring has ~0, shells have 2r."""
    if not shells:
        return 0.0
    return 2.0 * max(s.radius for s in shells)

# --------------------------------------------------------------- E/B field
@dataclass(frozen=True)
class FieldRibbon:
    """Electromagnetic wave anatomy: E-field sine tube (vertical) and
    B-field sine tube (horizontal), perpendicular, in phase, travelling
    along `axis`. This replaces any flat 'frequency circle / sine icon'."""
    origin: Vec
    axis: Vec               # propagation direction (unit)
    length: float
    wavelength: float       # scene units; 2.4 GHz -> 12.5 cm real, scaled
    amplitude: float
    polarization_deg: float = 0.0  # rotate E/B pair about axis for readability

def field_points(ribbon: FieldRibbon, which: str,
                 n: int = 160) -> list[Vec]:
    """which='E' (vertical) or 'B' (horizontal, perpendicular to E)."""
    axis = vnorm(ribbon.axis)
    up = (0.0, 0.0, 1.0)
    if abs(axis[2]) > 0.9:
        up = (0.0, 1.0, 0.0)
    side = vnorm(vcross(axis, up))          # horizontal perpendicular
    vert = vnorm(vcross(side, axis))        # vertical perpendicular
    pol = math.radians(ribbon.polarization_deg)
    e_dir = vadd(vmul(vert, math.cos(pol)), vmul(side, math.sin(pol)))
    b_dir = vadd(vmul(side, math.cos(pol)), vmul(vert, -math.sin(pol)))
    perp = e_dir if which == "E" else b_dir
    pts = []
    for i in range(n + 1):
        s = ribbon.length * i / n
        phase = math.tau * s / ribbon.wavelength
        # taper at both ends so the ribbon reads as a packet, not a rail
        taper = math.sin(math.pi * min(1.0, max(0.0, i / n))) ** 0.35
        pts.append(vadd(vadd(ribbon.origin, vmul(axis, s)),
                        vmul(perp, ribbon.amplitude * taper * math.sin(phase))))
    return pts

# --------------------------------------------------------------- multipath
@dataclass(frozen=True)
class RayPath:
    """One propagation path: polyline of bounce points, total length,
    relative amplitude (1/d + reflection loss per bounce)."""
    points: tuple[Vec, ...]
    bounces: int
    length: float
    amplitude: float

def _reflect_point(p: Vec, axis: int, plane: float) -> Vec:
    q = list(p); q[axis] = 2 * plane - q[axis]
    return tuple(q)  # type: ignore[return-value]

def _bounce_point(src: Vec, dst: Vec, axis: int, plane: float) -> Vec:
    """Mirror method: where the src->dst path crosses the reflecting plane."""
    img = _reflect_point(src, axis, plane)
    d = dst[axis] - img[axis]
    t = 0.5 if abs(d) < 1e-9 else (plane - img[axis]) / d
    return vadd(img, vmul(vsub(dst, img), t))

def multipath(tx: Vec, rx: Vec, room_min: Vec, room_max: Vec,
              reflection_loss: float = 0.55,
              frame_x_limit: float = 2.4) -> list[RayPath]:
    """Direct path + one-bounce paths off floor/ceiling/both side walls/
    back wall. Real geometry: bounce points come from the mirror method,
    lengths and amplitudes are computed, not decorated."""
    paths: list[RayPath] = []
    d0 = vlen(vsub(rx, tx))
    paths.append(RayPath((tx, rx), 0, d0, 1.0 / max(d0, 0.1)))
    planes = [(2, room_min[2]), (2, room_max[2]),      # floor, ceiling
              (0, room_min[0]), (0, room_max[0]),      # side walls
              (1, room_max[1])]                        # back wall
    for axis, plane in planes:
        b = _bounce_point(tx, rx, axis, plane)
        # bounce must land inside the room face, else the path is fiction
        if (all(room_min[i] - 0.01 <= b[i] <= room_max[i] + 0.01
                for i in range(3)) and abs(b[0]) <= frame_x_limit):
            # bounce outside the portrait frame reads as a broken ray
            length = vlen(vsub(b, tx)) + vlen(vsub(rx, b))
            paths.append(RayPath((tx, b, rx), 1, length,
                                 reflection_loss / max(length, 0.1)))
    # one two-bounce path (floor -> back wall) for the 'echo soup' beat
    b1 = _bounce_point(tx, rx, 2, room_min[2])
    b2 = _bounce_point(b1, rx, 1, room_max[1])  # floor -> back wall
    length = vlen(vsub(b1, tx)) + vlen(vsub(b2, b1)) + vlen(vsub(rx, b2))
    paths.append(RayPath((tx, b1, b2, rx), 2, length,
                         reflection_loss ** 2 / max(length, 0.1)))
    paths.sort(key=lambda p: -p.amplitude)
    return paths

# --------------------------------------------------------------------- CSI
def csi_heights(subcarriers: int = 24, time_steps: int = 18,
                body_at: float | None = None) -> list[list[float]]:
    """Channel State Information as a height field: amplitude per OFDM
    subcarrier over time. Deterministic analytic model: two-path fading
    (direct + one reflection) gives frequency-selective nulls; when a body
    crosses (body_at = time fraction), a moving notch + amplitude dip
    appears — that dip is literally what Wi-Fi sensing reads."""
    grid: list[list[float]] = []
    for t in range(time_steps):
        tf = t / max(time_steps - 1, 1)
        row = []
        for k in range(subcarriers):
            kf = k / max(subcarriers - 1, 1)
            # two-path interference: |1 + a*exp(j*(phi0 + 2pi*kf*tau))|
            tau = 2.6 + 0.35 * math.sin(tf * math.tau * 0.7)
            a = 0.72
            h = math.sqrt(1 + a * a + 2 * a * math.cos(
                0.9 + math.tau * kf * tau + 1.3 * tf))
            if body_at is not None:
                notch = math.exp(-((kf - (0.25 + 0.5 * tf)) ** 2) / 0.012)
                dip = math.exp(-((tf - body_at) ** 2) / 0.02)
                h *= (1.0 - 0.55 * notch * dip)
            row.append(round(h / 1.72, 4))   # normalise to ~0..1
        grid.append(row)
    return grid

# ---------------------------------------------------------- body perturb.
@dataclass(frozen=True)
class BodyPerturbation:
    """Wavefront shells displaced by a body volume: points near the body
    axis are pushed back (absorption/scatter) and a shadow cone of reduced
    amplitude forms behind the body. Abstract volume only — no human
    figure (standing Storyloom rule)."""
    body_centre: Vec
    body_radius: float
    shadow_dir: Vec         # propagation direction past the body
    shadow_half_angle_deg: float = 26.0

def perturb_shell_point(p: Vec, shell_centre: Vec,
                        body: BodyPerturbation) -> tuple[Vec, float]:
    """Returns (displaced point, amplitude factor 0..1)."""
    to_body = vsub(body.body_centre, shell_centre)
    dist_body = vlen(to_body)
    radial = vnorm(vsub(p, shell_centre))
    # angular distance of this ray from the body direction
    cosang = sum(radial[i] * vnorm(to_body)[i] for i in range(3))
    ang = math.degrees(math.acos(max(-1.0, min(1.0, cosang))))
    body_ang = math.degrees(math.atan2(body.body_radius, max(dist_body, 0.1)))
    if ang < body_ang * 2.2:
        # inside/near body cone: wavefront lags (pushed toward source)
        lag = 0.38 * math.exp(-(ang / max(body_ang, 1.0)) ** 2)
        p = vsub(p, vmul(radial, lag))
        amp = 0.25 + 0.75 * (ang / (body_ang * 2.2))
    else:
        amp = 1.0
    # shadow behind body: points past the body inside the cone lose energy
    rel = vsub(p, body.body_centre)
    along = sum(rel[i] * vnorm(body.shadow_dir)[i] for i in range(3))
    if along > 0:
        perp = vlen(vsub(rel, vmul(vnorm(body.shadow_dir), along)))
        cone_r = body.body_radius + along * math.tan(
            math.radians(body.shadow_half_angle_deg))
        if perp < cone_r:
            amp *= 0.30 + 0.70 * (perp / cone_r)
    return p, round(max(0.05, min(1.0, amp)), 4)

# ------------------------------------------------- topic generalisation
@dataclass(frozen=True)
class TopicSignal:
    """How the same 3D signal language generalises to the other topics.
    Every topic gets physical structure; none gets a flat icon/ring."""
    topic: str
    emitter: str
    receiver: str
    wavefront: str          # shell family description
    anatomy: str            # E/B-ribbon equivalent
    multipath: str
    readout: str            # CSI-field equivalent
    perturbation: str

TOPICS: dict[str, TopicSignal] = {
    "wifi": TopicSignal(
        "wifi", "router antennas (3, tilted, jointed)", "phone / laptop",
        "spherical shells from each antenna tip, alpha ~ 1/r",
        "E/B perpendicular sine ribbons, lambda scaled from 12.5 cm",
        "ray tubes bouncing floor/ceiling/walls to receiver",
        "CSI bar field: 24 subcarriers x time, moving notch",
        "body volume displaces shells + shadow cone = sensing signal"),
    "gps": TopicSignal(
        "gps", "satellite dish / phased array panel", "phone on ground",
        "shells from satellite, huge radius, near-planar at ground but "
        "still 3-plane great circles, never a flat ring",
        "code-phase ribbons: E/B replaced by C/A code chip train tubes",
        "ground/wall reflection path vs direct path (multipath error)",
        "pseudorange bars per satellite converging to a point fix",
        "building volume shadows shells = urban canyon signal loss"),
    "radar": TopicSignal(
        "radar", "rotating dish / magnetron waveguide", "target object",
        "sweep wedge volume + expanding echo shells from target",
        "chirp ribbon: wavelength visibly compresses along axis (FMCW)",
        "clutter bounces off walls/floor vs clean target echo",
        "range-Doppler bar field (range x velocity)",
        "moving body volume Doppler-shifts echo shell spacing"),
    "webcam": TopicSignal(
        "webcam", "scene light sources / IR illuminator", "lens + sensor",
        "photon wavefront shells converging through lens elements",
        "ray bundle tubes refracting at each lens surface (Snell bends)",
        "stray-light bounce paths inside barrel vs imaging path",
        "sensor pixel well bar field filling with charge (rows x cols)",
        "hand volume occludes shells = auto-exposure dip"),
    "qr": TopicSignal(
        "qr", "scanner illuminator / camera", "printed module grid",
        "illumination frustum volume sweeping the code plane",
        "scanline ribbon extruded into a light sheet volume",
        "gloss reflection path washing out modules vs diffuse path",
        "module grid extruded as bars: finder/timing/data heights",
        "finger volume shadows modules = decode failure region"),
}

# ------------------------------------------------------------- scene plan
@dataclass
class ScenePlan:
    """Declarative plan the Blender builder executes and the gate audits.
    hero_kind is a closed vocabulary; flat kinds exist only so the gate
    can name and reject them."""
    name: str
    topic: str
    hero_kind: str
    signal_objects: int = 0
    depth_spread: float = 0.0
    shell_count: int = 0
    shell_planes: int = 0
    ray_paths: int = 0
    field_ribbons: int = 0
    csi_bars: int = 0
    animated: int = 0
    parts: list = field(default_factory=list)

FLAT_HERO_KINDS = frozenset({
    "flat_circle", "concentric_rings", "frequency_ring", "2d_icon",
    "flat_sine", "ring_icon", "wifi_arcs_2d",
})
SIGNAL_HERO_KINDS = frozenset({
    "wavefront_shells", "eb_field_ribbons", "multipath_rays",
    "csi_field", "body_perturbation", "signal_anatomy",
})

def wifi_scene_plans() -> list[ScenePlan]:
    """The five Wi-Fi anchor beats (word-locked by the core, not here)."""
    shells = wavefront_shells((0, 0.55, 2.55))
    paths = multipath((0, 0.55, 2.55), (1.9, -0.9, 1.25),
                      (-3.2, -1.3, 0.0), (3.2, 2.6, 4.4))
    grid = csi_heights(body_at=0.55)
    return [
        ScenePlan("wifi_wavefront", "wifi", "wavefront_shells",
                  signal_objects=len(shells) * 4 + 3,
                  depth_spread=shell_depth_spread(shells),
                  shell_count=len(shells), shell_planes=3, animated=8),
        ScenePlan("wifi_field_anatomy", "wifi", "eb_field_ribbons",
                  signal_objects=2 + 24, depth_spread=0.9,
                  field_ribbons=2, animated=6),
        ScenePlan("wifi_multipath", "wifi", "multipath_rays",
                  signal_objects=len(paths) * 3,
                  depth_spread=4.4, ray_paths=len(paths), animated=7),
        ScenePlan("wifi_csi", "wifi", "csi_field",
                  signal_objects=sum(len(r) for r in grid),
                  depth_spread=1.8, csi_bars=sum(len(r) for r in grid),
                  animated=12),
        ScenePlan("wifi_body", "wifi", "body_perturbation",
                  signal_objects=len(shells) * 4 + 6,
                  depth_spread=shell_depth_spread(shells),
                  shell_count=len(shells), shell_planes=3, animated=9),
    ]
