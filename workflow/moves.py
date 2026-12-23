"""Moves presets: the motion numbers, decided once, not guessed per beat.

Keyframe-style explainers pre-decide their motion vocabulary — an entrance is
350–500 ms of ease-out, an exit is half that, siblings stagger by 0.09 s, a
reveal anticipates for ~0.1 s and overshoots 3–6% only where it fits — and
then every scene is built from the vocabulary. This module is that vocabulary
for Storyloom. The numbers live in `workflow/style.json`
(`fern_grade.moves`); this file reads them and turns them into pure easing /
progress functions the Blender builder samples into keyframes, so the curve a
test asserts is the curve the render uses.

A preset is data: {enter_s, exit_s, stagger_s, anticipation_s, overshoot,
lock_under_s, push_rate, push_cap, drift_rate, easing}. `lock_under_s` is the
preset's own answer to camera_plan.LOCK_UNDER: a shot shorter than the house
2.5 s normally does not move at all, but a shot that *declares* a preset with
a smaller lock_under moves on purpose, at the preset's rate — the difference
between a locked frame and a deliberate short push is the declaration.
"""
from __future__ import annotations

import json
from pathlib import Path

STYLE_PATH = Path(__file__).with_name("style.json")

# Fallbacks only for a style.json that predates the block; the shipped values
# are read from the contract, never re-typed as a second source of truth.
_FALLBACK = {
    "easing": [0.16, 1.0, 0.3, 1.0],
    "presets": {
        "reveal_pop": {"enter_s": 0.45, "exit_s": 0.225, "stagger_s": 0.09,
                       "anticipation_s": 0.10, "overshoot": 0.045,
                       "lock_under_s": 0.0, "push_rate": 0.02, "push_cap": 0.15},
        "push_in_hold": {"enter_s": 0.45, "exit_s": 0.225, "stagger_s": 0.09,
                         "anticipation_s": 0.0, "overshoot": 0.0,
                         "lock_under_s": 0.8, "push_rate": 0.02, "push_cap": 0.15},
        "anchor_pan": {"enter_s": 0.30, "exit_s": 0.15, "stagger_s": 0.09,
                       "anticipation_s": 0.08, "overshoot": 0.0,
                       "lock_under_s": 0.0, "push_rate": 0.02, "push_cap": 0.15},
        "held_payoff": {"enter_s": 0.50, "exit_s": 0.25, "stagger_s": 0.09,
                        "anticipation_s": 0.0, "overshoot": 0.0,
                        "lock_under_s": 2.5, "push_rate": 0.01, "push_cap": 0.08},
        "count_up": {"enter_s": 0.65, "exit_s": 0.325, "stagger_s": 0.09,
                     "anticipation_s": 0.0, "overshoot": 0.0,
                     "lock_under_s": 0.0, "push_rate": 0.0, "push_cap": 0.0},
    },
}


def _config(style=None):
    if style is None:
        try:
            style = json.loads(STYLE_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            style = {}
    block = ((style.get("fern_grade") or {}).get("moves") or {})
    return block or _FALLBACK


def easing_points(style=None):
    """The house ease-out cubic-bezier control points, from the contract."""
    pts = _config(style).get("easing") or _FALLBACK["easing"]
    return tuple(float(x) for x in pts)


def presets(style=None):
    """{name: preset dict} with the easing attached to each preset."""
    cfg = _config(style)
    out = {}
    for name, preset in (cfg.get("presets") or {}).items():
        entry = dict(preset)
        entry.setdefault("easing", list(easing_points(style)))
        out[name] = entry
    return out


def preset(name, style=None):
    """One preset by name; an unknown name is a loud error, not a default."""
    all_presets = presets(style)
    if name not in all_presets:
        raise ValueError(f"unknown move preset {name!r} (presets: {', '.join(sorted(all_presets))})")
    return all_presets[name]


def cubic_bezier(x, points=(0.16, 1.0, 0.3, 1.0)):
    """y of the cubic bezier (0,0)-(x1,y1)-(x2,y2)-(1,1) at progress x.

    Solved by bisection on the parametric curve; monotone control x keeps it
    a function. This is the CSS/Remotion ease-out the numbers were taken from,
    reproduced exactly instead of approximated by a smoothstep.
    """
    x = min(1.0, max(0.0, float(x)))
    if x in (0.0, 1.0):
        return x
    x1, y1, x2, y2 = (float(v) for v in points)

    def axis(t, a, b):
        u = 1.0 - t
        return 3 * u * u * t * a + 3 * u * t * t * b + t * t * t

    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if axis(mid, x1, x2) < x:
            lo = mid
        else:
            hi = mid
    return axis((lo + hi) / 2, y1, y2)


def ease_out(x, style=None):
    return cubic_bezier(x, easing_points(style))


def progress(t, duration, preset_name=None, style=None):
    """Progress 0..1 (with anticipation dip / overshoot) at `t` into a move.

    The shape: an anticipation window first (progress eases slightly negative,
    a wind-up), then the house ease-out to 1, overshooting by the preset's
    share near the end and settling back to exactly 1. A preset with no
    anticipation and no overshoot is the plain ease-out.
    """
    p = preset(preset_name, style) if preset_name else {}
    duration = max(float(duration), 1e-6)
    x = min(1.0, max(0.0, float(t) / duration))
    anticipation = float(p.get("anticipation_s") or 0.0)
    overshoot = float(p.get("overshoot") or 0.0)
    points = tuple(p.get("easing") or easing_points(style))
    if anticipation > 0:
        a = min(0.45, anticipation / duration)
        if x < a:
            # wind up to -overshoot-ish (a small dip, never a jump backwards)
            return -0.5 * max(overshoot, 0.02) * cubic_bezier(x / a, points)
        x = (x - a) / (1.0 - a)
    y = cubic_bezier(x, points)
    if overshoot > 0 and x > 0:
        # follow-through: pass 1 by `overshoot` around 80% and settle to 1
        import math
        y += 1.6 * overshoot * math.sin(math.pi * min(1.0, x)) ** 2 * (1.0 - x) * 4 * x if x < 1 else 0.0
        if x >= 1.0:
            y = 1.0
    return y


def sample_keys(duration, preset_name=None, keys=13, style=None):
    """[(time_fraction, progress)] keyframe samples for one move, ends exact."""
    if keys < 2:
        raise ValueError("sample_keys needs at least 2 keys")
    out = []
    for k in range(keys):
        frac = k / (keys - 1)
        out.append((frac, progress(frac * duration, duration, preset_name, style)))
    out[0] = (0.0, progress(0.0, duration, preset_name, style))
    out[-1] = (1.0, 1.0)
    return out


def stagger_offsets(count, preset_name=None, style=None):
    """Start offsets for `count` siblings entering together."""
    p = preset(preset_name, style) if preset_name else {}
    step = float(p.get("stagger_s") or 0.09)
    return [round(i * step, 4) for i in range(max(0, int(count)))]


def count_up_value(t, duration, start, end, style=None):
    """A count-up tied to its word: ease-out over `duration`, final held."""
    if duration <= 0:
        return float(end)
    x = min(1.0, max(0.0, float(t) / float(duration)))
    return float(start) + (float(end) - float(start)) * ease_out(x, style)


def lock_under(preset_name=None, default=2.5, style=None):
    """The shortest shot this preset still moves; the house lock otherwise."""
    if not preset_name:
        return float(default)
    return float(preset(preset_name, style).get("lock_under_s", default))
