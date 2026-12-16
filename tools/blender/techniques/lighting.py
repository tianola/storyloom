"""Camera-relative key placement, shared by every beat that has to read as a photograph.

Pure arithmetic on purpose: no bpy import, so the geometry is unit-testable without
starting Blender, and the rule it encodes can be asserted against the whole beat list.

The rule is worth spelling out because eighteen of nineteen Artemis II beats broke it.
A sun lamp renders its direction only (see common.add_sun_light), so a call site is free
to pick an azimuth that nobody checks against the camera. Every `(5, -10, 15)`-style
location in this project was chosen to look good as a *vector*, and the camera in all of
those beats looks along roughly the same horizontal direction the light travels in. Front
light is not a softer look, it is a shadowless one: each shadow falls behind the object
that cast it, so a 5 cm rock and a 30 cm rock return the same grey and no amount of
subdivided terrain survives the shot. Raking light is the only thing that makes relief
legible, and raking means perpendicular to the view axis, which is what `key_location`
computes instead of trusting the eye.
"""
import math

# Past twenty degrees toward the lens the key is back inside the camera's quadrant and the
# shadows start hiding behind their casters again. Rim bias (positive yaw) is unbounded
# here because a back-lit beat is a deliberate choice, not an accident.
MAX_FRONT_YAW = -20.0

# A habitat throws a shadow several times its own height at this elevation, which is what
# the Apollo site surveys measure; higher suns flatten the ground no matter the azimuth.
LUNAR_KEY_ELEVATION = 17.0


def key_location(cam_location, cam_target, elevation=LUNAR_KEY_ELEVATION, side=1.0,
                 yaw=0.0, distance=14.0):
    """World position for a sun that grazes the frame instead of lighting it from the lens.

    `side` picks frame-right (+1) or frame-left (-1); choose it so specular panels catch a
    glint rather than the mirror reflection of the whole disc into the lens. `yaw` leans the
    key off exactly-perpendicular: positive toward the far side of the subject for rim.
    `distance` is meaningless to a sun and exists only so the returned vector stays honest
    about its own elevation.
    """
    if yaw < MAX_FRONT_YAW:
        raise ValueError(
            f"yaw {yaw:+.1f} deg puts the key {abs(yaw):.1f} deg inside the camera's own "
            "quadrant, which is the flat shadowless look this helper exists to prevent")
    vx = cam_target[0] - cam_location[0]
    vy = cam_target[1] - cam_location[1]
    view = math.hypot(vx, vy)
    if view < 1e-6:
        # Looking straight down: every azimuth is perpendicular, so pick one and stay stable.
        vx, vy = 0.0, 1.0
    else:
        vx, vy = vx / view, vy / view
    # Frame-right is the view axis turned a quarter turn, and it is perpendicular by
    # construction, which is the entire point.
    rx, ry = vy, -vx
    lean = math.radians(yaw)
    sx = side * rx * math.cos(lean) + vx * math.sin(lean)
    sy = side * ry * math.cos(lean) + vy * math.sin(lean)
    norm = math.hypot(sx, sy)
    if norm < 1e-9:
        raise ValueError("key direction collapsed to zero — check cam_location and cam_target")
    sx, sy = sx / norm, sy / norm
    elev = math.radians(elevation)
    return (sx * distance * math.cos(elev),
            sy * distance * math.cos(elev),
            distance * math.sin(elev))


def front_light(cam_location, cam_target, sun_location):
    """How much the key travels the way the lens looks: +1 shadowless, 0 raking, -1 rim."""
    vx = cam_target[0] - cam_location[0]
    vy = cam_target[1] - cam_location[1]
    view = math.hypot(vx, vy)
    travel_x, travel_y = -sun_location[0], -sun_location[1]
    travel = math.hypot(travel_x, travel_y)
    if view < 1e-9 or travel < 1e-9:
        return 0.0
    return (vx / view) * (travel_x / travel) + (vy / view) * (travel_y / travel)


# ---------------------------------------------------------------------------
# Palette: one source of truth, derived values (pure, unit-testable)
# ---------------------------------------------------------------------------
# workflow/style.json is the only palette source. It carries the same colour
# in three spellings that must agree: graphics.palette hex (what 2D/text
# uses), palette.<name>.rgb_linear (what the 3D kit builds with) and the
# fern_grade.color.palette table (hex + linear + oklch per role). The round-1
# drift was exactly two golds: graphics/video-system accent #d9822b against
# a 3D accent linear (0.838, 0.52, 0.10), which displays as #ecbf59. The
# render already applied the spec gold, so the contract accent is reconciled
# to #d9822b and `palette_drift` below is the check that must catch any
# future second gold, in any spelling, as an error.

def hex_to_linear(hex_colour):
    """'#d9822b' -> linear RGB tuple (sRGB EOTF), the spelling Blender wants."""
    h = hex_colour.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"not a #rrggbb colour: {hex_colour!r}")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def linear_to_hex(rgb_linear):
    """Linear RGB tuple -> '#rrggbb' (inverse of hex_to_linear, clamped)."""
    out = []
    for c in rgb_linear[:3]:
        c = min(1.0, max(0.0, float(c)))
        s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(round(s * 255))
    return "#%02x%02x%02x" % tuple(out)


def relative_luminance(rgb_linear):
    r, g, b = rgb_linear[:3]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a_linear, b_linear):
    la, lb = relative_luminance(a_linear), relative_luminance(b_linear)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def tone_steps(rgb_linear, steps=3, *, floor=0.16, ceiling=1.0):
    """`steps` matte tone values of one colour, dark to light, in linear RGB.

    The house style is 2-3 tone steps with rim light, not photoreal PBR:
    environment and cast materials pick from these steps so a set reads as
    one family instead of every prop inventing its own shade. Steps are
    geometric in luminance (equal ratios read as equal steps) and the hue
    is preserved by scaling, never by shifting channels independently.
    """
    if steps < 2:
        raise ValueError("tone_steps needs at least 2 steps")
    out = []
    for i in range(steps):
        # geometric ladder from `floor` of the colour to the colour itself
        k = floor * (1.0 / floor) ** (i / (steps - 1))
        out.append(tuple(min(ceiling, c * k) for c in rgb_linear[:3]))
    return out


def canonical_palette(style):
    """{role: {"hex", "linear"}} from style.json's fern_grade.color.palette,
    falling back to graphics.palette hexes. One table, every consumer."""
    fern = ((style.get("fern_grade") or {}).get("color") or {}).get("palette") or {}
    graphics = (style.get("graphics") or {}).get("palette") or {}
    out = {}
    for role, hex_colour in graphics.items():
        out[role] = {"hex": hex_colour.lower(), "linear": hex_to_linear(hex_colour)}
    for role, entry in fern.items():
        if isinstance(entry, dict) and entry.get("hex"):
            out[role] = {"hex": entry["hex"].lower(),
                         "linear": tuple(entry.get("rgb_linear") or hex_to_linear(entry["hex"]))}
    return out


def palette_drift(style, system=None, *, tolerance=0.02):
    """Findings (severity error) where any palette spelling disagrees.

    Checks, all against the canonical table: graphics hex vs fern table,
    palette.<role>.rgb_linear vs its hex, fern table linear vs its hex,
    and a video-system palette (dict of role -> {"hex": ...} or hex string)
    vs canonical. A declared episode accent swap is the only legal
    difference, and it must be declared in fern_grade.color, not typed
    into a consumer.
    """
    findings = []
    canon = canonical_palette(style)
    graphics = (style.get("graphics") or {}).get("palette") or {}
    for role, hex_colour in graphics.items():
        if role in canon and hex_colour.lower() != canon[role]["hex"]:
            findings.append({"severity": "error", "field": f"graphics.palette.{role}",
                             "message": f"palette drift: graphics {role} {hex_colour} is not "
                                        f"the canonical {canon[role]['hex']}"})
    for role, entry in (style.get("palette") or {}).items():
        if not isinstance(entry, dict) or not entry.get("rgb_linear"):
            continue
        declared_hex = entry.get("hex") or (canon.get(role) or {}).get("hex")
        if not declared_hex:
            continue
        shown = linear_to_hex(entry["rgb_linear"])
        if shown.lower() != declared_hex.lower():
            findings.append({"severity": "error", "field": f"palette.{role}",
                             "message": f"palette drift: palette.{role} rgb_linear displays as "
                                        f"{shown}, not the canonical {declared_hex}"})
    fern = ((style.get("fern_grade") or {}).get("color") or {}).get("palette") or {}
    for role, entry in fern.items():
        if isinstance(entry, dict) and entry.get("hex") and entry.get("rgb_linear"):
            shown = linear_to_hex(entry["rgb_linear"])
            if shown.lower() != entry["hex"].lower():
                findings.append({"severity": "error", "field": f"fern_grade.color.palette.{role}",
                                 "message": f"palette drift: {role} linear displays as {shown}, "
                                            f"not its declared hex {entry['hex']}"})
            want = hex_to_linear(entry["hex"])
            if any(abs(a - b) > tolerance for a, b in zip(entry["rgb_linear"], want)):
                findings.append({"severity": "error", "field": f"fern_grade.color.palette.{role}",
                                 "message": f"palette drift: {role} rgb_linear {entry['rgb_linear']} "
                                            f"is not the linear form of {entry['hex']}"})
    if system:
        for role, entry in (system.get("palette") or {}).items():
            hex_colour = entry.get("hex") if isinstance(entry, dict) else entry
            if hex_colour and role in canon and hex_colour.lower() != canon[role]["hex"]:
                findings.append({"severity": "error", "field": f"palette.{role}",
                                 "message": f"palette drift: video system {role} {hex_colour} is "
                                            f"not the canonical {canon[role]['hex']} "
                                            f"(workflow/style.json fern_grade.color.palette)"})
    return findings


# ---------------------------------------------------------------------------
# Environment plan: depth with a purpose (pure placement, no bpy)
# ---------------------------------------------------------------------------
# Every frame needs three depth layers and a focal hierarchy, or it reads
# as a subject floating in a void (the round-1 empty_shot warnings). The
# plan is arithmetic so it can be asserted: foreground stays out of the
# central cone and below the focal height, the accent never becomes the
# largest area, practicals are counted and budgeted, and the same seed
# always builds the same set. sets.dress_environment turns a plan into
# merged geometry; look.shoot applies the studio plan by default so a beat
# is dressed even before the storyboard declares an environment.

ENVIRONMENT_KINDS = ("studio", "campus", "office", "server", "document",
                     "map", "street", "stage")

# per-kind dressing vocabulary: (background panels, midground frames,
# foreground blocks, practical strips) at reach 1.0; scaled by reach.
_ENV_VOCAB = {
    "studio":   {"panels": 7, "frames": 4, "blocks": 6, "practicals": 5},
    "campus":   {"panels": 5, "frames": 6, "blocks": 8, "practicals": 6},
    "office":   {"panels": 8, "frames": 4, "blocks": 6, "practicals": 6},
    "server":   {"panels": 9, "frames": 6, "blocks": 4, "practicals": 8},
    "document": {"panels": 5, "frames": 2, "blocks": 4, "practicals": 3},
    "map":      {"panels": 6, "frames": 2, "blocks": 4, "practicals": 4},
    "street":   {"panels": 7, "frames": 6, "blocks": 8, "practicals": 7},
    "stage":    {"panels": 7, "frames": 2, "blocks": 4, "practicals": 5},
}


def _seeded(seed, index):
    """Deterministic 0..1 from (seed, index): no random module, no drift."""
    x = math.sin(seed * 127.1 + index * 311.7) * 43758.5453
    return x - math.floor(x)


def environment_plan(kind="studio", target=(0.0, 0.0, 1.0), reach=10.0,
                     azimuth_deg=-90.0, seed=7):
    """Layered set dressing around `target`, camera at `azimuth_deg`.

    Azimuth follows the kit orbit convention: the camera sits at
    target + reach*(cos(az), sin(az)) horizontally, so -90 looks along +Y.
    Returns {"kind", "target", "reach", "layers": {foreground, midground,
    background, practicals}, "focal": {...}} where each item is
    {"loc", "size", "rot_z", "role"} in world units. Roles are material
    roles (backdrop, panel, frame, block, practical_warm, practical_cool,
    accent_hairline), never colours: the builder maps roles through the
    canonical palette tone steps.
    """
    if kind not in _ENV_VOCAB:
        raise ValueError(f"unknown environment kind {kind!r}; "
                         f"expected one of {ENVIRONMENT_KINDS}")
    if reach <= 0:
        raise ValueError("reach must be positive")
    vocab = _ENV_VOCAB[kind]
    tx, ty, tz = (float(v) for v in target)
    az = math.radians(azimuth_deg)
    # view direction (camera -> target) and frame-right, horizontal
    vx, vy = -math.cos(az), -math.sin(az)
    rx, ry = vy, -vx

    def place(along, across, z):
        """along: +behind target, -toward camera; across: frame-right."""
        return (tx + vx * along * reach + rx * across * reach,
                ty + vy * along * reach + ry * across * reach,
                z)

    rot_z = math.atan2(vy, vx) + math.pi / 2
    background, midground, foreground, practicals = [], [], [], []

    # Background: an arc of tall panels behind the subject. Panel widths
    # vary by seed so the wall reads built, not tiled; gaps between panels
    # are where the practical strips glow through.
    n = vocab["panels"]
    for i in range(n):
        across = -1.35 + 2.7 * (i / max(1, n - 1))
        along = 1.55 + 0.35 * (across / 1.35) ** 2
        # panel height scales with the focal height, not only reach: an
        # aerial campus shot must not grow a 20-unit wall behind a
        # 2-unit building
        height = max(2.4 * tz, 0.40 * reach) * (0.85 + 0.35 * _seeded(seed, i))
        width = reach * (2.7 / n) * (0.82 + 0.3 * _seeded(seed, 100 + i))
        background.append({
            "loc": place(along, across, height / 2),
            "size": (width, reach * 0.06, height),
            "rot_z": rot_z + math.atan2(across * 0.35, 1.55),
            "role": "panel" if i % 2 else "backdrop",
            "layer": "background",
        })
    # one accent hairline across the backdrop, low: the signature colour
    # as a line, never as an area
    background.append({
        "loc": place(1.52, 0.0, max(0.35 * tz, 0.06 * reach)),
        "size": (reach * 2.2, reach * 0.02, reach * 0.010),
        "rot_z": rot_z, "role": "accent_hairline", "layer": "background",
    })

    # Midground: side frames/pillars at the focal depth, framing the
    # subject without touching the central cone.
    n = vocab["frames"]
    for i in range(n):
        side = -1 if i % 2 == 0 else 1
        rank = i // 2
        across = side * (0.95 + 0.28 * rank)
        along = 0.25 + 0.55 * rank
        height = max(1.9 * tz, 0.30 * reach) * (0.85 + 0.3 * _seeded(seed, 200 + i))
        midground.append({
            "loc": place(along, across, height / 2),
            "size": (reach * 0.09, reach * 0.09, height),
            "rot_z": rot_z, "role": "frame", "layer": "midground",
        })
        # a crossbar on the nearest pair turns pillars into a proscenium
        if rank == 0:
            midground.append({
                "loc": place(along, side * 0.95, height),
                "size": (reach * 0.5, reach * 0.07, reach * 0.06),
                "rot_z": rot_z, "role": "frame", "layer": "midground",
            })

    # Foreground: low blocks/steps at the bottom corners only. Height is
    # capped well under the focal height and |across| keeps them out of
    # the central cone, so they add parallax without occluding the subject
    # or a label.
    n = vocab["blocks"]
    for i in range(n):
        side = -1 if i % 2 == 0 else 1
        rank = i // 2
        across = side * (0.72 + 0.22 * rank)
        along = -0.55 - 0.18 * rank
        height = reach * (0.05 + 0.045 * _seeded(seed, 300 + i))
        foreground.append({
            "loc": place(along, across, height / 2),
            "size": (reach * (0.34 + 0.2 * _seeded(seed, 400 + i)),
                     reach * 0.16, height),
            "rot_z": rot_z + side * 0.06, "role": "block",
            "layer": "foreground",
        })

    # Practicals: visible light sources in the set (strips in the panel
    # gaps, low runway lights toward the focal point). Emissive geometry,
    # not lamps: they read as light without paying for more area lights.
    n = vocab["practicals"]
    for i in range(n):
        if i % 2 == 0:
            across = -1.1 + 2.2 * (i / max(1, n - 1))
            practicals.append({
                "loc": place(1.50, across, max(1.1 * tz, 0.20 * reach)),
                "size": (reach * 0.025, reach * 0.02,
                         max(2.0 * tz, 0.34 * reach)),
                "rot_z": rot_z, "role": "practical_warm",
                "layer": "practicals",
            })
        else:
            side = -1 if (i // 2) % 2 == 0 else 1
            practicals.append({
                "loc": place(-0.15 - 0.3 * (i // 2), side * 0.62, reach * 0.035),
                "size": (reach * 0.16, reach * 0.03, reach * 0.025),
                "rot_z": rot_z, "role": "practical_cool",
                "layer": "practicals",
            })

    return {
        "kind": kind, "target": (tx, ty, tz), "reach": reach,
        "azimuth_deg": azimuth_deg, "seed": seed,
        "layers": {"foreground": foreground, "midground": midground,
                   "background": background, "practicals": practicals},
        "focal": {"loc": (tx, ty, tz), "height": tz,
                  "rule": "subject brightest, accent a hairline, "
                          "foreground below focal height and outside centre"},
    }


def plan_coverage(plan):
    """Rough frame-filling numbers for a plan, for tests and QC prose.

    Areas are front-face areas in reach^2 units. `accent_share` must stay
    a hairline; every layer must be non-empty or the frame has a hole.
    """
    reach = plan["reach"]
    areas = {}
    for layer, items in plan["layers"].items():
        areas[layer] = sum(it["size"][0] * it["size"][2] for it in items) / reach ** 2
    accent = sum(it["size"][0] * it["size"][2]
                 for items in plan["layers"].values() for it in items
                 if it["role"] == "accent_hairline") / reach ** 2
    total = sum(areas.values()) or 1e-9
    return {"areas": areas, "accent_share": accent / total,
            "layers_present": [k for k, v in plan["layers"].items() if v],
            "practicals": len(plan["layers"]["practicals"])}


def composition_problems(plan):
    """Assertable focal-hierarchy rules; empty list means the plan is sane."""
    problems = []
    cov = plan_coverage(plan)
    for layer in ("foreground", "midground", "background", "practicals"):
        if not plan["layers"][layer]:
            problems.append(f"environment has no {layer} layer")
    if cov["accent_share"] > 0.05:
        problems.append(f"accent is {cov['accent_share']:.1%} of dressed area; "
                        f"it must stay a hairline, never the largest area")
    tx, ty, _tz = plan["target"]
    reach = plan["reach"]
    for it in plan["layers"]["foreground"]:
        dx, dy = it["loc"][0] - tx, it["loc"][1] - ty
        if math.hypot(dx, dy) < 0.45 * reach:
            problems.append("foreground block inside the central cone")
        if it["size"][2] > 0.16 * reach:
            problems.append("foreground block tall enough to occlude the subject")
    return problems


# ---------------------------------------------------------------------------
# Cast plan: declared roles, consistent silhouettes (pure placement)
# ---------------------------------------------------------------------------
# Cast is a declared decision per beat, never an absence by default. Roles
# are silhouettes a viewer reads at a glance (official, engineer, citizen)
# in one stylized family: same proportions, role carried by outfit colour
# step, one prop and posture. No likenesses, no uncanny faces.

CAST_ROLES = ("official", "engineer", "citizen", "researcher", "student",
              "presenter", "security", "guide")

_CAST_POSES = {
    "official": "stand", "engineer": "point", "citizen": "stand",
    "researcher": "work", "student": "stand", "presenter": "point",
    "security": "stand", "guide": "point",
}
_CAST_PROPS = {
    "official": "folder", "engineer": "hardhat", "citizen": "scarf",
    "researcher": "laptop", "student": "backpack", "presenter": "folder",
    "security": "badge", "guide": "scarf",
}


def cast_plan(roles, centre=(0.0, 0.0, 0.0), spacing=1.75, lead=None,
              facing_deg=0.0, scale=1.45):
    """Placements for a people-row of declared roles.

    The lead stands a step toward camera and carries the only accent trim;
    everyone else staggers in depth and varies a few percent in height so
    the row reads as people, not clones. Deterministic in the role list.
    """
    roles = list(roles)
    if not roles:
        raise ValueError("cast_plan needs at least one declared role")
    unknown = [r for r in roles if r not in CAST_ROLES]
    if unknown:
        raise ValueError(f"unknown cast role(s) {unknown}; expected {CAST_ROLES}")
    if lead is None:
        lead = (len(roles) + 1) // 2
    if not 1 <= lead <= len(roles):
        raise ValueError(f"lead {lead} outside 1..{len(roles)}")
    cx, cy, cz = (float(v) for v in centre)
    facing = math.radians(facing_deg)
    # row axis is frame-right of the facing direction; depth is toward camera
    ax, ay = math.cos(facing), math.sin(facing)
    dx, dy = math.sin(facing), -math.cos(facing)
    out = []
    for k, role in enumerate(roles):
        offset = (k - (len(roles) - 1) / 2) * spacing
        depth = 0.5 if k + 1 == lead else (0.18 if k % 2 else 0.0)
        out.append({
            "role": role, "pose": _CAST_POSES[role], "prop": _CAST_PROPS[role],
            "loc": (cx + ax * offset + dx * depth,
                    cy + ay * offset + dy * depth, cz),
            "facing": facing + math.radians(-6 + 12 * _seeded(11, k)),
            "scale": scale * (1.0 if k + 1 == lead else 0.94 + 0.09 * _seeded(23, k)),
            "lead": k + 1 == lead,
            "accent_trim": k + 1 == lead,
            "tone_index": k % 3,
        })
    return out
