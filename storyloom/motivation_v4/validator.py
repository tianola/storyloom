"""Hard-gate validator for Storyloom v4 motivation manifests.

Every gate is binary.  There is no warning tier and no score: a manifest
with one unmotivated event FAILS, with the gate and the event named.
The validator never raises on bad input -- malformed input is a FAIL with
named gates, not a crash -- and it is pure stdlib / deterministic:
same manifest in, same verdict out, on any machine.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any

from . import schema as S


@dataclass(frozen=True)
class Failure:
    gate: str
    event_id: str | None
    message: str

    def __str__(self) -> str:
        where = self.event_id or "<manifest>"
        return f"FAIL [{self.gate}] {where}: {self.message}"


@dataclass
class ValidationResult:
    failures: list[Failure] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.failures

    def gate_codes(self) -> list[str]:
        return sorted({f.gate for f in self.failures})

    def format_text(self) -> str:
        if self.passed:
            return "PASS: every event is motivated; all v4 gates green."
        lines = [f"FAIL: {len(self.failures)} gate failure(s)"]
        lines += [str(f) for f in self.failures]
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "failure_count": len(self.failures),
            "gates_failed": self.gate_codes(),
            "failures": [
                {"gate": f.gate, "event_id": f.event_id, "message": f.message}
                for f in self.failures
            ],
        }


# --------------------------------------------------------------------------
# Normalisation helpers
# --------------------------------------------------------------------------

def _norm_word(word: Any) -> str:
    if not isinstance(word, str):
        return ""
    text = unicodedata.normalize("NFKC", word).casefold()
    return re.sub(r"[^\w']+", "", text, flags=re.UNICODE).strip("'")


def _norm_text(text: Any) -> str:
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"[^\w\s']+", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def _words(text: Any) -> list[str]:
    return _norm_text(text).split()


def _is_num(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# --------------------------------------------------------------------------
# Validator
# --------------------------------------------------------------------------

class _Validator:
    def __init__(self, manifest: Any) -> None:
        self.manifest = manifest
        self.failures: list[Failure] = []
        self.transcript: list[dict[str, Any]] = []
        self.object_ids: set[str] = set()
        self.duration: float | None = None

    def fail(self, gate: str, event_id: str | None, message: str) -> None:
        self.failures.append(Failure(gate, event_id, message))

    # -- top level ---------------------------------------------------------
    def run(self) -> ValidationResult:
        m = self.manifest
        if not isinstance(m, dict):
            self.fail("M4-SCHEMA-ROOT", None,
                      f"manifest must be a JSON object, got {type(m).__name__}")
            return ValidationResult(self.failures)

        for key in sorted(set(m) - S.TOP_LEVEL_KEYS):
            if not key.startswith("x_"):
                self.fail("M4-UNKNOWN-FIELD", None,
                          f"unknown top-level field {key!r} "
                          "(extension fields must start with 'x_')")
        for key in ("schema_version", "video_id", "duration_s",
                    "transcript", "objects", "events"):
            if key not in m:
                self.fail("M4-MISSING-FIELD", None,
                          f"required top-level field {key!r} is missing")

        if m.get("schema_version") != S.SCHEMA_VERSION:
            self.fail("M4-SCHEMA-VERSION", None,
                      f"schema_version must be {S.SCHEMA_VERSION!r}, "
                      f"got {m.get('schema_version')!r}")
        if not isinstance(m.get("video_id"), str) or not m["video_id"].strip():
            self.fail("M4-INVALID-TYPE", None, "video_id must be a non-empty string")
        if _is_num(m.get("duration_s")) and m["duration_s"] > 0:
            self.duration = float(m["duration_s"])
        elif "duration_s" in m:
            self.fail("M4-INVALID-TYPE", None, "duration_s must be a positive number")

        self._check_transcript(m.get("transcript"))
        self._check_objects(m.get("objects"))

        events = m.get("events")
        if not isinstance(events, list) or not events:
            self.fail("M4-INVALID-TYPE", None, "events must be a non-empty list")
            return ValidationResult(self.failures)

        initial = m.get("initial_state")
        if initial is not None:
            self._check_state(initial, None, "initial_state")

        seen_ids: set[str] = set()
        seen_causes: dict[str, str] = {}
        seen_meanings: dict[str, str] = {}
        prev_timestamp: float | None = None
        prev_to_state: Any = initial  # chain anchor for the first event

        for position, event in enumerate(events):
            if not isinstance(event, dict):
                self.fail("M4-INVALID-TYPE", None,
                          f"events[{position}] must be an object")
                prev_to_state = None
                continue
            event_id = event.get("id") if isinstance(event.get("id"), str) \
                else f"<events[{position}]>"
            prev_timestamp, prev_to_state = self._check_event(
                event, event_id, seen_ids, seen_causes, seen_meanings,
                prev_timestamp, prev_to_state)

        return ValidationResult(self.failures)

    def _check_transcript(self, transcript: Any) -> None:
        if not isinstance(transcript, list) or not transcript:
            self.fail("M4-TRANSCRIPT", None,
                      "transcript must be a non-empty list of timed words; "
                      "without it no trigger word can be verified")
            return
        prev_start = -1.0
        for i, entry in enumerate(transcript):
            if not isinstance(entry, dict) or \
                    set(entry) - {"word", "start_s", "end_s"} or \
                    not isinstance(entry.get("word"), str) or \
                    not _norm_word(entry.get("word")) or \
                    not _is_num(entry.get("start_s")) or \
                    not _is_num(entry.get("end_s")):
                self.fail("M4-TRANSCRIPT", None,
                          f"transcript[{i}] must be "
                          "{word, start_s, end_s} with a real word")
                continue
            if entry["end_s"] <= entry["start_s"]:
                self.fail("M4-TRANSCRIPT", None,
                          f"transcript[{i}] {entry['word']!r} ends before it starts")
            if entry["start_s"] < prev_start:
                self.fail("M4-TRANSCRIPT", None,
                          f"transcript[{i}] {entry['word']!r} is out of time order")
            if self.duration is not None and entry["end_s"] > self.duration + 0.001:
                self.fail("M4-TRANSCRIPT", None,
                          f"transcript[{i}] {entry['word']!r} ends after duration_s")
            prev_start = float(entry["start_s"])
            self.transcript.append(entry)

    def _check_objects(self, objects: Any) -> None:
        if not isinstance(objects, list) or not objects:
            self.fail("M4-OBJECT-REGISTRY", None,
                      "objects must be a non-empty registry of tracked objects")
            return
        for i, obj in enumerate(objects):
            if not isinstance(obj, dict) or \
                    not isinstance(obj.get("id"), str) or not obj["id"].strip() or \
                    not isinstance(obj.get("label"), str) or not obj["label"].strip():
                self.fail("M4-OBJECT-REGISTRY", None,
                          f"objects[{i}] must have non-empty id and label")
                continue
            if obj["id"] in self.object_ids:
                self.fail("M4-OBJECT-REGISTRY", None,
                          f"duplicate object id {obj['id']!r}")
            self.object_ids.add(obj["id"])

    # -- state -------------------------------------------------------------
    def _check_state(self, state: Any, event_id: str | None, where: str) -> bool:
        """Structural check of a continuity state. Returns True if usable."""
        if not isinstance(state, dict):
            self.fail("M4-STATE-INCOMPLETE", event_id,
                      f"{where} must be a continuity state object")
            return False
        ok = True
        for key in sorted(set(state) - S.STATE_KEYS):
            self.fail("M4-UNKNOWN-FIELD", event_id,
                      f"{where}: unknown state field {key!r}")
            ok = False
        for key in sorted(S.STATE_KEYS - set(state)):
            self.fail("M4-STATE-INCOMPLETE", event_id,
                      f"{where}: missing state field {key!r}")
            ok = False
        for key in ("space", "time", "question"):
            if key in state and (not isinstance(state[key], str)
                                 or not state[key].strip()):
                self.fail("M4-STATE-INCOMPLETE", event_id,
                          f"{where}.{key} must be a non-empty string")
                ok = False
        if "scale" in state and not (_is_num(state["scale"]) and state["scale"] > 0):
            self.fail("M4-STATE-INCOMPLETE", event_id,
                      f"{where}.scale must be a positive number")
            ok = False
        framing = state.get("framing")
        if not isinstance(framing, dict) or \
                set(framing) != set(S.FRAMING_KEYS) or \
                framing.get("shot_scale") not in S.SHOT_SCALES or \
                not isinstance(framing.get("camera_zone"), str) or \
                not framing.get("camera_zone", "").strip() or \
                not (_is_num(framing.get("focal_mm")) and framing["focal_mm"] > 0):
            self.fail("M4-STATE-INCOMPLETE", event_id,
                      f"{where}.framing must be {{shot_scale in {S.SHOT_SCALES}, "
                      "camera_zone, focal_mm > 0}")
            ok = False
        objects = state.get("objects")
        if not isinstance(objects, dict):
            self.fail("M4-STATE-INCOMPLETE", event_id,
                      f"{where}.objects must map every registered object to its state")
            return False
        # Every registered object, explicitly, in every state: an object
        # omitted from a state is a silent disappearance, i.e. a teleport
        # the manifest refused to declare.
        if self.object_ids and set(objects) != self.object_ids:
            missing = sorted(self.object_ids - set(objects))
            extra = sorted(set(objects) - self.object_ids)
            self.fail("M4-STATE-INCOMPLETE", event_id,
                      f"{where}.objects must list every registered object "
                      f"(missing={missing}, unregistered={extra})")
            ok = False
        for oid, ostate in objects.items():
            if not isinstance(ostate, dict) or \
                    set(ostate) != set(S.OBJECT_STATE_KEYS) or \
                    not isinstance(ostate.get("present"), bool) or \
                    not isinstance(ostate.get("zone"), str) or \
                    not isinstance(ostate.get("state"), str) or \
                    (ostate.get("present") and
                     (not ostate["zone"].strip() or not ostate["state"].strip())):
                self.fail("M4-STATE-INCOMPLETE", event_id,
                          f"{where}.objects[{oid!r}] must be "
                          "{present: bool, zone, state} (zone/state required "
                          "when present)")
                ok = False
        return ok

    # -- one event ---------------------------------------------------------
    def _check_event(self, event, event_id, seen_ids, seen_causes,
                     seen_meanings, prev_timestamp, prev_to_state):
        for key in sorted(set(event) - S.EVENT_KEYS):
            if not key.startswith("x_"):
                self.fail("M4-UNKNOWN-FIELD", event_id,
                          f"unknown event field {key!r} "
                          "(extension fields must start with 'x_')")
        for key in sorted(S.EVENT_KEYS - set(event)):
            self.fail("M4-MISSING-FIELD", event_id,
                      f"required event field {key!r} is missing; an event "
                      "without full motivation does not exist in v4")

        if isinstance(event.get("id"), str):
            if event["id"] in seen_ids:
                self.fail("M4-DUPLICATE-ID", event_id,
                          f"duplicate event id {event['id']!r}")
            seen_ids.add(event["id"])
        else:
            self.fail("M4-INVALID-TYPE", event_id, "id must be a string")

        etype = event.get("type")
        if etype not in S.EVENT_TYPES:
            self.fail("M4-INVALID-ENUM", event_id,
                      f"type must be one of {S.EVENT_TYPES}, got {etype!r}")
            etype = None

        timestamp = event.get("timestamp_s")
        if _is_num(timestamp):
            timestamp = float(timestamp)
            if timestamp < 0 or (self.duration is not None
                                 and timestamp > self.duration):
                self.fail("M4-TIMESTAMP-RANGE", event_id,
                          f"timestamp_s {timestamp} outside [0, duration_s]")
            if prev_timestamp is not None and timestamp < prev_timestamp:
                self.fail("M4-TIMESTAMP-ORDER", event_id,
                          "events must be ordered by timestamp_s")
            prev_timestamp = timestamp
        else:
            self.fail("M4-INVALID-TYPE", event_id, "timestamp_s must be a number")
            timestamp = None

        trigger_word = self._check_trigger(event, event_id, timestamp)
        cause = event.get("cause") if isinstance(event.get("cause"), dict) else {}
        meaning = event.get("meaning") if isinstance(event.get("meaning"), dict) else {}
        physics = event.get("physics") if isinstance(event.get("physics"), dict) else {}
        motivation = event.get("motivation") \
            if isinstance(event.get("motivation"), dict) else {}
        continuity = event.get("continuity") \
            if isinstance(event.get("continuity"), dict) else {}
        from_state, to_state = continuity.get("from"), continuity.get("to")
        from_ok = self._check_state(from_state, event_id, "continuity.from") \
            if "from" in continuity else False
        to_ok = self._check_state(to_state, event_id, "continuity.to") \
            if "to" in continuity else False
        if "from" not in continuity or "to" not in continuity:
            self.fail("M4-STATE-INCOMPLETE", event_id,
                      "continuity must declare both 'from' and 'to' states")
        explained = continuity.get("explained_changes", [])
        if not isinstance(explained, list):
            self.fail("M4-EXPLAINED-CHANGE-INVALID", event_id,
                      "continuity.explained_changes must be a list")
            explained = []

        self._check_motivation_text(event_id, cause, meaning, physics,
                                    trigger_word, motivation,
                                    seen_causes, seen_meanings)
        if etype is not None:
            self._check_physics(event_id, etype, physics)
            if from_ok and to_ok:
                self._check_continuity(event_id, etype, motivation, cause,
                                       from_state, to_state, explained,
                                       prev_to_state)
                self._check_type_gate(event_id, etype, motivation, cause,
                                      meaning, from_state, to_state)
            else:
                # Still name the type gate: a camera move with no usable
                # continuity has no demonstrated reason either.
                self._check_type_gate(event_id, etype, motivation, cause,
                                      meaning, None, None)

        return prev_timestamp, (to_state if to_ok else None)

    def _check_trigger(self, event, event_id, timestamp) -> str:
        word = event.get("trigger_word")
        index = event.get("trigger_word_index")
        if not isinstance(word, str) or not _norm_word(word) or \
                not isinstance(index, int) or isinstance(index, bool):
            self.fail("M4-TRIGGER-NOT-IN-TRANSCRIPT", event_id,
                      "trigger_word and integer trigger_word_index are "
                      "required; every event is triggered by a spoken word")
            return _norm_word(word)
        if not (0 <= index < len(self.transcript)):
            self.fail("M4-TRIGGER-NOT-IN-TRANSCRIPT", event_id,
                      f"trigger_word_index {index} is outside the transcript "
                      f"({len(self.transcript)} words); trigger {word!r} "
                      "cannot be verified as spoken")
            return _norm_word(word)
        spoken = self.transcript[index]
        if _norm_word(spoken["word"]) != _norm_word(word):
            self.fail("M4-TRIGGER-NOT-IN-TRANSCRIPT", event_id,
                      f"trigger_word {word!r} does not match transcript[{index}] "
                      f"{spoken['word']!r}; the event is triggered by a word "
                      "that is not spoken there")
            return _norm_word(word)
        if timestamp is not None:
            start = float(spoken["start_s"])
            if not (start - S.TRIGGER_EARLY_TOLERANCE_S <= timestamp
                    <= start + S.TRIGGER_LATE_TOLERANCE_S):
                self.fail("M4-TRIGGER-SYNC", event_id,
                          f"timestamp_s {timestamp:.3f} is not on trigger word "
                          f"{word!r} (starts {start:.3f}s; allowed "
                          f"-{S.TRIGGER_EARLY_TOLERANCE_S}/"
                          f"+{S.TRIGGER_LATE_TOLERANCE_S}s)")
        return _norm_word(word)

    def _check_motivation_text(self, event_id, cause, meaning, physics,
                               trigger_word, motivation,
                               seen_causes, seen_meanings) -> None:
        if cause.get("kind") not in S.CAUSE_KINDS or \
                len(_words(cause.get("description"))) < S.MIN_CAUSE_WORDS:
            self.fail("M4-CAUSE-INCOMPLETE", event_id,
                      f"cause must be {{kind in {S.CAUSE_KINDS}, description "
                      f">= {S.MIN_CAUSE_WORDS} words}}; got kind="
                      f"{cause.get('kind')!r}")
        if meaning.get("kind") not in S.MEANING_KINDS or \
                len(_words(meaning.get("description"))) < S.MIN_MEANING_WORDS:
            self.fail("M4-MEANING-INCOMPLETE", event_id,
                      f"meaning must be {{kind in {S.MEANING_KINDS}, "
                      f"description >= {S.MIN_MEANING_WORDS} words}}; got "
                      f"kind={meaning.get('kind')!r}")

        cause_norm = _norm_text(cause.get("description"))
        meaning_norm = _norm_text(meaning.get("description"))
        if cause_norm and cause_norm == meaning_norm:
            self.fail("M4-CAUSE-MEANING-IDENTICAL", event_id,
                      "cause and meaning are the same sentence; why it "
                      "happens and what it teaches are different claims")
        for label, text in (("cause", cause_norm), ("meaning", meaning_norm),
                            ("physics", _norm_text(physics.get("description")))):
            for phrase in S.VAGUE_PHRASES:
                if phrase in text:
                    self.fail("M4-MOTIVATION-VAGUE", event_id,
                              f"{label} contains vague filler {phrase!r}; "
                              "decoration is not a cause")
                    break
        # Anchoring: the cause must name its trigger word or a tracked
        # object.  A cause that could be pasted under any event in any
        # video motivates nothing in this one.
        if cause_norm:
            tokens = set(cause_norm.split())
            anchors = {trigger_word} if trigger_word else set()
            for oid in self.object_ids:
                anchors.add(_norm_text(oid))
                anchors.update(_norm_text(oid).split())
            subject = motivation.get("subject_object") or \
                motivation.get("target_object")
            if isinstance(subject, str):
                anchors.update(_norm_text(subject).split())
            source = motivation.get("physical_source")
            if isinstance(source, dict) and isinstance(source.get("object_id"), str):
                anchors.update(_norm_text(source["object_id"]).split())
            if not (tokens & {a for a in anchors if a}):
                self.fail("M4-MOTIVATION-UNANCHORED", event_id,
                          "cause names neither its trigger word nor a "
                          "tracked object; it is not anchored to this event")
        for label, text, seen in (("cause", cause_norm, seen_causes),
                                  ("meaning", meaning_norm, seen_meanings)):
            if text:
                if text in seen:
                    self.fail("M4-MOTIVATION-BOILERPLATE", event_id,
                              f"{label} description is copy-pasted from "
                              f"{seen[text]!r}; templated motivation is "
                              "random motivation with paperwork")
                else:
                    seen[text] = event_id

    def _check_physics(self, event_id, etype, physics) -> None:
        if physics.get("model") not in S.PHYSICS_MODELS or \
                len(_words(physics.get("description"))) < S.MIN_PHYSICS_WORDS:
            self.fail("M4-PHYSICS-INCOMPLETE", event_id,
                      f"physics must be {{model in {S.PHYSICS_MODELS}, "
                      f"description >= {S.MIN_PHYSICS_WORDS} words}}; got "
                      f"model={physics.get('model')!r}")
        elif physics["model"] not in S.PHYSICS_BY_TYPE[etype]:
            self.fail("M4-PHYSICS-INCOMPATIBLE", event_id,
                      f"physics model {physics['model']!r} cannot explain a "
                      f"{etype} event (allowed: {S.PHYSICS_BY_TYPE[etype]})")

    # -- continuity --------------------------------------------------------
    @staticmethod
    def _object_deltas(from_state, to_state) -> list[tuple[str, str]]:
        deltas = []
        for oid in sorted(set(from_state["objects"]) | set(to_state["objects"])):
            a = from_state["objects"].get(oid, {})
            b = to_state["objects"].get(oid, {})
            if not a.get("present") and b.get("present"):
                deltas.append((oid, "appear"))
            elif a.get("present") and not b.get("present"):
                deltas.append((oid, "disappear"))
            elif a.get("present") and b.get("present"):
                if a.get("zone") != b.get("zone"):
                    deltas.append((oid, "move"))
                if a.get("state") != b.get("state"):
                    deltas.append((oid, "transform"))
        return deltas

    def _check_continuity(self, event_id, etype, motivation, cause,
                          from_state, to_state, explained, prev_to_state) -> None:
        if prev_to_state is not None and from_state != prev_to_state:
            self.fail("M4-CONTINUITY-CHAIN", event_id,
                      "continuity.from does not equal the previous event's "
                      "continuity.to; the world changed between events with "
                      "no event causing it (teleport between events)")

        space_changed = from_state["space"] != to_state["space"]
        deltas = self._object_deltas(from_state, to_state)

        # World-mutation rules per type.
        if etype in S.AUDIO_TYPES and from_state != to_state:
            self.fail("M4-CONTINUITY-WORLD-MUTATION", event_id,
                      f"{etype} event changes the depicted world "
                      "(continuity.from != continuity.to); sound does not "
                      "move objects")
        if etype == "zoom" and deltas:
            self.fail("M4-CONTINUITY-WORLD-MUTATION", event_id,
                      "zoom changes world objects; a zoom only changes "
                      "focal length, the world stays where it was")
        if etype == "camera" and motivation.get("reason") in ("reveal", "detail") \
                and deltas:
            self.fail("M4-CONTINUITY-WORLD-MUTATION", event_id,
                      "camera reveal/detail changes world objects; only a "
                      "follow move may accompany a moving object")
        if etype in ("camera", "zoom") and space_changed:
            self.fail("M4-CONTINUITY-WORLD-MUTATION", event_id,
                      f"{etype} changes space {from_state['space']!r} -> "
                      f"{to_state['space']!r}; changing space is a cut")

        # Explained changes must be well-formed, real, and compatible.
        allowed = {
            "appear": {"enter_frame", "occlusion_reveal", "emission",
                       "cut_space_change"},
            "disappear": {"exit_frame", "transformation", "cut_space_change"},
            "move": {"physical_motion", "cut_space_change"},
            "transform": {"transformation", "cut_space_change"},
        }
        covered: set[tuple[str, str]] = set()
        for entry in explained:
            if not isinstance(entry, dict) or \
                    set(entry) != {"object", "change", "mechanism"} or \
                    entry.get("object") not in self.object_ids or \
                    entry.get("change") not in allowed or \
                    entry.get("mechanism") not in S.EXPLAINED_MECHANISMS:
                self.fail("M4-EXPLAINED-CHANGE-INVALID", event_id,
                          f"explained_changes entry {entry!r} must be "
                          "{object (registered), change, mechanism} with "
                          "valid enum values")
                continue
            pair = (entry["object"], entry["change"])
            mechanism = entry["mechanism"]
            if pair not in deltas:
                self.fail("M4-EXPLAINED-CHANGE-INVALID", event_id,
                          f"explained change {pair} does not occur in the "
                          "continuity delta; paperwork for a change that "
                          "did not happen")
                continue
            if mechanism not in allowed[entry["change"]]:
                self.fail("M4-EXPLAINED-CHANGE-INVALID", event_id,
                          f"mechanism {mechanism!r} cannot explain a "
                          f"{entry['change']} of {entry['object']!r}")
                continue
            if mechanism == "cut_space_change" and \
                    not (etype == "cut" and space_changed):
                self.fail("M4-EXPLAINED-CHANGE-INVALID", event_id,
                          "cut_space_change is only valid on a cut that "
                          "actually changes space")
                continue
            if mechanism == "emission" and etype not in ("visual", "shot"):
                self.fail("M4-EXPLAINED-CHANGE-INVALID", event_id,
                          "emission is only valid on a visual/shot event")
                continue
            if mechanism == "physical_motion" and \
                    etype not in ("visual", "shot", "camera"):
                self.fail("M4-EXPLAINED-CHANGE-INVALID", event_id,
                          "physical_motion is only valid on visual/shot/"
                          "camera-follow events")
                continue
            covered.add(pair)

        for oid, change in deltas:
            if (oid, change) not in covered:
                self.fail("M4-CONTINUITY-TELEPORT", event_id,
                          f"object {oid!r} {change}s with no explained "
                          "mechanism; objects do not teleport, appear, "
                          "vanish or transform without a physical cause")

    # -- type-specific gates ----------------------------------------------
    def _present(self, state, oid) -> bool:
        return bool(state and isinstance(oid, str)
                    and state["objects"].get(oid, {}).get("present"))

    def _check_type_gate(self, event_id, etype, motivation, cause, meaning,
                         from_state, to_state) -> None:
        handler = {
            "shot": self._gate_shot, "cut": self._gate_cut,
            "camera": self._gate_camera, "zoom": self._gate_zoom,
            "visual": self._gate_visual, "sfx": self._gate_sfx,
            "music": self._gate_music,
        }[etype]
        handler(event_id, motivation, cause, meaning, from_state, to_state)

    def _gate_shot(self, event_id, motivation, cause, meaning,
                   from_state, to_state) -> None:
        purpose = motivation.get("purpose")
        subject = motivation.get("subject_object")
        expected_meaning = {"establish": ("establish_context",),
                            "re_establish": ("establish_context", "summarise"),
                            "contrast": ("show_contrast",)}
        if purpose not in S.SHOT_PURPOSES or \
                meaning.get("kind") not in expected_meaning.get(purpose, ()):
            self.fail("M4-SHOT-PURPOSE", event_id,
                      f"shot purpose must be one of {S.SHOT_PURPOSES} with a "
                      f"matching meaning kind; got purpose={purpose!r}, "
                      f"meaning={meaning.get('kind')!r}")
        if to_state is not None and not self._present(to_state, subject):
            self.fail("M4-SUBJECT-ABSENT", event_id,
                      f"shot subject {subject!r} is not present in "
                      "continuity.to; a shot of an absent subject shows nothing")
        if from_state is not None and to_state is not None and \
                from_state["space"] == to_state["space"] and \
                from_state["framing"] == to_state["framing"] and \
                from_state["scale"] == to_state["scale"] and \
                not self._object_deltas(from_state, to_state):
            self.fail("M4-NOOP-EVENT", event_id,
                      "shot changes neither space, framing, scale nor any "
                      "object; a redundant shot is a random event")

    def _gate_cut(self, event_id, motivation, cause, meaning,
                  from_state, to_state) -> None:
        change = motivation.get("change")
        if change not in S.CUT_CHANGES:
            self.fail("M4-CUT-CHANGE", event_id,
                      f"cut must declare change in {S.CUT_CHANGES} "
                      f"(space/time/scale/question); got {change!r}. "
                      "A cut that changes none of these is random.")
            return
        if cause.get("kind") not in S.CUT_CAUSES[change]:
            self.fail("M4-CUT-CHANGE", event_id,
                      f"cut change {change!r} needs cause kind in "
                      f"{S.CUT_CAUSES[change]}, got {cause.get('kind')!r}")
        if change == "question" and meaning.get("kind") not in \
                ("raise_question", "answer_question"):
            self.fail("M4-CUT-CHANGE", event_id,
                      "question cut needs meaning kind raise_question or "
                      f"answer_question, got {meaning.get('kind')!r}")
        if from_state is None or to_state is None:
            return
        actual = {
            "space": from_state["space"] != to_state["space"],
            "time": from_state["time"] != to_state["time"],
            "scale": max(from_state["scale"], to_state["scale"]) /
                     min(from_state["scale"], to_state["scale"])
                     >= S.MIN_SCALE_CUT_RATIO,
            "question": from_state["question"] != to_state["question"],
        }
        if not actual[change]:
            self.fail("M4-CUT-DELTA-MISMATCH", event_id,
                      f"cut declares a {change} change but continuity "
                      f"shows none ({change}: {from_state[change]!r} -> "
                      f"{to_state[change]!r}); declared motivation must "
                      "be real in the state delta")

    def _gate_camera(self, event_id, motivation, cause, meaning,
                     from_state, to_state) -> None:
        reason = motivation.get("reason")
        target = motivation.get("target_object")
        if reason not in S.CAMERA_REASONS:
            self.fail("M4-CAMERA-REASON", event_id,
                      f"camera move needs reason in {S.CAMERA_REASONS} "
                      f"(reveal/follow/detail); got {reason!r}. "
                      "A camera move without one of these is random.")
            return
        if cause.get("kind") not in S.CAMERA_CAUSES[reason]:
            self.fail("M4-CAMERA-REASON", event_id,
                      f"camera {reason} needs cause kind in "
                      f"{S.CAMERA_CAUSES[reason]}, got {cause.get('kind')!r}")
        if to_state is not None and not self._present(to_state, target):
            self.fail("M4-CAMERA-TARGET", event_id,
                      f"camera target {target!r} is not present in "
                      "continuity.to; the camera cannot reveal/follow/"
                      "inspect an absent object")
        if reason == "follow" and from_state is not None and to_state is not None:
            moved = [oid for oid, ch in
                     self._object_deltas(from_state, to_state) if ch == "move"]
            if target not in moved:
                self.fail("M4-CAMERA-TARGET", event_id,
                          f"camera follow target {target!r} does not move "
                          "in the continuity delta; there is nothing to follow")
        if from_state is not None and to_state is not None:
            a, b = from_state["framing"], to_state["framing"]
            if a["camera_zone"] == b["camera_zone"] and \
                    a["shot_scale"] == b["shot_scale"]:
                self.fail("M4-CAMERA-NO-MOVE", event_id,
                          "camera event does not move the camera "
                          "(camera_zone and shot_scale unchanged); a "
                          "focal-only change is a zoom, not a camera move")

    def _gate_zoom(self, event_id, motivation, cause, meaning,
                   from_state, to_state) -> None:
        reason = motivation.get("reason")
        target = motivation.get("target_object")
        if reason not in S.ZOOM_REASONS:
            self.fail("M4-CAMERA-REASON", event_id,
                      f"zoom needs reason in {S.ZOOM_REASONS} "
                      f"(reveal/detail); got {reason!r}")
            return
        if cause.get("kind") not in S.CAMERA_CAUSES[reason]:
            self.fail("M4-CAMERA-REASON", event_id,
                      f"zoom {reason} needs cause kind in "
                      f"{S.CAMERA_CAUSES[reason]}, got {cause.get('kind')!r}")
        if to_state is not None and not self._present(to_state, target):
            self.fail("M4-CAMERA-TARGET", event_id,
                      f"zoom target {target!r} is not present in continuity.to")
        if from_state is not None and to_state is not None:
            a, b = from_state["framing"], to_state["framing"]
            if a["camera_zone"] != b["camera_zone"]:
                self.fail("M4-ZOOM-IS-DOLLY", event_id,
                          "zoom changes camera_zone; that is a dolly/camera "
                          "move mislabelled as a zoom")
            ratio = max(a["focal_mm"], b["focal_mm"]) / \
                min(a["focal_mm"], b["focal_mm"])
            if ratio < S.MIN_ZOOM_RATIO and a["shot_scale"] == b["shot_scale"]:
                self.fail("M4-ZOOM-NO-CHANGE", event_id,
                          f"zoom changes focal length by only {ratio:.2f}x "
                          f"(< {S.MIN_ZOOM_RATIO}x) with no shot-scale "
                          "change; an invisible zoom motivates nothing")

    def _gate_visual(self, event_id, motivation, cause, meaning,
                     from_state, to_state) -> None:
        subject = motivation.get("subject_object")
        transformation = motivation.get("transformation")
        if transformation not in S.VISUAL_TRANSFORMATIONS:
            self.fail("M4-VISUAL-TRANSFORMATION", event_id,
                      f"visual event needs transformation in "
                      f"{S.VISUAL_TRANSFORMATIONS}; got {transformation!r}")
        if cause.get("kind") not in ("physical_action", "narration_claim",
                                     "reveal_of_hidden"):
            self.fail("M4-VISUAL-TRANSFORMATION", event_id,
                      "visual change needs cause kind physical_action / "
                      f"narration_claim / reveal_of_hidden, got "
                      f"{cause.get('kind')!r}")
        if to_state is not None and not (
                self._present(to_state, subject)
                or self._present(from_state, subject)):
            self.fail("M4-SUBJECT-ABSENT", event_id,
                      f"visual subject {subject!r} is present in neither "
                      "continuity.from nor continuity.to")
        if from_state is not None and to_state is not None and \
                not self._object_deltas(from_state, to_state):
            self.fail("M4-VISUAL-NO-CHANGE", event_id,
                      "visual event changes no object; a visual event "
                      "with no visual delta is a label, not an event")

    def _gate_sfx(self, event_id, motivation, cause, meaning,
                  from_state, to_state) -> None:
        source = motivation.get("physical_source")
        if not isinstance(source, dict) or \
                source.get("object_id") not in self.object_ids or \
                source.get("action") not in S.SFX_ACTIONS:
            self.fail("M4-SFX-SOURCE", event_id,
                      "sfx needs motivation.physical_source "
                      "{object_id (registered), action in "
                      f"{S.SFX_ACTIONS}}}; got {source!r}. "
                      "An SFX without a physical source is random noise.")
            return
        if cause.get("kind") != "physical_action":
            self.fail("M4-SFX-SOURCE", event_id,
                      "sfx cause kind must be physical_action (the source "
                      f"object acts), got {cause.get('kind')!r}")
        if from_state is not None and not self._present(from_state,
                                                        source["object_id"]):
            self.fail("M4-SFX-SOURCE-ABSENT", event_id,
                      f"sfx source {source['object_id']!r} is not present "
                      "in the scene; an absent object makes no sound")

    def _gate_music(self, event_id, motivation, cause, meaning,
                    from_state, to_state) -> None:
        turn = motivation.get("meaning_turn")
        change = motivation.get("change")
        turn_ok = isinstance(turn, dict) and \
            isinstance(turn.get("from_state"), str) and turn["from_state"].strip() and \
            isinstance(turn.get("to_state"), str) and turn["to_state"].strip() and \
            _norm_text(turn["from_state"]) != _norm_text(turn["to_state"])
        if not turn_ok or cause.get("kind") != "meaning_turn" or \
                meaning.get("kind") not in S.MUSIC_MEANING_KINDS:
            self.fail("M4-MUSIC-TURN", event_id,
                      "music change needs a meaning turn: "
                      "motivation.meaning_turn {from_state != to_state}, "
                      "cause kind meaning_turn, meaning kind in "
                      f"{S.MUSIC_MEANING_KINDS}; got turn={turn!r}, "
                      f"cause={cause.get('kind')!r}, "
                      f"meaning={meaning.get('kind')!r}. Music that "
                      "changes without the meaning turning is random.")
        if not isinstance(change, dict) or \
                change.get("parameter") not in S.MUSIC_PARAMETERS or \
                "from" not in change or "to" not in change or \
                _norm_text(str(change.get("from"))) == \
                _norm_text(str(change.get("to"))):
            self.fail("M4-MUSIC-NO-CHANGE", event_id,
                      "music event must declare a real change "
                      "{parameter in " + str(S.MUSIC_PARAMETERS) +
                      ", from != to}; got " + repr(change))


def validate_manifest(manifest: Any) -> ValidationResult:
    """Validate a parsed manifest dict.  Never raises on bad input."""
    return _Validator(manifest).run()
