---
name: remove-complexity-audit
description: "Audit prompt: find unnecessary complexity, duplicated logic and outdated assumptions, propose minimal removals with evidence, preserve behaviour. Plus Fable 5.2 workflow notes (progressive disclosure, Insights runs, conflicting files, user stories). Use when a part of the codebase feels overgrown, before adding a feature, or after a long build."
allowed-tools: Read, Write, Edit, Glob, Grep
---

# Remove-complexity audit

Asking what to remove is as useful as asking what to add. This skill is the audit
prompt for that question, plus the workflow notes that make audits cheap to repeat.
It removes complexity. It never removes behaviour, and it never loosens a rule.

Sources: the Fable 5.2 audit prompt (@griffinwooldridge1, 2026-11-15) and the Fable 5.2
workflow optimisations (@sheni_icg, 2026-11-10) in
`~/workspace/your_files/instagram-production-techniques.txt`.

## The audit prompt

Use this prompt, verbatim in substance, when asking Claude (or any agent) to audit a
part of the codebase. Scope it to named files or directories; an unscoped "audit
everything" returns a shallow list.

> Audit `<scope: files or directories>` for unnecessary complexity. For each finding,
> give: (1) the location (file and line or function), (2) the evidence (what is
> duplicated, dead, or assumed, quoted or counted, not asserted), (3) the minimal
> removal or simplification proposed, (4) what behaviour it preserves and how that
> is verified (which test, which command). Propose removals only. Do not propose new
> features, refactors for style, or renames. Do not touch tests' assertions to make a
> removal pass, and do not loosen any QC gate, threshold, or validation rule.
> Rank findings by evidence strength, strongest first. If a finding's evidence is
> weak, say so and put it last. End with the removals you would NOT make, and why.

## What counts as a finding

- **Duplicated logic**: the same behaviour implemented twice (or more), where one call
  site could serve both. Evidence: the two implementations quoted side by side, and
  the tests that cover each.
- **Dead code**: code with no callers, no tests, and no reachable path. Evidence: a
  grep showing zero references, plus the test run that still passes without it.
  Storyloom has removed dead code this way before (see `docs/COMPLETION-PLAN.md`
  phase 9 and `.memory/STATE.md` 2026-11-18 cleanup: pilot chain, Carrington,
  gemini_pipeline, blender-upgrade tools, `.superpowers` before-copies, `media/texts`,
  shared `when`/`default_shots`, one `_relative_posix`, stale docstrings; stills
  pixel-identical before and after, PSNR inf).
- **Outdated assumptions**: code that assumes something no longer true (an old episode
  shape, a retired tool, a quota that changed, a format that moved). Evidence: the
  assumption quoted, and the current fact that contradicts it.
- **Unnecessary complexity**: a general mechanism serving one case, a layer that adds
  indirection without a second user, a flag that is never set to its other value.
  Evidence: the count of users of the mechanism (one is a smell, not proof), and the
  simpler shape proposed.
- **Conflicting files**: two files that say different things about the same rule,
  threshold, or behaviour (see "Auditing conflicting files" below). Evidence: both
  passages quoted.

## What never counts as a finding

- A QC gate, threshold, validation rule, or check being "too strict". Strictness is
  not complexity. If a gate fails, the code or the content is wrong, not the gate.
- A test. Tests are evidence, not overhead. A removal that needs a test changed to
  pass is not a removal.
- A comment that carries real information (`antislop-code`: keep comments that explain
  business rules, edge cases, assumptions, and limitations).
- Anything whose removal would change behaviour without a test proving otherwise.

## The rejection: "loosen hard rules"

The Fable 5.2 workflow reel (@sheni_icg) includes a tip to "loosen hard rules".
**This skill explicitly rejects that tip.** It conflicts with Storyloom's standing
rule: never loosen a QC gate to pass. A hard rule that is inconvenient is doing its
job. If a hard rule blocks legitimate work, the work or the rule's scope is discussed
with the owner; the rule is never quietly relaxed inside an audit, a refactor, or a
repair round. Any audit output that proposes loosening a rule is rejected as a whole
finding, and the rejection is noted in the audit report.

## How to run an audit

1. **Scope it.** Name the directories or files. One audit, one scope. A scope that
   covers the whole repo returns noise.
2. **Run the prompt.** The agent reads the scope and the tests that cover it. It does
   not edit anything yet.
3. **Check the evidence.** For each finding, verify the quoted evidence yourself:
   open the file, run the grep, run the test. An unverified finding is not a finding.
4. **Apply the smallest removals first.** One removal, then the tests. Storyloom's
   convention from the 2026-11-18 cleanup: verify before and after (stills
   pixel-identical, tests green) before moving to the next removal.
5. **Report.** What was removed, what was kept and why, and what was rejected
   (including any "loosen the rules" proposal, rejected with this skill cited).
6. **Do not commit on the audit's say-so.** Commit only when the owner asks, as usual.

## Fable 5.2 workflow notes

From @sheni_icg (2026-11-10). These are workflow habits, not code changes. The
"loosen hard rules" tip from the same reel is rejected above; everything below is kept.

### Progressive disclosure (three instruction levels)

Instructions live at three levels, and each level sees only what it needs:

1. **Always-on (short):** the standing rules that govern every session (free only,
   keys in env, never loosen a gate, one Blender run at a time). These live in
   `AGENTS.md` / `CLAUDE.md` and in skill frontmatter.
2. **On-demand (skill):** the detailed guidance for one kind of work, loaded when
   that work starts (this skill, `story-film`, `video-system`, `motion-lint`).
   A skill is loaded, not pasted into every prompt.
3. **Reference (docs):** the deep material (research notes, production guide, STATE
   history) consulted when a decision needs its background, not read in full each time.

If a prompt repeats level-2 or level-3 material at level 1, it is too long, and the
audit prompt above is the tool to shorten it. If a session keeps re-reading the same
reference, that reference belongs one level up.

### Claude Code Insights runs

Run Claude Code Insights (or the equivalent review of session history) regularly over
recent work, and ask it for: repeated questions the agent had to ask, instructions
that were ignored or worked around, and files that were read in every session but
changed in none. Those three are the signal for what to promote, clarify, or delete.
An Insights run that recommends loosening a rule is treated as the rejected tip above:
noted, not applied.

### Auditing conflicting files

Regularly audit for files that contradict each other: two docs stating different
thresholds, a skill and a script disagreeing on a format, STATE history describing a
rule the code no longer enforces. Method: pick one fact (a threshold, a file format,
a gate), grep for every statement of it, and list the statements side by side. The
newest statement does not automatically win; the owner decides, and the losing
statement is corrected or deleted, not left to confuse the next session.
`.memory/STATE.md` explicitly marks older entries as retained history; treat dated
entries as history unless the current section reaffirms them.

### Structuring work as user stories

Structure work as user stories: as a `<role>`, I want `<outcome>`, so that `<reason>`.
A story names the person, the outcome, and the reason; a task list names only the
work. Use stories for planning a feature or an episode pass, not for one-line fixes.
A story without a reason is a task wearing a costume, and it gets rewritten, not filed.

## Non-negotiables

- **Preserve behaviour.** Every removal proves preservation with a test run or a
  before/after comparison. No proof, no removal.
- **Never loosen a QC gate.** Not in the audit, not in the fix, not as a side effect.
  The "loosen hard rules" tip is rejected, every time, by name.
- **Evidence over assertion.** A finding without quoted evidence is a hunch. Rank
  by evidence strength, weakest last.
- **Minimal removals.** The smallest change that removes the complexity. No
  opportunistic refactors riding along with a removal.
- **Free only, keys in env.** An audit never proposes a paid tool to replace removed
  code, and never moves a key into code.

## Checklist

- [ ] Scope named (files / directories), one scope per audit.
- [ ] Every finding has location, quoted evidence, minimal removal, and verification.
- [ ] Findings ranked by evidence strength; weak findings marked as weak.
- [ ] No finding proposes loosening a gate, threshold, or validation rule (any such
      proposal rejected by name, citing this skill).
- [ ] Removals applied one at a time, tests green after each.
- [ ] Report lists removed, kept, and rejected items, with reasons.
- [ ] No commit unless the owner asks.
