"""Storyloom v4 motivation-manifest schema constants.

The manifest is the contract between narration and production: every
production event (shot, cut, camera move, zoom, visual change, SFX, music
change) must declare *why* it exists, in machine-checkable form, before it
is allowed to exist in a render.  This module only holds the vocabulary;
:mod:`motivation.validator` holds the hard gates.

Design rules (Θανάσης, v4):
  * motivated / deterministic everything -- no event without a cause;
  * acceptance criteria are hard gates -- a gate either passes or the
    manifest FAILS, there is no warning tier;
  * a claim that is not reflected in the declared state delta is not a
    motivation, it is a label.  The validator therefore checks declared
    reasons against the actual continuity delta, not against prose alone.
"""

from __future__ import annotations

SCHEMA_VERSION = "4.0"

EVENT_TYPES = ("shot", "cut", "camera", "zoom", "visual", "sfx", "music")

#: Types that may change the depicted world / framing.  Audio types must not.
VISUAL_TYPES = ("shot", "cut", "camera", "zoom", "visual")
AUDIO_TYPES = ("sfx", "music")

#: Why an event happens.  Note what is deliberately absent: "emphasis",
#: "energy", "engagement", "beat", "visual_interest".  Those are the v3
#: random-event motivations; they explain nothing and are rejected.
CAUSE_KINDS = (
    "narration_claim",    # the spoken claim must become visible/audible
    "question_opened",    # narration opens a question the image must pose
    "question_answered",  # narration answers it; image must show the answer
    "physical_action",    # something in the world acts (moves, emits, hits)
    "reveal_of_hidden",   # a hidden layer/object becomes visible
    "scale_inspection",   # we must inspect a smaller/larger scale to explain
    "space_change",       # the story moves to another space
    "time_passage",       # the story moves to another time
    "meaning_turn",       # the meaning/emotion of the narration turns
)

#: What the viewer is supposed to understand because the event happened.
MEANING_KINDS = (
    "establish_context",
    "reveal_mechanism",
    "raise_question",
    "answer_question",
    "show_consequence",
    "show_contrast",
    "provide_proof",
    "emotional_turn",
    "summarise",
)

#: Physical model that makes the depicted transition plausible.  Every event
#: declares one, including cuts (spatial_continuity: the new space and its
#: objects pre-exist; nothing teleports inside the world) and music
#: (acoustic: a real arrangement change, not a random track swap).
PHYSICS_MODELS = (
    "electromagnetic",     # waves, fields, radio propagation
    "signal_processing",   # sampling, CSI, reconstruction, computation
    "rigid_motion",        # bodies/objects moving through space
    "gravity",
    "collision",
    "fluid",
    "camera_optics",       # dolly/orbit/focal change; world itself unchanged
    "spatial_continuity",  # cut to a pre-existing space/time
    "acoustic",            # sound produced by a physical source / arrangement
)

#: Which physics models are compatible with each event type.  A camera move
#: explained by "electromagnetic" is a label, not physics: FAIL.
PHYSICS_BY_TYPE = {
    "shot": ("camera_optics", "spatial_continuity", "rigid_motion",
             "electromagnetic", "signal_processing"),
    "cut": ("spatial_continuity", "camera_optics"),
    "camera": ("camera_optics",),
    "zoom": ("camera_optics",),
    "visual": ("electromagnetic", "signal_processing", "rigid_motion",
               "gravity", "collision", "fluid"),
    "sfx": ("acoustic", "collision", "rigid_motion", "fluid",
            "electromagnetic"),
    "music": ("acoustic",),
}

#: The only legitimate reasons to move a camera (Θανάσης gate).
CAMERA_REASONS = ("reveal", "follow", "detail")
#: A zoom cannot "follow"; it inspects or reveals.
ZOOM_REASONS = ("reveal", "detail")

#: Camera reason -> cause kinds that can actually justify it.
CAMERA_CAUSES = {
    "reveal": ("reveal_of_hidden", "narration_claim"),
    "follow": ("physical_action",),
    "detail": ("scale_inspection", "narration_claim"),
}

#: The only legitimate reasons to cut (Θανάσης gate), each verified against
#: the actual continuity-state delta.
CUT_CHANGES = ("space", "time", "scale", "question")
CUT_CAUSES = {
    "space": ("space_change", "narration_claim"),
    "time": ("time_passage",),
    "scale": ("scale_inspection", "narration_claim"),
    "question": ("question_opened", "question_answered"),
}

SHOT_PURPOSES = ("establish", "re_establish", "contrast")
VISUAL_TRANSFORMATIONS = (
    "emission", "reflection", "deformation", "reconstruction",
    "state_change", "reveal",
)

#: Physical actions that can produce an SFX.  "whoosh" is not one of them:
#: an SFX needs a source object performing a physical action.
SFX_ACTIONS = (
    "impact", "friction", "switch_click", "airflow", "footsteps",
    "electronic_emission", "vibration", "liquid_flow", "mechanical_motion",
    "breathing",
)

MUSIC_PARAMETERS = ("tempo", "harmony", "instrumentation", "dynamics",
                    "texture")
#: A music change is only motivated by a turn in meaning.
MUSIC_MEANING_KINDS = ("emotional_turn", "show_contrast",
                       "answer_question", "raise_question",
                       "show_consequence")

SHOT_SCALES = ("extreme_wide", "wide", "medium", "close", "macro",
               "extreme_macro")

#: How an object delta is explained.  Any appear / disappear / move /
#: transform not covered by one of these, compatible with the event type,
#: is a continuity break (teleport).
EXPLAINED_MECHANISMS = (
    "enter_frame",       # walked / moved in from outside the frame
    "exit_frame",        # walked / moved out
    "occlusion_reveal",  # was there, hidden behind/inside something
    "physical_motion",   # moved through world space along a path
    "transformation",    # changed state by a physical process
    "emission",          # emitted by a present source object
    "cut_space_change",  # different pre-existing space after a cut
)

#: Minimum description lengths (words).  Shorter than this cannot state a
#: cause; it can only label one.
MIN_CAUSE_WORDS = 6
MIN_MEANING_WORDS = 6
MIN_PHYSICS_WORDS = 5

#: Phrases that mark a motivation as decorative filler.  Deterministic
#: lexicon gate: if the "cause" is that it looks/feels good, there is no
#: cause.  Matched on normalised text.
VAGUE_PHRASES = (
    "looks cool", "look cool", "for energy", "adds energy", "more dynamic",
    "dynamic feel", "keep attention", "keeps attention", "engaging",
    "visual interest", "for variety", "random", "feels good",
    "nice transition", "smooth transition", "to spice", "eye candy",
    "because beat", "because the beat", "on the beat", "for pacing",
    "fills time",
)

#: Trigger-word sync: the event timestamp must sit on its trigger word.
#: Slight anticipation is allowed for cuts landing on the word; a long lag
#: means the event is not actually triggered by that word.
TRIGGER_EARLY_TOLERANCE_S = 0.05
TRIGGER_LATE_TOLERANCE_S = 0.35

#: A declared scale cut must really change scale by at least this ratio.
MIN_SCALE_CUT_RATIO = 1.5
#: A zoom must really change focal length by at least this ratio
#: (or change shot scale).
MIN_ZOOM_RATIO = 1.25

TOP_LEVEL_KEYS = frozenset({
    "schema_version", "video_id", "duration_s", "transcript", "objects",
    "initial_state", "events",
})
EVENT_KEYS = frozenset({
    "id", "type", "timestamp_s", "trigger_word", "trigger_word_index",
    "cause", "meaning", "continuity", "physics", "motivation",
})
STATE_KEYS = frozenset({
    "space", "time", "scale", "question", "framing", "objects",
})
FRAMING_KEYS = frozenset({"shot_scale", "camera_zone", "focal_mm"})
OBJECT_STATE_KEYS = frozenset({"present", "zone", "state"})
