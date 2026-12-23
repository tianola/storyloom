"""Deterministic builder for the Wi-Fi proof motivation manifest.

This is also the integration pattern for the PC core: production code does
not hand-write continuity states.  It keeps ONE current world state, each
motivated event mutates a copy, and the manifest records (from, to) plus
the explained mechanism for every object delta.  The validator then proves
the chain has no teleports and every event earned its place.

Scope: Wi-Fi hook segment only (proof).  No rollout to other videos.
Run:  python examples/build_wifi_proof_manifest.py
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

WORDS = (
    "Your router is watching you breathe. Every wave bounces off your body "
    "and the returning signal changes. A chip measures those tiny shifts "
    "and reconstructs your skeleton through the wall. The room itself has "
    "become a sensor."
).replace(".", "").split()
WORD_S = 0.36

OBJECTS = [
    {"id": "router", "label": "Wi-Fi router"},
    {"id": "body", "label": "human body"},
    {"id": "wavefront", "label": "radio wavefront"},
    {"id": "chip", "label": "Wi-Fi chip"},
    {"id": "csi_grid", "label": "CSI subcarrier grid"},
    {"id": "skeleton", "label": "reconstructed skeleton"},
    {"id": "wall", "label": "interior wall"},
]


def _obj(present, zone="", state=""):
    return {"present": present, "zone": zone, "state": state}


def initial_state():
    return {
        "space": "living_room", "time": "present", "scale": 1.0,
        "question": "q_can_router_see",
        "framing": {"shot_scale": "extreme_wide", "camera_zone": "doorway",
                    "focal_mm": 18},
        "objects": {
            "router": _obj(True, "shelf", "idle"),
            "body": _obj(True, "sofa", "breathing"),
            "wavefront": _obj(False),
            "chip": _obj(True, "inside_router", "dormant"),
            "csi_grid": _obj(False),
            "skeleton": _obj(False),
            "wall": _obj(True, "far_wall", "solid"),
        },
    }


def _deltas(a, b):
    out = []
    for oid in sorted(a["objects"]):
        x, y = a["objects"][oid], b["objects"][oid]
        if not x["present"] and y["present"]:
            out.append((oid, "appear"))
        elif x["present"] and not y["present"]:
            out.append((oid, "disappear"))
        elif x["present"] and y["present"]:
            if x["zone"] != y["zone"]:
                out.append((oid, "move"))
            if x["state"] != y["state"]:
                out.append((oid, "transform"))
    return out


class Builder:
    def __init__(self):
        self.state = initial_state()
        self.events = []

    def add(self, event_id, etype, trigger_index, cause, meaning, physics,
            motivation, mutate=None, explained=None):
        from_state = copy.deepcopy(self.state)
        to_state = copy.deepcopy(self.state)
        if mutate:
            mutate(to_state)
        if explained == "cut_space_change":
            explained = [{"object": oid, "change": change,
                          "mechanism": "cut_space_change"}
                         for oid, change in _deltas(from_state, to_state)]
        self.events.append({
            "id": event_id, "type": etype,
            "timestamp_s": round(trigger_index * WORD_S, 3),
            "trigger_word": WORDS[trigger_index],
            "trigger_word_index": trigger_index,
            "cause": {"kind": cause[0], "description": cause[1]},
            "meaning": {"kind": meaning[0], "description": meaning[1]},
            "continuity": {"from": from_state, "to": to_state,
                           "explained_changes": explained or []},
            "physics": {"model": physics[0], "description": physics[1]},
            "motivation": motivation,
        })
        self.state = to_state


def _framing(state, shot_scale, camera_zone, focal_mm):
    state["framing"] = {"shot_scale": shot_scale,
                        "camera_zone": camera_zone, "focal_mm": focal_mm}


def build_manifest() -> dict:
    b = Builder()
    optics = ("camera_optics",
              "The camera moves through real space while every object "
              "keeps its world position")
    spatial = ("spatial_continuity",
               "The destination space pre-exists and the cut changes "
               "only the viewpoint, nothing teleports")

    b.add("wifi-01-establish-room", "shot", 1,
          ("narration_claim",
           "The narration names the router so the shot must establish "
           "the router in the room"),
          ("establish_context",
           "The viewer learns the ordinary room and router before "
           "anything impossible is claimed"),
          optics,
          {"purpose": "establish", "subject_object": "router"},
          mutate=lambda s: _framing(s, "wide", "room_corner", 24))

    b.add("wifi-02-camera-reveal-router", "camera", 3,
          ("reveal_of_hidden",
           "Watching claims the router has a hidden sensing role that "
           "the closer framing must reveal"),
          ("reveal_mechanism",
           "The viewer sees the router antennas as the sensing organ "
           "of the whole room"),
          optics,
          {"reason": "reveal", "target_object": "router"},
          mutate=lambda s: _framing(s, "medium", "shelf_side", 35))

    def emit(s):
        s["objects"]["wavefront"] = _obj(True, "room_air", "propagating")
    b.add("wifi-03-wavefront-emission", "visual", 7,
          ("physical_action",
           "The wave leaves the router antennas and must become "
           "visible as a propagating wavefront"),
          ("reveal_mechanism",
           "The viewer understands an invisible radio wave now fills "
           "the room air"),
          ("electromagnetic",
           "Radio energy propagates outward from the antennas through "
           "the room at light speed"),
          {"subject_object": "wavefront", "transformation": "emission"},
          mutate=emit,
          explained=[{"object": "wavefront", "change": "appear",
                      "mechanism": "emission"}])

    b.add("wifi-04-router-emission-sfx", "sfx", 7,
          ("physical_action",
           "The router emits the wave so its antennas produce the "
           "faint electronic emission sound"),
          ("reveal_mechanism",
           "The viewer hears the emission as a physical product of "
           "the router hardware"),
          ("acoustic",
           "Antenna driver vibration and coil noise produce a faint "
           "high electronic tone"),
          {"physical_source": {"object_id": "router",
                               "action": "electronic_emission"}})

    def bounce(s):
        s["objects"]["wavefront"] = _obj(True, "body_surface", "reflecting")
        _framing(s, "close", "room_side", 50)
    b.add("wifi-05-camera-follow-bounce", "camera", 8,
          ("physical_action",
           "The wavefront bounces off the body so the camera follows "
           "the wavefront to the body surface"),
          ("show_consequence",
           "The viewer sees the body interrupt and reflect the wave "
           "instead of passing through"),
          optics,
          {"reason": "follow", "target_object": "wavefront"},
          mutate=bounce,
          explained=[{"object": "wavefront", "change": "move",
                      "mechanism": "physical_motion"},
                     {"object": "wavefront", "change": "transform",
                      "mechanism": "transformation"}])

    def returning(s):
        s["objects"]["wavefront"] = _obj(True, "router_antennas", "returning")
    b.add("wifi-06-wavefront-return", "visual", 14,
          ("physical_action",
           "The returning wavefront travels back toward the router "
           "carrying body-shaped distortions"),
          ("reveal_mechanism",
           "The viewer understands the returning signal differs from "
           "the emitted one"),
          ("electromagnetic",
           "Reflected radio energy propagates back to the antennas "
           "with changed amplitude and phase"),
          {"subject_object": "wavefront", "transformation": "reflection"},
          mutate=returning,
          explained=[{"object": "wavefront", "change": "move",
                      "mechanism": "physical_motion"},
                     {"object": "wavefront", "change": "transform",
                      "mechanism": "transformation"}])

    b.add("wifi-07-zoom-chip-detail", "zoom", 18,
          ("scale_inspection",
           "The chip is too small to read at room scale so the zoom "
           "inspects the chip surface"),
          ("reveal_mechanism",
           "The viewer sees the chip as the place where returning "
           "waves become measurements"),
          ("camera_optics",
           "Focal length doubles from a fixed camera position so "
           "perspective stays unchanged"),
          {"reason": "detail", "target_object": "chip"},
          mutate=lambda s: _framing(s, "macro", "room_side", 100))

    def into_chip(s):
        s["space"] = "chip_interior"
        s["scale"] = 40.0
        _framing(s, "extreme_macro", "chip_surface", 100)
        s["objects"] = {
            "router": _obj(False), "body": _obj(False),
            "wavefront": _obj(False),
            "chip": _obj(True, "chip_die", "measuring"),
            "csi_grid": _obj(True, "grid_plane", "measuring"),
            "skeleton": _obj(False), "wall": _obj(False),
        }
    b.add("wifi-08-cut-scale-into-chip", "cut", 19,
          ("scale_inspection",
           "Measures happens inside the chip so the cut changes "
           "scale into the chip interior"),
          ("reveal_mechanism",
           "The viewer enters the measurement layer where waves "
           "become numbers"),
          spatial,
          {"change": "scale"},
          mutate=into_chip, explained="cut_space_change")

    def deform(s):
        s["objects"]["csi_grid"] = _obj(True, "grid_plane", "deformed")
    b.add("wifi-09-csi-deformation", "visual", 22,
          ("physical_action",
           "The shifts deform the csi_grid because each subcarrier "
           "amplitude changes with body movement"),
          ("provide_proof",
           "The viewer sees measurable deformation instead of a "
           "decorative signal graphic"),
          ("signal_processing",
           "Channel state information samples amplitude and phase "
           "across subcarriers over time"),
          {"subject_object": "csi_grid", "transformation": "deformation"},
          mutate=deform,
          explained=[{"object": "csi_grid", "change": "transform",
                      "mechanism": "transformation"}])

    b.add("wifi-10-music-meaning-turn", "music", 24,
          ("meaning_turn",
           "Reconstructs turns measurement into recognition so the "
           "music texture must turn with the meaning"),
          ("emotional_turn",
           "The viewer feels the shift from raw data to a recognised "
           "human shape"),
          ("acoustic",
           "Added harmonic layers enter on the turn while the pulse "
           "keeps the measurement rhythm"),
          {"meaning_turn": {"from_state": "uncertainty",
                            "to_state": "revelation"},
           "change": {"parameter": "texture", "from": "sparse_pulse",
                      "to": "full_harmony"}})

    def behind_wall(s):
        s["space"] = "behind_wall"
        s["scale"] = 1.2
        _framing(s, "wide", "behind_wall", 24)
        s["objects"] = {
            "router": _obj(True, "shelf", "idle"),
            "body": _obj(True, "behind_wall", "breathing"),
            "wavefront": _obj(False), "chip": _obj(False),
            "csi_grid": _obj(False),
            "skeleton": _obj(True, "behind_wall", "reconstructed"),
            "wall": _obj(True, "foreground", "translucent"),
        }
    b.add("wifi-11-cut-space-behind-wall", "cut", 29,
          ("space_change",
           "The wall separates the router from the skeleton so the "
           "cut crosses into the space behind the wall"),
          ("provide_proof",
           "The viewer sees the reconstructed skeleton where no "
           "camera could see it"),
          spatial,
          {"change": "space"},
          mutate=behind_wall, explained="cut_space_change")

    b.add("wifi-12-camera-skeleton-detail", "camera", 31,
          ("scale_inspection",
           "The room claim depends on joint detail so the camera "
           "inspects the skeleton joints closely"),
          ("provide_proof",
           "The viewer checks the skeleton joints move like a real "
           "breathing body"),
          optics,
          {"reason": "detail", "target_object": "skeleton"},
          mutate=lambda s: _framing(s, "medium", "skeleton_side", 35))

    b.add("wifi-13-body-footsteps-sfx", "sfx", 32,
          ("physical_action",
           "The body shifts its weight so the body produces soft "
           "footsteps behind the wall"),
          ("show_consequence",
           "The viewer hears the hidden body move and connects sound "
           "to skeleton motion"),
          ("acoustic",
           "Feet compress the floorboards and produce low thuds "
           "transmitted through the wall"),
          {"physical_source": {"object_id": "body", "action": "footsteps"}})

    def back_to_room(s):
        s["space"] = "living_room"
        s["scale"] = 1.0
        s["question"] = "q_room_is_sensor"
        _framing(s, "wide", "room_corner", 24)
        s["objects"] = {
            "router": _obj(True, "shelf", "sensing"),
            "body": _obj(True, "sofa", "breathing"),
            "wavefront": _obj(True, "room_air", "propagating"),
            "chip": _obj(True, "inside_router", "measuring"),
            "csi_grid": _obj(False), "skeleton": _obj(False),
            "wall": _obj(True, "far_wall", "solid"),
        }
    b.add("wifi-14-cut-question-room-sensor", "cut", 36,
          ("question_answered",
           "Sensor answers the opening question so the cut returns "
           "to the room as a sensor"),
          ("answer_question",
           "The viewer re-reads the ordinary room as one large "
           "sensing instrument"),
          spatial,
          {"change": "question"},
          mutate=back_to_room, explained="cut_space_change")

    def mapped(s):
        s["objects"]["wavefront"] = _obj(True, "room_air", "field_mapped")
    b.add("wifi-15-field-mapped-final", "visual", 36,
          ("narration_claim",
           "Sensor claims the whole room is mapped so the wavefront "
           "field must show the mapped room"),
          ("summarise",
           "The viewer leaves with the field covering the room as "
           "the final image"),
          ("electromagnetic",
           "The mapped field is the steady interference pattern of "
           "emitted and reflected waves"),
          {"subject_object": "wavefront", "transformation": "state_change"},
          mutate=mapped,
          explained=[{"object": "wavefront", "change": "transform",
                      "mechanism": "transformation"}])

    transcript = [{"word": w, "start_s": round(i * WORD_S, 3),
                   "end_s": round(i * WORD_S + 0.32, 3)}
                  for i, w in enumerate(WORDS)]
    return {
        "schema_version": "4.0",
        "video_id": "wifi-sensing-v4-proof-hook",
        "duration_s": round(len(WORDS) * WORD_S + 0.6, 3),
        "transcript": transcript,
        "objects": OBJECTS,
        "initial_state": initial_state(),
        "events": b.events,
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "fixtures" / \
        "wifi_proof_valid.json"
    out.write_text(json.dumps(build_manifest(), indent=2) + "\n",
                   encoding="utf-8")
    print(f"wrote {out}")
