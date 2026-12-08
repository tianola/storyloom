You plan the 3D pictures of a narrated documentary that tells a story.

Return ONE JSON object: {"beats": {"<beat name>": {...}, ...}}, one entry for every beat below and no other.
Each beat entry:
  "scene":   a scene name from the catalog
  "params":  optional, only parameters that scene declares
  "cut":     "travel" (default: one continuous camera move through the scene's views, no cuts) for explaining how
             something works; "montage" (quick 1-2.5 s cuts between views and close-ups) for the hook and moments of
             tension or surprise; "steady" (a cut every 4-5 s) rarely
  "shots":   optional [{"view": "<view>" or "at:<anchor>", "to": "<view to travel to>", "start": seconds}]; leave out to use "cut"
  "labels":  up to 4 [{"text": "<=32 chars", "anchor": "<anchor of that scene>", "at": fraction of the beat (0-1), or "word:<a word the narrator says>"}]
  "actions": optional [{"name": "<action of that scene>", "at": fraction or "word:<w>"}]
  "hud":     optional [{"text", "screen": [u, v], "at"}] for text fixed to the screen
  "counter": optional {"template": "${:,} billion", "from", "to", "screen": [u, v], "curve": "exp", "color": "warm"}
Rules: this is a story, not a slide deck. Stay in a place while the story stays there: neighbouring beats about the
same thing reuse the same scene with a different view or action instead of jumping to a new diagram per sentence.
Put the cast in the scene doing something (walking to the thing, reacting, waiting) rather than standing beside it.
Text is rare: label only a thing the viewer could not otherwise name, tie it to its word with "word:", and leave
numbers to the narrator; at most 2.0 labels/HUD/counters a minute and at most 1 chart beat in the film.
Never invent a number the narration does not say. Use only names that appear in the catalog.

SCENE CATALOG
- accelerator: A two-die accelerator package from above with four HBM stacks beside each die; weights stream from the stacks into the dies continuously. decode: the multipliers flash for an instant per token, then wait; prefill and batch: they stay busy (compute).
    params: mode: enum in ['decode', 'prefill', 'batch'] (default "decode") how busy the multipliers are; period: number (default 0.6) seconds between flashes in decode
    views: wide, memory, compute, bus
    anchors: bus, compute, joint, memory, package
    actions: compute
- asylum: 1865, night: a high wall with an arched gate under a flickering lantern; guards bring a man in, their shadows on the wall; a cell with a barred window, moonlight, a door that shuts. Violence is implied, never shown. The cell has a barred window with moonlight falling through it onto straw, a bucket, a stool and a chain.
    params: drag_from: number (default 0.12) the guards start walking him in (fraction); drag_until: number (default 0.55) they are through the gate (fraction); night_key: bool (default false) a night that reads: a cold moon fill, a stronger lantern key on the gate and on whoever stands before it, more exposure; assets: bool (default true) CC0 Poly Haven textures tinted into the palette, soft HDRI light and a few glTF props (false = the plain look)
    views: street, gate, cell, bars, cell-close, gate-near
    anchors: door, gate, lantern, window
    actions: door-shut
- bar-chart: Columns rising left to right; the last one is the point of the sentence.
    params: values: number[] (default []) column values; empty = a doubling curve
    views: wide, last
    anchors: first, last
    actions: grow
- batching: One fetch of the weights feeds many conversations at once, each getting its next token (share). single: one conversation only. cache: each conversation also keeps a growing column of notes and the memory fills toward its limit (adds the `cache` view).
    params: mode: enum in ['batch', 'single', 'cache'] (default "batch") what is shown; users: int (default 8) conversations; cycles: int (default 6) tokens produced
    views: wide, weights, users, cache
    anchors: cache, capacity, memory, user, weights
    actions: share
- bit-width: A weight written with sixteen bits shrinks to four (shrink); two lanes of the same width carry numbers to a chip, four times as many at four bits (flow).
    params: (this scene takes none: leave out "params")
    views: wide, number, lanes
    anchors: chip, narrow, number, wide
    actions: flow, shrink
- board: The explorer's evidence board, made physical: a cork board on a dark wall with the two clinic doors sketched on cards with their tallies, a calendar strip, the three hypothesis cards (AIR, POSITION, FEAR) pinned, struck and pulled down, and a desk below where the plan is laid out. The explorer is a storyboard cast member.
    params: stage: enum in ['h1', 'h2', 'h3', 'air', 'position', 'fear', 'h4'] (default "h1") h1 doors, tallies, calendar | h2 | h3 cards laid on the desk | air, position, fear that card pinned | h4 all three struck; the actions move it on
    views: h1-low34, h1-calendar, h2-close, h3-top, h4-ots, h4-turn, card-air, card-position, card-fear
    anchors: air, board, calendar, desk, fear, position
    actions: flip, lay, pin, pull
- bragg-mirror: A cut through a multilayer mirror: every boundary reflects a weak wave, all of them leave in step, and together they make one strong reflection.
    params: pairs: int (default 8) layer pairs drawn (3-12)
    views: wide, layers
    anchors: incoming, layers, molybdenum, silicon, reflected
    actions: reflect
- campus: A low headquarters building among trees, seen from the air.
    params: (this scene takes none: leave out "params")
    views: wide, low
    anchors: building
    actions: (this scene has none: leave out "actions")
- chip-factory: Inside a chip drawn as a factory floor: twelve desks of multipliers with workers (pixel-art sprites and glossy toy figures mixed), a memory tower far to the left, a road and a gate between them, a little truck carrying a glowing load of weights. Default: most workers doze, waiting; busy: every desk lit and every worker awake (prefill or a big batch). deliver: the truck drives from memory to the gate and the desks flash once.
    params: workers: enum in ['mixed', 'pixel', 'toy', 'basic'] (default "mixed") how the workers are drawn; busy: bool (default false) everyone working, desks lit; truck_x: number (default -4.2) where the truck stands on the road before any delivery; seed: int (default 3) which desks get which kind of worker; poses: string (default "") per-desk poses separated by | (sleep, wait, sit, work); empty = mostly asleep; guides: bool (default false) stand the explorer and the token by the road (cast does this per shot instead); word: string (default "cat") the token the guide token carries
    views: wide, workers, road
    anchors: desk, memory, truck, workers
    actions: deliver
- chip-teardown: A chip package that opens: quad flat pack, ball grid array, or a stacked AI package.
    params: package: enum in ['qfp', 'bga', 'ai'] (default "qfp") qfp = pin-lined chip; bga = chip on balls; ai = logic die with stacked memory; text: string (default "") marking printed on the lid; seed: int (default 4) random seed of the wire bonding
    views: wide, die, pins, balls, memory, logic
    anchors: balls, die, interposer, lid, logic, memory, package, pins
    actions: open
- compare: Labelled horizontal bars with their values. race: all grow at the same speed, so a short one finishes at once while a long one keeps going; grow: they rise together. A value lo-hi draws a range.
    params: items: string (default "") label:value:shown text, separated by |; mode: enum in ['race', 'grow'] (default "race") how the bars grow
    views: wide, start
    anchors: end, first, last
    actions: run
- cores-compare: Two processors side by side: a few big cores taking turns, many small ones at once.
    params: (this scene takes none: leave out "params")
    views: wide, few, many
    anchors: few, many
    actions: (this scene has none: leave out "actions")
- document: One sheet of paper with a short title and a line that gets marked.
    params: lines: int (default 12) text lines; mark: int (default 6) line that gets marked; title: string (default "") title above the text
    views: wide, mark
    anchors: mark, title
    actions: mark
- embedding-space: Words as points: a flat map with two coordinates lifts into a space (lift), more axes fan out for the thousands of directions (dims), an arrow and its numbers point to one word (point). Animals cluster together, far from machines.
    params: (this scene takes none: leave out "params")
    views: wide, flat, animals, machines
    anchors: apple, carburettor, cat, dog, origin
    actions: dims, lift, point
- experts: A mixture-of-experts layer: 128 expert blocks in a grid; for each token a router lights only four of them (route).
    params: experts: int (default 128) experts in the layer; pick: int (default 4) experts chosen per token; tokens: int (default 4) tokens routed; seed: int (default 2) random seed
    views: wide, router, grid
    anchors: expert, grid, router, token
    actions: route
- fiber-trip: A phone sends radio waves to a mast; from there the request runs as pulses of light down an optical fibre to a data centre (send); pulses come back (reply). With markers, distance ticks from 0 to 1,000 km stand along the fibre.
    params: markers: bool (default false) distance ticks along the fibre
    views: wide, phone, fibre, building
    anchors: building, fibre, mast, phone
    actions: reply, send
- flow-diagram: Boxes in a row joined by traces carrying light: how one stage feeds the next.
    params: nodes: string[] (default ["Input", "Process", "Output"]) box names left to right; anchors are node1..nodeN
    views: wide, first, last
    anchors: node1, node2, node3, node4, node5, node6
    actions: run
- formula: The resolution limit written out (smallest feature = k1 x wavelength / NA) with a knob under each term; the term being talked about lights up and its knob turns.
    params: highlight: enum in ['all', 'k1', 'lambda', 'na', 'none'] (default "all") which term lights up; all turns the three knobs in turn
    views: wide, terms, knobs
    anchors: cd, k1, lambda, na, knob-k1, knob-lambda, knob-na
    actions: light
- gpu-rack: A rack laid out like a GB200 NVL72: power shelves, ten and eight compute trays of four GPUs around nine switch trays, a copper cable spine at the back, liquid manifolds. pull: one tray slides out to show two GPUs and a CPU per board under cold plates; link: the spine lights; slice: the 72 GPUs light in groups; cool: coolant runs.
    params: (this scene takes none: leave out "params")
    views: wide, front, back, tray
    anchors: coldplate, compute, gpu, manifold, power, spine, switch, tray
    actions: cool, link, pull, slice
- graphics-card: A graphics card whose cooler lifts off to show the processor underneath.
    params: text: string (default "GPU") marking on the processor
    views: wide, gpu, connector
    anchors: connector, cooler, gpu
    actions: open
- grating-lens: Fine lines on a mask split light into a fan of beams; a lens that catches them rebuilds the lines on the wafer, a lens that misses them leaves an even glow.
    params: mode: enum in ['catch', 'miss', 'shorten', 'open'] (default "catch") catch: narrow fan, lines print; miss: wide fan, small lens, pattern lost; shorten: the fan narrows (shorter wavelength) until it is caught; open: the lens widens (bigger NA) until it catches the fan; light: enum in ['euv', 'duv'] (default "euv") colour of the light
    views: wide, lens, mask
    anchors: mask, fan, lens, wafer, straight
    actions: light
- hbm-stack: A high-bandwidth-memory stack beside a two-die GPU on a silicon interposer: a base logic die with DRAM dies on top joined by microbumps and through-silicon vias; it comes apart (explode) and the vias and interposer wires light (signal).
    params: layers: int (default 8) DRAM dies in the stack
    views: wide, stack, tsv, wires, gpu
    anchors: base, bumps, dram, gpu, interposer, joint, stack, tsv, wires
    actions: explode, signal
- heat-loop: A rack hands its heat to a coolant loop, a coolant distribution unit passes it to facility water, which runs to a mechanical-draft cooling tower where a little water evaporates and the vapour carries the heat away (flow, evaporate).
    params: (this scene takes none: leave out "params")
    views: wide, rack, tower, pipes
    anchors: cdu, pipes, plume, rack, tower
    actions: evaporate, flow
- layer-stack: Named slabs dropping onto each other, bottom first; one can be the highlighted layer.
    params: layers: string[] (default ["Hardware", "Platform", "Applications"]) slab names, bottom first; anchors are layer1..layerN; highlight: string (default "Hardware") the slab that glows; base: enum in ['chip', 'none'] (default "chip") what the stack sits on
    views: wide, top
    anchors: base, layer1, layer2, layer3, layer4, layer5
    actions: stack
- ledger: The clinic's death register open on a desk by an oil lamp. The pages hold tally crosses only, no legible names, dates or words, under two column marks (I, II) and, for the street-births comparison, a third column under a small drawn street. Action `tally` adds a cross.
    params: columns: enum in ['clinics', 'street'] (default "clinics") clinics = columns I and II | street = a third column under a drawn street; first: int (default 9) crosses in column I at the start; second: int (default 2) crosses in column II at the start; street: int (default 0) crosses under the drawn street (columns: street); adds: int (default 1) crosses added in column I over the beat (action tally); seed: int (default 3) where the crosses fall in each column
    views: ledger, ledger-street, ledger-clerk
    anchors: cross, page
    actions: tally
- light-path: The route the light takes through the machine: source, collector, illuminator mirrors, the mask, six projection mirrors, the wafer; the beam fades at every bounce.
    params: keep: number (default 0.7) fraction of light each bounce keeps (sets how fast the beam fades)
    views: wide, source, projection, mask
    anchors: source, collector, illuminator, mask, projection, wafer
    actions: travel
- line-chart: A line drawn across a dark board, optionally over a row of bars.
    params: points: number[] (default [9, 8.4, 8.7, 7.2, 7.5, 6.0, 6.3, 4.8, 5.1, 3.6, 3.9, 2.6]) line values (max 24); bars: number[] (default []) optional bars under the line; adds the `bars` anchor
    views: wide, end
    anchors: bars, line_end, line_start
    actions: draw
- litho-exposure: A projector in reverse: light through a mask, shrunk by the optics, prints the pattern into the resist on a wafer.
    params: light: enum in ['duv', 'euv'] (default "duv") colour of the light
    views: wide, wafer, mask
    anchors: light, mask, lens, resist, pattern
    actions: expose
- meeting-table: A diner booth with people around a table and an idea sketched on a napkin.
    params: count: int (default 3) people at the table
    views: wide, table
    anchors: table
    actions: idea
- model-layers: A model as a stack of layers of weights: a token's list of numbers rises through every layer, each lighting as it passes (pass); at one layer it looks back at earlier tokens, brighter links mattering more (attend).
    params: layers: int (default 36) number of layers
    views: wide, layer, attention
    anchors: attention, layer, stack, token, weights
    actions: attend, pass
- neural-network: A feed-forward network; signals sweep through it layer by layer.
    params: layers: int[] (default [4, 6, 6, 6, 3]) neurons per layer
    views: wide, input, output
    anchors: hidden, input, output
    actions: (this scene has none: leave out "actions")
- next-token: The last layer scores candidate next tokens as bars (score); one is picked and joins the sentence (pick); the model runs again and again, one token each time (loop).
    params: prefix: string (default "") the sentence so far; candidates: string (default "") token:probability pairs separated by |; choose: int (default 0) index of the picked candidate; next: string (default "") tokens appended by loop, separated by |
    views: wide, bars, sentence
    anchors: bars, chosen, model, sentence
    actions: loop, pick, score
- org-radial: One figure at the centre, everyone else in rings around it, each linked straight in.
    params: rings: int[] (default [16, 26, 18]) people per ring
    views: wide, centre
    anchors: centre, links, ring
    actions: spread
- pages: Front pages drifting past in the dark: attention, with nothing legible to quote.
    params: count: int (default 7) front pages drifting past
    views: wide, close
    anchors: front
    actions: (this scene has none: leave out "actions")
- people-row: One to six figures standing on a plinth: founders, a team, rivals.
    params: count: int (default 3) figures, 1-6; anchors are person1..personN; lead: int (default 2) index of the highlighted figure
    views: wide, lead
    anchors: person1, person2, person3, person4, person5, person6
    actions: (this scene has none: leave out "actions")
- photon-rain: Photons land at random on a grid of resist through a slot in a mask; each square brightens with what it caught, then the print develops: with few photons the line comes out ragged.
    params: photons: enum in ['few', 'many'] (default "few") about 4 or about 30 photons per square; seed: int (default 11) random seed
    views: wide, close
    anchors: line, tile, mask
    actions: develop, rain
- presenter-screen: A figure on a stage in front of a screen with a rising chart behind them.
    params: values: number[] (default [1, 1.3, 1.1, 2, 3.4, 6.2, 13, 27.5]) chart behind the presenter
    views: wide, presenter, screen
    anchors: peak, presenter
    actions: grow
- scale-compare: One block beside many: how much more, counted out in cubes.
    params: many: int (default 100) cubes in the large group
    views: wide, many
    anchors: many, one
    actions: fill
- scanner: A step-and-scan exposure: the mask and the wafer move in opposite directions, the mask four times faster, through a fixed curved slit of light with the projection optics between them; the wafer steps to the next 26 x 33 mm field and the scan runs back.
    params: (this scene takes none: leave out "params")
    views: wide, wafer, mask
    anchors: mask, slit, optics, wafer, field
    actions: scan
- server-racks: A row of server racks; one drawer slides out to show what is inside.
    params: count: int (default 3) racks in the row; pull: int (default 1) index of the rack whose drawer slides out
    views: wide, drawer
    anchors: drawer, racks
    actions: open
- statement: A field of posts moving like a slow wave: the backdrop for a line that carries no object.
    params: mood: enum in ['cool', 'warm'] (default "cool") colour of the field
    views: wide, low
    anchors: centre
    actions: (this scene has none: leave out "actions")
- timeline: Years along a rail; each marker lights as the story reaches it.
    params: events: string[] (default ["1993", "1999", "2006", "2012", "2024"]) marker names; anchors are event1..eventN
    views: wide, start, end
    anchors: event1, event2, event3, event4, event5, event6, event7, event8
    actions: run
- tin-source: The laser-produced-plasma source as laid out in a production scanner: tin droplets fly horizontally from a generator to a catcher; the CO2 laser comes up through the collector's central hole; a weak pulse flattens a droplet into a disc (flatten), the main pulse makes plasma and the upward-facing collector focuses its light to the intermediate focus above (ignite).
    params: (this scene takes none: leave out "params")
    views: wide, droplet, collector
    anchors: droplet, nozzle, catcher, laser, collector, plasma, focus
    actions: flatten, ignite
- token-stream: A chat window: the question at the top, the answer arriving one token at a time with an uneven rhythm (stream). With fetch, a strip below shows memory feeding a chip, one pulse per token.
    params: prompt: string (default "") the question; empty = 'Why does my cat sound like a carburettor?'; answer: string (default "") answer tokens separated by |, a leading space marks a new word; fetch: bool (default false) show the memory-to-chip strip (adds the `low` view and `memory`, `chip` anchors); seed: int (default 5) rhythm seed
    views: wide, close, low
    anchors: answer, chip, cursor, memory, prompt
    actions: stream, type
- tokenizer: A sentence breaks into tokens (split), each gets its id in the vocabulary (number), each id picks out a column of numbers (embed). Defaults are a real sentence and its OpenAI o200k token ids.
    params: tokens: string (default "") tokens separated by |; empty = the default sentence; ids: string (default "") ids separated by |, one per token
    views: wide, tokens, vector
    anchors: id, rare, sentence, token, vector
    actions: embed, number, split
- vienna: Vienna in the 1840s: plastered houses on cobbled streets, chimney smoke, lamps a lamplighter lights one by one, windows lighting house by house, people walking and greeting; the general hospital across the end of the main street with one open lit window where Semmelweis writes at his desk. The streets are dressed: shop awnings and signboards, shutters and balconies, a market with sellers and buyers, handcarts pushed along, barrels and crates by the doors, a pump, trees by the hospital, washing across the back streets, birds over the roofs, neighbours talking. The court has cobbles, a pump, benches, trees, a stretcher carried across, students talking; the assistant's room has books, papers, a candle and a bed; the dissecting room has jars on shelves, a basin and late students. Also framed: a view of the hospital gate from the street, framed for dawn light, with a birth on the cobbles just outside it; and in the dissecting room a student's scalpel lies at the edge of the sheet.
    params: time: enum in ['dusk', 'night', 'dawn', 'dusk>night', 'night>dawn'] (default "dusk>night") time of day; a>b changes over the beat; seed: int (default 7) which houses, colours and walkers; lit: number (default 0.6) share of window storeys that light; lights_from: number (default 0.05) windows start lighting at this fraction of the beat; lights_until: number (default 0.6) all lit windows are on by this fraction; lamps_from: number (default 0.08) the lamplighter starts at this fraction; lamps_until: number (default 0.55) the last lamp is lit at this fraction; walkers: int (default 8) people on the main street (the first two meet and greet); tint: number (default 0.55) brightness of the street people (dim at night); smoke: bool (default true) chimney smoke; groups: int (default 3) groups of two or three neighbours standing and talking by the house fronts; birds: bool (default true) a flock crossing over the roofs; assets: bool (default true) CC0 Poly Haven textures tinted into the palette, soft HDRI light and a few glTF props (false = the plain look); slip: bool (default false) the student's scalpel slips at the sheet's edge and a drop of blood spreads (action slip)
    views: aerial, roofs, street, hospital, window, court, doors, first-door, second-door, anatomy, market, street-low, room, desk, court-wide, pump, court-low, court-near, anatomy-close, jars, gate-approach, street-birth, scalpel, cut-hand
    anchors: first, hospital, jars, second, table, window, writer, scalpel
    actions: greet, slip
- wafer: A silicon wafer on its chuck; one die lifts out of the grid.
    params: (this scene takes none: leave out "params")
    views: wide, die
    anchors: die, wafer
    actions: lift
- ward: Vienna General Hospital, the First Obstetric Clinic, 1846: a long whitewashed ward (24 x 8 x 5 m) with a beamed ceiling, tall windows on one side letting in cool daylight, a worn plank floor. Two rows of seven iron beds with straw mattresses, a woman lying in most of them (pixel billboards, their faces worried or sad; a few beds stripped with folded linen), tin cups and jugs on small night tables, a crucifix on the far wall, a wash stand with basin and towel and a linen cupboard (water only: no chlorine yet), and by the door a table with the register and an oil lamp. A doctor and three students examine at the first bed, a midwife goes from bed to bed and stops to talk, a woman in labour is held up by a second midwife. Action bell: the priest carrying the viaticum and the altar boy ringing a bell come in at the far door and walk the aisle to a bed; the patients they pass turn their heads and look worried. Daylight by day; at dusk and night a few oil lamps are lit. Also framed: the Second Clinic's bed across the room, framed to match the first bed; a close on whoever stands at the door; the hands held against the window light; and a close on the hands at the door.
    params: time: enum in ['dawn', 'day', 'dusk', 'night', 'day>dusk', 'dusk>night'] (default "day") time of day; a>b changes over the beat (more oil lamps are lit at dusk and night); seed: int (default 5) which patients look which way, how the group talks; assets: bool (default true) CC0 Poly Haven textures tinted into the palette, soft HDRI light and a few glTF props (false = the plain look); door_swing: bool (default false) the corridor door becomes a real leaf that the hands push open and that swings shut (action door-swing); lie: enum in ['back', 'side'] (default "back") how the patients lie: on their backs, or all turned onto their side (pose lie-side); bell_route: enum in ['aisle', 'side'] (default "aisle") the priest's route: down the middle aisle past the beds (the bell rings), or by the side wall (quieter)
    views: ward-wide, ward-aisle, ward-bed, ward-door, ward-priest, second-bed, semmelweis-close, hands-window, semmelweis-hands, hands-door, sickbed
    anchors: basin, bed, bell, door, ledger, window
    actions: bell, door-swing
- wave-slit: A wave meets a gap: through a wide gap it carries straight on, past a narrow one it spreads out (diffraction).
    params: gap: enum in ['both', 'wide', 'narrow'] (default "both") which gap to show; both stacks wide above narrow
    views: wide, gap
    anchors: wide, narrow
    actions: (this scene has none: leave out "actions")
- wavelengths: Waves drawn to scale one above another, longest on top: how much shorter one wavelength is than another.
    params: values: number[] (default [436, 365, 248, 193, 13.5]) wavelengths in nm, top to bottom; anchors wave1..waveN; names: string[] (default []) label for each wave (default '<value> nm')
    views: wide, short
    anchors: wave1, wave2, wave3, wave4, wave5, wave6
    actions: draw
- wing: The morgue and the First Clinic's ward as one place, so one held shot follows the doctors from the dissecting table, down a corridor past the explorer, into the ward and to a mother's bed without a cut. The body on the table is Kolletschka's; the doctor and two students examine it and walk to the ward.
    params: time: enum in ['dawn', 'day', 'dusk', 'night', 'day>dusk', 'dusk>night'] (default "day") time of day; a>b changes over the beat (more oil lamps are lit at dusk and night); seed: int (default 5) which patients look which way, and the dissecting room's crowd; assets: bool (default true) CC0 Poly Haven textures and props (false = the plain look); walk_from: number (default 0.22) fraction of the beat when the walk out of the morgue starts; walk_to: number (default 0.8) fraction of the beat when the walk ends at the bed
    views: ward-wide, ward-aisle, ward-bed, ward-door, ward-priest, second-bed, semmelweis-close, hands-window, semmelweis-hands, hands-door, sickbed, wing-table, wing-door, wing-corridor, wing-ward-door, wing-aisle, wing-ward-bed, wing-hands
    anchors: basin, bed, bell, body, corridor, door, hands, jars, ledger, scalpel, table, window
    actions: (this scene has none: leave out "actions")
- wire-trip: A number fetched from a distant memory chip crawls down a long wire that warms as it passes to a multiplier (send); a number from the register next door arrives at once (local).
    params: (this scene takes none: leave out "params")
    views: wide, wire, multiplier
    anchors: memory, multiplier, register, wire
    actions: local, send

BEATS (name, seconds on screen, narration)
- beat-01 (29 s): Μια παραβίαση σε κυβερνητικό σύστημα του Καναδά επηρέασε περίπου εκατόν είκοσι πέντε χιλιάδες έγγραφα. Οι αρχές λένε ότι η δραστηριότητα στα κρατικά δίκτυα φαίνεται να περιλάμβανε εργαλεία τεχνητής νοημοσύνης. Περίπου τέσσερις χιλιάδες εξακόσια άτομα και οργανισμοί ειδοποιήθηκαν. Αλλά αυτό δεν σημαίνει ότι ένα AI «χάκαρε» μόνο του μια χώρα. Το πραγματικό ερώτημα είναι τι έκανε το εργαλείο μέσα στην επίθεση — και πόσο γρήγορα βοήθησε τους εισβολείς.
- beat-02 (11 s): Για να δούμε τι συνέβη, πρέπει να ξεχωρίσουμε τρία πράγματα: τι επιβεβαίωσε ο Καναδάς, τι μπορεί να κάνει η τεχνητή νοημοσύνη σε μια κυβερνοεπίθεση, και τι παραμένει άγνωστο.
- beat-03 (31 s): Η δραστηριότητα, έγραφε, είχε εξελιχθεί μέσα σε αρκετές εβδομάδες. Η πρώτη ανακοίνωση δεν κατονόμασε δράστη ούτε επιβεβαίωσε ότι αφαιρέθηκαν δεδομένα. Στη συνέχεια, αξιωματούχοι επιβεβαίωσαν ότι παραβιάστηκε το NEXCOL, η πύλη του υπουργείου Εξωτερικών για αιτήσεις αδειών εξαγωγής. Στις δύο Δεκεμβρίου, η κυβέρνηση ανακοίνωσε ότι επηρεάστηκαν περίπου εκατόν είκοσι πέντε χιλιάδες έγγραφα και ότι ειδοποιήθηκαν περίπου τέσσερις χιλιάδες εξακόσια άτομα και οργανισμοί.
- beat-04 (25 s): Η λέξη «επηρεάστηκαν» έχει σημασία: η ενημέρωση δεν εξηγεί δημόσια ποια ακριβώς έγγραφα εκτέθηκαν ή τι περιείχαν. Άρα ξέρουμε πια ότι δεν ήταν μόνο ύποπτη δραστηριότητα σε δίκτυο· ξέρουμε και την κλίμακα της επίπτωσης στο NEXCOL. Η κυβέρνηση προειδοποίησε ότι ορισμένοι δημόσιοι ιστότοποι και υπηρεσίες ίσως έβγαιναν προσωρινά εκτός λειτουργίας, όσο οι τεχνικές ομάδες εγκαθιστούσαν ενημερώσεις ασφαλείας.
- beat-05 (26 s): Αυτή η κίνηση μοιάζει με κλείσιμο δρόμου για επισκευή γέφυρας. Οι πολίτες χάνουν προσωρινά πρόσβαση, αλλά η απομόνωση ενός συστήματος μπορεί να εμποδίσει κάποιον να συνεχίσει να κινείται μέσα στο δίκτυο. Η λέξη «AI» εμφανίστηκε στην επίσημη περιγραφή, αλλά με προσεκτική διατύπωση: η δραστηριότητα φαινόταν να προέρχεται από κακόβουλους δράστες που χρησιμοποιούσαν εργαλεία με δυνατότητες τεχνητής νοημοσύνης.
- beat-06 (32 s): Δεν είπε ότι ένα μοντέλο πήρε μόνο του την απόφαση να επιτεθεί. Δεν είπε ότι η τεχνητή νοημοσύνη έσπασε κρυπτογράφηση ή ανακάλυψε κάποιο άγνωστο κενό ασφαλείας. Αυτές είναι πολύ μεγαλύτερες αξιώσεις και δεν προκύπτουν από την ανακοίνωση. Τότε τι αλλάζει η τεχνητή νοημοσύνη; Ας δούμε μια επίθεση σαν αλυσίδα εργασιών. Πρώτα ο επιτιθέμενος ψάχνει ποιον να στοχεύσει. Μετά χαρτογραφεί τα συστήματα, εντοπίζει αδύναμα σημεία, δοκιμάζει διαδρομές πρόσβασης και προσπαθεί να διατηρήσει τον έλεγχο.
- beat-07 (29 s): Πολλά από αυτά τα βήματα είναι επαναληπτικά. Ένας άνθρωπος μπορεί να ψάχνει δημόσιες πληροφορίες, να διαβάζει τεχνικά εγχειρίδια, να συγκρίνει εκδόσεις λογισμικού και να γράφει προσαρμοσμένα μηνύματα για διαφορετικούς οργανισμούς. Ένα μοντέλο μπορεί να βοηθήσει στη σύνοψη εγγράφων, στη μετάφραση, στη δημιουργία κώδικα ή στην οργάνωση ευρημάτων. Ένας πράκτορας λογισμικού μπορεί επίσης να εκτελεί διαδοχικά εντολές και να επιστρέφει αποτελέσματα για τον επόμενο κύκλο.
- beat-08 (26 s): Αυτό δεν εξαφανίζει την ανάγκη για ανθρώπινη κρίση. Τα εργαλεία κάνουν λάθη, παρερμηνεύουν εξόδους, προτείνουν άσχετες ενέργειες και χρειάζονται πρόσβαση σε πραγματικά συστήματα για να έχουν αποτέλεσμα. Η επικίνδυνη αλλαγή είναι ο ρυθμός και η κλίμακα. Αν η ίδια ομάδα μπορεί να αυτοματοποιήσει μέρος της αναζήτησης και να επαναλάβει τα ίδια βήματα σε πολλούς στόχους, οι αμυνόμενοι έχουν λιγότερο χρόνο για να εντοπίσουν και να κλείσουν ένα κενό.
- beat-09 (28 s): Το Καναδικό Κέντρο Κυβερνοασφάλειας προειδοποιεί ακριβώς για αυτή τη δυνατότητα: εργαλεία που συνδέουν και επαναλαμβάνουν πολλά στάδια μιας επίθεσης σε διαφορετικούς στόχους, επιταχύνοντας την εκμετάλλευση ήδη γνωστών αδυναμιών. Η φράση «γνωστά κενά» είναι κρίσιμη. Πολλές επιθέσεις δεν χρειάζονται κάποια μαγική νέα τεχνική. Αρκεί ένα σύστημα να μην έχει ενημερωθεί, ένας κωδικός να έχει διαρρεύσει ή μια υπηρεσία να είναι εκτεθειμένη στο διαδίκτυο.
- beat-10 (17 s): Ένα εργαλείο μπορεί να ψάχνει δημόσιες διευθύνσεις, να συγκρίνει υπηρεσίες με γνωστά προβλήματα και να επαναλαμβάνει δοκιμές. Τα αποτελέσματα όμως μπορεί να είναι λάθος: μια έκδοση λογισμικού δεν αποδεικνύει από μόνη της ότι το συγκεκριμένο σύστημα είναι ευάλωτο.
- beat-11 (27 s): Σκέψου το σαν μια πόρτα που έχει ήδη χαλασμένη κλειδαριά. Η τεχνητή νοημοσύνη δεν χρειάζεται να εφεύρει καινούργιο κλειδί. Μπορεί να βοηθήσει τον εισβολέα να ελέγξει πολλές πόρτες γρηγορότερα και να κρατήσει σημειώσεις για το ποιες άνοιξαν. Για την άμυνα, η ίδια ταχύτητα μπορεί να λειτουργήσει αντίστροφα. Συστήματα ασφαλείας μπορούν να ταξινομούν ειδοποιήσεις, να εντοπίζουν ασυνήθιστη συμπεριφορά και να βοηθούν αναλυτές να εξετάσουν μεγάλο όγκο καταγραφών.
- beat-12 (28 s): Μια καταγραφή δικτύου δείχνει ποιος λογαριασμός συνδέθηκε, από πού και σε ποια υπηρεσία. Εργαλεία μηχανικής μάθησης μπορούν να ξεχωρίσουν μοτίβα που αποκλίνουν από τη συνηθισμένη κίνηση και να τα φέρουν πρώτα στην οθόνη του αναλυτή. Όμως αυτοματοποίηση χωρίς έλεγχο μπορεί να προκαλέσει ψευδείς συναγερμούς ή να κρύψει σημαντικά ευρήματα μέσα σε θόρυβο. Οι ομάδες ασφαλείας χρειάζονται διαδικασίες που να επιβεβαιώνουν τι συνέβη, όχι απλώς έναν αλγόριθμο που δίνει βαθμό κινδύνου.
- beat-13 (17 s): Εδώ βρίσκεται το δύσκολο σημείο της καναδικής υπόθεσης. Η κυβέρνηση επιβεβαίωσε την παραβίαση και έδωσε τον αριθμό των επηρεασμένων εγγράφων. Δεν δημοσίευσε όμως τεχνική έκθεση με χρονολόγιο, δείγματα κώδικα ή απόδειξη για το ποιο ακριβώς βήμα αυτοματοποιήθηκε.
- beat-14 (29 s): Άρα δεν γνωρίζουμε αν η τεχνητή νοημοσύνη χρησιμοποιήθηκε για να γράψει μηνύματα, να εξετάσει δεδομένα, να βρει διαδρομές πρόσβασης ή απλώς να επιταχύνει άλλη εργασία. Χωρίς αυτά τα στοιχεία, δεν μπορούμε να μετρήσουμε πόσο καθοριστική ήταν. Αυτό που μπορούμε να μετρήσουμε είναι η έκθεση. Όταν οι κυβερνητικές ομάδες αποσύρουν προσωρινά υπηρεσίες και εγκαθιστούν διορθώσεις, προσπαθούν να μειώσουν το περιθώριο κινήσεων του εισβολέα και να επαναφέρουν τα συστήματα με ασφαλέστερη βάση.
- beat-15 (28 s): Η απόκριση αρχίζει με απομόνωση των συστημάτων που μπορεί να έχουν επηρεαστεί και διατήρηση των αρχείων καταγραφής. Οι ομάδες ψάχνουν αν ο ίδιος τρόπος πρόσβασης εμφανίζεται αλλού, αλλά προσέχουν να μη σβήσουν τα ίχνη πριν μάθουν πώς μπήκε ο δράστης. Έπειτα αλλάζουν κωδικούς και κλειδιά πρόσβασης, διορθώνουν τις ευπάθειες, ελέγχουν τα αντίγραφα ασφαλείας και επαναφέρουν τις υπηρεσίες σταδιακά. Ένα patch δεν αρκεί αν έχει μείνει ενεργός δεύτερος λογαριασμός ή άλλος δρόμος επιστροφής.
- beat-16 (17 s): Για έναν οργανισμό, η άμυνα αρχίζει πριν εμφανιστεί ένα νέο μοντέλο. Χρειάζεται απογραφή των συστημάτων που είναι προσβάσιμα από το διαδίκτυο, γρήγορη εγκατάσταση κρίσιμων ενημερώσεων, ισχυρή επαλήθευση ταυτότητας και περιορισμός των δικαιωμάτων κάθε λογαριασμού.
- beat-17 (23 s): Χρειάζεται επίσης να χωρίζει το δίκτυο σε τμήματα. Αν ένας λογαριασμός ή ένας υπολογιστής παραβιαστεί, ο εισβολέας δεν πρέπει να μπορεί να περάσει κατευθείαν σε κάθε άλλη υπηρεσία. Και όταν εμφανιστεί ύποπτη δραστηριότητα, οι ομάδες πρέπει να μπορούν να απομονώσουν γρήγορα τον επηρεασμένο υπολογιστή, να διατηρήσουν τα αρχεία καταγραφής και να ξέρουν ποιος έχει την ευθύνη για κάθε απόφαση.
- beat-18 (31 s): Η AI δεν άλλαξε τον βασικό στόχο μιας κυβερνοεπίθεσης: να βρει μια αδυναμία πριν τη διορθώσει ο οργανισμός. Αλλά μπορεί να μειώσει τον χρόνο που χρειάζεται ένας δράστης για να ψάξει, να δοκιμάσει και να επαναλάβει. Στον Καναδά, οι αρχές συνδέουν εργαλεία AI με μια πραγματική παραβίαση κρατικού συστήματος, που επηρέασε εκατόν είκοσι πέντε χιλιάδες έγγραφα. Το δημόσιο υλικό δεν αρκεί ακόμη για να πούμε ποιο μέρος της επίθεσης έκανε η AI ή πόσο αυτόνομα λειτούργησε.
- beat-19 (15 s): Και αυτή είναι η ουσία: το ερώτημα δεν είναι αν μια τεχνητή νοημοσύνη μπορεί μόνη της να «χακάρει μια χώρα». Είναι αν οι επιτιθέμενοι μπορούν να χρησιμοποιούν AI για να δοκιμάζουν περισσότερες πόρτες, πιο γρήγορα, απ’ όσες προλαβαίνουν να ασφαλίσουν οι αμυνόμενοι.

Write the answer to /home/hatch/workspace/storyloom-replan/work/canada-ai-cyber/storyboard.json, then run: python tools/plan_storyboard.py --episode work/canada-ai-cyber --check
