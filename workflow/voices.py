"""Voice names, in one place for the voice adapters, the script gate and the builders.

    af_heart                                   a local Kokoro voice (English)
    eleven:<voice_id>                          ElevenLabs, eleven_v3 (what older episodes were cast with)
    eleven:<voice_id>@eleven_v4                ElevenLabs, the named model

The model is part of the name, so a cast file, a request, a cache entry and a manifest always say which
model spoke, and a new default never re-buys the lines of an episode that is already recorded.
"""
import re
from pathlib import Path

from workflow.config import style_contract

ROOT = Path(__file__).resolve().parents[1]

ELEVEN = r"eleven:[A-Za-z0-9]{16,32}(?:@eleven_[a-z0-9_]{1,24})?"
ENGLISH_VOICE = re.compile(r"[ab][fm]_[a-z0-9_]{1,31}|" + ELEVEN)
DEFAULT_MODEL = "eleven_v3"
KOKORO_RATE = 24000

# What the Starter plan returns best for each model, and what the model takes. eleven_v3 stays on the
# 24 kHz PCM its episodes were recorded with. MP3 at 44.1 kHz keeps the breath and the s sounds above
# 12 kHz that 24 kHz cannot hold; it is decoded to `rate`. `late_words`: eleven.settle corrects the timing.
MODELS = {
    "eleven_v3": {"format": "pcm_24000", "rate": 24000, "speed": True, "settings": {"stability": 0.5}, "takes": False,
                  "late_words": False},
    "eleven_v4": {"format": "mp3_44100_128", "rate": 48000, "speed": False, "settings": None, "takes": True,
                  "late_words": True},
}


def is_eleven(voice):
    return str(voice or "").startswith("eleven:")


def split_eleven(voice):
    """(voice_id, model) of an `eleven:` voice."""
    voice_id, _, model = voice.split(":", 1)[1].partition("@")
    model = model or DEFAULT_MODEL
    if model not in MODELS:
        raise ValueError(f"unknown ElevenLabs model {model!r} in {voice!r}; known: {', '.join(MODELS)}")
    return voice_id, model


def rate_of(voice):
    """Samples per second a voice is recorded at."""
    return MODELS[split_eleven(voice)[1]]["rate"] if is_eleven(voice) else KOKORO_RATE


def speaks_in_takes(voice):
    """True when several lines may be read in one go and cut apart afterwards."""
    return is_eleven(voice) and MODELS[split_eleven(voice)[1]]["takes"]


def house_voice(root=ROOT):
    """The narrator of a new long-form episode in English, from workflow/style.json."""
    return style_contract(root)["voice"]["voice"]
