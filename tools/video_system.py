"""A named video system, as code: look, fonts, colours, timing, every move per beat.

    python tools/video_system.py --episode work/canada-ai-cyber --check
    python tools/video_system.py --episode work/canada-ai-cyber --out <episode>/video-system-spec.json

The system file is resolved per episode: an episode-specific file
(workflow/video_system_<slug>.json) wins over the reusable default
(workflow/video_system.json); --system names one explicitly. The episode file is where the
per-beat cuts live (beat-01 is a transform beat in the canada system, while its storyboard entry
names no cut at all), so a check that only ever read the default never saw them — that is
how the hook shipped as one long travel.

`generate_spec` turns a storyboard into a concrete per-beat motion spec: each beat gets its
look, font, colours, timing and moves, resolved from its cut and from any per-beat override
in the system file. The spec carries its own provenance (the digests of the storyboard and
the system file it was generated from, the canvas and fps), so a render can tell whether
the spec it is about to apply still describes the storyboard on disk: a stale spec is
refused, not silently rendered. The spec is deterministic — the same storyboard and system
always produce the same bytes — so staleness is a hash comparison, not a judgement call.

`lint` reports: a beat with no defined look, font, colour, timing or move is named, a
system file missing a required section is refused, and a move name nobody implements is an
error rather than a silent no-op. Warnings (palette drift against workflow/style.json) are
printed but do not fail the check: they name a real divergence to reconcile, they are not
a reason to stop a render. The lint never edits anything.

The spec is consumed by the Blender render path (tools/blender/video_system_apply.py):
the palette becomes the look's warm/cool and the lights, the fonts become the text faces,
the element sizes become the label/HUD sizes, the camera move becomes a camera_plan move
governed by the system's degrees-per-second cap, and the effective cut drives the shot
plan. See workflow/video_system.md and docs/DESIGN-BIBLE.md.

This is an original Storyloom implementation of the public technique (wrap the output in a
named video system). It uses only the free stack already in the repo (Blender, ffmpeg, Python,
free fonts, OKLCH colours) and no paid library, model or template. See workflow/video_system.md.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from workflow.episode import (shot_lengths_path, storyboard_path,  # noqa: E402
                              video_system_spec_path)

DEFAULT_SYSTEM = ROOT / "workflow" / "video_system.json"
SPEC_FILENAME = "video-system-spec.json"

REQUIRED_SECTIONS = ("look", "fonts", "palette", "timing", "elements", "moves_by_cut")
REQUIRED_ELEMENTS = ("title", "card", "lower_third", "label", "transition", "camera")
REQUIRED_FONTS = ("display", "bold", "regular")
REQUIRED_TIMING = ("ease_in", "ease_out", "settle", "title_in_seconds")
NUMERIC_TIMING = ("title_in_seconds", "card_build_stagger_seconds", "camera_max_deg_per_second",
                  "label_in_seconds", "title_settle_seconds", "hook_max_seconds", "transition_seconds")
CUTS = ("travel", "transform", "steady")
LEGACY_CUTS = {"montage": "transform"}  # pre-remake episode data; read as transform
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

# The moves the render path implements (tools/blender/video_system_apply.py). A system file
# that names a move outside these sets passes the old lint and then silently renders
# nothing of it: the name is checked here, where the typo still lives in text.
CAMERA_MOVES = {"slow-linear-drift", "hold-with-drift", "quick-cuts", "lock", "push", "pull", "drift"}
ELEMENT_MOVES = {
    "title": {"fade-rise"},
    "card": {"grow-from-origin"},
    "lower_third": {"slide-in-settle"},
    "label": {"fade-in-on-word"},
    "transition": {"hard-cut"},
    "camera": CAMERA_MOVES,
}
EASES = {"cubic_in", "cubic_out", "back_out", "linear", "smoothstep"}


def load_system(path=None):
    """The video system dict from `path` (default: workflow/video_system.json)."""
    path = Path(path) if path else DEFAULT_SYSTEM
    return json.loads(path.read_text(encoding="utf-8"))


def episode_system_path(episode):
    """workflow/video_system_<slug>.json for an episode, when the episode has one.

    The shipped episode file spells the slug with underscores
    (video_system_canada_ai_cyber.json for canada-ai-cyber); a hyphenated spelling is
    tried too, so a new episode file under either convention is found."""
    slug = Path(episode).name
    for candidate in (ROOT / "workflow" / f"video_system_{slug.replace('-', '_')}.json",
                      ROOT / "workflow" / f"video_system_{slug}.json"):
        if candidate.is_file():
            return candidate
    return None


def resolve_system(episode, explicit=None):
    """-> (system dict, path it was read from). Explicit --system wins; an episode-specific
    file wins over the default, because the per-beat cuts live there and nowhere else."""
    if explicit:
        path = Path(explicit)
        return load_system(path), path
    episode_path = episode_system_path(episode)
    if episode_path is not None:
        return load_system(episode_path), episode_path
    return load_system(DEFAULT_SYSTEM), DEFAULT_SYSTEM


def digest_of(obj):
    """sha1 of the canonical JSON of `obj`: the fingerprint a spec carries, and the check a
    render compares it against. Key order and spacing are fixed, so the same content
    always digests the same way."""
    return hashlib.sha1(json.dumps(obj, sort_keys=True, ensure_ascii=False,
                                   separators=(",", ":")).encode("utf-8")).hexdigest()


def _linear_to_srgb(c):
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def linear_rgb_to_hex(rgb):
    """#rrggbb for an sRGB-linear [r, g, b] triple (the form workflow/style.json stores)."""
    return "#" + "".join(f"{max(0, min(255, round(_linear_to_srgb(float(v)) * 255))):02x}" for v in rgb)


def hex_to_linear_rgb(hex_colour):
    """sRGB-linear (r, g, b) in 0..1 for a #rrggbb hex: what Blender materials and lights take."""
    h = hex_colour.lstrip("#")
    srgb = tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in srgb)


def validate_system(system):
    """Errors for a system file that cannot define a beat: missing sections, elements or timing,
    a palette entry with no usable colour, a timing value that is not a number, a font the
    renderer cannot load, or a move name the render path does not implement."""
    errors = []
    if not isinstance(system, dict):
        return ["the video system is not a JSON object"]
    for section in REQUIRED_SECTIONS:
        if section not in system:
            errors.append(f"video system: missing section '{section}'")
    look = system.get("look") or {}
    if not (look.get("name") or "").strip():
        errors.append("video system: look names no look")
    if not (look.get("grade") or "").strip():
        errors.append("video system: look names no grade")
    canvas = look.get("canvas") or {}
    for key in ("width", "height", "fps"):
        value = canvas.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            errors.append(f"video system: look.canvas '{key}' must be a positive integer, got {value!r}")
    fonts = system.get("fonts") or {}
    for key in REQUIRED_FONTS:
        value = fonts.get(key)
        if not (value or "").strip():
            errors.append(f"video system: fonts names no '{key}' font")
        elif not Path(str(value)).suffix.lower() == ".ttf":
            errors.append(f"video system: font '{key}' is not a .ttf path: {value!r}")
    elements = system.get("elements") or {}
    for name in REQUIRED_ELEMENTS:
        if name not in elements:
            errors.append(f"video system: missing element '{name}' in 'elements'")
            continue
        element = elements[name]
        move = (element.get("move") or "").strip()
        if not move:
            errors.append(f"video system: element '{name}' names no move")
        elif move not in ELEMENT_MOVES.get(name, set()):
            errors.append(f"video system: element '{name}' move {move!r} is not one the render "
                          f"path implements ({sorted(ELEMENT_MOVES.get(name, set()))})")
        if name in ("title", "label", "lower_third"):
            size = element.get("size_fraction_of_height")
            if size is not None and (not isinstance(size, (int, float)) or not 0 < size <= 0.5):
                errors.append(f"video system: element '{name}' size_fraction_of_height must be "
                              f"in 0..0.5 of the frame height, got {size!r}")
    timing = system.get("timing") or {}
    for key in REQUIRED_TIMING:
        if key not in timing:
            errors.append(f"video system: missing timing key '{key}'")
    for key in NUMERIC_TIMING:
        if key in timing and (not isinstance(timing[key], (int, float)) or isinstance(timing[key], bool)
                              or timing[key] < 0):
            errors.append(f"video system: timing '{key}' must be a non-negative number, got {timing[key]!r}")
    for key in ("ease_in", "ease_out", "settle"):
        if key in timing and timing[key] not in EASES:
            errors.append(f"video system: timing '{key}' is {timing[key]!r}, not one of {sorted(EASES)}")
    palette = system.get("palette") or {}
    if not palette:
        errors.append("video system: palette names no colour")
    for name, entry in palette.items():
        if not isinstance(entry, dict) or not entry.get("hex"):
            errors.append(f"video system: palette '{name}' names no hex colour")
        elif not HEX_RE.match(str(entry["hex"])):
            errors.append(f"video system: palette '{name}' hex {entry['hex']!r} is not #rrggbb")
        oklch = entry.get("oklch")
        if oklch is not None and (not isinstance(oklch, str) or not oklch.startswith("oklch(")):
            errors.append(f"video system: palette '{name}' oklch {oklch!r} is not an oklch() value")
    moves = system.get("moves_by_cut") or {}
    for cut in CUTS:
        if cut not in moves:
            errors.append(f"video system: missing moves for cut '{cut}'")
            continue
        for key in ("camera", "titles", "cards", "transition"):
            move = moves[cut].get(key)
            if move is None:
                continue
            allowed = CAMERA_MOVES if key == "camera" else ELEMENT_MOVES.get(
                {"titles": "title", "cards": "card", "transition": "transition"}[key], set())
            if move not in allowed:
                errors.append(f"video system: moves for cut '{cut}' name {key} move {move!r}, "
                              f"not one the render path implements ({sorted(allowed)})")
    return errors


def palette_drift(system, contract=None):
    """Errors where the video-system palette disagrees with workflow/style.json.

    Round 2: style.json is the single palette source and drift is an error,
    not a warning. The round-1 second gold (style linear displayed #ecbf59
    beside video-system #d9822b) was reconciled to canonical #d9822b; any
    future second spelling of a role — accent or any other — refuses the
    spec instead of quietly grading the film in a colour the scenes did
    not build with. A declared episode accent swap in style.json
    fern_grade.color is the only legal difference, and it is declared
    there, not typed into a consumer.
    """
    if contract is None:
        path = ROOT / "workflow" / "style.json"
        if not path.is_file():
            return []
        contract = json.loads(path.read_text(encoding="utf-8"))
    findings = []
    canonical = {}
    for role, entry in ((contract.get("fern_grade") or {}).get("color") or {}).get("palette", {}).items():
        if isinstance(entry, dict) and entry.get("hex"):
            canonical[role] = entry["hex"].lower()
    for role, hex_colour in ((contract.get("graphics") or {}).get("palette") or {}).items():
        canonical.setdefault(role, str(hex_colour).lower())
    # the 3D spelling too: palette.<role>.rgb_linear must display as canonical
    for role, entry in (contract.get("palette") or {}).items():
        if isinstance(entry, dict) and entry.get("rgb_linear") and role in canonical:
            shown = linear_rgb_to_hex(entry["rgb_linear"]).lower()
            if shown != canonical[role]:
                findings.append({"severity": "error", "beat": None, "field": f"palette.{role}",
                                 "message": f"palette drift: style.json palette.{role} rgb_linear "
                                            f"displays as {shown}, not the canonical {canonical[role]} "
                                            f"(workflow/style.json fern_grade.color.palette)"})
    for role, entry in (system.get("palette") or {}).items():
        hex_colour = entry.get("hex") if isinstance(entry, dict) else entry
        if hex_colour and role in canonical and str(hex_colour).lower() != canonical[role]:
            findings.append({"severity": "error", "beat": None, "field": f"palette.{role}",
                             "message": f"palette drift: video system {role} {hex_colour} is not "
                                        f"the canonical {canonical[role]} "
                                        f"(workflow/style.json fern_grade.color.palette); "
                                        f"drift is an error, reconcile the files"})
    return findings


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
    cut = LEGACY_CUTS.get((beat or {}).get("cut"), (beat or {}).get("cut")) or "travel"
    return cut if cut in CUTS else "travel"


def effective_cut(name, beat, system):
    """The cut the render applies to a beat: the system's per-beat override wins, then the
    storyboard's own cut, then travel. The override is the whole point of the episode file —
    beat-01 is a transform beat there and names no cut in its storyboard entry — so the storyboard
    alone cannot answer this, and neither can the default system."""
    override = (system.get("per_beat") or {}).get(name) or {}
    if LEGACY_CUTS.get(override.get("cut"), override.get("cut")) in CUTS:
        return LEGACY_CUTS.get(override.get("cut"), override.get("cut"))
    return cut_of(beat)


def beat_spec(name, beat, system, seconds=None):
    """The concrete motion spec for one beat: look, font, colours, timing and moves."""
    override = (system.get("per_beat") or {}).get(name) or {}
    cut = effective_cut(name, beat, system)
    moves_by_cut = system.get("moves_by_cut") or {}
    moves = moves_by_cut.get(cut) or moves_by_cut.get("montage" if cut == "transform" else cut, {})
    elements = system.get("elements") or {}
    timing = system.get("timing") or {}
    spec = {
        "look": (system.get("look") or {}).get("name"),
        "grade": (system.get("look") or {}).get("grade"),
        "fonts": {k: system.get("fonts", {}).get(k) for k in REQUIRED_FONTS},
        "element_fonts": {k: elements.get(k, {}).get("font") for k in
                          ("title", "card", "lower_third", "label")},
        "element_sizes": {k: elements.get(k, {}).get("size_fraction_of_height") for k in
                          ("title", "label", "lower_third")
                          if elements.get(k, {}).get("size_fraction_of_height") is not None},
        "colours": {k: v.get("hex") for k, v in (system.get("palette") or {}).items()},
        "colours_oklch": {k: v.get("oklch") for k, v in (system.get("palette") or {}).items()
                          if v.get("oklch")},
        "timing": {k: timing.get(k) for k in
                   ("ease_in", "ease_out", "settle", "title_in_seconds",
                    "card_build_stagger_seconds", "camera_max_deg_per_second", "transition_seconds",
                    "label_in_seconds", "title_settle_seconds", "hook_max_seconds")},
        "cut": cut,
        "moves": {
            "camera": moves.get("camera"),
            "titles": moves.get("titles") or elements.get("title", {}).get("move"),
            "cards": moves.get("cards") or elements.get("card", {}).get("move"),
            "lower_third": elements.get("lower_third", {}).get("move"),
            "label": elements.get("label", {}).get("move"),
            "transition": moves.get("transition") or elements.get("transition", {}).get("move"),
        },
        "card_sweep": elements.get("card", {}).get("sweep"),
        "scene": (beat or {}).get("scene"),
    }
    if seconds is not None:
        spec["seconds"] = seconds
    if override.get("note"):
        spec["note"] = override["note"]
    return spec


def generate_spec(board, system, lengths=None):
    """-> {"system": name, "beats": {name: beat_spec}, ...provenance} for every storyboard beat.

    The provenance is what makes a spec checkable later: the digests of the storyboard and
    the system file it was generated from, the canvas and fps it renders at, and the system
    file's path. No timestamp: the same inputs always produce the same spec."""
    beats = board.get("beats") or {} if isinstance(board, dict) else {}
    lengths = lengths or {}
    canvas = (system.get("look") or {}).get("canvas") or {}
    return {"system": system.get("name"),
            "episode": None,
            "system_file": None,
            "system_sha1": digest_of(system),
            "storyboard_sha1": digest_of(board),
            "canvas": {"width": canvas.get("width"), "height": canvas.get("height"),
                       "fps": canvas.get("fps")},
            "beats": {name: beat_spec(name, beat, system, lengths.get(name))
                      for name, beat in beats.items()}}


def _flat_path(value):
    """A path as provenance text: forward slashes on every OS, so a spec generated on
    Windows (`workflow\\video_system.json`) and one written by hand or on POSIX
    (`workflow/video_system.json`) describe the same file instead of reading stale."""
    return None if value is None else str(value).replace("\\", "/")


def spec_freshness(spec, board, system, episode=None, system_file=None):
    """Reasons a spec no longer describes this storyboard and system; empty means fresh.

    A beat added, a cut overridden, a palette hex changed, a length re-timed — any of those
    makes the spec stale, and the render refuses a stale spec rather than rendering the
    look the storyboard used to ask for."""
    reasons = []
    if not isinstance(spec, dict) or "beats" not in spec:
        return ["the spec is not a generated video-system spec (no 'beats')"]
    if spec.get("system_sha1") != digest_of(system):
        reasons.append("the video system file changed since this spec was generated")
    if spec.get("storyboard_sha1") != digest_of(board):
        reasons.append("the storyboard changed since this spec was generated")
    if episode is not None and spec.get("episode") not in (None, episode):
        reasons.append(f"the spec is for episode {spec.get('episode')!r}, not {episode!r}")
    if system_file is not None and _flat_path(spec.get("system_file")) not in (
            None, _flat_path(system_file)):
        reasons.append(f"the spec was generated from {spec.get('system_file')!r}, not {system_file!r}")
    spec_beats = set((spec.get("beats") or {}))
    board_beats = set((board.get("beats") or {}))
    for name in sorted(spec_beats - board_beats):
        reasons.append(f"the spec covers beat '{name}', which the storyboard no longer has")
    for name in sorted(board_beats - spec_beats):
        reasons.append(f"the spec does not cover beat '{name}'")
    return reasons


def lint_spec(spec):
    """Findings for a generated spec: a beat missing a look, font, colour, timing or move.

    Each finding is {"severity": "error"|"warn", "beat": name, "field": field, "message": ...}.
    A spec that passes has no error findings; the lint reports, it never rewrites the spec."""
    findings = []
    for name, beat in (spec.get("beats") or {}).items():
        if not beat.get("look"):
            findings.append({"severity": "error", "beat": name, "field": "look",
                             "message": f"beat '{name}' has no look defined"})
        fonts = beat.get("fonts") or {}
        for key in REQUIRED_FONTS:
            if not fonts.get(key):
                findings.append({"severity": "error", "beat": name, "field": f"fonts.{key}",
                                 "message": f"beat '{name}' has no {key} font defined"})
        if not beat.get("colours"):
            findings.append({"severity": "error", "beat": name, "field": "colours",
                             "message": f"beat '{name}' has no colour defined"})
        else:
            bad_hex = [k for k, v in beat["colours"].items()
                       if not (isinstance(v, str) and HEX_RE.match(v))]
            for key in bad_hex:
                findings.append({"severity": "error", "beat": name, "field": f"colours.{key}",
                                 "message": f"beat '{name}' colour '{key}' is not #rrggbb: {beat['colours'][key]!r}"})
        timing = beat.get("timing") or {}
        if not any(v is not None for v in timing.values()):
            findings.append({"severity": "error", "beat": name, "field": "timing",
                             "message": f"beat '{name}' has no timing defined"})
        seconds = beat.get("seconds")
        if seconds is None:
            findings.append({"severity": "error", "beat": name, "field": "seconds",
                             "message": f"beat '{name}' has no length in shot_lengths.json, "
                             "so the render cannot know how many frames it is"})
        elif not isinstance(seconds, (int, float)) or seconds <= 0:
            findings.append({"severity": "error", "beat": name, "field": "seconds",
                             "message": f"beat '{name}' length must be positive seconds, got {seconds!r}"})
        moves = beat.get("moves") or {}
        missing = [k for k, v in moves.items() if not v]
        for key in missing:
            findings.append({"severity": "error", "beat": name, "field": f"moves.{key}",
                             "message": f"beat '{name}' has no move defined for '{key}'"})
        for key, move in moves.items():
            if not move:
                continue
            allowed = CAMERA_MOVES if key == "camera" else ELEMENT_MOVES.get(
                {"titles": "title", "cards": "card", "lower_third": "lower_third",
                 "label": "label", "transition": "transition"}.get(key, key), set())
            if move not in allowed:
                findings.append({"severity": "error", "beat": name, "field": f"moves.{key}",
                                 "message": f"beat '{name}' move for '{key}' is {move!r}, not one "
                                 "the render path implements"})
        if beat.get("cut") not in CUTS:
            findings.append({"severity": "error", "beat": name, "field": "cut",
                             "message": f"beat '{name}' cut is {beat.get('cut')!r}, not one of {CUTS}"})
        if not beat.get("scene"):
            findings.append({"severity": "error", "beat": name, "field": "scene",
                             "message": f"beat '{name}' names no scene"})
    return findings


def lint_storyboard(board, system, lengths=None, contract=None):
    """System errors plus spec findings plus palette-drift errors for a storyboard.

    A per-beat cut override that disagrees with the beat's explicit shots is an error
    here, not a silent loss: the shots win in the render, so an override that names
    another cut is a lie in the system file — remove the override or re-cut the shots."""
    errors = [{"severity": "error", "beat": None, "field": "system", "message": e}
              for e in validate_system(system)]
    if errors:
        return errors
    from workflow import storyboard as sb
    for name, beat in ((board.get("beats") or {}).items() if isinstance(board, dict) else []):
        if (beat or {}).get("shots"):
            override = (system.get("per_beat") or {}).get(name) or {}
            if override.get("cut") in CUTS and override["cut"] != sb.cut_of(name, beat, lengths or {}):
                errors.append({"severity": "error", "beat": name, "field": "cut",
                               "message": f"beat '{name}': the system overrides its cut to "
                               f"'{override['cut']}', but its explicit shots cut as "
                               f"'{sb.cut_of(name, beat, lengths or {})}' — the shots win in "
                               "the render, so remove the override or re-cut the shots"})
    if errors:
        return errors
    spec = generate_spec(board, system, lengths)
    return lint_spec(spec) + palette_drift(system, contract)


def load_board(episode, lang="en"):
    episode = Path(episode)
    board = json.loads(storyboard_path(episode, lang).read_text(encoding="utf-8"))
    lengths_path = shot_lengths_path(episode, lang)
    lengths = json.loads(lengths_path.read_text(encoding="utf-8")) if lengths_path.exists() else {}
    return board, lengths


def spec_path_for(episode, lang="en"):
    """Where the episode's generated spec lives: <episode>/video-system-spec[-en].json."""
    return video_system_spec_path(episode, lang)


def load_spec(episode, lang="en"):
    """The episode's generated spec dict, or None when it has never been generated."""
    path = spec_path_for(episode, lang)
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--system", type=Path, default=None,
                    help="system file; default: the episode's own workflow/video_system_<slug>.json, "
                         "else workflow/video_system.json")
    ap.add_argument("--check", action="store_true", help="lint the storyboard against the system, no output file")
    ap.add_argument("--out", type=Path, nargs="?", const="DEFAULT",
                    help="write the generated per-beat spec here (bare --out: "
                         "<episode>/video-system-spec[-en].json)")
    ap.add_argument("--lang", choices=["el", "en"], default="en",
                    help="language variant to check / generate for (default en: "
                         "storyboard-en.json, video-system-spec-en.json)")
    args = ap.parse_args(argv)
    episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
    system, system_path = resolve_system(episode, args.system)
    board, lengths = load_board(episode, args.lang)
    if args.check:
        findings = lint_storyboard(board, system, lengths)
        for f in findings:
            print(f"{f['severity'].upper():5} {f['beat'] or 'system':8} {f['field']:14} {f['message']}")
        print(f"{len(board.get('beats', {}))} beat(s), {len(findings)} finding(s) "
              f"({sum(1 for f in findings if f['severity'] == 'error')} error(s))")
        return 1 if any(f["severity"] == "error" for f in findings) else 0
    spec = generate_spec(board, system, lengths)
    spec["episode"] = episode.name
    try:
        spec["system_file"] = _flat_path(system_path.relative_to(ROOT))
    except ValueError:
        spec["system_file"] = _flat_path(system_path)
    findings = lint_spec(spec) + palette_drift(system)
    errors = [f for f in findings if f["severity"] == "error"]
    for f in findings:
        print(f"{f['severity'].upper():5} {f['beat'] or 'system':8} {f['field']:14} {f['message']}")
    if errors:
        return 1
    out = spec_path_for(episode, args.lang) if args.out is None or str(args.out) == "DEFAULT" else args.out
    out = out if out.is_absolute() else ROOT / out
    out.write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"video system spec for {len(spec['beats'])} beat(s) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
