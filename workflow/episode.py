"""Where an episode lives, what is on screen, and what it is called — read, not remembered.

Three tools used to answer these questions by typing the same answers into their own source:
`tools/assemble_episode.py` pinned `work/episode-artemis-ii` plus a 32-entry visual map,
`tools/rollout_render.py` pinned seven more paths at that directory, and
`tools/qc_shot_continuity.py` imported the assembler's copies. The result was a pipeline that
could re-build one film and no other, which is the opposite of a house style: a style that only
reaches a master when somebody edits `tools/` is a suggestion, and the episode that skips the edit
ships without the layer.

So the questions move here, and each has one answer:

  `resolve()`     the caller says which film; nothing in `tools/` gets to assume one
  `document()`    the film's own `episode.json`
  `shots()`       `shots.json`, the same file `qc_episode.py` already judges from
  `render_dir()`  a visual layer's output directory, from the contract for the archival layer
  `archive_sources()`  what an archival shot is cut from, and where its clip will land
  `rollout_plan()`     the builder, the baseline and the hero beats the episode was authored with
  `master()`      the deliverable, named for the directory holding it

`shots.json` was already published by the assembler from its own literal, which made the code the
source and the file a copy of it. Reading the file back removes the copy: a future episode,
including one with archival shots, states its own shots and needs no change to any tool.
"""
from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

from workflow.archive import (ledger as archive_ledger, paths as archive_paths,
                              records as archive_records, relative_posix_problem)

SHOTS_FILENAME = "shots.json"
EPISODE_DOCUMENT = "episode.json"
ROLLOUT_KEY = "rollout"
ROLLOUT_FILES = ("builder", "baseline")
ROLLOUT_BEATS = "finish_beats"


def _work_dir(root) -> Path:
    return Path(root) / "work"


def resolve(root, spec) -> Path:
    """The episode directory this run is about, from whatever the caller wrote.

    An argument is required rather than defaulted: a tool that can guess the current episode is a
    tool that will guess it while nobody is looking, and an unattended build that assembles last
    week's film produces a master that passes every gate.
    """
    value = str(spec).strip() if spec is not None else ""
    if not value:
        raise ValueError("an episode must be named: pass --episode <dir or slug>")
    candidate = Path(value)
    if not candidate.is_absolute():
        # A bare name is a slug under `work/`; anything with a separator is a path from the repo.
        candidate = (_work_dir(root) / candidate if len(candidate.parts) == 1
                     else Path(root) / candidate)
    if not candidate.is_dir():
        raise ValueError(f"episode {value!r} is not a directory; looked at {candidate} "
                         f"(episodes live under {_work_dir(root)})")
    if not (candidate / EPISODE_DOCUMENT).is_file():
        raise ValueError(f"{candidate} has no {EPISODE_DOCUMENT}, so it is not an episode; "
                         "create one with python -m workflow.init_episode")
    return candidate


def document(episode) -> dict:
    path = Path(episode) / EPISODE_DOCUMENT
    if not path.is_file():
        raise ValueError(f"{path} is missing, so nothing states what this episode is")
    body = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(body, dict):
        raise ValueError(f"{path} must hold a JSON object, got {type(body).__name__}")
    return body


def lang_suffix(lang: str) -> str:
    """The filename suffix of a language variant: "" for Greek, "-en" for English.

    One language per render, and no Greek file is ever overwritten by an English run:
    every per-language artefact takes this suffix in exactly the place
    `workflow/language.json` already uses for the narration artefacts.
    """
    if lang == "el":
        return ""
    if lang == "en":
        return "-en"
    raise ValueError(f"unknown language {lang!r}; expected 'el' or 'en'")


def vo_dir(episode) -> Path:
    return Path(episode) / "vo"


def manifest_path(episode, lang="en") -> Path:
    return vo_dir(episode) / f"manifest{lang_suffix(lang)}.json"


def storyboard_path(episode, lang="en") -> Path:
    return Path(episode) / f"storyboard{lang_suffix(lang)}.json"


def segments_dir(episode, lang="en") -> Path:
    return Path(episode) / f"segments{lang_suffix(lang)}"


def shots_path(episode, lang="en") -> Path:
    return Path(episode) / f"shots{lang_suffix(lang)}.json"


def shot_lengths_path(episode, lang="en") -> Path:
    return Path(episode) / f"shot_lengths{lang_suffix(lang)}.json"


def word_timing_path(episode, lang="en") -> Path:
    return Path(episode) / f"word_timing{lang_suffix(lang)}.json"


def mouth_timing_path(episode, lang="en") -> Path:
    return Path(episode) / f"mouth_timing{lang_suffix(lang)}.json"


def cut_path(episode, lang="en") -> Path:
    """The authored cut list (`tools/edit/cutlist.py`). An episode without one is cut from shots.json."""
    return Path(episode) / f"cut{lang_suffix(lang)}.json"


def resolved_cut_path(episode, lang="en") -> Path:
    """The cut as the assembler resolved it against the voice on disk: what the film was cut to."""
    return Path(episode) / f"cut{lang_suffix(lang)}.resolved.json"


def resolved_cut(episode, lang="en"):
    """The published resolved cut, or None for an episode cut the old way.

    The gate, the sound design and the voice finish read this rather than resolving the cut
    themselves, for the reason `load_timeline` reads shots.json: they judge what was published.
    """
    path = resolved_cut_path(episode, lang)
    if not cut_path(episode, lang).is_file() or not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def graded_path(episode, lang="en") -> Path:
    return Path(episode) / f"video-graded{lang_suffix(lang)}.mp4"


def video_system_spec_path(episode, lang="en") -> Path:
    """The generated video-system spec for a language's storyboard (provenance: the storyboard digest)."""
    return Path(episode) / f"video-system-spec{lang_suffix(lang)}.json"


def full_audio_path(episode, lang="en") -> Path:
    return vo_dir(episode) / f"full-audio{lang_suffix(lang)}.wav"


def full_audio_with_bed_path(episode, lang="en") -> Path:
    return vo_dir(episode) / f"full-audio-with-bed{lang_suffix(lang)}.wav"


def levelling_path(episode, lang="en") -> Path:
    return vo_dir(episode) / f"levelling{lang_suffix(lang)}.json"


def qc_report_path(episode, lang="en") -> Path:
    return qc_dir(episode) / f"qc-report{lang_suffix(lang)}.json"


def qc_dir(episode) -> Path:
    """Where a run's evidence lands: luma tables, cost timings, contact sheets, gate findings."""
    return Path(episode) / "qc"


def music_bed_path(episode) -> Path:
    return Path(episode) / "music" / "bed.wav"


def master(episode, lang="en") -> Path:
    """The finished film, named for the directory that holds it.

    Deriving the name is what keeps `dist` honest: the publish step already copies
    `<episode dir>-broadcast.mp4`, so a master named anything else is a deliverable describing a
    different film. English is the default language: the default master is `<episode>-en.mp4`,
    and `--lang el` builds the Greek `<episode>.mp4`.
    """
    episode = Path(episode)
    return episode / f"{episode.name}{lang_suffix(lang)}.mp4"


def dist_path(episode, lang="en") -> Path:
    """The upload artifact — the gated master copied byte for byte, never re-encoded."""
    episode = Path(episode)
    return episode / "dist" / f"{episode.name}{lang_suffix(lang)}-broadcast.mp4"


def _relative_posix(value: str, name: str, base: str = "episode") -> str:
    problem = relative_posix_problem(value)
    if problem == "empty":
        raise ValueError(f"{name}: must be a non-empty relative path")
    if problem:
        raise ValueError(f"{name}: must be a {base}-relative POSIX path, got {value!r}")
    return value


def layers(contract: dict) -> list:
    """The visual layers a film may be cut from, in the order the contract budgets them."""
    return list(contract["archive"]["episode_profile"]["mix"]["layers"])


def render_dir(episode, kind: str, contract: dict, lang="en") -> Path:
    """Where one layer's rendered clips live inside an episode.

    The archival layer is the exception the contract already declares: its directory is style data
    carrying a `why`, so a rename moves the render, the ingest and this reader together. The
    layers the contract does not name a directory for follow the `renders/<layer>` convention.

    Only the 3D layer takes the language suffix (`renders/3d-en`): the storyboard bakes labels
    into the frames, and the English storyboard carries English labels, so an English render
    that overwrote `renders/3d/` would corrupt the Greek master. Archive footage is
    language-independent and stays shared.
    """
    declared = layers(contract)
    if kind not in declared:
        raise ValueError(f"visual layer {kind!r} is not one of the declared layers {declared}; "
                         "a kind outside the taxonomy is judged by nothing")
    if kind == "archive":
        relative = _relative_posix(contract["archive"]["paths"]["render_dir"],
                                   "archive.paths.render_dir")
        return Path(episode) / PurePosixPath(relative)
    if kind == "3d":
        return Path(episode) / "renders" / f"3d{lang_suffix(lang)}"
    return Path(episode) / "renders" / kind



def shot_parts(entry, total_seconds=None):
    """[(kind, name, seconds|None)] for one shot-table entry.

    A plain entry is one part. A `split` entry (round 2: an archival
    place-establishing shot held only for its first seconds, then a 3D
    beat under the same narration line) carries its parts as the last
    tuple element; explicit part seconds are honoured and the last part
    takes the remainder of `total_seconds` when given.
    """
    split = entry[4] if len(entry) > 4 else None
    if not split:
        return [(entry[0], entry[1], total_seconds)]
    parts, used = [], 0.0
    for i, part in enumerate(split):
        secs = part.get("seconds")
        if secs is None and total_seconds is not None and i == len(split) - 1:
            secs = max(0.0, total_seconds - used)
        if secs is not None:
            used += float(secs)
        parts.append((part["kind"], part["name"], float(secs) if secs is not None else None))
    return parts


def shots(episode, contract: dict, lang="en") -> dict:
    """`{(utterance id, kind, name, title, subtitle)}` for every shot in the film.

    Tuples rather than the JSON's dicts because the drawing code already consumes that shape
    (`card_frame` reads `entry[1]` for the card style and `entry[2]`/`entry[3]` for its text, both
    optional), and a reader that flattened everything into a record would rewrite the look code
    for no gain. A card with no subtitle is a shorter tuple, not a missing key.

    An absent or empty table is refused rather than read as "no visuals". The assembler used to
    print `WARNING: no visual for u0NN, using black` and carry on, which is how a hole in the film
    reaches a master with a correct total duration.
    """
    if cut_path(episode, lang).is_file():
        return cut_shots(episode, lang)
    path = shots_path(episode, lang)
    if not path.is_file():
        raise ValueError(f"{path} is missing, so nothing says what is on screen in this episode")
    table = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(table, dict):
        raise ValueError(f"{path} must hold a JSON object keyed by utterance id, got "
                         f"{type(table).__name__}")
    if not table:
        raise ValueError(f"{path} is empty: the shots of this film have not been chosen yet, "
                         "and building it now would ship a black screen over every word")

    declared = set(layers(contract))
    shot_map = {}
    for uid, record in table.items():
        if not isinstance(record, dict):
            raise ValueError(f"{path}: {uid} must be an object with `kind` and `name`, got "
                             f"{type(record).__name__}")
        kind = record.get("kind")
        if kind not in declared:
            raise ValueError(f"{path}: {uid} declares kind {kind!r}, outside the layers "
                             f"{sorted(declared)}")
        name = record.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{path}: {uid} has no `name`, so there is no clip to slice")
        entry = [kind, name]
        for field in ("title", "subtitle"):
            if field in record:
                entry.append(record[field])
        split = record.get("split")
        if split is not None:
            if not isinstance(split, list) or len(split) < 2:
                raise ValueError(f"{path}: {uid} split must list at least two parts")
            parts = []
            for part in split:
                if not isinstance(part, dict) or part.get("kind") not in declared \
                        or not str(part.get("name") or "").strip():
                    raise ValueError(f"{path}: {uid} split part {part!r} needs a declared "
                                     f"kind {sorted(declared)} and a name")
                secs = part.get("seconds")
                if secs is not None and not (isinstance(secs, (int, float)) and secs > 0):
                    raise ValueError(f"{path}: {uid} split part seconds must be positive, got {secs!r}")
                parts.append({"kind": part["kind"], "name": part["name"],
                              **({"seconds": float(secs)} if secs is not None else {})})
            if (parts[0]["kind"], parts[0]["name"]) != (kind, name):
                raise ValueError(f"{path}: {uid} split must start with the entry's own "
                                 f"{kind}/{name}, so legacy readers see the first visual")
            if any("seconds" not in part for part in parts[:-1]):
                raise ValueError(f"{path}: {uid} split parts before the last need explicit seconds")
            while len(entry) < 4:  # split rides after title/subtitle, always at index 4
                entry.append("")
            entry.append(tuple(parts))
        shot_map[uid] = tuple(entry)
    return shot_map


def cut_shots(episode, lang="en") -> dict:
    """`{shot id: (kind, name)}` from an episode's cut list, in the shape `shots()` returns.

    A cut list puts several shots under one line and one shot across several, so its table is keyed
    by shot rather than by utterance. Everything that asks `shots()` which clips a film is made of —
    the render queue's beat list, the archive ingest — gets the same answer either way; only the
    legacy segment cutter ever needed one entry per utterance, and a cut episode does not use it.
    """
    path = cut_path(episode, lang)
    body = json.loads(path.read_text(encoding="utf-8"))
    table = {}
    for i, s in enumerate(body.get("shots", [])):
        src = s.get("source") or {}
        if not src.get("kind") or not src.get("name"):
            raise ValueError(f"{path}: shot {i + 1} has no source kind and name")
        table[s.get("id") or f"s{i + 1:02d}"] = (src["kind"], src["name"])
    if not table:
        raise ValueError(f"{path} holds no shots")
    return table


def archive_sources(episode, contract: dict, lang="en") -> dict:
    """What each declared archival shot is cut from, and where its finished clip lands.

    `{shot name: {"record", "licence", "source", "clip"}}`, `source` and `clip` as `Path`s. The
    shot table drives the answer, not `archive.json`, because the two files disagree in exactly one
    direction that matters: a shot that fell out of the cut leaves its record behind, and a queue
    that walks the records would spend an encode on footage no utterance speaks over.

    The assembler's ingest step and the rollout's `ingest` stage both ask this question, and while
    each answered it for itself they could disagree about the output directory — the ingest writing
    to the contract's `render_dir` while the cutter read a path it had typed — and the film that
    ships then has a black frame where the archive should have been. One lookup makes that
    disagreement unrepresentable, which is the whole point of this module.

    Absence of the layer is not a failure here: `records(required=False)` means a 3D-only film still
    resolves, and whether that absence is a finding is the mix rule's judgement (#148). Presence
    without proof is a failure, so a shot with no record, and a record whose media never arrived,
    raise together, naming the utterance, before any ffmpeg process exists.
    """
    declared = archive_records(episode, contract, required=False)
    rows = archive_ledger(episode, contract)
    clip_dir = render_dir(episode, "archive", contract)
    records_name = archive_paths(contract)["records_filename"]

    wanted: dict[str, list] = {}
    for uid, entry in shots(episode, contract, lang).items():
        for kind, name, _secs in shot_parts(entry):
            if kind == "archive":
                wanted.setdefault(name, []).append(uid)

    problems, found = [], {}
    for name, uids in wanted.items():
        record = declared.get(name)
        if record is None:
            problems.append(
                f"shot {name} ({', '.join(uids)}) is declared `archive` in {shots_path(episode, lang).name} "
                f"but has no record in {records_name}")
            continue
        source = Path(episode) / PurePosixPath(record["asset"])
        if not source.is_file():
            problems.append(
                f"shot {name} ({', '.join(uids)}) reads {source.name} from {records_name}, which is "
                f"not on disk at {source}")
            continue
        found[name] = {"record": record, "licence": rows[str(record["licence"])],
                       "source": source, "clip": clip_dir / f"{name}.mp4"}
    if problems:
        raise ValueError(f"{Path(episode).name} has archival shots it cannot cut: "
                         + "; ".join(problems))
    return found


def rollout_seed() -> dict:
    """The `rollout` block a new episode starts with: every key `rollout_plan()` reads, empty.

    The seed lives beside the reader rather than in `init_episode.py` so the two can never disagree
    about which keys exist — a seeder that added a fourth key the reader never asked for would leave
    every new episode refusing, and a reader that grew a key nobody seeds is the same refusal with
    the message pointing at the author instead of at the tool.
    """
    return {key: "" for key in ROLLOUT_FILES} | {ROLLOUT_BEATS: []}


def rollout_plan(episode, root) -> dict:
    """The builder script, the luma baseline and the hero beats this film was authored to render.

    Which script draws a layer is episode authoring, not driver code: `tools/rollout_render.py`
    carried its builder path, its baseline and one hero beat name as three literals of its own, so
    the queue could render exactly one film and a second episode's `finish` stage re-cut a beat that
    episode never had. They live here now, in the document beside the shot table they draw.

    Refused rather than defaulted, for the reason `resolve()` documents: an unattended build that
    guesses spends the night rendering last week's film, and the master it assembles in the morning
    passes every gate, because the frames it holds are internally consistent with each other. The
    message names the file and the key — whoever reads it at three in the morning is being asked to
    author something, so it has to say what is missing in the words the document uses.
    """
    path = Path(episode) / EPISODE_DOCUMENT
    declared = document(episode).get(ROLLOUT_KEY)
    if not isinstance(declared, dict):
        raise ValueError(
            f"{path} declares no {ROLLOUT_KEY!r} object, so nothing says which script renders this "
            f"film; it needs {', '.join(ROLLOUT_FILES)} and {ROLLOUT_BEATS}")
    missing = [key for key in ROLLOUT_FILES if not str(declared.get(key, "")).strip()]
    if not isinstance(declared.get(ROLLOUT_BEATS), list):
        missing.append(ROLLOUT_BEATS)
    if missing:
        raise ValueError(f"{path}: {ROLLOUT_KEY} declares no {missing}, so the render queue would "
                         "have to guess the film it is rendering")

    plan = {key: Path(root) / _relative_posix(declared[key], f"{path}: {ROLLOUT_KEY}.{key}",
                                              base="repo")
            for key in ROLLOUT_FILES}
    if not plan["builder"].is_file():
        raise ValueError(f"{path}: the builder {declared['builder']!r} is not on disk at "
                         f"{plan['builder']}. An episode is rendered by a script somebody wrote for "
                         "it; the queue will not substitute another film's")
    beats = declared[ROLLOUT_BEATS]
    unnamed = [b for b in beats if not str(b).strip()]
    if unnamed:
        raise ValueError(f"{path}: {ROLLOUT_KEY}.{ROLLOUT_BEATS} holds {unnamed}, which name no "
                         "beat")
    plan[ROLLOUT_BEATS] = tuple(beats)
    return plan


def narration_spec(episode, root):
    """The narration adapter an episode declares, or None for the default Kokoro stage.

    A non-English episode needs a voice Kokoro does not carry. The choice belongs in the episode
    (`episode.json` -> `narration`), beside the builder and baseline for the same reason: a driver
    that guessed would re-synthesise a Greek film in English and every later gate would pass.
    Raises ValueError (the orchestrator turns it into its own exit) when the episode declares an
    adapter nobody wrote, or a Piper adapter without the interpreter and script that run it.
    """
    path = Path(episode) / EPISODE_DOCUMENT
    doc = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    spec = doc.get("narration") or {}
    adapter = spec.get("adapter", "kokoro")
    if adapter == "kokoro":
        return None
    if adapter != "piper":
        raise ValueError(f"{path}: narration.adapter {adapter!r} is not one of kokoro, piper")
    missing = [key for key in ("interpreter", "script") if not str(spec.get(key, "")).strip()]
    if missing:
        raise ValueError(f"{path}: narration declares piper but no {missing}")
    return {"interpreter": Path(root) / spec["interpreter"], "script": Path(root) / spec["script"]}


def has_characters(episode):
    """True when the episode casts characters who speak in their own voice (script/cast.json)."""
    return (Path(episode) / "script" / "cast.json").is_file()


def shot_table(episode, lang="en"):
    """The file that says what is on screen: cut[-en].json for a cut-list episode, else shots[-en].json."""
    suffix = lang_suffix(lang)
    return f"cut{suffix}.json" if (Path(episode) / f"cut{suffix}.json").is_file() else f"shots{suffix}.json"


def beat_renders(episode, lang="en"):
    """renders/3d[-en]/<beat>.mp4 for every 3D beat in the shot table: what the render stage owes the edit."""
    episode = Path(episode)
    path = episode / shot_table(episode, lang)
    if not path.is_file():
        return []
    body = json.loads(path.read_text(encoding="utf-8"))
    records = [s["source"] for s in body.get("shots", [])] if path.name.startswith("cut") else body.values()
    beats = {s["name"] for s in records if s.get("kind") == "3d"}
    return [f"renders/3d{lang_suffix(lang)}/{b}.mp4" for b in sorted(beats)]


def require_coverage(episode, shot_map: dict, utterance_ids, lang="en") -> None:
    """Refuse a film whose shots and words do not describe the same timeline.

    Checked before the first ffmpeg call, not during the segment build: an uncovered utterance is
    a black frame in the master, and an orphan shot is GPU minutes burned on a clip nobody sees.

    A cut-list episode is judged on its own terms: `shots()` there is keyed by shot id, not by
    utterance, so comparing its keys against utterance ids would refuse every cut episode
    (that is how `qc_montage` and `qc_shot_continuity` used to die on the Semmelweis pilot).
    For a cut episode coverage means every utterance is played over by at least one shot's
    `lines`, and every shot carries at least one line — read off the published resolved cut
    when the assembler wrote one, else resolved on the spot from the cut list and the voice.
    """
    episode = Path(episode)
    if cut_path(episode, lang).is_file():
        cut = resolved_cut(episode, lang)
        if cut is None:
            # Function-level import, and tools/ on the path for it: workflow/ is imported by
            # tools/, never the reverse, so this stays a local dependency rather than a cycle.
            import sys
            tools_dir = str(Path(__file__).resolve().parents[1] / "tools")
            if tools_dir not in sys.path:
                sys.path.insert(0, tools_dir)
            from edit import cutlist
            cut = cutlist.episode_cut(episode, lang)
        covered = {line for shot in cut["shots"] for line in shot.get("lines", [])}
        ids = list(utterance_ids)
        missing = [uid for uid in ids if uid not in covered]
        orphans = [shot.get("id", f"shot {i + 1}") for i, shot in enumerate(cut["shots"])
                   if not shot.get("lines")]
        problems = []
        if missing:
            problems.append(f"{len(missing)} utterance(s) no shot plays over: {', '.join(missing)}")
        if orphans:
            problems.append(f"{len(orphans)} shot(s) play over no utterance: {', '.join(orphans)}")
        if problems:
            raise ValueError(f"{cut_path(episode, lang)} and the narration manifest disagree for "
                             f"{episode.name}: " + "; ".join(problems))
        return
    ids = list(utterance_ids)
    missing = [uid for uid in ids if uid not in shot_map]
    orphans = [uid for uid in shot_map if uid not in set(ids)]
    problems = []
    if missing:
        problems.append(f"{len(missing)} utterance(s) with no shot: {', '.join(missing)}")
    if orphans:
        problems.append(f"{len(orphans)} shot(s) no utterance speaks over: {', '.join(orphans)}")
    if problems:
        raise ValueError(f"{shots_path(episode, lang)} and the narration manifest disagree for "
                         f"{Path(episode).name}: " + "; ".join(problems))
