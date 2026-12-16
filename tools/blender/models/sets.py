"""Reusable people, places and diagrams-in-space. Same contract as hardware.py: each
builder returns the pieces a beat may want to move.

Round 2 (look/environment/cast): a beat is never a subject in a void.
`dress_environment` builds the layered plan from techniques/lighting.py
(foreground / midground / background / practicals, merged geometry, matte
tone steps from the canonical palette), `figure` carries a declared cast
role, and `people_row` / `campus_building` dress their own ground.
"""
import math
import sys
from pathlib import Path

import kit
from kit import placed

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "techniques"))
from lighting import cast_plan, environment_plan, hex_to_linear, tone_steps  # noqa: E402

# Cast role wardrobe: muted tone steps of the canonical palette family.
# One accent trim exists in a row (the lead); everyone else is slate, ink,
# cool or warm at a low step, so the eye lands on the lead first.
ROLE_JACKETS = {
    "official": (0.030, 0.038, 0.055),     # ink suit
    "engineer": (0.055, 0.10, 0.16),       # cool work jacket
    "citizen": (0.14, 0.10, 0.07),         # warm coat
    "researcher": (0.09, 0.11, 0.10),      # grey-green lab coat over slate
    "student": (0.10, 0.07, 0.14),         # muted violet hoodie
    "presenter": (0.045, 0.045, 0.05),     # near-black stage jacket
    "security": (0.025, 0.03, 0.04),       # darkest uniform
    "guide": (0.12, 0.09, 0.05),           # warm guide coat
}
SKIN_TONES = ((0.62, 0.45, 0.34), (0.45, 0.30, 0.20), (0.78, 0.58, 0.44),
              (0.30, 0.19, 0.13))
HAIR_TONES = ((0.05, 0.04, 0.035), (0.16, 0.10, 0.06), (0.35, 0.33, 0.32),
              (0.08, 0.06, 0.05))


def figure(name, loc, facing=0.0, jacket=None, seated=False, scale=1.0,
           role=None, pose="stand", tone_index=0, accent_trim=False):
    """A low-poly person: faceted head, tapered torso, arms and legs. Deliberately not
    a likeness of anyone: the narration names people, the picture only stands for them."""
    if jacket is None and role in ROLE_JACKETS:
        jacket = kit.mat(f"kit-jacket-{role}", ROLE_JACKETS[role], roughness=0.78)
    jacket = jacket or kit.slate()
    skin = kit.mat(f"kit-skin-{tone_index % len(SKIN_TONES)}",
                   SKIN_TONES[tone_index % len(SKIN_TONES)], roughness=0.75)
    trousers = kit.mat("kit-trousers", (0.05, 0.055, 0.065), roughness=0.8)
    hip = 0.55 if seated else 0.95
    parts = []
    torso = kit.cyl(f"{name}-torso", (0, 0, hip + 0.36), 0.20, 0.72, jacket, verts=8, radius2=0.27)
    torso.scale = (1.0, 0.62, 1.0)
    neck = kit.cyl(f"{name}-neck", (0, 0, hip + 0.76), 0.07, 0.10, skin, verts=8)
    head = kit.ico(f"{name}-head", (0, 0, hip + 0.95), 0.155, skin, subdivisions=1)
    head.scale = (0.92, 1.0, 1.12)
    hair = kit.ico(f"{name}-hair", (0, 0.015, hip + 1.01), 0.158,
                   kit.mat(f"kit-hair-{tone_index % len(HAIR_TONES)}",
                           HAIR_TONES[tone_index % len(HAIR_TONES)], roughness=0.85),
                   subdivisions=1)
    hair.scale = (0.95, 1.0, 0.80)
    parts += [torso, neck, head, hair]
    for sx in (-1, 1):
        arm = kit.cyl(f"{name}-arm{sx}", (sx * 0.31, -0.10 if seated else 0.0, hip + 0.40), 0.065, 0.62, jacket,
                      verts=6, radius2=0.08)
        arm.rotation_euler = (math.radians(50 if seated else 6), math.radians(-8 * sx), 0)
        hand = kit.ico(f"{name}-hand{sx}", (sx * 0.34, -0.36 if seated else -0.03, hip + (0.20 if seated else 0.07)),
                       0.06, skin, subdivisions=1)
        if seated:
            thigh = kit.cyl(f"{name}-thigh{sx}", (sx * 0.12, -0.24, hip - 0.02), 0.09, 0.52, trousers, verts=6,
                            rot=(math.radians(90), 0, 0))
            shin = kit.cyl(f"{name}-shin{sx}", (sx * 0.12, -0.48, hip * 0.5 - 0.02), 0.075, hip, trousers, verts=6)
            parts += [thigh, shin]
        else:
            leg = kit.cyl(f"{name}-leg{sx}", (sx * 0.12, 0, hip / 2), 0.075, hip, trousers, verts=6, radius2=0.10)
            parts.append(leg)
        shoe = kit.box(f"{name}-shoe{sx}", (sx * 0.12, -0.54 if seated else -0.06, 0.04), (0.12, 0.28, 0.08),
                       kit.epoxy(), bevel=0.02)
        parts += [arm, hand, shoe]
    # jacket collar: two lapel wedges
    for sx in (-1, 1):
        lapel = kit.box(f"{name}-lapel{sx}", (sx * 0.09, -0.155, hip + 0.60), (0.11, 0.03, 0.26), jacket, bevel=0.01)
        lapel.rotation_euler = (math.radians(-8), math.radians(18 * sx), 0)
        parts.append(lapel)
    if pose == "point" and not seated:
        # right arm raised toward the subject: posture carries the verb
        parts.append(kit.rod(f"{name}-point-arm", (0.30, -0.02, hip + 0.62),
                             (0.58, -0.34, hip + 0.92), 0.06, jacket, verts=8))
        parts.append(kit.ico(f"{name}-point-hand", (0.58, -0.34, hip + 0.92), 0.06,
                             skin, subdivisions=1))
    # one prop per role: silhouette first, detail second, no likeness
    if role == "engineer":
        parts.append(kit.ico(f"{name}-hardhat", (0, 0.01, hip + 1.06), 0.175,
                             kit.mat("kit-hardhat", kit.ACCENT, roughness=0.5),
                             subdivisions=1))
        parts[-1].scale = (1.0, 1.0, 0.62)
        parts.append(kit.cyl(f"{name}-hardhat-brim", (0, 0, hip + 1.03), 0.20, 0.025,
                             kit.mat("kit-hardhat", kit.ACCENT, roughness=0.5),
                             verts=20))
        vest = kit.mat("kit-vest", (0.30, 0.34, 0.05), roughness=0.8)
        parts.append(kit.box(f"{name}-vest", (0, -0.155, hip + 0.38), (0.34, 0.03, 0.42),
                             vest, bevel=0.01))
    elif role in ("official", "presenter"):
        shirt = kit.mat("kit-shirt", (0.72, 0.70, 0.66), roughness=0.8)
        parts.append(kit.box(f"{name}-shirt", (0, -0.16, hip + 0.55), (0.16, 0.03, 0.34),
                             shirt, bevel=0.01))
        tie = kit.accent() if accent_trim else kit.mat("kit-tie", (0.10, 0.05, 0.05),
                                                       roughness=0.7)
        parts.append(kit.box(f"{name}-tie", (0, -0.185, hip + 0.50), (0.055, 0.02, 0.40),
                             tie, bevel=0.008))
        parts.append(kit.box(f"{name}-folder", (-0.38, -0.10, hip + 0.28),
                             (0.30, 0.045, 0.42), kit.slate(), bevel=0.01))
    elif role == "researcher":
        coat = kit.mat("kit-labcoat", (0.55, 0.56, 0.54), roughness=0.85)
        parts.append(kit.box(f"{name}-labcoat", (0, -0.14, hip + 0.30), (0.40, 0.05, 0.72),
                             coat, bevel=0.02))
        parts.append(kit.box(f"{name}-laptop", (0.30, -0.28, hip + 0.22),
                             (0.36, 0.03, 0.26), kit.epoxy(), bevel=0.01))
    elif role == "student":
        parts.append(kit.box(f"{name}-backpack", (0, 0.24, hip + 0.42),
                             (0.36, 0.20, 0.52),
                             kit.mat("kit-backpack", (0.16, 0.10, 0.22), roughness=0.85),
                             bevel=0.06))
    elif role == "security":
        parts.append(kit.cyl(f"{name}-cap", (0, 0, hip + 1.05), 0.17, 0.09,
                             jacket, verts=16))
        parts.append(kit.box(f"{name}-badge", (0.14, -0.185, hip + 0.58),
                             (0.07, 0.02, 0.09),
                             kit.mat("kit-badge", (0.55, 0.52, 0.45), metallic=0.5,
                                     roughness=0.45), bevel=0.008))
    elif role in ("citizen", "guide"):
        scarf = kit.accent() if accent_trim else kit.mat(
            "kit-scarf", hex_to_linear("#2f6f9f"), roughness=0.85)
        parts.append(kit.cyl(f"{name}-scarf", (0, 0, hip + 0.74), 0.17, 0.13,
                             scarf, verts=16))
    if accent_trim and role not in ("official", "presenter", "citizen", "guide"):
        parts.append(kit.box(f"{name}-accent-trim", (0, -0.175, hip + 0.66),
                             (0.30, 0.02, 0.045), kit.accent(), bevel=0.008))
    # contact shadow disc: the figure stands somewhere, even where the
    # area-light shadow is soft
    shadow = kit.cyl(f"{name}-contact", (0, 0, 0.012), 0.26, 0.012,
                     kit.mat("kit-contact", (0.030, 0.032, 0.038), roughness=0.95),
                     verts=24)
    parts.append(shadow)
    g = kit.group(name, parts)
    g.location = loc
    g.rotation_euler = (0, 0, facing)
    g.scale = (scale, scale, scale)
    g["role"] = role or ""
    return g


def people_row(roles, centre=(0.0, 0.0, 0.14), lead=None, spacing=1.75,
               scale=1.45, plinth=True):
    """A declared cast row: roles, staggered depth, one accent lead.

    This is the people-row the storyboard should call (scenes.people_row
    still builds identical figures); returns the figure groups and pins.
    """
    plan = cast_plan(roles, centre=centre, spacing=spacing, lead=lead, scale=scale)
    width = max(3.3, len(roles) * spacing * 0.62 + 1.2)
    if plinth:
        kit.cyl("cast-plinth", (centre[0], centre[1], 0.07), width, 0.14,
                kit.slate(), verts=64)
        kit.cyl("cast-plinth-rim", (centre[0], centre[1], 0.02), width + 0.1, 0.04,
                kit.accent(), verts=64)
        # a low backdrop step behind the row, so heads read against a
        # surface instead of the horizon line
        kit.box("cast-backdrop-step", (centre[0], centre[1] + 1.15, 0.35),
                (width * 1.7, 0.35, 0.7), kit.mat("kit-step", (0.075, 0.082, 0.095),
                                                  roughness=0.9), bevel=0.03)
    groups, pins = [], {}
    for k, member in enumerate(plan):
        groups.append(figure(f"cast-{k}-{member['role']}", member["loc"],
                             facing=member["facing"], role=member["role"],
                             pose=member["pose"], tone_index=member["tone_index"],
                             accent_trim=member["accent_trim"],
                             scale=member["scale"]))
        pins[f"person{k + 1}"] = (member["loc"][0], member["loc"][1],
                                  centre[2] + 2.05 * member["scale"])
    return {"groups": groups, "pins": pins, "plan": plan}


def dress_environment(kind="studio", target=(0.0, 0.0, 1.0), reach=10.0,
                      azimuth_deg=-90.0, seed=7, name="env"):
    """Build the layered environment plan as merged matte geometry.

    Foreground blocks, midground frames, background panels and emissive
    practicals: four merged objects per material role, so the draft render
    pays for a handful of draw calls, not a prop shop. Materials are tone
    steps of the canonical ink/cool/warm family; the accent appears once,
    as a hairline. Returns the plan (for QC prose and tests).
    """
    plan = environment_plan(kind, target=target, reach=reach,
                            azimuth_deg=azimuth_deg, seed=seed)
    ink = hex_to_linear("#14181f")
    cool = hex_to_linear("#2f6f9f")
    warm = hex_to_linear("#e0a458")
    steps = tone_steps((0.30, 0.33, 0.40), 3, floor=0.35)
    materials = {
        "backdrop": kit.mat("env-backdrop", steps[0], roughness=0.92,
                            emission=0.10, emission_color=steps[0]),
        "panel": kit.mat("env-panel", steps[1], roughness=0.88,
                         emission=0.08, emission_color=steps[1]),
        "frame": kit.mat("env-frame", steps[2], roughness=0.8),
        "block": kit.mat("env-block", tuple(c * 0.55 for c in steps[1]),
                         roughness=0.9),
        "accent_hairline": kit.glow("env-accent-hairline", 0.85),
        "practical_warm": kit.glow("env-practical-warm", 1.35,
                                   color=tuple(min(1.0, c * 1.6) for c in warm)),
        "practical_cool": kit.glow("env-practical-cool", 0.95,
                                   color=tuple(min(1.0, c * 2.2) for c in cool)),
    }
    del ink
    by_role = {}
    for items in plan["layers"].values():
        for item in items:
            by_role.setdefault(item["role"], []).append(
                placed(item["loc"], item["size"], item["rot_z"]))
    for role, matrices in by_role.items():
        kit.boxes(f"{name}-{role}", matrices, materials[role])
    return plan


def diner_booth(name="booth"):
    """A diner booth seen from the aisle: two benches, a table, a window, a hanging lamp.
    Returns the table-top height and the group for the lamp glow."""
    seat = kit.mat("kit-vinyl", (0.33, 0.07, 0.05), roughness=0.6)
    for sy, tag in ((-1, "a"), (1, "b")):
        y = sy * 1.25
        kit.box(f"{name}-seat-{tag}", (0, y, 0.40), (3.0, 0.75, 0.26), seat, bevel=0.08)
        kit.box(f"{name}-plinth-{tag}", (0, y, 0.14), (2.9, 0.65, 0.28), kit.slate(), bevel=0.01)
        back = kit.box(f"{name}-back-{tag}", (0, y + sy * 0.42, 0.95), (3.0, 0.24, 1.25), seat, bevel=0.10)
        kit.boxes(f"{name}-tufts-{tag}", [placed((-1.2 + k * 0.6, y + sy * 0.29, 1.05), (0.03, 0.02, 0.85))
                                           for k in range(5)], kit.slate())
        del back
    kit.box(f"{name}-table", (0, 0, 0.80), (2.6, 1.15, 0.07), kit.base(), bevel=0.03)
    kit.box(f"{name}-table-edge", (0, 0, 0.775), (2.64, 1.19, 0.035), kit.steel(), bevel=0.01)
    kit.cyl(f"{name}-pedestal", (0, 0, 0.40), 0.09, 0.76, kit.steel(), verts=20)
    kit.cyl(f"{name}-foot", (0, 0, 0.03), 0.42, 0.06, kit.steel(), verts=32)
    # wall with a window band behind the booth
    kit.box(f"{name}-wall-low", (1.75, 0, 0.55), (0.14, 4.6, 1.1), kit.slate(), bevel=0.01)
    kit.box(f"{name}-wall-top", (1.75, 0, 2.75), (0.14, 4.6, 0.5), kit.slate(), bevel=0.01)
    kit.boxes(f"{name}-mullions", [placed((1.75, y, 1.8), (0.10, 0.07, 1.4)) for y in (-2.25, -0.75, 0.75, 2.25)],
              kit.steel())
    kit.box(f"{name}-night", (2.6, 0, 1.8), (0.05, 6.0, 2.2), kit.mat("kit-night", (0.02, 0.03, 0.06), roughness=0.9),
            bevel=0)
    # on the table: three mugs, plates, a napkin with a sketch on it
    for k, (x, y) in enumerate(((-0.8, -0.3), (0.55, 0.32), (-0.75, 0.3))):
        kit.cyl(f"{name}-mug{k}", (x, y, 0.895), 0.065, 0.12, kit.base(), verts=20)
        kit.cyl(f"{name}-coffee{k}", (x, y, 0.953), 0.055, 0.006, kit.mat("kit-coffee", (0.05, 0.03, 0.02)), verts=20)
    kit.cyl(f"{name}-plate", (0.75, -0.28, 0.842), 0.17, 0.014, kit.base(), verts=32)
    napkin = kit.box(f"{name}-napkin", (0.0, -0.05, 0.838), (0.50, 0.36, 0.006), kit.base(), bevel=0)
    sketch = kit.glow(f"{name}-sketch-ink", 0.0)
    marks = [placed((0.0, -0.05, 0.843), (0.20, 0.20, 0.004))]
    marks += [placed((0.0 + sx * 0.14, -0.05 + (k - 2) * 0.04, 0.843), (0.07, 0.012, 0.004))
              for sx in (-1, 1) for k in range(5)]
    marks += [placed((0.0 + (k - 2) * 0.04, -0.05 + sy * 0.14, 0.843), (0.012, 0.07, 0.004))
              for sy in (-1, 1) for k in range(5)]
    kit.boxes(f"{name}-sketch", marks, sketch)
    # pendant lamp
    kit.cyl(f"{name}-cord", (0, 0, 2.75), 0.012, 1.3, kit.epoxy(), verts=6)
    kit.cyl(f"{name}-shade", (0, 0, 2.05), 0.42, 0.26, kit.slate(), verts=32, radius2=0.10)
    bulb = kit.glow(f"{name}-bulb", 9.0, color=(1.0, 0.78, 0.50))
    kit.cyl(f"{name}-bulb", (0, 0, 1.93), 0.30, 0.02, bulb, verts=32)
    del napkin
    return {"sketch_ink": sketch, "table_top": 0.84, "napkin_xyz": (0.0, -0.05, 0.85)}


def campus_building(name="hq"):
    """A low, wide technology campus building: a triangular plan with rounded corners,
    a glazed band, and a roof made of triangular skylight panels. Returns roof panels."""
    R = 7.0
    roof_z = 2.3
    def tri(r):
        return kit.rounded_polygon([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
                                    for a in (90, 210, 330)], 1.3)

    kit.prism(f"{name}-body", tri(R), 0.0, roof_z, kit.base())
    kit.prism(f"{name}-glass", tri(R * 1.012), roof_z * 0.20, roof_z * 0.74,
              kit.mat("kit-glazing", (0.05, 0.08, 0.11), metallic=0.3, roughness=0.42))
    kit.prism(f"{name}-roof", tri(R * 1.07), roof_z, roof_z + 0.14, kit.base())
    # triangular skylights tiled across the roof
    import bmesh
    import bpy
    from mathutils import Matrix
    bm_a, bm_b = bmesh.new(), bmesh.new()
    side = 0.95
    hgt = side * math.sqrt(3) / 2
    verts3 = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in (90, 210, 330)]

    def inside(px, py, margin=0.78):
        for i in range(3):
            ax, ay = verts3[i]
            bx, by = verts3[(i + 1) % 3]
            cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
            if cross < margin * math.hypot(bx - ax, by - ay):
                return False
        return True

    count = 0
    for row in range(-12, 13):
        for col in range(-24, 25):
            up = (row + col) % 2 == 0
            cx = col * side / 2
            cy = row * hgt + (hgt / 3 if up else 2 * hgt / 3) - hgt / 2
            if not inside(cx, cy):
                continue
            m = (Matrix.Translation((cx, cy, roof_z + 0.17))
                 @ Matrix.Rotation(math.radians(90 if up else 270), 4, "Z"))
            bmesh.ops.create_cone(bm_a if (row * 7 + col * 3) % 5 else bm_b, cap_ends=True, segments=3,
                                  radius1=side * 0.50, radius2=side * 0.50, depth=0.06, matrix=m)
            count += 1
    panels = []
    for bm, material, tag in ((bm_a, kit.mid(), "a"), (bm_b, kit.accent(), "b")):
        me = bpy.data.meshes.new(f"{name}-skylights-{tag}")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(material)
        panels.append(ob)
    # grounds: paths and trees
    kit.boxes(f"{name}-paths", [placed((0, -R * 0.5 - 4.0, 0.012), (1.4, 8.0, 0.02)),
                                placed((-7.5, -1.5, 0.012), (7.0, 1.2, 0.02), 0.5),
                                placed((7.5, -1.5, 0.012), (7.0, 1.2, 0.02), -0.5)], kit.mid())
    tree_mat = kit.mat("kit-tree", (0.10, 0.20, 0.13), roughness=0.85)
    trunks, n = [], 0
    for k in range(38):
        a = k * 2.399963 + 0.4
        r = 9.0 + (k * 37 % 11) * 0.62
        x, y = math.cos(a) * r, math.sin(a) * r
        if abs(x) < 1.3 and y < 0:
            continue
        trunks.append(((x, y, 0.3), 0.07, 0.6))
        crown = kit.ico(f"{name}-tree{n}", (x, y, 1.05 + (k % 3) * 0.12), 0.55 + (k % 4) * 0.08, tree_mat,
                        subdivisions=1)
        crown.scale = (1.0, 1.0, 1.25)
        n += 1
    kit.cylinders(f"{name}-trunks", trunks, kit.mat("kit-bark", (0.12, 0.09, 0.07), roughness=0.9), segments=6)

    # --- round-2 dressing: the building is a place, not a roof model ---
    # Lit window band: a deterministic pattern of warm practicals behind
    # the glazing line on the camera-facing (south) edge, merged as one
    # object. Some windows dark, most lit: an occupied building at dusk.
    warm_glow = kit.glow(f"{name}-windows", 1.55, color=(1.0, 0.72, 0.42))
    dark_glass = kit.mat("kit-window-dark", (0.03, 0.045, 0.065), roughness=0.4)
    lit, dark = [], []
    # south edge runs between the 210 and 330 degree corners
    a = (R * math.cos(math.radians(210)), R * math.sin(math.radians(210)))
    b = (R * math.cos(math.radians(330)), R * math.sin(math.radians(330)))
    for row, z in enumerate((0.62, 1.12, 1.62)):
        for k in range(17):
            u = (k + 0.5) / 17
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            # push just outside the glazed band so the windows read
            item = placed((x * 1.015, y * 1.015 - 0.03, z), (0.42, 0.05, 0.34))
            (lit if (k * 7 + row * 3) % 5 else dark).append(item)
    kit.boxes(f"{name}-windows-lit", lit, warm_glow)
    kit.boxes(f"{name}-windows-dark", dark, dark_glass)
    # entrance: canopy, lit doorway, steps and an accent hairline sign band
    door_y = a[1] - 0.55
    kit.box(f"{name}-canopy", (0, door_y, 1.55), (3.4, 1.5, 0.14), kit.base(), bevel=0.04)
    kit.box(f"{name}-canopy-trim", (0, door_y - 0.72, 1.46), (3.4, 0.06, 0.07),
            kit.accent(), bevel=0.01)
    kit.box(f"{name}-doorway", (0, door_y + 0.42, 0.72), (2.2, 0.10, 1.44),
            kit.glow(f"{name}-door-glow", 1.9, color=(1.0, 0.78, 0.5)), bevel=0.02)
    for sx in (-1, 1):
        kit.cyl(f"{name}-canopy-post{sx}", (sx * 1.5, door_y - 0.6, 0.75), 0.055, 1.5,
                kit.steel(), verts=12)
    for step in range(3):
        kit.box(f"{name}-step{step}", (0, door_y - 0.35 - step * 0.42, 0.05 + (2 - step) * 0.045),
                (3.0 - step * 0.3, 0.44, 0.09), kit.mid(), bevel=0.015)
    # plaza disc, lamp posts (practicals), benches and hedges
    kit.cyl(f"{name}-plaza", (0, door_y - 3.4, 0.03), 4.6, 0.06,
            kit.mat("kit-plaza", (0.10, 0.105, 0.115), roughness=0.85), verts=48)
    lamp_heads, lamp_posts = [], []
    for k, (x, y) in enumerate(((-4.4, door_y - 2.2), (4.4, door_y - 2.2),
                                (-6.2, door_y - 6.0), (6.2, door_y - 6.0),
                                (-2.6, door_y - 7.6), (2.6, door_y - 7.6))):
        lamp_posts.append(((x, y, 0.85), 0.045, 1.7))
        lamp_heads.append((x, y, 1.78))
    kit.cylinders(f"{name}-lamp-posts", lamp_posts, kit.epoxy(), segments=8)
    kit.balls(f"{name}-lamp-heads", lamp_heads, 0.14,
              kit.glow(f"{name}-lamp-glow", 3.2, color=(1.0, 0.80, 0.52)))
    benches = [placed((x, door_y - 4.6, 0.24), (1.5, 0.42, 0.10))
               for x in (-3.2, 3.2)]
    benches += [placed((x, door_y - 4.6, 0.10), (1.3, 0.34, 0.20))
                for x in (-3.2, 3.2)]
    kit.boxes(f"{name}-benches", benches, kit.mat("kit-bench", (0.16, 0.11, 0.07),
                                                  roughness=0.85))
    hedges = [placed((x, door_y - 1.4, 0.30), (2.6, 0.55, 0.6))
              for x in (-3.6, 3.6)]
    hedges += [placed((x, door_y - 6.4, 0.30), (3.4, 0.55, 0.6))
               for x in (-5.4, 5.4)]
    kit.boxes(f"{name}-hedges", hedges, kit.mat("kit-hedge", (0.055, 0.11, 0.065),
                                                roughness=0.95))
    # people on the plaza and path: scale and life against the building
    for k, (x, y, role) in enumerate(((-1.1, door_y - 2.6, "official"),
                                      (0.7, door_y - 3.1, "engineer"),
                                      (2.2, door_y - 5.2, "citizen"),
                                      (-2.8, door_y - 5.8, "student"))):
        figure(f"{name}-person{k}", (x, y, 0.06), facing=math.radians(180 + (k - 1) * 14),
               role=role, tone_index=k, scale=0.62)
    # two low cars with headlights: foreground scale cue, not decoration
    for k, (x, y, yaw) in enumerate(((-7.8, door_y - 5.4, 0.35), (8.1, door_y - 4.2, -0.3))):
        car = kit.box(f"{name}-car{k}", (x, y, 0.30), (2.1, 0.95, 0.42),
                      kit.mat(f"kit-car{k}", (0.10, 0.11, 0.13) if k else (0.22, 0.23, 0.25),
                              metallic=0.35, roughness=0.5), bevel=0.10)
        car.rotation_euler = (0, 0, yaw)
        cabin = kit.box(f"{name}-car-cabin{k}", (x, y, 0.62), (1.15, 0.85, 0.34),
                        dark_glass, bevel=0.09)
        cabin.rotation_euler = (0, 0, yaw)
        for sx in (-1, 1):
            hx = x + math.cos(yaw) * 1.06 - math.sin(yaw) * sx * 0.30
            hy = y + math.sin(yaw) * 1.06 + math.cos(yaw) * sx * 0.30
            kit.ico(f"{name}-headlight{k}{sx}", (hx, hy, 0.34), 0.075,
                    kit.glow(f"{name}-headlight-glow", 4.0, color=(1.0, 0.88, 0.66)),
                    subdivisions=1)
    return {"panels": panels, "roof_z": roof_z, "count": count,
            "entrance": (0, door_y, 0.8), "plaza": (0, door_y - 3.4, 0.1)}


def neural_network(name="net", layers=(4, 6, 6, 6, 3), spacing=2.3, gap=1.0):
    """A feed-forward network standing in the XZ plane, facing -Y. Each layer has its
    own emissive material so a beat can run a signal through it. Returns per-layer
    materials, node positions and the edge object."""
    mats, positions, edges = [], [], []
    x0 = -(len(layers) - 1) * spacing / 2
    for li, count in enumerate(layers):
        m = kit.glow(f"{name}-layer{li}", 0.15)
        mats.append(m)
        pts = [(x0 + li * spacing, 0.0, 0.9 + (ni - (count - 1) / 2) * gap + (max(layers) - 1) * gap / 2)
               for ni in range(count)]
        positions.append(pts)
        kit.balls(f"{name}-nodes{li}", pts, 0.26, m)
    for li in range(len(layers) - 1):
        edges += [(a, b) for a in positions[li] for b in positions[li + 1]]
    wires = kit.rods(f"{name}-edges", edges, 0.012, kit.mid())
    return {"layers": mats, "positions": positions, "edges": wires}
