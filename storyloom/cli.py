"""CLI: python -m storyloom.cli {modes,plan,qc,smoke} ..."""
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
    p_smoke.add_argument("--out", required=True)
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
                           label=args.label, count_target=args.count_target, count_at=count_at)
        sheet = contact_sheet(out, str(Path(out).with_suffix(".contact.jpg")))
        result = gate(analyze(out, words=words, sample_fps=mode.qc["sample_fps"]), mode)
        print(json.dumps({"out": str(out), "contact_sheet": sheet, "plan": plan.as_dict(),
                          "qc": result}, ensure_ascii=False, indent=2))
        return 0 if result["verdict"] != "FAIL" else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
