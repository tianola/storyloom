"""Word timings and captions, derived from the narration that was actually synthesised.

    python tools/captions.py --episode work/X                    # words.json, word_timing.json, captions.srt/.vtt
    python tools/captions.py --episode work/X --lang en         # words-en.json, word_timing-en.json, captions-en.srt/.vtt
    python tools/captions.py --episode work/X --attach MASTER --out OUT [--burn]

Word times come from `vo/word_marks.json` (tools/word_marks.py: the voice model's own phoneme
durations, kept only when they describe exactly the wav on disk). Where a line has no valid
marks, each word is placed inside its utterance by the length of the word (plus a pause after
punctuation), across the span where the utterance is actually voiced. That estimate was measured
on ask-chatgpt at 0.09 s median and 0.28 s at the 90th percentile off the exact times, which is
too loose for `word:` cues that fire an action on screen.

With --lang en the manifest is vo/manifest-en.json and every output takes the -en suffix; the
Greek files are untouched. The soft-stream language tag follows the language (ell for Greek,
eng for English): it used to say eng for every episode, including Greek ones.

Outputs, under `<episode>/vo/` unless noted:
  words.json          [{"uid", "word", "start", "end"}] in film seconds
  captions.srt/.vtt   cues of at most two lines of 42 characters, 1-6.5 s each
  ../word_timing.json {beat: [{"word", "start"}]} with start relative to the beat (storyboard_beats.py)
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

LINE_CHARS = 42
MAX_CUE_S = 6.5
MIN_CUE_S = 1.0
PAUSE_AFTER = {",": 3.0, ";": 4.0, ":": 4.0, ".": 6.0, "!": 6.0, "?": 6.0, "—": 4.0, "-": 0.0}


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        rate, width, channels = w.getframerate(), w.getsampwidth(), w.getnchannels()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16 if width == 2 else np.uint8)
    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    return rate, data.astype(np.float64) / 32768.0


def voiced_span(samples, rate, floor_db=-45.0):
    """(start, end) seconds where the utterance is louder than `floor_db` under its own peak."""
    hop = max(1, rate // 100)
    n = len(samples) // hop
    if n == 0:
        return 0.0, len(samples) / rate
    rms = np.sqrt((samples[:n * hop].reshape(n, hop) ** 2).mean(axis=1))
    loud = np.nonzero(rms > rms.max() * 10 ** (floor_db / 20))[0]
    if len(loud) == 0:
        return 0.0, len(samples) / rate
    return loud[0] * hop / rate, min(len(samples), (loud[-1] + 1) * hop) / rate


def place_words(text, start, end):
    """[(word, start, end)] spreading `text` over [start, end] by word length and punctuation."""
    tokens = text.split()
    if not tokens:
        return []
    parts = []
    for token in tokens:
        core = len(re.sub(r"[^\w']", "", token)) + 1.0
        pause = PAUSE_AFTER.get(token[-1], 0.0)
        parts.append((core, pause))
    # no pause after the final word: the voiced span already ends there
    parts[-1] = (parts[-1][0], 0.0)
    unit = (end - start) / sum(core + pause for core, pause in parts)
    out, t = [], start
    for token, (core, pause) in zip(tokens, parts):
        out.append((token, t, t + core * unit))
        t += (core + pause) * unit
    return out


def exact_marks(episode, u, lang="en"):
    """[(word, start, end)] from vo/word_marks[-en].json (tools/word_marks.py) when they were read from
    exactly this wav and this text; None otherwise, and the estimate is used."""
    suffix = "-en" if lang == "en" else ""
    path = Path(episode) / "vo" / f"word_marks{suffix}.json"
    if not path.exists():
        return None
    entry = json.loads(path.read_text(encoding="utf-8")).get(u["id"])
    if not entry or entry.get("text") != u["text"] or len(entry["words"]) != len(u["text"].split()):
        return None
    from word_marks import wav_print
    if entry.get("wav") != wav_print(Path(episode) / "vo" / u["file"]):
        return None
    return [tuple(w) for w in entry["words"]]


def word_timings(episode, manifest=None, lang="en"):
    """Every word in film seconds: exact marks from the voice model where they match the audio,
    else spread by length across the voiced span."""
    episode = Path(episode)
    suffix = "-en" if lang == "en" else ""
    manifest_path = episode / "vo" / f"manifest{suffix}.json"
    if manifest is None and not manifest_path.exists():
        raise SystemExit(f"no vo/manifest{suffix}.json; synthesise the {lang} narration first "
                         f"(tools/narrate_piper.py --episode {episode.name} --lang {lang} on the PC)")
    manifest = manifest or json.loads(manifest_path.read_text(encoding="utf-8"))
    words = []
    for u in manifest["utterances"]:
        offset = u["startSample"] / manifest["sampleRate"]
        placed = exact_marks(episode, u, lang)
        if placed is None:
            rate, samples = read_wav(episode / "vo" / u["file"])
            a, b = voiced_span(samples, rate)
            placed = place_words(u["text"], a, b)
        for word, s, e in placed:
            words.append({"uid": u["id"], "word": word, "start": round(offset + s, 3), "end": round(offset + e, 3)})
    return words


def beat_word_timing(episode, words, lang="en"):
    """{beat: [{"word", "start", "end", "uid"}]} with starts relative to the first word of the beat's utterances.

    For a cut-list episode a beat's clock starts at its frame 0 (`cutlist.beat_spans` origin), and
    its words are those spoken while it is on screen — a line can now span several beats.
    The shot table is keyed by utterance ids shared across languages, so when the requested
    language has no table yet the Greek one stands in, exactly as `qc_script.beat_texts` does.
    """
    from edit import cutlist
    from workflow.episode import shots_path
    cut = cutlist.episode_cut(episode, lang)
    if cut is not None:
        out = {}
        for name, span in cutlist.beat_spans(cut).items():
            out[name] = [{"word": w["word"], "start": round(w["start"] - span["origin"], 3),
                          "end": round(w.get("end", w["start"]) - span["origin"], 3), "uid": w["uid"]}
                         for w in words if span["start"] - 0.05 <= w["start"] < span["end"]]
        return out
    table = shots_path(episode, lang)
    if not table.exists() and lang != "el":
        table = shots_path(episode, "el")
    shots = json.loads(table.read_text(encoding="utf-8"))
    out, origin = {}, {}
    # a split line plays over two visuals: words before the split second
    # belong to the first part, the rest to the second, each on its own clock
    line_start = {}
    for w in words:
        line_start.setdefault(w["uid"], w["start"])
    for w in words:
        record = shots[w["uid"]]
        name, offset = record["name"], 0.0
        split = record.get("split") or []
        if len(split) > 1:
            rel = w["start"] - line_start[w["uid"]]
            edge = float(split[0].get("seconds") or 0.0)
            if rel >= edge:
                name, offset = split[1]["name"], edge
        origin.setdefault(name, line_start[w["uid"]] + offset)
        # uid/end ride along so word-lock anchors (word:x@uNNN, word:x:end,
        # workflow/word_lock.py) resolve inside a beat, not just word:x
        out.setdefault(name, []).append({"word": w["word"],
                                         "start": round(w["start"] - origin[name], 3),
                                         "end": round(w.get("end", w["start"]) - origin[name], 3),
                                         "uid": w["uid"]})
    return out


def wrap(text):
    """Split a cue into at most two balanced lines, never inside a word.

    LINE_CHARS is a target, not a licence to cut: the old fallback sliced the cue at the
    character count, which shipped Greek cues broken mid-word ("...του Κ" / "αναδά..."). When
    no space gives two lines within the target, the best balanced split on a space wins and one
    line may run slightly long.
    """
    if len(text) <= LINE_CHARS:
        return [text]
    best = None
    for m in re.finditer(" ", text):
        a, b = text[:m.start()], text[m.end():]
        score = (max(len(a), len(b)) > LINE_CHARS, abs(len(a) - len(b)))
        if best is None or score < best[0]:
            best = (score, [a, b])
    return best[1] if best else [text]


def cues(words):
    """[(start, end, text)]: break after sentence ends and commas near a full line, never past two lines."""
    out, cur = [], []

    def flush():
        if cur:
            out.append([cur[0]["start"], cur[-1]["end"], " ".join(w["word"] for w in cur)])
            cur.clear()

    for w in words:
        trial = " ".join(x["word"] for x in cur + [w])
        if cur and (len(trial) > 2 * LINE_CHARS or w["end"] - cur[0]["start"] > MAX_CUE_S):
            flush()
        cur.append(w)
        text = " ".join(x["word"] for x in cur)
        if w["word"][-1] in ".!?" or (w["word"][-1] in ",;:" and len(text) > 0.6 * LINE_CHARS):
            flush()
    flush()
    for i, cue in enumerate(out):
        # exact word marks can end a cue after the next cue starts; the next
        # start is a hard limit, MIN_CUE_S only extends into free space
        limit = out[i + 1][0] - 0.04 if i + 1 < len(out) else cue[1] + MIN_CUE_S
        cue[1] = min(max(cue[1], cue[0] + MIN_CUE_S), max(limit, cue[0] + 0.04))
    return [tuple(c) for c in out]


def stamp(t, comma=True):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{',' if comma else '.'}{ms:03d}"


def write_srt(cue_list, path):
    body = "\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n" + "\n".join(wrap(t)) + "\n"
                     for i, (a, b, t) in enumerate(cue_list, 1))
    Path(path).write_text(body, encoding="utf-8")


def write_vtt(cue_list, path):
    body = "WEBVTT\n\n" + "\n".join(f"{stamp(a, False)} --> {stamp(b, False)}\n" + "\n".join(wrap(t)) + "\n"
                                    for a, b, t in cue_list)
    Path(path).write_text(body, encoding="utf-8")


def write_all(episode, manifest=None, lang="en"):
    """Write every caption artefact for an episode; returns the .srt path."""
    episode = Path(episode)
    suffix = "-en" if lang == "en" else ""
    words = word_timings(episode, manifest, lang)
    vo = episode / "vo"
    (vo / f"words{suffix}.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
    from workflow.episode import cut_path, shots_path
    has_table = (shots_path(episode, lang).exists() or cut_path(episode, lang).exists()
                 or shots_path(episode, "el").exists() or cut_path(episode, "el").exists())
    if has_table:
        (episode / f"word_timing{suffix}.json").write_text(
            json.dumps(beat_word_timing(episode, words, lang), indent=1), encoding="utf-8")
    cue_list = cues(words)
    write_srt(cue_list, vo / f"captions{suffix}.srt")
    write_vtt(cue_list, vo / f"captions{suffix}.vtt")
    return vo / f"captions{suffix}.srt"


def caption_language_tag(lang):
    """ISO 639-2 tag for the soft subtitle stream (ell for Greek, eng for English)."""
    path = ROOT / "workflow" / "language.json"
    if path.exists():
        tag = json.loads(path.read_text(encoding="utf-8")).get("caption_language_tag", {}).get(lang)
        if tag:
            return tag
    return {"el": "ell", "en": "eng"}.get(lang, "eng")


def attach(master, srt, output, burn=False, lang="en"):
    """Copy `master` to `output` with the captions as a soft stream, or burned into the picture."""
    master, srt, output = Path(master), Path(srt), Path(output)
    if burn:
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / "c.srt"
            local.write_bytes(srt.read_bytes())
            style = "FontName=Arial,FontSize=22,Outline=2,Shadow=0,MarginV=48,Alignment=2"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(master.resolve()),
                            "-vf", f"subtitles=c.srt:force_style='{style}'", "-c:v", "libx264", "-crf", "18",
                            "-preset", "medium", "-c:a", "copy", "-movflags", "+faststart",
                            str(output.resolve())], check=True, cwd=tmp)
        return output
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(master), "-i", str(srt),
                    "-map", "0:v", "-map", "0:a", "-map", "1:0", "-c", "copy", "-c:s", "mov_text",
                    "-metadata:s:s:0", f"language={caption_language_tag(lang)}", "-movflags", "+faststart", str(output)], check=True)
    return output


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--lang", choices=["el", "en"], default="en",
                    help="language variant to caption (default en)")
    ap.add_argument("--attach", type=Path, help="a master to copy with captions added")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--burn", action="store_true")
    args = ap.parse_args(argv)
    episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
    srt = write_all(episode, lang=args.lang)
    print(f"captions -> {srt}")
    if args.attach:
        if not args.out:
            raise SystemExit("--attach needs --out")
        print(f"master with captions -> {attach(args.attach, srt, args.out, args.burn, args.lang)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
