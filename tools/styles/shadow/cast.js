// The puppets of the shadow theatre: jointed people, a shark, boats and film gear. All face right; mirror with kx: -1.
import { INK, GLOW, RED, GREEN, BLUE, AMBER, solid, pierce, dot, gem, leaf, slab, pane, stick, limb, pin, cut, at } from './shadow.js';
import { TAU, clamp } from '../lib.js';

// ---- people
const HATS = {
  cap(c) { solid(c, [[-58, -112], [-52, -168], [0, -186], [50, -166], [58, -128], [104, -118], [100, -106], [40, -112]], 8); for (let i = 0; i < 4; i++) dot(c, -34 + i * 22, -130, 5, i % 2 ? RED : AMBER); },
  bowler(c) { solid(c, [[-88, -124], [-58, -130], [-56, -190], [0, -222], [54, -190], [56, -130], [90, -124], [80, -112], [-78, -112]], 8); for (let i = 0; i < 5; i++) dot(c, -40 + i * 20, -140, 5, i % 2 ? GLOW : RED); },
  beanie(c) { solid(c, [[-62, -108], [-56, -170], [-4, -200], [46, -172], [58, -116], [0, -110]], 8); dot(c, -6, -205, 0.1); c.fillStyle = INK; c.beginPath(); c.arc(-4, -208, 18, 0, TAU); c.fill(); for (let i = 0; i < 5; i++) gem(c, -44 + i * 22, -132, 8, 11, i % 2 ? AMBER : BLUE); },
  brim(c) { solid(c, [[-112, -100], [-58, -128], [-46, -180], [0, -192], [44, -178], [54, -128], [112, -104], [100, -94], [0, -112], [-100, -90]], 8); for (let i = 0; i < 4; i++) leaf(c, -30 + i * 20, -140, 9, 4, 1.2, i % 2 ? GREEN : AMBER); },
  bun(c) { solid(c, [[-40, -150], [-90, -150], [-104, -118], [-84, -84], [-48, -96]], 8); gem(c, -76, -120, 9, 14, RED); solid(c, [[-56, -100], [-50, -160], [0, -176], [44, -150], [20, -132], [-20, -130]], 8); },
  phones(c) { c.strokeStyle = INK; c.lineWidth = 15; c.beginPath(); c.arc(-2, -96, 78, Math.PI * 1.02, Math.PI * 1.9); c.stroke(); slab(c, -34, -122, 44, 62, 18); dot(c, -12, -91, 12, RED); },
  curls(c) { c.fillStyle = INK; for (const [x, y, r] of [[-52, -92, 26], [-58, -130, 28], [-28, -162, 30], [12, -168, 28], [44, -146, 22], [-46, -58, 20]]) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); } dot(c, -40, -132, 6, AMBER); dot(c, -10, -158, 6, RED); },
};
/** jaw 0..1 opens the mouth, look moves the eye, a tilts. The neck is at 0, 0. */
export function head(c, { hat, jaw = 0, look = 0, a = 0, beard, glasses, cheek = RED, wide = 0 } = {}) {
  c.save();
  c.rotate(a);
  if (jaw > 0.12) pierce(c, RED, () => { c.moveTo(2, -44); c.lineTo(52, -50); c.lineTo(46, -46 + 46 * jaw); c.closePath(); });
  solid(c, [[-28, 18], [-34, -30], [-58, -72], [-52, -130], [0, -158], [46, -140], [57, -106], [88, -76], [64, -64], [69, -52], [42, -45], [6, -40], [18, 12]], 8);
  c.save();
  c.translate(-8, -46); c.rotate(0.55 * jaw); c.translate(8, 46);
  solid(c, [[-20, -46], [30, -40], [62, -43], [57, -28], [55, -2], [26, 12], [-20, 14]], 7);
  if (beard) solid(c, [[-20, -30], [58, -30], [78, 10], [56, 2], [48, 36], [28, 10], [10, 40], [-6, 8]], 5);
  c.restore();
  pierce(c, GLOW, () => c.ellipse(32, -103, 15 + 4 * wide, 8 + 10 * wide, 0.06, 0, TAU));
  c.fillStyle = INK;
  c.beginPath(); c.arc(36 + 7 * look, -103, 6, 0, TAU); c.fill();
  if (glasses) { c.strokeStyle = INK; c.lineWidth = 6; c.beginPath(); c.arc(36, -103, 24, 0, TAU); c.moveTo(12, -106); c.lineTo(-30, -112); c.stroke(); }
  dot(c, 2, -70, 12, cheek);
  if (hat) HATS[hat](c);
  c.restore();
}
const COATS = {
  stripes(c) { for (let i = 0; i < 5; i++) pierce(c, i % 2 ? RED : GLOW, () => c.roundRect(-38, -194 + i * 32, 76, 10, 5)); },
  vest(c) { pierce(c, GREEN, () => { c.moveTo(-34, -196); c.lineTo(34, -196); c.lineTo(24, -96); c.lineTo(-24, -96); c.closePath(); }); c.fillStyle = INK; c.fillRect(-5, -200, 10, 110); for (let i = 0; i < 3; i++) c.fillRect(-40, -174 + i * 28, 80, 6); for (let i = 0; i < 4; i++) dot(c, -30 + i * 20, -66, 6, AMBER); },
  suit(c) { pierce(c, GLOW, () => { c.moveTo(4, -204); c.lineTo(40, -204); c.lineTo(26, -126); c.closePath(); }); gem(c, 25, -184, 7, 12, RED); for (let i = 0; i < 3; i++) dot(c, 22, -104 + i * 26, 5, AMBER); leaf(c, -24, -150, 20, 5, 1.3, BLUE); leaf(c, -22, -92, 20, 5, 1.5, BLUE); },
  scales(c) { for (let r = 0; r < 4; r++) for (let i = 0; i < 3; i++) gem(c, -28 + i * 26 + (r % 2) * 6, -182 + r * 38, 9, 14, (r + i) % 2 ? AMBER : BLUE); },
  slicker(c) { for (let i = 0; i < 4; i++) leaf(c, 8, -184 + i * 38, 26, 5, 0.1, AMBER); stick(c, [[8, -205], [8, -40]], 6); },
};
/** An arm from the shoulder. a = upper arm, b = fore arm; 0 hangs down, 1.57 points forward, 3.14 up. hold(c) draws in the hand. */
export function arm(c, a, b, hold, k = 1) {
  const e = [104 * k * Math.sin(a), 104 * k * Math.cos(a)], h = [e[0] + 92 * k * Math.sin(b), e[1] + 92 * k * Math.cos(b)];
  limb(c, [0, 0], e, 25, 19); limb(c, e, h, 18, 13);
  at(c, h[0], h[1], { a: -b + Math.PI / 2 }, () => { if (hold) hold(c); solid(c, [[-8, -12], [18, -17], [40, -19], [28, -6], [48, -2], [28, 6], [38, 17], [12, 14], [-8, 11]], 5); });
  pin(c, 0, 0, 6); pin(c, e[0], e[1], 5);
}
/** A person from the hips up, or whole with step (radians of the walk). The hips are at 0, 0; the head ends near -400. */
export function person(c, { coat = 'vest', lean = 0, near = [0.3, 0.9], back = [-0.2, 0.3], hold, holdBack, step, sit, rod = true, belly = 0, face = {} } = {}) {
  if (rod) stick(c, [[-6, -120], [-70, 1300]], 8);
  if (step !== undefined)
    for (const s of [Math.PI, 0]) {
      const q = 0.5 * Math.sin(step + s), knee = [130 * Math.sin(q), 130 * Math.cos(q)], f = q - 0.5 * Math.max(0, Math.cos(step + s)), foot = [knee[0] + 128 * Math.sin(f), knee[1] + 128 * Math.cos(f)];
      limb(c, [0, -6], knee, 33, 23); limb(c, knee, foot, 22, 15);
      at(c, foot[0], foot[1], { a: -f * 0.5 }, () => solid(c, [[-18, -12], [14, -14], [50, 2], [54, 15], [-20, 15]], 6));
      leaf(c, knee[0] * 0.55, knee[1] * 0.55, 26, 5, Math.PI / 2 - q, BLUE); pin(c, knee[0], knee[1], 5);
    }
  if (sit) { limb(c, [0, -10], [120, 0], 34, 25); limb(c, [120, 0], [124, 130], 23, 16); solid(c, [[106, 118], [140, 116], [180, 134], [180, 146], [104, 146]], 6); pin(c, 120, 0); }
  c.save();
  c.rotate(lean);
  at(c, -14, -196, {}, () => arm(c, ...back, holdBack));
  solid(c, [[-56, -206], [0, -226], [56, -206], [66 + belly * 0.5, -130], [54 + belly, -60], [62 + belly * 0.6, 6], [0, 20], [-62, 6], [-52, -70], [-66, -130]], 9);
  COATS[coat](c);
  at(c, 0, -214, {}, () => head(c, face));
  at(c, 10, -190, {}, () => arm(c, ...near, hold));
  c.restore();
}

// ---- the shark. The hinge of the jaw is at 0, 0, the snout near 420, the tail near -760
export function shark(c, { jaw = 0, t = 0, look = 0 } = {}) {
  const q = 0.1 + 0.62 * jaw, up = 0.28 * jaw, tail = 30 * Math.sin(t * 3), low = ([x, y]) => [x * Math.cos(q) - y * Math.sin(q), x * Math.sin(q) + y * Math.cos(q)], top = ([x, y]) => [x * Math.cos(-up) - y * Math.sin(-up), x * Math.sin(-up) + y * Math.cos(-up)];
  // gullet
  pierce(c, RED, () => { c.moveTo(-60, -10); for (const p of [top([320, 0]), low([290, 10])]) c.lineTo(...p); c.lineTo(-40, 60); c.closePath(); });
  c.fillStyle = INK;
  c.beginPath(); c.ellipse(20, 14, 92, 60 + 40 * jaw, 0.1, 0, TAU); c.fill();
  // teeth stand in front of the gullet
  for (let i = 0; i < 9; i++) { const x = 66 + i * 33, h = 34 + 20 * Math.sin((i / 8) * Math.PI); pierce(c, GLOW, () => { c.moveTo(...top([x - 15, -14])); c.lineTo(...top([x + 15, -14])); c.lineTo(...top([x + 2, -14 + h])); c.closePath(); }); }
  for (let i = 0; i < 8; i++) { const x = 66 + i * 30, h = 28 + 15 * Math.sin((i / 7) * Math.PI); pierce(c, GLOW, () => { c.moveTo(...low([x - 14, 18])); c.lineTo(...low([x + 14, 18])); c.lineTo(...low([x + 2, 18 - h])); c.closePath(); }); }
  solid(c, [[-60, -40], [60, -14], [200, -12], [372, -12], [440, -38], [418, -84], [300, -150], [150, -196], [-20, -222], [-130, -200]].map(top), 9);
  solid(c, [[-90, 30], [30, 20], [160, 16], [312, 12], [318, 34], [260, 72], [120, 104], [-40, 130], [-130, 140]].map(low), 9);
  // body, fins, tail
  solid(c, [[20, -208], [-120, -232], [-300, -204], [-520, -130], [-700, -70 + tail], [-690, -20 + tail], [-500, 30], [-300, 110], [-120, 150], [30, 90], [60, -60]], 9);
  solid(c, [[-130, -210], [-190, -380], [-236, -400], [-250, -330], [-330, -190]], 9);
  solid(c, [[-90, 90], [-190, 270], [-250, 300], [-240, 220], [-230, 110]], 9);
  solid(c, [[-660, -60 + tail], [-800, -230 + tail * 1.6], [-846, -240 + tail * 1.6], [-790, -50 + tail], [-850, 110 + tail * 1.4], [-800, 106 + tail * 1.4], [-670, -20 + tail]], 9);
  // light through the hide
  const [ex, ey] = top([236, -104]);
  pierce(c, AMBER, () => c.ellipse(ex, ey, 30, 22, -0.2, 0, TAU));
  c.fillStyle = INK; c.beginPath(); c.arc(ex + 9 * look, ey, 13, 0, TAU); c.fill();
  for (let i = 0; i < 2; i++) leaf(c, ...top([330 + i * 30, -66]), 8, 4, 0.6, GLOW);
  for (let i = 0; i < 5; i++) leaf(c, -40 - i * 34, -20 + i * 5, 62 - i * 4, 7, 1.45, RED);
  for (let r = 0; r < 3; r++) for (let i = 0; i < 9 - r; i++) { const x = -60 - i * 62 - r * 26, y = -160 + r * 44 + i * 12; if (x > -250 || r) leaf(c, x - (r ? 150 : 0), y, 20 - i, 6, 0.12, i % 2 ? GLOW : BLUE); else leaf(c, x, y, 20 - i, 6, 0.12, BLUE); }
  for (let i = 0; i < 4; i++) leaf(c, -160 - i * 14, -250 - i * 32, 17, 6, -1.1, i % 2 ? AMBER : BLUE);
  for (let i = 0; i < 6; i++) gem(c, ...low([250 - i * 46, 44 + i * 9]), 9, 9, i % 2 ? AMBER : RED);
}

// ---- boats. 0, 0 is the middle of the waterline
const hull = (c, x0, x1, top, deep = 90, rake = 60) => solid(c, [[x0, top], [x1 - 20, top], [x1 + rake, top - 26], [x1, deep], [x0 + 26, deep]], 0);
export function dinghy(c, oars = 0) {
  solid(c, [[-170, -44], [-60, -34], [80, -36], [186, -62], [150, 40], [60, 62], [-110, 58], [-158, 20]], 8);
  for (let i = 0; i < 6; i++) gem(c, -118 + i * 46, -4, 12, 15, i % 2 ? AMBER : RED);
  stick(c, [[-20, -60], [-110 + 50 * Math.sin(oars), 110]], 10);
}
export function tug(c, t) {
  hull(c, -150, 130, -40, 80, 40);
  slab(c, -70, -150, 120, 120, 8); slab(c, -86, -166, 156, 22, 8); slab(c, -104, -214, 40, 130, 5);
  pane(c, -50, -128, 34, 40, AMBER); pane(c, 0, -128, 34, 40, AMBER);
  for (let i = 0; i < 2; i++) pane(c, -98, -196 + i * 26, 28, 10, RED, 3);
  for (let i = 0; i < 5; i++) dot(c, -110 + i * 50, 2, 9, i % 2 ? RED : GLOW);
  smoke(c, -84, -226, t, 1);
}
export function smoke(c, x, y, t, k = 1, dir = -1) {
  c.fillStyle = INK;
  for (let i = 0; i < 6; i++) { const u = (t * 0.9 + i / 6) % 1; c.globalAlpha = 0.75 * (1 - u); c.beginPath(); c.arc(x + dir * 120 * u * u * k + 8 * Math.sin(i * 3 + t * 3), y - 150 * u * k, (11 + 30 * u) * k, 0, TAU); c.fill(); }
  c.globalAlpha = 1;
}
export function barge(c, name) {
  solid(c, [[-430, -56], [430, -56], [400, 92], [-400, 92]], 0);
  for (let i = 0; i < 13; i++) gem(c, -396 + i * 66, -30, 9, 9, i % 2 ? AMBER : RED);
  cut(c, name, 0, 42, 58, GLOW, 780);
}
export function fishingBoat(c, t, { hole = 0 } = {}) {
  solid(c, [[-300, -70], [170, -70], [330, -126], [262, 110], [-270, 110]], 0);
  slab(c, -130, -216, 200, 156, 8); slab(c, -150, -234, 240, 24, 8);
  for (let i = 0; i < 3; i++) pane(c, -112 + i * 62, -196, 42, 54, i % 2 ? GLOW : AMBER);
  stick(c, [[-40, -230], [-40, -560]], 15); stick(c, [[-40, -540], [290, -124]], 5); stick(c, [[-40, -540], [-290, -74]], 5);
  slab(c, -84, -448, 90, 62, 8); pane(c, -70, -434, 62, 16, RED);
  stick(c, [[300, -120], [470, -150]], 12); stick(c, [[330, -125], [460, -215], [470, -150]], 6);
  solid(c, [[-40, -556], [-40, -604], [30 + 6 * Math.sin(t * 7), -590 + 7 * Math.sin(t * 9)], [-36, -566]], 0);
  for (let i = 0; i < 8; i++) gem(c, -240 + i * 62, -30, 11, 13, i % 2 ? BLUE : AMBER);
  if (hole) pierce(c, '#8fe0e8', () => { c.moveTo(-262, 20); c.lineTo(-262 + 210 * hole, 12); c.lineTo(-262 + 196 * hole, 58); c.lineTo(-256, 64); c.closePath(); });
}
export function speedboat(c) {
  solid(c, [[-190, -40], [-40, -46], [20, -86], [60, -84], [70, -50], [250, -66], [180, 40], [-180, 44]], 5);
  pierce(c, BLUE, () => { c.moveTo(-8, -50); c.lineTo(24, -76); c.lineTo(48, -76); c.lineTo(54, -50); c.closePath(); });
  for (let i = 0; i < 3; i++) leaf(c, -60 + i * 90, -8, 42, 7, -0.05, i % 2 ? AMBER : RED);
}
export function liner(c, t) {
  solid(c, [[-520, -150], [430, -150], [600, -226], [500, 130], [-470, 130]], 0);
  for (let d = 0; d < 3; d++) { slab(c, -400 + d * 46, -234 - d * 78, 730 - d * 110, 92, 8); for (let i = 0; i < 10 - d * 2; i++) pane(c, -374 + d * 50 + i * 68, -214 - d * 78, 38, 36, (i + d) % 3 ? GLOW : AMBER, 4); }
  for (let i = 0; i < 3; i++) { solid(c, [[-210 + i * 170, -380], [-226 + i * 170, -560], [-120 + i * 170, -560], [-110 + i * 170, -380]], 0); pane(c, -216 + i * 170, -530, 92, 30, RED, 3); smoke(c, -172 + i * 170, -572, t + i * 0.3, 1.3); }
  for (let r = 0; r < 2; r++) for (let i = 0; i < 14; i++) dot(c, -430 + i * 66, -106 + r * 56, 12, r ? BLUE : GLOW);
}

// ---- film gear
/** Box camera with two reels, the lens to the right. 0, 0 is the head of the tripod. */
export function camera(c, t, legs = true) {
  if (legs) { for (const d of [-120, 6, 125]) stick(c, [[0, 0], [d, 320]], 17); stick(c, [[-62, 165], [64, 165]], 8); }
  slab(c, -118, -172, 236, 166, 14);
  solid(c, [[112, -112], [156, -118], [208, -158], [208, -18], [156, -58], [112, -64]], 0);
  for (const [x, y, r] of [[-62, -250, 82], [70, -236, 66]]) {
    c.fillStyle = INK; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
    for (let i = 0; i < 5; i++) { const q = (i / 5) * TAU + t * 2.4; pierce(c, i % 2 ? AMBER : GLOW, () => c.ellipse(x + r * 0.56 * Math.cos(q), y + r * 0.56 * Math.sin(q), r * 0.25, r * 0.19, q, 0, TAU)); }
    dot(c, x, y, r * 0.13, RED);
  }
  pane(c, 16, -148, 76, 44, GREEN); dot(c, -70, -122, 14, RED);
  for (let i = 0; i < 7; i++) pane(c, -98 + i * 28, -52, 14, 24, GLOW, 2);
}
/** open 0..1 lifts the stick of the clapperboard. */
export function clapper(c, open, lines) {
  slab(c, -230, -110, 460, 330, 16);
  lines.forEach((l, i) => cut(c, l, 0, 0 + i * 88, 66, i ? AMBER : GLOW, 430));
  for (const [a, y] of [[0, -142], [-0.5 * open, -196]]) at(c, -226, y + 26, { a }, () => { slab(c, -6, -26, 462, 50, 8); for (let i = 0; i < 6; i++) pierce(c, GLOW, () => { const x = 14 + i * 74; c.moveTo(x, 14); c.lineTo(x + 24, -16); c.lineTo(x + 54, -16); c.lineTo(x + 30, 14); c.closePath(); }); });
}
export function typewriter(c, t, typing) {
  const slide = typing ? 40 - ((t * 70) % 80) : 0;
  slab(c, -96 + slide, -330, 192, 220, 4);
  for (let i = 0; i < 5; i++) pane(c, -74 + slide, -310 + i * 32, i % 2 ? 110 : 148, 9, GLOW, 3);
  slab(c, -150 + slide, -148, 300, 40, 18); dot(c, -140 + slide, -128, 9, RED); dot(c, 140 + slide, -128, 9, RED);
  solid(c, [[-130, -112], [130, -112], [176, 0], [-176, 0]], 0);
  for (let r = 0; r < 3; r++) for (let i = 0; i < 7; i++) dot(c, -96 + i * 32 - r * 6 * (i < 3 ? 1 : -1) * 0.6, -84 + r * 28, 8 - (typing && (i * 5 + r * 3 + Math.floor(t * 12)) % 7 === 0 ? 5 : 0), (i + r) % 3 ? GLOW : AMBER);
}
/** A strip of film; draw(c, i) fills each 250 x 250 picture, its middle at 0, 0. */
export function strip(c, n, draw, gap = 290) {
  slab(c, -n * gap / 2 - 20, -185, n * gap + 40, 370, 8);
  for (let i = 0; i < n * 5; i++) for (const s of [-1, 1]) pane(c, -n * gap / 2 + 14 + i * gap / 5, s * 160 - 12, 26, 24, AMBER, 4);
  for (let i = 0; i < n; i++) at(c, (i - (n - 1) / 2) * gap, 0, {}, () => { pierce(c, '#ffd88a', () => c.roundRect(-128, -128, 256, 256, 8)); c.save(); c.beginPath(); c.roundRect(-128, -128, 256, 256, 8); c.clip(); draw(c, i); c.restore(); });
}
export const scissors = (c, open) => { for (const s of [-1, 1]) { c.save(); c.rotate(s * open * 0.45); solid(c, [[-14, 0], [0, -250], [20, 0], [10, 60], [-10, 60]], 0); c.strokeStyle = INK; c.lineWidth = 22; c.beginPath(); c.ellipse(-s * 30, 118, 36, 54, 0, 0, TAU); c.stroke(); c.restore(); } dot(c, 0, 0, 7, RED); };
export const gull = (c, x, y, t, k = 1) => { const f = 26 * Math.sin(t * 7 + x); stick(c, [[x - 46 * k, y - f * k * 0.6], [x - 16 * k, y - 16 * k], [x, y], [x + 16 * k, y - 16 * k], [x + 46 * k, y - f * k * 0.6]], 8 * k); };
