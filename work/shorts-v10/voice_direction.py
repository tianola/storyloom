"""Storyloom v10 voice direction: one justified emotion per beat.

Thanasis verdict on v9 (2026-12-20): voice/speed confused and tired
him.  Measured cause: Kokoro af_heart at speed 1.25, 179.23 wpm,
lines concatenated with NO directed pause (largest inter-word gap
in the v9 marks is 108 ms).  v10 keeps the exact script, events,
visuals, HUD, animation, scale, explainer and loops; only the voice
performance and therefore timing change.

Direction rules (research: workspace/storyloom-v10/research/
voice-tts-online.md):
- one emotion per beat, one climax per paragraph; intensity mostly
  0.3-0.65, never theatrical screaming for an explainer;
- pauses have a cause: question, number/name, reveal, payoff;
- overall rate 145-160 wpm including pauses, articulation faster
  inside the phrase so the voice never drags;
- fear/terror = slower, quieter, breath before, longer silence
  after; joy/relief = brighter pitch, slightly brisker;
  sadness = lower pitch, softer energy, longer vowel endings via
  slower pace; surprise = energy/pitch lift then a real stop.
Each row carries the translation for every candidate engine so the
A/B compares the same direction, not different scripts:
  kokoro_speed / pitch_st / gain_db   directed Kokoro prosody
  exaggeration / cfg_weight           Chatterbox original
  turbo_tag                           Chatterbox Turbo paralinguistic
pause_after_ms is the exact silence inserted in the timeline after
the line (model trailing silence is trimmed first, so the gap the
listener hears is the directed gap).  breath_before is a soft
inhale placed in the pause before the line, only where the body
would really breathe: before a reveal, a fear beat, the payoff.
"""
from __future__ import annotations

# line, emotion, intensity, kokoro_speed, pitch_st, gain_db,
# pause_after_ms, breath_before, exaggeration, cfg_weight, turbo_tag,
# emphasis, reason
_ROWS = [
    (1, "unease", 0.55, 1.17, 0.3, 0.5, 360, False, 0.55, 0.45, "",
     ["inside", "no camera", "moving"],
     "hook contradiction: body inside a signal, uneasy curiosity"),
    (2, "curiosity", 0.50, 1.16, 0.5, 0.5, 520, False, 0.50, 0.45, "",
     ["read you back"],
     "real question, pitch must rise and then stop for the answer"),
    (3, "clarity", 0.35, 1.15, 0.0, 0.0, 300, False, 0.40, 0.50, "",
     ["just your body"],
     "correction of the face/name fear, calm and plain"),
    (4, "neutral", 0.30, 1.16, 0.0, 0.0, 260, False, 0.35, 0.50, "",
     ["bounces"],
     "mechanism list, steady so each surface lands"),
    (5, "neutral", 0.30, 1.15, 0.0, 0.0, 300, False, 0.35, 0.50, "",
     ["measures", "decode"],
     "mechanism, receiver does the work"),
    (6, "curiosity", 0.45, 1.13, 0.2, 0.3, 440, False, 0.45, 0.45, "",
     ["channel state information", "CSI"],
     "naming moment: slower, name gets weight, pause after"),
    (7, "joy", 0.45, 1.18, 0.4, 0.6, 300, False, 0.50, 0.45, "",
     ["changes instantly"],
     "movement proof, alive and brisker"),
    (8, "surprise", 0.55, 1.13, 0.4, 0.3, 380, True, 0.55, 0.42, "[breath]",
     ["Even breathing"],
     "even breathing bends it: soft surprise, breath is the topic"),
    (9, "surprise", 0.55, 1.15, 0.3, 0.5, 340, False, 0.55, 0.45, "",
     ["already", "motion alerts"],
     "already in gateways: present-day stakes"),
    (10, "fear", 0.50, 1.12, -0.3, -0.3, 480, False, 0.55, 0.40, "",
     ["No lens", "no microphone"],
     "negation list, quieter: sensing without the usual sensors"),
    (11, "curiosity", 0.55, 1.14, 0.3, 0.4, 640, True, 0.55, 0.42, "[breath]",
     ["much further"],
     "escalation re-hook, long stop before the skeleton reveal"),
    (12, "surprise", 0.70, 1.11, 0.5, 0.8, 600, False, 0.70, 0.38, "[gasp]",
     ["walking skeleton"],
     "reveal: reflections became a skeleton, then silence"),
    (13, "terror", 0.75, 1.09, -0.2, -0.2, 540, True, 0.72, 0.35, "[breath]",
     ["through a wall", "nothing"],
     "through-wall peak, controlled fear, never a scream"),
    (14, "relief", 0.45, 1.14, 0.1, 0.0, 340, False, 0.45, 0.45, "[sigh]",
     ["not your router", "thousand times weaker"],
     "honest limit, exhale: it was a custom radio"),
    (15, "surprise", 0.60, 1.13, 0.4, 0.5, 300, False, 0.60, 0.42, "",
     ["real Wi-Fi", "twenty-four regions"],
     "real Wi-Fi number beat, count must be heard clearly"),
    (16, "neutral", 0.35, 1.14, 0.0, 0.0, 280, False, 0.40, 0.48, "",
     ["three transmitters", "three receivers"],
     "technical setup, even pace for the numbers"),
    (17, "sadness", 0.45, 1.11, -0.5, -0.5, 380, False, 0.45, 0.40, "[sigh]",
     ["not your living room"],
     "disappointment caveat: lab only, softer and lower"),
    (18, "neutral", 0.35, 1.13, -0.1, -0.2, 300, False, 0.40, 0.45, "",
     ["training", "placement", "access"],
     "requirements list, grounded"),
    (19, "joy", 0.55, 1.15, 0.4, 0.5, 600, False, 0.55, 0.45, "[chuckle]",
     ["not secretly filming you"],
     "reassurance with warmth, then a stop before the turn"),
    (20, "surprise", 0.60, 1.12, 0.3, 0.5, 340, True, 0.60, 0.40, "[breath]",
     ["September twenty twenty-five", "official standard"],
     "date + standard: the stakes become official"),
    (21, "neutral", 0.35, 1.13, 0.0, 0.0, 300, False, 0.40, 0.48, "",
     ["request measurements", "exchange feedback"],
     "what the standard actually does, plainly"),
    (22, "clarity", 0.40, 1.11, 0.1, 0.2, 400, False, 0.45, 0.42, "",
     ["IEEE 802.11bf"],
     "standard name, slowest technical line, pause after"),
    (23, "joy", 0.55, 1.16, 0.5, 0.6, 340, False, 0.55, 0.45, "",
     ["wellness", "security"],
     "genuine benefit, brighter colour"),
    (24, "sadness", 0.65, 1.10, -0.6, -0.6, 640, True, 0.60, 0.36, "[sigh]",
     ["routines", "private spaces"],
     "cost: private routines become data, low and slow, long stop"),
    (25, "fear", 0.70, 1.10, -0.3, -0.2, 540, False, 0.68, 0.36, "[breath]",
     ["never the only way", "watch rooms"],
     "payoff fear: camera was never the only way"),
    (26, "wonder", 0.60, 1.12, 0.3, 0.4, 760, True, 0.60, 0.40, "[breath]",
     ["room itself becomes the sensor"],
     "bookend payoff, longest stop before the final question"),
    (27, "fear", 0.70, 1.11, 0.2, 0.3, 0, False, 0.65, 0.38, "",
     ["who reads that fingerprint", "who controls the switch"],
     "closing question left open, fear inside curiosity"),
]

FIELDS = ("line", "emotion", "intensity", "kokoro_speed", "pitch_st",
          "gain_db", "pause_after_ms", "breath_before", "exaggeration",
          "cfg_weight", "turbo_tag", "emphasis", "reason")

DIRECTION = [dict(zip(FIELDS, row)) for row in _ROWS]
BY_LINE = {d["line"]: d for d in DIRECTION}

# A/B sample: same script lines for every candidate engine, chosen
# to cover hook, question, reveal, terror, relief, sadness, payoff.
AB_LINES = [1, 2, 12, 13, 19, 24, 27]

TARGET_WPM = (145.0, 160.0)          # overall, pauses included
TARGET_ARTICULATION_WPM = (155.0, 180.0)


def validate(lines: list[str]) -> list[str]:
    """Direction must cover the script exactly, with caused pauses."""
    failures = []
    if len(DIRECTION) != len(lines):
        failures.append(f"direction rows {len(DIRECTION)} != "
                        f"script lines {len(lines)}")
    for d in DIRECTION:
        if not d["reason"].strip():
            failures.append(f"L{d['line']} emotion without reason")
        if not 0.0 < d["intensity"] <= 0.85:
            failures.append(f"L{d['line']} intensity {d['intensity']} "
                            "outside non-theatrical band")
        if d["line"] < len(lines) and d["pause_after_ms"] < 240:
            failures.append(f"L{d['line']} pause {d['pause_after_ms']}ms "
                            "too short to close the meaning")
        if d["pause_after_ms"] > 900:
            failures.append(f"L{d['line']} pause {d['pause_after_ms']}ms "
                            "breaks the flow")
    return failures
