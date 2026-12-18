# Rejected fixes — canada-ai-cyber-fern (English master)

Every fix that was considered and rejected, with the reason, so it is not
proposed again. Newest first.

## 2026-12-18 — Keyframes phase A/B

- **Loosen known cuts/min from 20 to ~26 to silence the rhythm warning.**
  Rejected. The Fern measured distribution is ~13.7 cuts/min median with a
  denser hook; 23.66 known cuts/min throughout a 7.5-minute film is hook
  density with no normalisation. Instead 42 cut boundaries in the hook,
  document, server and scale beats became anchor transforms (camera travels
  node to node, anchor stays in frame), bringing known cuts under the
  existing ceiling editorially. The one threshold that did move,
  `max_shot_seconds` 20 → 24, is documented in style.json: it contradicted
  the house rule that a held explanatory shot runs at least 20 s, and the
  reference held shots run 53–228 s.
- **Run the authentic REA (JuneYaooo/rea-video) pipeline on Keyframes videos.**
  Not run. It was blocked by a runtime security notice despite approval;
  recorded here and in the phase A/B report, not worked around.
- **Warm #e0a458 as the document highlight / scale fill colour.** Rejected:
  the canonical accent #d9822b is the hidden/critical layer everywhere
  (document highlight, server drawer cards, scale fill, label leader);
  warm is the practical-light step only. Two golds meaning the same thing
  is palette drift with extra steps.
- **Zero cuts, Keyframes-style, for the whole episode.** Rejected for
  long-form: a change of world (map, campus, archive) is a structural cut.
  Anchor-and-transform applies where the object stays: document, server,
  scale, hook pages.
- **210–230 wpm narration.** Rejected for long-form; Fern ~165 wpm stands.
  The Keyframes pace is a Shorts format number.
- **Static "125,000 documents" label in the hook.** Replaced by a count-up
  tied to the word "thousand" (0.7 s ease-out, final value held), so the
  number is an event on its word, not a caption after it.
- **Bare `word:Known` / `word:weaknesses` in beat-10.** Both occur twice in
  the beat; the label meant u018's "Known gaps", the highlight u017's
  "already known weaknesses". Fixed as `word:Known@u018` and
  `word:weaknesses@u017`; bare ambiguous anchors now warn in QC.
