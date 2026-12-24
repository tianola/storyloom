"""Exact word times, read from the voice model itself.

    python tools/word_marks.py --episode work/X             # writes vo/word_marks.json, prints the gain over the estimate
    python tools/word_marks.py --episode work/X --lang en   # writes vo/word_marks-en.json

Kokoro predicts how many frames every phoneme lasts before it makes any sound; the export we use
just does not return that tensor. Here the graph is extended in memory (the model file is never
changed) with one more output, `duration`, which kokoro-onnx already knows how to turn into phoneme
times (`create_timed`). The narration on disk is not re-made: each line is synthesised again in the
same batches, and its marks are kept only if the audio comes out sample-identical to `vo/<id>.wav`,
so the marks describe exactly the sound in the film.

`create_timed` is not called directly: with timings available it also inserts a pause after every
punctuation mark, which would change the audio. The batches are made the way `create()` makes them
for a model without timings.

Words are matched to phonemes character by character, because espeak links words in context
("that it" is spoken as one phoneme word): every word is phonemised alone, the concatenation is
aligned with the phonemes actually spoken, and a word starts at the spoken phoneme its first
phoneme aligned to.

Needs the `onnx` package (to extend the graph). captions.py uses these marks when they match the
wav on disk and falls back to its estimate otherwise.

Piper voices (the Greek and English narration) have no duration tensor to read, so for them the
default (`--engine auto`) logs the fact and writes nothing. `--engine faster-whisper` instead
forced-aligns the script to the wav that is actually on disk: faster-whisper word timestamps
(cross-attention DTW, script as initial prompt) are edit-aligned token by token onto the script
words, hallucinated extra ASR words are dropped, and script words the ASR missed are interpolated
between their neighbours and flagged as such. Every utterance entry carries provenance (engine,
model, wav fingerprint, per-word source and ASR probability, optional no-prompt WER), and a
`vo/word-marks-provenance[-en].json` sidecar summarises the run, so labels, actions and captions
that bind to a word can say where that word's time came from. The estimate is only a fallback.
"""
import argparse
import difflib
import hashlib
import json
import re
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DURATION_TENSOR = "/encoder/Cast_output_0"     # Round -> Clip -> Cast(int64): frames per token
DEFAULT_MODEL = ROOT.parent.parent.parent / "models" / "kokoro" / "kokoro-v1.0.onnx"


def wav_print(path):
    """Fingerprint of a wav's samples: marks are only valid for the exact audio they were read from."""
    with wave.open(str(path), "rb") as w:
        return hashlib.sha1(w.readframes(w.getnframes())).hexdigest()


def timed_engine(model_path, voices_path):
    """A kokoro-onnx engine whose session also returns per-token durations."""
    import onnx
    import onnxruntime as ort
    from kokoro_onnx import Kokoro

    model = onnx.load(str(model_path))
    names = {o for n in model.graph.node for o in n.output}
    if DURATION_TENSOR not in names:
        raise SystemExit(f"{model_path} has no {DURATION_TENSOR}; this export cannot report durations")
    model.graph.node.append(onnx.helper.make_node("Identity", [DURATION_TENSOR], ["duration"], name="expose_duration"))
    model.graph.output.append(onnx.helper.make_tensor_value_info("duration", onnx.TensorProto.INT64, None))
    session = ort.InferenceSession(model.SerializeToString(), providers=["CPUExecutionProvider"])
    engine = Kokoro(str(model_path), str(voices_path))   # from_session() insists on a model path
    engine.sess = session
    engine.has_timings = True
    return engine


def spoken_line(engine, text, voice, speed):
    """(int16 audio, [(phoneme_char, start_s, end_s)]) made exactly as `create()` makes the audio."""
    style, _, batches = engine._prepare(text, voice, speed, "en-us", False, 0.25, 0.1)
    audio, spoken = engine._create_batches(batches, style, speed, True)
    pcm = (np.clip(audio, -1.0, 1.0) * 32767.0).astype(np.int16)
    return pcm, [(s.phoneme, s.start, s.end) for s in spoken]


def word_marks(engine, text, spoken):
    """[(word, start_s, end_s)] for `text.split()`, from the phonemes actually spoken."""
    words = text.split()
    heard = [(p, a, b) for p, a, b in spoken if not p.isspace()]
    said = "".join(p for p, _, _ in heard)
    alone, starts = "", []
    for w in words:
        starts.append(len(alone))
        alone += "".join(engine.tokenizer.phonemize(w, "en-us").split())
    to_said = {}
    for block in difflib.SequenceMatcher(None, alone, said, autojunk=False).get_matching_blocks():
        for k in range(block.size):
            to_said[block.a + k] = block.b + k
    if not heard:
        return []
    marks = []
    for i, w in enumerate(words):
        lo, hi = starts[i], (starts[i + 1] if i + 1 < len(words) else len(alone))
        hits = [to_said[j] for j in range(lo, hi) if j in to_said]
        marks.append([w, hits[0] if hits else None, hits[-1] if hits else None])
    # a word none of whose phonemes aligned sits between its neighbours
    for i, m in enumerate(marks):
        if m[1] is None:
            prev = next((marks[j][2] for j in range(i - 1, -1, -1) if marks[j][2] is not None), 0)
            nxt = next((marks[j][1] for j in range(i + 1, len(marks)) if marks[j][1] is not None), len(heard) - 1)
            m[1], m[2] = prev, max(prev, nxt)
    out = []
    for i, (w, a, b) in enumerate(marks):
        start = heard[a][1]
        end = heard[b][2]
        if i + 1 < len(marks):
            end = min(end, heard[marks[i + 1][1]][1]) if marks[i + 1][1] > a else end
        out.append((w, round(start, 3), round(max(end, start + 0.02), 3)))
    return out


_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
         "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def _spoken_number(n):
    """125000 -> ['one', 'hundred', 'twenty', 'five', 'thousand'], for ASR digit/word equivalence."""
    if n < 20:
        return [_ONES[n]]
    if n < 100:
        return [_TENS[n // 10]] + ([_ONES[n % 10]] if n % 10 else [])
    for scale, name in ((1_000_000, "million"), (1_000, "thousand"), (100, "hundred")):
        if n >= scale:
            return _spoken_number(n // scale) + [name] + (_spoken_number(n % scale) if n % scale else [])
    return [str(n)]


def normalize_tokens(text):
    """Comparable tokens: lowercase, punctuation dropped, hyphens split, digits spelled out.

    Script "twenty-five" and ASR "twenty -five" or "25" all become ['twenty', 'five'], which is
    what lets the alignment below match a spelled-out narration against a digit-writing ASR.
    """
    out = []
    for raw in str(text).lower().replace("-", " ").split():
        token = re.sub(r"[^a-z0-9']", "", raw).strip("'")
        if not token:
            continue
        if token.isdigit():
            out += _spoken_number(int(token))
        else:
            out.append(token)
    return out


def _edit_ops(ref, hyp):
    """Levenshtein alignment of token lists: [('match'|'sub'|'del'|'ins', ref_i, hyp_j)]."""
    n, m = len(ref), len(hyp)
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        cost[i][0] = i
    for j in range(1, m + 1):
        cost[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sub = cost[i - 1][j - 1] + (0 if ref[i - 1] == hyp[j - 1] else 1)
            cost[i][j] = min(sub, cost[i - 1][j] + 1, cost[i][j - 1] + 1)
    ops, i, j = [], n, m
    while i or j:
        if i and j and cost[i][j] == cost[i - 1][j - 1] + (0 if ref[i - 1] == hyp[j - 1] else 1):
            ops.append(("match" if ref[i - 1] == hyp[j - 1] else "sub", i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i and cost[i][j] == cost[i - 1][j] + 1:
            ops.append(("del", i - 1, None))
            i -= 1
        else:
            ops.append(("ins", None, j - 1))
            j -= 1
    return ops[::-1], cost[n][m]


def wer(reference, hypothesis):
    """Word error rate of an ASR transcript against the script, digits/spelled numbers unified."""
    ref, hyp = normalize_tokens(reference), normalize_tokens(hypothesis)
    if not ref:
        return {"wer": 0.0, "errors": 0, "ref_words": 0, "hyp_words": len(hyp)}
    ops, errors = _edit_ops(ref, hyp)
    kinds = [op for op, _, _ in ops]
    return {"wer": round(errors / len(ref), 4), "errors": errors, "ref_words": len(ref),
            "hyp_words": len(hyp), "substitutions": kinds.count("sub"),
            "deletions": kinds.count("del"), "insertions": kinds.count("ins")}


def align_asr_words(text, asr_words):
    """Force-align ASR word times onto the script words of one utterance.

    `asr_words` is [(word, start_s, end_s, probability)]. Returns one dict per script word:
    {word, start, end, source: 'asr'|'interpolated', probability}. Extra ASR words (the tail
    hallucinations faster-whisper adds after a line ends) are dropped by the edit alignment;
    a script word with no ASR partner sits between its neighbours, split by character length,
    and says so in `source` instead of pretending to be measured.
    """
    script = text.split()
    ref, owner = [], []
    for i, word in enumerate(script):
        tokens = normalize_tokens(word) or [word.lower()]
        ref += tokens
        owner += [i] * len(tokens)
    hyp, hyp_owner = [], []
    for j, (word, *_rest) in enumerate(asr_words):
        tokens = normalize_tokens(word)
        hyp += tokens
        hyp_owner += [j] * len(tokens)
    hits = {}
    for op, i, j in _edit_ops(ref, hyp)[0]:
        if op in ("match", "sub") and i is not None and j is not None:
            hits.setdefault(owner[i], []).append(hyp_owner[j])
    marks = []
    for i, word in enumerate(script):
        partners = [asr_words[j] for j in sorted(set(hits.get(i, [])))]
        if partners:
            marks.append({"word": word, "start": min(p[1] for p in partners),
                          "end": max(p[2] for p in partners), "source": "asr",
                          "probability": round(sum(p[3] for p in partners) / len(partners), 3)})
        else:
            marks.append({"word": word, "start": None, "end": None,
                          "source": "interpolated", "probability": None})
    _fill_unaligned(marks)
    _repair_collapsed(marks)
    for i, mark in enumerate(marks):
        if i + 1 < len(marks):
            mark["end"] = min(mark["end"], marks[i + 1]["start"]) if marks[i + 1]["start"] > mark["start"] else mark["end"]
        mark["start"] = round(mark["start"], 3)
        mark["end"] = round(max(mark["end"], mark["start"] + 0.02), 3)
    return marks


def _fill_unaligned(marks):
    """Interpolate start/end for words the ASR missed, between the nearest measured neighbours."""
    known = [i for i, m in enumerate(marks) if m["start"] is not None]
    if not known:
        t = 0.0
        for m in marks:
            m["start"], m["end"] = t, t + 0.3
            t += 0.3
        return
    for i, m in enumerate(marks):
        if m["start"] is not None:
            continue
        prev = max((k for k in known if k < i), default=None)
        nxt = min((k for k in known if k > i), default=None)
        lo = marks[prev]["end"] if prev is not None else 0.0
        hi = marks[nxt]["start"] if nxt is not None else lo + 0.3 * (len(marks) - i)
        run = [k for k in range((prev + 1 if prev is not None else 0),
                                (nxt if nxt is not None else len(marks)))]
        weights = [len(marks[k]["word"]) + 1 for k in run]
        span = max(hi - lo, 0.02 * len(run))
        cursor = lo
        for k, weight in zip(run, weights):
            step = span * weight / sum(weights)
            marks[k]["start"], marks[k]["end"] = cursor, cursor + step
            cursor += step
        known.append(i)


def _repair_collapsed(marks):
    """Spread words the DTW stamped with one identical start over the interval that follows."""
    i = 0
    while i < len(marks):
        j = i
        while j + 1 < len(marks) and marks[j + 1]["start"] <= marks[i]["start"]:
            j += 1
        if j > i:
            hi = marks[j + 1]["start"] if j + 1 < len(marks) else max(m["end"] for m in marks[i:j + 1])
            hi = max(hi, marks[i]["start"] + 0.02 * (j - i + 1))
            weights = [len(marks[k]["word"]) + 1 for k in range(i, j + 1)]
            cursor = marks[i]["start"]
            for k, weight in zip(range(i, j + 1), weights):
                step = (hi - marks[i]["start"]) * weight / sum(weights)
                marks[k]["start"], marks[k]["end"] = cursor, cursor + step
                cursor += step
        i = j + 1


def _audio_16k(path):
    """Mono float32 at 16 kHz from a wav on disk (faster-whisper's own decoder is not used:
    the installed PyAV rejects its arguments, and the wav format here is known)."""
    with wave.open(str(path), "rb") as w:
        rate, width, channels = w.getframerate(), w.getsampwidth(), w.getnchannels()
        raw = w.readframes(w.getnframes())
    data = np.frombuffer(raw, dtype=np.int16 if width == 2 else np.uint8).astype(np.float32)
    data = data / 32768.0 if width == 2 else (data - 128.0) / 128.0
    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    if rate != 16000 and len(data):
        n = int(round(len(data) * 16000 / rate))
        data = np.interp(np.linspace(0, len(data) - 1, n), np.arange(len(data)), data).astype(np.float32)
    return data


def faster_whisper_marks(episode, request, lang="en", model_name="base.en", measure_wer=False,
                         log=print, transcriber=None):
    """Word marks for every utterance, forced-aligned from the wav on disk with faster-whisper.

    `transcriber(audio, prompt)` is the seam tests replace; the default loads the cached
    faster-whisper model once. With `measure_wer` each line is transcribed a second time with
    no prompt, so the WER says how intelligible the voice is, not how well it copies the script
    it was handed.
    """
    episode = Path(episode)
    if transcriber is None:
        from faster_whisper import WhisperModel
        model = WhisperModel(model_name, device="cpu", compute_type="int8")

        def transcriber(audio, prompt):
            segments, _info = model.transcribe(
                audio, language="en" if lang == "en" else None, word_timestamps=True, beam_size=5,
                initial_prompt=prompt, condition_on_previous_text=False, vad_filter=False)
            return [(w.word.strip(), float(w.start), float(w.end), float(w.probability))
                    for seg in segments for w in (seg.words or [])]

    marks, skipped = {}, []
    for u in request["utterances"]:
        wav = episode / "vo" / (u.get("file") or f"{u['id']}.wav")
        if not wav.exists():
            skipped.append(u["id"])
            continue
        audio = _audio_16k(wav)
        aligned = align_asr_words(u["text"], transcriber(audio, u["text"]))
        # The script prompt usually helps, but on some lines it makes the DTW skip the first
        # half of the line and stamp it interpolated (measured: u018, 19/35 words, while the
        # no-prompt transcript was word-perfect). Retry without the prompt and keep the better.
        bad = sum(1 for m in aligned if m["source"] == "interpolated")
        if bad > max(2, len(aligned) // 5):
            retry = align_asr_words(u["text"], transcriber(audio, None))
            if sum(1 for m in retry if m["source"] == "interpolated") < bad:
                aligned = retry
        entry = {"wav": wav_print(wav), "text": u["text"],
                 "words": [[m["word"], m["start"], m["end"]] for m in aligned],
                 "word_sources": [m["source"] for m in aligned],
                 "probabilities": [m["probability"] for m in aligned],
                 "provenance": {"engine": "faster-whisper", "model": model_name,
                                "method": "word_timestamps DTW + edit alignment to script, "
                                          "script as initial prompt",
                                "voice": u.get("voice") or request.get("voice"),
                                "file": wav.name,
                                "asr_words": sum(1 for m in aligned if m["source"] == "asr"),
                                "interpolated_words": sum(1 for m in aligned
                                                          if m["source"] == "interpolated")}}
        if measure_wer:
            heard = " ".join(w for w, *_ in transcriber(audio, None))
            entry["provenance"]["wer_no_prompt"] = wer(u["text"], heard)
            entry["provenance"]["asr_transcript_no_prompt"] = heard
        marks[u["id"]] = entry
        log(f"word marks {u['id']}: {entry['provenance']['asr_words']} asr, "
            f"{entry['provenance']['interpolated_words']} interpolated")
    return marks, skipped


def _is_kokoro_voice(voice):
    """True for a Kokoro voice id (af_heart, am_adam, ...); Piper and ElevenLabs ids are not."""
    return re.fullmatch(r"[ab][fm]_[a-z0-9_]+", voice or "") is not None


def _has_kokoro_line(episode, lang):
    """Only a Kokoro line needs `onnx`; ElevenLabs returned its timing with the audio."""
    path = Path(episode) / "script" / f"narration-request{'-en' if lang == 'en' else ''}.json"
    if not path.is_file():
        return False                     # build() says which file is missing
    request = json.loads(path.read_text(encoding="utf-8"))
    return any(_is_kokoro_voice(u.get("voice") or request["voice"]) for u in request["utterances"])


def _write_marks(episode, suffix, marks, skipped, log, provenance):
    """Write word_marks + its provenance sidecar; the sidecar is what a word-bound label cites."""
    out = episode / "vo" / f"word_marks{suffix}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(marks, indent=0, ensure_ascii=False), encoding="utf-8")
    sidecar = episode / "vo" / f"word-marks-provenance{suffix}.json"
    summary = {**provenance, "lines": len(marks), "skipped": skipped,
               "words": sum(len(m["words"]) for m in marks.values()),
               "interpolated_words": sum(m.get("provenance", {}).get("interpolated_words", 0)
                                         for m in marks.values())}
    wers = [m["provenance"]["wer_no_prompt"] for m in marks.values()
            if m.get("provenance", {}).get("wer_no_prompt")]
    if wers:
        errors = sum(w["errors"] for w in wers)
        ref = sum(w["ref_words"] for w in wers)
        summary["wer_no_prompt"] = {"wer": round(errors / ref, 4) if ref else 0.0,
                                    "errors": errors, "ref_words": ref}
    sidecar.write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"word marks for {len(marks)} lines -> {out}; provenance -> {sidecar}"
        + (f"; left to the estimate: {skipped}" if skipped else ""))
    return marks


def build(episode, model_path=None, voices_path=None, log=print, lang="en", engine="auto",
          asr_model="base.en", measure_wer=False, transcriber=None):
    """Write vo/word_marks[-en].json.

    `engine="auto"` is the historical behaviour: Kokoro duration tensor / ElevenLabs alignment,
    Piper voices skipped with a note. `engine="faster-whisper"` forced-aligns the script to the
    wav on disk for any voice, which is the Piper path to exact word times.
    """
    episode = Path(episode)
    suffix = "-en" if lang == "en" else ""
    request_path = episode / "script" / f"narration-request{suffix}.json"
    if not request_path.exists():
        raise SystemExit(f"no {request_path.name}; write it from script/narration{suffix}.md first")
    request = json.loads(request_path.read_text(encoding="utf-8"))
    voice, speed = request["voice"], request.get("speed", 1.0)
    if engine == "faster-whisper":
        marks, skipped = faster_whisper_marks(episode, request, lang=lang, model_name=asr_model,
                                              measure_wer=measure_wer, log=log,
                                              transcriber=transcriber)
        return _write_marks(episode, suffix, marks, skipped, log,
                            {"engine": "faster-whisper", "model": asr_model, "voice": voice,
                             "lang": lang, "request": request_path.name})
    if not voice.startswith("eleven:") and not _is_kokoro_voice(voice):
        log(f"word marks: {voice} is a Piper voice; it exposes no phoneme durations, so no "
            f"vo/word_marks{suffix}.json is written by --engine auto and captions keep their "
            f"estimate; rerun with --engine faster-whisper for forced-aligned exact times")
        return {}
    engine_obj = None
    marks, skipped = {}, []
    for u in request["utterances"]:
        wav = episode / "vo" / (u.get("file") or f"{u['id']}.wav")
        if not wav.exists():
            skipped.append(u["id"])
            continue
        # an ElevenLabs line carries its own character timing from the synthesis itself
        align = episode / "vo" / f"{u['id']}.align.json"
        if (u.get("voice") or voice).startswith("eleven:"):
            a = json.loads(align.read_text(encoding="utf-8")) if align.exists() else None
            if not a or a.get("text") != u["text"]:
                skipped.append(u["id"])
                continue
            sys.path.insert(0, str(ROOT / "python"))
            import eleven
            marks[u["id"]] = {"wav": wav_print(wav), "text": u["text"],
                              "words": [list(w) for w in eleven.word_marks(u["text"], a["alignment"])],
                              "phones": [list(c) for c in eleven.phones(a["alignment"])],
                              "provenance": {"engine": "elevenlabs-alignment", "file": wav.name}}
            continue
        if engine_obj is None:
            engine_obj = timed_engine(model_path, voices_path)
        # each line in its own voice and speed, from the text actually synthesised
        # (a respelling keeps the word count)
        said_text = u.get("spoken") or u["text"]
        pcm, spoken = spoken_line(engine_obj, said_text, u.get("voice") or voice,
                                  u.get("speed", speed))
        with wave.open(str(wav), "rb") as w:
            disk = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        if len(pcm) != len(disk) or int(np.abs(pcm.astype(np.int32) - disk.astype(np.int32)).max()) > 1:
            skipped.append(u["id"])
            continue
        words = [[w, a, b] for w, (_, a, b) in
                 zip(u["text"].split(), word_marks(engine_obj, said_text, spoken))]
        phones = [[p, round(a, 3), round(b, 3)] for p, a, b in spoken]
        marks[u["id"]] = {"wav": wav_print(wav), "text": u["text"], "words": words,
                          "phones": phones,
                          "provenance": {"engine": "kokoro-duration-tensor", "file": wav.name,
                                         "voice": u.get("voice") or voice,
                                         "speed": u.get("speed", speed)}}
    return _write_marks(episode, suffix, marks, skipped, log,
                        {"engine": "auto", "voice": voice, "lang": lang,
                         "request": request_path.name})


def compare(episode, marks, lang="en"):
    """Median and 90th-percentile |exact - estimate| of word starts, against captions.place_words."""
    sys.path.insert(0, str(ROOT / "tools"))
    import captions
    episode = Path(episode)
    suffix = "-en" if lang == "en" else ""
    files = {}
    request_path = episode / "script" / f"narration-request{suffix}.json"
    if request_path.exists():
        request = json.loads(request_path.read_text(encoding="utf-8"))
        files = {u["id"]: u.get("file") or f"{u['id']}.wav" for u in request["utterances"]}
    errs = []
    for uid, m in marks.items():
        rate, samples = captions.read_wav(episode / "vo" / files.get(uid, f"{uid}.wav"))
        a, b = captions.voiced_span(samples, rate)
        est = captions.place_words(m["text"], a, b)
        errs += [abs(e[1] - x[1]) for e, x in zip(est, m["words"])]
    errs = np.array(errs)
    if not len(errs):
        return {"words": 0}
    return {"words": len(errs), "median_s": round(float(np.median(errs)), 3),
            "p90_s": round(float(np.percentile(errs, 90)), 3), "max_s": round(float(errs.max()), 3),
            "mean_s": round(float(errs.mean()), 3)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--lang", choices=["el", "en"], default="en",
                    help="language variant to mark (default en)")
    ap.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    ap.add_argument("--voices", type=Path, default=None)
    ap.add_argument("--engine", choices=["auto", "faster-whisper"], default="auto",
                    help="auto: Kokoro durations/ElevenLabs alignment, Piper skipped; "
                         "faster-whisper: forced-align the script to the wav on disk (Piper path)")
    ap.add_argument("--asr-model", default="base.en",
                    help="faster-whisper model for --engine faster-whisper (cached locally)")
    ap.add_argument("--wer", action="store_true",
                    help="also transcribe each line with no prompt and record WER in provenance")
    args = ap.parse_args(argv)
    voices = args.voices or args.model.with_name("voices-v1.0.bin")
    if args.engine == "auto" and _has_kokoro_line(args.episode, args.lang):
        try:
            import onnx  # noqa: F401
        except ImportError:
            print("word_marks: the onnx package is not installed in this interpreter; "
                  "captions keep their estimated word times "
                  "(--engine faster-whisper does not need onnx)")
            return 0
    marks = build(args.episode, args.model, voices, lang=args.lang, engine=args.engine,
                  asr_model=args.asr_model, measure_wer=args.wer)
    if marks:
        print("estimate error:", compare(args.episode, marks, lang=args.lang))
    return 0


if __name__ == "__main__":
    sys.exit(main())
