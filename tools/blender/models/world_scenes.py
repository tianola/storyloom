"""The three story scenes built on the helpers in `world`: vienna (the town and the Allgemeines
Krankenhaus), asylum (1865: the gate at night and a cell) and ward (1846: the First Clinic's ward).

Split out of world.py, which keeps the building blocks (sky, houses, hospital, props, anatomy).
`SCENES` is what scenes.py registers.
"""
import math
import random

import bpy

import assets
import characters
import kit
import look
import world_plan as plan
from kit import FPS, placed
from world import (
    AWNINGS,
    PERSON_H,
    Town,
    _mats,
    _roof_prisms,
    _times,
    anatomy,
    birds,
    chatter_keys,
    clinic_doors,
    clutter,
    cobbles,
    dress_shutters,
    frames,
    groups,
    handcart,
    hospital,
    house,
    laundry,
    light_up,
    multi_object,
    pump,
    push,
    room_behind,
    room_material,
    silhouette,
    sky_lights,
    sky_world,
    smoke,
    stall,
    street_lamps,
    subtract,
    switch,
    switch_off,
    town_layout,
    trees,
    window_light,
)

def vienna(p, seconds):
    """A town of plastered houses on cobbled streets, and the general hospital across the end of
    the main street. `time`: dusk | night | dawn | "dusk>night". Windows come on house by house
    (`lit` share), the lamplighter lights the street lamps, people walk and greet."""
    from scenes import Set
    s = Set(seconds)
    s.lighting = "world"
    s.lens = 40.0
    n = s.frames
    time = p.get("time", "dusk>night")
    seed = int(p.get("seed", 7))
    use_assets = bool(p.get("assets", True))
    rnd = random.Random(seed)
    ground = kit.mat("ground-earth", (0.06, 0.055, 0.05), roughness=0.95)
    kit.box("ground", (10, 0, -0.05), (400, 300, 0.1), ground, bevel=0)
    street = cobbles()
    kit.boxes("streets", [placed((-15, 0, 0.005), (110, 8, 0.01)), placed((-15, 19, 0.005), (110, 10, 0.01)),
                          placed((-15, -19, 0.005), (110, 10, 0.01)), placed((37, 0, 0.005), (8, 80, 0.01))], street)
    kit.boxes("kerbs", [placed((-15, sy * 4.1, 0.08), (110, 0.25, 0.16)) for sy in (-1, 1)],
              kit.mat("kerb", (0.25, 0.24, 0.22), roughness=0.8))
    town, glass, lit_sets = Town(), [], {}
    houses = town_layout(seed)
    for i, (x, y, w, d, storeys, facing) in enumerate(houses):
        house(town, i, x, y, w, d, storeys, facing, rnd, glass, lit_sets, shop=abs(y) < 12 and rnd.random() < 0.5)
    # which storeys light, and when: dusk brings them on, a few go dark again later
    schedule = plan.window_schedule(sorted(lit_sets), seconds, share=float(p.get("lit", 0.6)), seed=seed,
                                    start=float(p.get("lights_from", 0.05)), end=float(p.get("lights_until", 0.6)))
    dress_shutters(town, set(schedule), random.Random(seed + 31))
    town.build()
    # the street is lived in: a market, carts, barrels by the doors, a pump, trees by the hospital,
    # washing across the back streets, birds over the roofs
    mats = _mats()
    sellers = [stall(f"stall-{k}", (x, -3.0, 0), mats, rnd, AWNINGS[k % len(AWNINGS)], use_assets=use_assets)
               for k, x in enumerate((-31.0, -28.2, -19.0))]
    if use_assets:           # a cluster of barrels at the market's west end (clear of the clutter spots)
        assets.prop("wooden_barrels_01", (-35.5, -3.4, 0.0), 0.3, height=0.92, name="market-barrels")
    clutter("street-clutter", [(-50 + 6.5 * k + rnd.random() * 2, rnd.choice((-3.6, 3.6))) for k in range(13)
                               if not -33 < -50 + 6.5 * k < -16], mats, rnd)
    pump("street-pump", (-6.0, 3.2, 0), mats)
    parked = handcart("parked-cart", (-41.0, 3.1, 0), mats)
    parked.rotation_euler = (0, 0, 0.25)
    trees("akh-trees", [(38.2, sy * y) for sy in (-1, 1) for y in (9.0, 15.0, 21.0, 27.0)], rnd)
    laundry("laundry", [((x, 14.1), (x + 1.0, 23.9), 6.8 + rnd.random()) for x in (-52, -37, -21, -6, 9)]
            + [((x, -14.1), (x - 0.8, -23.9), 6.6 + rnd.random()) for x in (-45, -28, -12, 3)], rnd)
    if p.get("birds", True):
        birds("birds", n, rnd)
    akh_glass, akh_lit = [], []
    # the lit room looks down the main street (y = -3, just beside the gate), so the descent from
    # the sky to its window flies along the street between the rooftops, never through a house
    room_y, room_z = -3, 2.0 + 4.2
    akh_h = hospital(s, akh_glass, akh_lit, room=(room_y, room_z), use_assets=use_assets)
    # dark glass: one object for every window that never lights (and the hospital's); a storey that
    # lights has its own dark glass, shown only while the storey is dark, so the room behind shows
    dark = kit.mat("glass", (0.015, 0.018, 0.024), roughness=0.25)
    never = [m for key, ms in town.glass_by.items() if key not in schedule for m in ms]
    kit.boxes("glass", never + akh_glass, dark)
    warm = window_light("window-warm")
    # a lit storey = a dim warm pane over a room (back wall, lamp, furniture, curtains), one object
    for key, (on, off) in schedule.items():
        room = town.rooms.get(key, {})
        slots = [(room_material("pane"), lit_sets[key])] + [(room_material(k), ms) for k, ms in sorted(room.items())]
        switch(multi_object(f"lit-{key[0]}-{key[1]}", slots), frames(on), frames(off) if off else None, n)
        switch_off(kit.boxes(f"dark-{key[0]}-{key[1]}", town.glass_by[key], dark), frames(on),
                   frames(off) if off else None, n)
    # one in six lit rooms has someone crossing it, once or twice
    for key, legs in plan.window_lives(sorted(schedule), seconds, seed, schedule=schedule).items():
        wins = town.windows[key]
        silhouette(f"life-{key[0]}-{key[1]}", wins[random.Random(seed + key[0] * 31 + key[1]).randrange(len(wins))],
                   legs, schedule[key][0], schedule[key][1], n)
    # the hospital: some wards lit all evening; the open window of the assistant's room is pinned
    akh_on = [m for (st, yy, fc), m in akh_lit if (st, yy, fc) != (1, room_y, -1) and rnd.random() < 0.45]
    kit.boxes("akh-lit", akh_on, warm)
    seat = room_behind("room", (40.0, room_y, room_z), -1, use_assets=use_assets)
    s.pin("window", (39.9, room_y, room_z + 0.2))
    s.pin("hospital", (40.0, 0.0, akh_h * 0.6))
    lamps = street_lamps([x for x in range(-60, 36, 12)], [-4.6, 4.6])
    order = plan.lamplighter_order([x for _, _, x in lamps], seconds,
                                   start=float(p.get("lamps_from", 0.08)), end=float(p.get("lamps_until", 0.55)))
    for (m, data, x), t in zip(sorted(lamps, key=lambda l: l[2]), order):
        light_up(m, data, frames(t))
    if p.get("smoke", True):
        smoke(town.chimneys[::3], n, rnd)
    s.sky = sky_world(time, seconds)
    sky_lights(time, seconds, (0, 0, 0), 60.0)
    # people of the street: walkers (some pushing carts), sellers at the stalls, neighbours talking
    tint = float(p.get("tint", 0.55))
    people = plan.street_people(seconds, seed=seed, count=int(p.get("walkers", 8)), lanes=(-2.2, -0.9, 0.9, 2.2))
    carts = 0
    for k, w in enumerate(people):
        first = w["legs"][0][0][0]
        ob = characters.actor(f"walker-{k}", w["who"], first, PERSON_H, tint=tint)
        pushing = k >= 2 and k % 5 == 3 and w["who"] in ("townsman", "baker") and carts < 3
        cart = handcart(f"cart-{k}", first, mats, load=True) if pushing else None
        carts += bool(cart)
        for path, t0, t1 in w["legs"]:
            if t1 - t0 > 0.3:
                characters.walk(ob, path, frames(t0), frames(t1))
                if cart:
                    push(cart, path, frames(t0), frames(t1))
        characters.blinks(ob, n, seed + k)
        if w.get("greet"):
            characters.key_cell(ob, frames(w["greet"]), pose="tip-hat", expression="smile")
            characters.key_cell(ob, frames(w["greet"] + 1.3), pose="stand", expression="neutral")
    for k, at in enumerate(sellers):
        seller = characters.actor(f"seller-{k}", ("baker", "townswoman", "townsman")[k], at, PERSON_H, tint=tint)
        characters.blinks(seller, n, seed + 200 + k)
        buyer = characters.actor(f"buyer-{k}", ("townswoman", "midwife", "townswoman")[k],
                                 (at[0] + 0.5, at[1] + 2.0, 0), PERSON_H, tint=tint)
        characters.blinks(buyer, n, seed + 210 + k)
        chatter_keys([seller, buyer], plan.chatter(seconds, seed=seed + 220 + k, people=2), n, random.Random(seed + k))
    groups("street-talk", plan.street_groups(seconds, seed=seed, count=int(p.get("groups", 3)), sides=(3.3,)),
           n, seed + 230, tint)
    # the lamplighter walks the main street ahead of the lamps
    if order:
        path = [(x - 1.2, -3.6, 0) for x in sorted(x for _, _, x in lamps)[::2]]
        lam = characters.actor("lamplighter", "lamplighter", path[0], PERSON_H, tint=float(p.get("tint", 0.55)))
        characters.walk(lam, path, frames(order[0]) - 10, frames(order[-1]))
    # Semmelweis at his desk behind the window, writing, looking up now and then
    writer = characters.actor("writer", "semmelweis", tuple(seat), PERSON_H, pose="wash", tint=1.1)
    characters.blinks(writer, n, seed + 99)
    for t in range(0, int(seconds), 4):
        characters.key_cell(writer, frames(t + 2.5), expression="worried")
        characters.key_cell(writer, frames(t + 3.6), expression="sad")
    s.pins["writer"] = writer
    clinic_doors(s, n, seconds, seed, time)
    s.slip = bool(p.get("slip", False))
    anatomy(s, n, seed, use_assets=use_assets, people=bool(p.get("anatomy_people", True)))
    # views (azimuth: the camera's side of the target; height is absolute)
    s.view("aerial", (39.4, room_y, room_z - 0.6), 130.0, 180, 62.0)
    s.view("roofs", (-10, -3, 9.0), 14.0, 230, 14.5)
    s.view("street", (-8, 0, 1.6), 16.0, 180, 2.3)
    s.view("hospital", (40, 0, 6.0), 34.0, 185, 12.0)
    s.view("window", (39.4, room_y, room_z - 0.6), 3.2, 180, room_z + 0.1)
    s.view("court", (54, 0, 2.0), 15.0, 0, 3.2)
    s.view("doors", (53.0, 0, 2.0), 21.0, 10, 4.2)
    # the camera stands further back (radius 7.5) so the courtyard floor in front of the doors is in frame
    s.view("first-door", (52.6, -6.0, 1.5), 7.5, 25, 1.8)
    # matched to first-door: the same lens, height and distance, mirrored about the court's axis
    s.view("second-door", (52.6, 6.0, 1.5), 7.5, -25, 1.8)
    s.view("anatomy", (200, 0, 1.3), 6.5, -110, 3.0)
    # from up the street (azimuth near the street view's 180), so a move between the two never
    # swings the camera through the house fronts
    s.view("market", (-24.0, -3.0, 1.3), 7.0, 152, 2.1)
    s.view("street-low", (-22.0, 0.0, 1.3), 13.0, 192, 0.9)
    s.view("room", (42.6, room_y, room_z - 0.6), 2.1, 180, room_z - 0.1)
    s.view("desk", (41.0, room_y + 0.1, room_z - 0.85), 1.7, 172, room_z - 0.35)
    s.view("court-wide", (62.0, 0.0, 1.6), 11.0, 20, 4.5)
    s.view("pump", (66.0, 0.0, 1.0), 5.5, 200, 1.7)
    s.view("court-low", (57.0, -7.5, 1.2), 7.0, -35, 1.3)
    # the court from its middle, looking at the First Clinic's door: the benches and pump behind the camera
    s.view("court-near", (54.0, -4.0, 1.3), 7.0, 10, 1.6)
    s.view("anatomy-close", (200.0, 0.8, 1.2), 3.4, -100, 1.9)
    s.view("jars", (195.8, 3.6, 1.8), 2.6, -90, 1.9)
    # v6: the gate at dawn from the street, a birth on the cobbles just outside it, the scalpel
    s.view("gate-approach", (35.0, -1.5, 1.3), 9.0, 182, 1.25)
    s.view("street-birth", (33.4, -2.8, 0.5), 3.4, 205, 0.95)
    s.view("scalpel", (200.5, 0.3, 0.9), 0.9, -105, 1.33)
    s.view("cut-hand", (200.6, 0.24, 0.9), 0.55, -80, 1.18)
    s.floor_grid = 0

    def act_greet(t0, t1):
        pass

    s.action("greet", act_greet, at=0.5, span=1.0)
    if use_assets:
        assets.scene_hdri("street", time, n)
        assets.upgrade_materials()
    return s


def asylum(p, seconds):
    """1865, night: a high wall, an arched gate under a lantern, guards bringing a man in; inside, a
    cell with a barred window and a door that shuts. What happens there is heard and seen as
    shadows on the wall, never shown."""
    from scenes import Set
    s = Set(seconds)
    s.lighting = "world"
    s.lens = 45.0
    n = s.frames
    use_assets = bool(p.get("assets", True))
    wall = kit.mat("asy-wall", (0.36, 0.34, 0.30), roughness=0.9)
    dark = kit.mat("asy-dark", (0.02, 0.018, 0.016))
    iron = kit.mat("asy-iron", (0.05, 0.05, 0.055), roughness=0.5)
    wood = kit.mat("asy-wood", (0.12, 0.07, 0.04), roughness=0.7)
    kit.box("ground", (0, 0, -0.05), (120, 120, 0.1), cobbles("asy-cobbles", 3.0), bevel=0)
    # the outer wall with its gate (at y = 0, facing -y), and the building behind
    kit.boxes("asy-wall", [placed((-9, 0, 2.5), (14, 0.8, 5)), placed((9, 0, 2.5), (14, 0.8, 5)),
                           placed((0, 0, 5.4), (4.4, 0.8, 1.2))], wall)
    kit.boxes("asy-building", [placed((0, 14, 6), (40, 10, 12))], wall)
    kit.boxes("asy-gate", [placed((-1.05, -0.05, 2.4), (2.0, 0.2, 4.8))], wood)        # one leaf open
    leaf = kit.box("asy-gate-leaf", (1.05, -0.05, 2.4), (2.0, 0.2, 4.8), wood, bevel=0)
    glass = []
    for x in range(-16, 17, 4):
        for z in (3.0, 7.0, 10.0):
            glass.append(placed((x, 8.95, z), (1.0, 0.1, 1.6)))
    kit.boxes("asy-windows", glass, dark)
    # dress the wall and the house so they read as masonry, not boxes: a coping along the wall top, piers
    # every few metres and a plinth on the street side, a stone surround with a keystone round the gate,
    # panels and iron straps on its leaves; on the building a cornice, a hipped roof with chimneys, and
    # every window barred, with a sill and a stone head
    stone = kit.mat("asy-stone", (0.46, 0.43, 0.38), roughness=0.85)
    iron_bar = kit.mat("asy-bars", (0.04, 0.04, 0.045), roughness=0.45)
    coping = [placed((side * 9, 0, 5.12), (14.3, 1.0, 0.24)) for side in (-1, 1)] + [placed((0, 0, 6.1), (4.7, 1.0, 0.2))]
    piers = [placed((x, -0.5, 2.45), (0.55, 0.3, 4.9)) for x in (-15.5, -12.0, -8.5, -5.0, 5.0, 8.5, 12.0, 15.5)]
    plinth = [placed((side * 9, -0.46, 0.35), (14, 0.16, 0.7)) for side in (-1, 1)]
    surround = [placed((side * 2.45, -0.5, 2.6), (0.8, 0.3, 5.2)) for side in (-1, 1)]
    surround += [placed((0, -0.5, 5.05), (5.7, 0.32, 0.5)), placed((0, -0.6, 5.0), (0.45, 0.3, 0.7))]
    kit.boxes("asy-masonry", coping + piers + plinth + surround, stone)
    leaf_panels = [placed((dx, -0.17, z), (0.8, 0.03, h)) for dx in (-1.05,) for z, h in ((0.9, 1.2), (2.4, 1.2), (3.9, 1.3))]
    kit.boxes("asy-gate-panels", leaf_panels, kit.mat("asy-gate-panel", (0.15, 0.085, 0.045), roughness=0.6))
    kit.boxes("asy-gate-straps", [placed((-1.05, -0.19, z), (1.9, 0.02, 0.08)) for z in (0.6, 2.4, 4.2)], iron_bar)
    moving = kit.boxes("asy-leaf-straps", [placed((1.05, -0.17, z), (1.9, 0.02, 0.08)) for z in (0.6, 2.4, 4.2)], iron_bar)
    bpy.context.view_layer.update()
    moving.parent = leaf                               # the open leaf swings shut with its straps on
    moving.matrix_parent_inverse = leaf.matrix_world.inverted()
    win_dress, win_bars = [], []
    for x in range(-16, 17, 4):
        for z in (3.0, 7.0, 10.0):
            win_dress += [placed((x, 8.85, z - 0.9), (1.4, 0.3, 0.12)), placed((x, 8.88, z + 0.92), (1.4, 0.24, 0.24)),
                          placed((x - 0.6, 8.9, z), (0.18, 0.2, 1.8)), placed((x + 0.6, 8.9, z), (0.18, 0.2, 1.8))]
            win_bars += [placed((x - 0.3 + 0.2 * k, 8.86, z), (0.035, 0.035, 1.6)) for k in range(4)]
            win_bars += [placed((x, 8.86, z + dz), (1.0, 0.035, 0.035)) for dz in (-0.4, 0.4)]
    win_dress += [placed((0, 8.8, 11.8), (40.6, 0.5, 0.4)), placed((0, 8.85, 4.95), (40.2, 0.3, 0.18))]
    kit.boxes("asy-building-stone", win_dress, stone)
    kit.boxes("asy-building-bars", win_bars, iron_bar)
    _roof_prisms("asy-roof", [(0, 14, 40.8, 10.8, 12.0, 3.4, True)], kit.mat("asy-roof", (0.16, 0.15, 0.17), roughness=0.8))
    kit.boxes("asy-chimneys", [placed((x, 14.5, 14.6), (0.7, 0.7, 2.4)) for x in (-12, -3, 7, 15)]
              + [placed((x, 14.5, 15.85), (0.9, 0.9, 0.15)) for x in (-12, -3, 7, 15)], stone)
    lantern_m = look.neon("asy-lantern", (1.0, 0.62, 0.28), 5.0)
    # the lantern over the gate: the glTF lantern with a small emissive flame inside it
    # (the box is the lantern itself when the model is missing)
    if use_assets and assets.prop("Lantern_01", (0, -0.7, 4.12), 0.0, height=0.58, name="asy-lantern-model"):
        kit.box("asy-lantern", (0, -0.7, 4.32), (0.12, 0.12, 0.14), lantern_m, bevel=0)
    else:
        kit.box("asy-lantern", (0, -0.7, 4.4), (0.4, 0.4, 0.55), lantern_m, bevel=0)
    data = bpy.data.lights.new("asy-lantern", "POINT")
    data.energy = 400.0
    data.color = (1.0, 0.6, 0.28)
    data.shadow_soft_size = 0.05
    lo = bpy.data.objects.new("asy-lantern-light", data)
    kit._link(lo)
    lo.location = (0, -1.3, 4.0)
    # flicker
    rnd = random.Random(3)
    for fr in range(1, n + 1, 4):
        data.energy = 400.0 * (0.85 + 0.3 * rnd.random())
        data.keyframe_insert("energy", frame=fr)
    # the cell (off to the side of the yard, its own little set)
    cx = 30.0
    # the back wall has a real opening, so the moon is seen through the bars and its light falls in
    back = subtract((cx - 4, 2.85, 0), (cx + 4, 3.15, 5), (cx - 0.75, 2.8, 2.9), (cx + 0.75, 3.2, 4.3))
    kit.boxes("cell", [placed(tuple((a + b) / 2 for a, b in zip(lo, hi)), tuple(b - a for a, b in zip(lo, hi)))
                       for lo, hi in back]
              + [placed((cx - 4, 0, 2.5), (0.3, 6, 5)), placed((cx + 4, 0, 2.5), (0.3, 6, 5)),
                 placed((cx, 0, -0.02), (8, 6, 0.04)), placed((cx, 0, 5.05), (8, 6.3, 0.1))], wall)
    bars = [placed((cx - 0.6 + 0.3 * k, 3.0, 3.6), (0.06, 0.2, 1.4)) for k in range(5)]
    bars += [placed((cx, 3.0, 3.6 + dz), (1.5, 0.2, 0.06)) for dz in (-0.35, 0.35)]
    kit.boxes("cell-bars", bars, iron)
    moon = look.neon("cell-moon", (0.55, 0.66, 1.0), 6.0)
    kit.box("cell-sky", (cx, 3.9, 3.6), (2.2, 0.05, 2.0), moon, bevel=0)
    # the moon's shaft through the window onto the floor, and what is in the cell
    beam = bpy.data.materials.new("cell-beam")
    beam.use_nodes = True
    bb = beam.node_tree.nodes["Principled BSDF"]
    bb.inputs["Base Color"].default_value = (0.5, 0.6, 1.0, 1)
    bb.inputs["Emission Color"].default_value = (0.5, 0.6, 1.0, 1)
    bb.inputs["Emission Strength"].default_value = 0.6
    bb.inputs["Alpha"].default_value = 0.07
    beam.surface_render_method = "BLENDED"       # smooth haze; dithered alpha this thin reads as grain
    shaft = kit.rods("cell-shaft", [((cx, 3.0, 3.6), (cx - 0.3, -0.4, 0.05))], 0.6, beam)
    shaft.visible_shadow = False
    straw = kit.mat("cell-straw", (0.42, 0.34, 0.16), roughness=1.0)
    kit.boxes("cell-straw", [placed((cx - 1.3, 1.3, 0.1), (1.1, 2.1, 0.2), 0.08)], straw)
    if not (use_assets and assets.prop("wooden_bucket_01", (cx + 2.9, 2.3, 0.0), 0.0, height=0.45, name="cell-bucket-model")):
        kit.cylinders("cell-bucket", [((cx + 2.9, 2.3, 0.25), 0.25, 0.5)], wood)
    kit.boxes("cell-stool", [placed((cx + 2.0, 0.8, 0.45), (0.5, 0.5, 0.06))]
              + [placed((cx + 2.0 + dx, 0.8 + dy, 0.22), (0.05, 0.05, 0.44)) for dx in (-0.2, 0.2) for dy in (-0.2, 0.2)],
              wood)
    kit.cylinders("cell-bowl", [((cx + 2.0, 0.8, 0.52), 0.12, 0.07)], kit.mat("cell-tin", (0.3, 0.3, 0.32), roughness=0.4))
    kit.rods("cell-chain", [((cx - 3.83, 1.6 + 0.12 * k, 1.4 - 0.12 * (k % 2)), (cx - 3.83, 1.72 + 0.12 * k, 1.4 - 0.12 * ((k + 1) % 2)))
                            for k in range(8)], 0.025, iron)
    door = kit.box("cell-door", (cx + 2.2, -3.0, 1.2), (1.4, 0.15, 2.4), wood, bevel=0)
    mdata = bpy.data.lights.new("cell-moonlight", "SPOT")
    mdata.energy = 420.0            # the moon through the bars, not a flash: the bars must still read
    mdata.color = (0.55, 0.66, 1.0)
    mdata.spot_size = math.radians(35)
    mdata.shadow_soft_size = 0.05
    ml = bpy.data.objects.new("cell-moonlight", mdata)
    kit._link(ml)
    ml.location = (cx, 5.5, 6.5)          # through the window opening (z 2.9-4.3 at y 3) onto the floor
    kit.common.aim(ml, (cx - 0.3, -0.4, 0.0))
    bpy.data.objects["cell-sky"].visible_shadow = False
    s.sky = sky_world("night", seconds)
    sky_lights("night", seconds, (0, 0, 0), 30.0)
    # the guards bring him in: two guards either side, walking from the street into the gate
    t_in, t_out = float(p.get("drag_from", 0.12)) * seconds, float(p.get("drag_until", 0.55)) * seconds
    who = [("guard", -0.9), ("semmelweis-out", 0.0), ("guard", 0.9)]
    for k, (key, dx) in enumerate(who):
        ob = characters.actor(f"asy-{k}", key, (dx, -9.0, 0), PERSON_H, tint=0.9, shadow=False)
        ob.visible_shadow = True          # their shadows fall on the wall: that is the picture
        characters.walk(ob, [(dx, -9.0, 0), (dx * 0.6, -1.0, 0), (dx * 0.6, 3.0, 0)],
                        frames(t_in), frames(t_out), steps_per_second=1.6)
        if key != "guard":
            characters.key_cell(ob, frames(t_in) + 1, expression="angry")
    s.pin("gate", (0, 0, 2.4))
    s.pin("lantern", (0, -0.7, 4.4))
    s.pin("window", (cx, 2.9, 3.6))
    s.pin("door", (cx + 2.2, -3.0, 1.2))
    # the man in the cell, on the floor under the window
    prisoner = characters.actor("prisoner", "semmelweis", (cx - 1.0, 1.0, 0), PERSON_H, pose="hands-head",
                                expression="sad", tint=0.7)
    characters.blinks(prisoner, n, 11)
    s.view("street", (0, -2, 2.4), 18.0, 250, 2.0)
    s.view("gate", (0, 0, 3.2), 12.0, 265, 1.8)
    # eye level in front of the gate: a medium shot of someone standing there, the lit gate behind
    s.view("gate-near", (-0.1, -6.8, 1.4), 3.4, 265, 1.6)
    s.view("cell", (cx, 1.0, 1.6), 7.0, 265, 2.2)
    s.view("bars", (cx, 3.0, 3.5), 2.6, 255, 2.4)
    s.view("cell-close", (cx - 1.0, 1.0, 1.0), 3.6, 235, 1.5)

    def shut(t0, t1):
        f0, f1 = frames(t0), frames(t1)
        door.keyframe_insert("rotation_euler", frame=f0)
        door.rotation_euler = (0, 0, -math.radians(80))
        door.keyframe_insert("rotation_euler", frame=f0 - 1 if f0 > 1 else 1)
        door.rotation_euler = (0, 0, 0)
        door.keyframe_insert("rotation_euler", frame=f1)
        leaf.keyframe_insert("rotation_euler", frame=f0)
        leaf.rotation_euler = (0, 0, math.radians(70))
        leaf.keyframe_insert("rotation_euler", frame=1)
        leaf.rotation_euler = (0, 0, 0)
        leaf.keyframe_insert("rotation_euler", frame=f1)

    s.action("door-shut", shut, at=0.6, span=0.6)
    s.floor_grid = 0
    if p.get("night_key"):
        # a night that reads on a phone: a cold moon from high behind the camera's left as the fill, the
        # lantern warmer and stronger as the key on the gate and on whoever stands in front of it, and a
        # little more exposure; the cell keeps its own moonlight through the bars
        moon_d = bpy.data.lights.new("asy-moon", "SUN")
        moon_d.energy = 0.9
        moon_d.color = (0.62, 0.72, 1.0)
        moon_d.angle = math.radians(1.5)
        mo = kit._link(bpy.data.objects.new("asy-moon", moon_d))
        mo.rotation_euler = (math.radians(55), 0.0, math.radians(-35))
        for fc in (data.animation_data.action.fcurves if data.animation_data and data.animation_data.action else []):
            for kp in fc.keyframe_points:
                kp.co[1] *= 1.6
                kp.handle_left[1] *= 1.6
                kp.handle_right[1] *= 1.6
        kd = bpy.data.lights.new("asy-gate-key", "AREA")
        kd.energy = 150.0
        kd.color = (1.0, 0.7, 0.42)
        kd.size = 1.5
        ko = kit._link(bpy.data.objects.new("asy-gate-key", kd))
        ko.location = (-2.5, -4.5, 3.2)
        kit.common.aim(ko, (0.5, -1.5, 1.4))
        bpy.context.scene.view_settings.exposure = 0.55
    if use_assets:
        assets.scene_hdri("asylum", "night", n)          # none: the night stays dark
        assets.upgrade_materials()
    return s


# ---------------------------------------------------------------------------
# the ward
# ---------------------------------------------------------------------------

WARD_L, WARD_HW, WARD_H = 24.0, 4.0, 5.0         # length (x), half width (y), height
WARD_BEDS_X = [5.5 + 2.8 * i for i in range(7)]  # two rows of seven, heads to the long walls
WARD_WINDOWS_X = [6.9 + 2.8 * j for j in range(6)]
WARD_EMPTY = {(1, 3), (-1, 1), (1, 6)}           # (row, index) of the beds nobody lies in
WARD_BELL_BED = (1, 2)                           # the bed the priest comes to
WARD_TINT = {"day": 1.0, "dawn": 0.9, "dusk": 0.75, "night": 0.6}
# per time of day: window light (energy each, colour), ceiling fill energy, oil lamp energy
WARD_LIGHT = {"day": (450.0, (0.82, 0.90, 1.0), 220.0, 14.0), "dawn": (220.0, (1.0, 0.82, 0.70), 140.0, 40.0),
              "dusk": (100.0, (1.0, 0.60, 0.35), 60.0, 70.0), "night": (14.0, (0.50, 0.62, 1.0), 18.0, 90.0)}


def _speak(ob, f0, f1, rnd, pose="talk"):
    """The mouth moves from f0 to f1 (a few lip shapes), then back to rest and standing."""
    characters.key_cell(ob, f0, pose=pose, mouth="rest")
    fr = f0 + 2
    while fr < f1 - 3:
        characters.key_cell(ob, fr, mouth=rnd.choice(("half", "open", "closed", "half", "wide")))
        fr += rnd.randint(3, 6)
    characters.key_cell(ob, max(f0 + 1, f1 - 2), mouth="rest", pose="stand")


def ward(p, seconds):
    """1846, the First Obstetric Clinic: a long whitewashed ward (24 x 8 x 5 m, x along the ward, the
    door end at x = 0) with a beamed ceiling, tall windows on the +y wall, two rows of seven iron
    beds (a `patient` sprite on most), night tables, a crucifix on the far wall, a wash stand with a
    basin (water and a towel, nothing more: no chlorine yet), a linen cupboard, and by the door a
    table with the register and an oil lamp. A doctor and students examine at one bed, a midwife goes
    from bed to bed, a woman in labour is held up by a midwife. Action `bell`: the priest, with the
    viaticum, and the altar boy ringing a bell come in at the far door and walk the aisle to a bed.
    `time`: dawn | day | dusk | night (or `a>b`). `flicker`: the oil lamps waver (default) or burn steady;
    a held shot that must stay one shot (the wing) asks for steady, because a 20% step every 0.17 s
    reads as a cut to the scene detector and as a flash to the eye."""
    from scenes import Set
    s = Set(seconds)
    s.lighting = "world"
    s.lens = 30.0
    n = s.frames
    time = p.get("time", "day")
    t0_, t1_ = _times(time)
    # at 1080p the default shadow pool overflows in these rooms (2075/2048 pages): shadows drop out for
    # about a third of the frames. A 1024 pool renders the same frames with no overflow (measured).
    bpy.context.scene.eevee.shadow_pool_size = "1024"
    seed = int(p.get("seed", 5))
    use_assets = bool(p.get("assets", True))
    rnd = random.Random(seed)
    tint = WARD_TINT[t0_]
    L, HW, H = WARD_L, WARD_HW, WARD_H
    T = 0.4
    M = {
        "wall": kit.mat("ward-wall", (0.80, 0.78, 0.71), roughness=0.95),
        "dado": kit.mat("ward-dado", (0.40, 0.45, 0.40), roughness=0.9),
        "floor": kit.mat("ward-floor", (0.27, 0.18, 0.11), roughness=0.85),
        "seams": kit.mat("ward-seams", (0.07, 0.045, 0.03), roughness=0.9),
        "worn": kit.mat("ward-worn", (0.40, 0.29, 0.19), roughness=0.8),
        "stain": kit.mat("ward-stain", (0.14, 0.09, 0.06), roughness=0.7),
        "beam": kit.mat("ward-beam", (0.15, 0.09, 0.05), roughness=0.75),
        "wood": kit.mat("ward-wood", (0.20, 0.11, 0.055), roughness=0.7),
        "dark": kit.mat("ward-dark", (0.09, 0.05, 0.03), roughness=0.7),
        "iron": kit.mat("ward-iron", (0.05, 0.05, 0.055), roughness=0.5),
        "straw": kit.mat("ward-straw", (0.50, 0.40, 0.18), roughness=1.0),
        "linen": kit.mat("ward-linen", (0.74, 0.72, 0.66), roughness=0.95),
        "blanket": kit.mat("ward-blanket", (0.58, 0.57, 0.54), roughness=0.95),
        "paper": kit.mat("ward-paper", (0.80, 0.76, 0.66), roughness=0.9),
        "pale": kit.mat("ward-pale", (0.78, 0.72, 0.62), roughness=0.8),
        "corridor": kit.mat("ward-corridor", (0.30, 0.22, 0.14), roughness=0.9, emission=0.25,
                            emission_color=(0.5, 0.32, 0.16)),
    }
    tin = kit.mat("ward-tin", (0.50, 0.51, 0.53), metallic=0.5, roughness=0.4)
    brass = kit.mat("ward-brass", (0.55, 0.40, 0.12), metallic=0.5, roughness=0.4)
    P = {k: [] for k in M}

    def put(key, loc, size, rot=0.0):
        P[key].append(placed(loc, size, rot))

    kit.box("ward-ground", (12, 0, -0.1), (120, 80, 0.2), kit.mat("ward-outside", (0.10, 0.12, 0.08), roughness=1.0),
            bevel=0)
    # --- the shell: floor, ceiling, four walls with their openings ------------------------------------
    put("floor", (L / 2, 0, -0.05), (L + 0.8, 2 * HW + 0.8, 0.1))
    put("wall", (L / 2, 0, H + 0.1), (L + 0.8, 2 * HW + 0.8, 0.2))
    put("wall", (-T / 2, 0, H / 2), (T, 2 * HW + 0.8, H))
    end = subtract((L, -HW - T, 0), (L + T, HW + T, H), (L - 1, -0.7, -1), (L + 1, 0.7, 2.4))
    south = subtract((-T, -HW - T, 0), (L + T, -HW, H), (1.2, -HW - 1, -1), (2.8, -HW + 1, 2.3))
    north = [((-T, HW, 0), (L + T, HW + T, H))]
    for wx in WARD_WINDOWS_X:
        cut = ((wx - 0.55, HW - 1, 1.3), (wx + 0.55, HW + 1, 4.2))
        north = [q for lo, hi in north for q in subtract(lo, hi, *cut)]
    for lo, hi in end + south + north:
        put("wall", tuple((a + b) / 2 for a, b in zip(lo, hi)), tuple(b - a for a, b in zip(lo, hi)))
    # window frames: a mullion and a transom in each opening, and a stone sill
    for wx in WARD_WINDOWS_X:
        put("wood", (wx, HW + 0.12, 2.75), (0.05, 0.06, 2.9))
        put("wood", (wx, HW + 0.12, 2.9), (1.1, 0.06, 0.05))
        for dx in (-0.55, 0.55):
            put("wood", (wx + dx, HW + 0.12, 2.75), (0.07, 0.1, 2.9))
        put("pale", (wx, HW - 0.02, 1.27), (1.3, 0.3, 0.06))
    # a dado along the long walls, a worn plank floor, beams across the ceiling
    for sy in (-1, 1):
        put("dado", (L / 2, sy * (HW - 0.015), 0.45), (L, 0.03, 0.9))
    for k in range(34):
        put("seams", (L / 2, -HW + 0.12 + 0.24 * k, 0.002), (L, 0.012, 0.004))
    put("worn", (L / 2, 0.0, 0.004), (L - 3.0, 1.7, 0.004))                # the path worn down the aisle
    put("worn", (2.4, -1.4, 0.005), (3.4, 3.0, 0.004))                      # and in front of the door
    for k in range(6):
        put("stain", (rnd.uniform(2, 22), rnd.uniform(-1.6, 1.6), 0.006),
            (rnd.uniform(0.3, 0.7), rnd.uniform(0.3, 0.6), 0.004), rnd.random() * 3)
    for x in range(3, 24, 3):
        put("beam", (x, 0, H - 0.2), (0.32, 2 * HW, 0.36))
    put("beam", (L / 2, 0, H - 0.1), (L, 0.28, 0.2))
    # --- beds, night tables, their things -----------------------------------------------------------------
    cups, jugs, beds = [], [], []
    for row in (1, -1):
        for i, x in enumerate(WARD_BEDS_X):
            h = row
            yc = h * 2.85
            for dx in (-0.42, 0.42):
                put("iron", (x + dx, h * 3.9, 0.55), (0.04, 0.04, 1.1))
                put("iron", (x + dx, h * 1.9, 0.4), (0.04, 0.04, 0.8))
                put("iron", (x + dx, yc, 0.5), (0.03, 1.95, 0.05))
            for z in (1.05, 0.75):
                put("iron", (x, h * 3.9, z), (0.88, 0.03, 0.04))
            put("iron", (x, h * 1.9, 0.75), (0.88, 0.03, 0.04))
            put("straw", (x, yc, 0.52), (0.8, 1.9, 0.12))
            occupied = (row, i) not in WARD_EMPTY
            if not occupied:                                          # stripped: a pillow and folded linen
                put("linen", (x, h * 3.55, 0.62), (0.5, 0.3, 0.1))
                put("blanket", (x, h * 2.2, 0.64), (0.7, 0.45, 0.14))
            if not (use_assets and assets.prop("painted_wooden_nightstand", (x + 0.72, h * 3.7, 0.0),
                                               math.pi if h < 0 else 0.0, height=0.7,
                                               name=f"ward-nightstand-{row:+d}-{i}")):
                put("wood", (x + 0.72, h * 3.7, 0.35), (0.4, 0.4, 0.7))
            if (i + (row > 0)) % 4 != 3:
                cups.append(((x + 0.65, h * 3.7, 0.74), 0.035, 0.09))
                if i % 2 == 0:
                    jugs.append(((x + 0.8, h * 3.75, 0.8), 0.06, 0.2))
            beds.append((row, i, x, yc, occupied))
    # --- crucifix, cupboard, wash stand, table with the register ----------------------------------------------
    put("dark", (L - 0.07, 0, 3.7), (0.05, 0.14, 1.1))
    put("dark", (L - 0.07, 0, 4.05), (0.05, 0.7, 0.14))
    put("pale", (L - 0.1, 0, 3.8), (0.04, 0.12, 0.5))
    put("wood", (L - 0.4, -2.8, 1.05), (0.5, 1.3, 2.1))                    # the linen cupboard
    put("dark", (L - 0.66, -2.8, 1.05), (0.02, 0.03, 2.0))
    for k in range(4):
        put("linen", (L - 0.4, -2.8 + 0.1 * (k % 2), 2.2 + 0.09 * k), (0.4, 0.8, 0.08))
    put("wood", (0.45, -3.0, 0.84), (0.55, 0.9, 0.05))                     # the wash stand
    for dy in (-0.4, 0.4):
        put("wood", (0.45, -3.0 + dy, 0.42), (0.5, 0.05, 0.84))
    put("wood", (0.45, -3.0, 0.3), (0.5, 0.8, 0.04))
    put("linen", (0.2, -2.55, 0.62), (0.04, 0.25, 0.45))                   # a towel over the side
    put("wood", (3.7, -HW + 0.4, 0.78), (1.0, 0.55, 0.05))                 # the table by the door
    for dx in (-0.45, 0.45):
        for dy in (-0.22, 0.22):
            put("wood", (3.7 + dx, -HW + 0.4 + dy, 0.38), (0.05, 0.05, 0.76))
    put("dark", (3.55, -HW + 0.4, 0.83), (0.42, 0.3, 0.04))                # the register
    put("paper", (3.55, -HW + 0.4, 0.865), (0.4, 0.28, 0.03))
    put("wood", (3.7, -HW + 1.05, 0.45), (0.42, 0.42, 0.05))               # the chair
    put("wood", (3.7, -HW + 1.26, 0.85), (0.42, 0.05, 0.8))
    for dx in (-0.18, 0.18):
        put("wood", (3.7 + dx, -HW + 1.05, 0.22), (0.04, 0.04, 0.44))
    # the corridor behind each door, so an opening is a passage and not the sky; `through` leaves the
    # far door open onto the real corridor the `wing` scene builds behind it
    through = bool(p.get("through", False))
    flicker = bool(p.get("flicker", True))
    put("corridor", (2.0, -HW - 1.3, 1.2), (2.4, 0.1, 2.4))
    if not through:
        put("corridor", (L + 1.3, 0.0, 1.2), (0.1, 2.4, 2.4))
    put("dark", (2.55, -HW + 0.54, 1.15), (1.2, 0.06, 2.3), math.radians(115))   # the corridor door, ajar
    if not through:
        put("dark", (L - 0.69, -0.58, 1.15), (1.4, 0.06, 2.3), math.radians(170))    # the far door, ajar
    else:
        put("dark", (L - 0.69, -1.25, 1.15), (1.4, 0.06, 2.3), math.radians(100))    # the far door, wide open
    for key, mats in P.items():
        if mats:
            kit.boxes(f"ward-{key}", mats, M[key])
    kit.cylinders("ward-cups", cups, tin)
    kit.cylinders("ward-jugs", jugs, kit.mat("ward-jug", (0.55, 0.52, 0.46), roughness=0.5))
    kit.cylinders("ward-basin", [((0.45, -3.0, 0.92), 0.22, 0.1)], tin)
    kit.cylinders("ward-ewer", [((0.45, -3.25, 0.98), 0.07, 0.24)], kit.mat("ward-ewer", (0.62, 0.60, 0.55), roughness=0.4))
    kit.cylinders("ward-ink", [((3.95, -HW + 0.4, 0.86), 0.03, 0.06)], kit.mat("ward-inkpot", (0.02, 0.02, 0.03), roughness=0.2))
    # --- practical lights: oil lamps (the register's always, more as the day goes) --------------------------
    lamp_t = "night" if "night" in (t0_, t1_) else t1_
    lamp_at = [(3.9, -HW + 0.4, 0.89)]
    lamp_at += {"night": [(WARD_BEDS_X[1] + 0.8, 3.7, 0.9), (WARD_BEDS_X[3] + 0.8, -3.7, 0.9),
                          (WARD_BEDS_X[5] + 0.8, 3.7, 0.9), (WARD_BEDS_X[6] + 0.8, -3.7, 0.9)],
                "dusk": [(WARD_BEDS_X[2] + 0.8, 3.7, 0.9), (WARD_BEDS_X[5] + 0.8, -3.7, 0.9)],
                "dawn": [(WARD_BEDS_X[4] + 0.8, 3.7, 0.9)]}.get(lamp_t, [])
    flame = look.neon("ward-flame", (1.0, 0.66, 0.28), 16.0, base=(0.5, 0.35, 0.15))
    for k, (x, y, z) in enumerate(lamp_at):
        kit.cylinders(f"ward-lampbase{k}", [((x, y, z - 0.05), 0.05, 0.1)], brass)
        kit.ico(f"ward-lamp{k}", (x, y, z + 0.04), 0.035, flame, subdivisions=1)
        data = bpy.data.lights.new(f"ward-lamp{k}", "POINT")
        data.color = (1.0, 0.62, 0.30)
        data.shadow_soft_size = 0.12
        data.use_shadow = k == 0
        lo = bpy.data.objects.new(data.name, data)
        kit._link(lo)
        lo.location = (x, y * 0.97, z + 0.12)
        base_e = WARD_LIGHT[t0_][3] if k == 0 else WARD_LIGHT[lamp_t][3]
        for fr in range(1, n + 1, 5):                                  # a flame never holds still
            wobble = 0.85 + 0.3 * rnd.random()                         # drawn either way: same scene
            if flicker:
                data.energy = base_e * wobble
                data.keyframe_insert("energy", frame=fr)
        if not flicker:
            data.energy = base_e
    # --- daylight: sun through the windows, an area light in each, soft fill under the beams -----------------
    s.sky = sky_world(time, seconds)
    sky_lights(time, seconds, (L / 2, 0, 0), 12.0, sun_azimuth=110.0)
    win_lights, fills = [], []
    for j, wx in enumerate(WARD_WINDOWS_X):
        wl = kit.common.add_area_light(f"ward-window{j}", (wx, HW + 0.7, 3.0), WARD_LIGHT[t0_][0],
                                       color=WARD_LIGHT[t0_][1], size=1.4)
        kit.common.aim(wl, (wx - 0.5, 0.0, 0.7))
        win_lights.append(wl)
    for k, x in enumerate((3.5, 9.5, 15.5, 21.0)):
        fl = kit.common.add_area_light(f"ward-fill{k}", (x, 0.0, H - 0.5), WARD_LIGHT[t0_][2],
                                       color=(1.0, 0.92, 0.82), size=3.0)
        kit.common.aim(fl, (x, 0.0, 0.0))
        fills.append(fl)
    for fr, tod in ((1, t0_), (n, t1_)):
        for ob in win_lights:
            ob.data.energy = WARD_LIGHT[tod][0]
            ob.data.color = WARD_LIGHT[tod][1]
            ob.data.keyframe_insert("energy", frame=fr)
            ob.data.keyframe_insert("color", frame=fr)
        for ob in fills:
            ob.data.energy = WARD_LIGHT[tod][2]
            ob.data.keyframe_insert("energy", frame=fr)
    # --- the patients ----------------------------------------------------------------------------------
    exprs = ("neutral", "worried", "sad", "neutral", "worried", "smile", "neutral")
    patients = {}
    # how the mothers lie: `lie` "back" (the First Clinic's way) or "side" (the midwives' way, every
    # bed), and `side_bed` [row, index] for one bed already on her side when the rest are not
    import people as _people
    side_pose = "lie-side" if "lie-side" in _people.BED_POSES else "lie-turn"
    lie_all = p.get("lie", "back")
    side_one = tuple(p.get("side_bed") or ())
    for row, i, x, yc, occupied in beds:
        if not occupied:
            continue
        base = rnd.choice(exprs)
        start_pose = side_pose if lie_all == "side" or (row, i) == side_one else "lie"
        ob = characters.actor(f"patient-{row:+d}-{i}", "patient", (x, yc, 0.36), 1.06, size="bed", pose=start_pose,
                              expression=base, tint=tint, shadow=False)
        if row < 0:
            ob.scale[0] = -ob.scale[0]                              # her head to the wall on this side too
        characters.blinks(ob, n, seed + 400 + 7 * i + (row > 0))
        fr = frames(rnd.uniform(2.0, 6.0))
        while fr < n - FPS:                                         # restless now and then
            characters.key_cell(ob, fr, expression=rnd.choice(exprs))
            fr += frames(rnd.uniform(4.0, 9.0))
        patients[(row, i)] = (ob, x, base)
        ob["start_pose"] = start_pose
    # --- people with tasks -------------------------------------------------------------------------------------
    ex_x, ex_y = WARD_BEDS_X[0], -2.85                                # the examined bed
    groups("ward-exam", [{"who": ["doctor", "student", "student", "student"],
                          "at": [(ex_x + 1.05, ex_y + 0.25, 0), (ex_x + 1.4, ex_y - 0.45, 0),
                                 (ex_x - 0.95, ex_y + 0.3, 0), (ex_x - 1.05, ex_y - 0.5, 0)],
                          "turns": plan.chatter(seconds, seed=seed + 11, people=4)}], n, seed + 12, tint)
    # the midwife between the beds: walks, stops, talks to a patient, walks on
    # she starts 7 m into the room: from (3.0, 0.8) she walked straight across the lens of every
    # door-end view (ward-wide and ward-aisle stand at x 1.2-1.5) and filled the frame for 2 s
    mw = characters.actor("ward-midwife", "midwife", (9.0, 1.2, 0), PERSON_H, tint=tint)
    for a, b, u0, u1 in (((9.0, 1.2, 0), (7.0, -1.25, 0), 0.04, 0.22), ((7.0, -1.25, 0), (17.5, -1.25, 0), 0.40, 0.62),
                         ((17.5, -1.25, 0), (19.8, 1.3, 0), 0.80, 0.90)):
        characters.walk(mw, [a, b], frames(u0 * seconds), max(frames(u0 * seconds) + 2, frames(u1 * seconds)))
    mrnd = random.Random(seed + 21)
    for u0, u1 in ((0.22, 0.38), (0.62, 0.78), (0.90, 0.99)):
        _speak(mw, frames(u0 * seconds), frames(u1 * seconds), mrnd)
    characters.blinks(mw, n, seed + 22)
    # a woman in labour, held up by a second midwife (at the aisle's edge, off the priest's line)
    mother = characters.actor("ward-mother", "mother", (13.2, -1.0, 0), PERSON_H, pose="plead",
                              expression="worried", tint=tint)
    helper = characters.actor("ward-helper", "midwife", (13.95, -0.85, 0), PERSON_H, tint=tint)
    characters.blinks(mother, n, seed + 31)
    characters.blinks(helper, n, seed + 32)
    t = 1.0
    while t < seconds - 1:
        characters.key_cell(mother, frames(t), pose=mrnd.choice(("plead", "plead", "stand")),
                            expression=mrnd.choice(("worried", "shocked", "sad", "worried")))
        t += mrnd.uniform(2.0, 4.0)
    t = 0.8
    while t < seconds - 2:
        _speak(helper, frames(t), frames(t + mrnd.uniform(1.2, 2.4)), mrnd)
        t += mrnd.uniform(3.5, 6.0)
    # the priest with the viaticum and the altar boy with his bell (their walk is keyed in `bell`)
    priest = characters.actor("ward-priest", "priest", (23.0, 0.0, 0), PERSON_H, tint=tint)
    boy = characters.actor("ward-acolyte", "acolyte", (21.6, 0.2, 0), PERSON_H, tint=tint)
    characters.blinks(priest, n, seed + 41)
    characters.blinks(boy, n, seed + 42)
    # --- anchors and views --------------------------------------------------------------------------------------
    s.pin("door", (1.8, -3.0, 1.1))
    s.pin("ledger", (3.55, -HW + 0.4, 0.95))
    s.pin("bed", (ex_x, ex_y, 0.8))
    s.pin("basin", (0.45, -3.0, 0.95))
    s.pin("bell", (21.6, 0.2, 1.0), follow=boy)
    # camera = target + radius * (cos az, sin az); every position stays inside the room
    s.view("ward-wide", (13.0, 0.0, 1.5), 11.8, 180, 1.6)
    s.view("ward-aisle", (14.0, -0.5, 1.0), 12.5, 185, 0.95)
    s.view("ward-bed", (ex_x, ex_y, 0.9), 3.7, 133, 1.5)
    s.view("ward-door", (2.9, -3.4, 1.2), 4.8, 80, 1.5)
    s.view("ward-priest", (13.5, 0.5, 1.2), 6.5, 180, 1.4)
    # v6: the Second Clinic's bed matched to ward-bed (same lens, height and distance, mirrored), a
    # close on whoever stands at the door, the hands against the window light, the next door
    s.view("second-bed", (WARD_BEDS_X[1], 2.85, 0.9), 3.7, -133, 1.5)
    s.view("semmelweis-close", (2.9, -3.0, 1.55), 2.2, 75, 1.6)
    s.view("hands-window", (WARD_WINDOWS_X[2], HW - 0.9, 1.45), 1.6, -100, 1.45)
    s.view("semmelweis-hands", (4.2, -2.2, 1.35), 1.9, 70, 1.55)
    s.view("hands-door", (2.0, -HW + 0.6, 1.2), 2.4, 95, 1.35)
    s.view("sickbed", (WARD_BEDS_X[3], 2.85, 0.75), 2.6, -120, 1.45)
    s.pin("window", (WARD_WINDOWS_X[2], HW - 0.2, 2.6))
    s.floor_grid = 0

    def act_bell(t0, t1):
        f0, f1 = frames(t0), max(frames(t0) + 4, frames(t1))
        for ob in (priest, boy):
            for part in (ob, bpy.data.objects.get(ob.get("shadow", ""))):
                if part is not None:
                    switch(part, f0)
        bx, bh = WARD_BEDS_X[WARD_BELL_BED[1]], 1.4
        if p.get("bell_route", "aisle") == "side":
            # the long way round (c18 says only "a less obvious route"): in by the near door and up the
            # wall side of the aisle, no bell rung; nobody turns
            characters.walk(priest, [(1.8, -3.2, 0), (2.4, -0.6, 0), (bx - 0.6, 0.0, 0), (bx, bh, 0)], f0, f1,
                            steps_per_second=1.2)
            characters.walk(boy, [(1.2, -3.4, 0), (1.9, -0.9, 0), (bx - 1.4, -0.2, 0)], f0, f1, steps_per_second=1.2)
            return
        characters.walk(priest, [(23.0, 0.0, 0), (22.0, 0.6, 0), (bx + 0.7, 0.6, 0), (bx, bh, 0)], f0, f1,
                        steps_per_second=1.4)
        characters.walk(boy, [(21.6, 0.2, 0), (20.4, 0.55, 0), (bx - 0.9, 0.6, 0)], f0, f1, steps_per_second=1.4)
        # the boy's own pose keys: ring for 0.4 s, walk for 0.4 s, over and over
        ev = sorted((e for e in characters.EVENTS.get(boy.name, []) if not (f0 <= e[0] <= f1 and "pose" in e[2])),
                    key=lambda e: (e[0], e[1]))
        characters.EVENTS[boy.name] = [(f, k, ch) for k, (f, _, ch) in enumerate(ev)]
        slots = ["ring", "ring", "walk1", "walk2", "ring", "ring", "walk3", "walk4"]
        step, i, fr = max(2, round(0.2 * FPS)), 0, f0
        while fr < f1:
            characters.key_cell(boy, fr, pose=slots[i % len(slots)])
            fr += step
            i += 1
        characters.key_cell(boy, f1, pose="stand")
        # the patients he passes turn their heads and look worried; the one he comes to is the dying
        for (row, idx), (ob, x, base) in patients.items():
            if x < bx - 0.6 or x > 23.0:
                continue
            tp = t0 + (23.0 - x) / (23.0 - bx) * (t1 - t0)
            characters.key_cell(ob, frames(tp - 1.5), pose="lie-turn", expression="worried")
            if (row, idx) == WARD_BELL_BED:
                characters.key_cell(ob, frames(t1 - 0.5), expression="sad")
            else:
                characters.key_cell(ob, frames(tp + 2.5), pose="lie", expression=base)

    if p.get("bell", True):                 # a beat without the priest leaves him out of the ward
        s.action("bell", act_bell, at=0.1, span=14.0)
    else:
        for ob in (priest, boy):
            for part in (ob, bpy.data.objects.get(ob.get("shadow", ""))):
                if part is not None:
                    part.hide_render = True
                    part.hide_viewport = True

    def act_turn(t0, t1):
        """The First Clinic's mothers turned onto their side, bed by bed from the door end (c24)."""
        order = sorted(patients.items(), key=lambda kv: kv[1][1])
        for k, ((row, idx), (ob, x, base)) in enumerate(order):
            characters.key_cell(ob, frames(t0 + (t1 - t0) * k / max(1, len(order))), pose=side_pose)

    if p.get("turn"):                       # registered only when asked: every action runs once
        s.action("turn", act_turn, at=0.5, span=2.0)
    if p.get("door_swing"):
        # v6: the corridor door (the ajar `dark` plane above) as a real leaf on a hinge at its near jamb.
        # The unwashed hands push it open and it swings shut behind them (visual-pass s50).
        hinge = kit._link(bpy.data.objects.new("ward-door-hinge", None))
        hinge.location = (1.95, -HW + 0.05, 0.0)
        wood = kit.mat("ward-door-wood", (0.13, 0.07, 0.035), roughness=0.6)
        leaf = kit.box("ward-door-leaf", (0.6, 0.0, 1.15), (1.2, 0.06, 2.3), wood, bevel=0)
        leaf.parent = hinge

        def swing(t0, t1):
            f0, f1 = frames(t0), frames(t1)
            mid = frames(t0 + 0.5 * (t1 - t0))
            hinge.rotation_euler = (0, 0, 0)
            hinge.keyframe_insert("rotation_euler", frame=1)
            hinge.rotation_euler = (0, 0, math.radians(80))          # pushed open into the room
            hinge.keyframe_insert("rotation_euler", frame=mid)
            hinge.rotation_euler = (0, 0, 0)                          # swings shut behind them
            hinge.keyframe_insert("rotation_euler", frame=f1)

        s.action("door-swing", swing, at=0.45, span=1.6)
    if use_assets:
        assets.scene_hdri("ward", time, n)
        assets.upgrade_materials()
    return s



SCENES = {"vienna": vienna, "asylum": asylum, "ward": ward}
