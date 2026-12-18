"""Document viewer primitive: a whole sheet, one phrase highlighted, redactions, source card.

The default sheet is our own synthetic reconstruction written from verified claims
of the Canada episode (late-November announcement, NEXCOL breach, about 125,000
documents affected, about 4,600 notified, AI-enabled tools wording). It is not a
copy of any real document: the header and the stamp say RECONSTRUCTION, and the
source card names the public statement the wording is rebuilt from. A storyboard
can pass its own `body` lines, `highlight` phrase, `source` and `date`; the
highlight bar is measured from the real text objects, so the sweep lands exactly
on the phrase the narration names.
"""
import math

DEFAULT_TITLE = "Government networks: update"
DEFAULT_SOURCE = "Government of Canada public statement"
DEFAULT_DATE = "2 December"
DEFAULT_HIGHLIGHT = "125,000 documents were affected"
DEFAULT_STAMP = "RECONSTRUCTION"
DEFAULT_BODY = [
    "Unauthorised activity was found in",
    "federal government networks in late",
    "November. Officials later confirmed",
    "that NEXCOL, the export-permit portal,",
    "was breached.",
    "",
    "About 125,000 documents were affected,",
    "and roughly 4,600 people and",
    "organisations were notified.",
    "",
    "The activity appeared to involve",
    "actors using AI-enabled tools. The",
    "statement did not say a model acted",
    "alone, or that data was removed.",
]


def find_highlight(body, phrase):
    """(line_index, char_start, char_end) of `phrase` in body lines, or None.

    Matching is case-insensitive and ignores a trailing comma/period difference
    only insofar as the phrase itself is searched verbatim first.
    """
    if not phrase:
        return None
    needle = phrase.strip().lower()
    for i, line in enumerate(body):
        at = line.lower().find(needle)
        if at >= 0:
            return (i, at, at + len(needle))
    return None


def redaction_spans(body, count, highlight_line=-1):
    """Deterministic (line, start_frac, width_frac) bars, never over the highlight.

    Bars land on long lines spread through the sheet, the way a released document
    hides names and file numbers while the sentence that matters stays readable.
    """
    count = max(0, min(4, int(count)))
    candidates = [i for i, line in enumerate(body)
                  if len(line) >= 24 and i != highlight_line]
    if not candidates or count == 0:
        return []
    picks = []
    for k in range(count):
        idx = candidates[round(k * (len(candidates) - 1) / max(1, count - 1))] if count > 1 \
            else candidates[len(candidates) // 2]
        if idx not in picks:
            picks.append(idx)
    spans = []
    for k, i in enumerate(picks):
        start = 0.08 + 0.22 * (k % 3)
        spans.append((i, start, 0.34))
    return spans


try:
    import bpy

    import kit
    import look
except ImportError:  # pure-Python test import: text logic only
    bpy = kit = look = None


def scene(Set, f):
    """Build the `document-viewer` scene function bound to scenes.Set / scenes.f."""

    def document_viewer(p, sec):
        """One sheet whole, zoom to the phrase: highlight sweep, redactions, source card."""
        if bpy is None:
            raise RuntimeError("document_viewer scene needs Blender")
        s = Set(sec)
        title = str(p.get("title", DEFAULT_TITLE))[:64]
        source = str(p.get("source", DEFAULT_SOURCE))[:64]
        date = str(p.get("date", DEFAULT_DATE))[:32]
        stamp_text = str(p.get("stamp", DEFAULT_STAMP))[:24]
        phrase = str(p.get("highlight", DEFAULT_HIGHLIGHT))
        body = [str(line)[:52] for line in p.get("body", DEFAULT_BODY)][:16]
        found = find_highlight(body, phrase)
        hl_line = found[0] if found else -1

        paper_mat = kit.mat("doc-paper", (0.88, 0.87, 0.84), roughness=0.85)
        ink = kit.mat("doc-ink", (0.035, 0.04, 0.05), roughness=0.7)
        ink_dim = kit.mat("doc-ink-dim", (0.30, 0.32, 0.35), roughness=0.75)
        accent = look.neon("doc-accent", look.ACCENT, 1.5)  # canonical #d9822b
        marker_mat = look.neon("doc-marker", look.ACCENT, 0.65,
                               base=(0.42, 0.20, 0.03))
        black = kit.mat("doc-redact", (0.008, 0.008, 0.01), roughness=0.55)
        card_mat = kit.mat("doc-card", (0.045, 0.055, 0.07), roughness=0.65)
        card_ink = kit.mat("doc-card-ink", (0.93, 0.94, 0.95), roughness=0.6, emission=0.7)

        tilt = math.radians(-13)
        face = (math.radians(90), 0, 0)  # text standing on the sheet, facing the camera
        parts = [kit.box("doc-paper", (0, 0, 0), (4.6, 0.04, 6.5), paper_mat, bevel=0.01)]
        parts.append(kit.box("doc-header-band", (0, -0.026, 2.92), (4.6, 0.012, 0.14),
                             accent, bevel=0))
        parts.append(kit.flat_text("doc-kicker", "PUBLIC STATEMENT - RECONSTRUCTION",
                                   (-2.02, -0.04, 2.58), 0.17, ink_dim, rot=face, align="LEFT"))
        title_ob = kit.flat_text("doc-title", title, (-2.02, -0.04, 2.16), 0.34, ink,
                                 rot=face, align="LEFT")
        parts.append(title_ob)
        parts.append(kit.box("doc-rule", (0, -0.026, 1.82), (4.05, 0.012, 0.025), ink_dim,
                             bevel=0))

        size, leading, left, top = 0.185, 0.335, -2.02, 1.42
        marker = None
        phrase_z = top
        for i, line in enumerate(body):
            z = top - i * leading
            if not line:
                continue
            if found and i == hl_line:
                phrase_z = z
                before, hit, after = line[:found[1]], line[found[1]:found[2]], line[found[2]:]
                x = left
                for tag, chunk in (("before", before), ("hit", hit), ("after", after)):
                    if not chunk:
                        continue
                    ob = kit.flat_text(f"doc-line-{i}-{tag}", chunk, (x, -0.045, z), size,
                                       ink, rot=face, align="LEFT")
                    bpy.context.view_layer.update()
                    if tag == "hit":
                        width = ob.dimensions.x
                        marker = kit.box("doc-marker", (x, -0.030, z),
                                         (width + 0.10, 0.012, size * 1.55), marker_mat,
                                         bevel=0)
                        marker.scale[0] = 0.001
                        parts.append(marker)
                        marker_home = (x, width + 0.10)
                    parts.append(ob)
                    x += ob.dimensions.x
                    if chunk.endswith(" "):
                        x += size * 0.35  # flat_text trims the trailing space
            else:
                parts.append(kit.flat_text(f"doc-line-{i}", line, (left, -0.04, z), size,
                                           ink, rot=face, align="LEFT"))
        if marker is None:  # phrase not in body: mark the middle line, never crash a beat
            phrase_z = top - (len(body) // 2) * leading
            marker = kit.box("doc-marker", (left, -0.030, phrase_z), (3.4, 0.012, size * 1.55),
                             marker_mat, bevel=0)
            marker.scale[0] = 0.001
            marker_home = (left, 3.4)
            parts.append(marker)

        # redaction bars, swept in by the `redact` action
        bars = []
        for k, (line_i, start_frac, width_frac) in enumerate(
                redaction_spans(body, p.get("redactions", 2), hl_line)):
            z = top - line_i * leading
            width = 4.05 * width_frac
            x = left + 4.05 * start_frac
            bar = kit.box(f"doc-redact-{k}", (x, -0.052, z), (width, 0.014, size * 1.35),
                          black, bevel=0)
            bar.scale[0] = 0.001
            bars.append((bar, x, width))
            parts.append(bar)

        stamp = kit.flat_text("doc-stamp", stamp_text, (0.85, -0.055, -1.95), 0.30, accent,
                              rot=(math.radians(90), math.radians(-13), 0))
        parts.append(stamp)
        footer = source.replace(" public statement", "").replace(" for Cyber Security warning", "")
        parts.append(kit.flat_text("doc-footer", f"{footer} - {date}",
                                   (-0.55, -0.04, -2.45), 0.13, ink_dim, rot=face,
                                   align="LEFT"))

        sheet = kit.group("doc-sheet", parts)
        sheet.location = (0.35, 0, 3.55)
        sheet.rotation_euler = (tilt, 0, 0)

        # source card: provenance as an object in the set, bottom left of the sheet
        card_parts = [kit.box("doc-source-card", (0, 0, 0), (3.5, 0.10, 1.05), card_mat,
                              bevel=0.03),
                      kit.box("doc-source-edge", (-1.72, -0.03, 0), (0.07, 0.06, 1.05),
                              accent, bevel=0),
                      kit.flat_text("doc-source-label", "SOURCE", (-1.5, -0.09, 0.30),
                                    0.17, accent, rot=face, align="LEFT"),
                      kit.flat_text("doc-source-name", source, (-1.5, -0.09, -0.02),
                                    0.20, card_ink, rot=face, align="LEFT"),
                      kit.flat_text("doc-source-date", date, (-1.5, -0.09, -0.34),
                                    0.17, card_ink, rot=face, align="LEFT")]
        card = kit.group("doc-source", card_parts)
        card.location = (-4.1, -1.35, 0.72)
        card.rotation_euler = (math.radians(-8), 0, math.radians(4))

        hold = kit.box("doc-phrase-hold", (0.35, -0.10, 3.55 + phrase_z), (4.3, 0.01, 1.15),
                       ink, bevel=0)
        hold.hide_render = True
        hold["hold_box"] = True

        # pins follow the sheet/card transforms (tilt included), so a label
        # leader stays on the phrase it names when the sheet moves
        s.pin("title", (0.6, -0.55, 5.85), sheet, hold=[title_ob])
        s.pin("phrase", (0.35, -0.15, 3.55 + phrase_z), sheet, hold=[hold])
        s.pin("source", (-4.1, -1.45, 0.82), card, hold=[card_parts[0]])
        s.pin("stamp", (1.2, -0.35, 1.75), sheet)

        def sweep(bar, home_x, width, t0, t1):
            bar.keyframe_insert("scale", frame=f(t0))
            bar.keyframe_insert("location", frame=f(t0))
            bar.scale[0] = 1.0
            bar.location[0] = home_x + width / 2
            bar.keyframe_insert("scale", frame=f(t1))
            bar.keyframe_insert("location", frame=f(t1))

        def highlight_(t0, t1):
            sweep(marker, marker_home[0], marker_home[1], t0, t1)
            kit.pulse(marker_mat, [(f(t0), 0.65), (f(t1), 1.15)])

        def redact_(t0, t1):
            if not bars:
                return
            each = (t1 - t0) / len(bars)
            for k, (bar, x, width) in enumerate(bars):
                sweep(bar, x, width, t0 + k * each, t0 + (k + 1) * each)

        def punch_(t0, t1):
            """Evidence punch preset, with the `punch` view: stamp lands, source card
            slides in. Pair it with `highlight` timed on the phrase for the full move."""
            span = t1 - t0
            kit.appear(stamp, f(t0), f(t0 + span * 0.35))
            kit.move(card, f(t0 + span * 0.25), f(t1), (0.35, -0.15, 0.12))

        s.action("highlight", highlight_, at=0.30, span=1.4)
        s.action("redact", redact_, at=0.12, span=1.6)
        s.action("punch", punch_, at=0.58, span=2.0)

        s.view("wide", (-0.2, 0, 3.2), 15.5, -97, 4.4)
        s.view("page", (0.35, 0, 3.45), 12.8, -92, 4.6)
        s.view("phrase", (0.2, -0.1, 3.55 + phrase_z), 6.2, -86, 3.75 + phrase_z)
        s.view("punch", (0.15, -0.1, 3.55 + phrase_z), 5.0, -88, 3.68 + phrase_z)
        s.view("source", (-3.4, -1.0, 1.0), 6.4, -108, 2.1)
        s.lens, s.floor_grid, s.gain = 45.0, 0.9, 2.0
        return s

    return document_viewer
