"""Storyloom v10 full voice: synth / assemble / evaluate.

Candidates after the A/B (same 7 script lines, same direction):
  kokoro_directed  exact duration-tensor word marks, WER 3.2% on A/B
  chatterbox       original, exaggeration/cfg per emotion; A/B WER
                   6.3% and fast articulation, so full take uses
                   exaggeration reduced by 0.12 (calibration, not a
                   script change) and per-line retakes if ASR fails
  chatterbox_turbo REJECTED: spoke the [breath] tag as a word,
                   139 wpm on the A/B, slowest generation
Orpheus: pip stack is vLLM+CUDA (RX 580 has no CUDA) - not
installable usefully on this PC.  Zonos: official Linux+NVIDIA,
speaker-reference based; see report.

synth runs under the engine's venv and saves raw line wavs;
assemble/evaluate run under the repo .venv.  Final outputs:
work/wifi-sensing-v10/voice-en.wav + word_marks-en.json with the
same schema make_v9 consumed, plus voice-report.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import voice_direction as vd
import voice_gates as vg
import voice_synth as vs

OUT = vs.REPO / "work/wifi-sensing-v10"
EXAGGERATION_CALIBRATION = -0.12   # A/B: rush + mumbled 'wall'
# Full-take span rates: fear/question lines still rushed inside the
# phrase (L25 261, L13 229, L2 228 token-wpm) against their directed
# emotion.  Pitch-preserving rubberband tempo, documented, small.
TEMPO_CALIBRATION = {2: 0.94, 13: 0.90, 22: 1.12, 25: 0.85}  # L22: respelled name at 77 token-wpm froze the explainer shot (REA still 2.0s); spoken articulation 141->158


def synth(engine: str, outdir: Path, only_lines=None, seed_offset=0):
    lines_all = vs.script_lines()
    rows = vd.DIRECTION
    lines = lines_all
    if only_lines:
        rows = [vd.BY_LINE[n] for n in only_lines]
        lines = [lines_all[n - 1] for n in only_lines]
    outdir.mkdir(parents=True, exist_ok=True)
    if engine == "kokoro_directed":
        pcms, marks_rel, params = vs.kokoro_lines(
            lines, rows, directed=True, tmp=outdir / "tmp")
        for row, pcm, lm in zip(rows, pcms, marks_rel):
            vs.write_wav(outdir / f"line_{row['line']:02d}.wav",
                         np.clip(pcm, -32767, 32767).astype(np.int16))
            (outdir / f"line_{row['line']:02d}.marks.json").write_text(
                json.dumps(lm), encoding="utf-8")
    elif engine == "chatterbox":
        rows2 = [dict(r, exaggeration=round(
            max(0.32, r["exaggeration"] + EXAGGERATION_CALIBRATION), 2))
            for r in rows]
        # seed offset for retakes: shift line seed via row copy hack
        import torch  # noqa: F401  (presence check under TTS venv)
        orig = vs.chatterbox_lines
        pcms, params = _chatterbox_seeded(lines, rows2, seed_offset)
        for row, pcm in zip(rows, pcms):
            vs.write_wav(outdir / f"line_{row['line']:02d}.wav",
                         np.clip(pcm, -32767, 32767).astype(np.int16))
    else:
        raise SystemExit(f"unknown engine {engine}")
    meta_path = outdir / "synth-meta.json"
    meta = json.loads(meta_path.read_text("utf-8")) \
        if meta_path.exists() and only_lines else {"engine": engine,
                                                   "params": {}}
    for p in params:
        meta["params"][str(p["line"])] = {**p, "seed_offset": seed_offset}
    meta_path.write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"SYNTH_OK {engine} lines={[r['line'] for r in rows]}")


def _chatterbox_seeded(lines, rows, seed_offset):
    """chatterbox_lines with a retake seed offset."""
    import time
    import torch
    from chatterbox.tts import ChatterboxTTS
    model = ChatterboxTTS.from_pretrained(device="cpu")
    print(f"chatterbox loaded sr={model.sr}", flush=True)
    pcms, params = [], []
    for line, row in zip(lines, rows):
        torch.manual_seed(1000 + row["line"] + seed_offset)
        tts, _ = vs.tts_line(line)
        t0 = time.time()
        wav = model.generate(tts, exaggeration=row["exaggeration"],
                             cfg_weight=row["cfg_weight"],
                             temperature=0.8)
        x = wav.squeeze().detach().cpu().numpy().astype(np.float64)
        pcms.append(x * 32767)
        params.append({"line": row["line"],
                       "exaggeration": row["exaggeration"],
                       "cfg_weight": row["cfg_weight"],
                       "gen_s": round(time.time() - t0, 1),
                       "dur_s": round(len(x) / vs.SR, 2)})
        print(f"chatterbox L{row['line']:02d} {row['emotion']} "
              f"dur={len(x)/vs.SR:.2f}s gen={time.time()-t0:.1f}s",
              flush=True)
    return pcms, params


def assemble(engine: str, outdir: Path, dest: Path):
    rows = vd.DIRECTION
    pcms = []
    for row in rows:
        src = outdir / f"line_{row['line']:02d}.wav"
        if engine == "chatterbox" and row["line"] in TEMPO_CALIBRATION:
            import subprocess
            dst = outdir / f"line_{row['line']:02d}_tempo.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
                 f"rubberband=tempo={TEMPO_CALIBRATION[row['line']]}",
                 str(dst)], check=True)
            src = dst
        x, sr = vs.read_wav(src)
        assert sr == vs.SR, sr
        pcms.append(x)
    gains = [r["gain_db"] for r in rows] \
        if engine == "kokoro_directed" else None
    pcm, spans = vs.assemble(pcms, rows, breath=True, gains_db=gains)
    dest.mkdir(parents=True, exist_ok=True)
    vs.write_wav(dest / "voice-en.wav", pcm)
    meta = {"candidate": engine, "lines": [r["line"] for r in rows],
            "script": vs.script_lines(), "spans": spans,
            "duration_s": round(len(pcm) / vs.SR, 3)}
    if engine == "kokoro_directed":
        marks = []
        for span in spans:
            lm = json.loads((outdir /
                             f"line_{span['line']:02d}.marks.json")
                            .read_text("utf-8"))
            for m in lm:
                marks.append({**m, "start_s": round(
                    span["start_s"] + m["start_s"], 3),
                    "end_s": round(span["start_s"] + m["end_s"], 3)})
        meta["exact_marks"] = marks
    (dest / "voice-meta.json").write_text(json.dumps(meta, indent=1),
                                          encoding="utf-8")
    print(f"ASSEMBLE_OK {engine} dur={meta['duration_s']}s -> {dest}")
    return meta


def evaluate(dest: Path) -> dict:
    meta = json.loads((dest / "voice-meta.json").read_text("utf-8"))
    align = json.loads((dest / "voice.align.json").read_text("utf-8")) \
        if (dest / "voice.align.json").exists() else None
    marks = meta.get("exact_marks") or (align or {}).get("marks")
    if not marks:
        raise SystemExit("no marks: run align_marks.py first")
    pcm_f, sr = vs.read_wav(dest / "voice-en.wav")
    result = vg.validate(pcm_f.astype(np.int16), sr, marks,
                         meta["script"], spans=meta["spans"])
    # production WER from the same asr_gate the QC uses (proper
    # number/hyphen normalisation), per-utterance cues from spans
    sys.path.insert(0, str(vs.REPO))
    from storyloom.asr_gate import run_gate
    cues = [(s["start_s"], s["end_s"], meta["script"][s["line"] - 1])
            for s in meta["spans"]]
    asr = run_gate(dest / "voice-en.wav",
                   "\n".join(meta["script"]), cues=cues)
    asr_d = asr if isinstance(asr, dict) else asr.__dict__
    report = {"engine": meta["candidate"], "duration_s": meta["duration_s"],
              "wer": float(asr_d.get("wer", 1)),
              "wer_detail": {k: str(v)[:500] for k, v in asr_d.items()},
              "align_wer_raw": (align or {}).get("wer"),
              "interpolated_tokens": (align or {}).get("interpolated_tokens"),
              "transcript": (align or {}).get("transcript"),
              "voice_gates": {"passed": result["passed"],
                              "failures": result["failures"]},
              "metrics": result["metrics"],
              "direction": vd.DIRECTION,
              "direction_failures": vd.validate(meta["script"])}
    (dest / "voice-report.json").write_text(
        json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    m = result["metrics"]
    print(f"EVAL {meta['candidate']} dur={meta['duration_s']} "
          f"wpm={m['wpm_overall']} artic={m['wpm_articulation']} "
          f"gap_mean={m['sentence_gap_mean_ms']}ms "
          f"f0_range={m['f0_range_st_p90_p10']}st "
          f"line_f0_range={m['line_f0_range_st']}st "
          f"wer={report['wer']} gates_pass={result['passed']}")
    for f in result["failures"]:
        print("  GATE FAIL", f)
    return report


def finalize(engine: str, dest: Path):
    """Write make_v10 inputs: voice-en.wav already there; marks json."""
    meta = json.loads((dest / "voice-meta.json").read_text("utf-8"))
    align = json.loads((dest / "voice.align.json").read_text("utf-8"))
    marks = meta.get("exact_marks") or align["marks"]
    rows = [{"id": f"L{s['line']:02d}",
             "text": meta["script"][s["line"] - 1],
             "start_s": s["start_s"], "end_s": s["end_s"],
             "emotion": s["emotion"],
             "pause_after_ms": s["pause_after_ms"]}
            for s in meta["spans"]]
    span = marks[-1]["end_s"] - marks[0]["start_s"]
    wpm = len(marks) / (span / 60)
    (OUT / "word_marks-en.json").write_text(json.dumps(
        {"voice": engine, "speed": 1.0, "wpm": round(wpm, 2),
         "sample_rate": vs.SR, "duration_s": meta["duration_s"],
         "marks": marks, "lines": rows}, indent=1), encoding="utf-8")
    if dest.resolve() != OUT.resolve():
        import shutil
        shutil.copyfile(dest / "voice-en.wav", OUT / "voice-en.wav")
        shutil.copyfile(dest / "voice-report.json",
                        OUT / "voice-report.json")
    print(f"FINALIZE_OK {engine} wpm={wpm:.2f} marks={len(marks)}")


def main() -> int:
    cmd = sys.argv[1]
    if cmd == "synth":
        engine, outdir = sys.argv[2], Path(sys.argv[3])
        only = [int(x) for x in sys.argv[4].split(",")] \
            if len(sys.argv) > 4 and sys.argv[4] != "-" else None
        seed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
        synth(engine, outdir, only, seed)
    elif cmd == "assemble":
        assemble(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
    elif cmd == "evaluate":
        evaluate(Path(sys.argv[2]))
    elif cmd == "finalize":
        finalize(sys.argv[2], Path(sys.argv[3]))
    else:
        raise SystemExit(f"unknown command {cmd}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
