// Who is in the Space Oddity posters: a face close up, a helmet, and a whole astronaut. All ours, all plain shapes.
import { curve, path, mix, clamp, noise, TAU } from '../lib.js';
import { NIGHT, PLUM, ROSE, FIRE, SUN, CREAM, TEAL, put, disc, lin, rad, line, move } from './poster.js';

const FACE = { puff: 0, open: 1, look: [0, 0], worry: 0, mouth: 0.1, wide: 60, smile: 0, tongue: 0, who: 'you', frost: 0, chew: 0, tint: 0 };

/** A face about 380 wide and 450 tall, centred on 0,0. open: eyes, worry: brows, mouth: how far open, puff: cheeks. */
export function head(c, t, o) {
  o = { ...FACE, ...o };
  const { puff, who } = o, jaw = 14 * o.mouth + o.chew, side = [[0, -218], [104, -196], [172, -96], [176 + 34 * puff, 20], [150 + 92 * puff, 112 + jaw * 0.6], [82 + 60 * puff, 196 + jaw], [0, 222 + jaw]];
  const outline = curve([...side, ...side.slice(1, -1).reverse().map(([x, y]) => [-x, y])], 10, true);
  const skin = rad(c, -70, -70, 30, 420, o.tint ? [CREAM, [0.3, CREAM], [0.75, TEAL], [1, TEAL]] : [[0, SUN], [0.4, SUN], [0.92, FIRE], [1, ROSE]]);
  if (who === 'you') hairBack(c, t);
  for (const s of [-1, 1]) { disc(c, s * 184, 12, 34, 50); put(c, FIRE, 13); disc(c, s * 186, 14, 14, 26); c.fillStyle = ROSE; c.fill(); }
  path(c, outline, true);
  put(c, skin, 15);
  c.save();
  path(c, outline, true);
  c.clip();
  for (const s of [-1, 1]) { disc(c, s * (118 + 40 * puff), 92, 62 + 26 * puff); c.fillStyle = rad(c, s * (118 + 40 * puff), 92, 4, 62 + 26 * puff, [o.tint ? TEAL : 'rgba(184,50,63,1)', o.tint ? 'rgba(31,143,140,0)' : 'rgba(184,50,63,0)']); c.fill(); }
  c.restore();
  if (who === 'guy') hairGuy(c); else hairFront(c, t);
  for (const s of [-1, 1]) eye(c, s * 78, -18, o, s);
  c.beginPath(); // nose
  c.moveTo(-6, 0); c.quadraticCurveTo(-46, 62, -4, 66); c.quadraticCurveTo(22, 66, 24, 50);
  c.lineWidth = 11; c.strokeStyle = o.tint ? NIGHT : ROSE; c.stroke();
  mouth(c, t, o);
  if (who === 'guy') {
    path(c, curve([[-104, 122], [-60, 82], [0, 92], [60, 82], [104, 122], [54, 116], [0, 112], [-54, 116]], 8, true), true);
    put(c, lin(c, 0, 80, 0, 126, [PLUM, NIGHT]), 7);
  }
}
function eye(c, x, y, o, s) {
  const h = 46 * o.open, w = 40;
  if (h < 7) { c.beginPath(); c.arc(x, y - 16, 36, 0.5, Math.PI - 0.5); c.lineWidth = 13; c.strokeStyle = NIGHT; c.stroke(); }
  else {
    disc(c, x, y, w, h); put(c, CREAM, 9);
    c.save(); disc(c, x, y, w, h); c.clip();
    const X = x + o.look[0] * 18, Y = y + o.look[1] * 20;
    disc(c, X, Y, 21, 24); c.fillStyle = NIGHT; c.fill();
    disc(c, X - 7, Y - 9, 7); c.fillStyle = CREAM; c.fill();
    c.restore();
  }
  const by = y - 72 - 12 * o.open - 10 * o.worry;
  line(c, [[x - s * 34, by - s * 0 - 20 * o.worry * 1], [x + s * 4, by - 12 - 4 * o.worry], [x + s * 42, by + 6 + 16 * o.worry]], 17, NIGHT);
}
function mouth(c, t, o) {
  const y = 136 + o.chew * 0.4, w = o.wide, h = 90 * o.mouth;
  if (h < 10) { c.beginPath(); c.moveTo(-w, y - 14 * o.smile); c.quadraticCurveTo(0, y + 34 * o.smile, w, y - 14 * o.smile); c.lineWidth = 13; c.strokeStyle = NIGHT; c.stroke(); return; }
  const p = curve([[-w, y - 8 * o.smile], [0, y - h * 0.42 + 10 * o.smile], [w, y - 8 * o.smile], [w * 0.62, y + h * 0.6], [0, y + h * 0.86], [-w * 0.62, y + h * 0.6]], 8, true);
  path(c, p, true); put(c, NIGHT, 8);
  c.save(); path(c, p, true); c.clip();
  disc(c, 0, y + h * 0.95, w * 0.72, h * 0.6); c.fillStyle = ROSE; c.fill();
  c.fillStyle = CREAM; c.fillRect(-w, y - h * 0.6, 2 * w, h * 0.36);
  c.restore();
}
const lock = (c, x, y, a, len, w, bend, ink) => move(c, x, y, 1, a, () => { c.beginPath(); c.moveTo(-w, 10); c.quadraticCurveTo(-w * 1.1 + bend, -len * 0.6, bend * 1.7, -len); c.quadraticCurveTo(w * 1.2 + bend, -len * 0.5, w, 10); put(c, ink, 11); });
// Hair with no weight: every lock stands up and sways on its own.
function hairBack(c, t) { for (let i = 0; i < 9; i++) { const a = -1.35 + (2.7 * i) / 8; lock(c, Math.sin(a) * 158, -72 - Math.cos(a) * 110, a * 0.85 + 0.1 * Math.sin(t * 1.7 + i * 1.3), 150 + 34 * noise(i * 3.1, 2), 48, 26 * Math.sin(t * 2.1 + i * 2), lin(c, 0, -160, 0, 0, [ROSE, PLUM])); } }
function hairFront(c, t) {
  path(c, curve([[-178, -58], [-168, -150], [-90, -222], [20, -240], [120, -208], [176, -130], [180, -56], [146, -112], [92, -146], [40, -120], [-10, -152], [-70, -118], [-126, -136], [-158, -96]], 9, true), true);
  put(c, lin(c, 0, -240, 0, -100, [ROSE, PLUM]), 12);
  for (let i = 0; i < 4; i++) lock(c, -90 + i * 62, -196 - 12 * Math.sin(i * 1.05), -0.34 + i * 0.24 + 0.09 * Math.sin(t * 2 + i * 1.9), 88 + 20 * (i % 2), 34, 22 * Math.sin(t * 2.4 + i), lin(c, 0, -90, 0, 6, [ROSE, PLUM]));
}
function hairGuy(c) {
  path(c, curve([[-190, 34], [-196, -70], [-160, -180], [-60, -246], [60, -246], [160, -180], [196, -70], [190, 34], [166, 40], [160, -60], [118, -138], [20, -158], [-90, -140], [-160, -60], [-166, 40]], 9, true), true);
  put(c, lin(c, -150, -240, 150, 0, [PLUM, NIGHT]), 12);
}

/** Shoulders of the suit, with the neck ring at 0,0. */
export function bust(c, k = 1) {
  c.beginPath();
  c.moveTo(-150, 6); c.bezierCurveTo(-330, 40, -440, 110, -480, 330); c.lineTo(-520, 900); c.lineTo(520, 900); c.lineTo(480, 330); c.bezierCurveTo(440, 110, 330, 40, 150, 6); c.closePath();
  put(c, lin(c, -300, 0, 420, 620, [[0, CREAM], [0.45, CREAM], [0.85, SUN], [1, FIRE]]), 16);
  [ROSE, FIRE, SUN, TEAL].forEach((h, i) => { c.beginPath(); c.moveTo(-330 + i * 46, 74 - i * 14); c.quadraticCurveTo(-240 + i * 46, 420, 40 + i * 46, 900); c.lineWidth = 40; c.lineCap = 'butt'; c.strokeStyle = h; c.stroke(); });
  disc(c, 262, 420, 74); put(c, TEAL, 10); disc(c, 262, 420, 34); put(c, SUN, 0); c.beginPath(); c.ellipse(262, 420, 62, 16, -0.4, 0, TAU); c.lineWidth = 10; c.strokeStyle = CREAM; c.stroke();
  c.lineCap = 'round';
  disc(c, 0, 0, 178, 50); put(c, lin(c, -178, 0, 178, 0, [CREAM, TEAL, NIGHT]), 14);
  disc(c, 0, -8, 138, 32); c.fillStyle = NIGHT; c.fill();
}
/** An arm in the suit from a to b by way of the elbow m, with a glove. */
export function arm(c, a, m, b, w = 150) {
  const pts = curve([a, m, b], 14);
  line(c, pts, w + 30, NIGHT);
  line(c, pts, w, lin(c, a[0], a[1], b[0], b[1], [SUN, CREAM, CREAM]));
  const d = Math.atan2(b[1] - m[1], b[0] - m[0]);
  move(c, b[0], b[1], w / 150, d, () => {
    c.beginPath(); c.roundRect(-46, -86, 40, 172, 14); put(c, TEAL, 11);
    for (const [y, l, r] of [[-54, 128, 0.12], [-18, 146, 0.04], [20, 138, -0.05], [54, 112, -0.14]]) move(c, 10, y, 1, r, () => { c.beginPath(); c.roundRect(-20, -23, l, 46, 23); put(c, lin(c, 0, 0, 130, 0, [FIRE, ROSE]), 10); });
    c.beginPath(); c.roundRect(-16, -78, 88, 156, 40); put(c, FIRE, 0);
    move(c, 26, 66, 1, 0.9, () => { c.beginPath(); c.roundRect(-16, -22, 98, 46, 23); put(c, FIRE, 10); });
  });
}
/** The bowl, r wide. glass 1 is a visor you can see through. */
export function helmet(c, t, r = 262, front = true) {
  if (!front) { disc(c, 0, 0, r); put(c, rad(c, -r * 0.3, -r * 0.3, 10, r * 1.4, [TEAL, NIGHT]), 16); return; }
  c.save();
  disc(c, 0, 0, r); c.clip();
  c.globalAlpha = 0.16; c.fillStyle = TEAL; c.fillRect(-r, -r, 2 * r, 2 * r); c.globalAlpha = 1;
  c.beginPath(); c.arc(0, 0, r * 0.86, -2.7, -1.75); c.lineWidth = r * 0.09; c.strokeStyle = CREAM; c.stroke();
  c.beginPath(); c.arc(0, 0, r * 0.86, -1.6, -1.48); c.stroke();
  c.beginPath(); c.arc(0, 0, r * 0.9, 0.25, 1.2); c.lineWidth = r * 0.05; c.strokeStyle = SUN; c.stroke();
  c.restore();
  disc(c, 0, 0, r - 4); c.lineWidth = 34; c.strokeStyle = NIGHT; c.stroke(); c.lineWidth = 14; c.strokeStyle = CREAM; c.stroke();
  c.beginPath(); c.roundRect(-r * 0.62, r * 0.86, r * 1.24, r * 0.24, 20); put(c, lin(c, -r * 0.6, 0, r * 0.6, 0, [CREAM, SUN, FIRE]), 13);
}

const REST = { l: [[-118, 20], [-150, 130]], r: [[118, 20], [150, 130]], ll: [[-62, 250], [-70, 370]], rl: [[62, 250], [70, 370]], fat: 0, face: {}, bare: true, tilt: 0 };
/** Blends two poses. */
export function between(a, b, u) {
  const f = (x, y) => (Array.isArray(x) ? x.map((v, i) => f(v, y[i])) : mix(x, y, clamp(u)));
  a = { ...REST, ...a }; b = { ...REST, ...b };
  return { ...b, ...Object.fromEntries(['l', 'r', 'll', 'rl', 'fat', 'tilt'].map((k) => [k, f(a[k], b[k])])) };
}
/** A whole astronaut, about 800 tall, belly at 0,0. fat 0..1 blows the suit up. bare: no helmet. */
export function astronaut(c, t, pose) {
  const o = { ...REST, ...pose }, f = o.fat, w = 86 + 74 * f, sh = 84 + 70 * f;
  const limb = (a, pts, foot) => {
    const p = curve([a, ...pts], 10), end = p.at(-1), pre = p.at(-6), d = Math.atan2(end[1] - pre[1], end[0] - pre[0]);
    line(c, p, w + 26, NIGHT);
    if (foot) move(c, end[0], end[1], 1 + 0.35 * f, d - Math.PI / 2, () => { c.beginPath(); c.roundRect(-50, -20, 100 + 14, 76, 34); put(c, lin(c, 0, -20, 0, 60, [FIRE, ROSE]), 13); });
    else { disc(c, end[0] + Math.cos(d) * 26, end[1] + Math.sin(d) * 26, 45 + 12 * f); put(c, lin(c, end[0], end[1] - 40, end[0], end[1] + 60, [FIRE, ROSE]), 13); }
    line(c, p, w, lin(c, a[0] - 60, a[1] - 60, end[0] + 60, end[1] + 60, [CREAM, CREAM, SUN]));
    const q = p[Math.floor(p.length * 0.82)], q2 = p[Math.floor(p.length * 0.72)], n = Math.atan2(q[1] - q2[1], q[0] - q2[0]) + Math.PI / 2;
    for (const [m, h] of [[q, TEAL], [q2, SUN]]) line(c, [[m[0] - Math.cos(n) * w * 0.46, m[1] - Math.sin(n) * w * 0.46], [m[0] + Math.cos(n) * w * 0.46, m[1] + Math.sin(n) * w * 0.46]], 13, h);
  };
  c.beginPath(); c.roundRect(-128 - 30 * f, -150, 256 + 60 * f, 270, 50); put(c, lin(c, 0, -150, 0, 120, [TEAL, NIGHT]), 14); // the pack
  limb([-48 - 30 * f, 110], o.ll, true); limb([48 + 30 * f, 110], o.rl, true);
  limb([-sh, -94], o.l); limb([sh, -94], o.r);
  const T = curve([[0, -152 - 12 * f], [92 + 70 * f, -132 - 10 * f], [112 + 150 * f, -10], [96 + 130 * f, 130 + 20 * f], [0, 162 + 70 * f], [-96 - 130 * f, 130 + 20 * f], [-112 - 150 * f, -10], [-92 - 70 * f, -132 - 10 * f]], 9, true);
  path(c, T, true); put(c, rad(c, -70, -70, 30, 330 + 130 * f, [CREAM, [0.4, CREAM], [0.85, SUN], [1, FIRE]]), 14);
  c.save(); path(c, T, true); c.clip();
  [ROSE, FIRE, SUN, TEAL].forEach((h, i) => { c.fillStyle = h; c.beginPath(); c.ellipse(0, 46 + i * 21, 330, 40 + 26 * f, 0, 0, Math.PI); c.ellipse(0, 25 + i * 21, 330, 40 + 26 * f, 0, Math.PI, 0, true); c.fill(); });
  c.restore();
  c.beginPath(); c.roundRect(-52, -84, 104, 76, 14); put(c, TEAL, 9);
  [ROSE, SUN, CREAM].forEach((h, i) => { disc(c, -28 + i * 28, -58, 9 + 2 * Math.sin(t * 6 + i * 2)); c.fillStyle = h; c.fill(); });
  c.fillStyle = CREAM; c.fillRect(-34, -34, 68 * (0.5 + 0.5 * Math.sin(t * 2.3) ** 2), 10);
  disc(c, 0, -156 - 12 * f, 82, 25); put(c, lin(c, -80, 0, 80, 0, [CREAM, TEAL, NIGHT]), 12);
  move(c, 0, -258 - 20 * f, 0.46 + 0.1 * f, o.tilt, () => { if (!o.bare) helmet(c, t, 285, false); head(c, t, { puff: 1.3 * f, ...o.face }); if (!o.bare) helmet(c, t, 285); });
}
