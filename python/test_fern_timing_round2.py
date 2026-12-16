"""Fern-grade round 2 line C: exact word timing, narration pacing, QC warning helpers."""
import json
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "python"))

import narrate  # noqa: E402
import word_marks as W  # noqa: E402
from workflow import fern_grade as FG  # noqa: E402


def asr(*words):
    """[(word, start, end, prob)] at a steady 0.4s per word from 0.1s."""
    return [(w, 0.1 + 0.4 * i, 0.45 + 0.4 * i, 0.95) for i, w in enumerate(words)]


def test_alignment_drops_hallucinated_tail_and_keeps_script_words():
    heard = asr("Ottawa.", "December", "second.", "to", "read.")
    marks = W.align_asr_words("Ottawa. December second.", heard)
    assert [m["word"] for m in marks] == ["Ottawa.", "December", "second."]
    assert all(m["source"] == "asr" for m in marks)
    assert marks[0]["start"] == 0.1 and marks[-1]["end"] <= 1.3


def test_alignment_unifies_hyphens_and_digits():
    heard = asr("About", "125,000", "documents", "affected.")
    marks = W.align_asr_words("About one hundred twenty-five thousand documents affected.", heard)
    assert [m["word"] for m in marks][-2:] == ["documents", "affected."]
    # the spelled-out number words share the digit token's interval, in order
    starts = [m["start"] for m in marks]
    assert starts == sorted(starts)
    assert marks[1]["start"] >= heard[1][1] - 0.01


def test_alignment_flags_interpolated_words():
    heard = asr("The", "tool", "did", "it.")
    marks = W.align_asr_words("The tool quietly did it.", heard)
    quiet = marks[2]
    assert quiet["source"] == "interpolated" and quiet["probability"] is None
    assert marks[1]["end"] <= quiet["start"] < quiet["end"] <= marks[3]["start"] + 0.4


def test_alignment_repairs_collapsed_starts():
    heard = [("December", 1.08, 1.08, 0.7), ("second.", 1.08, 1.58, 0.9),
             ("One", 2.04, 2.3, 0.9)]
    marks = W.align_asr_words("December second. One", heard)
    starts = [m["start"] for m in marks]
    assert starts == sorted(starts) and len(set(starts)) == 3
    assert all(m["end"] > m["start"] for m in marks)


def test_wer_unifies_digits_and_counts_errors():
    assert W.wer("about one hundred twenty-five thousand documents",
                 "about 125,000 documents")["wer"] == 0.0
    result = W.wer("the tool did it", "the tool did")
    assert result["deletions"] == 1 and result["wer"] == 0.25


def _episode(tmp, text="Hello brave world."):
    ep = Path(tmp)
    (ep / "script").mkdir()
    (ep / "vo").mkdir()
    (ep / "script" / "narration-request-en.json").write_text(json.dumps({
        "voice": "en_US-lessac-medium", "speed": 1.0,
        "utterances": [{"id": "u001", "file": "u001-en.wav", "text": text}]}), encoding="utf-8")
    with wave.open(str(ep / "vo" / "u001-en.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(22050)
        w.writeframes((np.sin(np.arange(22050) / 7.0) * 9000).astype(np.int16).tobytes())
    return ep


def test_faster_whisper_build_writes_marks_and_provenance_captions_accept():
    import captions
    with tempfile.TemporaryDirectory() as tmp:
        ep = _episode(tmp)

        def fake_transcriber(audio, prompt):
            if prompt is None:
                return asr("Hello", "brave", "world.")
            return asr("Hello", "brave", "world.", "extra.")

        marks = W.build(ep, log=lambda *_: None, lang="en", engine="faster-whisper",
                        measure_wer=True, transcriber=fake_transcriber)
        assert (ep / "vo" / "word_marks-en.json").exists()
        sidecar = json.loads((ep / "vo" / "word-marks-provenance-en.json").read_text("utf-8"))
        assert sidecar["engine"] == "faster-whisper" and sidecar["words"] == 3
        assert sidecar["wer_no_prompt"]["wer"] == 0.0
        entry = marks["u001"]
        assert entry["provenance"]["interpolated_words"] == 0
        u = {"id": "u001", "file": "u001-en.wav", "text": "Hello brave world."}
        assert captions.exact_marks(ep, u, "en") is not None


def test_prompt_collapse_retries_without_prompt():
    with tempfile.TemporaryDirectory() as tmp:
        ep = _episode(tmp, text="One two three four five six seven eight nine ten.")

        def collapsing_transcriber(audio, prompt):
            if prompt is not None:
                return asr("nine", "ten.")  # DTW skipped most of the line
            return asr("One", "two", "three", "four", "five",
                       "six", "seven", "eight", "nine", "ten.")

        marks = W.build(ep, log=lambda *_: None, lang="en", engine="faster-whisper",
                        transcriber=collapsing_transcriber)
        assert marks["u001"]["provenance"]["interpolated_words"] == 0


def test_auto_engine_still_skips_piper_with_a_note():
    with tempfile.TemporaryDirectory() as tmp:
        ep = _episode(tmp)
        log = []
        marks = W.build(ep, Path("/nonexistent/kokoro.onnx"), Path("/nonexistent/voices.bin"),
                        log=log.append, lang="en")
        assert marks == {} and not (ep / "vo" / "word_marks-en.json").exists()
        assert any("faster-whisper" in line for line in log)


def test_pacing_plan_from_measured_take():
    plan = FG.pacing_plan(1211, 485.0, target_wpm=164, current_length_scale=1.21)
    assert plan["current_wpm"] == 149.8
    assert 1.09 < plan["target_length_scale"] < 1.12
    assert plan["target_seconds"] < 445
    assert FG.pacing_plan(0, 10) == {}


def test_timing_error_and_sentence_stats():
    err = FG.timing_error([0.0, 1.0, 2.0], [0.1, 1.0, 2.4])
    assert err["words"] == 3 and err["max_s"] == 0.4 and err["median_s"] == 0.1
    stats = FG.sentence_stats(["One two three. Four five.", "Six seven eight nine ten eleven."])
    assert stats["sentences"] == 3 and stats["mean_words"] == 3.67


def test_long_shot_splits_propose_unequal_cuts():
    splits = FG.long_shot_splits({"beat-17": [2.5, 23.3, 4.2], "beat-01": [1.4, 2.2]})
    assert list(splits) == ["beat-17"]
    cuts = splits["beat-17"][0]["add_cuts_at"]
    assert cuts and all(2.5 < c < 25.8 for c in cuts)
    pieces = [b - a for a, b in zip([2.5] + cuts, cuts + [25.8])]
    assert max(pieces) <= 12.0 and len(set(round(p, 1) for p in pieces)) > 1


def test_words_first_30s_uses_measured_line_durations():
    lines = [" ".join(["hook"] * 72), " ".join(["body"] * 200)]
    # hook held slow (29.25s), body fast: proportional estimate would claim ~82 in 30s
    exact = FG.script_metrics(lines, line_seconds=[29.25, 60.0])
    assert exact["words_first_30s"] == 74  # 72 hook words + ~2 body words in the last 0.75s
    assert FG.script_metrics(lines, seconds=89.25)["words_first_30s"] > 74


def test_narrate_speed_for_wpm_and_chunk_provenance():
    assert abs(narrate.speed_for_wpm(149.8, 164) - 1.0948) < 0.001
    assert narrate.speed_for_wpm(100, 400) == 2.0  # clamped: script must change instead

    class FakeEngine:
        sample_rate = 24000
        voices = {"af_heart"}

        def create(self, text, voice, speed=1.0):
            return np.zeros(2400, dtype=np.float32), 24000

    with tempfile.TemporaryDirectory() as tmp:
        request = {"voice": "af_heart", "speed": 1.09, "utterances": [
            {"id": "u001", "file": "u001-en.wav", "text": "Hook line.", "speed": 1.0},
            {"id": "u002", "file": "u002-en.wav", "text": "Body line."}]}
        manifest = narrate.synthesize(request, Path(tmp), FakeEngine())
        speeds = [u["speed"] for u in manifest["utterances"]]
        assert speeds == [1.0, 1.09]  # hook held, body sped up, both recorded
        assert all(u["voice"] == "af_heart" for u in manifest["utterances"])
