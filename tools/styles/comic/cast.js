// Who and what comes back in ClippinEvrythinggg: the fish, the streamer, the tank, the console, the camera, the card.
// Each is drawn around 0, 0 by put(). All of them are ours: no real console, shop or game character.
import { TAU, clamp, curve } from '../lib.js';
import { INK, WHITE, CYAN, BLUE, PINK, YELLOW, RED, ORANGE, PURPLE, blob, poly, oval, slab, line, tone, put, starPts, inked } from './comic.js';

const FISH = '#ff5a1f', DARK = '#d4330a';

/** The fish, about 620 wide, swimming to the right.
 *  gaze [x, y] from -1 to 1, lid 0 open to 1 shut, mouth 'smirk' | 'o' | 'grin', fin = angle of the fin it holds things with,
 *  hold(c) draws at the tip of that fin, hair = a colour. */
export function fish(c, t, { gaze = [0, 0], lid = 0.3, mouth = 'smirk', fin = 0, hold = null, hair = null, beat = 7, brow = 0 } = {}) {
  const wag = Math.sin(t * beat);
  put(c, -165, 5, { a: 0.22 * wag, kx: 1 - 0.12 * Math.abs(wag) }, () => {
    const p = blob(c, [[30, -45], [-90, -110], [-215, -185], [-190, -70], [-150, 0], [-195, 85], [-205, 190], [-85, 105], [30, 50]], YELLOW, 16);
    tone(c, p, ORANGE, [-230, -200, 40, 200], (x) => (-x - 20) / 190, 20);
    for (const y of [-80, 0, 82]) line(c, [[-70, y * 0.55], [-140, y]], 8);
  });
  const top = blob(c, [[-120, -110], [-100, -215], [-10, -262], [95, -235], [150, -150], [30, -120]], YELLOW, 16);
  tone(c, top, ORANGE, [-130, -270, 160, -110], (x, y) => (-y - 130) / 190, 20);
  for (const x of [-50, 10, 70]) line(c, [[x, -185], [x - 12, -225]], 8);
  const body = blob(c, [[-205, 0], [-140, -112], [0, -182], [150, -170], [255, -75], [272, 40], [205, 140], [60, 188], [-95, 145]], FISH, 19);
  c.save();
  c.clip(body);
  c.fillStyle = '#ffb02e';
  c.beginPath(); c.ellipse(60, 190, 260, 105, -0.06, 0, TAU); c.fill();
  c.restore();
  tone(c, body, DARK, [-220, -190, 290, 200], (x, y) => 0.8 * clamp((-x - 10) / 190) + 0.25 * clamp((y - 20) / 150), 20);
  for (const [x, y] of [[-120, -35], [-62, 10], [-128, 52], [-50, -75], [-12, -20]]) line(c, curve([[x - 16, y - 20], [x + 8, y], [x - 16, y + 20]], 6), 8, DARK);
  if (hair) {
    const h = blob(c, [[-30, -150], [-75, -225], [0, -215], [0, -310], [70, -245], [130, -330], [155, -240], [235, -285], [225, -195], [285, -175], [235, -120], [130, -165], [50, -140]], hair, 16, 5);
    tone(c, h, WHITE, [-80, -330, 290, -110], (x, y) => 0.5 * clamp((-y - 215) / 90), 18);
  }
  // eyes: the far one first
  for (const [x, y, r] of [[226, -74, 62], [112, -62, 84]]) {
    const e = oval(c, x, y, r, r * 1.08, WHITE, 15);
    c.save();
    c.clip(e);
    c.fillStyle = INK;
    c.beginPath(); c.arc(x + gaze[0] * r * 0.5, y + gaze[1] * r * 0.5, r * 0.36, 0, TAU); c.fill();
    c.fillStyle = WHITE;
    c.beginPath(); c.arc(x + gaze[0] * r * 0.5 + r * 0.12, y + gaze[1] * r * 0.5 - r * 0.13, r * 0.11, 0, TAU); c.fill();
    if (lid > 0.02) {
      c.fillStyle = DARK;
      const Y = y - r * 1.15 + lid * r * 2.3;
      c.beginPath(); c.rect(x - r * 1.2, y - r * 1.4, r * 2.4, Y - y + r * 1.4); c.fill();
      c.strokeStyle = INK; c.lineWidth = 12; c.beginPath(); c.moveTo(x - r * 1.2, Y); c.lineTo(x + r * 1.2, Y); c.stroke();
    }
    c.restore();
    c.strokeStyle = INK; c.lineWidth = 15; c.stroke(e);
    if (brow) line(c, [[x - r * 0.8, y - r * 1.35 - 26 * brow], [x + r * 0.7, y - r * 1.35 + 22 * brow]], 22);
  }
  if (mouth === 'smirk') { line(c, curve([[118, 76], [170, 100], [228, 84], [262, 40]], 8), 15); line(c, [[104, 62], [126, 88]], 12); }
  if (mouth === 'o') { const m = oval(c, 212, 84, 40, 48, '#5a0b1e', 15); tone(c, m, '#ff5a76', [170, 95, 260, 140], () => 1, 12); }
  if (mouth === 'grin') {
    const m = blob(c, [[95, 45], [165, 74], [268, 42], [245, 120], [170, 150], [110, 112]], '#5a0b1e', 15, 8);
    c.save(); c.clip(m); c.fillStyle = WHITE; c.fillRect(80, 30, 210, 56); c.fillStyle = '#ff5a76'; c.beginPath(); c.ellipse(180, 150, 60, 32, 0, 0, TAU); c.fill(); c.restore();
  }
  put(c, -10, 78, { a: fin + 0.14 * Math.sin(t * beat * 0.7) }, () => {
    if (hold) put(c, 158, 20, {}, hold);
    const p = blob(c, [[-25, -30], [60, -48], [150, -32], [172, 8], [150, 46], [60, 52], [-20, 30]], YELLOW, 15);
    tone(c, p, ORANGE, [-30, -50, 180, 60], (x) => (70 - x) / 110, 18);
    for (const y of [-12, 20]) line(c, [[100, y], [150, y * 1.1]], 8);
  });
}

/** The streamer from the chest up, about 1000 wide, his chin near 0, 250. */
export function man(c, t, { gaze = [0.3, 0.1], mouth = 'open', hair = '#4b2412', headset = true, sweat = 0, brow = 0, shirt = true } = {}) {
  const SKIN = '#ffc79c';
  c.save();
  c.translate(-540, -1120);
  if (shirt) {
    const hood = blob(c, [[40, 2060], [90, 1700], [230, 1560], [390, 1500], [540, 1520], [700, 1500], [860, 1560], [1000, 1700], [1050, 2060], [540, 2140]], PINK, 18);
    tone(c, hood, '#c4125f', [600, 1480, 1060, 2100], (x) => 0.75 * clamp((x - 600) / 330), 22);
    blob(c, [[345, 1530], [440, 1480], [640, 1480], [735, 1530], [660, 1640], [540, 1680], [420, 1640]], '#c4125f', 14);
    for (const x of [450, 630]) line(c, [[x, 1660], [x - 6, 1880]], 14, WHITE);
  }
  blob(c, [[430, 1380], [650, 1380], [645, 1570], [540, 1620], [435, 1570]], '#f0a676', 14);
  for (const s of [-1, 1]) blob(c, [[540 + s * 235, 1010], [540 + s * 300, 1000], [540 + s * 305, 1090], [540 + s * 245, 1130]], SKIN, 14);
  const long = mouth === 'open' ? 0 : -45;
  const head = blob(c, [[310, 900], [400, 740], [540, 705], [680, 740], [770, 900], [775, 1080], [745, 1270 + long], [660, 1440 + long], [540, 1490 + long], [420, 1440 + long], [335, 1270 + long], [305, 1080]], SKIN, 18);
  tone(c, head, '#ff8f6b', [600, 700, 790, 1500], (x) => 0.72 * clamp((x - 610) / 150), 20);
  const h = blob(c, [[290, 960], [262, 800], [330, 690], [300, 640], [420, 650], [470, 590], [560, 640], [660, 585], [700, 655], [800, 660], [790, 750], [830, 830], [785, 970], [745, 870], [660, 835], [560, 860], [470, 815], [390, 865], [330, 870]], hair, 18, 6);
  tone(c, h, 'rgba(255,255,255,.45)', [250, 580, 840, 760], (x, y) => 0.6 * clamp((730 - y) / 130), 20);
  if (headset) {
    c.beginPath(); c.arc(540, 960, 292, Math.PI * 1.04, Math.PI * 1.96); c.strokeStyle = INK; c.lineWidth = 58; c.stroke(); c.strokeStyle = PURPLE; c.lineWidth = 30; c.stroke();
    for (const s of [-1, 1]) { slab(c, 540 + s * 285 - 48, 930, 96, 210, 44, PURPLE, 17); slab(c, 540 + s * 285 - 20, 970, 40, 130, 20, '#b793ff', 0); }
  }
  for (const s of [-1, 1]) {
    const x = 540 + s * 105;
    if (mouth === 'whistle') line(c, curve([[x - 62, 1040], [x, 1010], [x + 62, 1040]], 8), 16);
    else { oval(c, x, 1035, 88, 104, WHITE, 15); c.fillStyle = INK; c.beginPath(); c.arc(x + 50 * gaze[0], 1035 + 60 * gaze[1], 23, 0, TAU); c.fill(); }
    line(c, curve([[x - s * 70, 890 - 26 * brow], [x, 855 - 30 * brow], [x + s * 80, 895 + 8 * brow]], 8), 30, hair);
  }
  line(c, curve([[540, 1110], [572, 1160], [528, 1178]], 8), 13);
  if (mouth === 'open') {
    const q = 8 * Math.sin(t * 17), m = blob(c, [[420, 1270], [480, 1222], [600, 1222], [665, 1270], [640, 1390 + q], [545, 1428 + q], [450, 1390 + q]], '#5a0b1e', 15);
    c.save(); c.clip(m); c.fillStyle = WHITE; c.fillRect(400, 1200, 300, 62); c.fillStyle = '#ff5a76'; c.beginPath(); c.ellipse(548, 1425 + q, 80, 56, 0, 0, TAU); c.fill(); c.restore();
  } else if (mouth === 'whistle') oval(c, 560, 1275, 26, 30, '#5a0b1e', 14);
  else if (mouth === 'flat') line(c, curve([[465, 1300], [540, 1275], [625, 1305]], 8), 16);
  else line(c, curve([[450, 1255], [540, 1310], [640, 1250]], 8), 16);
  if (sweat) for (const [x, y, k, o] of [[190, 800, 1, 0], [140, 980, 0.75, 0.5], [905, 790, 0.9, 0.3]]) put(c, x, y + 50 * ((t * 1.3 + o) % 1), { k: k * sweat }, () => drop(c));
  c.restore();
}
export const drop = (c, fill = WHITE) => { const p = new Path2D(); p.moveTo(0, -60); p.bezierCurveTo(46, 0, 34, 40, 0, 40); p.bezierCurveTo(-34, 40, -46, 0, 0, -60); inked(c, p, fill, 11); };

/** An aquarium, w x h with its middle at 0, 0. inside(c) swims between the water and the glass. */
export function tank(c, t, w, h, inside = () => {}, { plant = true } = {}) {
  const X = -w / 2, Y = -h / 2;
  const glass = slab(c, X, Y, w, h, 26, '#d8fbff', 24);
  c.save();
  c.clip(glass);
  c.fillStyle = '#35cdf0';
  c.beginPath(); c.moveTo(X, Y + 90);
  for (let i = 0; i <= 24; i++) c.lineTo(X + (w * i) / 24, Y + 84 + 11 * Math.sin(i * 0.9 + t * 3.4));
  c.lineTo(-X, -Y); c.lineTo(X, -Y); c.fill();
  c.strokeStyle = WHITE; c.lineWidth = 10; c.beginPath();
  for (let i = 0; i <= 24; i++) c[i ? 'lineTo' : 'moveTo'](X + (w * i) / 24, Y + 84 + 11 * Math.sin(i * 0.9 + t * 3.4));
  c.stroke();
  tone(c, null, '#149ed0', [X, Y + 100, -X, -Y], (x, y) => 0.75 * clamp((y + h * 0.1) / (h * 0.75)), 24);
  blob(c, [[X - 40, -Y - 46], [X + w * 0.2, -Y - 88], [X + w * 0.5, -Y - 58], [X + w * 0.8, -Y - 92], [-X + 40, -Y - 50], [-X + 40, -Y + 60], [X - 40, -Y + 60]], '#ffc44d', 14);
  if (plant) for (const [x, k, s] of [[X + w * 0.1, 1, 0], [X + w * 0.9, 0.8, 2]])
    for (const d of [-1, 0, 1]) { const q = (u) => x + d * 42 * u + 26 * u * Math.sin(t * 2 + s + d), b = -Y - 60; blob(c, [[q(0) - 14, b], [q(0.5) - 24, b - 130 * k], [q(1), b - (d ? 230 : 320) * k], [q(0.5) + 22, b - 120 * k], [q(0) + 14, b]], '#27c46b', 12, 8); }
  inside(c);
  for (let i = 0; i < 7; i++) { const u = (t * 0.45 + i * 0.37) % 1, r = 9 + 5 * (i % 3); c.strokeStyle = WHITE; c.lineWidth = 7; c.beginPath(); c.arc(X + w * (0.12 + ((i * 0.31) % 0.78)) + 12 * Math.sin(t * 4 + i), -Y - 80 - u * (h - 190), r, 0, TAU); c.stroke(); }
  c.fillStyle = 'rgba(255,255,255,.45)';
  for (const [a, b] of [[0.06, 0.05], [0.14, 0.02]]) { c.beginPath(); c.moveTo(X + w * (a + 0.13), Y); c.lineTo(X + w * (a + 0.13 + b), Y); c.lineTo(X + w * (a + b) - 60, Y + h * 0.62); c.lineTo(X + w * a - 60, Y + h * 0.62); c.fill(); }
  c.restore();
  c.strokeStyle = INK; c.lineWidth = 22; c.stroke(glass);
}

export const arrow = (c, r, a, fill = INK) => put(c, 0, 0, { a }, () => { c.fillStyle = fill; c.beginPath(); c.moveTo(r, 0); c.lineTo(-r * 0.6, -r * 0.85); c.lineTo(-r * 0.6, r * 0.85); c.closePath(); c.fill(); });
/** A round button with a letter or, for a number, an arrow turned by it. down = how far it is pressed. */
export function key(c, r, label, fill = WHITE, down = 0) {
  oval(c, 0, r * 0.2, r, r, '#8f86a8', r * 0.15);
  put(c, 0, r * 0.2 * down - r * 0.04, {}, () => {
    oval(c, 0, 0, r, r, fill, r * 0.13);
    if (typeof label === 'number') arrow(c, r * 0.5, label);
    else { c.font = `400 ${r * 1.3}px Bangers`; c.textAlign = 'center'; c.fillStyle = INK; c.fillText(label, -r * 0.02, r * 0.47); }
  });
}
/** A handheld console, 900 x 470. screen(c) draws in a 500 x 320 box around 0, 0. press = 'A', 'B' or an arrow angle. */
export function console_(c, screen = () => {}, { press = null, off = false } = {}) {
  const b = slab(c, -450, -235, 900, 470, 120, PURPLE, 22);
  tone(c, b, '#4a1fb0', [-460, -240, 460, 240], (x, y) => 0.75 * clamp((y + 20) / 260), 22);
  const s = slab(c, -260, -170, 520, 340, 20, off ? '#1c1430' : '#bdf3ff', 18);
  c.save(); c.clip(s); screen(c); c.restore();
  c.strokeStyle = INK; c.lineWidth = 18; c.stroke(s);
  const on = (k) => press === k;
  for (const [a, x, y] of [[0, 52, 0], [Math.PI / 2, 0, 52], [Math.PI, -52, 0], [-Math.PI / 2, 0, -52]]) put(c, -355 + x, -20 + y, {}, () => key(c, 31, a, on(a) ? YELLOW : WHITE, on(a) ? 1 : 0));
  put(c, 322, 30, {}, () => key(c, 42, 'B', on('B') ? WHITE : CYAN, on('B') ? 1 : 0));
  put(c, 388, -58, {}, () => key(c, 42, 'A', on('A') ? WHITE : YELLOW, on('A') ? 1 : 0));
}
/** A webcam, about 300 wide, looking down at you. seen(c) is what its lens reflects, in a 130 circle. */
export function camera(c, t, seen = () => {}, live = true) {
  slab(c, -60, 120, 120, 170, 20, '#30343f', 16);
  blob(c, [[-170, 330], [-120, 270], [120, 270], [170, 330]], '#30343f', 16);
  const b = oval(c, 0, 0, 190, 190, '#4b5162', 20);
  tone(c, b, '#20242e', [-190, -190, 200, 200], (x, y) => 0.8 * clamp((x + y + 60) / 300), 20);
  oval(c, 0, 0, 142, 142, WHITE, 16);
  const l = oval(c, 0, 0, 118, 118, '#1b2b6b', 14);
  c.save(); c.clip(l); seen(c); c.fillStyle = 'rgba(255,255,255,.75)'; c.beginPath(); c.ellipse(-50, -56, 34, 18, -0.7, 0, TAU); c.fill(); c.restore();
  if (live && t % 0.8 < 0.5) oval(c, 0, -166, 15, 15, RED, 8);
  else oval(c, 0, -166, 15, 15, '#701010', 8);
}
/** A bank card, 460 x 290, with its number blacked out. */
export function card(c) {
  const p = slab(c, -230, -145, 460, 290, 30, PINK, 18);
  tone(c, p, '#b80f5c', [-230, -145, 230, 145], (x, y) => 0.75 * clamp((x + y + 20) / 330), 20);
  slab(c, -190, -70, 82, 62, 10, YELLOW, 10);
  line(c, [[-190, -39], [-108, -39]], 6); line(c, [[-149, -70], [-149, -8]], 6);
  c.fillStyle = INK;
  for (let i = 0; i < 4; i++) c.fillRect(-190 + i * 97, 18, 82, 40);
  c.fillStyle = WHITE; c.font = '400 40px Bangers'; c.textAlign = 'left'; c.fillText('HIS, NOT YOURS', -190, 112);
  put(c, 165, -88, { a: 0.2 }, () => poly(c, starPts(52, 52, 5, 0.5), YELLOW, 10));
}
/** A coin, r wide each way; turn narrows it. */
export function coin(c, r, turn = 0, label = '¥') {
  const k = Math.cos(turn), q = Math.max(0.12, Math.abs(k));
  put(c, 0, 0, { kx: q }, () => { oval(c, 0, 0, r, r, YELLOW, r * 0.16); oval(c, 0, 0, r * 0.72, r * 0.72, ORANGE, 0); c.fillStyle = INK; c.font = `400 ${r * 1.15}px Bangers`; c.textAlign = 'center'; c.fillText(label, 0, r * 0.4); });
}
/** A small monster for the game they play. Ours, like nobody else's. */
export function critter(c, t) {
  put(c, 0, 8 * Math.abs(Math.sin(t * 5)), {}, () => {
    for (const s of [-1, 1]) poly(c, [[s * 20, -50], [s * 66, -108], [s * 62, -30]], '#9be15d', 11);
    const b = blob(c, [[-75, 20], [-55, -50], [0, -72], [55, -50], [75, 20], [50, 70], [-50, 70]], '#9be15d', 12);
    tone(c, b, '#3f9e3b', [-80, -80, 80, 80], (x) => x / 80, 14);
    oval(c, 0, -12, 32, 34, WHITE, 10); c.fillStyle = INK; c.beginPath(); c.arc(-6, -10, 12, 0, TAU); c.fill();
    line(c, [[-22, 40], [0, 48], [24, 38]], 9);
  });
}
