"""Storyloom v9 story architecture gates (Charles Zheng techniques).

Technique -> measurable gate, honesty over retention claims.  The
validator reads declarative metadata in beat_sheet["story_architecture"]
plus duration/script and proves each technique EXISTS, is consistent
and is honest.  It never claims a retention effect: thresholds are
design choices to be tuned only from real channel analytics.

Gates: promise_clock, chekhov_plant_payoff, hook_frame0,
term_after_function, number_anchor, midpoint_deficit,
closing_contrast_bookend, question_ladder, honesty.
Fixtures below MUST fail (generic / no plant-payoff / no clock /
name-first / number without anchor), Wi-Fi v9 sheet must pass.
"""
from __future__ import annotations

import copy


def clock_value(t, start_s, end_s, freeze_spans):
    """Journey progress 0..1 at time t; frozen inside explainer spans.

    Active time excludes freeze spans, so the HUD value is monotonic,
    constant during a declared explainer pause, exactly 0 at/before
    start and exactly 1 at/after end.  Pure function: unit-testable
    without rendering.
    """
    def active(x):
        frozen = 0.0
        for span in freeze_spans or []:
            a, b = float(span["start_s"]), float(span["end_s"])
            frozen += max(0.0, min(x, b) - a) if x > a else 0.0
        return x - frozen
    total = active(float(end_s)) - active(float(start_s))
    if total <= 0:
        return 0.0
    return max(0.0, min(1.0, (active(float(t)) - active(float(start_s))) / total))


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validate_architecture(sheet: dict) -> dict:
    f: list[str] = []
    dur = sheet.get("duration_s") or 0
    script = (sheet.get("script") or "").lower()
    arch = sheet.get("story_architecture") or {}
    if not dur:
        f.append("SA0 duration_s missing")
    if not arch:
        f.append("SA0 story_architecture missing (generic sheet)")

    # --- promise_clock -------------------------------------------------
    clock = arch.get("promise_clock") or {}
    freezes = clock.get("freeze_spans") or []
    if not clock:
        f.append("SA1 promise_clock missing")
    else:
        for k in ("label", "quantity", "unit", "source"):
            if not str(clock.get(k) or "").strip():
                f.append(f"SA1 promise_clock.{k} empty")
        if not (_num(clock.get("declared_s")) and clock["declared_s"] <= 3.0):
            f.append("SA1 promise not declared within 3s")
        if not (_num(clock.get("start_s")) and _num(clock.get("end_s"))
                and clock["start_s"] < clock["end_s"] <= dur):
            f.append("SA1 promise_clock start/end invalid")
        if clock.get("hud_visible_from_s", 99) > 0.0:
            f.append("SA1 HUD not visible from frame 0")
        for span in freezes:
            if not str(span.get("reason") or "").strip():
                f.append("SA1 freeze span without explainer reason")
            if not span.get("explainer_pause"):
                f.append("SA1 freeze span not flagged explainer_pause")
        if _num(clock.get("start_s")) and _num(clock.get("end_s")):
            vals = [clock_value(t / 2, clock["start_s"], clock["end_s"], freezes)
                    for t in range(int(dur * 2) + 1)]
            if any(b < a - 1e-9 for a, b in zip(vals, vals[1:])):
                f.append("SA1 clock value not monotonic")
            if clock_value(clock["end_s"], clock["start_s"],
                           clock["end_s"], freezes) != 1.0:
                f.append("SA1 clock does not reach payoff value at end")
            for span in freezes:
                mid = (span["start_s"] + span["end_s"]) / 2
                if abs(clock_value(span["start_s"], clock["start_s"],
                                   clock["end_s"], freezes)
                       - clock_value(mid, clock["start_s"],
                                     clock["end_s"], freezes)) > 1e-9:
                    f.append("SA1 clock does not freeze in explainer span")

    # --- chekhov_plant_payoff ------------------------------------------
    pro = arch.get("protagonist") or {}
    if not pro:
        f.append("SA2 protagonist missing (no plant/payoff)")
    else:
        pid = str(pro.get("id") or "")
        if not pid or pid.lower() not in script:
            f.append("SA2 protagonist id not planted in script")
        if script.count(pid.lower()) < 2:
            f.append("SA2 protagonist id has no payoff in script")
        if not (_num(pro.get("plant_s")) and dur and pro["plant_s"] <= 0.20 * dur):
            f.append("SA2 plant after 20% of duration")
        if not (_num(pro.get("payoff_s")) and dur and pro["payoff_s"] >= 0.75 * dur):
            f.append("SA2 payoff before 75% of duration")
        apps = pro.get("appearances_s") or []
        if len([t for t in apps if _num(t) and pro.get("plant_s", 0) < t
                < pro.get("payoff_s", dur)]) < 1:
            f.append("SA2 no intermediate protagonist appearance")
        if not str(pro.get("payoff_consequence") or "").strip():
            f.append("SA2 payoff without consequence")
        planted = set(pro["planted"]) if "planted" in pro else {pid}
        paid = set(pro["paid_off"]) if "paid_off" in pro else {pid}
        if not planted <= paid:
            f.append(f"SA2 planted without payoff: {sorted(planted - paid)}")

    # --- hook_frame0 -----------------------------------------------------
    hook = arch.get("hook_frame0") or {}
    if not hook:
        f.append("SA3 hook_frame0 missing")
    else:
        for k in ("object", "place", "contradiction", "truth_basis"):
            if not str(hook.get(k) or "").strip():
                f.append(f"SA3 hook_frame0.{k} empty")
        if hook.get("visible_at_s", 99) != 0.0:
            f.append("SA3 hook object+place not visible at frame 0")
        if not (_num(hook.get("contradiction_s")) and hook["contradiction_s"] <= 3.0):
            f.append("SA3 contradiction not stated within 3s")
        if not (_num(hook.get("partial_answer_s")) and hook["partial_answer_s"] <= 15.0):
            f.append("SA3 no partial answer within 15s")
        if not (_num(hook.get("full_answer_s")) and dur
                and hook["full_answer_s"] >= 0.75 * dur):
            f.append("SA3 hook has no full-answer payoff (clickbait)")

    # --- term_after_function ---------------------------------------------
    terms = arch.get("terms") or []
    if not terms:
        f.append("SA4 no terms declared")
    for term in terms:
        name_t, func_t = term.get("name_spoken_s"), term.get("function_shown_s")
        if not (_num(name_t) and _num(func_t)):
            f.append(f"SA4 term {term.get('term')!r} missing times")
        elif term.get("pretraining_exception"):
            if not str(term.get("exception_reason") or "").strip():
                f.append(f"SA4 term {term.get('term')!r} exception without reason")
        elif not (0 < name_t - func_t <= 3.0):
            f.append(f"SA4 term {term.get('term')!r} named before/without "
                     f"function (function {func_t}, name {name_t})")

    # --- number_anchor ---------------------------------------------------
    numbers = arch.get("numbers") or []
    if not numbers:
        f.append("SA5 no hero numbers declared")
    for n in numbers:
        anchor = n.get("anchor") or {}
        if not str(anchor.get("object") or "").strip():
            f.append(f"SA5 number {n.get('value')!r} without bodily anchor")
        if not str(n.get("source") or "").strip():
            f.append(f"SA5 number {n.get('value')!r} without source")
        if _num(n.get("value")) and _num(anchor.get("value")) \
                and _num(anchor.get("ratio_claimed")) and anchor["value"]:
            ratio = n["value"] / anchor["value"]
            if abs(ratio - anchor["ratio_claimed"]) > 0.20 * max(1.0, abs(anchor["ratio_claimed"])):
                f.append(f"SA5 anchor ratio wrong for {n.get('value')!r}: "
                         f"{ratio:.3g} vs claimed {anchor['ratio_claimed']}")

    # --- midpoint_deficit --------------------------------------------------
    mid = arch.get("midpoint_deficit") or {}
    if not mid:
        f.append("SA6 midpoint_deficit missing")
    else:
        if not (_num(mid.get("at_s")) and dur and 0.40 * dur <= mid["at_s"] <= 0.60 * dur):
            f.append("SA6 deficit outside 40-60% of duration")
        for k in ("deficit", "question", "evidence"):
            if not str(mid.get(k) or "").strip():
                f.append(f"SA6 midpoint_deficit.{k} empty")
        if not (_num(mid.get("stakes_before")) and _num(mid.get("stakes_after"))
                and mid["stakes_after"] > mid["stakes_before"]):
            f.append("SA6 stakes do not rise at midpoint")
        if not (_num(mid.get("resolution_s")) and _num(mid.get("at_s"))
                and mid["resolution_s"] > mid["at_s"]):
            f.append("SA6 deficit never resolved")

    # --- closing_contrast_bookend ------------------------------------------
    book = arch.get("closing_contrast_bookend") or {}
    if not book:
        f.append("SA7 closing_contrast_bookend missing")
    else:
        if not book.get("open_shot_id") or not book.get("close_shot_id"):
            f.append("SA7 bookend shot ids missing")
        if book.get("shot_family") and book.get("open_family") != book.get("close_family"):
            f.append("SA7 bookend families differ")
        if not str(book.get("delta") or "").strip():
            f.append("SA7 bookend without declared delta")
        contrast = book.get("contrast") or {}
        for side in ("before", "after"):
            part = contrast.get(side) or {}
            if not str(part.get("text") or "").strip() \
                    or not str(part.get("source") or "").strip():
                f.append(f"SA7 contrast.{side} missing text/source")
        if book.get("cta"):
            f.append("SA7 closing CTA banned")

    # --- question_ladder -----------------------------------------------------
    questions = arch.get("question_ladder") or []
    if not questions:
        f.append("SA8 question_ladder missing")
    else:
        macro = [q for q in questions if q.get("level") == "macro"]
        if len(macro) != 1:
            f.append("SA8 exactly one macro question required")
        elif not (macro[0].get("open_s", 99) <= 5.0 and dur
                  and macro[0].get("close_s", 0) >= 0.80 * dur):
            f.append("SA8 macro question must open <=5s and close >=80%")
        events = sorted([q["open_s"] for q in questions if _num(q.get("open_s"))]
                        + [q["close_s"] for q in questions if _num(q.get("close_s"))])
        max_gap = max((b - a for a, b in zip(events, events[1:])), default=dur)
        if max_gap > 12.0:
            f.append(f"SA8 question ladder gap {max_gap:.1f}s > 12s")
        # concurrency: <=2 open loops at any event midpoint
        for t in [e + 0.01 for e in events]:
            open_now = sum(1 for q in questions
                           if _num(q.get("open_s")) and _num(q.get("close_s"))
                           and q["open_s"] <= t < q["close_s"])
            if open_now > 2:
                f.append(f"SA8 {open_now} loops open at {t:.1f}s (>2)")
                break
        for q in questions:
            if not str(q.get("answer_summary") or "").strip():
                f.append(f"SA8 question {q.get('id')!r} without answer")

    # --- honesty (overrides all) ---------------------------------------------
    honesty = arch.get("honesty") or {}
    if not honesty:
        f.append("SA9 honesty block missing")
    else:
        if honesty.get("fake_progress"):
            f.append("SA9 fake/endowed progress banned")
        if not str(honesty.get("stranger_promise") or "").strip() \
                or not _num(honesty.get("stranger_payoff_s")):
            f.append("SA9 stranger test: promise without payoff timestamp")
        for claim in honesty.get("claims") or []:
            if not str(claim.get("source") or "").strip() \
                    and not claim.get("illustrative_example"):
                f.append(f"SA9 claim without source/illustrative flag: "
                         f"{str(claim.get('claim'))[:60]!r}")
            if claim.get("display_precision") == "exact" \
                    and claim.get("source_precision") == "range":
                f.append("SA9 exact display of a range source (fake precision)")

    metrics = {}
    if dur and questions:
        events = sorted([q["open_s"] for q in questions if _num(q.get("open_s"))]
                        + [q["close_s"] for q in questions if _num(q.get("close_s"))])
        metrics["question_gap_max_s"] = round(
            max((b - a for a, b in zip(events, events[1:])), default=dur), 2)
        metrics["questions"] = len(questions)
    if dur and _num(mid.get("at_s")):
        metrics["midpoint_frac"] = round(mid["at_s"] / dur, 3)
    return {"passed": not f, "failures": f, "metrics": metrics}


# ---------------------------------------------------------------- fixtures
def _base_sheet() -> dict:
    """Minimal honest sheet that passes; fixtures mutate one technique."""
    return {
        "duration_s": 80.0,
        "script": "follow p1 home. wave p1 returns; room is the sensor.",
        "story_architecture": {
            "promise_clock": {
                "label": "P1 journey", "quantity": "journey progress",
                "unit": "%", "source": "declared journey stages",
                "declared_s": 2.0, "start_s": 0.0, "end_s": 76.0,
                "hud_visible_from_s": 0.0,
                "freeze_spans": [{"start_s": 10.0, "end_s": 13.0,
                                  "explainer_pause": True,
                                  "reason": "receiver explainer"}]},
            "protagonist": {
                "id": "P1", "plant_s": 3.0, "payoff_s": 75.0,
                "appearances_s": [30.0, 60.0],
                "payoff_consequence": "P1 return proves the room sensed it",
                "planted": ["P1"], "paid_off": ["P1"]},
            "hook_frame0": {
                "object": "your body pattern", "place": "inside router signal",
                "contradiction": "body inside signal, no camera",
                "truth_basis": "body disturbance modulates the signal",
                "visible_at_s": 0.0, "contradiction_s": 2.0,
                "partial_answer_s": 10.0, "full_answer_s": 75.0},
            "terms": [{"term": "CSI", "function_shown_s": 11.0,
                       "name_spoken_s": 13.0}],
            "numbers": [{"value": 24, "source": "CMU paper",
                         "anchor": {"object": "ribs", "value": 24,
                                    "ratio_claimed": 1.0}}],
            "midpoint_deficit": {
                "at_s": 40.0, "deficit": "not your router, custom radio",
                "question": "did real Wi-Fi do the same",
                "evidence": "MIT custom radio limits",
                "stakes_before": 1, "stakes_after": 2,
                "resolution_s": 48.0},
            "closing_contrast_bookend": {
                "open_shot_id": "V7-01", "close_shot_id": "V7-22",
                "open_family": "router_signal_room",
                "close_family": "router_signal_room",
                "shot_family": "router_signal_room",
                "delta": "P1 unknown inside router -> P1 returned, room sensor",
                "contrast": {
                    "before": {"text": "custom radio lab only", "source": "MIT"},
                    "after": {"text": "official sensing standard", "source": "IEEE"}},
                "cta": False},
            "question_ladder": [
                {"id": "macro", "level": "macro", "open_s": 3.0,
                 "close_s": 78.0, "answer_summary": "who controls the switch"},
                {"id": "mech", "level": "micro", "open_s": 6.0,
                 "close_s": 14.0, "answer_summary": "CSI"},
                {"id": "home", "level": "micro", "open_s": 16.0,
                 "close_s": 26.0, "answer_summary": "alerts exist"},
                {"id": "mit", "level": "micro", "open_s": 28.0,
                 "close_s": 38.0, "answer_summary": "custom radio"},
                {"id": "cmu", "level": "micro", "open_s": 40.0,
                 "close_s": 48.0, "answer_summary": "same room lab"},
                {"id": "std", "level": "micro", "open_s": 54.0,
                 "close_s": 64.0, "answer_summary": "measurements exchanged"},
                {"id": "uses", "level": "micro", "open_s": 65.0,
                 "close_s": 70.0, "answer_summary": "routines become data"},
                {"id": "payoff", "level": "micro", "open_s": 72.0,
                 "close_s": 78.0, "answer_summary": "room is the sensor"}],
            "honesty": {
                "fake_progress": False,
                "stranger_promise": "your body pattern is in the router signal",
                "stranger_payoff_s": 75.0,
                "claims": [{"claim": "P1 is an illustrative wave label",
                            "illustrative_example": True}]},
        },
    }


def fixture_generic() -> dict:
    return {"duration_s": 80.0, "script": "a generic explainer script."}


def fixture_no_plant_payoff() -> dict:
    s = _base_sheet()
    s["story_architecture"]["protagonist"]["paid_off"] = []
    s["script"] = "follow p1 home. the room is the sensor."
    return s


def fixture_no_clock() -> dict:
    s = _base_sheet()
    del s["story_architecture"]["promise_clock"]
    return s


def fixture_name_first() -> dict:
    s = _base_sheet()
    s["story_architecture"]["terms"] = [
        {"term": "CSI", "function_shown_s": 14.0, "name_spoken_s": 11.0}]
    return s


def fixture_number_no_anchor() -> dict:
    s = _base_sheet()
    s["story_architecture"]["numbers"] = [
        {"value": 1000, "source": "MIT", "anchor": {}}]
    return s
