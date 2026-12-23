"""CLI: python -m storyloom.cli {modes,plan,qc,smoke,narration-gate,asr-gate,3d-gate} ..."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import config as config_mod
from .plan import plan_from_words
from .qc import analyze, gate
from .sound import cue_sheet
from .voice import load_words, wpm


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="storyloom")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("modes")
    p_ep = sub.add_parser("episode")
    p_ep.add_argument("--mode", choices=["short", "long"], required=True)
    p_ep.add_argument("--episode-dir", required=True)
    p_ep.add_argument("--out", required=True)
    p_ep.add_argument("--canvas", help="override canvas WxH, e.g. 720x1280 for a draft")
    p_plan = sub.add_parser("plan")
    p_plan.add_argument("--mode", choices=["short", "long"], required=True)
    p_plan.add_argument("--word-timing", required=True)
    p_plan.add_argument("--beat")
    p_qc = sub.add_parser("qc")
    p_qc.add_argument("--mode", choices=["short", "long"], required=True)
    p_qc.add_argument("--video", required=True)
    p_qc.add_argument("--word-timing")
    p_qc.add_argument("--beat")
    p_smoke = sub.add_parser("smoke")
    p_smoke.add_argument("--mode", choices=["short", "long"], required=True)
    p_smoke.add_argument("--word-timing", required=True)
    p_smoke.add_argument("--beat", required=True)
    p_smoke.add_argument("--voice-wav")
    p_smoke.add_argument("--voice-offset", type=float, default=0.0)
    p_smoke.add_argument("--duration", type=float)
    p_smoke.add_argument("--label", default="")
    p_smoke.add_argument("--count-target", type=int)
    p_smoke.add_argument("--count-word", help="word the count-up locks to, e.g. thousand")
    p_smoke.add_argument("--count-noun", default="", help="what is counted, e.g. documents")
    p_smoke.add_argument("--out", required=True)
    p_ng = sub.add_parser("narration-gate")
    p_ng.add_argument("path", help="timing.json / transcript.json / episode dir")
    p_ng.add_argument("--duration", type=float)
    p_ng.add_argument("--profile", choices=["draft", "final"], default="final")
    p_ag = sub.add_parser("asr-gate")
    p_ag.add_argument("media")
    p_ag.add_argument("--script", required=True)
    p_ag.add_argument("--srt")
    p_ag.add_argument("--model", default="base.en")
    p_ag.add_argument("--profile", choices=["draft", "final"], default="final")
    p_ag.add_argument("--out")
    p_3d = sub.add_parser("3d-gate")
    p_3d.add_argument("manifest")
    p_3d.add_argument("still")
    p_3d.add_argument("--profile", choices=["draft", "final"], default="final")
    args = ap.parse_args(argv)

    problems = config_mod.validate_config()
    if problems:
        print(json.dumps({"config_problems": problems}, ensure_ascii=False, indent=2))
        return 2
    if args.cmd == "modes":
        cfg = config_mod.load_config()
        print(json.dumps({k: {"label": v["label"], "canvas": v["canvas"], "wpm": v["wpm"],
                              "rhythm": v["rhythm"], "hook": v["hook"]}
                          for k, v in cfg["modes"].items()}, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "narration-gate":
        from .narration_speed import check, load_timing, thresholds_from_config
        words, dur = load_timing(args.path, args.duration)
        result = check(words, dur, thresholds_from_config(
            config_mod.load_config()))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result["verdict"] == "FAIL":
            return 1
        return 1 if (args.profile == "final"
                     and result["verdict"] == "WARN") else 0
    if args.cmd == "asr-gate":
        from pathlib import Path as _P
        from . import asr_gate
        cues = asr_gate.parse_srt(_P(args.srt)) if args.srt else None
        report = asr_gate.run_gate(_P(args.media),
                                   _P(args.script).read_text(encoding="utf-8"),
                                   cues=cues, model=args.model)
        if args.out:
            _P(args.out).write_text(json.dumps(report, ensure_ascii=False,
                                               indent=2) + "\n",
                                    encoding="utf-8")
        print(json.dumps({k: report[k] for k in
                          ("verdict", "wer_pct", "substitutions", "deletions",
                           "insertions", "ref_tokens", "method", "model")},
                         ensure_ascii=False, indent=2))
        if report["verdict"] == "FAIL":
            return 1
        return 1 if (args.profile == "final"
                     and report["verdict"] == "WARN") else 0
    if args.cmd == "3d-gate":
        import json as _json
        from pathlib import Path as _P
        from .three_d_gate import verdict
        manifest = _json.loads(_P(args.manifest).read_text(encoding="utf-8"))
        result = verdict(manifest, args.still, args.profile)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["verdict"] == "PASS" else 1
    mode = config_mod.mode(args.mode)
    if args.cmd == "episode":
        from .wifi import render_episode
        canvas = None
        if args.canvas:
            w, h = args.canvas.lower().split("x")
            canvas = (int(w), int(h))
        print(json.dumps(render_episode(args.episode_dir, args.out, mode, canvas=canvas),
                         ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "plan":
        words = load_words(args.word_timing, beat=args.beat)
        plan = plan_from_words(words, mode)
        print(json.dumps({**plan.as_dict(), "wpm": wpm(words),
                          "cue_sheet": cue_sheet(plan, mode)}, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "qc":
        words = load_words(args.word_timing, beat=args.beat) if args.word_timing else None
        result = gate(analyze(args.video, words=words, sample_fps=mode.qc["sample_fps"]), mode)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["verdict"] != "FAIL" else 1
    if args.cmd == "smoke":
        from .render import contact_sheet, render_smoke

        words = load_words(args.word_timing, beat=args.beat)
        if args.duration:
            words = [w for w in words if w.start < args.duration]
        plan = plan_from_words(words, mode)
        count_at = next((w.start for w in words
                         if args.count_word and w.clean == args.count_word.lower()), None)
        out = render_smoke(args.out, words, plan, mode, duration=args.duration,
                           voice_wav=args.voice_wav, voice_offset=args.voice_offset,
                           label=args.label, count_target=args.count_target, count_at=count_at,
                           count_noun=args.count_noun)
        sheet = contact_sheet(out, str(Path(out).with_suffix(".contact.jpg")))
        result = gate(analyze(out, words=words, sample_fps=mode.qc["sample_fps"]), mode)
        print(json.dumps({"out": str(out), "contact_sheet": sheet, "plan": plan.as_dict(),
                          "qc": result}, ensure_ascii=False, indent=2))
        return 0 if result["verdict"] != "FAIL" else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
