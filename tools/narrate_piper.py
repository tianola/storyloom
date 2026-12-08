"""Local narration for an episode, compatible with the standard VO manifest.

Usage:
    .venv-greek-tts/Scripts/python.exe tools/narrate_piper.py --episode work/canada-ai-cyber
    .venv-greek-tts/Scripts/python.exe tools/narrate_piper.py --episode work/canada-ai-cyber --lang en

The voice comes from workflow/language.json: el -> el_GR-rapunzelina-medium, en ->
en_US-lessac-medium (both free Piper voices, run locally). One WAV per utterance plus
vo/manifest.json, so the existing captions, assembly and QC stages can consume it. With
--lang en the request is script/narration-request-en.json, the WAVs are u001-en.wav ... and
the manifest is vo/manifest-en.json; no Greek file is touched. The model files live on the
PC (models/ is git-ignored); a missing model fails here with the install command, it never
falls back to another language's voice.
"""
import argparse
import json
import sys
import wave
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def load_language():
    path = ROOT / "workflow" / "language.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def model_paths(lang):
    """(voice name, model .onnx, model .onnx.json) for --lang, from workflow/language.json."""
    voices = load_language().get("voices", {})
    entry = voices.get(lang)
    if not entry:
        raise SystemExit(f"workflow/language.json has no voice for --lang {lang}")
    model = ROOT / entry["model_dir"] / (entry["name"] + ".onnx")
    return entry["name"], model, model.with_suffix(model.suffix + ".json")


def voice_for(lang):
    """(voice name, model .onnx, model .onnx.json) for --lang, or a fatal error naming the fix."""
    name, model, config = model_paths(lang)
    if not model.is_file() or not config.is_file():
        install = load_language()["voices"][lang].get("install") or \
            f"install the {name} Piper voice under {load_language()['voices'][lang]['model_dir']}"
        raise SystemExit(f"Piper voice files missing: {model}\n{install}")
    return name, model, config


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--lang", choices=["el", "en"], default="en",
                    help="language variant to synthesise (default en)")
    args = ap.parse_args(argv)
    episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
    suffix = "-en" if args.lang == "en" else ""
    voice_name, model, config = voice_for(args.lang)
    request_path = episode / f"script/narration-request{suffix}.json"
    if not request_path.exists():
        raise SystemExit(f"{request_path} is missing; regenerate it from script/narration{suffix}.md "
                         "(tools/make_episode.py writes it when the narration stage runs)")
    request = json.loads(request_path.read_text(encoding="utf-8"))
    utterances = request.get("utterances")
    if not isinstance(utterances, list) or not utterances:
        raise SystemExit("narration request has no utterances")
    if request.get("voice") != voice_name:
        raise SystemExit(f"{request_path} says voice {request.get('voice')!r}, but --lang {args.lang} "
                         f"uses {voice_name!r}: regenerate the request instead of synthesising with "
                         "the wrong voice")

    from piper import PiperVoice
    from piper.config import SynthesisConfig

    voice = PiperVoice.load(model, config)
    synthesis = SynthesisConfig(length_scale=1.21)
    output = episode / "vo"
    output.mkdir(parents=True, exist_ok=True)
    entries = []
    cursor = 0
    sample_rate = voice.config.sample_rate
    expected_rate = load_language()["voices"][args.lang]["sample_rate"]
    if sample_rate != expected_rate:
        raise SystemExit(f"{voice_name} reports sample rate {sample_rate}, but workflow/language.json "
                         f"expects {expected_rate}: fix the config")
    for item in utterances:
        uid, text, filename = item["id"], item["text"], item.get("file", f"{item['id']}.wav")
        target = output / filename
        with wave.open(str(target), "wb") as wav_file:
            voice.synthesize_wav(text, wav_file, syn_config=synthesis)
        with wave.open(str(target), "rb") as wav_file:
            if wav_file.getframerate() != sample_rate or wav_file.getnchannels() != 1:
                raise SystemExit(f"unexpected WAV format in {target}")
            count = wav_file.getnframes()
        entries.append({"id": uid, "file": filename, "text": text, "samples": count,
                        "startSample": cursor, "endSample": cursor + count})
        cursor += count
        print(f"{uid}: {count / sample_rate:.2f}s")

    manifest = {"sampleRate": sample_rate, "voice": voice_name,
                "utterances": entries, "totalSamples": cursor}
    manifest_path = output / f"manifest{suffix}.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(entries)} utterances, {cursor / sample_rate:.2f}s -> {manifest_path}")


if __name__ == "__main__":
    main()
