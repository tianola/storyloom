"""Full Wi-Fi v4 motivation manifest builder (proof only, no rollout).

Reads the real v3 transcript (237 timed words, voice unchanged) plus the
declared v4 storyboard / camera / sound plans in this directory and emits
motivation-manifest.json. Every production event of the render is declared
here first: 10 shots, 8 cuts (S06 is explicitly no-cut), 4 camera moves
(every other shot is locked -- absence of a camera event IS the lock),
visual mechanism events, 16 SFX cues and 6 music-bed states (5 changes).
Sentence-events whose storyboard content is a negation / no-change
(E02 face, E03 name, E11 lens, E12 microphone) deliberately produce NO
manifest event: nothing in the world changes, so an event would be a noop.
Declared SFX silences likewise produce no cue.

Deterministic: same inputs -> byte-identical manifest.
"""
from __future__ import annotations
import copy, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DURATION_S = 73.041

OBJECTS = [
    ("router", "home router gateway left"), ("receiver", "receiver device right"),
    ("person", "person centre"), ("wavefront", "radio wavefront"),
    ("reflected_paths", "reflected signal paths"), ("csi_bars", "CSI bar readout"),
    ("phone", "phone with motion alert"), ("lab_rig", "custom radio lab rig"),
    ("skeleton", "reconstructed walking skeleton"), ("wall", "interior wall panel"),
    ("body_regions", "twenty four body regions"), ("tx_array", "three transmitters"),
    ("rx_array", "three receivers"), ("lab_inset", "bounded lab inset"),
    ("prerequisites", "training placement access prerequisites"),
    ("document_plate", "IEEE standard document plate"),
    ("packets", "request feedback packets"),
    ("routine_timeline", "routine day timeline"),
    ("camera_object", "dismissed camera object"),
    ("room_boundary", "room boundary sensing volume"),
    ("gateway_toggle", "gateway motion sensing toggle"),
]

def _o(present, zone="", state=""):
    return {"present": present, "zone": zone, "state": state}

def initial_state():
    objs = {oid: _o(False) for oid, _ in OBJECTS}
    objs.update({
        "router": _o(True, "left", "idle_no_lens"),
        "receiver": _o(True, "right", "idle"),
        "person": _o(True, "centre", "standing_still"),
        "room_boundary": _o(True, "room", "container"),
    })
    return {"space": "living_room", "time": "present", "scale": 1.0,
            "question": "q_router_without_camera",
            "framing": {"shot_scale": "extreme_wide", "camera_zone": "doorway", "focal_mm": 18},
            "objects": objs}

def _norm(w):
    return re.sub(r"[^a-z0-9-]", "", w.lower())

class Builder:
    def __init__(self, words):
        self.words = words
        self.state = initial_state()
        self.events = []
    def idx(self, word, at_s):
        hits = [i for i, w in enumerate(self.words) if _norm(w["w"]) == _norm(word)]
        assert hits, word
        return min(hits, key=lambda i: abs(self.words[i]["start"] - at_s))
    def add(self, eid, etype, word, at_s, cause, meaning, physics, motivation,
            mutate=None, explained=None):
        i = self.idx(word, at_s)
        frm = copy.deepcopy(self.state); to = copy.deepcopy(self.state)
        if mutate:
            mutate(to)
        if explained == "auto":
            explained = []
            for oid in sorted(frm["objects"]):
                x, y = frm["objects"][oid], to["objects"][oid]
                if not x["present"] and y["present"]:
                    mech = "cut_space_change" if etype == "cut" and frm["space"] != to["space"] else "emission"
                    explained.append({"object": oid, "change": "appear", "mechanism": mech})
                elif x["present"] and not y["present"]:
                    mech = "cut_space_change" if etype == "cut" and frm["space"] != to["space"] else "transformation"
                    explained.append({"object": oid, "change": "disappear", "mechanism": mech})
                elif x["present"] and y["present"]:
                    if x["zone"] != y["zone"]:
                        mech = "cut_space_change" if etype == "cut" and frm["space"] != to["space"] else "physical_motion"
                        explained.append({"object": oid, "change": "move", "mechanism": mech})
                    if x["state"] != y["state"]:
                        mech = "cut_space_change" if etype == "cut" and frm["space"] != to["space"] else "transformation"
                        explained.append({"object": oid, "change": "transform", "mechanism": mech})
        self.events.append({
            "id": eid, "type": etype,
            "timestamp_s": round(self.words[i]["start"], 3),
            "trigger_word": self.words[i]["w"], "trigger_word_index": i,
            "cause": {"kind": cause[0], "description": cause[1]},
            "meaning": {"kind": meaning[0], "description": meaning[1]},
            "continuity": {"from": frm, "to": to, "explained_changes": explained or []},
            "physics": {"model": physics[0], "description": physics[1]},
            "motivation": motivation})
        self.state = to

OPTICS = ("camera_optics", "The camera moves through real room space while objects keep their world positions")
SPATIAL = ("spatial_continuity", "The destination space pre-exists and the cut changes only viewpoint, nothing teleports")
EM = ("electromagnetic", "Radio energy propagates from the transmitter, reflects from surfaces and reaches the receiver")
SP = ("signal_processing", "The receiver samples channel state and computation turns samples into the shown readout")
RIGID = ("rigid_motion", "The named object moves along a continuous physical path inside the same room")
ACOUSTIC = ("acoustic", "The named physical source produces this sound by its own action in the scene")

def set_obj(oid, present, zone="", state=""):
    def f(s): s["objects"][oid] = _o(present, zone, state)
    return f
def multi(*fns):
    def f(s):
        for fn in fns: fn(s)
    return f
def framing(scale, zone, focal, space=None, question=None, scl=None):
    def f(s):
        s["framing"] = {"shot_scale": scale, "camera_zone": zone, "focal_mm": focal}
        if space: s["space"] = space
        if question: s["question"] = question
        if scl: s["scale"] = scl
    return f

def build(words):
    b = Builder(words)
    # ---- S01 hook, locked WS. Music intro + shot establish.
    b.add("v4-001-music-intro", "music", "Your", 0.04,
          ("meaning_turn", "Your router opens the contradiction question so the intro bed states uncertainty with pad and sub only"),
          ("raise_question", "The viewer hears an unresolved question before any mechanism is explained to them"),
          ACOUSTIC,
          {"meaning_turn": {"from_state": "silence", "to_state": "intro_question"},
           "change": {"parameter": "instrumentation", "from": "silence", "to": "intro_pad_sub"}})
    b.add("v4-002-shot-s01", "shot", "router", 0.24,
          ("narration_claim", "The narration names the router first so the opening shot establishes router person receiver geography"),
          ("establish_context", "The viewer learns transmitter left person centre receiver right before the claim lands"),
          OPTICS, {"purpose": "establish", "subject_object": "router"},
          mutate=framing("wide", "room_front", 24))
    b.add("v4-003-visual-step-field", "visual", "moving", 2.14,
          ("physical_action", "Moving is spoken as the person steps so the wavefront deforms around the moving body"),
          ("reveal_mechanism", "The viewer sees movement itself disturb the field instead of a camera image"),
          EM, {"subject_object": "wavefront", "transformation": "deformation"},
          mutate=multi(set_obj("person", True, "centre", "stepping"),
                       set_obj("wavefront", True, "around_body", "deformed_by_body"),
                       set_obj("router", True, "left", "sensing_led")),
          explained="auto")
    b.add("v4-004-sfx-tx-echo", "sfx", "moving", 2.14,
          ("physical_action", "Moving triggers the router emission and body echo that establish the transmit reflect receive grammar"),
          ("reveal_mechanism", "The viewer hears one emission and one weaker delayed echo from the body"),
          ACOUSTIC, {"physical_source": {"object_id": "router", "action": "electronic_emission"}})
    b.add("v4-005-visual-scatter", "visual", "disturbing", 4.68,
          ("physical_action", "Disturbing radio waves is spoken while paths scatter at torso and limbs of the person"),
          ("show_consequence", "The viewer distinguishes the clean direct path from disturbed reflected paths around the body"),
          EM, {"subject_object": "reflected_paths", "transformation": "reflection"},
          mutate=multi(set_obj("reflected_paths", True, "body_to_receiver", "scattered"),
                       set_obj("person", True, "centre", "standing_still")),
          explained="auto")
    # ---- S02 multipath, cut scale + camera follow wavefront. Bed calm.
    b.add("v4-006-music-calm", "music", "Every", 5.84,
          ("meaning_turn", "Every signal begins the mechanism explanation so the bed gains the sampling arp pattern of measurement"),
          ("answer_question", "The viewer hears explanation replace uncertainty as reflections become the subject"),
          ACOUSTIC,
          {"meaning_turn": {"from_state": "intro_question", "to_state": "mechanism_calm"},
           "change": {"parameter": "instrumentation", "from": "intro_pad_sub", "to": "mechanism_arp"}})
    b.add("v4-007-cut-s02", "cut", "Every", 5.84,
          ("scale_inspection", "Every signal needs the same room read as a diagram so the cut tightens scale on reflectors"),
          ("reveal_mechanism", "The viewer now reads wall sofa floor person as named reflecting surfaces"),
          SPATIAL, {"change": "scale"},
          mutate=framing("medium", "room_front", 32, question="q_how_signal_travels", scl=1.6),
          explained="auto")
    b.add("v4-008-camera-follow-wave", "camera", "bounces", 6.74,
          ("physical_action", "Bounces sends the wavefront across surfaces so the camera follows its left to right travel"),
          ("reveal_mechanism", "The viewer follows one packet hitting each named surface toward the receiver"),
          OPTICS, {"reason": "follow", "target_object": "wavefront"},
          mutate=multi(framing("medium", "room_right", 32),
                       set_obj("wavefront", True, "surfaces_to_receiver", "reflecting")),
          explained="auto")
    b.add("v4-009-sfx-reflections", "sfx", "bounces", 6.74,
          ("physical_action", "Bounces produces four reflection ticks as paths contact wall furniture floor and people in order"),
          ("reveal_mechanism", "The viewer hears each surface contact at its own pan position and material"),
          ACOUSTIC, {"physical_source": {"object_id": "reflected_paths", "action": "impact"}})
    # ---- S03 receiver CU, cut scale, measure, CSI naming push.
    b.add("v4-010-cut-s03", "cut", "receiver", 9.62,
          ("scale_inspection", "The receiver is named where paths arrive so the cut inspects the receiver close up"),
          ("reveal_mechanism", "The viewer follows arriving reflections into the device that measures them"),
          SPATIAL, {"change": "scale"},
          mutate=multi(framing("close", "receiver_side", 50, space="receiver_closeup",
                               question="q_what_is_measured", scl=2.6),
                       set_obj("reflected_paths", True, "receiver_antenna", "converging")),
          explained="auto")
    b.add("v4-011-visual-measure", "visual", "measures", 10.22,
          ("physical_action", "Measures is spoken as converging reflections resolve into one ordered data packet at receiver"),
          ("reveal_mechanism", "The viewer sees measurement turn a tangle of paths into usable data"),
          SP, {"subject_object": "receiver", "transformation": "state_change"},
          mutate=multi(set_obj("receiver", True, "right", "measuring"),
                       set_obj("reflected_paths", True, "receiver_antenna", "ordered_packet")),
          explained="auto")
    b.add("v4-012-sfx-sample-lock", "sfx", "measures", 10.22,
          ("physical_action", "Measures samples the channel so the receiver blip converges and phase locks to a tone"),
          ("reveal_mechanism", "The viewer hears sampling settle instead of a mechanical relay click"),
          ACOUSTIC, {"physical_source": {"object_id": "receiver", "action": "electronic_emission"}})
    b.add("v4-013-visual-csi-bars", "visual", "name", 13.5,
          ("reveal_of_hidden", "The measurement has a name so frozen paths become CSI bars above the receiver readout"),
          ("reveal_mechanism", "The viewer sees the hidden measurement become a named subcarrier bar pattern"),
          SP, {"subject_object": "csi_bars", "transformation": "reveal"},
          mutate=set_obj("csi_bars", True, "above_receiver", "forming_rows"), explained="auto")
    b.add("v4-013b-visual-csi-named", "visual", "CSI", 15.22,
          ("reveal_of_hidden", "CSI attaches its label to the completed bars so the readout gains its spoken name"),
          ("answer_question", "The viewer connects the spoken abbreviation to the visible bar pattern"),
          SP, {"subject_object": "csi_bars", "transformation": "state_change"},
          mutate=set_obj("csi_bars", True, "above_receiver", "named_csi"), explained="auto")
    b.add("v4-014-camera-csi-detail", "camera", "CSI", 15.22,
          ("scale_inspection", "CSI names the bars so the camera pushes in to inspect the labelled CSI readout detail"),
          ("answer_question", "The viewer reads CSI attached to the bars that the measurement produced"),
          OPTICS, {"reason": "detail", "target_object": "csi_bars"},
          mutate=framing("macro", "receiver_side", 65, scl=3.4))
    b.add("v4-015-sfx-csi-rows", "sfx", "CSI", 15.22,
          ("physical_action", "CSI rows fill one by one so each stepped tone records one row of measurements"),
          ("reveal_mechanism", "The viewer hears the grid accumulate row by row rather than a decorative rise"),
          ACOUSTIC, {"physical_source": {"object_id": "csi_bars", "action": "electronic_emission"}})
    # ---- S04 home consequences, locked WS.
    b.add("v4-016-cut-s04", "cut", "Walk", 15.76,
          ("space_change", "Walk returns to the living room geography to test what a body does at home"),
          ("show_consequence", "The viewer sees the same room and CSI strip now respond to walking"),
          SPATIAL, {"change": "space"},
          mutate=multi(framing("wide", "room_front", 24, space="living_room",
                               question="q_body_effect_home", scl=1.0),
                       set_obj("csi_bars", True, "lower_third", "stable_readout"),
                       set_obj("wavefront", True, "around_body", "idle_field"),
                       set_obj("reflected_paths", True, "body_to_receiver", "stable")),
          explained="auto")
    b.add("v4-017-visual-walk-csi", "visual", "changes", 17.21,
          ("physical_action", "Changes is spoken while walking reshapes the CSI pattern step by step across centre"),
          ("show_consequence", "The viewer links each footstep position to a new CSI bar pattern"),
          SP, {"subject_object": "csi_bars", "transformation": "deformation"},
          mutate=multi(set_obj("person", True, "centre_right", "walking"),
                       set_obj("csi_bars", True, "lower_third", "reshaping_per_step")),
          explained="auto")
    b.add("v4-018-sfx-footsteps", "sfx", "changes", 17.21,
          ("physical_action", "Changes follows real footsteps on the floor so two foot contacts sound before pattern shift"),
          ("show_consequence", "The viewer hears the body cause the pattern change through floor contact"),
          ACOUSTIC, {"physical_source": {"object_id": "person", "action": "footsteps"}})
    b.add("v4-019-visual-breathing", "visual", "breathing", 19.41,
          ("physical_action", "Breathing moves only the chest so the CSI readout wobbles periodically with that small cycle"),
          ("provide_proof", "The viewer sees sensitivity reach a tiny periodic chest motion in lab systems"),
          SP, {"subject_object": "csi_bars", "transformation": "deformation"},
          mutate=multi(set_obj("person", True, "centre", "breathing_still"),
                       set_obj("csi_bars", True, "lower_third", "lab_breath_wobble")),
          explained="auto")
    b.add("v4-020-sfx-breath", "sfx", "breathing", 19.41,
          ("physical_action", "Breathing is airflow through the person so filtered breath noise follows the chest cycle"),
          ("provide_proof", "The viewer hears breath itself while the CSI ripple shares its rhythm"),
          ACOUSTIC, {"physical_source": {"object_id": "person", "action": "breathing"}})
    b.add("v4-021-visual-alert", "visual", "alerts", 23.38,
          ("physical_action", "Alerts happens only after the CSI spike crosses the threshold and lights the phone"),
          ("show_consequence", "The viewer sees threshold crossing become a motion alert on a real device"),
          SP, {"subject_object": "phone", "transformation": "state_change"},
          mutate=multi(set_obj("person", True, "centre_right", "stepping"),
                       set_obj("csi_bars", True, "lower_third", "threshold_crossed"),
                       set_obj("phone", True, "side_table", "motion_alert_lit")),
          explained="auto")
    b.add("v4-022-sfx-alert-chime", "sfx", "alerts", 23.38,
          ("physical_action", "Alerts lights the phone so the phone itself emits one notification chime"),
          ("show_consequence", "The viewer hears the device notification that the threshold crossing caused"),
          ACOUSTIC, {"physical_source": {"object_id": "phone", "action": "electronic_emission"}})
    b.add("v4-023-visual-disrupted", "visual", "disrupted", 25.68,
          ("physical_action", "Disrupted signals remain between devices while the room dims to transmitter body receiver only"),
          ("summarise", "The viewer sees no lens and no microphone are needed, only disrupted paths"),
          EM, {"subject_object": "reflected_paths", "transformation": "deformation"},
          mutate=multi(set_obj("reflected_paths", True, "between_devices", "disrupted_bright"),
                       set_obj("phone", True, "side_table", "dim"),
                       set_obj("person", True, "centre", "standing_still")),
          explained="auto")
    b.add("v4-024-sfx-dropout", "sfx", "disrupted", 25.68,
          ("physical_action", "Disrupted breaks the carrier between devices so the signal tone drops out and returns distorted"),
          ("reveal_mechanism", "The viewer hears absence and distortion as the information the body creates"),
          ACOUSTIC, {"physical_source": {"object_id": "wavefront", "action": "electronic_emission"}})
    # ---- S05 MIT lab. Bed tension at But. Cut space. Track person. Skeleton.
    b.add("v4-025-music-tension", "music", "But", 27.39,
          ("meaning_turn", "But researchers pushed further turns home motion into laboratory proof so the bed rises once"),
          ("show_contrast", "The viewer hears escalation from home alerts to research reconstruction"),
          ACOUSTIC,
          {"meaning_turn": {"from_state": "mechanism_calm", "to_state": "lab_tension"},
           "change": {"parameter": "instrumentation", "from": "mechanism_arp", "to": "lab_full_drums"}})
    b.add("v4-026-cut-s05", "cut", "researchers", 27.8,
          ("space_change", "Researchers move the story to the MIT lab with custom radio replacing the home router"),
          ("show_contrast", "The viewer keeps the same geometry while home gateway becomes laboratory rig"),
          SPATIAL, {"change": "space"},
          mutate=multi(framing("wide", "room_front", 24, space="mit_lab",
                               question="q_how_far_research", scl=1.0),
                       set_obj("router", False), set_obj("phone", False),
                       set_obj("lab_rig", True, "left", "custom_radio"),
                       set_obj("csi_bars", False),
                       set_obj("person", True, "centre_left", "walking"),
                       set_obj("reflected_paths", True, "body_to_canvas", "collecting")),
          explained="auto")
    b.add("v4-027-camera-track-person", "camera", "walking", 32.5,
          ("physical_action", "Walking carries the person across the lab so the camera tracks laterally locked to that walk"),
          ("provide_proof", "The viewer stays with the walking body whose reflections build the skeleton"),
          OPTICS, {"reason": "follow", "target_object": "person"},
          mutate=multi(framing("wide", "lab_track", 24),
                       set_obj("person", True, "centre_right", "walking")),
          explained="auto")
    b.add("v4-028-visual-skeleton", "visual", "skeleton", 33.30,
          ("reveal_of_hidden", "Skeleton is named as reflected paths terminate in joint points that connect into a walking skeleton"),
          ("provide_proof", "The viewer sees reflections reconstructed into joints walking in sync with the person"),
          SP, {"subject_object": "skeleton", "transformation": "reconstruction"},
          mutate=multi(set_obj("skeleton", True, "right_canvas", "walking_joints_connected"),
                       set_obj("reflected_paths", True, "body_to_canvas", "terminating_at_joints")),
          explained="auto")
    b.add("v4-029-sfx-joint-blips", "sfx", "skeleton", 33.30,
          ("physical_action", "Skeleton joints are placed sequentially so sparse blips mark each major joint the model locates"),
          ("provide_proof", "The viewer hears pose estimation place joints rather than a mechanical clock"),
          ACOUSTIC, {"physical_source": {"object_id": "skeleton", "action": "electronic_emission"}})
    # ---- S06 wall, NO cut.
    b.add("v4-030-visual-wall-in", "visual", "wall", 34.54,
          ("physical_action", "Wall slides between radio and person while the skeleton keeps walking uninterrupted behind it"),
          ("provide_proof", "The viewer sees occlusion hide the person without stopping radio reconstruction"),
          RIGID, {"subject_object": "wall", "transformation": "reveal"},
          mutate=multi(set_obj("wall", True, "between_rig_person", "occluding_person"),
                       set_obj("person", True, "centre_right", "hidden_walking")),
          explained="auto")
    b.add("v4-031-sfx-wall-ab", "sfx", "wall", 34.54,
          ("physical_action", "Wall passage attenuates the pulse so the clean tone returns muffled lowpass behind the wall"),
          ("provide_proof", "The viewer hears material attenuation rather than an impact thud"),
          ACOUSTIC, {"physical_source": {"object_id": "wavefront", "action": "electronic_emission"}})
    # ---- S07 Carnegie Mellon, cut space, regions, 3+3.
    b.add("v4-032-cut-s07", "cut", "Carnegie", 36.4,
          ("space_change", "Carnegie Mellon is a different lab setup so the cut replaces rig wall skeleton with arrays"),
          ("provide_proof", "The viewer reads three transmitters left person centre three receivers right"),
          SPATIAL, {"change": "space"},
          mutate=multi(framing("wide", "room_front", 24, space="carnegie_lab",
                               question="q_body_map", scl=1.0),
                       set_obj("lab_rig", False), set_obj("wall", False),
                       set_obj("skeleton", False),
                       set_obj("tx_array", True, "left_column", "dim"),
                       set_obj("rx_array", True, "right_column", "dim"),
                       set_obj("person", True, "centre", "standing_still"),
                       set_obj("body_regions", True, "on_person", "unlit"),
                       set_obj("reflected_paths", True, "arrays_via_body", "mapping")),
          explained="auto")
    b.add("v4-033-visual-regions-24", "visual", "twenty-four", 38.13,
          ("reveal_of_hidden", "Twenty-four body regions light in anatomical order on the person until the counter reaches twenty four"),
          ("provide_proof", "The viewer counts mapped regions on the body instead of reading a detached number card"),
          SP, {"subject_object": "body_regions", "transformation": "reconstruction"},
          mutate=set_obj("body_regions", True, "on_person", "all_24_lit"), explained="auto")
    b.add("v4-034-sfx-region-milestones", "sfx", "twenty-four", 38.13,
          ("physical_action", "Twenty-four regions complete in groups so four milestone ticks mark six twelve eighteen twentyfour"),
          ("provide_proof", "The viewer hears group completion without twenty four cluttering ticks"),
          ACOUSTIC, {"physical_source": {"object_id": "body_regions", "action": "electronic_emission"}})
    b.add("v4-035-visual-arrays-3plus3", "visual", "receivers", 40.54,
          ("physical_action", "Receivers light after transmitters so the counted three plus three array replaces camera input"),
          ("provide_proof", "The viewer counts the hardware arrangement that made the body map possible"),
          EM, {"subject_object": "rx_array", "transformation": "state_change"},
          mutate=multi(set_obj("tx_array", True, "left_column", "three_transmitting"),
                       set_obj("rx_array", True, "right_column", "three_receiving")),
          explained="auto")
    b.add("v4-036-sfx-array-nodes", "sfx", "receivers", 40.54,
          ("physical_action", "Receivers answer three transmitter pulses with three lower returns, one sound per counted node"),
          ("provide_proof", "The viewer hears emission and reception as different events in the array"),
          ACOUSTIC, {"physical_source": {"object_id": "rx_array", "action": "electronic_emission"}})
    # ---- S08 caveat home, bed pullback, prerequisites, calm denial.
    b.add("v4-037-music-pullback", "music", "That", 42.17,
          ("meaning_turn", "That was a controlled lab withdraws the claim so drums and arp leave with the caveat"),
          ("show_contrast", "The viewer hears honesty as removal, laboratory proof is not the living room"),
          ACOUSTIC,
          {"meaning_turn": {"from_state": "lab_tension", "to_state": "caveat_pullback"},
           "change": {"parameter": "instrumentation", "from": "lab_full_drums", "to": "caveat_sparse"}})
    b.add("v4-038-cut-s08", "cut", "controlled", 42.6,
          ("space_change", "Controlled lab shrinks to a bounded inset while the living room geography returns around it"),
          ("show_contrast", "The viewer sees lab results stay inside the inset and do not enter home"),
          SPATIAL, {"change": "space"},
          mutate=multi(framing("wide", "room_front", 24, space="living_room",
                               question="q_applies_at_home", scl=1.0),
                       set_obj("tx_array", False), set_obj("rx_array", False),
                       set_obj("body_regions", False),
                       set_obj("lab_inset", True, "back_wall", "bounded_lab"),
                       set_obj("router", True, "left", "idle_no_lens"),
                       set_obj("person", True, "centre", "standing_still"),
                       set_obj("reflected_paths", True, "body_to_receiver", "idle")),
          explained="auto")
    b.add("v4-039-visual-prerequisites", "visual", "training", 44.75,
          ("narration_claim", "Training placement and radio access appear as three unconnected prerequisites beside the router"),
          ("show_contrast", "The viewer sees named conditions missing rather than a home system already working"),
          SP, {"subject_object": "prerequisites", "transformation": "reveal"},
          mutate=multi(set_obj("prerequisites", True, "beside_router", "three_unconnected"),
                       set_obj("lab_inset", False)),
          explained="auto")
    b.add("v4-040-visual-calm-denial", "visual", "not", 48.23,
          ("narration_claim", "Not secretly filming settles the field to calm idle rings with no recording frame or red dot"),
          ("answer_question", "The viewer sees reassurance as absence of filming apparatus around the router"),
          EM, {"subject_object": "wavefront", "transformation": "state_change"},
          mutate=multi(set_obj("prerequisites", False),
                       set_obj("wavefront", True, "around_body", "calm_idle_rings"),
                       set_obj("router", True, "left", "idle_no_lens")),
          explained="auto")
    # ---- S09 standard/protocol. Bed theme at But L18.
    b.add("v4-041-music-theme", "music", "But", 49.30,
          ("meaning_turn", "But sensing became an official standard turns laboratory caveat into institutional real world consequence"),
          ("show_consequence", "The viewer hears the full bed return when sensing becomes standard practice"),
          ACOUSTIC,
          {"meaning_turn": {"from_state": "caveat_pullback", "to_state": "standard_theme"},
           "change": {"parameter": "instrumentation", "from": "caveat_sparse", "to": "standard_full"}})
    b.add("v4-042-cut-s09", "cut", "September", 50.2,
          ("scale_inspection", "September standard grows from a packet between devices so the cut inspects protocol space closer"),
          ("show_consequence", "The viewer moves from room physics to the rulebook devices now exchange"),
          SPATIAL, {"change": "scale"},
          mutate=multi(framing("medium", "protocol_front", 35, space="protocol_space",
                               question="q_what_devices_exchange", scl=1.7),
                       set_obj("packets", True, "between_devices", "packet_forming_plate"),
                       set_obj("person", True, "centre", "faint_subject")),
          explained="auto")
    b.add("v4-043-visual-standard-plate", "visual", "standard", 52.02,
          ("reveal_of_hidden", "Standard seals the dated document plate that grew out of the packet between devices"),
          ("provide_proof", "The viewer sees September 2025 stamped onto a physical standard document"),
          SP, {"subject_object": "document_plate", "transformation": "reveal"},
          mutate=multi(set_obj("document_plate", True, "centre_plate", "sep2025_sealed"),
                       set_obj("packets", True, "between_devices", "absorbed_into_plate")),
          explained="auto")
    b.add("v4-044-sfx-paper-stamp", "sfx", "standard", 52.02,
          ("physical_action", "Standard document is stamped on screen so paper and one seal stamp sound at contact"),
          ("provide_proof", "The viewer hears the institutional document being validated, nothing else"),
          ACOUSTIC, {"physical_source": {"object_id": "document_plate", "action": "impact"}})
    b.add("v4-045-visual-amendment-id", "visual", "amendment", 53.78,
          ("narration_claim", "Amendment resolves the plate text to IEEE 802.11bf naming the exact wireless sensing amendment"),
          ("provide_proof", "The viewer reads the standard number that narration alone does not spell out"),
          SP, {"subject_object": "document_plate", "transformation": "state_change"},
          mutate=set_obj("document_plate", True, "centre_plate", "ieee_80211bf_wlan"),
          explained="auto")
    b.add("v4-046-visual-request-feedback", "visual", "presence", 58.53,
          ("physical_action", "Presence feedback returns from receiver to transmitter after the labelled request packet travels across"),
          ("reveal_mechanism", "The viewer sees one way standard become two way request and feedback exchange"),
          EM, {"subject_object": "packets", "transformation": "emission"},
          mutate=multi(set_obj("packets", True, "receiver_to_router", "feedback_presence"),
                       set_obj("document_plate", True, "centre_plate", "dim_background")),
          explained="auto")
    b.add("v4-047-sfx-request-response", "sfx", "presence", 58.53,
          ("physical_action", "Presence feedback answers the request so a short transmit pair sounds in cause effect order"),
          ("reveal_mechanism", "The viewer hears protocol grammar replace the earlier reflection grammar"),
          ACOUSTIC, {"physical_source": {"object_id": "packets", "action": "electronic_emission"}})
    # ---- S10 consequences -> thesis -> CTA. Locked until Check push.
    b.add("v4-048-cut-s10", "cut", "help", 59.3,
          ("space_change", "Help returns to the living room to show wellness security occupancy consequences in this room"),
          ("show_consequence", "The viewer sees standard consequences land back in the original home geography"),
          SPATIAL, {"change": "space"},
          mutate=multi(framing("wide", "room_front", 24, space="living_room",
                               question="q_consequence_for_viewer", scl=1.0),
                       set_obj("document_plate", False), set_obj("packets", False),
                       set_obj("person", True, "centre", "resting_breathing"),
                       set_obj("csi_bars", True, "lower_third", "wellness_readout"),
                       set_obj("phone", True, "side_table", "dim")),
          explained="auto")
    b.add("v4-049-visual-security-entry", "visual", "security", 60.62,
          ("physical_action", "Security changes the room state as the person enters through the door and alert lights"),
          ("show_consequence", "The viewer sees entry detection as the second named use in noun order"),
          RIGID, {"subject_object": "person", "transformation": "state_change"},
          mutate=multi(set_obj("person", True, "door_right", "entering"),
                       set_obj("phone", True, "side_table", "security_alert_lit")),
          explained="auto")
    b.add("v4-050-visual-occupancy-empty", "visual", "occupancy-aware", 61.30,
          ("physical_action", "Occupancy-aware empties the room so lights settle because no person remains inside the space"),
          ("show_consequence", "The viewer sees absence itself become useful occupancy information for the home"),
          RIGID, {"subject_object": "room_boundary", "transformation": "state_change"},
          mutate=multi(set_obj("person", False),
                       set_obj("phone", True, "side_table", "dim"),
                       set_obj("room_boundary", True, "room", "empty_occupied_known")),
          explained="auto")
    b.add("v4-051-visual-routine-timeline", "visual", "routines", 63.74,
          ("reveal_of_hidden", "Routines accumulate the earlier rest entry empty marks into a repeated day timeline on wall"),
          ("show_consequence", "The viewer sees single events become private routine data over time"),
          SP, {"subject_object": "routine_timeline", "transformation": "reconstruction"},
          mutate=multi(set_obj("routine_timeline", True, "back_wall", "repeated_day_pattern"),
                       set_obj("person", True, "centre", "standing_still")),
          explained="auto")
    b.add("v4-052-music-outro", "music", "camera", 65.47,
          ("meaning_turn", "The camera thesis begins the conclusion so the bed strips to pad and sub for statement"),
          ("answer_question", "The viewer hears argument resolve before the single concrete checking action"),
          ACOUSTIC,
          {"meaning_turn": {"from_state": "standard_theme", "to_state": "conclusion_outro"},
           "change": {"parameter": "instrumentation", "from": "standard_full", "to": "outro_pad_sub"}})
    b.add("v4-053-visual-camera-dismissed", "visual", "never", 66.24,
          ("narration_claim", "Never dismisses the camera object at the room edge while field paths remain lit and sensing"),
          ("summarise", "The viewer sees the camera leave and the radio sensing continue without it"),
          RIGID, {"subject_object": "camera_object", "transformation": "state_change"},
          mutate=multi(set_obj("camera_object", True, "room_edge", "dimmed_exiting"),
                       set_obj("reflected_paths", True, "between_devices", "still_lit")),
          explained="auto")
    b.add("v4-054-visual-room-sensor", "visual", "sensor", 69.32,
          ("reveal_of_hidden", "Sensor lights the whole room boundary as paths merge into one room sized sensing volume"),
          ("summarise", "The viewer understands the room itself, not a lens, has become the instrument"),
          EM, {"subject_object": "room_boundary", "transformation": "reveal"},
          mutate=multi(set_obj("room_boundary", True, "room", "sensing_volume_lit"),
                       set_obj("camera_object", False),
                       set_obj("routine_timeline", True, "back_wall", "dim")),
          explained="auto")
    b.add("v4-055-sfx-room-resonance", "sfx", "sensor", 69.32,
          ("physical_action", "Sensor reveals the room volume so a low room resonance emerges and stays without a hit"),
          ("summarise", "The viewer hears the space that listens, matching the thesis of the film"),
          ACOUSTIC, {"physical_source": {"object_id": "room_boundary", "action": "vibration"}})
    b.add("v4-055b-visual-toggle-reveal", "visual", "Check", 69.75,
          ("reveal_of_hidden", "Check reveals the motion sensing toggle on the gateway settings surface beside the router"),
          ("show_consequence", "The viewer sees the exact setting state before the camera moves closer"),
          SP, {"subject_object": "gateway_toggle", "transformation": "reveal"},
          mutate=set_obj("gateway_toggle", True, "on_router", "motion_sensing_shown"),
          explained=[{"object": "gateway_toggle", "change": "appear", "mechanism": "occlusion_reveal"}])
    b.add("v4-056-camera-push-toggle", "camera", "Check", 69.75,
          ("scale_inspection", "Check asks for one gateway setting so the camera pushes from room to the gateway toggle"),
          ("show_consequence", "The viewer ends on the concrete motion sensing toggle they can inspect themselves"),
          OPTICS, {"reason": "detail", "target_object": "gateway_toggle"},
          mutate=framing("close", "gateway_side", 55, scl=2.4))
    b.add("v4-057-sfx-toggle-click", "sfx", "Check", 69.75,
          ("physical_action", "Check shows the settings toggle so one toggle click sounds from that visible control"),
          ("show_consequence", "The viewer hears the exact control the call to action asks them to touch"),
          ACOUSTIC, {"physical_source": {"object_id": "gateway_toggle", "action": "switch_click"}})
    return {"schema_version": "4.0", "video_id": "wifi-sensing-v4",
            "duration_s": DURATION_S,
            "transcript": [{"word": w["w"], "start_s": w["start"], "end_s": w["end"]} for w in words],
            "objects": [{"id": oid, "label": label} for oid, label in OBJECTS],
            "initial_state": initial_state(), "events": b.events}

def load_words():
    tr = json.loads((REPO / "work/wifi-sensing-v3/transcript.json").read_text(encoding="utf-8"))
    return [w for seg in tr["segments"] for w in seg["words"]]

if __name__ == "__main__":
    manifest = build(load_words())
    out = HERE / "motivation-manifest.json"
    out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {out} events={len(manifest['events'])}")
