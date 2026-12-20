"""Storyloom video system v7: named, versioned tokens + lint.

Closes the Reel-3/Keyframes gap (research/blender-skills-repos.md
section 5): Storyloom knew the measured values but had no named
system, so every beat re-guessed.  This module is the single source
for look / fonts / colours / timing / moves / camera / sound tokens
shared by shorts (1080x1920) and long-form (1920x1080), plus a lint
that REJECTS off-system values instead of warning about them.

Token values are the protected, already-agreed ones: dark realistic
3D, AgX medium-high contrast, Inter, warm accent #d9822b family,
bottom word-highlight captions, -14 LUFS / TP < -1, lean Eevee
TAA8, motivated moves only.  Motion numbers follow the measured
Keyframes/motionmaxxing pattern (entry 350-500 ms, exit half,
anticipation 80-120 ms, overshoot 3-6 % settling 250-400 ms) as
named tokens, not copied identity.
"""
from __future__ import annotations

import re

SYSTEM_NAME = "storyloom-look"
SYSTEM_VERSION = "v7.0.0"

TOKENS = {
    "system": {"name": SYSTEM_NAME, "version": SYSTEM_VERSION},
    "canvas": {
        "short": {"width": 1080, "height": 1920, "fps": 30},
        "long": {"width": 1920, "height": 1080, "fps": 30},
    },
    "look": {
        "name": "dark-realistic-3d",
        "view_transform": "AgX",
        "view_look": "AgX - Medium High Contrast",
        "exposure": 0.0,
        "mean_lum_band": (0.14, 0.24),
        "median_lum_max": 0.20,
        "dark_pct_min": 40.0,
        "bright_pct_max": 4.0,
        "pastel_pct_max": 3.0,
        "sat_median_max": 0.16,
        "grade": {"brightness": 1.09, "colour": 0.36,
                  "contrast": 1.26},
        "vignette_strength": 0.14,
        "grain_divisor": 22,
        "circles_rings_lines_banned": True,
    },
    "colours": {
        # semantic roles; one accent family per episode
        "background": "#0d0d0d",
        "ink": "#f2efe9",
        "muted": "#9a958c",
        "accent-hidden": "#d9822b",     # the invisible layer
        "caption-current": "#ffb02e",   # ASS &H002EB0FF
        "caption-done": "#ffffff",
        "signal": "#7fd4e8",
        "alert": "#e0a458",
    },
    "fonts": {
        "family": "Inter",
        "licence": "SIL OFL 1.1",
        "caption": {"size_px_1080w": 80, "weight": "Bold",
                    "margin_v_px": 326, "outline_px": 5,
                    "highlight_scale_pct": 112, "max_words_per_cue": 5,
                    "position": "bottom"},
        "label_3d": {"max_words": 3, "beside_subject": True},
        "greek_glyphs_required": True,
    },
    "timing": {
        "narration_wpm_short": (145, 160),   # v10 voice performance: Thanasis judged ~180 confusing/tiring; directed pauses, emotion per beat
        "first_word_max_s": 0.2,
        "word_lock_median_max_ms": 100,
        "word_lock_within_300ms_min": 0.90,
        "alignment_lag_ms": (-200, 300),
        "enter_ms": (350, 500),
        "exit_ratio": 0.5,
        "anticipation_ms": (80, 120),
        "follow_through_overshoot_pct": (3, 6),
        "settle_ms": (250, 400),
        "arrival_dolly_s": 0.45,
        "max_still_s": 1.2,
        "dead_air_max_s": 0.35,
    },
    "moves": {
        # name -> (duration_s, easing, cause required)
        "arrival-dolly": (0.45, "smoothstep", True),
        "track-subject": (None, "linear-track", True),
        "push-in": (None, "smoothstep", True),      # 6% + lens 4%/shot
        "subcam-on-word": (0.40, "smoothstep", True),
        "hard-cut": (0.0, "cut", True),             # world change only
        "reveal-on-word": (0.35, "ease-out", True),
        "count-up": (1.08, "step", True),           # 24 x 45 ms
        "build-joints": (0.72, "step", True),       # 16 x 45 ms
    },
    "camera": {
        "one_subject_per_shot": True,
        "cy_band": (0.42, 0.54),
        "cx_band": (0.30, 0.70),
        "size_band": {"person": (0.55, 0.70), "object": (0.50, 0.75),
                      "macro": (0.70, 0.95), "payoff": (0.45, 0.70)},
        "max_hard_cuts_short": 6,
        "min_scale_ratio": 1.5,
        "competitors_max": 4,
        "occlusion_max": 0.10,
    },
    "sound": {
        "lufs_integrated": (-14.3, -13.7),
        "true_peak_max_dbtp": -1.0,
        "lra_lu": (2.8, 5.0),
        "stereo_corr": (0.70, 0.97),
        "side_mid_pct_min": 5.0,
        "cue_count_wifi": 14,
        "bed_states_wifi": 6,
        "cue_requires_word_and_visible_event": True,
    },
    "render": {
        "engine": "BLENDER_EEVEE_NEXT",
        "profile": "lean",
        "taa_render_samples": 8,
        "raytracing": False,
        "motion_blur": False,
        "shadow_step_count": 4,
        "shadow_resolution_scale": 0.5,
        "volumetric_samples_field": 8,
        "volumetric_samples_other": 1,
        "gi_cubemap_resolution": "128",
        "gi_visibility_resolution": "8",
        "dof": False,
        "png_compression": 15,
        "blender_version": "4.5.15",   # A/B vs 5.3.1 documented in v7 report
    },
    "hud": {  # v9 promise clock: encode-only ASS, top, muted
        "position": "top", "size_px_1080w": 44, "margin_v_px": 54,
        "font_family": "Inter", "colour": "#ffb02e",
        "salient_exempt": "muted, fixed position, outside cue area",
        "fake_progress_banned": True,
    },
    "captions": {
        "burned_word_highlight": True,
        "soft_stream_muxed": False,    # double display banned
        "tokens_equal_script": True,
        "contrast_min": 4.5,
    },
}

_HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
_ALLOWED_HEX = {v.lower() for v in TOKENS["colours"].values()}


def lint_spec(spec: dict) -> dict:
    """Reject a scene/episode spec that drifts off-system.

    spec keys checked when present: system_version, colours (list of
    hex), font_family, caption_size_px, moves (list of names),
    camera_moves, lufs, true_peak_dbtp, taa_samples, profile,
    narration_wpm, hard_cuts, soft_subtitle_stream.
    """
    f: list[str] = []
    if spec.get("system_version") not in (None, SYSTEM_VERSION):
        f.append(f"T0 system_version {spec.get('system_version')!r} "
                 f"!= {SYSTEM_VERSION}")
    for hexv in spec.get("colours") or []:
        if str(hexv).lower() not in _ALLOWED_HEX:
            f.append(f"T1 off-system colour {hexv} "
                     f"(allowed: {sorted(_ALLOWED_HEX)})")
    if spec.get("font_family") not in (None, TOKENS["fonts"]["family"]):
        f.append(f"T2 off-system font {spec.get('font_family')!r}")
    cap = TOKENS["fonts"]["caption"]["size_px_1080w"]
    if spec.get("caption_size_px") not in (None, cap):
        f.append(f"T2 caption size {spec.get('caption_size_px')} "
                 f"!= token {cap}px")
    for move in spec.get("moves") or []:
        if move not in TOKENS["moves"]:
            f.append(f"T3 unnamed move {move!r} (name it in the "
                     f"system or do not use it)")
    lufs = spec.get("lufs")
    if lufs is not None and not (
            TOKENS["sound"]["lufs_integrated"][0] <= lufs
            <= TOKENS["sound"]["lufs_integrated"][1]):
        f.append(f"T4 LUFS {lufs} outside "
                 f"{TOKENS['sound']['lufs_integrated']}")
    tp = spec.get("true_peak_dbtp")
    if tp is not None and tp > TOKENS["sound"]["true_peak_max_dbtp"]:
        f.append(f"T4 true peak {tp} > "
                 f"{TOKENS['sound']['true_peak_max_dbtp']} dBTP")
    if spec.get("taa_samples") not in (None,
                                       TOKENS["render"]["taa_render_samples"]):
        f.append(f"T5 TAA samples {spec.get('taa_samples')} != lean "
                 f"token {TOKENS['render']['taa_render_samples']}")
    if spec.get("profile") not in (None, TOKENS["render"]["profile"]):
        f.append(f"T5 render profile {spec.get('profile')!r} != lean")
    wpm = spec.get("narration_wpm")
    if wpm is not None and not (
            TOKENS["timing"]["narration_wpm_short"][0] <= wpm
            <= TOKENS["timing"]["narration_wpm_short"][1]):
        f.append(f"T6 narration {wpm} wpm outside "
                 f"{TOKENS['timing']['narration_wpm_short']} "
                 f"(~180, achieved by voice speed, never time-stretch)")
    cuts = spec.get("hard_cuts")
    if cuts is not None and cuts > TOKENS["camera"]["max_hard_cuts_short"]:
        f.append(f"T7 hard cuts {cuts} > "
                 f"{TOKENS['camera']['max_hard_cuts_short']}")
    if spec.get("soft_subtitle_stream"):
        f.append("T8 soft subtitle stream muxed alongside burned "
                 "captions (double display)")
    hud = spec.get("hud")
    if hud is not None:
        tok = TOKENS["hud"]
        if hud.get("position") != tok["position"] \
                or hud.get("size_px") != tok["size_px_1080w"]:
            f.append(f"T10 HUD {hud} off token {tok}")
    if spec.get("time_stretch"):
        f.append("T9 time-stretch/atempo used; narration speed must "
                 "come from the voice model speed parameter")
    return {"passed": not f, "failures": f,
            "system": f"{SYSTEM_NAME} {SYSTEM_VERSION}"}


def lint_source_literals(source: str, *, allow_hex: set[str] | None = None) -> dict:
    """Scan code/spec text for off-system colour literals."""
    allowed = _ALLOWED_HEX | {h.lower() for h in (allow_hex or set())}
    bad = sorted({h for h in _HEX.findall(source)
                  if h.lower() not in allowed})
    return {"passed": not bad,
            "failures": [f"T1 off-system colour literal {h}"
                         for h in bad]}


def fixture_off_system() -> dict:
    """Pastel/generic spec: must FAIL the lint."""
    return {
        "system_version": "v4-pastel",
        "colours": ["#ffd6e8", "#b8f1ff", "#fff3b0"],
        "font_family": "Comic Sans MS",
        "caption_size_px": 42,
        "moves": ["random-zoom", "spin", "bounce"],
        "lufs": -9.0, "true_peak_dbtp": -0.2,
        "taa_samples": 64, "profile": "max",
        "narration_wpm": 210, "hard_cuts": 18,
        "soft_subtitle_stream": True, "time_stretch": 0.92,
    }
