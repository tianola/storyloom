"""The project-wide gate registry: every gate, one entry, no orphans.

A gate that exists in code but not here is a gate nobody can audit, and a gate listed here
that no code emits is a promise the build does not keep. Both directions are checked:
`test_gates.py` asserts every stage-contract gate id (`workflow/stage_contract.py`) is
registered, and every registered gate names its stage, its severity and its status in this
rework (kept / changed / added / removed).

Severity spellings are the gate's own: `error` fails the build, `warn` is advice the
operator may overrule. `rung` means the archival ladder decides (`warn` rung advises,
`closed` rung refuses) — see `workflow/archive.py`.

Statuses:
  kept     the gate is unchanged by this rework (its code was read, not re-verified here)
  changed  the gate still covers the same need, but what it checks or how it fires moved
  added    new in this rework, with a failing test named in `proven_by`
  removed  deleted — never done silently; a removal names the gate that covers the need now
"""
from __future__ import annotations

from workflow.stage_contract import STAGES

SEVERITIES = ("error", "warn", "rung")
STATUSES = ("kept", "changed", "added", "removed")

# id: {stage, severity, status, checks, proven_by}
# `proven_by` names the test module that fails when the gate stops working; empty means the
# gate was read in this audit but has no dedicated failing test yet — an honest gap, not a
# claim.
GATES = {
    # --- stage-contract gates (added): the contract each stage declares, judged by the next
    "script-gate": {"stage": "script", "severity": "error", "status": "kept",
                    "checks": "the script gate (tools/qc_script.py) must pass before any synthesis",
                    "proven_by": "python/test_qc_script.py"},
    "narration-manifest": {"stage": "narration", "severity": "error", "status": "kept",
                           "checks": "vo/manifest[-en].json exists and its utterances match the script lines",
                           "proven_by": "python/test_make_episode.py"},
    "shot-coverage": {"stage": "shots", "severity": "error", "status": "changed",
                      "checks": "every utterance has a shot and every shot is spoken over — now cut-aware: "
                                "a cut episode is judged on its shots' lines, not on shot ids "
                                "(workflow/episode.py:require_coverage)",
                      "proven_by": "python/test_stage_contract.py"},
    "archive-evidence": {"stage": "shots", "severity": "error", "status": "changed",
                         "checks": "split by role (P-1): an evidence record names the specific thing it "
                                   "shows (depicts) and only plays under a line that names it; a "
                                   "place-establishing record names the place, carries a visible "
                                   "date_label and an establishes note, and is hint-placed only "
                                   "(tools/plan_shots.py)",
                         "proven_by": "python/test_plan_shots.py"},
    "caption-coverage": {"stage": "captions", "severity": "error", "status": "kept",
                         "checks": "captions[-en].srt and word_timing[-en].json exist and cover the manifest",
                         "proven_by": "python/test_captions.py"},
    "lengths-match": {"stage": "lengths", "severity": "error", "status": "kept",
                      "checks": "shot_lengths[-en].json exists and its beats sum to the narration",
                      "proven_by": "python/test_make_episode.py"},
    "storyboard-valid": {"stage": "plan", "severity": "error", "status": "kept",
                         "checks": "storyboard[-en].json validates against workflow/scenes.json",
                         "proven_by": "python/test_storyboard.py"},
    "archive-mix": {"stage": "plan", "severity": "rung", "status": "changed",
                    "checks": "the archival mix is judged by the profile ladder; the 20% share floor is "
                              "gone (owner decision 2026-11-17, contract min_share.archive 0.0) and "
                              "archive.evidence is the gate that replaced it — see docs/DESIGN-BIBLE.md",
                    "proven_by": "python/test_qc_archive_layer.py"},
    "archive-rights": {"stage": "ingest", "severity": "error", "status": "kept",
                       "checks": "every archival shot cites a rights row that exists and documents the "
                                 "same file (workflow/archive.py)",
                       "proven_by": "python/test_archive_records.py"},
    "archive-ingest": {"stage": "ingest", "severity": "error", "status": "kept",
                       "checks": "each archival source encodes to a canvas-shaped clip, never mirrored "
                                 "over readable text, with its credit plate (tools/archive_ingest.py)",
                       "proven_by": "python/test_archive_ingest.py"},
    "beat-renders-present": {"stage": "render", "severity": "error", "status": "kept",
                             "checks": "renders/3d[-en]/<beat>.mp4 exists for every 3D beat in the shot table; "
                                       "a deleted beat reopens the stage",
                             "proven_by": "python/test_make_episode.py"},
    "framing-reports": {"stage": "render", "severity": "warn", "status": "kept",
                        "checks": "renders/3d[-en]/<beat>.framing.json reports are read as framing warnings",
                        "proven_by": "python/test_qc_episode.py"},
    "assemble-complete": {"stage": "assemble", "severity": "error", "status": "kept",
                          "checks": "the master exists, is the full narration length, and carries audio",
                          "proven_by": "python/test_qc_episode.py"},
    "episode-qc": {"stage": "qc", "severity": "error", "status": "kept",
                   "checks": "tools/qc_episode.py prints no errors on the shipped master",
                   "proven_by": "python/test_qc_episode.py"},
    # --- stale-output gates (added)
    "stale-output": {"stage": "project", "severity": "error", "status": "added",
                     "checks": "a finished stage whose outputs predate its inputs is re-run, not trusted "
                               "(workflow/stage_contract.py:outputs_older_than_inputs; "
                               "tools/make_episode.py:status)",
                     "proven_by": "python/test_stage_contract.py"},
    "master_stale": {"stage": "qc", "severity": "error", "status": "added",
                     "checks": "the master predates vo/manifest[-en].json, the shot table or storyboard[-en].json — "
                               "it was not built from the artefacts on disk now (tools/qc_episode.py)",
                     "proven_by": "python/test_qc_episode.py"},
    "manifest_missing": {"stage": "qc", "severity": "error", "status": "added",
                         "checks": "a missing or unreadable narration manifest is a finding, not a "
                                   "traceback — the gate reports, it does not crash (tools/qc_episode.py)",
                         "proven_by": "python/test_qc_episode.py"},
    # --- model routing (changed)
    "model-routing": {"stage": "project", "severity": "error", "status": "changed",
                      "checks": "with STORYLOOM_MODEL_ROUTING=1 the model actually sent follows the call's "
                                "role (plan stays Opus, QC never leaves the default); before this rework "
                                "model_for() answered correctly while _call always sent MODEL, so the "
                                "opt-in changed nothing (tools/claude_client.py)",
                      "proven_by": "python/test_claude_tools.py"},
    # --- episode-gate finding codes (kept): the verdicts tools/qc_episode.py can emit
    "master_missing": {"stage": "qc", "severity": "error", "status": "kept",
                       "checks": "no master file, nothing to judge", "proven_by": ""},
    "shot_map_missing": {"stage": "qc", "severity": "error", "status": "kept",
                         "checks": "no published shot map (shots[-en].json / cut[-en].resolved.json)",
                         "proven_by": ""},
    "motion_unmeasured": {"stage": "qc", "severity": "error", "status": "kept",
                          "checks": "a shot with no motion measurement cannot be judged for static hold",
                          "proven_by": "python/test_qc_episode.py"},
    "static_hold": {"stage": "qc", "severity": "error", "status": "kept",
                    "checks": "a shot holding under the still threshold past the static limit reads as a photograph",
                    "proven_by": "python/test_qc_episode.py"},
    "slow_shot": {"stage": "qc", "severity": "warn", "status": "kept",
                  "checks": "a shot above the still threshold but in the slowest band",
                  "proven_by": "python/test_qc_episode.py"},
    "hook_static": {"stage": "qc", "severity": "error", "status": "kept",
                    "checks": "the opening hook window measures as a still",
                    "proven_by": "python/test_qc_episode.py"},
    "loudness_off_target": {"stage": "qc", "severity": "error", "status": "kept",
                            "checks": "integrated loudness off the contract target beyond tolerance",
                            "proven_by": "python/test_qc_episode.py"},
    "true_peak_over": {"stage": "qc", "severity": "error", "status": "kept",
                       "checks": "true peak over the contract ceiling",
                       "proven_by": "python/test_qc_episode.py"},
    "music_bed_unmeasurable": {"stage": "qc", "severity": "error", "status": "kept",
                               "checks": "no momentary floor readable from master or stem, so the bed cannot be judged",
                               "proven_by": "python/test_qc_episode.py"},
    "music_bed_missing": {"stage": "qc", "severity": "error", "status": "kept",
                          "checks": "the master's floor between the words is not lifted over the bare narration",
                          "proven_by": "python/test_qc_episode.py"},
    "audio_mono": {"stage": "qc", "severity": "warn", "status": "kept",
                   "checks": "fewer channels than the contract asks for", "proven_by": ""},
    "audio_sample_rate_low": {"stage": "qc", "severity": "warn", "status": "kept",
                              "checks": "sample rate under the contract floor", "proven_by": ""},
    "canvas_resolution": {"stage": "qc", "severity": "error", "status": "kept",
                          "checks": "master resolution is not the contracted canvas",
                          "proven_by": "python/test_qc_episode.py"},
    "canvas_fps": {"stage": "qc", "severity": "error", "status": "kept",
                   "checks": "master frame rate is not the contracted fps",
                   "proven_by": "python/test_qc_episode.py"},
    "duration_mismatch": {"stage": "qc", "severity": "error", "status": "kept",
                          "checks": "master duration disagrees with the narration manifest beyond tolerance",
                          "proven_by": "python/test_qc_episode.py"},
    "no_audio": {"stage": "qc", "severity": "error", "status": "kept",
                 "checks": "the master has no audio stream", "proven_by": ""},
    "multiple_video_streams": {"stage": "qc", "severity": "warn", "status": "kept",
                               "checks": "more than one video stream; players pick the first",
                               "proven_by": ""},
    "no_captions": {"stage": "qc", "severity": "error", "status": "kept",
                    "checks": "no subtitle stream in the master (error because captions_required)",
                    "proven_by": ""},
    "shot_missing": {"stage": "qc", "severity": "error", "status": "kept",
                     "checks": "narration with no shot — the assembler fills it with black",
                     "proven_by": "python/test_qc_episode.py"},
    "shot_too_long": {"stage": "qc", "severity": "warn", "status": "kept",
                      "checks": "a shot past the max shot length without a cut",
                      "proven_by": "python/test_qc_episode.py"},
    "licence_entry_incomplete": {"stage": "qc", "severity": "error", "status": "kept",
                                 "checks": "a licence-manifest entry missing required keys",
                                 "proven_by": ""},
    "archive_opt_out_invalid": {"stage": "qc", "severity": "error", "status": "kept",
                                "checks": "the episode's archive record is not a valid opt-out",
                                "proven_by": "python/test_qc_archive_layer.py"},
    "archive_ledger_invalid": {"stage": "qc", "severity": "error", "status": "kept",
                               "checks": "the rights ledger does not load",
                               "proven_by": "python/test_qc_archive_layer.py"},
    "archive_records_invalid": {"stage": "qc", "severity": "error", "status": "kept",
                                "checks": "the archival records file does not load",
                                "proven_by": "python/test_qc_archive_layer.py"},
    "archive_shot_without_record": {"stage": "qc", "severity": "error", "status": "kept",
                                    "checks": "an archival shot on the timeline has no rights record",
                                    "proven_by": "python/test_qc_archive_layer.py"},
    "archive_record_without_shot": {"stage": "qc", "severity": "error", "status": "kept",
                                    "checks": "a rights record describes footage not in the film",
                                    "proven_by": "python/test_qc_archive_layer.py"},
    "archive_mix_unmeasurable": {"stage": "qc", "severity": "error", "status": "kept",
                                 "checks": "the archival mix cannot be computed from the timeline",
                                 "proven_by": "python/test_qc_archive_layer.py"},
    "archival_shot_long": {"stage": "qc", "severity": "warn", "status": "kept",
                           "checks": "an archival shot past the two-four-six ceiling",
                           "proven_by": "python/test_qc_archive_layer.py"},
    "shared_finish_unreported": {"stage": "qc", "severity": "error", "status": "kept",
                                 "checks": "no finishing-pass report, so nothing proves the shared grade ran",
                                 "proven_by": "python/test_qc_archive_layer.py"},
    "shared_finish_missing": {"stage": "qc", "severity": "error", "status": "kept",
                              "checks": "the finishing pass reported a graded master that is not there",
                              "proven_by": ""},
    "shared_finish_off_contract": {"stage": "qc", "severity": "error", "status": "kept",
                                   "checks": "the grade that ran is not the house grade",
                                   "proven_by": "python/test_qc_archive_layer.py"},
    "shared_finish_digest_moved": {"stage": "qc", "severity": "error", "status": "kept",
                                   "checks": "the graded master no longer matches the digest the pass recorded",
                                   "proven_by": "python/test_qc_archive_layer.py"},
    "blend_luma_unmeasured": {"stage": "qc", "severity": "warn", "status": "kept",
                              "checks": "a blend shot with no measured frame",
                              "proven_by": "python/test_qc_archive_layer.py"},
    "blend_luma_off_band": {"stage": "qc", "severity": "warn", "status": "kept",
                            "checks": "a blend shot's exposure sits outside the episode band",
                            "proven_by": "python/test_qc_archive_layer.py"},
    "cut_loudness_unmeasured": {"stage": "qc", "severity": "warn", "status": "kept",
                                "checks": "the mix step across an archival boundary could not be measured",
                                "proven_by": "python/test_qc_archive_layer.py"},
    "cut_loudness_jump": {"stage": "qc", "severity": "warn", "status": "kept",
                          "checks": "the mix moves too far across an archival boundary",
                          "proven_by": "python/test_qc_archive_layer.py"},
    "cut_rhythm_slow": {"stage": "qc", "severity": "error", "status": "kept",
                        "checks": "the median shot is too long — the film cuts at one even pace",
                        "proven_by": "python/test_qc_episode.py"},
    "cut_rhythm_no_quick": {"stage": "qc", "severity": "error", "status": "kept",
                              "checks": "no quick transform cuts anywhere in the film",
                              "proven_by": "python/test_qc_episode.py"},
    "cut_rhythm_no_hold": {"stage": "qc", "severity": "error", "status": "kept",
                           "checks": "nothing is explained in one held, moving shot",
                           "proven_by": "python/test_qc_episode.py"},
    "picture_out_of_sync": {"stage": "qc", "severity": "error", "status": "kept",
                            "checks": "the cuts land away from where the edit put them — picture and voice drifted",
                            "proven_by": "python/test_qc_episode.py"},
    "cut_detector_misses": {"stage": "qc", "severity": "warn", "status": "kept",
                            "checks": "the scene detector found too few of the edit's known cuts",
                            "proven_by": "python/test_qc_episode.py"},
    "cut_rhythm_known": {"stage": "qc", "severity": "warn", "status": "kept",
                         "checks": "report of the edit's own rhythm when the detector is trusted",
                         "proven_by": "python/test_qc_episode.py"},
    "empty_shot": {"stage": "qc", "severity": "warn", "status": "kept",
                   "checks": "a shot carries almost nothing in the picture",
                   "proven_by": "python/test_qc_episode.py"},
    "framing": {"stage": "qc", "severity": "warn", "status": "kept",
                "checks": "the builder's framing report for a rendered beat",
                "proven_by": "python/test_qc_episode.py"},
    # --- archival library findings (kept): the words workflow/archive.py reports
    "layer_unknown": {"stage": "qc", "severity": "rung", "status": "kept",
                      "checks": "screen time on a layer the mix taxonomy does not name",
                      "proven_by": "python/test_qc_archive_layer.py"},
    "archive_layer_missing": {"stage": "qc", "severity": "rung", "status": "kept",
                              "checks": "the film has no archival screen time at all",
                              "proven_by": "python/test_qc_archive_layer.py"},
    "archive_share_low": {"stage": "qc", "severity": "rung", "status": "kept",
                          "checks": "archival share under the profile floor (floor is 0.0: fires only "
                                    "when a floor is set again)",
                          "proven_by": "python/test_qc_archive_layer.py"},
    "archive_act_missing": {"stage": "qc", "severity": "rung", "status": "kept",
                            "checks": "an act holds fewer archival shots than the profile requires",
                            "proven_by": "python/test_qc_archive_layer.py"},
    "archive_layer_opted_out": {"stage": "qc", "severity": "rung", "status": "kept",
                                "checks": "the archival layer is waived for this episode, with reason, "
                                          "scope, approver and expiry on record",
                                "proven_by": "python/test_qc_archive_layer.py"},
    # --- fern-grade redesign (added 2026-12-16): retention/packaging/rhythm/type/sound
    "fern-retention": {"stage": "script", "severity": "warn", "status": "added",
                "checks": "hook word budget, wpm/sentence pacing, turn gaps, chapter rehooks and open loops per chapter (workflow/fern_grade.py retention_findings, enforced in qc_script)",
                "proven_by": "python/test_fern_grade.py"},
    "fern-packaging": {"stage": "script", "severity": "warn", "status": "added",
                "checks": "title/thumbnail promise: 3 variants, title length, thumbnail <=3 complementary words, promise line declared (workflow/fern_grade.py packaging_findings)",
                "proven_by": "python/test_fern_grade.py"},
    "fern-known-rhythm": {"stage": "qc", "severity": "warn", "status": "added",
                "checks": "known-cut shot rhythm from storyboard (cuts/min, hook density, median, CoV, labels/min), detector remains sync check (tools/qc_fern_grade.py)",
                "proven_by": "python/test_fern_grade.py"},
    "fern-type-color": {"stage": "plan", "severity": "error", "status": "added",
                "checks": "single-source palette (drift is an error), unified type scale, paper/ink contrast (workflow/fern_grade.py type_color_findings)",
                "proven_by": "python/test_fern_grade.py"},
    # --- Keyframes phase A/B (added 2026-12-18): word-lock, still, sentence-image, moves
    "keyframes-word-lock": {"stage": "qc", "severity": "warn", "status": "added",
                "checks": "declared word: events resolve unambiguously (word:x, #n, @uNNN, :end) and measured motion events sit near word onsets on the master (workflow/word_lock.py, tools/qc_keyframes.py); warn-first long-form thresholds in style.json fern_grade.keyframes",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "keyframes-still": {"stage": "qc", "severity": "warn", "status": "added",
                "checks": "no undeclared still over 2s inside a storyboard shot, measured lag-5 frame-diff per shot; a declared hold with hold_reason is exempt (workflow/motion_measure.py, tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "sentence-image": {"stage": "plan", "severity": "warn", "status": "added",
                "checks": "every narration sentence brings a cut, reveal, transform or camera event starting inside it (workflow/sentence_image.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "moves-presets": {"stage": "plan", "severity": "error", "status": "added",
                "checks": "storyboard shot presets name the pre-decided moves vocabulary (workflow/moves.py, style.json fern_grade.moves); an unknown preset or a hold without a reason refuses the storyboard",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "sound-first-cues": {"stage": "assemble", "severity": "warn", "status": "added",
                "checks": "each sound cue names its beat and event word (at_word) and its at_seconds matches that word on the film clock within 0.3s (tools/qc_keyframes.py sound_first_findings)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "count-up-word": {"stage": "plan", "severity": "warn", "status": "added",
                "checks": "a counter is a count_up tied to the number's word:, 0.5-0.8s ease-out, final value held (workflow/moves.py count_up_value)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "hidden-layer-accent": {"stage": "plan", "severity": "warn", "status": "added",
                "checks": "canonical accent #d9822b means the hidden/critical layer (document highlight, server drawer cards, scale fill, label leader); warm #e0a458 is practical light only (style.json fern_grade.keyframes.hidden_layer_rule)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "word_lock_ambiguous": {"stage": "qc", "severity": "warn", "status": "added",
                "checks": "a declared word: event occurs more than once in its beat and names no occurrence (#n/@uNNN) (tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "word_lock_missing": {"stage": "qc", "severity": "warn", "status": "added",
                "checks": "a declared word: event does not occur in its beat/utterance (tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "word_lock_distance": {"stage": "qc", "severity": "warn", "status": "added",
                "checks": "measured motion events sit too far from word onsets (median/within-share warn lines) (tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "still_undeclared": {"stage": "qc", "severity": "warn", "status": "added",
                "checks": "an undeclared still over 2s inside a storyboard shot (tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "sentence_without_image": {"stage": "plan", "severity": "warn", "status": "added",
                "checks": "a narration sentence with no visual event starting inside it (tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "sound_cue_not_word_locked": {"stage": "assemble", "severity": "warn", "status": "added",
                "checks": "a sound cue naming no event word, or an ambiguous/missing one (tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "sound_cue_time_drift": {"stage": "assemble", "severity": "warn", "status": "added",
                "checks": "a sound cue time disagreeing with its event word on the film clock (tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "keyframes_unmeasured": {"stage": "qc", "severity": "warn", "status": "added",
                "checks": "the word-lock/still measurement could not run; reported, not passed (tools/qc_keyframes.py)",
                "proven_by": "python/test_keyframes_phase_ab.py"},
    "fern-sound-cues": {"stage": "assemble", "severity": "warn", "status": "added",
                "checks": "sound cue sheet per beat with licence/fallback, cue gaps, loudness/true-peak/silence continuity (workflow/fern_grade.py sound_findings)",
                "proven_by": "python/test_fern_grade.py"},
}


def registry() -> dict:
    """The whole registry, as data."""
    return dict(GATES)


def gate(gate_id: str) -> dict:
    """One gate's entry, or a KeyError that names the missing gate rather than returning None
    — a lookup that silently returns nothing is how an unregistered gate ships."""
    if gate_id not in GATES:
        raise KeyError(f"gate {gate_id!r} is not registered in workflow/gates.py; "
                       "register it before any code emits it")
    return GATES[gate_id]


def validate() -> list[str]:
    """Problems with the registry itself: unknown stages, severities or statuses, and empty
    checks. A registry that cannot validate itself cannot judge a gate."""
    problems = []
    for gate_id, entry in GATES.items():
        if entry["stage"] not in STAGES and entry["stage"] != "project":
            problems.append(f"{gate_id}: unknown stage {entry['stage']!r}")
        if entry["severity"] not in SEVERITIES:
            problems.append(f"{gate_id}: unknown severity {entry['severity']!r}")
        if entry["status"] not in STATUSES:
            problems.append(f"{gate_id}: unknown status {entry['status']!r}")
        if not str(entry.get("checks", "")).strip():
            problems.append(f"{gate_id}: no checks described")
    return problems
