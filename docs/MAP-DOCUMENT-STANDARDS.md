# Map and document standards

## Geographic map
- Default data: Natural Earth (public domain). City scale: Blosm base
  (OSM, ODbL attribution). Schematic maps carry a visible SCHEMATIC tag.
- Every map shows coastlines, borders, at least one place label and a
  scale cue. North stays up unless the beat declares otherwise.
- Country-to-city is one continuous camera move, not a cut.
- Routes draw in accent colour in narration time; labels pin to anchors
  with leader lines and plates, never clipped by the frame edge.
- Disputed borders: record source and date in the archive.

## Document
- Show the whole document, highlight the one phrase that matters,
  provenance visible (outlet, date, page). The viewer sees the source;
  they do not read the document.
- Highlight sweep lands on the spoken word (exact word timing).
- Redaction and stamps are declared primitives, not decoration.
- Archive evidence plays only under a line that names it. Place-
  establishing archive needs author hint, named place, visible date
  label and editorial note.

## How a beat declares them (round 2 integration, 2026-12-16)
- `geo-map` scene (tools/blender/models/geo_map.py): Natural Earth Canada,
  views country/region/city/route, anchors canada/ontario/ottawa/toronto/
  montreal, actions highlight/pulse/route. Params: route corridor|none,
  highlight canada|ontario, labels bool.
- `document-viewer` scene (tools/blender/models/document_viewer.py):
  synthetic reconstruction sheet stamped as such, views
  wide/page/phrase/punch/source, anchors title/phrase/source/stamp,
  actions highlight/punch/redact. Params: title, body lines, highlight
  phrase (must appear in body), source, date, stamp, redactions.
- Every beat declares `environment` (studio/campus/office/server/document/
  map/street/stage, or null for a declared void); storyboard_beats passes
  it to look.shoot, which dresses foreground/midground/background/practicals.
- Cast is declared per beat: `cast: [{"role": "official", "lead": true,
  "screen": [u, v], "height": 0.34}]` (roles in characters.CAST). A role
  without `screen` is already in the scene set (people-row row, campus
  plaza). people-row `params.roles` must match its declared cast.
- A narration line can split visuals in shots[-en].json:
  `"split": [{"kind": "archive", "name": "ottawa-2014", "seconds": 5.8},
  {"kind": "3d", "name": "beat-02b"}]` — place-establishing archive for
  its first seconds only, then the map/document beat under the same line.
  Shot lengths, word timing, captions, QC timeline and the segment cutter
  all read the split; the archive is judged at its real screen time.
