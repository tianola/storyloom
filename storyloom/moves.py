"""Moves presets: motion is pre-decided numerically, never guessed per beat.

Measured basis (Keyframes/REA): entry ease-out ~0.35-0.5s bezier(0.16,1,0.3,1),
exit in half the entry time, stagger 0.09s, anticipation 80-120ms, follow-
through overshoot 3-6% only where it fits, continuous push-in on holds,
anchor pan/zoom 0.1-0.3s instead of a cut while the anchor stays.
"""
from __future__ import annotations


def _bezier(p1, p2, t: float) -> float:
    # cubic bezier with endpoints (0,0),(1,1); solve x(u)=t by bisection, return y(u)
    def x(u):
        return 3 * (1 - u) ** 2 * u * p1[0] + 3 * (1 - u) * u ** 2 * p2[0] + u ** 3

    def y(u):
        return 3 * (1 - u) ** 2 * u * p1[1] + 3 * (1 - u) * u ** 2 * p2[1] + u ** 3

    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if x(mid) < t:
            lo = mid
        else:
            hi = mid
    return y((lo + hi) / 2)


def ease_out(t: float, bezier=(0.16, 1.0, 0.3, 1.0)) -> float:
    t = min(1.0, max(0.0, t))
    if t in (0.0, 1.0):
        return t
    return _bezier((bezier[0], bezier[1]), (bezier[2], bezier[3]), t)


PRESETS = {
    # name: what the viewer sees; durations come from config moves
    "reveal": "hidden layer opens on the word that names it",
    "transform": "anchor stays, a layer changes state (exploded / opened / filled)",
    "anchor-pan": "camera pan/zoom to the next anchor detail instead of a cut",
    "count-up": "number counts to its value on the spoken number word",
    "label-pin": "label pins to its anchor with leader line on the naming word",
    "push-in": "continuous slow push-in during a hold; nothing is ever still",
    "world-cut": "hard cut only when the world changes (long-form chapter/place)",
    "payoff": "CTA/payoff played as a scene, never a card",
}


def preset_timing(name: str, moves_cfg: dict) -> dict:
    if name not in PRESETS:
        raise ValueError(f"unknown move preset {name!r}; expected {sorted(PRESETS)}")
    enter = sum(moves_cfg["enter_seconds"]) / 2
    if name == "count-up":
        enter = sum(moves_cfg["count_up_seconds"]) / 2
    if name == "anchor-pan":
        enter = sum(moves_cfg["anchor_pan_seconds"]) / 2
    return {
        "preset": name,
        "enter_seconds": round(enter, 3),
        "exit_seconds": round(enter * moves_cfg["exit_ratio_of_enter"], 3),
        "stagger_seconds": moves_cfg["stagger_seconds"],
        "anticipation_seconds": round(sum(moves_cfg["anticipation_seconds"]) / 2, 3),
        "overshoot_share": round(sum(moves_cfg["overshoot_share"]) / 2, 3),
        "easing_bezier": moves_cfg["enter_easing_bezier"],
    }


def progress(at: float, start: float, enter_seconds: float, bezier=(0.16, 1.0, 0.3, 1.0)) -> float:
    """Eased 0..1 progress of an entry that begins exactly on its word."""
    if enter_seconds <= 0:
        return 1.0 if at >= start else 0.0
    return ease_out((at - start) / enter_seconds, bezier)
