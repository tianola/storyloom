"""Storyloom v7 story loops: dopamine-loop structure as a hard gate.

Synthesis of the two Kallaway reels (Comprehension Maxxing +
Dopamine Addiction Loop) with the peer-reviewed corrections found in
the v7 research (research/kallaway-dopamine.md,
research/similar-techniques.md):

- Stakes (rootable viewer + something at risk + urgency/consequence)
  and a specific, predictable Big Question inside the first 7 s.
- Head fakes are honest contrast only: prediction / delivered /
  planted clue are all declared before render, the clue lands at
  least 5 s before the reveal, and no false statement is ever used
  as setup (cause / scale / lesson head fakes, never invented facts).
- Re-hook <= 2 s after every loop closure; at most 2 loops open at
  once (1 master + 1 local); a small closure every 10-20 s; the
  master loop closes in the last 20 % and the ending is closed
  (a thought/action question may remain, never an unpaid fact).
- Hawk Eye: broad context complete by 15 % of duration, first narrow
  proof by 40 %; setup is 1-2 lines, not a lecture.
- Comprehension budget (Mayer signaling/coherence + Sweller load):
  <= 3 new technical terms, each defined <= 3 s after first mention;
  mean sentence <= 14 words, none > 22; <= 1 new named concept per
  beat; <= 3 simultaneous salient elements per shot; exactly one
  cue target per shot; zero extraneous moving elements.
- Open-loop discipline is justified by Loewenstein's information gap
  + Ovsiankina resumption, NOT by the debunked Zeigarnik memory
  claim (2025 meta-analysis ratio 0.99). Loops are therefore few,
  named, and always paid inside the same video.

The input is a declarative beat sheet (dict, JSON-serialisable) so
shorts and long-form share one validator.  Every threshold below is
a production gate from the research, not a claimed law of nature;
failures are returned as named strings, never warnings.
"""
from __future__ import annotations

# --- thresholds (research/kallaway-dopamine.md sections 2.5/3.4/6,
# --- research/similar-techniques.md sections 1/2/4/5/8/9/10) -------
STAKES_DEADLINE_S = 7.0
BIG_QUESTION_DEADLINE_S = 7.0
HOOK_MAX_WORDS = 9                # first sentence, contradiction/stakes
HOOK_MAX_NEW_TERMS = 1            # manageable curiosity gap (Loewenstein)
MAX_CONCURRENT_LOOPS = 2          # 1 master + 1 local
LOCAL_LOOP_MAX_OPEN_S = 20.0
CLOSURE_CADENCE_MAX_S = 20.0      # small closure / partial answer
MASTER_CLOSE_MIN_FRAC = 0.80      # master closes in last 20 %
HEAD_FAKE_CLUE_MIN_LEAD_S = 5.0
REHOOK_MAX_GAP_S = 2.0
BROAD_CONTEXT_MAX_FRAC = 0.15     # Hawk Eye setup 1-2 lines
FIRST_NARROW_MAX_FRAC = 0.40
MAX_NEW_TERMS = 3
TERM_DEFINE_MAX_LAG_S = 3.0
MEAN_SENTENCE_MAX_WORDS = 14
MAX_SENTENCE_WORDS = 22
MAX_SALIENT_PER_SHOT = 3
MAX_STATIC_SHOT_S = 6.0           # no shot without new information
REENGAGEMENTS_MIN = 2             # scaled MrBeast re-engagement points
PROMISE_PAYOFF_REQUIRED = 1.0     # 100 % of hook promises paid, sourced

_FORBIDDEN_CLAIMS = (
    "dopamine", "scientifically impossible", "addictive",
    "you won't believe", "you wont believe",
)


def _sentences(script: str) -> list[list[str]]:
    out, cur = [], []
    for tok in script.replace("\n", " ").split():
        cur.append(tok)
        if tok.endswith((".", "?", "!")):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def validate_beat_sheet(sheet: dict) -> dict:
    """Validate a v7 beat sheet. Returns {passed, failures, metrics}.

    Required sheet shape (all times seconds from first frame):
      duration_s, script,
      stakes: {viewer, risk, urgency, at_s},
      big_question: {text, at_s, predictable: bool},
      loops: [{id, kind: master|local, question, open_s, close_s,
               payoff_sentence}],
      head_fakes: [{id, kind: cause|scale|lesson, prediction,
                    delivered, clue, clue_s, reveal_s,
                    false_statement_setup: bool}],
      rehooks: [{at_s, question}],          # one per closure
      hawk: {broad_context_end_s, first_narrow_proof_s},
      terms: [{term, first_mention_s, defined_s}],
      beats: [{id, start_s, end_s, new_concepts: [...],
               closes: str, opens: str}],
      shots: [{id, start_s, end_s, cue_target, salient: [...],
               extraneous_moving: int}],
      promises: [{claim, paid_s, source}],
      ending: {master_answered: bool, final_is_thought_question: bool,
               outro_s: float},
    """
    f: list[str] = []
    dur = float(sheet.get("duration_s") or 0)
    if dur <= 0:
        return {"passed": False, "failures": ["L0 duration_s missing"],
                "metrics": {}}
    script = sheet.get("script") or ""
    sentences = _sentences(script)
    words = script.split()

    # --- stakes + big question (Reel 2 steps 1-2) -------------------
    st = sheet.get("stakes") or {}
    for key in ("viewer", "risk", "urgency"):
        if not str(st.get(key) or "").strip():
            f.append(f"L1 stakes missing {key} (need 3/3)")
    if float(st.get("at_s", 999)) > STAKES_DEADLINE_S:
        f.append(f"L1 stakes at {st.get('at_s')}s > {STAKES_DEADLINE_S}s")
    bq = sheet.get("big_question") or {}
    if not str(bq.get("text") or "").strip():
        f.append("L2 big question missing")
    if float(bq.get("at_s", 999)) > BIG_QUESTION_DEADLINE_S:
        f.append(f"L2 big question at {bq.get('at_s')}s > "
                 f"{BIG_QUESTION_DEADLINE_S}s")
    if not bq.get("predictable"):
        f.append("L2 big question not predictable (viewer cannot "
                 "state a guess; vague teaser)")

    # --- hook sentence (contradiction/stakes first, manageable gap) -
    if sentences and len(sentences[0]) > HOOK_MAX_WORDS + 3:
        f.append(f"L2 hook sentence {len(sentences[0])} words, "
                 f"must land contradiction/stakes immediately")
    low = script.lower()
    for bad in _FORBIDDEN_CLAIMS:
        if bad in low:
            f.append(f"L9 forbidden claim language in script: {bad!r}")

    # --- loops: concurrency, cadence, closure discipline ------------
    loops = sheet.get("loops") or []
    masters = [l for l in loops if l.get("kind") == "master"]
    if len(masters) != 1:
        f.append(f"L3 master loops {len(masters)} != 1")
    for l in loops:
        if l.get("close_s") is None or not str(
                l.get("payoff_sentence") or "").strip():
            f.append(f"L3 loop {l.get('id')} has no payoff in-video")
        elif float(l["close_s"]) <= float(l["open_s"]):
            f.append(f"L3 loop {l.get('id')} closes before it opens")
        elif l.get("kind") == "local" and (
                float(l["close_s"]) - float(l["open_s"])
                > LOCAL_LOOP_MAX_OPEN_S):
            f.append(f"L3 local loop {l.get('id')} open "
                     f"{float(l['close_s']) - float(l['open_s']):.1f}s "
                     f"> {LOCAL_LOOP_MAX_OPEN_S}s")
    events = []
    for l in loops:
        events.append((float(l["open_s"]), +1, l.get("id")))
        if l.get("close_s") is not None:
            events.append((float(l["close_s"]), -1, l.get("id")))
    open_now = peak_open = 0
    for _t, delta, _id in sorted(events, key=lambda e: (e[0], e[1])):
        open_now += delta
        peak_open = max(peak_open, open_now)
    if peak_open > MAX_CONCURRENT_LOOPS:
        f.append(f"L3 {peak_open} loops open at once "
                 f"> {MAX_CONCURRENT_LOOPS} (comprehension overload)")
    if masters and masters[0].get("close_s") is not None:
        frac = float(masters[0]["close_s"]) / dur
        if frac < MASTER_CLOSE_MIN_FRAC:
            f.append(f"L3 master loop closes at {frac:.0%} of duration, "
                     f"must be in last {1 - MASTER_CLOSE_MIN_FRAC:.0%}")
    closures = sorted(float(l["close_s"]) for l in loops
                      if l.get("close_s") is not None)
    marks = [0.0] + closures + [dur]
    for a, b in zip(marks, marks[1:]):
        if b - a > CLOSURE_CADENCE_MAX_S and a > 0:
            f.append(f"L4 no small closure for {b - a:.1f}s "
                     f"({a:.1f}-{b:.1f}s) > {CLOSURE_CADENCE_MAX_S}s")

    # --- head fakes: honest contrast only ---------------------------
    for h in sheet.get("head_fakes") or []:
        for key in ("prediction", "delivered", "clue"):
            if not str(h.get(key) or "").strip():
                f.append(f"L5 head fake {h.get('id')} missing {key}")
        if h.get("kind") not in ("cause", "scale", "lesson"):
            f.append(f"L5 head fake {h.get('id')} kind "
                     f"{h.get('kind')!r} not cause/scale/lesson")
        if h.get("false_statement_setup"):
            f.append(f"L5 head fake {h.get('id')} uses a false "
                     f"statement as setup (lying, not contrast)")
        lead = float(h.get("reveal_s", 0)) - float(h.get("clue_s", 0))
        if lead < HEAD_FAKE_CLUE_MIN_LEAD_S:
            f.append(f"L5 head fake {h.get('id')} clue lead "
                     f"{lead:.1f}s < {HEAD_FAKE_CLUE_MIN_LEAD_S}s")

    # --- re-hooks: no dead air after a resolution -------------------
    rehooks = sorted(float(r["at_s"]) for r in sheet.get("rehooks") or [])
    if len(rehooks) < REENGAGEMENTS_MIN:
        f.append(f"L6 re-engagements {len(rehooks)} < "
                 f"{REENGAGEMENTS_MIN} (scaled re-hook schedule)")
    for c in closures[:-1]:  # final closure may end on thought question
        nxt = [r for r in rehooks if r >= c - 0.01]
        if not nxt or nxt[0] - c > REHOOK_MAX_GAP_S:
            f.append(f"L6 no re-hook within {REHOOK_MAX_GAP_S}s "
                     f"after closure at {c:.1f}s")

    # --- Hawk Eye broad -> narrow -----------------------------------
    hawk = sheet.get("hawk") or {}
    broad = float(hawk.get("broad_context_end_s", 999)) / dur
    if broad > BROAD_CONTEXT_MAX_FRAC:
        f.append(f"H1 broad context ends at {broad:.0%} "
                 f"> {BROAD_CONTEXT_MAX_FRAC:.0%} (lecture, not setup)")
    narrow = float(hawk.get("first_narrow_proof_s", 999)) / dur
    if narrow > FIRST_NARROW_MAX_FRAC:
        f.append(f"H1 first narrow proof at {narrow:.0%} "
                 f"> {FIRST_NARROW_MAX_FRAC:.0%}")

    # --- comprehension budget ---------------------------------------
    terms = sheet.get("terms") or []
    if len(terms) > MAX_NEW_TERMS:
        f.append(f"C1 {len(terms)} new terms > {MAX_NEW_TERMS}")
    for t in terms:
        lag = float(t.get("defined_s", 999)) - float(
            t.get("first_mention_s", 0))
        if lag > TERM_DEFINE_MAX_LAG_S or lag < 0:
            f.append(f"C1 term {t.get('term')!r} defined {lag:.1f}s "
                     f"after mention > {TERM_DEFINE_MAX_LAG_S}s")
    if sentences:
        lens = [len(s) for s in sentences]
        mean_len = sum(lens) / len(lens)
        if mean_len > MEAN_SENTENCE_MAX_WORDS:
            f.append(f"C2 mean sentence {mean_len:.1f} words "
                     f"> {MEAN_SENTENCE_MAX_WORDS}")
        if max(lens) > MAX_SENTENCE_WORDS:
            f.append(f"C2 sentence of {max(lens)} words "
                     f"> {MAX_SENTENCE_WORDS}")
    else:
        mean_len = 0.0
        f.append("C2 script empty")
    for b in sheet.get("beats") or []:
        if len(b.get("new_concepts") or []) > 1:
            f.append(f"C3 beat {b.get('id')} introduces "
                     f"{len(b['new_concepts'])} concepts > 1")
        if not str(b.get("closes") or "").strip():
            f.append(f"C3 beat {b.get('id')} closes no question")
        if not str(b.get("opens") or "").strip():
            f.append(f"C3 beat {b.get('id')} opens no next question")
    for s in sheet.get("shots") or []:
        if len(s.get("salient") or []) > MAX_SALIENT_PER_SHOT:
            f.append(f"C4 shot {s.get('id')} "
                     f"{len(s['salient'])} salient elements "
                     f"> {MAX_SALIENT_PER_SHOT} (extraneous load)")
        if not str(s.get("cue_target") or "").strip():
            f.append(f"C4 shot {s.get('id')} has no single cue target "
                     f"(Mayer signaling)")
        if int(s.get("extraneous_moving") or 0) > 0:
            f.append(f"C4 shot {s.get('id')} has extraneous moving "
                     f"elements (coherence violation)")
        span = float(s.get("end_s", 0)) - float(s.get("start_s", 0))
        if span > MAX_STATIC_SHOT_S and not s.get("internal_events"):
            f.append(f"C4 shot {s.get('id')} {span:.1f}s without "
                     f"declared internal information events")

    # --- promise/payoff + ending ------------------------------------
    promises = sheet.get("promises") or []
    if not promises:
        f.append("L7 no hook promises declared")
    for p in promises:
        if p.get("paid_s") is None or not str(
                p.get("source") or "").strip():
            f.append(f"L7 promise {p.get('claim')!r} unpaid or "
                     f"unsourced (bait-and-switch)")
    ending = sheet.get("ending") or {}
    if not ending.get("master_answered"):
        f.append("L8 master question not answered before the end")
    if float(ending.get("outro_s") or 0) > 0:
        f.append("L8 outro after payoff (never signal the end; "
                 "payoff is the last sentence)")

    metrics = {
        "duration_s": dur,
        "words": len(words),
        "sentences": len(sentences),
        "mean_sentence_words": round(mean_len, 2),
        "peak_open_loops": peak_open,
        "loops": len(loops),
        "head_fakes": len(sheet.get("head_fakes") or []),
        "rehooks": len(rehooks),
        "broad_context_frac": round(broad, 3),
        "first_narrow_frac": round(narrow, 3),
    }
    return {"passed": not f, "failures": f, "metrics": metrics}


def fixture_generic() -> dict:
    """A generic explainer with no loop discipline: must FAIL.

    This is the pre-v7 pattern (topic intro, mechanism dump, summary,
    outro) that the gate exists to reject.
    """
    return {
        "duration_s": 75.0,
        "script": ("Wi-Fi sensing is an interesting technology that "
                   "uses radio waves in order to detect movement "
                   "inside buildings and other enclosed spaces. "
                   "It works through channel state information. "
                   "Thanks for watching, subscribe for more."),
        "stakes": {"viewer": "", "risk": "", "urgency": "",
                   "at_s": 30.0},
        "big_question": {"text": "You won't believe this",
                         "at_s": 20.0, "predictable": False},
        "loops": [{"id": "only", "kind": "master",
                   "question": "what is wifi sensing",
                   "open_s": 20.0, "close_s": 40.0,
                   "payoff_sentence": "it detects movement"}],
        "head_fakes": [{"id": "hf", "kind": "surprise",
                        "prediction": "", "delivered": "twist",
                        "clue": "", "clue_s": 39.0, "reveal_s": 40.0,
                        "false_statement_setup": True}],
        "rehooks": [],
        "hawk": {"broad_context_end_s": 40.0,
                 "first_narrow_proof_s": 60.0},
        "terms": [{"term": "CSI", "first_mention_s": 10.0,
                   "defined_s": 30.0}],
        "beats": [{"id": "b1", "start_s": 0, "end_s": 75,
                   "new_concepts": ["csi", "pose", "standard"],
                   "closes": "", "opens": ""}],
        "shots": [{"id": "s1", "start_s": 0, "end_s": 30,
                   "cue_target": "",
                   "salient": ["a", "b", "c", "d", "e"],
                   "extraneous_moving": 3}],
        "promises": [{"claim": "router sees you", "paid_s": None,
                      "source": ""}],
        "ending": {"master_answered": False, "outro_s": 5.0,
                   "final_is_thought_question": False},
    }
