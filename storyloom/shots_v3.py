"""Storyloom v3 shot planner + hard validator gates.

Core lesson from v2: an "event" counter that counts captions, labels and
overlay pulses can report 31.94 events/min while the viewer sees one locked
wide shot for 65 seconds.  This module therefore only credits events by
*magnitude*:

  micro  caption / label / overlay pulse / colour blink   (capped share)
  meso   mechanism state change inside the frame          (wave hits body,
         graph value jumps, part opens, number counts)
  macro  new scene, new scale, camera reframe, anchor transformation

A plan passes only if the *composition itself* keeps changing: shots, cuts,
scale changes, camera moves, scene diversity, hook density, explainer beat
per sentence.  Thresholds are anchored to the Keyframes REA dataset
(12 videos, ~/workspace/storyloom-rea/outputs/dataset.csv) and tightened
where REA's own counters are blind (composition persistence).

REA medians: events 18.86/min, cuts 5.79/min, still 14.5%, max still 0.55s,
easing 0.375s, hook 2 events/6s.  Keyframes achieves its density mostly by
continuous anchor transformation (macro -> wide -> diagram -> inside the
object), so v3 demands *more* setup changes than REA's hard-cut median.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
import statistics as st

SCALES = ["ECU", "CU", "MS", "WS", "XWS", "MACRO", "DIAGRAM"]
CAMERA_MOVES = ["locked", "push_in", "pull_back", "pan", "tilt", "orbit",
                "zoom_to_detail", "macro_track", "crane", "handheld"]
TRANSITIONS = ["cut", "match_cut", "zoom_through", "whip", "continuous"]
EXPLAINERS = ["diagram", "graph", "number", "cutaway", "comparison",
              "floorplan", "waveform", "timeline", "xray", "none"]


@dataclass
class Word:
    text: str
    start: float
    end: float


@dataclass
class Event:
    t: float
    word: str                 # narration word the event is locked to
    kind: str                 # e.g. wave_emit, graph_jump, scene_change
    magnitude: str            # micro | meso | macro


@dataclass
class Shot:
    id: int
    start: float
    end: float
    scene: str                # set / location / world
    scale: str                # ECU CU MS WS XWS MACRO DIAGRAM
    camera: str               # see CAMERA_MOVES
    transition_in: str = "cut"
    anchor_state: str = ""    # what the anchor object has become
    mechanism: str = ""       # the physical mechanism shown, not described
    explainer: str = "none"
    feeling: str = ""         # emotional beat (wonder, unease, relief...)
    sentence: int = 0
    events: list = field(default_factory=list)

    @property
    def dur(self):
        return self.end - self.start

    @property
    def setup(self):
        return (self.scene, self.scale)


# ---------------------------------------------------------------- planner
_SCALE_CYCLE = ["MACRO", "WS", "CU", "DIAGRAM", "MS", "ECU", "XWS", "CU"]
_CAMERA_CYCLE = ["push_in", "orbit", "zoom_to_detail", "pan",
                 "macro_track", "pull_back", "tilt", "crane"]
_EXPLAINER_CYCLE = ["cutaway", "graph", "number", "floorplan",
                    "waveform", "comparison", "xray", "diagram"]
_TRANSITION_CYCLE = ["cut", "match_cut", "zoom_through", "cut", "whip"]


def _content_words(words):
    stop = {"the", "a", "an", "and", "or", "of", "to", "in", "is", "it",
            "that", "this", "with", "for", "on", "are", "be", "as", "at"}
    return [w for w in words if w.text.strip(".,!?").lower() not in stop]


def plan_shots(sentences, hints=None, max_shot_s=4.2, hook_shots=3):
    """sentences: list[list[Word]] with real word timings.
    hints: optional per-sentence dicts {scene, scale, camera, mechanism,
    explainer, anchor_state, feeling, transition}.  Missing fields are
    filled from the grammar cycles so gates hold by construction; explicit
    hints always win (and the validator will catch bad hints).

    Rules enforced by construction:
      * hook (first 6s) is split into >= hook_shots shots
      * no shot longer than max_shot_s (split at a content word)
      * consecutive shots never share scene+scale
      * every sentence gets an explainer beat and meso events on content
        words; every shot change is a macro event on its first word
    """
    hints = hints or [{} for _ in sentences]
    shots, sid = [], 0
    for si, words in enumerate(sentences):
        if not words:
            continue
        h = hints[si] if si < len(hints) else {}
        start, end = words[0].start, words[-1].end
        # split points: hook density first, then max shot length
        bounds = [start]
        t = start
        while end - t > max_shot_s:
            t += max_shot_s
            bounds.append(t)
        if start < 6.0:  # hook: force extra setups inside first 6 seconds
            for ht in (1.6, 3.4, 5.0):
                if start < ht < min(end, 6.0):
                    bounds.append(ht)
        bounds = sorted(set(bounds)) + [end]
        # snap interior bounds to nearest word start (events lock to words)
        snapped = [bounds[0]]
        for b in bounds[1:-1]:
            snapped.append(min(words, key=lambda w: abs(w.start - b)).start)
        snapped.append(end)
        bounds = sorted(set(snapped))
        for bi in range(len(bounds) - 1):
            s, e = bounds[bi], bounds[bi + 1]
            if e - s < 0.4:
                continue
            shot_words = [w for w in words if s <= w.start < e] or words[:1]
            scale = h.get("scale") or _SCALE_CYCLE[sid % len(_SCALE_CYCLE)]
            scene = h.get("scene") or f"scene_{si}"
            if shots and (scene, scale) == shots[-1].setup:
                scale = _SCALE_CYCLE[(sid + 3) % len(_SCALE_CYCLE)]
            shot = Shot(
                id=sid, start=round(s, 3), end=round(e, 3), scene=scene,
                scale=scale,
                camera=h.get("camera") or _CAMERA_CYCLE[sid % len(_CAMERA_CYCLE)],
                transition_in=("cut" if sid == 0 else
                               h.get("transition") or
                               _TRANSITION_CYCLE[sid % len(_TRANSITION_CYCLE)]),
                anchor_state=h.get("anchor_state", ""),
                mechanism=h.get("mechanism", ""),
                explainer=(h.get("explainer") or
                           _EXPLAINER_CYCLE[si % len(_EXPLAINER_CYCLE)]),
                feeling=h.get("feeling", ""), sentence=si)
            # macro event: the setup change itself, on the shot's first word
            shot.events.append(Event(round(s, 3), shot_words[0].text,
                                     "setup_change", "macro"))
            # meso events: mechanism beats on content words, >=1 per ~1.4s
            last = s
            for w in _content_words(shot_words):
                if w.start - last >= 1.8:
                    shot.events.append(Event(round(w.start, 3), w.text,
                                             "mechanism_beat", "meso"))
                    last = w.start
            if len(shot.events) < 2:  # guarantee a meso beat per shot
                w = shot_words[len(shot_words) // 2]
                shot.events.append(Event(round(w.start, 3), w.text,
                                         "mechanism_beat", "meso"))
            shots.append(shot)
            sid += 1
    return shots


# ---------------------------------------------------------------- validator
@dataclass
class Gate:
    name: str
    value: float
    threshold: str
    passed: bool
    why: str


def validate(shots, duration_s, still_pct=0.0, max_still_s=0.0,
             measured_pixels_changed_4s_pct=None):
    """Hard gates.  Returns (passed: bool, gates: list[Gate], metrics: dict).
    Every threshold is documented in SCENE_GRAMMAR.md."""
    if not shots:
        return False, [Gate("shots_exist", 0, ">=1", False, "empty plan")], {}
    mins = duration_s / 60.0
    events = [e for s in shots for e in s.events]
    micro = [e for e in events if e.magnitude == "micro"]
    meso = [e for e in events if e.magnitude == "meso"]
    macro = [e for e in events if e.magnitude == "macro"]
    cuts = [s for s in shots[1:] if s.transition_in != "continuous"]
    setup_changes = sum(1 for a, b in zip(shots, shots[1:]) if a.setup != b.setup)
    scale_changes = sum(1 for a, b in zip(shots, shots[1:]) if a.scale != b.scale)
    moving_dur = sum(s.dur for s in shots if s.camera != "locked")
    macro_scale_dur = sum(s.dur for s in shots if s.scale in ("MACRO", "ECU"))
    # longest run of identical framing (same scene+scale, locked-ish chain)
    longest_same, run = 0.0, shots[0].dur
    for a, b in zip(shots, shots[1:]):
        run = run + b.dur if a.setup == b.setup else b.dur
        longest_same = max(longest_same, run)
    longest_same = max(longest_same, shots[0].dur)
    hook = [s for s in shots if s.start < 6.0]
    hook_macro = [e for e in macro if e.t < 6.0]
    sentences = sorted({s.sentence for s in shots})
    explainer_sentences = {s.sentence for s in shots if s.explainer != "none"}
    anchor_stages = len({s.anchor_state for s in shots if s.anchor_state})
    m = dict(
        duration_s=duration_s, shots=len(shots),
        shots_per_min=len(shots) / mins, cuts_per_min=len(cuts) / mins,
        setup_changes_per_min=setup_changes / mins,
        median_shot_s=st.median([s.dur for s in shots]),
        max_shot_s=max(s.dur for s in shots),
        longest_same_framing_s=longest_same,
        camera_move_share=moving_dur / duration_s,
        macro_ecu_share=macro_scale_dur / duration_s,
        distinct_scenes=len({s.scene for s in shots}),
        distinct_scales=len({s.scale for s in shots}),
        scale_changes=scale_changes,
        events_per_min=len(events) / mins,
        meso_macro_per_min=(len(meso) + len(macro)) / mins,
        macro_per_min=len(macro) / mins,
        micro_share=(len(micro) / len(events)) if events else 1.0,
        hook_shots=len(hook), hook_macro_events=len(hook_macro),
        first_event_t=min((e.t for e in events), default=99),
        still_pct=still_pct, max_still_s=max_still_s,
        explainer_sentence_share=(len(explainer_sentences) / len(sentences)
                                  if sentences else 0),
        anchor_stages=anchor_stages,
    )
    G = []
    def gate(name, value, thr, ok, why):
        G.append(Gate(name, round(float(value), 3), thr, bool(ok), why))
    gate("shots_per_min", m["shots_per_min"], ">=12", m["shots_per_min"] >= 12,
         "REA cuts median 5.79/min is hard cuts only; Keyframes reframes "
         "continuously, so setups must change >=12/min")
    gate("cuts_per_min", m["cuts_per_min"], ">=8", m["cuts_per_min"] >= 8,
         "above REA median 5.79, below its p75 15.6: real cut scenes")
    gate("setup_changes_per_min", m["setup_changes_per_min"], ">=10",
         m["setup_changes_per_min"] >= 10,
         "scene+scale must actually change, not just captions")
    gate("median_shot_s", m["median_shot_s"], "<=4.0", m["median_shot_s"] <= 4.0,
         "a 65s short needs ~17-24 shots")
    gate("max_shot_s", m["max_shot_s"], "<=6.0", m["max_shot_s"] <= 6.0,
         "no single setup may hold longer than one sentence")
    gate("longest_same_framing_s", longest_same, "<=5.0", longest_same <= 5.0,
         "THE v2 killer: same scene+scale chained = perceived stillness")
    gate("camera_move_share", m["camera_move_share"], ">=0.70",
         m["camera_move_share"] >= 0.70,
         "push/orbit/pan/zoom-to-detail on >=70% of runtime")
    gate("macro_ecu_share", m["macro_ecu_share"], ">=0.15",
         m["macro_ecu_share"] >= 0.15,
         "optics: macro/ECU detail is the Keyframes signature")
    gate("distinct_scenes", m["distinct_scenes"], ">=5",
         m["distinct_scenes"] >= 5, ">=5 worlds/sets per 60-70s short")
    gate("distinct_scales", m["distinct_scales"], ">=4",
         m["distinct_scales"] >= 4, "scale variety, not one wide shot")
    gate("scale_changes", scale_changes, ">=8", scale_changes >= 8,
         "zoom-in/out rhythm across the short")
    gate("events_per_min", m["events_per_min"], ">=18.86",
         m["events_per_min"] >= 18.86, "REA median events/min")
    gate("meso_macro_per_min", m["meso_macro_per_min"], ">=12",
         m["meso_macro_per_min"] >= 12,
         "mechanism+setup events only; captions do not count here")
    gate("macro_per_min", m["macro_per_min"], ">=6", m["macro_per_min"] >= 6,
         "a composition-level change at least every 10s")
    gate("micro_share", m["micro_share"], "<=0.40", m["micro_share"] <= 0.40,
         "caption/label/pulse events capped: the v2 inflation path")
    gate("hook_shots_6s", len(hook), ">=3", len(hook) >= 3,
         "hook = 3 setups in 6s (REA median only 2 events/6s: beat it)")
    gate("hook_macro_events_6s", len(hook_macro), ">=2", len(hook_macro) >= 2,
         "hook must reframe, not just start talking")
    gate("first_event_t", m["first_event_t"], "<=0.5", m["first_event_t"] <= 0.5,
         "something happens in the first half second")
    gate("still_pct", still_pct, "<=15", still_pct <= 15,
         "REA median still 14.5%")
    gate("max_still_s", max_still_s, "<=0.8", max_still_s <= 0.8,
         "REA median max still 0.55s")
    gate("explainer_sentence_share", m["explainer_sentence_share"], "==1.0",
         m["explainer_sentence_share"] >= 0.999,
         "every sentence shows its mechanism (over-explained)")
    gate("anchor_stages", anchor_stages, ">=5", anchor_stages >= 5,
         "anchor object transforms through >=5 states")
    if measured_pixels_changed_4s_pct is not None:
        gate("measured_pixels_changed_4s_pct", measured_pixels_changed_4s_pct,
             ">=20", measured_pixels_changed_4s_pct >= 20,
             "rendered proof: frames 4s apart must differ in >=20% of "
             "pixels (v2 measured 7.95% median)")
    return all(g.passed for g in G), G, m


def shots_to_dicts(shots):
    return [asdict(s) for s in shots]
