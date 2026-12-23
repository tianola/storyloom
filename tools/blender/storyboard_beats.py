"""Generic beat builder: renders any episode from its storyboard, with no episode-specific Python.

    blender -b -P tools/blender/storyboard_beats.py -- --episode work/jensen-huang
    blender -b -P tools/blender/storyboard_beats.py -- --episode work/jensen-huang --beat riva-chip --force
    blender -b -P tools/blender/storyboard_beats.py -- --episode work/jensen-huang --still 0.3 --still 0.8 --out qc/stills
    blender -b -P tools/blender/storyboard_beats.py -- --catalog out.json     # what the scene code really offers

    The video system drives the render when a spec is given:
    blender -b -P tools/blender/storyboard_beats.py -- --episode work/canada-ai-cyber --video-system work/canada-ai-cyber/video-system-spec.json
    --video-system is strict: a missing or stale spec refuses the render before any scene
    is built, instead of silently rendering the old look. --allow-stale-spec downgrades
    that to a loud warning; --no-video-system opts out explicitly (the sidecar records
    the render as legacy, and the render-spec gate flags it). With neither flag the
    builder warns and renders the old look, so a direct invocation never fails on a
    spec it was never told about — the rollout queue always passes --video-system.

Inputs, both under the episode folder:
  storyboard[-en].json    {"beats": {name: {scene, params, shots, labels, actions, hud, counter,
                             environment, cast}}}  (environment: layered set kind or null for a
                             declared void; cast role entries: characters.CAST, see workflow/storyboard.py)
  shot_lengths[-en].json  {name: seconds}
  video-system-spec[-en].json  the generated spec (tools/video_system.py --out), when --video-system is used
Optional: word_timing[-en].json {name: [{"word": "...", "start": seconds}]} resolves `word:<text>` times.

Times (`at`, `start`, `until`) are a fraction of the beat when <= 1.0 (and a float), seconds when
larger, or the string `word:<text>`. Validation lives in workflow/storyboard.py; this file trusts it
but still reports (never hides) anything that does not frame.

What the spec changes in a beat (tools/blender/video_system_apply.py): the palette becomes
the look's warm/cool, the set's tone and the light colours; the fonts become the label/HUD/
counter faces; the element sizes become the label and HUD sizes; the effective cut drives
the shot plan for beats that name no shots; the camera move is governed by the system's
degrees-per-second cap as well as the pan limit; the grade is the film finish. The build
writes `<beat>.video-system.json` beside the render with everything it applied, so the
render-spec gate can check the render against the spec instead of trusting that a spec
file exists. A mid still (`<beat>-mid.png`) is rendered beside the mp4 for the same reason:
the rollout QC reads it, and until now nothing ever wrote it, so that stage could not pass.
"""
import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "models"))

import kit  # noqa: E402
import camera_plan  # noqa: E402
import look  # noqa: E402
import scenes  # noqa: E402
import video_system_apply as vsa  # noqa: E402
from kit import FPS  # noqa: E402

from workflow import moves as move_presets  # noqa: E402
from workflow import storyboard as timing  # noqa: E402  (kit put the project root on sys.path)
from workflow import render_profiles  # noqa: E402
from workflow.episode import (mouth_timing_path, render_dir, shot_lengths_path,  # noqa: E402
                              storyboard_path, word_timing_path)

MOUTHS = {}          # mouth_timing.json of the episode: {beat: [{"uid", "speaker", "mode", "visemes"}]}
BEAT = {"name": None}
CLOSE_RADIUS = 4.6


def when(spec, seconds, words, default=None):
    """Resolve a time spec to seconds inside a beat (workflow/storyboard.py), saying so when a
    `word:` mark is missing from the word timing."""
    return timing.when(spec, seconds, words, default, warn=print)


def plan_shots(scene, spec, seconds, words):
    """-> [{"start", "view"|"close", ...}] with a start for every shot, in time order."""
    shots = spec.get("shots")
    if not shots:
        shots = timing.default_shots(list(scene.sequence), list(scene.pins), seconds, spec.get("cut", "travel"))
    return timing.shot_starts(shots, seconds, words, warn=print)


def apply_forced(plan, forced, seconds):
    """Give each (start, anchor) its own close-up shot of ~2.4 s, then return to the view that was
    running; shots that began inside that stretch are dropped."""
    for start, anchor in sorted(forced):
        t0, t1 = max(0.0, start - 0.1), min(seconds, start + 2.3)
        cover = max((s for s in plan if s["start"] <= t1), key=lambda s: s["start"])
        back = {"view": cover.get("view"), "start": t1}
        plan = [s for s in plan if not (t0 < s["start"] <= t1)]
        if t0 <= 0.0:
            plan[0] = {"view": f"at:{anchor}", "start": 0.0}
        else:
            plan.append({"view": f"at:{anchor}", "start": t0})
        if t1 < seconds - 0.8 and not any(t1 < s["start"] < t1 + 0.8 for s in plan):
            plan.append(back)
        plan.sort(key=lambda s: s["start"])
    return plan


def held_box(objects):
    """(centre, (width, height)) of the world bounding box of `objects` and everything parented
    under them that renders; None when there is nothing to hold. An object listed by name that
    never renders (`hold_box`) still counts: it is a frame a scene draws around a region."""
    seen, stack = [], list(objects)
    while stack:
        ob = stack.pop()
        if ob is None or ob in seen:
            continue
        seen.append(ob)
        stack.extend(ob.children)
    pts = [ob.matrix_world @ Vector(c) for ob in seen if ob.type in {"MESH", "FONT", "CURVE"}
           and (not ob.hide_render or ob.get("hold_box")) for c in ob.bound_box]
    if not pts:
        return None
    lo = Vector(map(min, *pts)) if len(pts) > 1 else pts[0]
    hi = Vector(map(max, *pts)) if len(pts) > 1 else pts[0]
    return (lo + hi) / 2, (max(hi.x - lo.x, hi.y - lo.y), hi.z - lo.z)


VERTICAL_BACK_MAX = 1.45


def fit_views_to_canvas(scene):
    """On a vertical canvas, move each view back until the anchors a horizontal frame would show are in.

    The views were composed for 16:9; a chart or a comparison there puts its point near the side.
    The limit keeps a very wide set from turning into a strip in the middle of the frame."""
    if not look.is_vertical():
        return
    wide = 18.0 / scene.lens
    narrow = look.frame_tangents(look.frame_lens(scene.lens))[0] * 0.88
    bpy.context.view_layer.update()
    pins = [p.matrix_world.translation.copy() for p in scene.pins.values()]
    for name, v in scene.views.items():
        target = Vector(v["target"])
        eye = Vector(kit._orbit_point(v["target"], v["radius"], v["azimuth"], v["height"]))
        turn = (target - eye).to_track_quat("-Z", "Y").to_matrix().transposed()
        back = 1.0
        for pin in pins:
            p = turn @ (pin - eye)
            if p.z < 0 and abs(p.x / p.z) <= wide and abs(p.y / p.z) <= wide * 9 / 16:
                back = max(back, abs(p.x / p.z) / narrow)
        back = min(back, VERTICAL_BACK_MAX)
        scene.views[name] = {**v, "radius": v["radius"] * back,
                             "height": target.z + (v["height"] - target.z) * back}


def view_to_shot(scene, shot, index, previous, plan_beat=None, applied=None):
    """Turn a planned shot into the dict `look.shoot` takes.

    A held shot breathes by camera_plan.drift_amount (scaled to its length, locked under 2.5 s, one
    direction for the whole beat, `"move"` in the storyboard picks lock/push/pull/drift); a close-up
    keeps the angle of the shot before; a travel is one eased move with a hold at both ends.
    With a video-system beat, the shot's own "move" still wins, but a shot that names none
    takes the system's camera move, and the travel is governed by the system's
    degrees-per-second cap as well as the pan limit. A travel that lands short is recorded
    in `applied`, so the sidecar says so instead of the camera silently stopping early."""
    move = camera_plan.check_move(shot.get("move") or (plan_beat or {}).get("camera_move"),
                                  f"beat '{BEAT['name']}' shot {index + 1}")
    sign = camera_plan.stable_sign(BEAT["name"] or "")
    duration = shot.get("end", shot["start"] + 4.0) - shot["start"]
    name = shot.get("view", "")
    if name.startswith("at:"):
        pin = scene.pins[name[3:]]
        bpy.context.scene.frame_set(max(1, round((shot["start"] + 1.0) * FPS)))
        bpy.context.view_layer.update()
        target = tuple(pin.matrix_world.translation)
        base = previous or next(iter(scene.views.values()))
        # same angle as the shot before (a small constant offset, never a swing); the distance comes
        # from the size of the subject when the pin holds a box, else the stock close-up distance
        radius, azimuth, height = CLOSE_RADIUS, base["azimuth"] + camera_plan.CLOSE_AZIMUTH_OFFSET * sign, target[2] + 2.2
        held = held_box(getattr(scene, "holds", {}).get(name[3:], []))
        if held:
            # a close-up on a sentence, a title or a building holds all of it: centred on it, at the
            # distance where it fills about 80% of the frame, from the same angle as before
            centre, (w, h) = held
            tan_h, tan_v = look.frame_tangents(look.frame_lens(scene.lens))
            radius = max(2.0, (w / 2) / (tan_h * 0.8), (h / 2) / (tan_v * 0.8))
            target, height = tuple(centre), centre[2] + radius * 2.2 / CLOSE_RADIUS
    else:
        v = scene.views[name]
        target, radius, azimuth, height = v["target"], v["radius"], v["azimuth"], v["height"]
    to = shot.get("to")
    if to and (to in scene.views or to.startswith("at:")):
        # travel: one continuous move from this view to the next; the next shot starts where this lands.
        # The destination may be an anchor close-up (at:<pin>): the anchor stays
        # in frame and the camera transforms onto it instead of cutting to it
        # (Keyframes anchor-and-transform, phase B).
        if to.startswith("at:"):
            pin = scene.pins[to[3:]]
            bpy.context.scene.frame_set(max(1, round((shot["start"] + duration) * FPS)))
            bpy.context.view_layer.update()
            dest_target = tuple(pin.matrix_world.translation)
            w = {"target": dest_target, "radius": CLOSE_RADIUS,
                 "azimuth": azimuth + camera_plan.CLOSE_AZIMUTH_OFFSET * sign,
                 "height": dest_target[2] + 2.2}
            held = held_box(getattr(scene, "holds", {}).get(to[3:], []))
            if held:
                centre, (hw, hh) = held
                tan_h, tan_v = look.frame_tangents(look.frame_lens(scene.lens))
                w["radius"] = max(2.0, (hw / 2) / (tan_h * 0.8),
                                  (hh / 2) / (tan_v * 0.8))
                w["target"] = tuple(centre)
                w["height"] = centre[2] + w["radius"] * 2.2 / CLOSE_RADIUS
        else:
            w = scene.views[to]
        az1 = w["azimuth"]
        while az1 - azimuth > 180.0:
            az1 -= 360.0
        while azimuth - az1 > 180.0:
            az1 += 360.0
        entry = {"start": shot["start"], "target": tuple(target), "target_to": tuple(w["target"]),
                 "radius": (radius, w["radius"]), "azimuth": (azimuth, az1),
                 "height": (height, w["height"]), "glide": shot.get("glide"),
                 "preset": shot.get("preset")}
        # never faster than one frame width per 7 s: a move too long for its time lands short
        entry, f = camera_plan.govern_travel(
            entry, duration, scene.lens,
            max_deg_per_second=(plan_beat or {}).get("camera_max_deg_per_second"))
        if f < 1.0:
            print(f"    CAMERA {BEAT['name']}: shot {index + 1} travels {f:.0%} of the way to '{to}' "
                  f"to stay under the pan limit in {duration:.1f}s")
            if applied is not None:
                applied.setdefault("governed_travels", []).append({"shot": index + 1,
                                                                   "fraction": round(f, 3)})
        return entry, {"target": entry["target_to"], "radius": entry["radius"][1],
                       "azimuth": entry["azimuth"][1], "height": entry["height"][1]}
    preset = move_presets.preset(shot["preset"]) if shot.get("preset") else None
    d_az, factor = camera_plan.drift_amount(duration, move,
                                            max_deg_per_second=(plan_beat or {}).get("camera_max_deg_per_second"),
                                            preset=preset)
    return {"start": shot["start"], "target": tuple(target),
            "radius": (radius, radius * factor),
            "azimuth": (azimuth, azimuth + d_az * sign),
            "height": (height, height),
            "preset": shot.get("preset")}, {"target": target, "radius": radius, "azimuth": azimuth, "height": height}


def speed_report(entries, bounds, lens):
    """Warnings (kind "camera_speed") for every shot whose pan is faster than one frame width per
    7 s: printed as CAMERA lines and returned as strings for the framing report."""
    out = []
    for k, (entry, (s, e)) in enumerate(zip(entries, bounds)):
        speed = camera_plan.shot_speed(entry, e - s, lens)
        if speed["pan_frames_s"] > camera_plan.MAX_PAN:
            line = (f"camera_speed: shot {k + 1} ({s:.1f}-{e:.1f}s) pans {speed['pan_frames_s']:.2f} frame widths/s "
                    f"({speed['angular_deg_s']:.1f} deg/s), over the {camera_plan.MAX_PAN:.2f} limit (one frame width per 7 s)")
            print(f"    CAMERA {BEAT['name']}: {line}")
            out.append(line)
    return out


def ink(h):
    """Colour options of a HUD entry: {"color": "warm"|"cool"} makes it glow."""
    if h.get("color") == "accent":
        # canonical hidden-layer accent #d9822b (style.json keyframes rule)
        return {"color": look.ACCENT, "strength": 2.2}
    if h.get("color") == "warm":
        return {"color": look.WARM, "strength": 2.2}
    if h.get("color") == "cool":
        return {"color": look.COOL, "strength": 2.2}
    return {}


def _screen_ray(cam, u, v):
    """World origin and direction of the camera ray through screen point (u, v), v from the top."""
    scene = bpy.context.scene
    tr, br, bl, tl = cam.data.view_frame(scene=scene)
    local = tl + (tr - tl) * u + (bl - tl) * v
    origin = cam.matrix_world.translation.copy()
    return origin, (cam.matrix_world @ local - origin).normalized()


def _ground_surface(origin, direction, fallback):
    """First surface the ray meets, skipping other cast members: (point, normal, object name).
    Nothing hit gives (a point `fallback` along the ray, None, None)."""
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    start = origin
    for _ in range(6):
        hit, loc, normal, _i, ob, _m = scene.ray_cast(dg, start, direction, distance=500.0)
        if not hit:
            break
        if not ob.name.startswith("cast-") and not ob.name.startswith("hud"):
            return loc, normal, ob.name
        start = loc + direction * 0.001
    return origin + direction * fallback, None, None


def _occluder(origin, direction, dist):
    """Name of the first set object the ray meets before `dist` (cast members do not count), or None."""
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    start, left = origin, dist
    for _ in range(6):
        hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, start, direction, distance=left)
        if not hit:
            return None
        if not ob.name.startswith("cast-") and not ob.name.startswith("hud"):
            return ob.name
        step = (loc - start).length + 0.001
        start = loc + direction * 0.001
        left -= step
        if left <= 0:
            return None
    return None


def _floor_point(origin, direction):
    """Where the ray meets the floor plane z = 0, or None when it does not point down at it."""
    if direction.z > -1e-6 or origin.z <= 0:
        return None
    return origin + direction * (-origin.z / direction.z)


def _ground(origin, direction, fallback):
    """First surface the ray meets, skipping other cast members; else a point `fallback` along it."""
    return _ground_surface(origin, direction, fallback)[0]


def _first_hit(origin, direction):
    """Where the ray first meets a set object (cast members do not count), or None."""
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    start = origin
    for _ in range(6):
        hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, start, direction)
        if not hit:
            return None
        if not ob.name.startswith("cast-") and not ob.name.startswith("hud"):
            return loc
        start = loc + direction * 0.001
    return None


def _floor_at(origin, direction, z0):
    """Where the ray meets the set's floor at height z0, or None when it does not point down at it."""
    if direction.z > -1e-6:
        return None
    return origin + direction * ((z0 - origin.z) / direction.z)



def place_role_cast(st, scene_set, plan, spec, seconds, words, n, c, bounds):
    """A round-2 declared role (characters.CAST) standing in the set.

    `screen` is the feet point; the figure is `height` of the frame tall,
    facing the camera, shown for its shot/span (the whole beat by default).
    A role without `screen` is already in the scene set (a people-row row,
    the campus plaza) and is not placed a second time.
    """
    import characters
    if not c.get("screen"):
        return
    cam = bpy.context.scene.camera
    if c.get("span"):
        t0 = when(c["span"][0], seconds, words, default=0.0)
        t1 = when(c["span"][1], seconds, words, default=seconds)
    elif "shot" in c:
        t0, t1 = bounds[min(int(c["shot"]), len(bounds) - 1)]
    else:
        t0, t1 = 0.0, seconds
    f0, f1 = max(1, round(t0 * FPS) + 1), max(2, round(t1 * FPS))
    bpy.context.scene.frame_set(min(f0 + 1, max(1, f1 - 1)))
    bpy.context.view_layer.update()
    u, v = c["screen"]
    origin, ray = _screen_ray(cam, u, v)
    k = next((i for i, (a, b) in enumerate(bounds) if a <= t0 < b), 0)
    target = Vector(scene_set.views[plan[k]["view"]]["target"]) if plan[k].get("view") in scene_set.views else origin + ray * 8
    reach = (target - origin).length
    foot = _ground(origin, ray, reach * 0.8) - ray * (0.03 * reach)
    foot.z = getattr(scene_set, "floor_z", 0.0)
    depth = (foot - origin).dot(cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))
    frame_h = 2 * depth * math.tan(cam.data.angle_y / 2)
    scale = c.get("height", 0.34) * frame_h / 2.08  # sets.figure is ~2.08 units at scale 1
    to_cam = origin - foot
    yaw = math.atan2(to_cam.x, -to_cam.y)
    ob = characters.cast_member(f"cast-{n}-{c['role']}", c["role"], tuple(foot),
                                facing=yaw, scale=scale, tone_index=n,
                                accent_trim=bool(c.get("lead")))
    # hide_render on an empty does not hide its children: key every descendant
    stack, seen = [ob], []
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.append(cur)
        stack.extend(cur.children)
    for part in seen:
        part.hide_render = True
        part.keyframe_insert("hide_render", frame=1)
        part.hide_render = False
        part.keyframe_insert("hide_render", frame=f0)
        if f1 < round(seconds * FPS):
            part.hide_render = True
            part.keyframe_insert("hide_render", frame=f1 + 1)
        part.hide_render = False


def place_cast(st, scene_set, plan, spec, seconds, words):
    """Sprites from the storyboard's `cast`: each stands where its screen point meets the set, as
    tall as `height` of the frame, facing the camera, shown only during its shot."""
    import characters
    cam = bpy.context.scene.camera
    bounds = [(s["start"], plan[i + 1]["start"] if i + 1 < len(plan) else seconds) for i, s in enumerate(plan)]
    import people as _people
    PLACED.clear()
    for n, c in enumerate(spec.get("cast", [])):
        if c.get("role"):
            place_role_cast(st, scene_set, plan, spec, seconds, words, n, c, bounds)
            continue
        if c.get("render") == "3d":
            place_human3d(st, scene_set, plan, spec, seconds, words, n, c, bounds)
            continue
        if c["who"] in _people.CHARACTERS:
            place_actor(st, scene_set, plan, spec, seconds, words, n, c, bounds)
            continue
        k = min(int(c.get("shot", 0)), len(bounds) - 1)
        t0, t1 = bounds[k]
        f0, f1 = max(1, round(t0 * FPS) + 1), max(2, round(t1 * FPS))
        bpy.context.scene.frame_set(min(f0 + 1, max(1, f1 - 1)))
        bpy.context.view_layer.update()
        u, v = c["screen"]
        origin, ray = _screen_ray(cam, u, v)
        target = Vector(scene_set.views[plan[k]["view"]]["target"]) if plan[k].get("view") in scene_set.views else origin + ray * 8
        reach = (target - origin).length
        # a hair in front of whatever it stands on, so a wall or a screen does not swallow half of it
        foot = _ground(origin, ray, reach * 0.8) - ray * (0.03 * reach)
        depth = (foot - origin).dot(cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))
        frame_h = 2 * depth * math.tan(cam.data.angle_y / 2)
        rows = characters.sprite_rows(c["who"], c.get("word", "cat"))
        px = c.get("height", 0.25) * frame_h / (len(rows) + 2)
        to_cam = origin - foot
        yaw = math.atan2(to_cam.x, -to_cam.y)
        ob = characters.billboard(f"cast-{n}-{c['who']}", c["who"], tuple(foot), px, facing=yaw, word=c.get("word", "cat"))
        if c.get("flip"):
            ob.scale[0] *= -1
        base = ob.location.copy()
        if c.get("walk"):
            du, dv = c["walk"]
            o2, r2 = _screen_ray(cam, u + du, v + dv)
            end = _ground(o2, r2, reach * 0.8) - r2 * (0.03 * reach) + (base - foot)
            ob.location = base
            ob.keyframe_insert("location", frame=f0)
            ob.location = end
            ob.keyframe_insert("location", frame=f1)
        elif c.get("hop"):
            lift = (len(rows) + 2) * px * 0.06
            step = max(6, int(FPS * 0.42))
            for fr in range(f0, f1 + 1, step):
                ob.location = base
                ob.keyframe_insert("location", frame=fr)
                ob.location = base + Vector((0, 0, lift))
                ob.keyframe_insert("location", frame=min(f1, fr + step // 2))
            ob.location = base
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=1)
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=f0)
        if f1 < round(seconds * FPS):
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=f1 + 1)
        ob.hide_render = False
    apply_gaze()


PLACED = []   # the 3D people of this beat as place_human3d left them, for the gaze pass
WALKS = {}    # cast index -> (start, end) of a walk, from the placement to the posing


def _key_value(owner, attr, frame, value):
    setattr(owner, attr, value)
    owner.keyframe_insert(attr, frame=frame)


def light_people(seconds, colours=None):
    """Film lighting for the 3D people, shot by shot. Each person in a shot gets a warm key from high on the
    camera's left (a big soft area, so the light wraps the face), a warm rim from behind on the other side
    that outlines head and shoulders against the set, and a big cool fill from low on the camera's right
    for blue shadows; the lights are on only while that person's shot runs. The camera focuses on the
    nearest person with a wide aperture, so the set behind falls soft.
    `colours` is (key, rim, fill) from the video system's palette; with none the rig keeps
    the colours it was tuned against."""
    if not PLACED:
        return
    total = round(seconds * FPS)
    cam = bpy.context.scene.camera
    key_c, rim_c, fill_c = colours or ((1.0, 0.80, 0.62), (1.0, 0.72, 0.45), (0.62, 0.74, 1.0))
    for p in PLACED:
        f0, f1 = p["f0"], p["f1"]
        head = p["foot"] + Vector((0, 0, p["stature"] * 0.9))
        to_cam = (p["cam"] - head)
        to_cam.z = 0
        to_cam.normalize()
        side = Vector((to_cam.y, -to_cam.x, 0))          # the camera's left, seen from the person
        rigs = [("key", head + to_cam * 1.6 + side * 1.4 + Vector((0, 0, 1.0)), 90.0, key_c, 1.4),
                ("rim", head - to_cam * 1.3 - side * 0.9 + Vector((0, 0, 0.9)), 70.0, rim_c, 0.6),
                ("fill", head + to_cam * 2.0 - side * 1.8 - Vector((0, 0, 0.5)), 35.0, fill_c, 2.5)]
        for name, pos, energy, colour, size in rigs:
            data = bpy.data.lights.new(f"p{p['n']}-{name}", "AREA")
            data.size = size
            data.color = colour
            data.use_shadow = name != "fill"
            ob = kit._link(bpy.data.objects.new(data.name, data))
            ob.location = pos
            kit.common.aim(ob, tuple(head))
            # a person stands in a set already lit for itself: the rig adds to it, scaled by how bright
            # the scene is exposed (a night scene at higher exposure needs less)
            e = energy * (0.45 if bpy.context.scene.view_settings.exposure > 0.4 else 1.0)
            _key_value(data, "energy", 1, 0.0)
            _key_value(data, "energy", max(1, f0 - 1), 0.0)
            _key_value(data, "energy", f0, e)
            _key_value(data, "energy", min(total, f1), e)
            if f1 < total:
                _key_value(data, "energy", f1 + 1, 0.0)
            for fc in data.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
    # focus: the nearest person of each shot, wide open; shots without people keep the set's focus
    dof = cam.data.dof
    focus = kit._link(bpy.data.objects.new("focus-person", None))
    base_obj, base_fstop = dof.focus_object, dof.aperture_fstop
    follow = focus.constraints.new("COPY_LOCATION")
    follow.target = base_obj
    dof.focus_object = focus
    _key_value(follow, "influence", 1, 1.0)
    _key_value(dof, "aperture_fstop", 1, base_fstop)
    spans = {}
    for p in PLACED:
        if p["depth"] < 7.0:
            key = (p["f0"], p["f1"])
            if key not in spans or p["depth"] < spans[key]["depth"]:
                spans[key] = p
    for (f0, f1), p in sorted(spans.items()):
        head = p["foot"] + Vector((0, 0, p["stature"] * 0.92))
        _key_value(follow, "influence", max(1, f0 - 1), 1.0)
        _key_value(follow, "influence", f0, 0.0)
        focus.location = head
        focus.keyframe_insert("location", frame=f0)
        _key_value(dof, "aperture_fstop", max(1, f0 - 1), base_fstop)
        _key_value(dof, "aperture_fstop", f0, 1.2 if p["depth"] < 4.5 else 1.8)
        if f1 < total:
            _key_value(follow, "influence", f1 + 1, 1.0)
            _key_value(dof, "aperture_fstop", f1 + 1, base_fstop)
    print("FOCUS_SPANS", [(k, round(p["depth"], 2)) for k, p in sorted(spans.items())], flush=True)
    if os.environ.get("DEBUG_DOF"):
        for (f0, f1), p in sorted(spans.items()):
            bpy.context.scene.frame_set(f0 + 10)
            bpy.context.view_layer.update()
            fw = focus.matrix_world.translation
            print("DOF_AT", f0 + 10, dof.use_dof, dof.focus_object.name, round(dof.aperture_fstop, 2),
                  tuple(round(x, 2) for x in fw), round((fw - cam.matrix_world.translation).length, 2),
                  "lens", cam.data.lens, "sensor", cam.data.sensor_width, flush=True)
    for idb in (focus, cam.data):
        if idb.animation_data and idb.animation_data.action:
            for fc in idb.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def _colour_nodes(nt):
    """The colour half of the grade, shared by the full and lite finishes: cool shadows
    and warm highlights (lift / gain) and a gentle S-curve for contrast."""
    cb = nt.nodes.new("CompositorNodeColorBalance")
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (0.97, 0.99, 1.04)
    cb.gamma = (1.0, 1.0, 0.98)
    cb.gain = (1.05, 1.01, 0.95)
    curve = nt.nodes.new("CompositorNodeCurveRGB")
    c = curve.mapping.curves[3]
    c.points[0].location = (0.0, 0.0)
    c.points[1].location = (1.0, 1.0)
    c.points.new(0.25, 0.20)
    c.points.new(0.75, 0.80)
    curve.mapping.update()
    return cb, curve


def film_finish(view_transform="AgX", look="AgX - Medium High Contrast", people=False, grade="full"):
    """A gentle film grade in the render itself: AgX with a little more contrast, and a soft bloom on what
    glows (windows, lamps) through the compositor. Grain is added at assembly.
    The grade is the video system's grade (`look`/`view_transform`); a system that names a
    grade the finish does not know is refused at plan time, so this never silently renders
    another grade. It runs for every beat now, not only beats with people: it used to run
    inside `if PLACED`, so a beat with no cast — every beat of canada-ai-cyber — rendered
    with no grade at all, and the look depended on whether a person happened to stand in
    the shot. `people` only decides the half-stop exposure step, whose reason is the
    people's own key light; a beat without people keeps its exposure.
    `grade` is the render profile's grade (workflow/render_profiles.py): "full" is the
    whole chain below; "lite" keeps the view transform, the look and the colour nodes
    and drops the bloom and the vignette — the grade costs real time (measured on the
    PC, 60-frame probes: grade off 1.24x faster than full, lite 1.62x), though the
    cost does not show up in Blender's compositor stamp (~0.05 s/frame); it sits in
    the per-frame overhead after the stamp (GPU compositor drain, video encode).
    See docs/DESIGN-BIBLE.md; "off" sets the view transform and look only
    and builds no compositor at all."""
    scene = bpy.context.scene
    scene.view_settings.view_transform = view_transform
    if people and scene.view_settings.exposure < 0.4:
        # daylight sets are exposed for themselves and read washed out once the people carry their own
        # key: half a stop down lets the faces and the bright windows hold their shape
        scene.view_settings.exposure -= 0.45
    try:
        scene.view_settings.look = look
    except TypeError:
        pass
    if grade == "off":
        return
    if grade not in ("full", "lite"):
        raise ValueError(f"unknown film-finish grade {grade!r}; expected 'full', 'lite' or 'off'")
    scene.use_nodes = True
    nt = scene.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    comp = nt.nodes.new("CompositorNodeComposite")
    if grade == "lite":
        cb, curve = _colour_nodes(nt)
        nt.links.new(rl.outputs["Image"], cb.inputs["Image"])
        nt.links.new(cb.outputs["Image"], curve.inputs["Image"])
        nt.links.new(curve.outputs["Image"], comp.inputs["Image"])
        return
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "BLOOM" if "BLOOM" in [i.identifier for i in glare.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
    glare.quality = "MEDIUM"
    glare.threshold = 1.2
    if hasattr(glare, "mix"):
        glare.mix = -0.75
    if hasattr(glare, "size"):
        glare.size = 7
    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    # the grade: cool shadows and warm highlights (lift / gain), a gentle S-curve for contrast, and a soft
    # vignette that keeps the eye on the people in the middle of the frame
    cb, curve = _colour_nodes(nt)
    mask = nt.nodes.new("CompositorNodeEllipseMask")
    mask.width, mask.height = 1.15, 1.05
    blur = nt.nodes.new("CompositorNodeBlur")
    blur.filter_type = "GAUSS"
    blur.use_relative = True
    blur.factor_x = blur.factor_y = 35.0
    blur.size_x = blur.size_y = 200
    vig = nt.nodes.new("CompositorNodeMixRGB")
    vig.blend_type = "MULTIPLY"
    vig.inputs["Fac"].default_value = 1.0
    lift = nt.nodes.new("CompositorNodeMapRange")       # edges 25 % darker, never black
    lift.inputs["To Min"].default_value = 0.75
    nt.links.new(glare.outputs["Image"], cb.inputs["Image"])
    nt.links.new(cb.outputs["Image"], curve.inputs["Image"])
    nt.links.new(mask.outputs["Mask"], blur.inputs["Image"])
    nt.links.new(blur.outputs["Image"], lift.inputs["Value"])
    nt.links.new(curve.outputs["Image"], vig.inputs[1])
    nt.links.new(lift.outputs["Value"], vig.inputs[2])
    nt.links.new(vig.outputs["Image"], comp.inputs["Image"])


def apply_gaze():
    """Turn each 3D person's head to what it looks at: `look` on its cast entry ("camera", the index of
    another cast member, or a point [x, y, z]); by default a listener looks at whoever speaks in the shot
    and a speaker at the camera when it is the narrator. Heads turn, bodies keep their facing."""
    import random
    import human3d
    by_n = {p["n"]: p for p in PLACED}
    speakers = [p for p in PLACED if p["c"].get("speaker") and p.get("spans")]
    for p in PLACED:
        c = p["c"]
        look = c.get("look")
        turns = []
        timed = None
        if look is None:
            if c.get("pose") == "walk":
                _finish_face(p, turns)
                continue
            if c.get("speaker") == "narrator":
                look = "camera"          # the narrator talks to the viewer: eyes and head on the lens
            other = None
            if look != "camera":
                other = next((q for q in speakers if q is not p and q["c"].get("shot", 0) == c.get("shot", 0)), None)
            if other is None and look != "camera":
                _finish_face(p, turns)
                continue
            if other is not None:
                look = other["n"]
            if other is not None:
                # a listener turns to the speaker when she speaks, and back after; nods now and then at the
                # end of a phrase, each listener on her own delay
                timed = [(round(a * FPS) + 1, round(b * FPS) + 1) for a, b in other["spans"]]
                rnd = random.Random(p.get("seed", 0) * 17 + 5)
                for a, b in timed:
                    if rnd.random() < 0.6:
                        human3d.nod(p["inst"], c.get("pose", "stand"), b + round(rnd.uniform(0.1, 0.5) * FPS), FPS)
        if look == "camera":
            target = p["cam"]
        elif isinstance(look, int) and look in by_n:
            q = by_n[look]
            target = q["foot"] + Vector((0, 0, q["stature"] * 0.93))
        elif isinstance(look, list) and len(look) == 3:
            target = Vector(look)
        else:
            _finish_face(p, turns)
            continue
        eye = p["foot"] + Vector((0, 0, p["stature"] * 0.93))
        d = target - eye
        want = math.atan2(d.x, -d.y)
        yaw = (want - p["yaw"] + math.pi) % (2 * math.pi) - math.pi
        pitch = math.atan2(-d.z, max(0.05, Vector((d.x, d.y)).length))
        turns = human3d.gaze(p["inst"], yaw, pitch, spans=timed, fps=FPS, seed=p.get("seed", 0), target=target,
                             total=p.get("total"))
        _finish_face(p, turns)
        print(f"HUMAN3D_GAZE {p['n']} {c['who']} -> {look} yaw={math.degrees(yaw):.0f} pitch={math.degrees(pitch):.0f}"
              f" timed={bool(timed)}", flush=True)


def _finish_face(p, turns):
    """Blinks last, so the ones that go with a head turn are in place."""
    import human3d
    if p["c"].get("blink", True):
        human3d.blinks(p["inst"], p.get("total", 1), p.get("seed", 0), FPS, extra=turns)


def place_actor(st, scene_set, plan, spec, seconds, words, n, c, bounds):
    """A person from tools/pixel/people.py: placed like a sprite (where its screen point meets the
    set, `height` of the frame), then acting: pose and face, `acts` changes at given times, blinks,
    and a mouth that follows its speaker's lines in this beat (mouth_timing.json). A bust (a
    close-up of head and shoulders) stands in front of the set rather than on it."""
    import characters
    cam = bpy.context.scene.camera
    if "span" in c:
        t0 = when(c["span"][0], seconds, words, default=0.0)
        t1 = when(c["span"][1], seconds, words, default=seconds)
        k = max(i for i, (a, _) in enumerate(bounds) if a <= t0 + 1e-6)
    else:
        k = min(int(c.get("shot", 0)), len(bounds) - 1)
        t0, t1 = bounds[k]
    f0, f1 = max(1, round(t0 * FPS) + 1), max(2, round(t1 * FPS))
    bpy.context.scene.frame_set(min(f0 + 1, max(1, f1 - 1)))
    bpy.context.view_layer.update()
    u, v = c["screen"]
    origin, ray = _screen_ray(cam, u, v)
    target = Vector(scene_set.views[plan[k]["view"]]["target"]) if plan[k].get("view") in scene_set.views else origin + ray * 8
    reach = (target - origin).length
    standing = not c.get("bust") and c.get("size", "figure") == "figure"
    if c.get("bust") or c.get("size") == "hands":
        foot = origin + ray * reach * float(c.get("depth", 0.5))
    else:
        hit, normal, surface = _ground_surface(origin, ray, reach * 0.8)
        if standing:
            # a standing figure stands on the floor plane (z = 0) where its screen point's ray reaches it;
            # a wall or door the ray meets first would otherwise hold the figure up in mid-air
            floor = _floor_point(origin, ray)
            if floor is None:
                st.problems.append(f"cast '{c['who']}' at screen {c['screen']} points above the horizon: "
                                   f"move its 'screen' v toward 1.0 (the bottom of the frame)")
                hit = origin + ray * (reach * 0.8)
            else:
                blocker = _occluder(origin, ray, (floor - origin).length - 0.15)
                if blocker:
                    st.problems.append(f"cast '{c['who']}' at screen {c['screen']} stands behind {blocker}, "
                                       f"hidden from the camera: move its 'screen' u or v")
                hit, normal, surface = floor, Vector((0, 0, 1)), "the floor"
        foot = hit - ray * (0.03 * reach)
        # a bed or any other surface: its screen point must land on an upward-facing top, or it floats
        if normal is None or normal.z < 0.8:
            st.problems.append(f"cast '{c['who']}' at screen {c['screen']} stands on {surface or 'nothing'}, "
                               f"not on a surface: move its 'screen' v toward 1.0 (the bottom of the frame)")
    depth = (foot - origin).dot(cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))
    frame_h = 2 * depth * math.tan(cam.data.angle_y / 2)
    # `size`: figure (default), bust, or any size the character is drawn at (bed, hands)
    size = c.get("size") or ("bust" if c.get("bust") else "figure")
    ob = characters.actor(f"cast-{n}-{c['who']}", c["who"], tuple(foot), c.get("height", 0.25) * frame_h,
                          size=size, pose=c.get("pose", "stand"), expression=c.get("face", "neutral"),
                          tint=getattr(scene_set, "sprite_tint", 1.0), shadow=size == "figure")
    characters.key_cell(ob, 1, pose=c.get("pose", "stand"), expression=c.get("face", "neutral"))
    for a in c.get("acts") or []:
        characters.key_cell(ob, max(1, round(when(a["at"], seconds, words, default=0.0) * FPS) + 1),
                            pose=a.get("pose"), expression=a.get("face"))
    if c.get("walk"):
        du, dv = c["walk"]
        o2, r2 = _screen_ray(cam, u + du, v + dv)
        end = _ground(o2, r2, reach * 0.8) - r2 * (0.03 * reach)
        characters.walk(ob, [tuple(foot), tuple(end)], f0, f1)
    if c.get("blink", True):
        characters.blinks(ob, round(seconds * FPS), n * 31 + len(BEAT["name"] or ""))
    who = c.get("speaker")
    if who:
        for line in MOUTHS.get(BEAT["name"], []):
            if line["speaker"] == who and line["mode"] == "say":
                characters.talk(ob, line["visemes"], round(seconds * FPS), t_from=t0, t_to=t1)
    if c.get("flip"):
        ob.scale[0] *= -1
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=1)
    ob.hide_render = False
    ob.keyframe_insert("hide_render", frame=f0)
    if f1 < round(seconds * FPS):
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=f1 + 1)
    ob.hide_render = False
    shadow = bpy.data.objects.get(ob.get("shadow", ""))
    if shadow:
        for fr, hide in ((1, True), (f0, False)) + (((f1 + 1, True),) if f1 < round(seconds * FPS) else ()):
            shadow.hide_render = hide
            shadow.keyframe_insert("hide_render", frame=fr)


# the CharMorph base character is 1.833 m tall (the rig's own height before any scale)
HUMAN3D_BASE_HEIGHT = 1.833
HUMAN3D = {"dir": None}   # set by main(): <episode>/human3d, where the built characters are


from bpy_extras.object_utils import world_to_camera_view  # noqa: E402


def place_human3d(st, scene_set, plan, spec, seconds, words, n, c, bounds):
    """A rigged 3D person (models/human3d.py), placed like place_actor: where its screen point meets the set,
    `height` of the frame tall, facing the camera, shown in its shot. It is posed from the library, walks from
    `walk` (a screen offset), speaks with its speaker's mouth shapes, and takes its `face`. A bust is a
    figure whose head sits at the screen point and whose body runs off the bottom of the frame."""
    import human3d
    cam = bpy.context.scene.camera
    if "span" in c:
        t0 = when(c["span"][0], seconds, words, default=0.0)
        t1 = when(c["span"][1], seconds, words, default=seconds)
        k = max(i for i, (a, _) in enumerate(bounds) if a <= t0 + 1e-6)
    else:
        k = min(int(c.get("shot", 0)), len(bounds) - 1)
        t0, t1 = bounds[k]
    f0, f1 = max(1, round(t0 * FPS) + 1), max(2, round(t1 * FPS))
    u, v0 = c["screen"]
    bust = bool(c.get("bust")) or c.get("size") == "bust"
    height = float(c.get("height", 0.25))
    inst = human3d.instance(c["who"], HUMAN3D["dir"], f"cast-{n}-{c['who']}", bpy.context.scene.collection,
                            variant=c.get("variant"))
    rig = inst["rig"]
    # people keep their real size (a small per-cast-member variation aside): the camera depth where a figure
    # of that stature fills `height` of the frame decides where it stands, never a scale factor
    scale = human3d.size_jitter(n)
    stature = human3d.stature(inst) * scale
    z0 = getattr(scene_set, "floor_z", 0.0)

    def solve(frame):
        """(foot, camera origin, depth, problem) for the camera as it is at `frame`."""
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        k = 2 * math.tan(cam.data.angle_y / 2)
        fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        origin, ray = _screen_ray(cam, u, v0)

        def cam_depth(p):
            return (p - origin).dot(fwd)

        if bust:
            # head at the screen point, the body hanging below it out of the frame; never inside the set
            want = max(0.6, stature / (1.8 * height * k))
            hloc = _first_hit(origin, ray)
            if hloc is not None and cam_depth(hloc) - 0.35 < want:
                want = max(0.6, cam_depth(hloc) - 0.35)
            head = origin + ray * (want / max(ray.dot(fwd), 1e-3))
            foot = head - Vector((0, 0, stature * 0.94))
            if foot.z > z0 + 0.02:
                foot.z = z0   # stand on the floor rather than float (the head sinks a little in the frame)
            return foot, origin, cam_depth(foot), None
        floor = _floor_at(origin, ray, z0)
        if floor is None:
            return (origin + ray * 6.0, origin, 6.0,
                    f"cast '{c['who']}' at screen {c['screen']} points above the horizon: "
                    f"move its 'screen' v toward 1.0 (the bottom of the frame)")
        want = max(1.2, stature / (height * k))
        if cam_depth(floor) > want:
            # too far to be `height` tall: walk the feet toward the camera, below the frame edge if need be,
            # while the head stays in the upper half of the frame (a high camera looks down on anyone near it)
            def foot_at(vv):
                o2, r2 = _screen_ray(cam, u, vv)
                return _floor_at(o2, r2, z0)

            def ok(vv):
                f2 = foot_at(vv)
                if f2 is None or cam_depth(f2) < want:
                    return False
                top = world_to_camera_view(bpy.context.scene, cam, f2 + Vector((0, 0, stature)))
                return (1.0 - top.y) <= 0.45
            lo, hi = v0, 4.0
            if ok(lo):
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if ok(mid):
                        lo = mid
                    else:
                        hi = mid
                floor = foot_at(lo) or floor
        chest = floor + Vector((0, 0, min(1.3, stature * 0.7)))
        blocker = _occluder(origin, (chest - origin).normalized(), (chest - origin).length - 0.3)
        problem = (f"cast '{c['who']}' at screen {c['screen']} stands behind {blocker}, hidden from the camera: "
                   f"move its 'screen' u or v") if blocker else None
        return floor, origin, cam_depth(floor), problem

    # a camera that dollies in should arrive at the framing the storyboard asks for, so the people are placed
    # against the camera of the shot's last frame; where that hides them, against its first frame
    frames = [max(f0 + 1, f1 - 1), min(f0 + 1, max(1, f1 - 1))]
    if c.get("place") == "start":
        frames.reverse()
    if c.get("at"):
        # a set point chosen by the storyboard (behind a desk, at a board): stand there, whatever the screen
        frame = frames[0]
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        origin = cam.matrix_world.translation.copy()
        foot = Vector((float(c["at"][0]), float(c["at"][1]), z0))
        depth = (foot - origin).dot(cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))
        problem = None
    else:
        for frame in frames:
            foot, origin, depth, problem = solve(frame)
            if problem is None:
                break
    if problem:
        st.problems.append(problem)
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    rig.scale = (scale, scale, scale)
    rig.rotation_mode = "XYZ"
    to_cam = origin - foot
    yaw = math.atan2(to_cam.x, -to_cam.y)
    if c.get("facing") is not None:
        yaw = math.radians(float(c["facing"]))
    rig.rotation_euler = (0.0, 0.0, yaw)
    PLACED.append({"n": n, "c": c, "inst": inst, "foot": foot.copy(), "yaw": yaw, "stature": stature,
                   "cam": origin.copy(), "f0": f0, "f1": f1, "depth": depth})
    rig.location = tuple(foot)
    rig.keyframe_insert("location", frame=1)
    print(f"HUMAN3D_PLACE {n} {c['who']} screen={c['screen']} bust={bust} foot={tuple(round(x, 3) for x in foot)} "
          f"scale={scale:.3f} depth={depth:.2f} pose={c.get('pose')}", flush=True)

    if c.get("walk"):
        du, dv = c["walk"]
        # the walk is the screen offset's step on the floor, taken from wherever the feet ended up
        a = _floor_at(*_screen_ray(cam, u, v0), z0)
        b = _floor_at(*_screen_ray(cam, u + du, v0 + dv), z0)
        end = foot + (b - a) if (a is not None and b is not None and not bust) else foot
        WALKS[n] = (foot.copy(), end.copy())
    if c.get("walk_to"):
        # walking somewhere: to the gate, to a door. The person faces where she goes
        end = Vector((float(c["walk_to"][0]), float(c["walk_to"][1]), z0))
        WALKS[n] = (foot.copy(), end)
        d = end - foot
        if d.length > 0.05:
            rig.rotation_euler = (0.0, 0.0, math.atan2(d.x, -d.y))
            PLACED[-1]["yaw"] = rig.rotation_euler[2]

    human3d.set_pose(inst, c.get("pose", "stand"), 1)
    human3d.set_pose(inst, c.get("pose", "stand"), f0)
    human3d.relax_hands(inst, n * 13 + len(BEAT["name"] or ""))
    if c.get("pose") == "walk":
        human3d.play_walk(inst, f0)
    if n in WALKS:
        # walk to the end point and stop there: the body travels at the speed the clip's planted foot slides
        # back, so the feet do not skate; the walk ends with the arrival, the person settles into a stand,
        # leaning into the start and rocking back at the stop
        start, end = WALKS.pop(n)
        stride = human3d.stride_speed(inst, FPS) * scale
        # an unhurried 1846 walk: the clip is slowed to the wanted speed, so the stride and the travel agree
        speed = float(c.get("walk_speed", min(stride, 1.15)))
        dist = (end - start).length
        f_arrive = min(f1, f0 + max(round(0.6 * FPS), round(dist / max(speed, 0.2) * FPS)))
        if f_arrive >= f1 and dist > 0:
            end = start + (end - start) * ((f1 - f0) / FPS * speed / dist)     # the shot ends mid-walk
        rig.location = tuple(start)
        rig.keyframe_insert("location", frame=f0)
        rig.location = tuple(end)
        rig.keyframe_insert("location", frame=f_arrive)
        for fc in rig.animation_data.action.fcurves:
            if fc.data_path == "location":
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        if c.get("pose") == "walk" and rig.animation_data and rig.animation_data.nla_tracks:
            strip = rig.animation_data.nla_tracks[-1].strips[-1]
            clip = max(1.0, strip.action_frame_end - strip.action_frame_start)
            strip.scale = max(1.0, stride / speed)
            strip.repeat = max(0.5, (f_arrive - f0) / (clip * strip.scale))
            strip.extrapolation = "NOTHING"
            strip.blend_out = min(8.0, (f_arrive - f0) / 3)
            if f_arrive < f1:
                human3d.bake_walk(inst, f0, f_arrive)
                human3d.set_pose(inst, "stand", f_arrive + 6)
        human3d.lean(inst, f0, f_arrive, FPS)
        print(f"HUMAN3D_WALK {n} {c['who']} {dist:.2f} m at {speed:.2f} m/s, arrives {f_arrive} of {f1}", flush=True)
    human3d.set_face(inst, c.get("face", "neutral"), f0)
    for a in c.get("acts") or []:
        fa = max(1, round(when(a["at"], seconds, words, default=0.0) * FPS) + 1)
        if "pose" in a:
            human3d.set_pose(inst, a["pose"], fa)
        if "face" in a:
            human3d.set_face(inst, a["face"], fa)
    who = c.get("speaker")
    person_seed = n * 31 + sum(map(ord, BEAT["name"] or ""))
    spans = []
    if who:
        for line in MOUTHS.get(BEAT["name"], []):
            if line["speaker"] == who and line["mode"] == "say":
                human3d.talk(inst, line["visemes"], FPS, seed=n)
                spoken = [v for v in line["visemes"] if v[0] not in ("rest", "closed")]
                if spoken:
                    spans.append((max(t0, spoken[0][1]), min(t1, spoken[-1][2])))
        # the arms move with the words, unless the person walks or holds a pose the storyboard set, or the
        # storyboard gives the gestures that carry the meaning of the line (below)
        if c.get("gesture", True) and c.get("pose", "stand") in ("stand", "talk") and not c.get("acts") \
                and not c.get("gestures"):
            stresses = human3d.word_beats(words or [], t0, t1, FPS) if isinstance(words, list) else []
            human3d.gestures(inst, [s for s in spans if s[1] - s[0] > 0.8], FPS, c.get("pose", "stand"),
                             person_seed, stresses=stresses)
    PLACED[-1]["spans"] = spans
    PLACED[-1]["seed"] = person_seed
    # gestures that carry a meaning, timed on the words they belong to: "point" at the gate the line names,
    # "chest" for the dead, "clasp" to plead, "shake" for no, "mouth" for shock, "nod", "explain", and
    # "touch" for a hand that rests on or works at something (a pen on a page, a hand on a table)
    for g in c.get("gestures") or []:
        ga = when(g["at"], seconds, words, default=t0)
        gb = when(g.get("until"), seconds, words, default=ga + 2.0)
        fa, fb = max(2, round(ga * FPS) + 1), max(3, round(gb * FPS) + 1)
        target = g.get("target")
        if isinstance(target, str) and target in scene_set.pins:
            target = tuple(scene_set.pins[target].matrix_world.translation)
        if g["kind"] == "touch" and target is not None:
            import random as _random
            rnd = _random.Random(n * 7 + fa)
            base = human3d.world_to_arm(inst, target)
            side = g.get("side", "R")
            # a hand on a surface lies flat, palm down, the wrist a finger's width above it so the palm does
            # not sink into the table; "palm": "side" turns it on its edge (a hand resting on its little finger)
            base = base + Vector((0.0, 0.0, 0.015 * human3d._scale(inst)))
            facing = human3d.aim_flat(inst, side, base)
            if g.get("palm") == "side":
                facing = (facing[0], Vector((-human3d.MIRROR[side], 0.0, -0.35)))
            pts, f = [], fa
            wig = float(g.get("wiggle", 0.0))
            while f < fb:
                pts.append((f, base + Vector((rnd.uniform(-wig, wig), rnd.uniform(-wig, wig) * 0.5, 0.0)), facing))
                f += max(3, round(0.18 * FPS)) if wig else (fb - fa)
            pts.append((fb, base, facing))
            if g.get("bend"):
                human3d.bend(inst, float(g["bend"]), max(1, fa - round(0.5 * FPS)), fb + round(0.5 * FPS), FPS)
            human3d.reach(inst, g.get("side", "R"), pts, FPS)
            if g.get("pen"):
                inst["parts"].append(human3d.pen_in_hand(inst, g.get("side", "R")))
        else:
            human3d.gesture(inst, g["kind"], fa, fb, FPS, seed=n, target=target)
    # life: breathing, a weight shift, a wandering head, a face that is never still, and blinks, all
    # out of step with the others
    if c.get("idle", True):
        human3d.idle(inst, person_seed, FPS, walking=c.get("pose") == "walk")
        human3d.face_idle(inst, person_seed, FPS)
        if spans and c.get("pose") != "walk":
            human3d.arm_idle(inst, person_seed, FPS)
    PLACED[-1]["total"] = round(seconds * FPS)
    human3d.show(inst, f0, f1, round(seconds * FPS))


def wrist_report(name, seconds):
    """Per person and hand, the smallest dot product between the wrist rotation of consecutive frames. Near 1
    is smooth; a value near 0 or below is a flip (the wrist turning the long way round between two keys)."""
    for p in PLACED:
        rig = p["inst"]["rig"]
        act = rig.animation_data.action if rig.animation_data else None
        if act is None:
            continue
        for side in ("R", "L"):
            path = f'pose.bones["hand_ik.{side}"].rotation_quaternion'
            fcs = [act.fcurves.find(path, index=i) for i in range(4)]
            if not all(fcs):
                continue
            prev, worst, at = None, 1.0, 0
            for f in range(1, round(seconds * FPS) + 1):
                q = [fc.evaluate(f) for fc in fcs]
                if prev is not None:
                    n = (sum(v * v for v in q) * sum(v * v for v in prev)) ** 0.5 or 1.0
                    d = sum(a * b for a, b in zip(q, prev)) / n
                    if d < worst:
                        worst, at = d, f
                prev = q
            print(f"    WRIST {name} person {p['n']} {side}: min frame-to-frame dot {worst:.4f} at frame {at}")


def foot_report(name, seconds):
    """Per person, `stance slide` (mean ground speed of a foot while it is flat on the floor, m/s; a planted
    foot reads about 0) and the highest ankle above the lowest one (a walker lifts its feet, a person who
    stands in place reads 0)."""
    sc = bpy.context.scene
    for p in PLACED:
        rig = p["inst"]["rig"]
        if rig.pose.bones.get("DEF-foot.L") is None:
            continue
        total = round(seconds * FPS)
        pts = {"L": [], "R": []}
        for f in range(1, total + 1, 2):
            sc.frame_set(f)
            bpy.context.view_layer.update()
            ev = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
            for side in ("L", "R"):
                pts[side].append(tuple(ev.matrix_world @ ev.pose.bones[f"DEF-foot.{side}"].head))
        if not pts["L"]:
            continue
        low = min(z for side in pts for _, _, z in pts[side])
        speeds = []
        for side in pts:
            for a, b in zip(pts[side], pts[side][1:]):
                if max(a[2], b[2]) < low + 0.012:
                    speeds.append(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 / (2 / FPS))
        worst = sum(speeds) / len(speeds) if speeds else 0.0
        lift = max(z for side in pts for _, _, z in pts[side]) - low
        walks = p["c"].get("walk") or p["c"].get("walk_to")
        print(f"    FEET {name} person {p['n']} {p['c']['who']}{' (walks)' if walks else ''}: stance slide {worst:.3f} m/s, "
              f"highest ankle {lift:.3f} m above the lowest")


def gaze_report(name):
    """Per person that looks at something, the angle between each eye's forward axis and the line from that
    eye to the target, over the frames where the look is held (every 3rd frame): mean and worst, in degrees.
    A person who looks at a far point with eyes at the edge of their range reads higher; 0 is eye contact."""
    sc = bpy.context.scene
    for p in PLACED:
        inst = p["inst"]
        log = inst.get("gaze_log")
        if not log:
            continue
        rig = inst["rig"]
        target = Vector(log["target"])
        angles = {"L": [], "R": []}
        for a, b in log["frames"]:
            for f in range(a, max(a, b) + 1, 3):
                sc.frame_set(f)
                bpy.context.view_layer.update()
                ev = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
                for side in ("L", "R"):
                    pb = ev.pose.bones[f"DEF-eye.{side}"]
                    fwd = (ev.matrix_world.to_3x3() @ pb.matrix.to_3x3().col[1]).normalized()
                    to = (target - ev.matrix_world @ pb.head).normalized()
                    angles[side].append(math.degrees(math.acos(max(-1.0, min(1.0, fwd.dot(to))))))
        if angles["L"]:
            print(f"    GAZE {name} person {p['n']} {p['c']['who']}: eye to target, mean/worst "
                  f"L {sum(angles['L']) / len(angles['L']):.1f}/{max(angles['L']):.1f}  "
                  f"R {sum(angles['R']) / len(angles['R']):.1f}/{max(angles['R']):.1f} deg over {len(angles['L'])} frames")


def drop_set_extras(st):
    """Remove the pixel people the scene builder put in its set (guards, queues, walkers, students).

    A beat with "extras": "none" shows only its own cast, so a 3D film never mixes in a 2D sprite. The
    removed figures and their shadow blots leave the scene before the cast is placed."""
    import characters
    gone = []
    for ob in list(characters.ACTORS):
        if ob.name not in bpy.data.objects:
            continue
        shadow = bpy.data.objects.get(ob.get("shadow", ""))
        if shadow is not None:
            bpy.data.objects.remove(shadow, do_unlink=True)
        gone.append(ob.name)
        bpy.data.objects.remove(ob, do_unlink=True)
    characters.ACTORS.clear()
    if gone:
        print(f"EXTRAS_DROPPED {len(gone)} {', '.join(gone)}", flush=True)


def build_beat(name, spec, seconds, words, forced=(), plan_beat=None, mode="render", profile=None):
    """forced: [(start_seconds, anchor)] — the shot running then becomes a close-up on that anchor.
    `plan_beat` is the beat's video-system render plan (tools/blender/video_system_apply.py):
    with one, the palette, fonts, sizes, effective cut, camera move and grade all come from
    the spec; without one the beat builds exactly as before. What was applied is left on
    `st.video_system`, so main() can write the sidecar the render-spec gate reads.
    `profile` is the resolved render profile (workflow/render_profiles.py): its
    resolution, ray tracing and grade are the draft's speed levers; None is the
    full profile as before."""
    import characters
    import human3d
    BEAT["name"] = name
    human3d.reset()   # each beat starts a new scene; the cached templates belonged to the last one
    characters.ACTORS.clear()
    characters.EVENTS.clear()
    applied = {"mode": mode, "governed_travels": []}
    eff = dict(spec)
    if plan_beat is not None and not spec.get("shots"):
        # the system's per-beat cut drives the shot plan: beat-01 is a transform beat in the
        # system and names no cut in its storyboard entry, so the storyboard alone would
        # have rendered it as one long travel
        eff["cut"] = plan_beat["cut"]
        applied["cut_applied"] = plan_beat["cut"]
    else:
        applied["cut_applied"] = spec.get("cut") or ("explicit" if spec.get("shots") else "travel")
    applied["camera_move_applied"] = (plan_beat or {}).get("camera_move")
    if plan_beat is not None:
        vsa.apply_look(plan_beat)
    frames = look.open_set(seconds, res=(profile or {}).get("resolution"),
                           raytracing=(profile or {}).get("raytracing", True),
                           fast_gi=(profile or {}).get("fast_gi", True),
                           **(vsa.open_set_kwargs(plan_beat) if plan_beat is not None else {}))
    scene = scenes.SCENES[spec["scene"]](spec.get("params") or {}, seconds)
    # Actions first: a close-up on a moving anchor (the server drawer) must
    # aim where the anchor is when the shot runs, not where it rested before
    # the action was keyframed.
    overrides = {a["name"]: a for a in spec.get("actions", [])}
    for action, (fn, at, span) in scene.actions.items():
        t0 = when(overrides.get(action, {}).get("at"), seconds, words, default=at * seconds)
        t0 = max(0.0, min(t0, seconds - span))
        fn(t0, t0 + span)
    fit_views_to_canvas(scene)
    plan = plan_shots(scene, eff, seconds, words)
    plan = apply_forced(plan, forced, seconds)
    for i, shot in enumerate(plan):
        shot["end"] = plan[i + 1]["start"] if i + 1 < len(plan) else seconds
    shots, previous = [], None
    for i, shot in enumerate(plan):
        entry, previous = view_to_shot(scene, shot, i, previous, plan_beat, applied)
        shots.append(entry)
    # Round 2: the storyboard declares the layered environment per beat;
    # absent means the studio default, null a deliberate void (look.shoot).
    environment = spec["environment"] if "environment" in spec else "studio"
    st = look.shoot(shots, lens=scene.lens, floor_z=scene.floor_z, floor_grid=scene.floor_grid, gain=scene.gain,
                    lighting=getattr(scene, "lighting", "studio"), environment=environment)
    applied["environment"] = environment
    applied["cast_roles"] = [c["role"] for c in spec.get("cast") or [] if c.get("role")]
    st.offscreen = []

    if spec.get("extras", "pixel") == "none":
        drop_set_extras(st)
    place_cast(st, scene, plan, spec, seconds, words)
    colours = vsa.light_colours(plan_beat) if plan_beat is not None else None
    if PLACED:
        light_people(seconds, colours)
    # the grade is the look, not a reward for having people: it used to run only inside
    # `if PLACED`, so a beat with no cast rendered with no grade at all
    view_transform, look_name = (plan_beat["grade_mapped"] if plan_beat is not None
                                else ("AgX", "AgX - Medium High Contrast"))
    film_finish(view_transform, look_name, people=bool(PLACED),
                grade=(profile or {}).get("grade", "full"))
    characters.finish_actors(st.cam)

    bounds = [(s["start"], plan[i + 1]["start"] if i + 1 < len(plan) else seconds) for i, s in enumerate(plan)]
    label_font = (plan_beat or {}).get("element_fonts", {}).get("label")
    label_size = (plan_beat or {}).get("label_size") or 0.052
    settle = (plan_beat or {}).get("timing", {}).get("settle")
    for label in spec.get("labels", []):
        start = when(label.get("at"), seconds, words, default=0.3 * seconds)
        end = next((e for s, e in bounds if s <= start < e), seconds)
        until = when(label.get("until"), seconds, words, default=end if end < seconds else None)
        pin = scene.pins.get(label["anchor"])
        if pin is None:
            st.problems.append(f"label '{label['text']}': scene '{spec['scene']}' has no anchor '{label['anchor']}'")
            continue
        if look.auto_tag(st, label["text"], pin, start=start, until=until, size=label_size,
                         font=label_font, settle=settle) is None and "off screen" in st.problems[-1]:
            st.offscreen.append((start, label["anchor"]))

    hud_font = (plan_beat or {}).get("element_fonts", {}).get("lower_third")
    hud_size = (plan_beat or {}).get("hud_size") or 0.05
    for h in spec.get("hud", []):
        look.hud_text(st, h["text"], tuple(h["screen"]), size=h.get("size", hud_size),
                      start=when(h.get("at"), seconds, words, default=0.0),
                      until=when(h.get("until"), seconds, words, default=None), font=hud_font, **ink(h))
        look.reserve(st, (h["screen"][0] - 0.18, h["screen"][1] - 0.06, h["screen"][0] + 0.18, h["screen"][1] + 0.06),
                     1, frames)
    c = spec.get("counter")
    if c:
        # count-up tied to the number's word (Keyframes): start is a word:
        # anchor, the count runs 0.5-0.8s ease-out and the final value holds
        # until `until`; the old exp/smoothstep counters keep their span.
        t0 = when(c.get("start"), seconds, words, default=0.0)
        if c.get("curve") == "count_up":
            t1 = t0 + float(c.get("duration") or move_presets.preset("count_up")["enter_s"])
        else:
            t1 = when(c.get("end"), seconds, words, default=seconds)
        text = look.hud_text(st, c["template"].format(int(c["from"])), tuple(c["screen"]),
                             size=c.get("size", 0.07), start=t0,
                             until=when(c.get("until"), seconds, words, default=None),
                             font=(plan_beat or {}).get("element_fonts", {}).get("title"), **ink(c))
        if c.get("curve") == "exp":
            value = lambda t: c["from"] * (c["to"] / c["from"]) ** t
        elif c.get("curve") == "count_up":
            value = lambda t: move_presets.count_up_value(t * (t1 - t0), t1 - t0,
                                                          c["from"], c["to"])
        else:
            value = lambda t: c["from"] + (c["to"] - c["from"]) * t * t * (3 - 2 * t)
        look.counter(text, t0, t1, value, c["template"])
        look.reserve(st, (c["screen"][0] - 0.2, c["screen"][1] - 0.07, c["screen"][0] + 0.2, c["screen"][1] + 0.07),
                     1, frames)
    st.problems += cut_text(st, bounds, ["to" in s for s in plan])
    st.problems += speed_report(shots, bounds, scene.lens)
    st.scene_set = scene
    st.video_system = {"plan_beat": plan_beat, "applied": applied}
    return st


def camera_signature(st):
    """The camera's position and aim at every 10th frame, rounded: equal signatures, equal shots."""
    scene = bpy.context.scene
    out = []
    for frame in range(1, st.frames + 1, 10):
        scene.frame_set(frame)
        m = st.cam.matrix_world
        out.append([round(v, 3) for v in (*m.translation, *m.to_euler())])
    scene.frame_set(1)
    return out


def cut_text(st, bounds, travels=None, margin=0.005):
    """Text the frame edge cuts through, shot by shot: a text object some of whose corners are on
    screen and some off. A word wholly off screen is not shown and is fine; half a title is what a
    viewer reads as a mistake ("Why does my c"). A held shot is read at its middle; a camera move
    at three points, and only text cut at two of them counts (a move passes over things). Text a
    scene marks `cut_ok` (typed answer pieces, tokens in a row, decoration) is not read."""
    from bpy_extras.object_utils import world_to_camera_view
    scene = bpy.context.scene
    texts = [ob for ob in scene.objects if ob.type == "FONT" and not ob.get("cut_ok")]
    travels = travels or [False] * len(bounds)
    problems = []

    def cut_at(frame):
        scene.frame_set(max(1, frame))
        bpy.context.view_layer.update()
        found = set()
        for ob in texts:
            if ob.hide_render or not ob.data.body.strip():
                continue
            seen = [world_to_camera_view(scene, st.cam, ob.matrix_world @ Vector(c)) for c in ob.bound_box]
            if any(p.z <= 0 for p in seen):
                continue
            inside = [margin <= p.x <= 1 - margin and margin <= p.y <= 1 - margin for p in seen]
            if any(inside) and not all(inside):
                found.add(ob.data.body.strip())
        return found

    for k, ((s, e), moving) in enumerate(zip(bounds, travels)):
        if moving:
            seen = [cut_at(round((s + (e - s) * q) * FPS)) for q in (0.25, 0.5, 0.75)]
            cut = sorted(t for t in set().union(*seen) if sum(t in x for x in seen) >= 2)
        else:
            cut = sorted(cut_at(round((s + e) / 2 * FPS)))
        if cut:
            shown = ", ".join(f"'{t[:24]}'" for t in cut[:3]) + (f" and {len(cut) - 3} more" if len(cut) > 3 else "")
            problems.append(f"shot {k + 1} ({s:.1f}-{e:.1f}s): the frame edge cuts through text {shown}")
    scene.frame_set(1)
    return problems


def build_beat_framed(name, spec, seconds, words, plan_beat=None, mode="render", profile=None):
    """Build a beat; where a label's anchor is off screen in its shot, cut to a close-up on it
    and build again (twice at most). Whatever still fails is left in `st.problems`."""
    forced = []
    for _ in range(3):
        st = build_beat(name, spec, seconds, words, forced, plan_beat, mode, profile)
        fresh = [f for f in st.offscreen if f not in forced]
        if not fresh:
            return st
        forced += fresh
    return st


def dump_catalog(path):
    """Build every scene with default parameters and write what it offers: the ground truth the
    data catalog (workflow/scenes.json) is compared with."""
    catalog_path = PROJECT_ROOT / "workflow" / "scenes.json"
    declared = json.loads(catalog_path.read_text(encoding="utf-8"))["scenes"] if catalog_path.exists() else {}
    out = {}
    for name, fn in scenes.SCENES.items():
        found = {"views": [], "anchors": set(), "actions": set()}
        for params in declared.get(name, {}).get("examples") or [{}]:
            look.open_set(6)
            s = fn(dict(params), 6)
            found["views"] += [v for v in s.views if v not in found["views"]]
            found["anchors"] |= set(s.pins)
            found["actions"] |= set(s.actions)
        out[name] = {"views": found["views"], "anchors": sorted(found["anchors"]), "actions": sorted(found["actions"])}
    Path(path).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"catalog of {len(out)} scenes -> {path}")


def configure_video(scene, out_path, taa_samples=24):
    scene.eevee.taa_render_samples = taa_samples
    if os.environ.get("SEMMELWEIS_720"):
        # the 2-minute 3D test renders at 720p; the episode itself stays at its own resolution
        scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1280, 720, 100
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.audio_codec = "NONE"
    scene.render.filepath = str(out_path)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=Path)
    ap.add_argument("--catalog", type=Path, help="write the scene catalog the code offers and exit")
    ap.add_argument("--beat", action="append")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--still", type=float, action="append")
    ap.add_argument("--check", action="store_true", help="build each beat and write its framing report, render nothing")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--video-system", type=Path, default=None,
                    help="the generated video-system spec to render with (strict: a missing or "
                         "stale spec refuses the render; default: <episode>/video-system-spec.json)")
    ap.add_argument("--allow-stale-spec", action="store_true",
                    help="with --video-system: render from a stale spec anyway, with a loud warning")
    ap.add_argument("--no-video-system", action="store_true",
                    help="render the old look with no spec (the sidecar records this as legacy)")
    ap.add_argument("--profile", choices=sorted(render_profiles.PROFILES), default="full",
                    help="render profile (workflow/render_profiles.py): full is the contract "
                         "render, draft is the fast preview (1280x720, lite grade, no ray "
                         "tracing) — the draft is not gate-eligible, see the sidecar")
    ap.add_argument("--grade", choices=render_profiles.GRADES, default=None,
                    help="override the profile's grade: full, lite or off (a probe knob; "
                         "the draft profile already uses lite)")
    ap.add_argument("--taa", type=int, default=None,
                    help="override the profile's Eevee TAA samples (a probe knob)")
    ap.add_argument("--no-raytracing", action="store_true",
                    help="override the profile: no screen-space ray tracing (a probe knob)")
    ap.add_argument("--frames", type=int, default=None,
                    help="render only the first N frames (a probe knob: measure the "
                         "per-frame cost without paying for the whole beat)")
    ap.add_argument("--lang", choices=["el", "en"], default="en",
                    help="language variant to render (default en: storyboard-en.json, "
                         "shot_lengths-en.json, word_timing-en.json, renders/3d-en/)")
    args = ap.parse_args(argv)

    # The effective profile: the named profile, with the probe knobs applied.
    # Resolved here, once, so the build, the grade, the samples and the sidecar
    # all read the same profile instead of each re-deriving it.
    overrides = {}
    if args.grade is not None:
        overrides["grade"] = args.grade
    if args.taa is not None:
        overrides["taa_samples"] = args.taa
    if args.no_raytracing:
        overrides["raytracing"] = False
    try:
        effective = render_profiles.resolve_profile(args.profile, overrides)
    except ValueError as exc:
        raise SystemExit(str(exc))
    if args.frames is not None and args.frames < 1:
        raise SystemExit("--frames must render at least one frame")

    if args.catalog:
        dump_catalog(args.catalog)
        return
    episode = args.episode if args.episode.is_absolute() else PROJECT_ROOT / args.episode
    HUMAN3D["dir"] = episode / "human3d"
    board = json.loads(storyboard_path(episode, args.lang).read_text(encoding="utf-8"))["beats"]
    lengths = json.loads(shot_lengths_path(episode, args.lang).read_text(encoding="utf-8"))
    timing_path = word_timing_path(episode, args.lang)
    timing = json.loads(timing_path.read_text(encoding="utf-8")) if timing_path.exists() else {}
    mouth_path = mouth_timing_path(episode, args.lang)
    MOUTHS.update(json.loads(mouth_path.read_text(encoding="utf-8")) if mouth_path.exists() else {})
    cast_path = episode / "script" / "cast.json"
    cast = json.loads(cast_path.read_text(encoding="utf-8")) if cast_path.exists() else None

    sys.path.insert(0, str(PROJECT_ROOT))
    from workflow import storyboard as validator
    advice = []
    refused = validator.validate({"beats": board}, validator.load_catalog(), lengths, cast=cast, warnings=advice)
    for line in advice:
        print(f"    ADVICE {line}")
    if refused:
        raise SystemExit("storyboard refused before any scene was built:\n  " + ("\n  ").join(refused))

    # The video system, resolved after the storyboard is known valid: a spec complaint
    # must never mask a storyboard refusal, and a storyboard refusal must never be
    # blamed on the spec. --video-system is strict; with no flag at all the builder
    # warns and renders the old look, so a direct invocation on an episode that never
    # generated a spec (the model-library stills, a synthetic fixture) does not break.
    render_plan = None
    if args.no_video_system:
        print("VIDEO SYSTEM: --no-video-system: rendering the old look with no spec. "
              "The sidecar records this as legacy and the render-spec gate will flag it.")
    else:
        try:
            render_plan = vsa.check_spec(episode, contract_canvas=kit.STYLE["canvas"],
                                         spec_path=args.video_system, lang=args.lang)
        except vsa.SpecError as exc:
            if args.video_system is None and not vsa.spec_path_for(episode, args.lang).is_file():
                print(f"VIDEO SYSTEM: no spec for this episode; rendering the old look.\n"
                      f"  Generate one: python tools/video_system.py --episode {episode} --out\n"
                      f"  or pass --no-video-system to silence this.")
            elif args.allow_stale_spec:
                print(f"VIDEO SYSTEM WARNING: rendering from a stale spec "
                      f"(--allow-stale-spec):\n  {exc}", file=sys.stderr)
                render_plan = vsa.check_spec(episode, contract_canvas=kit.STYLE["canvas"],
                                             spec_path=args.video_system, strict=False,
                                             lang=args.lang)
            else:
                raise SystemExit(f"video-system refused: {exc}")

    def sidecar(name, st):
        """The record of what the render actually applied, beside the render: the
        evidence the render-spec gate checks, instead of trusting that a spec file
        exists. A legacy render records that it is one. The profile and the
        canvas actually rendered at are recorded too: the spec's canvas is the
        contract's, and a draft render at 1280x720 would otherwise claim the
        contract canvas — the gate reads the profile to tell a preview from a
        master, instead of failing it on a dozen mismatched fields."""
        if render_plan is None:
            record = vsa.legacy_record(lang=args.lang)
        else:
            plan_beat = render_plan["beats"].get(name) if render_plan else None
            if plan_beat is None:
                record = {"mode": "render", "beat": name, "legacy": False,
                          "error": "this beat has no entry in the video-system spec; the render "
                                   "was built without a look for it"}
            else:
                applied = (st.video_system or {}).get("applied", {}) if st is not None else {}
                record = vsa.apply_record(render_plan, plan_beat, applied)
        record["profile"] = effective["name"]
        scene = bpy.context.scene
        record["canvas"] = {"width": scene.render.resolution_x,
                            "height": scene.render.resolution_y,
                            "fps": scene.render.fps}
        return record

    names = args.beat or [n for n in board if n in lengths]
    unknown = [n for n in names if n not in board]
    if unknown:
        raise SystemExit(f"not in storyboard: {', '.join(unknown)}")
    out_dir = args.out or render_dir(episode, "3d", kit.STYLE, args.lang)
    if not out_dir.is_absolute():
        out_dir = PROJECT_ROOT / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    for idx, name in enumerate(names):
        seconds = lengths[name]
        t0 = time.time()
        plan_beat = (render_plan or {}).get("beats", {}).get(name)
        if args.still:
            st = build_beat_framed(name, board[name], seconds, timing.get(name, []), plan_beat, "still",
                                   profile=effective)
            bpy.context.scene.render.resolution_percentage = 100 if os.environ.get("STORYLOOM_STILL_FULL") else 50
            if os.environ.get("STORYLOOM_CYCLES_STILLS"):
                # a machine without a GPU (the cloud checks): Cycles on the CPU, a few samples, denoised
                sc = bpy.context.scene
                sc.render.engine = "CYCLES"
                sc.cycles.device = "CPU"
                sc.cycles.samples = int(os.environ["STORYLOOM_CYCLES_STILLS"])
                sc.cycles.use_denoising = True
            for frac in args.still:
                frame = max(1, round(frac * seconds * FPS))
                t_still = time.time()
                kit.common.render_still(frame, out_dir / f"{name}-{round(frac * 100):03d}.png", samples=16)
                print(f"    STILL {name} frame {frame}: {time.time() - t_still:.1f}s "
                      f"({bpy.context.scene.render.engine})", flush=True)
            for line in st.problems:
                print(f"    FRAMING {name}: {line}")
            (out_dir / f"{name}.video-system.json").write_text(
                json.dumps(sidecar(name, st), indent=1), encoding="utf-8")
            print(f"  [{idx + 1}/{len(names)}] {name} stills in {time.time() - t0:.1f}s")
            continue
        if args.check:
            st = build_beat_framed(name, board[name], seconds, timing.get(name, []), plan_beat, "check",
                                   profile=effective)
            (out_dir / f"{name}.framing.json").write_text(json.dumps(st.problems, indent=0), encoding="utf-8")
            # what the camera does, so a code change can be checked for which renders it makes stale
            (out_dir / f"{name}.camera.json").write_text(json.dumps(camera_signature(st)), encoding="utf-8")
            for line in st.problems:
                print(f"    FRAMING {name}: {line}")
            wrist_report(name, seconds)
            foot_report(name, seconds)
            gaze_report(name)
            print(f"  [{idx + 1}/{len(names)}] {name} checked in {time.time() - t0:.1f}s")
            continue
        out_path = out_dir / f"{name}.mp4"
        if out_path.exists() and out_path.stat().st_size > 0 and not args.force:
            print(f"  [{idx + 1}/{len(names)}] {name} already rendered, skipping")
            continue
        print(f"  [{idx + 1}/{len(names)}] {name} ({seconds}s = {seconds * FPS} frames, "
              f"profile {effective['name']})...")
        st = build_beat_framed(name, board[name], seconds, timing.get(name, []), plan_beat, "render",
                               profile=effective)
        for line in st.problems:
            print(f"    FRAMING {name}: {line}")
        # beside the render, so QC can report it without re-building the scene
        (out_dir / f"{name}.framing.json").write_text(json.dumps(st.problems, indent=0), encoding="utf-8")
        configure_video(bpy.context.scene, out_path, taa_samples=effective["taa_samples"])
        if args.frames is not None:
            # a probe: only the first N frames, so the per-frame cost is measured
            # without paying for the whole beat
            bpy.context.scene.frame_end = min(args.frames, bpy.context.scene.frame_end)
            print(f"    probe: rendering the first {args.frames} frames only")
        bpy.ops.render.render(animation=True)
        # the mid still the rollout QC reads: nothing ever wrote it, so that stage could
        # not pass — one frame at 16 samples beside a render of hundreds
        mid_frame = max(1, round(seconds * FPS / 2))
        if args.frames is None or mid_frame <= args.frames:
            kit.common.render_still(mid_frame, out_dir / f"{name}-mid.png", samples=16)
            print(f"    mid still {name}-mid.png (frame {mid_frame})")
        # after the render, not before it: the sidecar claims what the render applied,
        # and a render that dies halfway must not leave one behind
        (out_dir / f"{name}.video-system.json").write_text(
            json.dumps(sidecar(name, st), indent=1), encoding="utf-8")
        print(f"    done in {time.time() - t0:.1f}s")
    print(f"{len(names)} beats -> {out_dir}")


if __name__ == "__main__":
    main()
