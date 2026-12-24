"""ElevenLabs voices for narrate.py: same `create(text, voice, speed)` shape as the Kokoro engine.

A voice written `eleven:<voice_id>` or `eleven:<voice_id>@eleven_v4` (workflow/voices.py) is spoken by
ElevenLabs; anything else stays with local Kokoro. The key is read from the environment
(ELEVENLABS_API_KEY) or from a `.env.local` at the repository root (git-ignored), never from a file
that is committed.

Every synthesis is cached under `<vo>/eleven-cache/<hash>.json` (audio + character alignment), keyed
by voice, model, settings and text: re-running the narration stage costs no credits for lines that
did not change. The character alignment ElevenLabs returns is kept next to each line's wav as
`<id>.align.json`; word_marks.py turns it into exact word and mouth timings.

A model that carries its tone from sentence to sentence reads several lines in one take
(`create_take`), and the take is cut in the pause between two lines.
"""
import base64
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from workflow.voices import MODELS, split_eleven  # noqa: E402

API = "https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format={format}"


def api_key():
    key = os.environ.get("ELEVENLABS_API_KEY")
    if key:
        return key
    env = ROOT / ".env.local"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("ELEVENLABS_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise RuntimeError("ELEVENLABS_API_KEY is not set (environment or .env.local)")


class ElevenEngine:
    def __init__(self, cache_dir, fetch=None, opener=None, sleep=time.sleep, sample_rate=24000):
        """`sample_rate` is what the caller gets back; an MP3 answer is decoded to it."""
        self.sample_rate = sample_rate
        self.cache = Path(cache_dir)
        self.fetch = fetch or self._fetch
        self.open = opener or urllib.request.urlopen
        self.sleep = sleep
        self.last_alignment = None

    def _fetch(self, voice_id, body):
        """One synthesis. A busy or failing server (429, 5xx) or a dropped connection is retried
        with a growing wait: a long episode is dozens of calls, and one hiccup used to stop the
        whole narration stage. Any other refusal (a bad key, a voice that does not exist, no
        credits) is not retried and is reported with ElevenLabs' own explanation."""
        data = json.dumps(body).encode("utf-8")
        headers = {"xi-api-key": api_key(), "Content-Type": "application/json"}
        for attempt in range(len(RETRY_WAITS) + 1):
            url = API.format(voice=voice_id, format=MODELS[body["model_id"]]["format"])
            req = urllib.request.Request(url, data=data, headers=headers)
            try:
                with self.open(req, timeout=120) as r:
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                detail = _error_detail(exc)
                if exc.code not in RETRY_STATUS or attempt == len(RETRY_WAITS):
                    raise RuntimeError(f"ElevenLabs refused the line (HTTP {exc.code}): {detail}") from None
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                if attempt == len(RETRY_WAITS):
                    raise RuntimeError(f"ElevenLabs could not be reached: {exc}") from None
            self.sleep(RETRY_WAITS[attempt])

    def create(self, text, voice, speed=1.0):
        pcm, alignment = self._speak(text, voice, speed)
        pcm, self.last_alignment = tighten(pcm, alignment, self.sample_rate)
        return pcm, self.sample_rate

    def create_take(self, lines, voice):
        """Several lines read in one go: [(pcm, alignment)], one per line. The pause the voice left
        between two lines is kept, up to TAKE_EDGE on each side."""
        text = " ".join(lines)
        pcm, alignment = self._speak(text, voice)
        if not alignment:
            raise RuntimeError("ElevenLabs returned no timing for a take, so it cannot be cut into lines")
        last = len(lines) - 1
        return [tighten(part, times, self.sample_rate,
                        edge=(EDGE[0] if i == 0 else TAKE_EDGE, EDGE[1] if i == last else TAKE_EDGE))
                for i, (part, times) in enumerate(split_take(pcm, alignment, lines, self.sample_rate))]

    def _speak(self, text, voice, speed=1.0):
        """(pcm, alignment) as the voice read it, from the cache or bought once."""
        voice_id, model = split_eleven(voice)
        spec = MODELS[model]
        body = {"text": text, "model_id": model}
        if spec["settings"]:             # a model without settings here keeps the voice's own
            body["voice_settings"] = dict(spec["settings"])
        if speed != 1.0:                 # ElevenLabs honours 0.7-1.2; 1.0 stays out so old caches still hit
            if not spec["speed"]:
                raise ValueError(f"{model} has no speed setting; pace it with the script or a [slowly] direction")
            body["voice_settings"]["speed"] = min(1.2, max(0.7, float(speed)))
        h = hashlib.sha1(json.dumps([voice_id, body], sort_keys=True).encode("utf-8")).hexdigest()[:20]
        path = self.cache / f"{h}.json"
        data = None
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                data["audio_base64"]
            except (ValueError, KeyError, TypeError):
                data = None          # a damaged cache entry from an older run: fetch the line again
        if data is None:
            data = self.fetch(voice_id, body)
            self.cache.mkdir(parents=True, exist_ok=True)
            # written whole or not at all: a half-written cache file (a crash, a full disk) would
            # otherwise fail every later run on its JSON instead of fetching the line again
            partial = path.with_name(f"{path.name}.{os.getpid()}.tmp")
            partial.write_text(json.dumps(data), encoding="utf-8")
            os.replace(partial, path)
        pcm, alignment = decode(base64.b64decode(data["audio_base64"]), spec, self.sample_rate), data.get("alignment")
        if alignment and spec["late_words"]:
            alignment = settle(pcm, alignment, self.sample_rate)
        return pcm, alignment


def decode(raw, spec, rate):
    """Mono float32 samples of an answer at `rate`."""
    if spec["format"].startswith("pcm_"):
        if spec["rate"] != rate:
            raise ValueError(f"the answer is {spec['rate']} Hz PCM, {rate} Hz was asked for")
    else:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"],
                             input=raw, capture_output=True, check=True).stdout
    return numpy.frombuffer(raw, dtype="<i2").astype(numpy.float32) / 32767.0


def silences(pcm, rate, shortest):
    """[(start, end)] in seconds of the silences of at least `shortest` that have sound after them."""
    hop = max(1, int(rate * 0.005))
    n = len(pcm) // hop
    level = 10 * numpy.log10((pcm[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    edges = numpy.flatnonzero(numpy.diff(numpy.concatenate([[False], level < SILENT_DB, [False]]).astype(int)))
    return [(a * hop / rate, b * hop / rate) for a, b in zip(edges[::2], edges[1::2])
            if (b - a) * hop / rate >= shortest and b < n]


def settle(pcm, alignment, rate):
    """The timing with every word that follows a pause moved to where the sound comes back. eleven_v4
    places most of those words within 0.05 s and some 0.1 to 0.3 s late (31 pauses measured)."""
    chars, starts = alignment["characters"], list(alignment["character_start_times_seconds"])
    ends = [min(t, len(pcm) / rate) for t in alignment["character_end_times_seconds"]]
    words = [i for i, c in enumerate(chars) if not c.isspace() and (i == 0 or chars[i - 1].isspace())]
    for begin, back in silences(pcm, rate, WORD_GAP):
        i = next((i for i in words if starts[i] > begin), None)
        if i is not None and back < starts[i] <= back + LATE_MAX:
            starts[i] = round(back, 3)
    return dict(alignment, character_start_times_seconds=starts, character_end_times_seconds=ends)


def split_take(pcm, alignment, lines, rate):
    """[(pcm, alignment)] per line of a take, cut in the middle of the pause between two lines."""
    chars = alignment["characters"]
    starts, ends = alignment["character_start_times_seconds"], alignment["character_end_times_seconds"]
    said, spans, at = "".join(chars), [], 0
    if len(said) != len(chars):
        raise RuntimeError("the take's timing does not have one entry per character")
    for line in lines:
        i = said.find(line, at)
        if i < 0:
            raise RuntimeError(f"the take's timing does not contain the line {line!r}")
        spans.append((i, i + len(line)))
        at = i + len(line)
    quiet = silences(pcm, rate, 0.03)
    cuts = [0]
    for (first, end), (begin, _) in zip(spans, spans[1:]):
        letter = next((i for i in range(end - 1, first, -1) if chars[i].isalnum()), end - 1)
        a, b = starts[letter], max(starts[begin], starts[letter])
        between = [(min(y, b) - max(x, a), max(x, a), min(y, b)) for x, y in quiet if x < b and y > a]
        _, x, y = max(between, default=(0, ends[letter], b))
        cuts.append(int((x + y) / 2 * rate))
    cuts.append(len(pcm))
    out = []
    for (i, j), a, b in zip(spans, cuts, cuts[1:]):
        inside = lambda t: round(min(max(0.0, t - a / rate), (b - a) / rate), 3)
        out.append((pcm[a:b], {"characters": chars[i:j],
                               "character_start_times_seconds": [inside(t) for t in starts[i:j]],
                               "character_end_times_seconds": [inside(t) for t in ends[i:j]]}))
    return out


RETRY_STATUS = {429, 500, 502, 503, 504}
RETRY_WAITS = (2, 5, 15, 30)   # s before each retry


def _error_detail(exc):
    """ElevenLabs' own sentence for a refusal ({"detail": {"message": ...}}), else the HTTP reason."""
    try:
        body = json.loads(exc.read().decode("utf-8", "replace"))
        detail = body.get("detail", body)
        if isinstance(detail, dict):
            detail = detail.get("message") or detail.get("status") or json.dumps(detail)
        return str(detail)[:300]
    except Exception:
        return str(exc.reason)


MAX_PAUSE = 0.4    # s: a longer silence inside a line is cut down to this (v3 drags its [pause]s)
EDGE = (0.05, 0.12)  # s kept before the first and after the last sound
TAKE_EDGE = 0.3      # s of the voice's own pause kept on each side of a cut inside a take
SILENT_DB = -45.0
WORD_GAP = 0.12      # s: a silence this long is a pause between words, not a stop inside one
LATE_MAX = 0.35      # s a word may be late and still be the one that follows the pause


def tighten(pcm, alignment, rate, max_pause=MAX_PAUSE, edge=EDGE):
    """Shorten long silences and trim the edges; the character alignment is moved to match, so word and
    mouth marks stay exact. Returns (pcm, alignment)."""
    hop = int(rate * 0.01)
    n = len(pcm) // hop
    if n < 3:
        return pcm, alignment
    rms = numpy.sqrt(numpy.mean(pcm[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    loud = 20 * numpy.log10(rms) > SILENT_DB
    if not loud.any():
        return pcm, alignment
    first, last = int(numpy.argmax(loud)), int(n - 1 - numpy.argmax(loud[::-1]))
    cuts = []                                  # (start_s, end_s) of audio removed
    lead = first * hop / rate - edge[0]
    if lead > 0:
        cuts.append((0.0, lead))
    i = first
    while i <= last:
        if not loud[i]:
            j = i
            while j <= last and not loud[j]:
                j += 1
            gap = (j - i) * hop / rate
            if gap > max_pause:
                mid = (i * hop / rate + j * hop / rate) / 2
                cuts.append((mid - (gap - max_pause) / 2, mid + (gap - max_pause) / 2))
            i = j
        else:
            i += 1
    tail = (last + 1) * hop / rate + edge[1]
    total = len(pcm) / rate
    if tail < total:
        cuts.append((tail, total))
    if not cuts:
        return pcm, alignment
    keep, at = [], 0
    for a, b in cuts:
        keep.append(pcm[at:int(a * rate)])
        at = int(b * rate)
    keep.append(pcm[at:])
    out = numpy.concatenate(keep)

    def move(t):
        shift = 0.0
        for a, b in cuts:
            if t >= b:
                shift += b - a
            elif t > a:
                shift += t - a
        return round(max(0.0, t - shift), 3)

    if alignment:
        alignment = dict(alignment,
                         character_start_times_seconds=[move(t) for t in alignment["character_start_times_seconds"]],
                         character_end_times_seconds=[move(t) for t in alignment["character_end_times_seconds"]])
    return out, alignment


def word_marks(text, alignment):
    """[(word, start, end)] for `text.split()` from ElevenLabs' character alignment."""
    chars = alignment["characters"]
    starts, ends = alignment["character_start_times_seconds"], alignment["character_end_times_seconds"]
    said = "".join(chars)
    out, pos = [], 0
    for w in text.split():
        i = said.find(w, pos)
        if i < 0:
            i = pos
        if not chars:
            break
        i = min(i, len(chars) - 1)  # more words than the alignment placed: the rest sit at the end
        j = max(i, min(len(chars), i + len(w)) - 1)
        out.append((w, round(starts[i], 3), round(max(ends[j], starts[i] + 0.02), 3)))
        pos = j + 1
    return out


def phones(alignment):
    """[(letter, start, end)]: letters stand in for phonemes (lip_sync maps m/b/p to closed, a to open).
    A [direction] is not spoken, so its characters are left out."""
    out, inside = [], False
    for c, a, b in zip(alignment["characters"], alignment["character_start_times_seconds"],
                       alignment["character_end_times_seconds"]):
        if c == "[":
            inside = True
        if not inside:
            out.append((c.lower(), round(a, 3), round(b, 3)))
        if c == "]":
            inside = False
    return out
