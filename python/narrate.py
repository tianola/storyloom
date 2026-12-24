"""English narration through local Kokoro ONNX or ElevenLabs (workflow/voices.py names the voices).

Validates a data-only request, writes one mono PCM WAV per utterance (24 kHz, or 48 kHz when every
line is an eleven_v4 voice) and manifest[-en].json, whose timings come from the audio arrays.
One run narrates one language: English is the default (`--lang en` writes
vo/manifest-en.json), `--lang el` the Greek manifest (vo/manifest.json).
"""

import argparse
import json
import math
import os
import re
import sys
import tempfile
import wave
from pathlib import Path

import numpy

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from workflow.capabilities import REFUSED, stage_report  # noqa: E402
from workflow.episode import lang_suffix  # noqa: E402
from workflow.voices import ENGLISH_VOICE, is_eleven, rate_of, speaks_in_takes  # noqa: E402


SAMPLE_RATE = 24000
SAMPLE_WIDTH = 2
MAX_TEXT_CHARS = 5000
SAFE_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
SAFE_WAV = re.compile(r"[A-Za-z0-9_-]{1,64}\.wav")
RESERVED_ID = re.compile(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", re.IGNORECASE)


class EngineError(RuntimeError):
    """The synthesis engine returned audio this adapter cannot honour."""


def validate_request(value: dict) -> dict:
    if not isinstance(value, dict) or not {"voice", "speed", "utterances"} <= value.keys():
        raise ValueError("Request must contain voice, speed and utterances")
    voice = value["voice"]
    if not isinstance(voice, str) or not ENGLISH_VOICE.fullmatch(voice):
        raise ValueError("Voice must be an English Kokoro voice ID or eleven:<voice_id>[@<model>]")
    speed = value["speed"]
    wrong_type = type(speed) not in (int, float)
    if wrong_type or (isinstance(speed, float) and not math.isfinite(speed)) or not 0.5 <= speed <= 2.0:
        raise ValueError("Speed must be a finite number between 0.5 and 2.0")
    utterances = value["utterances"]
    if not isinstance(utterances, list) or not utterances:
        raise ValueError("Request must contain at least one utterance")
    seen = set()
    for utterance in utterances:
        if not isinstance(utterance, dict):
            raise ValueError("Each utterance must be an object")
        identity = utterance.get("id")
        if not isinstance(identity, str) or not SAFE_ID.fullmatch(identity):
            raise ValueError("Utterance IDs must be safe filenames of 1 to 64 characters")
        if RESERVED_ID.fullmatch(identity):
            raise ValueError("Utterance ID is a reserved Windows filename")
        if identity.casefold() in seen:
            raise ValueError("Utterance IDs must be unique, ignoring case")
        seen.add(identity.casefold())
        text = utterance.get("text")
        if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT_CHARS:
            raise ValueError(f"Utterance text must contain 1 to {MAX_TEXT_CHARS} characters")
        # The orchestrator names the wav file per language (u001-en.wav for English,
        # u001.wav for Greek); honour it so one language's run never overwrites the
        # other's wav. Without it the id names the file, as before.
        filename = utterance.get("file")
        if filename is not None and (not isinstance(filename, str) or not SAFE_WAV.fullmatch(filename)):
            raise ValueError(f"Utterance {identity!r}: file must be a plain <id>.wav filename")
        if any(ord(char) < 32 and char not in "\t\n\r" for char in text):
            raise ValueError("Utterance text contains control characters")
        # optional per-line voice (a character speaking), speaker and a respelt text for synthesis only
        own = utterance.get("voice")
        if own is not None and (not isinstance(own, str) or not ENGLISH_VOICE.fullmatch(own)):
            raise ValueError(f"Utterance {identity!r}: voice must be an English Kokoro voice ID")
        speaker = utterance.get("speaker")
        if speaker is not None and (not isinstance(speaker, str) or not SAFE_ID.fullmatch(speaker)):
            raise ValueError(f"Utterance {identity!r}: speaker must be a safe id")
        mode = utterance.get("mode")
        if mode is not None and mode not in ("say", "thought"):
            raise ValueError(f"Utterance {identity!r}: mode must be 'say' or 'thought'")
        own_speed = utterance.get("speed")
        if own_speed is not None and (type(own_speed) not in (int, float) or not 0.7 <= own_speed <= 1.2):
            raise ValueError(f"Utterance {identity!r}: speed must be a number from 0.7 to 1.2")
        take = utterance.get("take")
        if take is not None:
            if type(take) is not int or take < 1:
                raise ValueError(f"Utterance {identity!r}: take must be a positive whole number")
            if not speaks_in_takes(voice_of(value, utterance)):
                raise ValueError(f"Utterance {identity!r}: this voice cannot read several lines in one take")
        spoken = utterance.get("spoken")
        if spoken is not None:
            if not isinstance(spoken, str) or not spoken.strip() or len(spoken) > MAX_TEXT_CHARS:
                raise ValueError(f"Utterance {identity!r}: spoken text must contain 1 to {MAX_TEXT_CHARS} characters")
            # a local voice's respelling must keep the word count (its word marks are matched by
            # position); an ElevenLabs line may carry [directions], which its alignment skips
            if not is_eleven(voice_of(value, utterance)) and len(spoken.split()) != len(text.split()):
                raise ValueError(f"Utterance {identity!r}: spoken text must respell word for word")
    return value


def voice_of(value: dict, utterance: dict) -> str:
    """The voice a line is spoken in: its own, else the episode's narrator voice."""
    return utterance.get("voice") or value["voice"]


def speed_for_wpm(current_wpm: float, target_wpm: float, current_speed: float = 1.0) -> float:
    """Synthesis speed that moves a measured take to the target narration rate.

    Fern-grade pacing is measured, not guessed: synthesise, measure words/minute from the
    manifest, then scale. `speed` multiplies speaking rate, so the correction is the ratio
    of target to current wpm applied to the speed that produced the measured take. The
    result is clamped to the validated request range; a clamp means the script, not the
    rate, has to change. Per-utterance speeds use the same ratio, which is how a hook can
    stay at its measured pace while the body of the episode speeds up.
    """
    if current_wpm <= 0 or target_wpm <= 0:
        raise ValueError("wpm values must be positive")
    return round(min(2.0, max(0.5, current_speed * target_wpm / current_wpm)), 4)


def takes_of(value: dict) -> list[list[dict]]:
    """The lines grouped by who reads them in one go: neighbours with the same `take` and voice go
    together, every other line stands alone."""
    groups = []
    for u in value["utterances"]:
        key = (u["take"], voice_of(value, u)) if u.get("take") else None
        if key and groups and groups[-1][0] == key:
            groups[-1][1].append(u)
        else:
            groups.append((key, [u]))
    return [group for _, group in groups]


def output_rate(value: dict) -> int:
    """The rate of the whole narration: the lowest rate among its voices, so none is stretched up."""
    return min(rate_of(voice_of(value, u)) for u in value["utterances"])


def build_manifest(voice: str, chunks: list[dict], rate: int = SAMPLE_RATE) -> dict:
    utterances = []
    total = 0
    for chunk in chunks:
        end = total + chunk["samples"]
        utterances.append({**chunk, "startSample": total, "endSample": end})
        total = end
    return {"sampleRate": rate, "voice": voice, "utterances": utterances, "totalSamples": total}


def to_pcm16(audio) -> bytes:
    flat = numpy.asarray(audio, dtype=numpy.float32).reshape(-1)
    scaled = numpy.clip(flat, -1.0, 1.0) * 32767.0
    return numpy.rint(scaled).astype("<i2").tobytes()


def write_wav(path: Path, audio, rate: int = SAMPLE_RATE) -> int:
    pcm = to_pcm16(audio)
    frames = len(pcm) // SAMPLE_WIDTH
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    with wave.open(str(temporary), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(SAMPLE_WIDTH)
        handle.setframerate(rate)
        handle.writeframes(pcm)
    os.replace(temporary, path)
    return frames


def write_line(output_dir, value, utterance, audio, alignment, rate) -> dict:
    """One line's wav and, when the voice gave one, its character timing -> its manifest entry."""
    identity, text, voice = utterance["id"], utterance["text"], voice_of(value, utterance)
    if len(audio) == 0:
        raise EngineError(f"Utterance {identity!r} returned an empty waveform")
    filename = utterance.get("file") or f"{identity}.wav"
    samples = write_wav(output_dir / filename, audio, rate)
    align = output_dir / f"{identity}.align.json"
    if alignment:
        align.write_text(json.dumps({"text": text, "alignment": alignment}), encoding="utf-8")
    elif align.exists():
        align.unlink()
    # speed/voice provenance per line: pacing is re-measured from the manifest, and a
    # later word-marks run must know the exact rate each wav was synthesised at
    chunk = {"id": identity, "file": filename, "text": text, "samples": samples,
             "voice": voice, "speed": utterance.get("speed", value["speed"])}
    if utterance.get("speaker"):
        chunk.update(speaker=utterance["speaker"], voice=voice, mode=utterance.get("mode", "say"))
    return chunk


def synthesize(request: dict, output_dir, engine) -> dict:
    value = validate_request(request)
    output_dir = Path(output_dir)
    installed = getattr(engine, "voices", None)
    if installed is not None:
        for voice in [value["voice"]] + [u["voice"] for u in value["utterances"] if u.get("voice")]:
            if voice not in installed and not is_eleven(voice):
                raise ValueError(f"Voice {voice!r} is not installed in the engine")
    engine_rate = getattr(engine, "sample_rate", SAMPLE_RATE)
    if engine_rate != SAMPLE_RATE:
        raise EngineError(f"Engine reports {engine_rate} Hz but {SAMPLE_RATE} Hz is required")

    chunks = []
    output_dir.mkdir(parents=True, exist_ok=True)
    rate = output_rate(value)
    cloud = None
    for take in takes_of(value):
        identity, voice = take[0]["id"], voice_of(value, take[0])
        speaker = engine
        if is_eleven(voice):
            if cloud is None:
                cloud = eleven_engine(output_dir / "eleven-cache", rate)
            speaker = cloud
        try:
            if len(take) > 1:
                parts = cloud.create_take([u.get("spoken") or u["text"] for u in take], voice)
            else:
                audio, sample_rate = speaker.create(take[0].get("spoken") or take[0]["text"], voice,
                                                    speed=take[0].get("speed", value["speed"]))
                if sample_rate != rate:
                    raise EngineError(f"Utterance {identity!r} returned {sample_rate} Hz, expected {rate} Hz")
                parts = [(audio, cloud.last_alignment if speaker is cloud else None)]
        except (ValueError, EngineError):
            raise
        except Exception as error:
            raise EngineError(f"Synthesis failed for {identity!r}: {error}") from error
        chunks += [write_line(output_dir, value, u, audio, alignment, rate)
                   for u, (audio, alignment) in zip(take, parts, strict=True)]
    return build_manifest(value["voice"], chunks, rate)


def cloud_only(request) -> bool:
    """True when every line of a valid request is an ElevenLabs voice, so Kokoro is never used."""
    try:
        value = validate_request(request)
    except ValueError:
        return False
    return all(is_eleven(voice_of(value, u)) for u in value["utterances"])


class NoLocalEngine:
    """Stands in for Kokoro when every line is spoken by ElevenLabs: the 325 MB weights are neither
    required nor loaded. Asked for a local voice anyway, it says so instead of guessing."""
    sample_rate = SAMPLE_RATE
    voices = None

    def create(self, text, voice, speed=1.0):
        raise EngineError(f"voice {voice!r} needs the local Kokoro engine, which was not loaded")


def _peek_request(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def eleven_engine(cache_dir, rate=SAMPLE_RATE):
    """The ElevenLabs engine (python/eleven.py); a seam tests replace."""
    import eleven
    return eleven.ElevenEngine(cache_dir, sample_rate=rate)


def write_manifest(manifest: dict, path: Path) -> Path:
    temporary = tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=str(path.parent), prefix=".manifest-", suffix=".tmp", delete=False
    )
    try:
        json.dump(manifest, temporary, ensure_ascii=False, indent=2)
        temporary.write("\n")
        temporary.close()
        os.replace(temporary.name, path)
    except BaseException:
        temporary.close()
        os.unlink(temporary.name)
        raise
    return path


def manifest_path(output_dir, lang="en") -> Path:
    """Where one run's manifest lands: vo/manifest-en.json by default (English),
    vo/manifest.json for `--lang el`. One run writes one manifest, under the name
    of the language it narrated."""
    return Path(output_dir) / f"manifest{lang_suffix(lang)}.json"


def load_engine(model_path: Path, voices_path: Path):
    from kokoro_onnx import Kokoro

    return Kokoro(str(model_path), str(voices_path))


def _require_asset(path: Path, label: str) -> Path:
    resolved = path.resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"{label} file not found: {resolved}")
    return resolved


def main(argv=None, engine_factory=load_engine, host=None) -> int:
    parser = argparse.ArgumentParser(description="Synthesize English narration with local Kokoro ONNX.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--lang", choices=["el", "en"], default="en",
                        help="language variant to narrate: English is the default "
                             "(writes vo/manifest-en.json); el writes the Greek vo/manifest.json")
    parser.add_argument("--model", type=Path, help="Kokoro weights; needed unless every line is an ElevenLabs voice")
    parser.add_argument("--voices", type=Path, help="Kokoro voices; needed unless every line is an ElevenLabs voice")
    args = parser.parse_args(argv)

    # An episode spoken entirely by ElevenLabs never touches Kokoro, so it is not made to install,
    # download or load it. Anything else (a local voice, or a request this peek cannot read) takes
    # the full path below, preflight first.
    local = not cloud_only(_peek_request(args.input))

    # A 96-utterance batch is long enough to be worth refusing to start on a machine that cannot
    # finish it. The weights are checked for wholeness here, not just existence: `_require_asset`
    # below cannot tell a 325 MB model from a 4 KB stub, and a stub fails an hour in.
    refusal = stage_report(REPO_ROOT, "vo", host=host) if local else None
    if refusal:
        print(f"narrate: {refusal}", file=sys.stderr)
        return REFUSED

    try:
        request = json.loads(args.input.read_text(encoding="utf-8"))
    except OSError as error:
        print(f"narrate: cannot read request: {error}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as error:
        print(f"narrate: request is not valid JSON: {error}", file=sys.stderr)
        return 2
    try:
        validate_request(request)
    except ValueError as error:
        print(f"narrate: invalid request: {error}", file=sys.stderr)
        return 2

    output = args.output.resolve()
    if local:
        try:
            if args.model is None or args.voices is None:
                raise FileNotFoundError("model and voices files are needed for a Kokoro voice (--model, --voices)")
            model = _require_asset(args.model, "model")
            voices = _require_asset(args.voices, "voices")
        except FileNotFoundError as error:
            print(f"narrate: {error}", file=sys.stderr)
            return 3
        for label, path in (("model", model), ("voices", voices)):
            if output in path.parents:
                print(f"narrate: output directory must not contain the {label} asset: {output}", file=sys.stderr)
                return 2

    try:
        if local:
            print(f"narrate: loading engine from {model}", file=sys.stderr)
            engine = engine_factory(model, voices)
        else:
            print("narrate: every line is an ElevenLabs voice; Kokoro is not loaded", file=sys.stderr)
            engine = NoLocalEngine()
        manifest = synthesize(request, output, engine)
    except ValueError as error:
        print(f"narrate: {error}", file=sys.stderr)
        return 2
    except Exception as error:
        print(f"narrate: synthesis failed: {error}", file=sys.stderr)
        return 1

    path = write_manifest(manifest, manifest_path(output, args.lang))
    audio_seconds = manifest["totalSamples"] / manifest["sampleRate"]
    print(
        f"narrate: wrote {len(manifest['utterances'])} utterances, "
        f"{manifest['totalSamples']} samples ({audio_seconds:.3f} s)",
        file=sys.stderr,
    )
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
