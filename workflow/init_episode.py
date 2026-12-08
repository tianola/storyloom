import json
import re
import shutil
from pathlib import Path

from workflow.archive import paths as archive_paths
from workflow.capabilities import (
    format_findings, preflight, required_failures,
)
from workflow.config import (
    EPISODE_PHASES, pattern_library, style_contract,
)
from workflow.episode import lang_suffix, rollout_seed
from workflow.skills import skills_home, skills_map

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
PHASES = EPISODE_PHASES
TEMPLATES = {"sources.md": "research", "beat-sheet.md": "story", "narration.md": "script"}


def init_episode(root: Path, slug: str, title: str, *, host=None, lang="en") -> Path:
    """Scaffold an episode in one language only: English by default
    (script/narration-en.md), Greek with lang="el" (script/narration.md).
    No run scaffolds both — the other language is authored by translating,
    not by duplicating the seed."""
    suffix = lang_suffix(lang)  # ValueError for anything but el/en
    if not SLUG.fullmatch(slug):
        raise ValueError("slug must be lowercase kebab-case")
    if not title.strip():
        raise ValueError("title is required")
    repo_root = Path(__file__).resolve().parents[1]
    # Validated before the directory exists: an episode built against a half-written
    # pattern library would carry the gap into every beat brief made from it.
    pattern_library(repo_root)
    # The skill map is checked only where the skills exist to check against. The Qoder skills
    # live on the production PC; a machine without ~/.qoder never had them, and refusing to
    # create an episode there would make the pipeline unusable off the PC for a check that
    # has nothing to do with producing a film. A machine that *has* the root but whose map is
    # broken still refuses — absent is not broken, and the two must not be confused.
    if skills_home() is None:
        print("warning: no agent skills installed on this machine (~/.qoder/skills); "
              "the skill map was not checked", flush=True)
    else:
        skills_map(repo_root)
    # The archival layer is seeded from the contract's own paths, so a renamed archival file
    # moves the seed with it instead of leaving the validator reading a name nobody wrote.
    archival = archive_paths(style_contract(repo_root))
    # And so would a machine that cannot run the stages. A build is hours long and the
    # cost of discovering a missing binary at the encode is the whole of it, so the
    # preflight is a stop, not a warning: no directory, no episode, nothing to salvage.
    failures = required_failures(preflight(repo_root, host=host))
    if failures:
        raise ValueError("preflight refused this episode - required capabilities unavailable: "
                         + ", ".join(sorted({finding.capability for finding in failures}))
                         + "\n" + format_findings(failures))
    episode = Path(root) / slug
    episode.mkdir(parents=True, exist_ok=False)
    for phase in PHASES:
        (episode / phase).mkdir()
    # No workflow copies are seeded into the episode. patterns.json, skills.json and
    # capabilities.json used to be copied here, but no tool reads the episode-local copies —
    # they were stale snapshots from birth, and a renamed workflow file would leave the
    # validator reading a name nobody wrote. workflow/ is the single source; the episode
    # carries only its own authoring.
    (episode / "episode.json").write_text(json.dumps({
        "slug": slug, "title": title.strip(), "language": "English" if lang == "en" else "Greek",
        "workflow_version": 3, "duration_target_seconds": [600, 900],
        "archive": {"enabled": True},
        # Declared empty rather than guessed: the three values name the script that draws this film's
        # beats, the luma table its QC compares against and the beats a bare `finish` re-cuts, and a
        # seed copying them from the last episode would render that film into this one. The queue
        # refuses the empty state by key, so the author is told to fill them in.
        "rollout": rollout_seed()
    }, indent=2) + "\n", encoding="utf-8")
    (episode / "assets/license-manifest.json").write_text("[]\n", encoding="utf-8")
    # Two empty files rather than none. An episode that has not chosen its archival shots yet
    # and an episode whose record file went missing are different states, and only a file on
    # disk tells them apart; the mix rule reads the first as a finding and the second as a gap.
    (episode / archival["records_filename"]).write_text("{}\n", encoding="utf-8")
    ledger_path = episode / archival["ledger_filename"]
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text("[]\n", encoding="utf-8")
    template_root = Path(__file__).with_name("templates")
    for filename, phase in TEMPLATES.items():
        # The narration template is the only per-language seed: it lands as
        # narration-en.md for an English episode, narration.md for a Greek one.
        # sources.md and beat-sheet.md are language-independent and are not suffixed.
        target = f"narration{suffix}.md" if filename == "narration.md" else filename
        shutil.copyfile(template_root / filename, episode / phase / target)
    return episode


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Initialize a documentary episode workflow.")
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--lang", choices=["el", "en"], default="en",
                        help="language to scaffold: English is the default "
                             "(script/narration-en.md); el scaffolds the Greek script/narration.md")
    args = parser.parse_args()
    init_episode(args.root, args.slug, args.title, lang=args.lang)
