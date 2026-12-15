"""Apply a generated video-system spec to the Blender storyboard/render path.

    python tools/blender/video_system_apply.py --episode work/canada-ai-cyber --print
    python tools/blender/video_system_apply.py --episode work/canada-ai-cyber --check

This is the wiring the video system was missing: until now `tools/video_system.py`
generated a spec that no builder ever read, so a beat rendered identically with or
without it (beat-01, old 26 s vs new 29 s, same document/card scene). The render path
now reads the spec:

  * the palette becomes the look: warm/cool light colours, the pill ink and plate, the
    HUD ink, the tone the set is built in — converted from the spec's hex to the linear
    RGB Blender takes, instead of the three different golds the code used to carry
    (look.WARM, kit.ACCENT from workflow/style.json, the spec's accent);
  * the fonts become the text faces: labels in the bold face, HUD in the regular face,
    counters in the display face, instead of one Inter-SemiBold for everything;
  * the element sizes become the label and HUD sizes (fractions of the frame height);
  * the camera move becomes a camera_plan move, governed by the system's
    degrees-per-second cap as well as the pan limit;
  * the effective cut (the system's per-beat override wins over the storyboard) drives
    the shot plan for beats that name no shots of their own;
  * the grade names the film finish (AgX, Medium High Contrast); a grade the finish
    does not know is refused here, not silently rendered as another one.

The module is split in two on purpose. Everything above the `bpy` line is plain Python
and runs on this machine: `render_plan` resolves a spec into concrete per-beat render
parameters, `--print` shows them per beat so the wiring can be verified without Blender,
and `--check` refuses a missing or stale spec. The `apply_*` functions at the bottom
need Blender and are called by tools/blender/storyboard_beats.py while a beat builds;
they record what was actually applied, and the builder writes that record beside the
render as `<beat>.video-system.json` — the evidence tools/qc_render_spec.py gates on.

Strictness: a spec is fresh only when its digests match the storyboard and system file
on disk and its canvas matches the contract canvas. A missing or stale spec refuses the
render (storyboard_beats.py --video-system-strict, the default when a spec is given);
`--allow-stale-spec` downgrades that to a loud warning, and rendering with no spec at
all (`--no-video-system`) is an explicit opt-out that the sidecar records as legacy, so
the QC gate can flag it. Nothing here renders the old look quietly.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import video_system as vs  # noqa: E402

SPEC_FILENAME = vs.SPEC_FILENAME

# System camera move -> camera_plan move (tools/blender/models/camera_plan.py). "quick-cuts"
# is not a camera move at all: it is the cut, and it reaches the render through the shot
# plan (default_shots), not through the camera.
MOVE_TO_PLAN = {"slow-linear-drift": "drift", "hold-with-drift": "drift", "quick-cuts": None,
                "lock": "lock", "push": "push", "pull": "pull", "drift": "drift"}

# Grade prose -> the film finish it names. The finish only knows these; a system that
# names another grade is refused at plan time, so a look is never silently rendered as
# a different one.
GRADES = {"AgX Medium High Contrast": ("AgX", "AgX - Medium High Contrast")}

# The title element belongs to the card/assembler layer, not to the Blender beat: there
# is no title object in the builder, and its size is recorded here rather than forced
# onto a HUD line it was never meant for.
TITLE_APPLIES_TO = "card/assembler layer (no title object in the Blender beat)"


class SpecError(Exception):
    """A spec that cannot drive a render: missing, stale, or naming something unrenderable."""


def load_spec_file(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def spec_path_for(episode, lang="en"):
    return vs.spec_path_for(episode, lang)


def resolve_font(path):
    """The spec's font path, resolved against the repo root; None when the file is not there."""
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = ROOT / candidate
    return candidate if candidate.is_file() else None


def grade_of(spec_beat):
    """(view_transform, look) for the grade a beat's spec names; refused when unknown."""
    grade = (spec_beat or {}).get("grade") or ""
    for known, mapped in GRADES.items():
        if known.lower() in grade.lower():
            return mapped
    raise SpecError(f"grade {grade!r} is not one the film finish knows "
                    f"({sorted(GRADES)}); name one of those, or teach the finish the new grade")


def beat_plan(name, beat_spec, board_beat, fps=None):
    """The concrete render parameters for one beat: what the builder will apply, in numbers."""
    fonts = {}
    missing_fonts = []
    for role, path in (beat_spec.get("fonts") or {}).items():
        resolved = resolve_font(path) if path else None
        if resolved is None:
            missing_fonts.append((role, path))
        fonts[role] = str(resolved).replace("\\", "/") if resolved else path
    element_fonts = {}
    for role, key in (("title", "display"), ("card", "bold"), ("lower_third", "regular"),
                      ("label", "bold")):
        element_fonts[role] = fonts.get(key)
    palette = {k: v for k, v in (beat_spec.get("colours") or {}).items() if v}
    linear = {k: vs.hex_to_linear_rgb(v) for k, v in palette.items()}
    warm = palette.get("warm") or palette.get("accent")
    cool = palette.get("cool")
    sizes = beat_spec.get("element_sizes") or {}
    timing = beat_spec.get("timing") or {}
    seconds = beat_spec.get("seconds")
    plan = {
        "beat": name,
        "scene": beat_spec.get("scene"),
        "cut": beat_spec.get("cut"),
        "seconds": seconds,
        "frames": int(round(seconds * (fps or 30))) if seconds else None,
        "fps": fps,
        "look": beat_spec.get("look"),
        "grade": beat_spec.get("grade"),
        "grade_mapped": grade_of(beat_spec),
        "fonts": fonts,
        "element_fonts": element_fonts,
        "missing_fonts": missing_fonts,
        "palette": palette,
        "palette_linear": {k: [round(v, 4) for v in rgb] for k, rgb in linear.items()},
        "warm_linear": [round(v, 4) for v in vs.hex_to_linear_rgb(warm)] if warm else None,
        "cool_linear": [round(v, 4) for v in vs.hex_to_linear_rgb(cool)] if cool else None,
        "label_size": sizes.get("label"),
        "hud_size": sizes.get("lower_third"),
        "title_size": sizes.get("title"),
        "title_applies_to": TITLE_APPLIES_TO,
        "camera_move_system": (beat_spec.get("moves") or {}).get("camera"),
        "camera_move": MOVE_TO_PLAN.get((beat_spec.get("moves") or {}).get("camera")),
        "camera_max_deg_per_second": timing.get("camera_max_deg_per_second"),
        "timing": {k: timing.get(k) for k in
                   ("ease_in", "ease_out", "settle", "title_in_seconds", "label_in_seconds",
                    "card_build_stagger_seconds", "transition_seconds")},
        "moves": beat_spec.get("moves") or {},
        "card_sweep": beat_spec.get("card_sweep"),
        "note": beat_spec.get("note"),
        "has_explicit_shots": bool((board_beat or {}).get("shots")),
    }
    return plan


def render_plan(episode, board=None, lengths=None, spec=None, system=None, spec_path=None,
                strict=True, lang="en"):
    """-> {"beats": {name: beat_plan}, ...} for the episode, from its generated spec.

    Raises SpecError when the spec is missing or stale, when a beat's grade is unknown,
    or when a font the spec names is not on disk: a render driven by this plan never
    guesses at a look. `strict=False` (the --allow-stale-spec path) plans from the stale
    spec anyway, after printing the reasons: the render is visibly out of date rather
    than silently so."""
    episode = Path(episode)
    board, lengths = (board, lengths) if board is not None else vs.load_board(episode, lang)
    system_path = None
    if system is None:
        system, system_path = vs.resolve_system(episode)
    if spec is None:
        path = Path(spec_path) if spec_path else spec_path_for(episode, lang)
        if not path.is_file():
            raise SpecError(f"no video-system spec at {path}; generate it first:\n"
                            f"  python tools/video_system.py --episode {episode} --out")
        spec = load_spec_file(path)
    if system_path is not None:
        try:
            system_file = str(system_path.relative_to(ROOT))
        except ValueError:
            system_file = str(system_path)
    else:
        system_file = None
    reasons = vs.spec_freshness(spec, board, system, episode=episode.name,
                                system_file=system_file)
    if reasons:
        if strict:
            raise SpecError("the video-system spec is stale:\n  " + "\n  ".join(reasons) +
                            "\nregenerate it:\n  python tools/video_system.py --episode "
                            f"{episode} --out")
        print("VIDEO SYSTEM WARNING: rendering from a stale spec:\n  " + "\n  ".join(reasons),
              file=sys.stderr)
    canvas = (spec.get("canvas") or {})
    plans = {}
    for name, beat in (spec.get("beats") or {}).items():
        plans[name] = beat_plan(name, beat, (board.get("beats") or {}).get(name) or {},
                                fps=canvas.get("fps"))
    missing = [(p["beat"], role, path) for p in plans.values()
               for role, path in p["missing_fonts"]]
    if missing:
        raise SpecError("video-system fonts missing on disk: " +
                        ", ".join(f"{b} {r} {p}" for b, r, p in missing))
    return {"episode": episode.name,
            "lang": lang,
            "system": spec.get("system"),
            "system_file": spec.get("system_file"),
            "system_sha1": spec.get("system_sha1"),
            "storyboard_sha1": spec.get("storyboard_sha1"),
            "canvas": canvas,
            "beats": plans}


def check_spec(episode, contract_canvas=None, spec_path=None, strict=True, lang="en"):
    """-> the render plan, or raises SpecError. `contract_canvas` (workflow/style.json) is
    the canvas the render actually uses: a spec for another canvas is stale by definition,
    however fresh its digests are. In lax mode a canvas mismatch is a warning, like any
    other staleness."""
    plan = render_plan(episode, spec_path=spec_path, strict=strict, lang=lang)
    if contract_canvas is not None:
        canvas = plan.get("canvas") or {}
        mismatch = [k for k in ("width", "height", "fps")
                    if canvas.get(k) is not None and contract_canvas.get(k) is not None
                    and canvas[k] != contract_canvas[k]]
        if mismatch:
            message = (f"the spec renders at {canvas.get('width')}x{canvas.get('height')}@"
                       f"{canvas.get('fps')}, the contract canvas is "
                       f"{contract_canvas.get('width')}x{contract_canvas.get('height')}@"
                       f"{contract_canvas.get('fps')}; regenerate the spec")
            if strict:
                raise SpecError(message)
            print(f"VIDEO SYSTEM WARNING: {message}", file=sys.stderr)
    return plan


def print_plan(plan, out=None):
    """The dry run: per beat, exactly what look, font, palette, motion and camera the
    render will apply. No Blender, no files written — the table is the verification."""
    lines = [f"video-system render plan: {plan['episode']} (system {plan['system']}, "
             f"{plan['system_file']})",
             f"canvas {plan['canvas'].get('width')}x{plan['canvas'].get('height')}@"
             f"{plan['canvas'].get('fps')}  storyboard {str(plan['storyboard_sha1'])[:12]}  "
             f"system {str(plan['system_sha1'])[:12]}",
             ""]
    for name in sorted(plan["beats"]):
        p = plan["beats"][name]
        palette = ", ".join(f"{k} {v}" for k, v in p["palette"].items())
        lines.append(f"{name}  {p['scene']}  {p['cut']}  {p['seconds']}s"
                     + (f" ({p['frames']} frames)" if p["frames"] else ""))
        lines.append(f"  look {p['look']} / {p['grade_mapped'][0]} {p['grade_mapped'][1]}")
        lines.append(f"  fonts display {Path(p['fonts'].get('display') or '').name}  "
                     f"bold {Path(p['fonts'].get('bold') or '').name}  "
                     f"regular {Path(p['fonts'].get('regular') or '').name}")
        lines.append(f"  palette {palette}")
        lines.append(f"  label {p['label_size']} of frame height  hud {p['hud_size']}  "
                     f"title {p['title_size']} ({p['title_applies_to']})")
        lines.append(f"  camera {p['camera_move_system']} -> {p['camera_move'] or '(cut-driven)'}"
                     f"  at most {p['camera_max_deg_per_second']} deg/s"
                     f"  titles {p['moves'].get('titles')}  cards {p['moves'].get('cards')}  "
                     f"transition {p['moves'].get('transition')}")
        lines.append(f"  timing ease {p['timing'].get('ease_in')}/{p['timing'].get('ease_out')} "
                     f"settle {p['timing'].get('settle')}  title in {p['timing'].get('title_in_seconds')}s"
                     f"  label in {p['timing'].get('label_in_seconds')}s")
        if p.get("note"):
            lines.append(f"  note: {p['note']}")
        if p["has_explicit_shots"]:
            lines.append("  explicit shots in the storyboard: the shot plan wins, the cut is advisory")
    text = "\n".join(lines) + "\n"
    if out is not None:
        Path(out).write_text(text, encoding="utf-8")
    return text


# ---------------------------------------------------------------------------
# Blender side: called by tools/blender/storyboard_beats.py while a beat builds.
# `import bpy` lives inside the functions, so the plan above stays importable and
# testable on a machine with no Blender.
# ---------------------------------------------------------------------------

def apply_look(plan_beat):
    """Set the look's colours from the beat's palette: the warm/cool the lights and pills
    use, and the accent the set glows with. Called before look.open_set builds anything;
    the set's tone itself goes through open_set_kwargs, because open_set resets it."""
    import look  # noqa: E402  (tools/blender/models, on sys.path inside Blender)
    import kit  # noqa: E402
    warm = plan_beat.get("warm_linear")
    cool = plan_beat.get("cool_linear")
    if warm is not None:
        look.WARM = tuple(warm)
    if cool is not None:
        look.COOL = tuple(cool)
    accent = (plan_beat.get("palette_linear") or {}).get("accent")
    if accent is not None:
        kit.ACCENT = tuple(accent)


def open_set_kwargs(plan_beat):
    """Keyword arguments for look.open_set, from the beat's palette: the set is built on
    the spec's paper (the off-white the parts sit on), with the look's own accent glow.
    A beat with no paper in its palette passes nothing and keeps the kit grey."""
    paper = (plan_beat.get("palette_linear") or {}).get("paper")
    if paper is None:
        return {}
    return {"tone": {"base": tuple(paper), "accent_glow": 0.55}}


def _lift(rgb, floor, scale):
    """A palette colour lifted toward white: a light, not a gel. The people rig was tuned
    against a soft peach key (1.0, 0.80, 0.62); the spec's warm lifted this way lands in
    that same register with the spec's hue, instead of gelling every face orange."""
    return tuple(round(floor + scale * c, 4) for c in rgb)


def light_colours(plan_beat):
    """(key, rim, fill) light colours for light_people, from the beat's palette.

    The key and rim are the warm note, the fill the cool one — the same warm/cool the
    look's pills use, so a person standing in the set is lit by the same system, lifted
    toward white so the light stays a light."""
    warm = plan_beat.get("warm_linear")
    cool = plan_beat.get("cool_linear")
    key = _lift(warm, 0.55, 0.45) if warm else (1.0, 0.80, 0.62)
    rim = _lift(warm, 0.45, 0.55) if warm else (1.0, 0.72, 0.45)
    fill = _lift(cool, 0.40, 0.60) if cool else (0.62, 0.74, 1.0)
    return key, rim, fill


def apply_record(plan, plan_beat, applied):
    """The sidecar record: what the render actually applied, for the QC gate to check
    against the spec. `applied` is what the builder collected while building the beat
    (governed travels, the cut the shot plan used, the grade the finish ran)."""
    return {
        "mode": applied.get("mode", "render"),
        "beat": plan_beat["beat"],
        "episode": plan["episode"],
        "lang": plan.get("lang", "en"),
        "system": plan["system"],
        "system_file": plan["system_file"],
        "system_sha1": plan["system_sha1"],
        "storyboard_sha1": plan["storyboard_sha1"],
        "canvas": plan["canvas"],
        "look": plan_beat["look"],
        "grade": plan_beat["grade_mapped"],
        "cut_applied": applied.get("cut_applied", plan_beat["cut"]),
        "camera_move_applied": applied.get("camera_move_applied", plan_beat["camera_move"]),
        "camera_max_deg_per_second": plan_beat["camera_max_deg_per_second"],
        "governed_travels": applied.get("governed_travels", []),
        "palette": plan_beat["palette"],
        "fonts": plan_beat["fonts"],
        "label_size": plan_beat["label_size"],
        "hud_size": plan_beat["hud_size"],
        "seconds": plan_beat["seconds"],
        "frames": plan_beat["frames"],
        "legacy": False,
    }


def legacy_record(plan_beat=None, lang="en"):
    """The sidecar for a render that explicitly opted out of the video system: the QC
    gate flags it, so opting out is visible rather than silent."""
    return {"mode": "render", "legacy": True, "lang": lang,
            "note": "rendered with --no-video-system: no spec was applied"}


def main(argv=None):
    # The plan table carries Greek notes; the default Windows console is cp1252,
    # and printing it there dies with UnicodeEncodeError. Same fix as the
    # rollout driver: reconfigure to UTF-8 before any print.
    from workflow import console as _console
    _console.ensure_utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--print", action="store_true", help="print the per-beat render plan, no Blender")
    ap.add_argument("--check", action="store_true", help="refuse when the spec is missing or stale")
    ap.add_argument("--out", type=Path, help="write the printed plan here as well")
    ap.add_argument("--lang", choices=["el", "en"], default="en",
                    help="language variant to plan for (default en: storyboard-en.json, "
                         "video-system-spec-en.json)")
    args = ap.parse_args(argv)
    episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
    try:
        plan = check_spec(episode, lang=args.lang)
    except (SpecError, OSError, ValueError) as exc:
        print(f"video-system: {exc}", file=sys.stderr)
        return 1
    if args.print or not args.check:
        print(print_plan(plan, args.out), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
