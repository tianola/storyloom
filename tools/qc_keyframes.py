"""Keyframes phase A measurement: word-lock, still gate, sentence-image.

    python tools/qc_keyframes.py --episode work/canada-ai-cyber-fern \
        --master work/canada-ai-cyber-fern/canada-ai-cyber-fern-en.mp4 \
        [--out qc/keyframes-qc-en.json] [--no-pixels]

Measured on the finished master, warn-first (style.json fern_grade.keyframes):
motion events (10 fps decode, 320x180 grey, 5x5 block average, lag-1 diff
peaks) against the nearest exact word onset; still runs (lag-5 diff) overall
and inside every storyboard shot, undeclared stills over 2 s warned; every
declared word: event audited for ambiguity/missing; every sentence mapped to
the visual events that start inside it; sound cues checked sound-first (a cue
names its beat, its event word and a time that matches that event); counters
checked as count-ups tied to a word. Writes qc/keyframes-qc[-en].json.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from workflow import motion_measure, sentence_image, word_lock  # noqa: E402


def _load(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def beat_offsets(episode, lang="en"):
    """{beat: film-clock start} from the shot table and the word marks.

    A beat starts at its first utterance's first word; a split line's second
    part starts at the split second inside that utterance.
    """
    suffix = "-en" if lang == "en" else ""
    shots = _load(Path(episode) / f"shots{suffix}.json", {}) or {}
    words = _load(Path(episode) / "vo" / f"words{suffix}.json", []) or []
    line_start = {}
    for w in words:
        line_start.setdefault(w["uid"], float(w["start"]))
    offsets = {}
    for uid, record in shots.items():
        split = record.get("split") or []
        if len(split) > 1:
            offsets.setdefault(split[0]["name"], line_start.get(uid, 0.0))
            offsets.setdefault(split[1]["name"],
                               line_start.get(uid, 0.0) + float(split[0].get("seconds") or 0.0))
        else:
            offsets.setdefault(record["name"], line_start.get(uid, 0.0))
    return offsets


def storyboard_shots(board, lengths, offsets):
    """[{beat,index,start,end,view,preset,declared_hold}] on the film clock."""
    from workflow import storyboard as timing
    out = []
    for beat, spec in (board.get("beats") or {}).items():
        seconds = float(lengths.get(beat) or 0)
        if seconds <= 0 or beat not in offsets:
            continue
        plan = timing.shot_starts(spec.get("shots") or [{"view": "wide"}],
                                  seconds, [])
        starts = [float(s["start"]) for s in plan]
        for i, shot in enumerate(plan):
            end = starts[i + 1] if i + 1 < len(starts) else seconds
            out.append({"beat": beat, "index": i + 1,
                        "start": round(offsets[beat] + starts[i], 3),
                        "end": round(offsets[beat] + end, 3),
                        "view": shot.get("view"), "to": shot.get("to"),
                        "preset": shot.get("preset"),
                        "declared_hold": bool(shot.get("hold"))})
    return out


def visual_events(board, words_by_beat, offsets, shots):
    """Film-clock visual events: cuts, transforms, reveals, preset starts."""
    events = []
    for shot in shots:
        kind = "transform" if shot.get("to") else "cut"
        events.append({"time": shot["start"], "end": shot["end"], "kind": kind,
                       "beat": shot["beat"],
                       "name": f"shot {shot['index']} {shot.get('view')}"
                               + (f"->{shot['to']}" if shot.get("to") else "")})
        if shot.get("preset"):
            events.append({"time": shot["start"], "end": shot["end"], "kind": "camera",
                           "beat": shot["beat"],
                           "name": f"preset {shot['preset']}"})
    for event in word_lock.declared_events(board, words_by_beat):
        if event["kind"] == "shot" or event["time"] is None:
            continue
        events.append({"time": round(offsets.get(event["beat"], 0.0) + event["time"], 3),
                       "kind": event["kind"], "beat": event["beat"],
                       "name": event["name"]})
    return sorted(events, key=lambda e: e["time"])


def decode_diffs(master, fps=10):
    """(lag-1 diffs, lag-5 diffs) by the documented method; numpy on the PC."""
    import numpy as np
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(master),
         "-vf", f"fps={fps},scale=320:180", "-f", "rawvideo",
         "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320).astype(np.float32)
    blocks = frames.reshape(len(frames), 36, 5, 64, 5).mean(axis=(2, 4))
    lag1 = np.abs(np.diff(blocks, axis=0)).mean(axis=(1, 2))
    lag5 = np.abs(blocks[5:] - blocks[:-5]).mean(axis=(1, 2))
    return [float(x) for x in lag1], [float(x) for x in lag5]


def sound_first_findings(cues, board, words_by_beat, offsets):
    """A cue decided before the frame: beat + event word + matching time."""
    findings = []
    declared = {(e["beat"], e["kind"]): e
                for e in word_lock.declared_events(board, words_by_beat)}
    for cue in cues or []:
        beat = cue.get("beat")
        at_word = cue.get("at_word")
        if not at_word:
            findings.append(("warn", "sound_cue_not_word_locked", str(beat),
                             "cue names no event word (at_word); sound-first means "
                             "the hit is decided on the word before the frame"))
            continue
        words = words_by_beat.get(beat, [])
        resolved = word_lock.resolve(at_word, words)
        if resolved["missing"] or resolved["ambiguous"]:
            findings.append(("warn", "sound_cue_not_word_locked", str(beat),
                             f"cue word {at_word!r} is "
                             f"{'missing' if resolved['missing'] else 'ambiguous'} in {beat}"))
            continue
        expected = offsets.get(beat, 0.0) + resolved["time"]
        if cue.get("at_seconds") is not None and abs(float(cue["at_seconds"]) - expected) > 0.3:
            findings.append(("warn", "sound_cue_time_drift", str(beat),
                             f"cue at {cue['at_seconds']}s but {at_word} lands at "
                             f"{expected:.2f}s on the film clock"))
    return findings


def counter_findings(board, words_by_beat, style):
    """Count-ups tied to the number's word, 0.5-0.8 s, final value held."""
    lo, hi = ((style.get("fern_grade") or {}).get("keyframes") or {}).get(
        "count_up_seconds", [0.5, 0.8])
    findings = []
    for beat, spec in (board.get("beats") or {}).items():
        counter = spec.get("counter") or {}
        if not counter:
            continue
        if counter.get("curve") != "count_up":
            findings.append(("warn", "counter_not_count_up", beat,
                             "counter curve is not count_up; a number that does not "
                             "count on its word is a label, not an event"))
            continue
        if not word_lock.is_word_anchor(counter.get("start")):
            findings.append(("warn", "counter_not_word_locked", beat,
                             f"count-up start {counter.get('start')!r} is not a word: anchor"))
        duration = float(counter.get("duration") or 0.65)
        if not lo <= duration <= hi:
            findings.append(("warn", "counter_duration", beat,
                             f"count-up runs {duration}s, outside {lo}-{hi}s"))
    return findings


def report(episode, master=None, lang="en", pixels=True):
    episode = Path(episode)
    suffix = "-en" if lang == "en" else ""
    style = _load(ROOT / "workflow" / "style.json", {})
    cfg = ((style.get("fern_grade") or {}).get("keyframes") or {})
    board = _load(episode / f"storyboard{suffix}.json", {"beats": {}})
    lengths = _load(episode / f"shot_lengths{suffix}.json", {})
    words_by_beat = _load(episode / f"word_timing{suffix}.json", {})
    words = _load(episode / "vo" / f"words{suffix}.json", []) or []
    lines = [l.strip() for l in
             (episode / f"script/narration{suffix}.md").read_text(encoding="utf-8").splitlines()
             if l.strip()]
    offsets = beat_offsets(episode, lang)
    shots = storyboard_shots(board, lengths, offsets)
    events = visual_events(board, words_by_beat, offsets, shots)

    findings = []
    declared = word_lock.declared_events(board, words_by_beat)
    for event in declared:
        where = f"{event['beat']} {event['kind']} {event['name']}"
        if event["missing"]:
            findings.append(("warn", "word_lock_missing", where,
                             f"{event['spec']!r} does not occur in {event['beat']}"))
        elif event["ambiguous"]:
            findings.append(("warn", "word_lock_ambiguous", where,
                             f"{event['spec']!r} occurs {event['occurrences']}x in "
                             f"{event['beat']}; write #n or @uNNN"))

    sentences = sentence_image.sentences_from_lines(lines, words)
    mapped = sentence_image.map_sentences(sentences, events)
    findings += sentence_image.findings(mapped)

    cues = (_load(episode / f"script/sound-cues{suffix}.json", {}) or {}).get("cues", [])
    findings += sound_first_findings(cues, board, words_by_beat, offsets)
    findings += counter_findings(board, words_by_beat, style)

    out = {"episode": episode.name, "lang": lang,
           "declared_word_events": declared,
           "declared_summary": {
               "events": len(declared),
               "ambiguous": sum(1 for e in declared if e["ambiguous"]),
               "missing": sum(1 for e in declared if e["missing"])},
           "sentence_image": {**sentence_image.summary(mapped),
                              "uncovered": [{"uid": s["uid"], "index": s["index"],
                                             "start": s["start"], "text": s["text"]}
                                            for s in mapped if not s["events"]]},
           "shots": {"count": len(shots),
                     "transforms": sum(1 for s in shots if s.get("to")),
                     "preset_shots": sum(1 for s in shots if s.get("preset"))},
           "findings": [{"severity": s, "code": c, "subject": sub, "message": m}
                        for s, c, sub, m in findings]}

    if pixels and master and Path(master).exists():
        lag1, lag5 = decode_diffs(master)
        motion = motion_measure.motion_events(
            lag1, threshold=float(cfg.get("motion_event_min_diff", 2.0)),
            refractory_s=float(cfg.get("motion_event_refractory_s", 0.3)))
        stats = word_lock.distance_stats(
            [t for t, _ in motion], [w["start"] for w in words],
            within=float(cfg.get("word_lock_within_seconds", 0.3)))
        out["word_lock_measured"] = {
            "method": "10fps decode, 320x180 grey, 5x5 block average to 64x36, "
                      "lag-1 frame-diff local peaks over threshold, 0.3s refractory; "
                      "distance to nearest exact word onset",
            "motion_events": len(motion), **stats,
            "median_ms_target": cfg.get("word_lock_median_ms_target"),
            "within_share_target": cfg.get("word_lock_within_share_target"),
            "caveat": "at ~165wpm a word onset falls every ~0.36s, so within-0.3s "
                      "alone is weak evidence; the median and the declared-event "
                      "audit are the discriminating numbers"}
        if stats["median_ms"] is not None and \
                stats["median_ms"] > float(cfg.get("word_lock_median_ms_warn", 160)):
            out["findings"].append({
                "severity": "warn", "code": "word_lock_distance", "subject": "master",
                "message": f"median motion-event-to-word distance {stats['median_ms']}ms "
                           f"over the warn line {cfg.get('word_lock_median_ms_warn')}ms "
                           f"(target {cfg.get('word_lock_median_ms_target')}ms)"})
        if stats["within_share"] is not None and \
                stats["within_share"] < float(cfg.get("word_lock_within_share_warn", 0.8)):
            out["findings"].append({
                "severity": "warn", "code": "word_lock_distance", "subject": "master",
                "message": f"only {stats['within_share']:.0%} of motion events within "
                           f"{cfg.get('word_lock_within_seconds', 0.3)}s of a word onset"})
        still_cfg = {"threshold": float(cfg.get("still_max_diff", 0.5)),
                     "lag": int(cfg.get("still_lag_samples", 5))}
        out["still"] = motion_measure.still_summary(lag5, **still_cfg)
        per_shot = motion_measure.per_shot_still(
            lag5, shots, max_still_s=float(cfg.get("still_max_undeclared_s", 2.0)),
            **still_cfg)
        out["still"]["per_shot_warn"] = [
            {k: s[k] for k in ("beat", "index", "start", "end", "still_share",
                               "max_still_s")}
            for s in per_shot if s["warn"]]
        for s in per_shot:
            if s["warn"]:
                out["findings"].append({
                    "severity": "warn", "code": "still_undeclared",
                    "subject": f"{s['beat']} shot {s['index']}",
                    "message": f"undeclared still of {s['max_still_s']}s inside the shot "
                               f"({s['start']:.1f}-{s['end']:.1f}s); declare a hold with "
                               "a reason or give the picture an event"})
    out["errors"] = sum(1 for f in out["findings"] if f["severity"] == "error")
    out["warnings"] = sum(1 for f in out["findings"] if f["severity"] == "warn")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--episode", required=True)
    ap.add_argument("--master")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--out")
    ap.add_argument("--no-pixels", action="store_true")
    args = ap.parse_args(argv)
    episode = Path(args.episode)
    suffix = "-en" if args.lang == "en" else ""
    master = args.master or str(episode / f"{episode.name}{suffix}.mp4")
    rep = report(episode, master, args.lang, pixels=not args.no_pixels)
    out = Path(args.out) if args.out else episode / "qc" / f"keyframes-qc{suffix}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in
                      ("declared_summary", "sentence_image", "shots",
                       "word_lock_measured", "still", "errors", "warnings")
                      if k in rep}, indent=2, ensure_ascii=False))
    for f in rep["findings"]:
        print(f"[{f['severity']}] {f['code']} {f['subject']}: {f['message']}")
    print(f"wrote {out}")
    return 1 if rep["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
