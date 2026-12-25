"""Script gate: is the narration worth synthesising and rendering?

    python tools/qc_script.py --episode work/jensen-huang
    python tools/qc_script.py --episode work/canada-ai-cyber --lang en

Reads `<episode>/script/narration.md` (one utterance per non-empty line, ids u001, u002, ...) and
optionally:
  script/chapters.json   {"chapters": [{"title": "...", "from": "u001"}, ...]}
  script/claims.json     {"u005": ["c3", "c4"], "u001": "framing", ...}
  research/sources.md    the evidence table; a claim id counts only as a row whose status is verified

`--lang` selects the language variant (default: detect from the script; English is preferred
when the episode has `narration-en.md`): the English run reads `narration-en.md`,
`chapters-en.json` and `story-en.json` instead, measures the story with the English word lists in
`workflow/language.json`, and checks the English voice, manifest and captions alongside the
script. The Greek run is unchanged in what it reads, except that the story metrics now use the
Greek word lists (turn words, number words, the Greek question mark) instead of the English
ones, which used to score every Greek script as 0 turns and 0 questions. The report is written
to `<episode>/qc/script-qc.json` (`script-qc-en.json` for `--lang en`).

Every bound comes from the `script` block of workflow/style.json. Findings are `error` (exit 1) or
`warn`. A line is sourced when it cites at least one verified claim id, or is declared `"framing"`
(hook, transition or closing line that asserts nothing checkable). A line that touches a sensitive
subject must cite a claim even if it would otherwise be framing.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tools/edit.cutlist, like sound_design

from speech_numbers import find_digits, spell_number  # noqa: E402
from storyloom import spoken  # noqa: E402
from workflow.voices import ENGLISH_VOICE, rate_of  # noqa: E402

SYMBOLS = re.compile(r"[$%&@#=+*/<>~^]|\d")
MODEL_NAME = re.compile(r"\b[A-Z]{1,6}\d+[A-Za-z]*\b")
ABBREVIATION = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|St|vs|etc|approx)\.", re.I)


def load_contract():
    return json.loads((ROOT / "workflow" / "style.json").read_text(encoding="utf-8"))


def load_language():
    """workflow/language.json: per-language voices, rates and the word lists the gates measure."""
    path = ROOT / "workflow" / "language.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


LANGUAGE = None


def language_config():
    global LANGUAGE
    if LANGUAGE is None:
        LANGUAGE = load_language()
    return LANGUAGE


def lang_value(key, lang, default=None):
    """language.json[key][lang], or `default` when the file or the language has no entry."""
    return language_config().get(key, {}).get(lang, default)


def sentence_re(lang):
    """Split after a sentence end. Greek ends a question with ";" (U+003B, as this repo's scripts
    write it) or ";" (U+037E); the old [.!?] pattern merged the question into the next sentence,
    so every Greek script scored 0 questions a minute and its sentences measured too long."""
    terminators = lang_value("sentence_terminators", lang, ".!?") or ".!?"
    return re.compile(r"(?<=[%s])\s+" % re.escape(terminators))


def number_re(lang):
    """A sentence 'carries a number' when it has digits or a number word in its own language.
    The old pattern only knew English number words, so a Greek line saying 'εκατόν είκοσι πέντε
    χιλιάδες' counted as carrying no number at all."""
    words = lang_value("number_words", lang) or []
    if not words:
        words = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
                 "eleven", "twelve", "twenty", "thirty", "forty", "fifty", "sixty", "seventy",
                 "eighty", "ninety", "hundred", "thousand", "million", "billion", "trillion",
                 "percent", "half", "third", "quarter", "dozens?"]
    return re.compile(r"\b(\d[\d,.]*|" + "|".join(re.escape(w) for w in words) + r")\b", re.I)


def turn_re(lang, story_rule):
    """Turn words in the script's language; the house list in style.json is English."""
    words = lang_value("turn_words", lang) or story_rule["turn_words"]
    return re.compile(r"\b(" + "|".join(re.escape(w) for w in words) + r")\b", re.I)


def is_question(sentence, lang):
    """True when a sentence ends on a question mark of its language."""
    marks = lang_value("question_marks", lang, ["?"]) or ["?"]
    return sentence.strip().endswith(tuple(marks))


SPEAKER_TAG = re.compile(r"^\[([a-z][a-z0-9-]{0,31})(?::(thought))?\]\s+")
DIRECTION = re.compile(r"\{([^{}]{1,60})\}\s*")
NARRATOR = "narrator"


def read_lines(episode, lang="en"):
    """{uid: {"speaker", "mode", "text", "directed"}}. A line may open with `[name]` (that character
    speaks on screen) or `[name:thought]` (inner voice); an untagged line is the narrator's.
    `{softly}`, `{desperate}` ... anywhere in a line are directions for an expressive voice: they are
    not spoken words, so `text` drops them and `directed` keeps them (as `[softly]`, the form
    ElevenLabs v3 reads). `--lang en` reads `script/narration-en.md`."""
    name = "narration-en.md" if lang == "en" else "narration.md"
    lines = (Path(episode) / "script" / name).read_text(encoding="utf-8").splitlines()
    out = {}
    for i, raw in enumerate([l for l in lines if l.strip()], 1):
        text = raw.strip()
        tag = SPEAKER_TAG.match(text)
        speaker, mode = (tag.group(1), tag.group(2) or "say") if tag else (NARRATOR, "say")
        body = text[tag.end():].strip() if tag else text
        out[f"u{i:03d}"] = {"speaker": speaker, "mode": mode, "text": DIRECTION.sub("", body).strip(),
                            "directed": DIRECTION.sub(lambda m: f"[{m.group(1).strip()}] ", body).strip()}
    return out


def read_script(episode, lang="en"):
    """{uid: spoken text}, speaker tags removed (every measure counts only the words heard)."""
    return {uid: line["text"] for uid, line in read_lines(episode, lang).items()}


def script_file(episode, name, lang="en"):
    """`script/<name>` for Greek, `script/<name>-en` for English (claims.json is shared)."""
    stem, dot, ext = name.partition(".")
    return Path(episode) / "script" / (f"{stem}-en.{ext}" if lang == "en" and dot else name)


def read_cast(episode):
    path = Path(episode) / "script" / "cast.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}




def check_cast(lines, cast, dramatisation, verified, add):
    """Characters who speak: each speaker is cast with an English voice, and every line put in a real
    person's mouth says what it rests on (verified claims) and that its words are imagined."""
    for name, entry in cast.items():
        if not isinstance(entry, dict) or not ENGLISH_VOICE.fullmatch(str(entry.get("voice", ""))):
            add("error", "cast", None, f"cast.json: {name} needs an English Kokoro voice (af_/am_/bf_/bm_) or eleven:<voice_id>[@<model>]")
    for uid, line in lines.items():
        who = line["speaker"]
        if who == NARRATOR:
            continue
        if who not in cast:
            add("error", "cast", uid, f"speaker {who!r} is not in script/cast.json")
            continue
        d = dramatisation.get(uid)
        if not isinstance(d, dict) or not str(d.get("note", "")).strip():
            add("error", "dramatisation", uid, f"{who} speaks; script/dramatisation.json must say what is imagined "
                "(note) and what it rests on (basis)")
            continue
        basis = d.get("basis") or []
        unbacked = [c for c in basis if c not in verified]
        if not basis or unbacked:
            add("error", "dramatisation", uid, "a dramatised line must rest on verified claims; "
                + (f"not verified: {unbacked}" if unbacked else "basis is empty"))


def verified_claims(episode):
    """Claim ids of rows in research/sources.md whose verification status says verified."""
    path = Path(episode) / "research" / "sources.md"
    ids = set()
    if not path.exists():
        return ids
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 8 and cells[0] and not set(cells[0]) <= set("-: ") and cells[0] != "Claim ID":
            if cells[7].lower().startswith("verified") and cells[2].startswith("http"):
                ids.add(cells[0])
    return ids


def spoken_seconds(text, wps):
    return len(text.split()) / wps


def episode_target(episode, cfg):
    """The run time the episode's owner authorized, or None for the house target.

    The house target lives in `workflow/style.json`; an episode may carry its own [min, max] in
    `episode.json` under the key the contract names. The key is contract data rather than a literal
    here, so an episode cannot opt into a target the house style does not know about.
    """
    key = cfg.get("episode_duration_target_key")
    path = Path(episode) / "episode.json"
    if not key or not path.is_file():
        return None
    target = json.loads(path.read_text(encoding="utf-8")).get(key)
    if target is None:
        return None
    if (not isinstance(target, list) or len(target) != 2
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in target)):
        raise ValueError(f"{path}: {key} must be [min, max] seconds, got {target!r}")
    low, high = float(target[0]), float(target[1])
    if not 0 < low <= high:
        raise ValueError(f"{path}: {key} must satisfy 0 < min <= max, got {target!r}")
    return low, high


def story_shape(script, cfg, lang="en"):
    """Measured the same way the reference films were: numbers, turns and questions per sentence/minute."""
    rule = cfg["story"]
    turn = turn_re(lang, rule)
    number = number_re(lang)
    wps = lang_value("words_per_second", lang) or cfg["words_per_second"]
    sentences = [(uid, s) for uid, text in script.items() for s in sentence_re(lang).split(text) if s.strip()]
    minutes = sum(len(t.split()) for t in script.values()) / wps / 60 or 1.0
    numeric = [bool(number.search(s)) for _, s in sentences]
    run, best, best_at, start = 0, 0, None, None
    for (uid, _), n in zip(sentences, numeric):
        if n:
            start = uid if run == 0 else start
            run += 1
            if run > best:
                best, best_at = run, start
        else:
            run = 0
    text = " ".join(script.values())
    return {"numeric_share": round(sum(numeric) / max(1, len(sentences)), 3), "numeric_run": best,
            "numeric_run_from": best_at, "turns_per_minute": round(len(turn.findall(text)) / minutes, 2),
            "questions_per_minute": round(sum(is_question(s, lang) for _, s in sentences) / minutes, 2)}


# Novelty and stakes, as warnings only, per beat of attention (one beat is one unit of
# attention; chapters are the fallback when an episode has no shots.json yet).
# The technique comes from the Instagram review (quinn.tests.ai, many.talks.biz): a boring topic
# feels new through a new reveal, a contrast against what the viewer believes, urgency and
# proof; a beat holds through stakes (character, risk, urgency), a big question and a head fake
# (the plausible guess, then the turn that breaks it). These are heuristics over the words on
# the page, in English and in Greek, and they never fail the gate: a warning says a beat
# reads flat, not that it is wrong. Documentary truth comes first, so nothing here rewards
# hype: a reveal has to be in the text, and a shocking claim still needs its verified source.
# Greek signals: an announcement or a confirmation ("ανακοίνωσε", "επιβεβαίωσε") is proof
# from a real source, a breach or an attack ("παραβίαση", "επίθεση") is risk, and the citizens
# ("πολίτες") are the character at stake when nobody is named.
# English signals are the direct translations of the Greek ones, so the gate is as sensitive
# in English as in Greek: an announcement or a confirmation is proof, a breach or an attack
# is risk, citizens are the character at stake, and "before" is urgency exactly as "πριν" is.
# Without them the English narration of canada-ai-cyber scored 9 staked beats against the
# Greek 17 — the same film, the same beats, only the word lists were thinner.
NOVELTY_SIGNALS = {
    "new reveal": ["new", "first", "never before", "revealed", "discovered", "hidden",
                   "νέο", "νέα", "νέος", "νέας", "νέων", "καινούργιο", "καινούργια",
                   "πρώτη φορά", "αποκαλύπτει", "ανακάλυψε", "κρυφό", "άγνωστο"],
    "contrast vs viewer belief": ["but", "however", "yet", "instead", "wrong", "actually",
                                  "αλλά", "όμως", "ωστόσο", "αντίθετα", "αντίστροφα"],
    "urgency": ["now", "urgent", "running out", "too late", "before",
                "τώρα", "άμεσα", "επείγον", "πριν"],
    "proof": ["measured", "counted", "record shows", "announced", "announcement", "confirmed",
              "confirm", "warns", "warned", "warning",
              "μετρήθηκε", "μετρήσαμε", "μέτρηση", "στοιχεία",
              "αποδεικνύει", "έδειξε", "επιβεβαίωσε", "επιβεβαιώθηκε", "επιβεβαιώνουν", "επιβεβαίωση",
              "ανακοίνωσε", "ανακοίνωση", "προειδοποιεί", "προειδοποίησε", "προειδοποίηση",
              "μετρήσουμε", "μετρήσει"],
}
STAKES_SIGNALS = {
    "character": ["we ", "our ", "citizens", "citizen",
                  "εμείς", "μας", "εμάς", "πολίτες", "πολίτης", "πολίτη"],
    "risk": ["risk", "danger", "fail", "lose", "lost", "cost",
             "breach", "breached", "attack", "attacks", "attacked", "attacker", "attackers",
             "intruder", "intruders", "vulnerability", "vulnerabilities", "vulnerable",
             "weakness", "weaknesses", "gap", "gaps",
             "κίνδυνος", "κινδυνεύει",
             "αποτυχία", "χάνω", "χάνει", "κόστος", "παραβίαση", "παραβιάστηκε", "παραβιάστηκαν",
             "επίθεση", "επίθεσης", "εισβολέας", "εισβολείς", "εισβολέα", "ευπάθεια", "ευπάθειες",
             "ευάλωτο", "ευάλωτη", "κενό", "κενά"],
    "urgency": NOVELTY_SIGNALS["urgency"],
}
QUESTION_WORDS = ["why", "how", "what", "γιατί", "πώς", "τι"]
BELIEF_WORDS = ["everyone thinks", "seems", "looks like", "assumed", "νομίζουν", "φαίνεται", "μοιάζει"]
TURN_WORDS = ["but", "actually", "turns out", "αλλά", "όμως", "τελικά"]


def _has(text, words):
    """True when any of `words` appears in the lowered text (word boundary for single words)."""
    low = " " + text.lower() + " "
    for w in words:
        if " " in w.strip():
            if w in low:
                return True
        elif re.search(rf"\b{re.escape(w)}\b", low):
            return True
    return False


def chapter_texts(script, chapters):
    """[(first line id, joined text)] for each declared chapter, in film order."""
    ids = list(script)
    starts = [ids.index(c["from"]) for c in chapters if c.get("from") in ids]
    if not starts or starts[0] != 0:
        return []
    bounds = starts + [len(ids)]
    return [(ids[a], " ".join(script[u] for u in ids[a:b])) for a, b in zip(bounds, bounds[1:])]


def _unit_signals(text, people, lang="en"):
    """(missing novelty, missing stakes) for one unit of attention: a chapter or a beat.

    A unit carries novelty when it has at least one of the four signals (a number in the text
    counts as proof), and stakes when it has a character, a risk, urgency, a big question and
    a head fake. The lists are the missing signals, empty when the unit carries them all."""
    missing_novelty = [name for name, words in NOVELTY_SIGNALS.items()
                       if name != "proof" and not _has(text, words)]
    if not _has(text, NOVELTY_SIGNALS["proof"]) and not number_re(lang).search(text):
        missing_novelty.append("proof")
    named = any(p and _has(text, [p.split()[-1].lower()]) for p in people)
    character = _has(text, STAKES_SIGNALS["character"]) or named
    missing_stakes = [name for name, words in STAKES_SIGNALS.items()
                      if name != "character" and not _has(text, words)]
    if not character:
        missing_stakes.insert(0, "character")
    question_marks = lang_value("question_marks", lang, ["?"]) or ["?"]
    asked = any(is_question(sent, lang) for sent in sentence_re(lang).split(text) if sent.strip())
    if not asked and not any(m in text for m in question_marks) and not _has(text, QUESTION_WORDS):
        missing_stakes.append("big question")
    low = text.lower()
    belief_at = min([low.find(w) for w in BELIEF_WORDS if w in low] or [-1])
    turn_after = [low.find(w, belief_at + 1) for w in TURN_WORDS
                  if belief_at >= 0 and low.find(w, belief_at + 1) >= 0]
    if belief_at < 0 or not turn_after:
        missing_stakes.append("head fake")
    return missing_novelty, missing_stakes


def _warn_unit(first, text, people, add, label, unit="beat", strict=True, lang="en"):
    """The novelty and stakes warnings for one unit, named `label` in the message.

    Returns (warned, has_novelty, has_stakes). A chapter (`strict`) warns on any missing
    signal: a chapter is long enough to carry them all, so a gap is a gap. A beat is twenty
    seconds of narration; warning on any missing signal would warn on every beat, which is
    noise, not a gate. A beat warns only when it carries no novelty signal at all, or no
    stakes element at all — a beat with nothing new and nothing at stake is a list of facts,
    and the replan has to answer it in the picture. `has_novelty` / `has_stakes` mean "carries
    them all" for a chapter and "carries at least one signal of that kind" for a beat."""
    missing_novelty, missing_stakes = _unit_signals(text, people, lang)
    if strict:
        novel, staked = not missing_novelty, not missing_stakes
    else:
        novel = len(missing_novelty) < len(NOVELTY_SIGNALS)
        staked = len(missing_stakes) < 5
    count = 0
    if (strict and missing_novelty) or (not strict and not novel):
        add("warn", "novelty", first,
            f"{label} carries no {', '.join(missing_novelty) if missing_novelty else 'novelty signal'}: "
            f"a flat {unit} reads as a list of facts; give the viewer something new, a contrast "
            "with what they believe, a reason it matters now, or proof from a real source")
        count += 1
    if (strict and missing_stakes) or (not strict and not staked):
        add("warn", "stakes", first,
            f"{label} is missing {', '.join(missing_stakes) if missing_stakes else 'every stakes element'}: "
            "stakes are a character, a risk and urgency, a big question in the viewer's mind, "
            "and a head fake (the guess the viewer would make, then the turn that breaks it)")
        count += 1
    return count, novel, staked


def _story_people(story):
    """Actor names the novelty/stakes gates look for: named people and named institutions."""
    out = []
    for person in (story or {}).get("people") or []:
        if person.get("name"):
            out.append(person["name"])
    for inst in (story or {}).get("institutions") or []:
        if inst.get("name"):
            out.append(inst["name"])
    return out


def novelty_warnings(script, chapters, story, add, lang="en"):
    """Per-chapter novelty and stakes warnings. Warnings only: this never adds an error.

    Returns the number of warnings added. Kept for episodes that have chapters but no
    shots.json yet; `check` prefers the per-beat gate below when the shot list exists.
    """
    count = 0
    people = _story_people(story)
    for first, text in chapter_texts(script, chapters):
        count += _warn_unit(first, text, people, add, f"chapter from {first}", "chapter", lang=lang)[0]
    return count


def beat_texts(script, episode, lang="en"):
    """[(beat name, first line id, joined text)] for each 3D beat, in film order.

    The beats come from the cut when the episode has one — the cut is what the film was
    cut to, and a cut-list episode's shots.json is legacy data naming beats the cut no
    longer uses — resolved live from cut[-en].json when no published cut[-en].resolved.json
    exists yet. shots[-en].json is the fallback for episodes cut the old way, and when the
    cut fails to resolve (no voice on disk yet, a broken cut): the gate reads what exists
    rather than failing. The shot table is keyed by utterance ids shared across languages,
    so when the requested language has no table yet the Greek one stands in — an episode
    whose shots were authored once still gates in English. Empty when the episode has
    neither a cut nor a shots table, or no 3D beat: the caller falls back to chapters.
    """
    episode = Path(episode)
    cut = None
    try:
        from workflow.episode import resolved_cut
        cut = resolved_cut(episode, lang)
    except (OSError, ValueError):
        cut = None
    if cut is None:
        try:
            from edit import cutlist
            cut = cutlist.episode_cut(episode, lang)
        except (OSError, ValueError):
            cut = None
    if cut is not None:
        from edit import cutlist
        spans = cutlist.beat_spans(cut)
        out = []
        for name, span in sorted(spans.items(), key=lambda kv: kv[1].get("start", 0.0)):
            uids = [u for u in span.get("lines", []) if u in script]
            if uids:
                out.append((name, uids[0], " ".join(script[u] for u in uids)))
        if out:
            return out
    from workflow.episode import shots_path
    path = shots_path(episode, lang)
    if not path.exists() and lang != "el":
        path = shots_path(episode, "el")
    if not path.exists():
        return []
    shots = json.loads(path.read_text(encoding="utf-8"))
    beats = {}
    for uid, shot in shots.items():
        if shot.get("kind") != "3d":
            continue
        beat = beats.setdefault(shot["name"], [])
        if uid in script:
            beat.append(uid)
    return [(name, uids[0], " ".join(script[u] for u in uids))
            for name, uids in beats.items() if uids]


def beat_novelty_warnings(script, beats, story, add, lang="en"):
    """Per-beat novelty and stakes warnings. Warnings only: this never adds an error.

    Returns (warnings, beats_with_novelty, beats_with_stakes). A beat is one unit of
    attention, so a flat beat is named where it sits instead of hiding inside a chapter
    average: a chapter of five beats can average out fine while one of its beats is a list
    of facts. A beat the narration cannot carry — a signpost beat, a list of three things —
    still warns; the replan answers it in the picture (the chain, the doors), not by
    rewriting recorded narration.
    """
    count, with_novelty, with_stakes = 0, 0, 0
    people = _story_people(story)
    for name, first, text in beats:
        warned, has_novelty, has_stakes = _warn_unit(first, text, people, add, f"beat {name}",
                                                     "beat", strict=False, lang=lang)
        count += warned
        with_novelty += has_novelty
        with_stakes += has_stakes
    return count, with_novelty, with_stakes


def check_story(episode, script, chapters, cfg, add, lang="en", file_lang=None):
    """A film is a story the viewer follows, not a list of facts (`script.story` in style.json)."""
    file_lang = file_lang if file_lang in ("el", "en") else lang
    rule = cfg["story"]
    shape = story_shape(script, cfg, lang)
    if shape["numeric_share"] > rule["numeric_sentence_share_max"]:
        add("error", "story", None, f"{shape['numeric_share']:.0%} of sentences carry a number (reference films: at most "
            f"{rule['numeric_sentence_share_max']:.0%}); keep the numbers that change the story and turn the rest into a picture")
    if shape["numeric_run"] > rule["numeric_run_max"]:
        add("error", "story", shape["numeric_run_from"], f"{shape['numeric_run']} sentences in a row carry a number "
            f"(at most {rule['numeric_run_max']}): that stretch is a spec sheet; break it with what the numbers mean")
    elif shape["numeric_run"] > rule["numeric_run_warn"]:
        add("warn", "story", shape["numeric_run_from"], f"{shape['numeric_run']} numeric sentences in a row")
    if shape["turns_per_minute"] < rule["turns_per_minute_min"]:
        add("error", "story", None, f"the story turns {shape['turns_per_minute']} times a minute (but / problem / turns out ...; "
            f"reference films at least {rule['turns_per_minute_min']}): every step should break the last answer")
    if shape["questions_per_minute"] < rule["questions_per_minute_min"]:
        add("warn", "story", None, f"{shape['questions_per_minute']} questions a minute (reference films at least "
            f"{rule['questions_per_minute_min']}): ask what the viewer is wondering before answering it")

    path = script_file(episode, Path(rule["story_file"]).name, file_lang)
    if not path.exists():
        add("error", "story", None, f"no {path.name}: declare the open question, its payoff, who the viewer "
            f"follows and the real people in the story ({rule['story_file_doc']})")
        return shape
    story = json.loads(path.read_text(encoding="utf-8"))
    ids = list(script)
    wps = lang_value("words_per_second", lang) or cfg["words_per_second"]
    at = {}
    t = 0.0
    for uid in ids:
        at[uid] = t
        t += len(script[uid].split()) / wps
    q = story.get("question")
    if q not in script:
        add("error", "story", None, f"{path.name} 'question' must name the line that opens the film's question")
    elif at[q] > rule["question_by_seconds"]:
        add("error", "story", q, f"the film's question opens at about {at[q]:.0f} s; it has to be open by "
            f"{rule['question_by_seconds']} s, inside the intro viewers decide on")
    p = story.get("payoff")
    if p not in script:
        add("error", "story", None, f"{path.name} 'payoff' must name the line that answers the question")
    elif ids.index(p) < rule["payoff_after_fraction"] * len(ids):
        add("warn", "story", p, "the payoff comes before the last fifth of the film; what keeps the viewer after it?")
    follow = str(story.get("follow", "")).strip()
    if not follow:
        add("error", "story", None, f"{path.name} 'follow' must say who or what the viewer follows through the film")
    elif chapters:
        starts = [ids.index(c["from"]) for c in chapters if c.get("from") in ids] + [len(ids)]
        spans = [ids[a:b] for a, b in zip(starts, starts[1:])]
        hit = sum(any(re.search(rf"\b{re.escape(follow)}\b", script[u], re.I) for u in span) for span in spans)
        if spans and hit / len(spans) < rule["follow_chapter_share_min"]:
            add("error", "story", None, f"'{follow}' appears in {hit} of {len(spans)} chapters; the thing the viewer "
                f"follows has to come back in at least {rule['follow_chapter_share_min']:.0%} of them")
    # Whose decisions move the story: named people, or named institutions (a government, a cyber
    # centre) with the line that names them. The old gate demanded two real people, which an
    # event-driven explainer with no biographical subject can never satisfy honestly; the need
    # behind it is that facts happen to someone, and an institution that acts is someone here.
    # People and institutions count together toward people_min.
    people = story.get("people") or []
    institutions = story.get("institutions") or []
    named = [person for person in people + institutions if person.get("line") in script
             and person.get("name") and person["name"].split()[-1].lower() in script[person["line"]].lower()]
    if len(named) < rule["people_min"]:
        add("error", "story", None, f"{len(named)} real people or institutions named in the story (need "
            f"{rule['people_min']}, each with the line that names them): facts happen to someone; a film "
            "with nobody in it is a presentation")
    check_turn(story, script, ids, rule, add, lang)
    check_hook(Path(episode), story, script, ids, at, rule, add, lang)
    return shape


def check_hook(episode, story, script, ids, at, rule, add, lang="en"):
    """The opening has to grab: declared as a shock, a mystery, a contradiction or stakes, with
    the picture it opens on; no soft opener; a gap (a question or a contrast) opened within
    `hook.gap_by_seconds`; and a shocking fact has to be a sourced one."""
    cfg = rule["hook"]
    hook = story.get("hook") or {}
    first = ids[0]
    if hook.get("kind") not in cfg["kinds"] or not str(hook.get("image", "")).strip():
        add("error", "hook", first, f"story.json needs 'hook': {{'kind': one of {cfg['kinds']}, 'image': what the "
            "first shot shows}}: the first seconds decide whether anyone stays")
    opening = sentence_re(lang).split(script[first])[0].strip()
    soft_openers = lang_value("soft_openers", lang) or cfg["soft_openers"]
    soft = re.compile(r"^(" + "|".join(re.escape(w) for w in soft_openers) + r")\b", re.I)
    if soft.search(opening):
        add("error", "hook", first, f"the film opens with a soft opener ('{soft.search(opening).group(0)}'); open on "
            "the strange thing itself")
    gap_words = lang_value("gap_words", lang) or cfg["gap_words"]
    gap = re.compile(r"\b(" + "|".join(re.escape(w) for w in gap_words) + r")\b", re.I)
    early = [u for u in ids if at[u] <= cfg["gap_by_seconds"]]
    asked = lambda u: any(is_question(s, lang) for s in sentence_re(lang).split(script[u]) if s.strip())
    if not any(asked(u) or gap.search(script[u]) for u in early):
        add("error", "hook", first, f"nothing in the first {cfg['gap_by_seconds']} s opens a gap (a question, or a "
            "contrast such as but / yet / still / nobody): give the viewer something they need closed")
    if hook.get("kind") == "shock":
        claims_path = episode / "script" / "claims.json"
        cited = json.loads(claims_path.read_text(encoding="utf-8")).get(first) if claims_path.exists() else None
        if not isinstance(cited, list) or not cited:
            add("error", "hook", first, "a shocking opening has to be true: the first line cites no verified claim")


def check_turn(story, script, ids, rule, add, lang="en"):
    """The film sets up the guess a viewer would make and later breaks it, instead of handing
    over the answer at the start: `guess` names the line that states the plausible wrong
    explanation, `reversal` the line that overturns it."""
    turn = turn_re(lang, rule)
    g, r = story.get("guess"), story.get("reversal")
    if g not in script or r not in script:
        add("error", "story", None, "story.json needs 'guess' (the line that states the explanation a viewer would "
            "assume) and 'reversal' (the line that breaks it): a film that states its answer up front is a lecture")
        return
    gi, ri = ids.index(g), ids.index(r)
    n = len(ids)
    if gi > rule["guess_by_fraction"] * n:
        add("error", "story", g, f"the guess is set up {gi / n:.0%} into the film; set it up in the first "
            f"{rule['guess_by_fraction']:.0%} so the viewer carries it")
    lo, hi = rule["reversal_window"]
    if ri <= gi:
        add("error", "story", r, "the reversal comes before the guess it is meant to break")
    elif not lo * n <= ri <= hi * n:
        add("error", "story", r, f"the reversal lands {ri / n:.0%} into the film; it belongs between {lo:.0%} and "
            f"{hi:.0%}, after the guess has been believed and with room left to rebuild the real answer")
    if not turn.search(script[r]):
        add("error", "story", r, "the reversal line has no turn in it (but / actually / wrong ...): say plainly "
            "that the guess was wrong")


_OTHER_SCRIPTS = {
    "greek": re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]"),
    "cyrillic": re.compile(r"[\u0400-\u04ff]"),
    "arabic": re.compile(r"[\u0600-\u06ff]"),
    "hebrew": re.compile(r"[\u0590-\u05ff]"),
    "cjk": re.compile(r"[\u4e00-\u9fff]"),
}
_LATIN_WORD = re.compile(r"[A-Za-z][A-Za-z0-9'’]*")


def check_language_consistency(script, chapters, lang, add):
    """One language per line. A Greek letter in the English script is unreadable by the English
    voice, and an unlisted Latin word in the Greek script is usually an English paste that slipped
    through translation. Declared loanwords (AI, NEXCOL, patch in workflow/language.json) are
    allowed in Greek; anything else Latin in a Greek line has to be justified or translated."""
    def scan(text, where):
        if lang == "en":
            for name in ("greek", "cyrillic", "arabic", "hebrew", "cjk"):
                if _OTHER_SCRIPTS[name].search(text):
                    add("error", "language", where, f"line contains {name} text; the English voice "
                        f"cannot read it: \"{text[:70]}...\"")
                    return
        else:
            for name in ("cyrillic", "arabic", "hebrew", "cjk"):
                if _OTHER_SCRIPTS[name].search(text):
                    add("error", "language", where, f"line contains {name} text; the Greek voice "
                        f"cannot read it: \"{text[:70]}...\"")
                    return
            allowed = {w.lower() for w in lang_value("loanwords", lang) or []}
            latin = sorted({w for w in _LATIN_WORD.findall(text) if w.lower() not in allowed})
            if latin:
                add("error", "language", where, f"line mixes Latin words {latin} into the Greek script; "
                    "translate them or declare them loanwords in workflow/language.json")
    for uid, text in script.items():
        scan(text, uid)
    for chapter in chapters:
        scan(str(chapter.get("title", "")), chapter.get("from"))


def _parse_vtt(path):
    """[(start_s, end_s, text)] from a .vtt file, skipping the header and NOTE blocks."""
    cues, cur = [], None
    stamp = re.compile(r"(\d+):(\d+):(\d+)[.,](\d+)")
    def seconds(m):
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("NOTE"):
            cur = None
            continue
        m = re.match(r"(.+?) --> (.+?)$", line)
        if m and stamp.match(m.group(1)):
            cur = [seconds(stamp.match(m.group(1))), seconds(stamp.match(m.group(2))), []]
            cues.append(cur)
        elif cur is not None and line:
            cur[2].append(line)
        elif not line:
            cur = None
    return [(a, b, " ".join(t)) for a, b, t in cues]


def check_language_variant(episode, script, words, seconds, lang, add, file_lang="el"):
    """The voice, manifest and captions for this language, against the script that was just gated.

    The model files live on the PC (models/ is git-ignored), so a missing Piper model is a warning
    with the install command, not an error: the gate must not fail in this VM for a file that was
    never meant to be here. But a manifest or captions file that exists and disagrees with the
    script is an error: that is exactly the stale-output bug (manifest/captions predating the
    latest revision) this gate exists to catch. A missing manifest or captions before synthesis
    is a warning, because the script gate runs before synthesis.

    The expected voice depends on the episode's narration adapter (episode.json): a Piper episode
    is checked against workflow/language.json, a Kokoro episode against its narration request
    (af_heart, 24000 Hz) — demanding the Piper voice of a Kokoro episode would be a false error.
    """
    episode = Path(episode)
    document = json.loads((episode / "episode.json").read_text(encoding="utf-8")) if (episode / "episode.json").is_file() else {}
    adapter = (document.get("narration") or {}).get("adapter", "kokoro")
    suffix = "-en" if file_lang == "en" else ""
    if adapter == "piper":
        voice = lang_value("voices", lang)
        if not voice:
            add("error", "language", None, f"workflow/language.json has no voice for --lang {lang}")
            return
        expected_voice, expected_rate = voice["name"], voice["sample_rate"]
        model = ROOT / voice["model_dir"] / (voice["name"] + ".onnx")
        model_config = model.with_suffix(model.suffix + ".json")
        if not model.is_file() or not model_config.is_file():
            install = voice.get("install") or f"install the {voice['name']} Piper voice under {voice['model_dir']}"
            add("warn", "voice", None, f"voice model for --lang {lang} is not on this machine ({model.name} "
                f"missing): synthesis will fail until it is installed. {install}")
    else:
        request_path = episode / "script" / f"narration-request{suffix}.json"
        request = json.loads(request_path.read_text(encoding="utf-8")) if request_path.exists() else {}
        expected_voice = request.get("voice")
        voices = [u.get("voice") or expected_voice for u in request.get("utterances") or []]
        expected_rate = min((rate_of(v) for v in voices if v), default=24000)
    manifest_path = episode / "vo" / f"manifest{suffix}.json"
    manifest, total = None, None
    if not manifest_path.exists():
        add("warn", "voice", None, f"no vo/manifest{suffix}.json yet: run the narration stage for --lang "
            f"{lang} to synthesise the {lang} narration")
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if expected_voice and manifest.get("voice") != expected_voice:
            add("error", "voice", None, f"vo/manifest{suffix}.json says voice {manifest.get('voice')!r}, but "
                f"the {lang} narration should use {expected_voice!r}: re-synthesise with the configured voice")
        if manifest.get("sampleRate") != expected_rate:
            add("error", "voice", None, f"vo/manifest{suffix}.json sample rate is {manifest.get('sampleRate')}, "
                f"expected {expected_rate}")
        utterances = manifest.get("utterances") or []
        if len(utterances) != len(script):
            add("error", "voice", None, f"vo/manifest{suffix}.json has {len(utterances)} utterances for a "
                f"{len(script)}-line script: it predates the latest revision; re-synthesise")
        else:
            bad = [u["id"] for u, (uid, text) in zip(utterances, script.items())
                   if u.get("id") != uid or u.get("text") != text]
            if bad:
                add("error", "voice", None, f"vo/manifest{suffix}.json disagrees with the script on {bad[:5]}"
                    f"{'...' if len(bad) > 5 else ''}: it predates the latest revision; re-synthesise")
            rate = manifest.get("sampleRate") or expected_rate
            for u in utterances:
                dur = (u.get("endSample", 0) - u.get("startSample", 0)) / rate
                if not 0.3 <= dur <= 120:
                    add("error", "voice", u.get("id"), f"utterance lasts {dur:.1f} s; a line should be 0.3-120 s")
        total = (manifest.get("totalSamples") or 0) / (manifest.get("sampleRate") or expected_rate)
        if total and abs(total - seconds) / seconds > 0.5:
            add("error", "voice", None, f"synthesised narration is {total:.0f} s but the script estimates "
                f"{seconds:.0f} s: the manifest predates the script or the voice changed")
        elif total and abs(total - seconds) / seconds > 0.25:
            add("warn", "voice", None, f"synthesised narration is {total:.0f} s against a {seconds:.0f} s "
                "estimate: check the pace before rendering")

    vtt_path = episode / "vo" / f"captions{suffix}.vtt"
    if not vtt_path.exists():
        if manifest is not None:
            add("error", "captions", None, f"vo/captions{suffix}.vtt is missing although the {lang} narration "
                "is synthesised: run tools/captions.py --lang " + lang)
        else:
            add("warn", "captions", None, f"no vo/captions{suffix}.vtt yet: run tools/captions.py --lang "
                f"{lang} after synthesis")
        return
    raw = vtt_path.read_text(encoding="utf-8")
    if re.search(r"^NOTE.*estimated", raw, re.I | re.M):
        add("warn", "captions", None, f"vo/captions{suffix}.vtt carries estimated timing, not timing read "
            "from audio: regenerate with tools/captions.py --lang " + lang + " after synthesis")
        return
    cues = _parse_vtt(vtt_path)
    if not cues:
        add("error", "captions", None, f"vo/captions{suffix}.vtt has no cues")
        return
    for (a, b, _), (a2, b2, _) in zip(cues, cues[1:]):
        if b > a2 + 0.05:
            add("error", "captions", None, f"vo/captions{suffix}.vtt cues overlap at {a2:.2f} s")
            break
    for a, b, _ in cues:
        if b <= a:
            add("error", "captions", None, f"vo/captions{suffix}.vtt has a cue ending before it starts")
            break
    reference = total if total else seconds
    if abs(cues[-1][1] - reference) > 3:
        add("error" if manifest is not None else "warn", "captions", None,
            f"vo/captions{suffix}.vtt ends at {cues[-1][1]:.1f} s but the narration is {reference:.1f} s: "
            "the captions predate the latest narration")
    said = " ".join(" ".join(t.split()) for _, _, t in cues)
    written = " ".join(" ".join(t.split()) for t in script.values())
    if said != written:
        first = next((i for i, (a, b) in enumerate(zip(said.split(), written.split())) if a != b), None)
        add("error", "captions", None, f"vo/captions{suffix}.vtt does not say what the script says "
            f"(first difference at word {first}): the captions predate the latest revision; regenerate")
    if not (episode / "vo" / f"captions{suffix}.srt").exists():
        add("warn", "captions", None, f"vo/captions{suffix}.srt is missing beside the .vtt")


def check(episode, contract=None, lang=None):
    """-> {"findings": [{severity, rule, line, message}], "stats": {...}}

    `lang` is "el" or "en" and selects the -en files; None detects the language from the script
    (Greek characters -> el, otherwise en) and reads the plain files. The pipeline always passes
    --lang explicitly; detection only keeps direct calls and the older English episodes honest.
    """
    episode = Path(episode)
    if lang in ("el", "en"):
        file_lang = lang
    else:
        # Detection reads a script file; English is preferred when the episode has one,
        # Greek otherwise. The pipeline always passes --lang explicitly; detection only
        # keeps direct calls and the older episodes honest.
        file_lang = "en" if (episode / "script" / "narration-en.md").is_file() else "el"
    try:
        script = read_script(episode, file_lang)
    except FileNotFoundError:
        name = "narration-en.md" if file_lang == "en" else "narration.md"
        return {"findings": [{"severity": "error", "rule": "language", "line": None,
                              "message": f"no script/{name}: translate the script before gating --lang {file_lang}"}],
                "stats": {"language": file_lang, "lines": 0, "words": 0, "estimated_seconds": 0,
                          "chapters": 0, "verified_claims": 0, "novelty_warnings": 0}}
    if lang in ("el", "en"):
        gate_lang = lang
    else:
        # Detection is by majority, not by any single word: an English script quoting one Greek
        # name is still English, and the consistency gate below names the Greek line.
        joined = " ".join(script.values())
        greek = len(_OTHER_SCRIPTS["greek"].findall(joined))
        latin = len(re.findall(r"[A-Za-z]", joined))
        gate_lang = "el" if greek > latin else "en"
    lang = gate_lang
    contract = contract or load_contract()
    cfg = contract["script"]
    wps = lang_value("words_per_second", lang) or cfg["words_per_second"]
    findings = []

    def add(severity, rule, line, message):
        findings.append({"severity": severity, "rule": rule, "line": line, "message": message})

    low, high = cfg["min_seconds"], cfg["max_seconds"]
    try:
        authorized = episode_target(episode, cfg)
    except ValueError as exc:
        add("error", "length", None, str(exc))
    else:
        if authorized:
            low, high = authorized
    words = sum(len(t.split()) for t in script.values())
    seconds = words / wps
    if seconds < low:
        add("error", "length", None, f"script runs about {seconds:.0f} s ({words} words); the target is "
            f"{low}-{high} s, so about {math.ceil(low * wps) - words} more words are needed")
    elif seconds > high:
        add("error", "length", None, f"script runs about {seconds:.0f} s ({words} words); the target is "
            f"{low}-{high} s")

    first = next(iter(script), None)
    if first:
        hook = sentence_re(lang).split(script[first])[0]
        hook_s = spoken_seconds(hook, wps)
        limit = cfg["hook_max_seconds"]
        if hook_s > limit:
            add("error", "hook", first, f"the opening sentence takes about {hook_s:.1f} s to say; the hook has to land "
                f"within {limit:.0f} s ({len(hook.split())} words, at most {int(limit * wps)})")

    chapters = []
    chapters_path = script_file(episode, "chapters.json", file_lang)
    if chapters_path.exists():
        chapters = json.loads(chapters_path.read_text(encoding="utf-8")).get("chapters", [])
    if len(chapters) < cfg["chapter_min"]:
        add("error", "chapters", None, f"{len(chapters)} chapters declared in {chapters_path.name}; at least "
            f"{cfg['chapter_min']} are needed so the film has a shape")
    else:
        ids = list(script)
        starts = [ids.index(c["from"]) if c.get("from") in ids else -1 for c in chapters]
        if -1 in starts or starts != sorted(starts) or starts[0] != 0:
            add("error", "chapters", None, "chapters must start at the first line and name existing lines in order")
        else:
            bounds = starts + [len(ids)]
            lo, hi = cfg["chapter_seconds"]
            for k, chapter in enumerate(chapters):
                length = sum(len(script[i].split()) for i in ids[bounds[k]:bounds[k + 1]]) / wps
                if not lo <= length <= hi:
                    add("warn", "chapters", chapter["from"],
                        f"chapter '{chapter.get('title', k + 1)}' runs about {length:.0f} s; chapters of {lo}-{hi} s hold attention")

    for uid, text in script.items():
        for sentence in filter(None, sentence_re(lang).split(text)):
            n = len(sentence.split())
            if n > cfg["sentence_error_words"]:
                add("error", "sentence", uid, f"a sentence of {n} words cannot be spoken in one breath: \"{sentence[:60]}...\"")
            elif n > cfg["sentence_max_words"]:
                add("warn", "sentence", uid, f"a sentence of {n} words (limit {cfg['sentence_max_words']}): \"{sentence[:60]}...\"")
        models = MODEL_NAME.findall(text)
        if models:
            add("warn", "speech", uid, f"product names with digits {sorted(set(models))}: check how the voice reads them")
        bad = SYMBOLS.findall(MODEL_NAME.sub("", text)) or ABBREVIATION.findall(text)
        if bad:
            message = f"write for the ear: spell out {sorted(set(bad))} (numbers, symbols and abbreviations are mis-read by the voice)"
            digits = find_digits(text)
            if digits:
                try:
                    message += f"; e.g. {digits[0]!r} reads as {spell_number(digits[0], lang)!r}"
                except ValueError:
                    pass
            add("error", "speech", uid, message)

    # An episode that already has its voice only gets warnings: a new render must not stop on an old text.
    suffix = "-en" if file_lang == "en" else ""
    voiced = any((episode / "vo" / f"{name}{suffix}.json").is_file() for name in ("words", "manifest"))
    uids = list(script)
    for i, why in spoken.problems(list(script.values()), lang):
        add("warn" if voiced else "error", "spoken", uids[i] if i is not None else None, why)

    claims_path = episode / "script" / "claims.json"
    claims = json.loads(claims_path.read_text(encoding="utf-8")) if claims_path.exists() else {}
    known = verified_claims(episode)
    sensitive = lang_value("sensitive_terms", lang) or [t for t in cfg["sensitive_terms"]]
    for uid, text in script.items():
        cited = claims.get(uid)
        framing = cited == "framing"
        ids = [] if framing or not cited else list(cited)
        verified = [c for c in ids if c in known]
        touches = [t for t in sensitive if re.search(rf"\b{re.escape(t)}\b", text, re.I)]
        if touches and not verified:
            add("error", "sensitive", uid, f"touches {touches} and cites no verified source; a claim about a living person's "
                f"private life needs a primary or tier-1 source: \"{text[:70]}...\"")
        elif not framing and not verified:
            why = "cites claims no verified source row backs" if ids else "cites no claim and is not declared framing"
            add("error", "unsourced", uid, f"{why}: \"{text[:70]}...\"")

    check_language_consistency(script, chapters, lang, add)
    story_stats = check_story(episode, script, chapters, cfg, add, lang, file_lang)
    story_path = script_file(episode, Path(cfg["story"]["story_file"]).name, file_lang)
    story = json.loads(story_path.read_text(encoding="utf-8")) if story_path.exists() else {}
    beats = beat_texts(script, episode, lang)
    if beats:
        novelty_count, with_novelty, with_stakes = beat_novelty_warnings(script, beats, story, add, lang)
        beat_coverage = {"novelty_beats_checked": len(beats),
                         "novelty_beats_with_novelty": with_novelty,
                         "novelty_beats_with_stakes": with_stakes}
    else:
        novelty_count = novelty_warnings(script, chapters, story, add, lang)
        beat_coverage = {}
    lines = read_lines(episode, file_lang)
    if any(l["speaker"] != NARRATOR for l in lines.values()) or (episode / "script" / "cast.json").exists():
        d_path = episode / "script" / "dramatisation.json"
        dramatisation = json.loads(d_path.read_text(encoding="utf-8")) if d_path.exists() else {}
        check_cast(lines, read_cast(episode), dramatisation, known, add)
    check_language_variant(episode, script, words, seconds, lang, add, file_lang)
    # Fern-grade retention/packaging (warn-first; loops/promise errors only when declared wrong)
    try:
        from workflow import fern_grade as _fg
        _lines=[script[k] for k in script]
        # measured narration beats the words-per-second estimate for pacing
        _manifest_path=episode/"vo"/("manifest-en.json" if file_lang=="en" else "manifest.json")
        _measured=seconds
        if _manifest_path.exists():
            _manifest=json.loads(_manifest_path.read_text(encoding="utf-8"))
            if _manifest.get("totalSamples") and _manifest.get("sampleRate"):
                _measured=_manifest["totalSamples"]/_manifest["sampleRate"]
        _f,_m=_fg.retention_findings(_lines,story,chapters,_measured,contract)
        for _sev,_rule,_line,_msg in _f: add(_sev,_rule,_line,_msg)
        _pack_path=episode/"script"/("packaging-en.json" if file_lang=="en" else "packaging.json")
        if _pack_path.exists():
            _pack=json.loads(_pack_path.read_text(encoding="utf-8"))
            for _sev,_rule,_line,_msg in _fg.packaging_findings(_pack,contract): add(_sev,_rule,_line,_msg)
    except Exception as _exc:  # never let the advisory layer break the script gate
        add("warn","fern-grade",None,f"fern-grade checks skipped: {_exc}")

    stats = {"language": lang, "lines": len(script), "words": words, "estimated_seconds": round(seconds),
             "chapters": len(chapters), "verified_claims": len(known), "novelty_warnings": novelty_count,
             **beat_coverage, **story_stats}
    return {"findings": findings, "stats": stats}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--lang", choices=["el", "en"], default=None,
                    help="language variant to gate; en reads narration-en.md and friends, "
                         "default detects the language from the script (English preferred)")
    args = ap.parse_args(argv)
    episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
    report = check(episode, lang=args.lang)
    out = episode / "qc"
    out.mkdir(exist_ok=True)
    # the filename follows the language actually gated, not the flag: detection may
    # resolve to English even when --lang was left out.
    name = "script-qc-en.json" if report["stats"]["language"] == "en" else "script-qc.json"
    (out / name).write_text(json.dumps(report, indent=1), encoding="utf-8")
    errors = [f for f in report["findings"] if f["severity"] == "error"]
    for f in report["findings"]:
        where = f["line"] or "script"
        print(f"{f['severity'].upper():5} {f['rule']:9} {where:5} {f['message']}")
    print(f"{report['stats']}\n{len(errors)} error(s), {len(report['findings']) - len(errors)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
