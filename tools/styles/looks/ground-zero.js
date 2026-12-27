// Ground Zero: the engineer's blueprint. White lines on blueprint blue, measurements, and orange pencil on what failed.
import { shader, noise, row, say } from '../lib.js';

export const fonts = [['Big Shoulders Stencil Display', 'big-shoulders-stencil-display/files/big-shoulders-stencil-display-latin-800-normal.woff2', 800], ['IBM Plex Sans Condensed', 'ibm-plex-sans-condensed/files/ibm-plex-sans-condensed-latin-600-normal.woff2', 600]];
const LINE = '#e8f3ff', HOT = '#ff7a2f';

export async function build(W, H) {
  const paper = shader(W, H, `
    float n=fbm(p*.004+3.), f=fbm(p*vec2(.03,.002));
    col=mix(hex(0x0a3fa0),hex(0x1557c7),n*1.1); col*=.93+.12*f;
    vec2 g=abs(fract(p/40.)-.5)*40., G=abs(fract(p/200.)-.5)*200.;
    col+=vec3(.10,.13,.16)*(step(19.4,max(g.x,g.y))*.55+step(98.9,max(G.x,G.y))*.7);
    for(int i=1;i<3;i++){ float y=float(i)*640.+8.; col+=.055*exp(-abs(p.y-y)/5.)-.035*exp(-abs(p.y-y-9.)/9.); }
    col+=.045*exp(-abs(p.x-540.)/5.); col+=(h21(p)-.5)*.03; col*=1.-.30*smoothstep(500.,1250.,length(p-vec2(540.,960.)));`);
  return (c, t) => {
    c.drawImage(paper(0), 0, 0, 1080, 1920);
    c.lineCap = 'round';
    bridge(c, t);
    section(c);
    c.textAlign = 'center';
    c.font = '800 142px "Big Shoulders Stencil Display"';
    c.fillStyle = LINE;
    say(c, 'WHY DID THIS', 540, 232);
    say(c, 'BRIDGE TWIST?', 540, 372);
    c.strokeStyle = HOT; c.lineWidth = 7;
    const w = c.measureText('BRIDGE TWIST?').width;
    for (const d of [0, 9]) { c.beginPath(); c.moveTo(540 - w / 2 + d * 3, 398 + d); c.lineTo(540 + w / 2 - d * 2, 394 + d * 1.4); c.stroke(); }
    c.font = '800 88px "Big Shoulders Stencil Display"';
    c.textAlign = 'left';
    for (const [s, x, l] of row(c, ['ONLY', '42', 'MILES', 'AN', 'HOUR'], 540, 22)) {
      if (s === '42') { c.fillStyle = HOT; c.fillRect(x - 10, 1382, l + 20, 92); }
      c.lineJoin = 'round'; c.lineWidth = 16; c.strokeStyle = '#0d47ae';
      if (s !== '42') c.strokeText(s, x, 1460);
      c.fillStyle = s === '42' ? '#0a2f78' : LINE;
      c.fillText(s, x, 1460);
    }
  };
}
/** A drafted line: slightly uneven, runs a little past its ends. */
function rule(c, a, b, w = 3, ink = LINE, alpha = 1, past = 0) {
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d], n = Math.max(2, Math.ceil(d / 30));
  c.globalAlpha = alpha; c.strokeStyle = ink; c.lineWidth = w; c.beginPath();
  for (let i = 0; i <= n; i++) { const s = -past + ((d + 2 * past) * i) / n, k = 0.9 * noise(a[0] / 9 + s / 70, a[1] / 9); c[i ? 'lineTo' : 'moveTo'](a[0] + u[0] * s - u[1] * k, a[1] + u[1] * s + u[0] * k); }
  c.stroke(); c.globalAlpha = 1;
}
function bridge(c, t) {
  // metres: x along the span, y up, z across. Camera on one bank looking down the road.
  const eye = [-205, 58, 46], look = [0, 2, 4], F = 1750,
    sub = (a, b) => a.map((v, i) => v - b[i]), nrm = (a) => { const l = Math.hypot(...a); return a.map((v) => v / l); }, crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const f = nrm(sub(look, eye)), r = nrm(crs(f, [0, 1, 0])), u = crs(r, f);
  const P = (x, y, z) => { const d = sub([x, y, z], eye), k = F / dt(d, f); return [560 + dt(d, r) * k, 900 - dt(d, u) * k, k]; };
  const L = 130, wide = 13, twist = (x) => 0.72 * Math.sin((Math.PI * x) / L) * Math.cos(t * 2) * (Math.abs(x) < L ? 1 : 0),
    deck = (x, s, y = 0) => { const a = twist(x); return P(x, s * wide * Math.sin(a) + y * Math.cos(a) + 3 * Math.cos((Math.PI * x) / (2 * L)), s * wide * Math.cos(a) - y * Math.sin(a)); },
    cable = (x) => 8 + 44 * (Math.abs(x) < L ? (x / L) ** 2 : Math.max(0, 1 - (Math.abs(x) - L) / 85)) - (Math.abs(x) > L ? 8 * (1 - Math.max(0, 1 - (Math.abs(x) - L) / 85)) : 0),
    pw = (p, w) => Math.max(1.2, Math.min(7, (w * p[2]) / 6));
  // water
  for (let i = 0; i < 26; i++) { const z = -120 + i * 11, x = -60 + 90 * noise(i, 3); rule(c, P(x, -34, z), P(x + 50 + 40 * noise(i, 8), -34, z), 2, LINE, 0.28); }
  // deck fill, so the road reads as a surface
  for (let x = -L; x < L; x += 5) { const q = [deck(x, -1), deck(x + 5, -1), deck(x + 5, 1), deck(x, 1)]; c.fillStyle = Math.abs(twist(x)) > 0.42 ? 'rgba(255,122,47,.30)' : 'rgba(232,243,255,.13)'; c.beginPath(); q.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](p[0], p[1])); c.fill(); }
  for (let x = -L; x < L; x += 5) {
    const hot = Math.abs(twist(x)) > 0.42, ink = hot ? HOT : LINE;
    for (const s of [-1, 1]) { const a = deck(x, s), b = deck(x + 5, s), e = deck(x, s, -5), g = deck(x + 5, s, -5); rule(c, a, b, pw(a, 7), ink); rule(c, e, g, pw(a, 4), ink); rule(c, a, e, pw(a, 2.4), ink, 0.8); rule(c, (x / 5) % 2 ? a : e, (x / 5) % 2 ? g : b, pw(a, 2.2), ink, 0.7); }
    rule(c, deck(x, -1), deck(x, 1), pw(deck(x, 0), 2.2), ink, 0.6);
    if ((x / 5) % 2 === 0) rule(c, deck(x, 0), deck(x + 5, 0), pw(deck(x, 0), 4), ink, 0.9);
  }
  for (const s of [-1, 1]) {
    for (let x = -L - 80; x < L + 80; x += 4) { const a = P(x, cable(x), s * wide), b = P(x + 4, cable(x + 4), s * wide); if (a[2] > 0 && b[2] > 0 && a[2] < 34 && x > -L) rule(c, a, b, pw(a, 8)); }
    for (let x = -L + 10; x < L; x += 10) {
      const a = P(x, cable(x), s * wide), b = deck(x, s), snapped = s === 1 && (x === -60 || x === -50 || x === 60);
      if (!snapped) rule(c, a, b, pw(a, 2.4), LINE, 0.85);
      else { const m = [a[0] + (b[0] - a[0]) * 0.35, a[1] + (b[1] - a[1]) * 0.35]; rule(c, a, [m[0] + 14, m[1]], pw(a, 4), HOT); rule(c, b, [b[0] - 20, b[1] - 46], pw(a, 4), HOT); }
    }
  }
  for (const x of [L]) {
    for (const s of [-1, 1]) for (const o of [-2.4, 2.4]) rule(c, P(x + o, -34, s * (wide + 2.5)), P(x + o, 55, s * (wide + 1)), pw(P(x, 0, 0), 6), LINE, 1, 4);
    for (const y of [-14, 16, 34, 52]) { rule(c, P(x, y, -wide - 2), P(x, y, wide + 2), pw(P(x, y, 0), 6)); if (y < 52) for (const s of [-1, 1]) rule(c, P(x, y, s * (wide + 2)), P(x, y + 18, -s * (wide + 2)), pw(P(x, y, 0), 3), LINE, 0.8); }
  }
  // measurement of the lift between the two kerbs
  const a = deck(-65, -1), b = deck(-65, 1), X = Math.max(a[0], b[0]) + 70;
  note(c, X + 26, (a[1] + b[1]) / 2 + 10, ['ONE SIDE UP', 'THE OTHER DOWN'], HOT);
  rule(c, a, [X, a[1]], 2.5, HOT); rule(c, b, [X, b[1]], 2.5, HOT); rule(c, [X, a[1]], [X, b[1]], 4, HOT);
}
function note(c, x, y, lines, ink) { c.font = '600 34px "IBM Plex Sans Condensed"'; c.textAlign = 'left'; c.fillStyle = ink; lines.forEach((s, i) => c.fillText(s, x, y + i * 40 - (lines.length - 1) * 20)); }
/** End view of the deck: level, then tilted. */
function section(c) {
  const X = 540, Y = 1672;
  const beam = (a, ink, alpha, w) => {
    const R = (x, y) => [X + x * Math.cos(a) - y * Math.sin(a), Y + x * Math.sin(a) + y * Math.cos(a)], q = [[-290, -10], [290, -10], [290, 10], [-290, 10]].map((p) => R(...p));
    for (let i = 0; i < 4; i++) rule(c, q[i], q[(i + 1) % 4], w, ink, alpha);
    for (const s of [-1, 1]) { rule(c, R(s * 290, -52), R(s * 290, 62), w * 1.7, ink, alpha, 4); rule(c, R(s * 268, -52), R(s * 312, -52), w * 1.4, ink, alpha); rule(c, R(s * 268, 62), R(s * 312, 62), w * 1.4, ink, alpha); }
    for (let x = -260; x < 280; x += 40) rule(c, R(x, 10), R(x + 20, -10), w * 0.6, ink, alpha);
  };
  c.setLineDash([16, 12]); beam(0, LINE, 0.55, 3); c.setLineDash([]);
  beam(-0.34, HOT, 1, 5);
  c.strokeStyle = HOT; c.lineWidth = 4; c.beginPath(); c.arc(X, Y, 385, -0.34, 0); c.stroke();
  note(c, 60, 1600, ['SECTION A-A'], LINE);
  for (let i = 0; i < 3; i++) { const y = 1650 + i * 34; rule(c, [58, y], [160, y], 4); rule(c, [160, y], [142, y - 10], 4); rule(c, [160, y], [142, y + 10], 4); }
  note(c, 62, 1775, ['WIND'], LINE);
}
