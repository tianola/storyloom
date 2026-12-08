"""A named video system, as code: look, fonts, colours, timing, every move per beat.

    python tools/video_system.py --episode work/canada-ai-cyber --check
    python tools/video_system.py --episode work/canada-ai-cyber --out <episode>/video-system-spec.json

The system file (workflow/video_system.json, or an episode file such as
workflow/video_system_canada_ai_cyber.json) names the look, the fonts, the palette (hex and
OKLCH), the timing and the motion per element and per cut. `generate_spec` turns a storyboard
into a concrete per-beat motion spec: each beat gets its look, font, colours, timing and moves,
resolved from its cut and from any per-beat override in the system file.

`lint` is a check that reports: a beat with no defined look, font, colour, timing or move is
named, and a system file missing a required section is refused. It never edits anything and it
is not wired into any QC gate, so it cannot loosen one.

This is an original Storyloom implementation of the public technique (wrap the output in a
named video system). It uses only the free stack already in the repo (Blender, ffmpeg, Python,
free fonts, OKLCH colours) and no paid library, model or template. See workflow/video_system.md.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DEFAULT_SYSTEM = ROOT / "workflow" / "video_system.json"

REQUIRED_SECTIONS = ("look", "fonts", "palette", "timing", "elements", "moves_by_cut")
REQUIRED_ELEMENTS = ("title", "card", "lower_third", "label", "transition", "camera")
REQUIRED_TIMING = ("ease_in", "ease_out", "settle", "title_in_seconds")
CUTS = ("travel", "montage", "steady")


def load_system(path=None):
    """The video system dict from `path` (default: workflow/video_system.json)."""
    path = Path(path) if path else DEFAULT_SYSTEM
    return json.loads(path.read_text(encoding="utf-8"))


def validate_system(system):
    """Errors for a system file that cannot define a beat: missing sections, elements or timing."""
    errors = []
    if not isinstance(system, dict):
        return ["the video system is not a JSON object"]
    for section in REQUIRED_SECTIONS:
        if section not in system:
            errors.append(f"video system: missing section '{section}'")
    elements = system.get("elements") or {}
    for name in REQUIRED_ELEMENTS:
        if name not in elements:
            errors.append(f"video system: missing element '{name}' in 'elements'")
        elif not (elements[name].get("move") or "").strip():
            errors.append(f"video system: element '{name}' names no move")
    timing = system.get("timing") or {}
    for key in REQUIRED_TIMING:
        if key not in timing:
            errors.append(f"video system: missing timing key '{key}'")
    palette = system.get("palette") or {}
    for name, entry in palette.items():
        if not isinstance(entry, dict) or not entry.get("hex"):
            errors.append(f"video system: palette '{name}' names no hex colour")
    moves = system.get("moves_by_cut") or {}
    for cut in CUTS:
        if cut not in moves:
            errors.append(f"video system: missing moves for cut '{cut}'")
    return errors


def system_prompt_text(system):
    """The compact system text the storyboard planner receives as context.

    One paragraph per section, with the names the planner must reuse: the look, the fonts, the
    palette, the timing and the move for each cut. Short on purpose: the full file stays on disk
    and this is only what a planning call needs to stay inside the system.
    """
    look = system.get("look", {})
    fonts = system.get("fonts", {})
    palette = system.get("palette", {})
    timing = system.get("timing", {})
    colours = ", ".join(f"{k} {v.get('hex', '')}" for k, v in palette.items())
    moves = []
    for cut, spec in (system.get("moves_by_cut") or {}).items():
        moves.append(f"{cut}: camera {spec.get('camera', '?')}, titles {spec.get('titles', '?')}, "
                     f"cards {spec.get('cards', '?')}")
    return "\n".join([
        f"VIDEO SYSTEM ({system.get('name', 'unnamed')}): {look.get('name', '')}. "
        f"Look: {look.get('grade', '')}. Rule: {look.get('rule', '')}",
        f"Fonts: display {fonts.get('display', '')}, bold {fonts.get('bold', '')}, "
        f"regular {fonts.get('regular', '')}. {fonts.get('rule', '')}",
        f"Palette (at most three colours in a shot): {colours}",
        f"Timing: ease in {timing.get('ease_in')}, ease out {timing.get('ease_out')}, "
        f"settle {timing.get('settle')}, title in {timing.get('title_in_seconds')} s, "
        f"card stagger {timing.get('card_build_stagger_seconds')} s, "
        f"camera at most {timing.get('camera_max_deg_per_second')} degrees a second. "
        f"{timing.get('rule', '')}",
        "Moves per cut: " + "; ".join(moves),
        "Every element grows from its origin and returns to it; nothing just appears. "
        "A card grows from the element it came from and shrinks back; a title fades in while "
        "rising, then settles; a label appears on the word that names it.",
    ])


def cut_of(beat):
    """The cut a beat is planned with: its declared cut, else the house default (travel)."""
    cut = (beat or {}).get("cut") or "travel"
    return cut if cut in CUTS else "travel"


def beat_spec(name, beat, system, seconds=None):
    """The concrete motion spec for one beat: look, font, colours, timing and moves."""
    override = (system.get("per_beat") or {}).get(name) or {}
    cut = override.get("cut") or cut_of(beat)
    moves = (system.get("moves_by_cut") or {}).get(cut, {})
    elements = system.get("elements") or {}
    spec = {
        "look": (system.get("look") or {}).get("name"),
        "fonts": {k: system.get("fonts", {}).get(k) for k in ("display", "bold", "regular")},
        "colours": {k: v.get("hex") for k, v in (system.get("palette") or {}).items()},
        "colours_oklch": {k: v.get("oklch") for k, v in (system.get("palette") or {}).items()
                          if v.get("oklch")},
        "timing": {k: system.get("timing", {}).get(k) for k in
                   ("ease_in", "ease_out", "settle", "title_in_seconds",
                    "card_build_stagger_seconds", "camera_max_deg_per_second", "transition_seconds")},
        "cut": cut,
        "moves": {
            "camera": moves.get("camera"),
            "titles": moves.get("titles") or elements.get("title", {}).get("move"),
            "cards": moves.get("cards") or elements.get("card", {}).get("move"),
            "lower_third": elements.get("lower_third", {}).get("move"),
            "label": elements.get("label", {}).get("move"),
            "transition": moves.get("transition") or elements.get("transition", {}).get("move"),
        },
        "scene": (beat or {}).get("scene"),
    }
    if seconds is not None:
        spec["seconds"] = seconds
    if override.get("note"):
        spec["note"] = override["note"]
    return spec


def generate_spec(board, system, lengths=None):
    """-> {"system": name, "beats": {name: beat_spec}} for every beat in the storyboard."""
    beats = board.get("beats") or {} if isinstance(board, dict) else {}
    lengths = lengths or {}
    return {"system": system.get("name"),
            "beats": {name: beat_spec(name, beat, system, lengths.get(name))
                      for name, beat in beats.items()}}


def lint_spec(spec):
    """Findings for a generated spec: a beat missing a look, font, colour, timing or move.

    Each finding is {"severity": "error", "beat": name, "field": field, "message": ...}.
    A spec that passes has no findings; the lint reports, it never rewrites the spec.
    """
    findings = []
    for name, beat in (spec.get("beats") or {}).items():
        if not beat.get("look"):
            findings.append({"severity": "error", "beat": name, "field": "look",
                             "message": f"beat '{name}' has no look defined"})
        fonts = beat.get("fonts") or {}
        if not any(fonts.values()):
            findings.append({"severity": "error", "beat": name, "field": "fonts",
                             "message": f"beat '{name}' has no font defined"})
        if not beat.get("colours"):
            findings.append({"severity": "error", "beat": name, "field": "colours",
                             "message": f"beat '{name}' has no colour defined"})
        timing = beat.get("timing") or {}
        if not any(v is not None for v in timing.values()):
            findings.append({"severity": "error", "beat": name, "field": "timing",
                             "message": f"beat '{name}' has no timing defined"})
        moves = beat.get("moves") or {}
        missing = [k for k, v in moves.items() if not v]
        for key in missing:
            findings.append({"severity": "error", "beat": name, "field": f"moves.{key}",
                             "message": f"beat '{name}' has no move defined for '{key}'"})
        if not beat.get("scene"):
            findings.append({"severity": "error", "beat": name, "field": "scene",
                             "message": f"beat '{name}' names no scene"})
    return findings


def lint_storyboard(board, system):
    """System errors plus spec findings for a storyboard: what the lint reports, in one list."""
    errors = [{"severity": "error", "beat": None, "field": "system", "message": e}
              for e in validate_system(system)]
    if errors:
        return errors
    spec = generate_spec(board, system)
    return lint_spec(spec)


def load_board(episode):
    episode = Path(episode)
    board = json.loads((episode / "storyboard.json").read_text(encoding="utf-8"))
    lengths_path = episode / "shot_lengths.json"
    lengths = json.loads(lengths_path.read_text(encoding="utf-8")) if lengths_path.exists() else {}
    return board, lengths


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--system", type=Path, default=DEFAULT_SYSTEM)
    ap.add_argument("--check", action="store_true", help="lint the storyboard against the system, no output file")
    ap.add_argument("--out", type=Path, help="write the generated per-beat spec here")
    args = ap.parse_args(argv)
    episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
    system = load_system(args.system)
    board, lengths = load_board(episode)
    if args.check:
        findings = lint_storyboard(board, system)
        for f in findings:
            print(f"{f['severity'].upper():5} {f['beat'] or 'system':8} {f['field']:14} {f['message']}")
        print(f"{len(board.get('beats', {}))} beat(s), {len(findings)} finding(s)")
        return 1 if findings else 0
    spec = generate_spec(board, system, lengths)
    findings = lint_spec(spec)
    if findings:
        for f in findings:
            print(f"{f['severity'].upper():5} {f['beat'] or 'system':8} {f['field']:14} {f['message']}")
        return 1
    out = args.out or (episode / "video-system-spec.json")
    out = out if out.is_absolute() else ROOT / out
    out.write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"video system spec for {len(spec['beats'])} beat(s) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
