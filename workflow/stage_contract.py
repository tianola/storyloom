"""The stage contract: what each stage of the pipeline owes and owns.

`tools/make_episode.py` used to carry these tables inline — which stages exist,
which files decide whether a finished stage is still valid, which outputs prove
it ran, and which code it was built with. Every other tool that needed the same
answers re-derived them: `qc_episode.py` re-derived the shot table,
`rollout_render.py` re-derived the beat list, and each copy could disagree with
the orchestrator about what a stage is. A stage that disagrees with its own
orchestrator about its inputs is a stage that gets skipped when it should run.

So the contract lives here, once, and the orchestrator imports it. A stage is
declared in exactly three places in this module — `STAGES`, and the three
tables below — and `test_make_episode.py` fails if a stage is missing from any
of them. The episode-structure questions (`narration_spec`, `shot_table`,
`beat_renders`, `has_characters`) live in `workflow/episode.py` beside the
other questions about where an episode lives; this module only arranges them.

Two rules the contract enforces, because the orchestrator cannot:

* A file is identified by its path relative to the repo, not its bare name.
  `digest()` used to hash `p.name`, so two inputs with the same filename in
  different directories hashed identically and a changed input could read as
  unchanged. Changing this re-runs every finished stage once after the fix
  lands — that is the cost of a digest that was wrong, and it is paid once.
* An output older than its inputs is stale, not done. A digest proves the
  inputs' *content* has not changed; it says nothing about an output written
  before its inputs (a restored backup, a clock skew, a hand edit that kept
  the bytes). `outputs_older_than_inputs()` is the check, and the orchestrator
  re-runs a stale stage rather than trusting it.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from workflow.episode import (  # noqa: E402
    beat_renders as _beat_renders,
    has_characters as _has_characters,
    lang_suffix as _lang_suffix,
    master as _master,
    narration_spec as _narration_spec,
    shot_table as _shot_table,
    video_system_spec_path as _spec_path,
)

ROOT = Path(__file__).resolve().parents[1]

STAGES = ["script", "narration", "shots", "captions", "lengths", "plan", "ingest", "render", "assemble", "qc"]


def _files(episode, *names):
    return [episode / n for n in names]


def _optional(episode, *names):
    """Inputs that only some episodes have (characters' voices): counted once they exist, so an
    episode without them keeps the digest it was built with."""
    return [episode / n for n in names if (episode / n).is_file()]


def video_system_files(episode, root=ROOT, lang="en"):
    """The video-system files a stage's inputs include: the episode's generated spec, the
    default system, and the episode's own system file when it has one. A change to any
    of them re-runs the stages that render from them — a look change that left the
    render stage marked done would ship the old look under a new spec.

    The spec is per language: it carries the digest of the storyboard it was generated
    from, and the English storyboard is a different film from the Greek one."""
    episode = Path(episode)
    files = [_spec_path(episode, lang), Path(root) / "workflow" / "video_system.json"]
    own = Path(root) / "workflow" / f"video_system_{episode.name.replace('-', '_')}.json"
    if own.is_file():
        files.append(own)
    own_hyphen = Path(root) / "workflow" / f"video_system_{episode.name}.json"
    if own_hyphen.is_file() and own_hyphen != own:
        files.append(own_hyphen)
    return files


def inputs_of(stage, episode, root=ROOT, lang="en"):
    """Files whose content decides whether a finished stage is still valid.

    ``lang`` selects the language variant: ``"en"`` (default) reads the ``-en`` suffixed
    script/manifest files, ``"el"`` the plain ones. The language
    config itself is an input of the script and narration stages, so editing
    `workflow/language.json` re-runs them. One run builds one language only:
    a Greek run never reads an English input and an English run never reads a Greek one."""
    episode = Path(episode)
    style = Path(root) / "workflow" / "style.json"
    language = Path(root) / "workflow" / "language.json"
    narration = _narration_spec(episode, root)
    shots = _shot_table(episode, lang)
    suffix = _lang_suffix(lang)
    manifest = f"vo/manifest{suffix}.json"
    table = {
        "script": _files(episode, f"script/narration{suffix}.md", f"script/chapters{suffix}.json",
                         "script/claims.json", "research/sources.md") + [style, language]
                         + _optional(episode, "script/cast.json", "script/dramatisation.json"),
        "narration": (_files(episode, f"script/narration{suffix}.md", "episode.json")
                      + ([narration["script"]] if narration else []) + [language]
                      + _optional(episode, "script/cast.json", "script/pronounce.json")),
        "shots": _files(episode, manifest, "archive.json", "script/shots-hint.json"),
        "captions": _files(episode, manifest, shots),
        "lengths": _files(episode, manifest, shots),
        "plan": _files(episode, f"shot_lengths{suffix}.json", shots, manifest) + [Path(root) / "workflow" / "scenes.json"] + video_system_files(episode, root, lang),
        "ingest": _files(episode, "archive.json", shots),
        "render": _files(episode, f"storyboard{suffix}.json", f"shot_lengths{suffix}.json", f"word_timing{suffix}.json")
        + _optional(episode, f"mouth_timing{suffix}.json") + video_system_files(episode, root, lang),
        # a re-rendered beat changes the film, so the renders themselves are inputs of the edit
        "assemble": _files(episode, manifest, shots, f"shot_lengths{suffix}.json", f"storyboard{suffix}.json",
                           *_beat_renders(episode, lang))
        + _optional(episode, f"script/music{suffix}.json"),
        # Keyframes phase A: the qc stage also judges word-lock/still/sentence
        # -image, so the artefacts those read are qc inputs — a storyboard or
        # cue-sheet edit reopens qc instead of leaving a stale verdict.
        "qc": [_master(episode, lang)] + _files(
            episode, f"storyboard{suffix}.json", f"word_timing{suffix}.json",
            f"vo/words{suffix}.json", f"script/narration{suffix}.md",
            f"script/sound-cues{suffix}.json") + [style],
    }
    return table[stage]


def outputs_of(stage, episode, lang="en"):
    """Files whose existence proves the stage ran. A stage with no files of its own (ingest
    writes clips the assemble stage owns) declares none — its proof is the next stage's inputs."""
    episode = Path(episode)
    suffix = _lang_suffix(lang)
    return {
        "script": [f"qc/script-qc{suffix}.json"],
        "narration": [f"vo/manifest{suffix}.json"],
        "shots": [_shot_table(episode, lang)],
        "captions": [f"vo/captions{suffix}.srt", f"word_timing{suffix}.json"]
                    + ([f"mouth_timing{suffix}.json"] if _has_characters(episode) else []),
        "lengths": [f"shot_lengths{suffix}.json"],
        "plan": [f"storyboard{suffix}.json"],
        "ingest": [],
        # a beat deleted to be redrawn is a missing output, not a finished stage
        "render": _beat_renders(episode, lang),
        "assemble": [_master(episode, lang).name],
        "qc": [f"qc/qc-report{suffix}.json"],
    }[stage]


def outputs_exist(stage, episode, lang="en"):
    return all((Path(episode) / o).is_file() for o in outputs_of(stage, episode, lang))


def outputs_older_than_inputs(stage, episode, root=ROOT, lang="en"):
    """(input, output) when the stage's newest output predates its newest input, else None.

    The digest says the inputs' content is unchanged; this says the outputs were
    actually built from them. A missing input is skipped here — a stage whose
    input vanished fails on its own terms when it runs, and a digest of a
    missing file is not a claim about freshness either way.
    """
    episode = Path(episode)
    try:
        inputs = [p for p in inputs_of(stage, episode, root, lang) if p.is_file()]
    except (OSError, ValueError):
        return None
    outputs = [episode / o for o in outputs_of(stage, episode, lang) if (episode / o).is_file()]
    if not inputs or not outputs:
        return None
    newest_input = max(inputs, key=lambda p: p.stat().st_mtime_ns)
    oldest_output = min(outputs, key=lambda p: p.stat().st_mtime_ns)
    if oldest_output.stat().st_mtime_ns < newest_input.stat().st_mtime_ns:
        return (newest_input, oldest_output)
    return None


# The tool code each stage runs. A change here does not re-run a finished stage by itself (a render
# is hours, and most code changes do not touch a given episode); the run says which finished stages
# were built with older code, so `--force --only <stage>` is a decision rather than a guess.
CODE = {
    "script": ["tools/qc_script.py"],
    "narration": ["python/narrate.py", "python/eleven.py", "workflow/voices.py"],
    "shots": ["tools/plan_shots.py"],
    "captions": ["tools/captions.py", "tools/word_marks.py", "tools/lip_sync.py"],
    "lengths": ["tools/assemble_episode.py", "tools/edit/*.py"],
    "plan": ["tools/plan_storyboard.py", "workflow/storyboard.py", "tools/video_system.py",
             "workflow/moves.py", "workflow/word_lock.py", "workflow/sentence_image.py"],
    "ingest": ["tools/archive_ingest.py", "tools/rollout_render.py"],
    "render": ["tools/rollout_render.py", "tools/blender/**/*.py", "tools/pixel/**/*.py",
               "tools/video_system.py", "tools/blender/video_system_apply.py",
               "tools/qc_render_spec.py", "workflow/moves.py", "workflow/word_lock.py"],
    "assemble": ["tools/assemble_episode.py", "tools/edit/*.py", "storyloom/*.py",
                 "tools/look_pass.py", "tools/audio_finish.py", "tools/music_bed.py", "tools/sound_design.py",
                 "tools/loudness.py", "tools/captions.py"],
    "qc": ["tools/qc_episode.py", "tools/qc_render_spec.py", "tools/qc_keyframes.py",
           "tools/qc_fern_grade.py", "workflow/word_lock.py",
           "workflow/sentence_image.py", "workflow/motion_measure.py"],
}


def code_patterns(stage, episode=None, root=ROOT):
    """The code globs a stage is built with. Episode-aware: a Greek episode's narration runs the
    Piper adapter its `episode.json` declares, and that adapter is narration code — leaving it out
    of the digest meant editing it never flagged the narration stage as built with older code."""
    patterns = list(CODE[stage])
    if stage == "narration" and episode is not None:
        spec = _narration_spec(Path(episode), root)
        if spec is not None:
            script = Path(spec["script"])
            try:
                patterns.append(script.relative_to(root).as_posix())
            except ValueError:
                patterns.append(str(script))
    return patterns


def code_of(stage, root=ROOT, episode=None):
    return sorted({p for pattern in code_patterns(stage, episode, root)
                   for p in Path(root).glob(pattern) if p.is_file()})


def code_digest(stage, root=ROOT, episode=None):
    """Content of the stage's code, by path relative to the repo (so two files called common.py differ)."""
    h = hashlib.sha1()
    for p in code_of(stage, root, episode):
        h.update(p.relative_to(root).as_posix().encode())
        h.update(p.read_bytes().replace(b"\r\n", b"\n"))   # a checkout's line endings are not a change
    return h.hexdigest()


def code_note(stage, record, root=ROOT, episode=None):
    """A sentence when a finished stage was built with different code, else None. Records from before
    the code was tracked carry no digest and say nothing."""
    if record and record.get("code") and record["code"] != code_digest(stage, root, episode):
        return f"built with older {stage} code; --force --only {stage} to redo it with the current code"
    return None


def _digest_key(path, root=ROOT):
    """How a file is named inside the digest: its repo-relative path when it has one, so two
    files called claims.json in different directories never hash alike. Paths outside the repo
    (a test fixture in /tmp) keep their full path, which is unique by construction."""
    path = Path(path)
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def digest(paths, root=ROOT):
    h = hashlib.sha1()
    for p in paths:
        p = Path(p)
        h.update(_digest_key(p, root).encode())
        h.update(p.read_bytes() if p.is_file() and p.stat().st_size < 200_000_000 else
                 (str(p.stat().st_size) + str(p.stat().st_mtime_ns)).encode() if p.is_file() else b"-")
    return h.hexdigest()


def contract(stage):
    """The stage's declared contract, for the gate registry (`workflow/gates.py`): what it
    reads, what it writes, and which gates judge it. Inputs/outputs are described, not
    listed — the file lists live in `inputs_of` / `outputs_of` above, and this stays
    the human-readable half."""
    return {
        "script": {"reads": "script, chapters, claims, sources, style contract",
                   "writes": "qc/script-qc[-en].json",
                   "gates": ["script-gate"]},
        "narration": {"reads": "script, episode.json, narration adapter (Kokoro or the episode's Piper script)",
                      "writes": "vo/manifest[-en].json + wav files",
                      "gates": ["narration-manifest"]},
        "shots": {"reads": "vo/manifest[-en].json, archive.json, script/shots-hint.json",
                  "writes": "shots[-en].json (kept if the author wrote one)",
                  "gates": ["shot-coverage", "archive-evidence"]},
        "captions": {"reads": "vo/manifest[-en].json, shot table",
                     "writes": "vo/captions[-en].srt, word_timing[-en].json, mouth_timing[-en].json (cast episodes)",
                     "gates": ["caption-coverage"]},
        "lengths": {"reads": "vo/manifest[-en].json, shot table",
                    "writes": "shot_lengths[-en].json",
                    "gates": ["lengths-match"]},
        "plan": {"reads": "shot_lengths[-en].json, shot table, vo/manifest[-en].json, scenes.json",
                 "writes": "storyboard[-en].json (or storyboard-brief.md, then the stage blocks)",
                 "gates": ["storyboard-valid", "archive-mix", "sentence-image",
                           "moves-presets", "count-up-word", "hidden-layer-accent"]},
        "ingest": {"reads": "archive.json, shot table",
                   "writes": "renders/archive/<shot>.mp4",
                   "gates": ["archive-rights", "archive-ingest"]},
        "render": {"reads": "storyboard[-en].json, shot_lengths[-en].json, word_timing[-en].json, mouth_timing[-en].json",
                   "writes": "renders/3d[-en]/<beat>.mp4 for every 3D beat",
                   "gates": ["beat-renders-present", "framing-reports"]},
        "assemble": {"reads": "vo/manifest[-en].json, shot table, shot_lengths[-en].json, storyboard[-en].json, beat renders",
                     "writes": "<episode>[-en].mp4",
                     "gates": ["assemble-complete", "sound-first-cues"]},
        "qc": {"reads": "<episode>[-en].mp4 and every artefact the gates measure",
               "writes": "qc/qc-report[-en].json",
               "gates": ["episode-qc", "keyframes-word-lock", "keyframes-still"]},
    }[stage]
