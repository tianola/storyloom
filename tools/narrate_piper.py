"""Local Greek narration for an episode, compatible with the standard VO manifest.

Usage:
    .venv-greek-tts/Scripts/python.exe tools/narrate_piper.py --episode work/canada-ai-cyber

The model is Piper's el_GR-rapunzelina-medium voice. It runs locally and emits one WAV per
utterance plus vo/manifest.json, so the existing captions, assembly and QC stages can consume it.
"""
import argparse
import json
import wave
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "models/piper/el_GR-rapunzelina-medium/el_GR-rapunzelina-medium.onnx"
CONFIG = MODEL.with_suffix(MODEL.suffix + ".json")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--episode", type=Path, required=True)
    args = ap.parse_args()
    episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
    request_path = episode / "script/narration-request.json"
    request = json.loads(request_path.read_text(encoding="utf-8"))
    utterances = request.get("utterances")
    if not isinstance(utterances, list) or not utterances:
        raise SystemExit("narration request has no utterances")
    if not MODEL.is_file() or not CONFIG.is_file():
        raise SystemExit(f"Piper voice files missing: {MODEL}")

    from piper import PiperVoice
    from piper.config import SynthesisConfig

    voice = PiperVoice.load(MODEL, CONFIG)
    synthesis = SynthesisConfig(length_scale=1.21)
    output = episode / "vo"
    output.mkdir(parents=True, exist_ok=True)
    entries = []
    cursor = 0
    sample_rate = voice.config.sample_rate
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

    manifest = {"sampleRate": sample_rate, "voice": "el_GR-rapunzelina-medium",
                "utterances": entries, "totalSamples": cursor}
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                            encoding="utf-8")
    print(f"wrote {len(entries)} utterances, {cursor / sample_rate:.2f}s -> {output / 'manifest.json'}")


if __name__ == "__main__":
    main()
