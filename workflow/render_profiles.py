"""Render profiles: the full-quality render and the fast draft render.

Measured on the PC (Ryzen 7 5700X, RX 580, Blender 4.5.15, beat-01,
870 frames, 1920x1080, branch storyboard-replan-en): the full render took
1561.8 s (1.795 s/frame). Blender's per-frame log for a steady-state frame
(frame 30: scene render 1.49 s, compositor stamp 0.06 s, whole frame 2.55 s)
shows the scene render is the biggest stamped cost; the grade's cost does
not show up in the compositor stamp but in the ~1 s/frame after it (GPU
compositor drain, video encode, per-frame overhead), and it is real — the
60-frame probes (docs/DESIGN-BIBLE.md) put grade off at 1.24x faster
than full and lite at 1.62x. The 2x slowdown against the 797.2 s
episode-techniques render, which ran no grade at all (its film_finish only
ran for beats with people, and canada-ai-cyber has none), is the grade plus
the heavier opening frames of the replanned storyboard.
The replanned storyboard (beat-01 went from one long travel to 15 explicit
shots) costs ~nothing per frame: shots change camera keys, not per-frame work.

The draft profile trades quality for speed on four levers, each documented
with what gets worse. It is opt-in (`rollout_render.py --profile draft`);
the full profile stays the default, and only the full profile can pass the
render-spec gate: a draft sidecar is flagged `draft_render` by the gate,
because a draft is a preview, not the contract look.

Nothing here is a guess: the levers were each measured on the PC before they
were kept (see docs/DESIGN-BIBLE.md for the numbers).
"""

GRADES = ("full", "lite", "off")

PROFILES = {
    "full": {
        "description": "the contract render: 1920x1080, full grade, ray tracing",
        "resolution": None,  # None means the contract canvas (workflow/style.json)
        "taa_samples": 24,
        "grade": "full",
        "raytracing": True,
        "fast_gi": True,
        "trade_offs": [],
    },
    "short": {
        "description": "vertical master for shorts: 1080x1920, full grade, ray tracing",
        "resolution": (1080, 1920),
        "taa_samples": 24,
        "grade": "full",
        "raytracing": True,
        "fast_gi": True,
        "trade_offs": [],
    },
    "short-draft": {
        "description": "fast vertical preview: 540x960, lite grade, no ray tracing",
        "resolution": (540, 960),
        "taa_samples": 12,
        "grade": "lite",
        "raytracing": False,
        "fast_gi": False,
        "trade_offs": ["a quarter of the pixels, no bloom, no screen-space ray tracing: a preview, not a master."],
    },
    "draft": {
        "description": "fast preview: 1280x720, lite grade, no ray tracing",
        "resolution": (1280, 720),
        "taa_samples": 12,
        "grade": "lite",
        "raytracing": False,
        "fast_gi": False,
        "trade_offs": [
            "1280x720 is 2.25x fewer pixels than 1920x1080: a softer image, "
            "labels and HUD text drawn from the same fractions of frame height "
            "but with fewer pixels behind them; fine on a laptop screen, not "
            "a master.",
            "lite grade keeps the AgX view transform, the look and the colour "
            "balance / S-curve, but drops the bloom and the vignette: the "
            "frame is flatter, glowing things do not glow and the eye is not "
            "pulled to the middle.",
            "12 TAA samples instead of 24: more shimmer and aliasing on "
            "moving edges, most visible on thin lines and text.",
            "no screen-space ray tracing and no fast GI: reflections and "
            "refraction read flatter, glass and glossy surfaces lose depth; "
            "the document/card scenes this episode is made of barely use "
            "either, which is why the lever is in the draft at all.",
        ],
    },
}


def resolve_profile(name, overrides=None):
    """-> a validated copy of the named profile, with CLI overrides applied.

    Overrides are the small knobs a probe or a user may turn without naming a
    whole new profile: grade, taa_samples, raytracing, fast_gi, resolution.
    Anything unknown or out of range is refused, not silently ignored: a
    profile that guessed would price a render it never does.
    """
    if name not in PROFILES:
        raise ValueError(f"unknown render profile {name!r}; expected one of "
                         + ", ".join(sorted(PROFILES)))
    profile = dict(PROFILES[name])
    profile["name"] = name
    for key, value in (overrides or {}).items():
        if key not in ("resolution", "taa_samples", "grade", "raytracing", "fast_gi"):
            raise ValueError(f"unknown render-profile override {key!r}")
        if key == "grade" and value not in GRADES:
            raise ValueError(f"unknown grade {value!r}; expected one of "
                             + ", ".join(GRADES))
        if key == "taa_samples" and (not isinstance(value, int) or value < 1):
            raise ValueError(f"taa_samples must be a positive integer, got {value!r}")
        if key == "resolution" and value is not None:
            if (not isinstance(value, tuple) or len(value) != 2
                    or not all(isinstance(v, int) and v > 0 for v in value)):
                raise ValueError(f"resolution must be (width, height) or None, got {value!r}")
        if key in ("raytracing", "fast_gi") and not isinstance(value, bool):
            raise ValueError(f"{key} must be a bool, got {value!r}")
        profile[key] = value
    return profile


def effective_canvas(profile, contract_canvas):
    """The canvas a profile renders at: its own resolution, or the contract's."""
    width, height = profile["resolution"] or (contract_canvas["width"],
                                              contract_canvas["height"])
    return {"width": width, "height": height, "fps": contract_canvas["fps"]}


def cost_tag(profile, contract_canvas):
    """The tag a cost file is named for: the canvas it measured, and the profile
    when it is not the full one. The full profile keeps the plain `1920x1080`
    tag, so every cost file written before profiles still reads."""
    canvas = effective_canvas(profile, contract_canvas)
    tag = f"{canvas['width']}x{canvas['height']}"
    return tag if profile["name"] == "full" else f"{tag}-{profile['name']}"
