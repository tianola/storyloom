// "Thin air": why a platform game lets you jump after the ledge. Scenes and captions are timed on the voice
// (words.json). Drawn by tools/pixel; rendered by tools/make_reel.py.
import * as P from '/tools/pixel/pixel.js';
import { hero, coyote, beetle, palm, blend, run, STAND, LEAP, DROP, CHEER } from '/tools/pixel/cast.js';
const { W, H, TAU, clamp, mix, ramp, back, chance, text, ground, burst, puff, coin, plate, bayer } = P;

const K = '#1a1233',
  PAPER = '#fff6e0',
  GOLD = '#ffe14d',
  RED = '#ff4d6d',
  MINT = '#8df06a';

export function build(words, D) {
  const at = (line, word, nth = 1) => {
    const bare = (w) => w.toLowerCase().replace(/[^a-z']/g, ''),
      hit = words[line - 1].filter((w) => bare(w.w) === word)[nth - 1];
    if (!hit) throw new Error(`line ${line} does not say "${word}"`);
    return hit.s;
  };
  const big = (b, s, x, y, c = PAPER, k = 2, o = {}) => text(b, s, x, y, c, { k, edge: K, ...o });
  /** A word that drops in and shakes for a moment. */
  const shout = (b, s, x, y, c, t, from, to = 1e9, k = 2) => {
    if (t < from || t > to) return;
    const u = (t - from) / 0.16;
    big(b, s, x + (u > 1 && u < 2.6 ? Math.round(Math.sin(t * 90)) : 0), y - 16 * (1 - back(u)), c, k);
  };
  const ghosts = (b, pose, t, n = 3, step = 0.07) => {
    for (let i = n; i > 0; i--) hero(b, pose(t - i * step), t - i * step, ['#ffc7e6', '#d49be8', '#a77bd8'][i - 1]);
  };

  // ---- A: the ledge at sunset, also the last picture
  const dusk = P.sky(['#2b1b63', '#43217c', '#6a2a8f', '#97379a', '#c94b97', '#f06a86', '#ff9470', '#ffc067'], { stars: 34 });
  const sunset = (b, t, shift = 0) => {
    b.put(dusk);
    P.twinkle(b, t, 8, 1, 70);
    P.sun(b, 98, 122, 25);
    P.cloud(b, ((8 + t * 2 - shift * 0.15 + 900) % 190) - 30, 92);
    P.cloud(b, ((104 + t * 1.3 - shift * 0.1 + 900) % 190) - 30, 80, '#e58bb8', '#b85aa6');
    P.ridge(b, 'hill', 178, 62, 34, 40 + shift * 0.3, '#7a2f8a', '#a848a3', 3);
    P.ridge(b, 'hill', 196, 52, 25, 12 + shift * 0.55, '#4a1f6e', '#6f2f8c', 7);
    for (const [i, x] of [20, 74, 128, 170].entries()) {
      const y = 104 + Math.sin(t * 2 + i) * 3 + i * 5,
        X = ((x + t * 9 - shift * 0.2 + 900) % 180) - 20,
        f = Math.sin(t * 9 + i) > 0 ? 1 : -1;
      b.rect(X - 2, y - f, 2, 1, K);
      b.rect(X, y, 1, 1, K);
      b.rect(X + 1, y - f, 2, 1, K);
    }
  };
  const flower = (b, x, y, t, c) => {
    const s = Math.round(Math.sin(t * 2.2 + x) * 1);
    b.rect(x, y - 6, 1, 6, '#2fbf71');
    b.rect(x - 1 + s, y - 9, 3, 3, c);
    b.rect(x + s, y - 8, 1, 1, GOLD);
  };
  const ledge = (b, t, dy) => {
    P.lava(b, 222 + Math.max(0, dy(60)), t);
    ground(b, 'grass', -10, 38, 150, dy);
    ground(b, 'grass', 112, 160, 140, dy, { id: 40 });
    for (const [x, c] of [[4, RED], [14, '#c7a7ff'], [27, PAPER]]) flower(b, x, 150 + dy(x), t, c);
    flower(b, 129, 140 + dy(129), t, RED);
  };
  const jumpA = at(1, 'jump');
  const airy = (t) => {
    // legs turning over nothing, then a push off the air itself
    const u = clamp((t - jumpA) / 1.05),
      hang = { ...STAND, k: 2.5, x: 70, y: 151 + Math.sin(t * 3) * 1.5, ...run(t + 0.06, 3.4), eye: 'wide', down: 0.7, mouth: 1 };
    if (t < jumpA) return hang;
    return { ...hang, ...blend(LEAP, STAND, ramp(u, 0.75, 1)), hop: 0, k: 2.5, x: mix(70, 117, ramp(u, 0, 1)), y: mix(151, 140, u) - 21 * 4 * u * (1 - u) * 0.9, sq: 1 + 0.12 * Math.sin(u * Math.PI), eye: 'open', down: 0 };
  };
  const air = {
    name: 'air',
    from: -1,
    dur: 0.4,
    bg: sunset,
    fg(b, t, dy) {
      ledge(b, t, dy);
      for (let i = 0; i < 4; i++) {
        const s = ((t * 3.4 * 2 + i * 0.5) % 2) / 2;
        if (t < jumpA) b.rect(62 - s * 22 + i * 3, 153 + s * 6 + (i % 2) * 3, s < 0.6 ? 2 : 1, s < 0.6 ? 2 : 1, PAPER);
      }
      const s = t - jumpA;
      if (s > 0 && s < 0.45) {
        const r = 6 + s * 44;
        b.fill(0, 140, W, 164, PAPER, (x, y) => {
          const d = Math.hypot(x - 70, (y - 153) * 3.2);
          return d < r && d > r - 4 * (1 - s / 0.5);
        });
      }
      burst(b, 70, 154, s, { n: 12, up: 10 });
      puff(b, 117, 140, t - jumpA - 1.05);
    },
    hero: airy,
    over(b, t) {
      if (t > 3.2) return;
      big(b, 'Why can you', 67, 32);
      big(b, 'jump off', 67, 50);
      big(b, 'thin air?', 67, 68 + (t > at(1, 'thin') && t < at(1, 'thin') + 0.12 ? -2 : 0), GOLD);
    },
  };

  // ---- B: the late press, in slow motion over the gap
  const edge = at(2, 'edge'),
    press = at(2, 'jump'),
    late = at(2, 'late'),
    works = at(2, 'works'),
    shiftB = (t) => 60 * ramp(t, 3.3, edge) + 26 * ramp(t, works - 0.3, works + 0.5);
  const lateRun = (t) => {
    const base = { ...STAND, k: 2, ...run(t, 3) };
    if (t < edge) return { ...base, x: mix(-14, 38, clamp((t - 3.3) / (edge - 3.3))), y: 150 };
    const go = works - 0.32;
    if (t < go) {
      const u = clamp((t - edge) / (go - edge));
      return { ...base, ...run(edge + (t - edge) * 0.45, 3), x: mix(38, 72, u), y: 150 + 9 * u * u, eye: 'wide', down: u > 0.3 ? 1 : 0, mouth: 1 };
    }
    const u = clamp((t - go) / 0.75);
    return { ...base, ...LEAP, hop: 0, x: mix(72, 116, u), y: mix(159, 136, u) - 26 * 4 * u * (1 - u), eye: 'happy' };
  };
  const lateScene = {
    name: 'late',
    from: 3.3,
    dur: 0.45,
    bg: (b, t) => sunset(b, t, shiftB(t)),
    fg(b, t, dy) {
      P.lava(b, 222 + Math.max(0, dy(60)), t);
      ground(b, 'grass', -22, 42, 150, dy, { id: 3 });
      ground(b, 'grass', 100, 164, 136, dy, { id: 50 });
      flower(b, 12, 150 + dy(12), t, RED);
      flower(b, 34, 150 + dy(34), t, '#c7a7ff');
      const got = works + 0.05;
      for (let i = 0; i < 4; i++) {
        const x = 80 + i * 13,
          y = 100 - Math.sin((i / 3) * Math.PI) * 9 + dy(x),
          when = got + i * 0.12;
        if (t < when) coin(b, x, y, t + i * 0.1, 4);
        else burst(b, x, y, t - when, { n: 7, speed: 34, c: [GOLD, PAPER], fall: 30, seed: i });
      }
      if (t > edge && t < works) {
        // how far past the ledge he is
        const x = lateRun(t).x;
        b.rect(42, 164, x - 42, 1, PAPER);
        b.rect(42, 161, 1, 7, PAPER);
        b.rect(x, 161, 1, 7, PAPER);
      }
      if (t > press - 0.35 && t < works + 0.4) {
        const y = mix(-30, 80, back((t - press + 0.35) / 0.25)),
          x = 27 - 60 * ramp(t, works + 0.1, works + 0.4),
          d = ramp(t, press, press + 0.07) * (1 - ramp(t, works - 0.25, works - 0.1));
        P.button(b, x, y, d, 16);
        if (d > 0.5) for (let i = 0; i < 8; i++) {
          const a = (i / 8) * TAU + 0.2,
            r = 22 + 3 * Math.sin(t * 20);
          b.limb(27 + Math.cos(a) * r, y + Math.sin(a) * r * 0.85, 27 + Math.cos(a) * (r + 4), y + Math.sin(a) * (r + 4) * 0.85, 0.7, 0.7, PAPER);
        }
      }
      if (t > works - 0.32 && t < 7.05) ghosts(b, (q) => lateRun(Math.max(works - 0.32, q)), t);
      burst(b, 72, 160, t - works + 0.32, { n: 12, up: 8 });
    },
    hero: lateRun,
    over(b, t) {
      shout(b, 'too late', 67, 44, RED, t, at(2, 'too'), at(2, 'still') - 0.05);
      shout(b, 'still OK!', 67, 44, MINT, t, at(2, 'still'), 7.05);
    },
  };

  // ---- C: is it a bug?
  const night = P.sky(['#0c1030', '#10204a', '#123a5a', '#176058', '#2a9a62', '#7be07a'], { foot: 215 });
  const bug = {
    name: 'bug',
    from: 7.05,
    dur: 0.45,
    bg(b, t) {
      b.put(night);
      for (let i = 0; i < 17; i++) for (let j = 0; j < 9; j++) {
        const y = ((j * 11 + chance(i) * 99 + t * (26 + 30 * chance(i + 9))) % 170) - 8;
        if (chance(i * 31 + j) > 0.35) text(b, chance(i * 7 + j * 3 + Math.floor(t * 6)) > 0.5 ? '1' : '0', i * 8 + 4, y, j % 3 ? '#1d7a5c' : '#2fbf71');
      }
      const g = Math.floor(t * 14);
      if (g % 5 === 0) for (let i = 0; i < 3; i++) {
        const y = Math.floor(chance(g + i) * 200);
        b.rect(0, y, W, 2 + chance(g * 3 + i) * 5, i % 2 ? '#ff4d9d' : '#35e0c8');
      }
    },
    fg(b, t, dy) {
      ground(b, 'cave', -4, 150, 152, dy, { id: 5 });
      P.relics(b, [['gem', 14, 198], ['shell', 60, 218], ['gem', 106, 204]], '#2fbf71', '#b8ffc0', dy);
      beetle(b, mix(190, 84, back(clamp((t - 7.2) / 0.75))), 152 + dy(90) * 0.6, t, 1.45);
    },
    hero: (t) => ({ ...STAND, k: 1.7, x: 20 - 3 * ramp(t, 7.9, 8.2), y: 152, a1: [1.4 + 0.1 * Math.sin(t * 20), 0.5], a2: [-1.1, 0.4], lean: -0.25, eye: 'wide', mouth: 1, look: 1 }),
    over(b, t) {
      shout(b, 'a bug?', 67, 62, GOLD, t, at(2, 'bug') - 0.05, 8.95, 3);
    },
  };

  // ---- D: somebody put it there
  const room = new P.Buf();
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) room.px(x, y, (y / 200 + bayer(x, y) * 0.2) > 0.62 ? '#33235f' : '#271a4d');
  for (let y = 6; y < 170; y += 12) for (let x = (y / 6) % 2 ? 4 : 12; x < W; x += 16) room.rect(x, y, 1, 1, '#46327c');
  const code = [
    ['if left_ledge:', '#8d86b5'],
    [' grace = 0.1s', GOLD],
    ['if jump and', '#8d86b5'],
    ['   grace > 0:', GOLD],
    ['  let them jump', MINT],
  ];
  const desk = {
    name: 'desk',
    from: at(3, 'nope') - 0.05,
    dur: 0.5,
    bg(b, t) {
      b.put(room);
      // window with the city, a shelf, a poster
      b.rect(6, 18, 36, 40, K);
      b.rect(8, 20, 32, 36, '#43217c');
      P.twinkle(b, t, 4, 21, 40);
      for (const [x, h] of [[8, 12], [14, 20], [21, 9], [26, 25], [33, 15]]) {
        b.rect(x, 56 - h, 6, h, '#1d1240');
        for (let j = 0; j < h - 3; j += 4) if (chance(x + j + Math.floor(t * 0.7)) > 0.45) b.rect(x + 2, 58 - h + j, 1, 2, GOLD);
      }
      b.rect(23, 20, 1, 36, K);
      b.rect(94, 20, 32, 38, K);
      b.rect(96, 22, 28, 34, '#c94b97');
      P.sun(b, 110, 42, 10);
      b.rect(96, 50, 28, 6, '#4a1f6e');
      b.rect(48, 44, 40, 3, '#96506c');
      for (const [i, c] of [RED, '#35e0c8', GOLD, '#c7a7ff', MINT].entries()) b.rect(51 + i * 5, 32 + (i % 2) * 2, 4, 12 - (i % 2) * 2, c);
      coin(b, 82, 38, t, 4);
    },
    fg(b, t, dy) {
      const o = dy(67);
      b.rect(0, 150 + o, W, 100, '#7a3b5e');
      b.rect(0, 150 + o, W, 3, '#c9764f');
      for (let y = 160; y < H; y += 13) b.rect(0, y + o, W, 1, '#5c2a53');
      // monitor
      b.rect(52, 140 + o, 32, 10, '#6f6596');
      b.rect(46, 147 + o, 44, 4, '#8d86b5');
      b.rect(13, 64 + o, 110, 78, K);
      b.rect(14, 65 + o, 108, 76, '#b9b0d8');
      b.rect(14, 65 + o, 108, 2, '#e4def5');
      b.rect(14, 138 + o, 108, 3, '#8d86b5');
      b.rect(19, 70 + o, 98, 62, K);
      b.rect(20, 71 + o, 96, 60, '#140e33');
      b.rect(112, 135 + o, 3, 2, Math.sin(t * 6) > 0 ? MINT : '#2fbf71');
      let left = Math.floor((t - 8.95) * 54);
      code.forEach(([s, c], i) => {
        const part = s.slice(0, Math.max(0, left));
        left -= s.length;
        if (part) text(b, part, 24, 80 + i * 10 + o, c, { at: 0 });
        if (left < 0 && left > -s.length && Math.sin(t * 18) > -0.4) b.rect(25 + P.wide(part || ' '), 73 + i * 10 + o, 4, 7, PAPER);
      });
      // the keyboard, close to us, and two hands on it
      b.rect(9, 193 + o, 117, 40, K);
      b.rect(10, 194 + o, 115, 38, '#6f6596');
      for (let r = 0; r < 4; r++) for (let i = 0; i < 11; i++) {
        const hit = chance(i * 5 + r * 17 + Math.floor(t * 11)) > 0.9,
          x = 12 + i * 10 + (r % 2) * 2;
        b.rect(x, 196 + r * 9 + o, 9, 7, K);
        b.rect(x, 195 + r * 9 + o + (hit ? 1 : 0), 8, 6, hit ? GOLD : r === 3 && i > 2 && i < 8 ? '#c7a7ff' : '#e4def5');
      }
      for (const [i, x] of [38, 96].entries()) {
        const n = Math.floor(t * 11 + i * 0.5),
          X = x + (chance(n + i * 9) - 0.5) * 16,
          Y = 218 + o - 4 * Math.abs(Math.sin(t * 34 + i * 1.6));
        for (const [c, e] of [[K, 1], ['#ff8a3c', 0]]) b.limb(X, Y + 8, x + (i ? 14 : -14), 250 + o, 7 + e, 8 + e, c);
        for (const [c, e] of [[K, 1], [PAPER, 0]]) {
          b.oval(X, Y + 3, 8 + e, 6 + e, c);
          for (const q of [-6, -2, 2, 6]) b.limb(X + q, Y, X + q * 1.15, Y - 6 + (chance(n + q + 20) > 0.6 ? 2 : 0), 1.9 + e, 1.7 + e, c);
        }
      }
      // mug
      b.rect(105, 144 + o, 12, 12, K);
      b.rect(106, 145 + o, 10, 10, '#35e0c8');
      b.rect(117, 147 + o, 3, 6, K);
      for (let i = 0; i < 6; i++) b.rect(110 + Math.sin(t * 4 + i) * 2, 141 - i * 2.4 + o, 2, 1, '#e4def5');
    },
    hero: (t) => ({ ...STAND, k: 1.5, x: 13, y: 151, a1: [1.9 + 0.5 * Math.sin(t * 24), 0.3], a2: [1.6 + 0.5 * Math.cos(t * 24), 0.3], lean: 0.12, look: 1, eye: t > at(3, 'purpose') ? 'happy' : 'open' }),
    over(b, t) {
      const u = back((t - at(3, 'purpose') - 0.05) / 0.2);
      if (t > at(3, 'purpose') + 0.05) for (const [c, e] of [[K, 2], [MINT, 0]]) {
        b.limb(94, 104, 99, 111, 2.4 * u + e, 2.4 * u + e, c);
        b.limb(99, 111, 111, 90, 2.4 * u + e, 2.4 * u + e, c);
      }
    },
  };

  // ---- E: coyote time
  const hot = P.sky(['#3a1d5c', '#6e2a6e', '#b03c68', '#e8604f', '#ff9a4a', '#ffd05c', '#fff0b0'], { stars: 14, foot: 170 });
  const cliffAt = at(3, 'cliff'),
    notes = at(3, 'notices'),
    fallAt = notes + 0.42;
  // the edge of the cliff comes in from the right and stops when he has run past it
  const run1 = (t) => (t - 10.8) * 62;
  const endX = (t) => 66 + Math.max(0, cliffAt + 0.12 - t) * 62 - 10 * ramp(t, cliffAt + 0.1, cliffAt + 0.6);
  const cactus = (b, x, y) => {
    for (const [c, e] of [[K, 1], ['#2f8f5e', 0]]) {
      b.limb(x, y, x, y - 22, 3 + e, 3 + e, c);
      b.limb(x - 7, y - 12, x - 7, y - 17, 1.6 + e, 1.6 + e, c);
      b.limb(x - 7, y - 11, x, y - 11, 1.6 + e, 1.6 + e, c);
      b.limb(x + 7, y - 9, x + 7, y - 15, 1.6 + e, 1.6 + e, c);
      b.limb(x + 7, y - 8, x, y - 8, 1.6 + e, 1.6 + e, c);
    }
    b.rect(x - 1, y - 21, 1, 18, '#6fd08a');
  };
  const desert = {
    name: 'coyote',
    from: at(3, 'called') - 0.25,
    dur: 0.5,
    bg(b, t) {
      const s = run1(Math.min(t, cliffAt + 0.15));
      b.put(hot);
      P.sun(b, 30, 104, 22, '#fff6c8', '#ffe08a');
      P.cloud(b, ((90 - s * 0.05 + 400) % 200) - 30, 88, '#ffd0a0', '#e8804f');
      P.cloud(b, ((30 - s * 0.03 + 400) % 210) - 40, 50, '#d9646a', '#a8405a', 2);
      for (let i = 0; i < 2 && t > 12.75; i++) {
        // vultures
        const a = t * 1.1 + i * 2.4,
          x = 88 + Math.cos(a) * 24,
          y = 66 + Math.sin(a) * 7 + i * 9,
          f = Math.round(Math.sin(t * 6 + i) * 2);
        for (const q of [-1, 1]) b.limb(x, y, x + q * 6, y - 2 - f, 1.3, 0.6, K);
      }
      P.ridge(b, 'mesa', 172, 62, 30, s * 0.14 + 20, '#a8405a', '#d9646a', 4);
      P.ridge(b, 'mesa', 184, 46, 23, s * 0.35 + 60, '#7a2a52', '#a8405a', 8);
    },
    fg(b, t, dy) {
      const s = run1(Math.min(t, cliffAt + 0.12)),
        end = endX(t),
        first = end - Math.ceil((end + 32) / 16) * 16;
      // canyon floor far below
      P.ridge(b, 'hill', 232 + dy(120), 12, 20, s * 0.6, '#5c1f45', '#7a2a52', 5);
      for (const [i, x] of [20, 120, 235].entries()) if (x + 26 - s + 66 + (cliffAt + 0.12 - 10.8) * 62 - 210 < end - 6) cactus(b, x + 26 - s + 66 + (cliffAt + 0.12 - 10.8) * 62 - 210 - (i === 2 ? 10 : 0), 150 + dy(x));
      ground(b, 'sand', first, end, 150, dy, { id: 2 });
      P.relics(b, [['skull', end - 44, 196], ['bone', end - 28, 222], ['shell', end - 100, 204], ['bone', end - 150, 214], ['skull', end - 210, 200], ['shell', end - 262, 220]], '#ffe0b0', '#fff6e0', dy);
      if (t < cliffAt) for (let i = 0; i < 6; i++) {
        const q = (t * 2.6 + i / 6) % 1;
        b.oval(52 - q * 34, 149 - q * 8, 3.4 * (1 - q) + 0.5, 3.4 * (1 - q) + 0.5, i % 2 ? '#ffe08a' : '#f2b456');
      }
      const c = { x: 74, y: 150, k: 2.5, pace: t * 3.1 };
      if (t > cliffAt) c.x = mix(74, 95, ramp(t, cliffAt, cliffAt + 0.75));
      if (t > cliffAt + 0.75) Object.assign(c, { pace: 0.08 + 0.02 * Math.sin(t * 30), look: 0 });
      if (t > notes) Object.assign(c, { look: 1, wide: 1, pace: 0.1 });
      if (t > fallAt - 0.12) Object.assign(c, { look: 0, wide: 1, ear: 0 });
      if (t > fallAt) {
        const q = t - fallAt;
        c.y = 150 + 520 * q * q;
        c.stretch = 1 - Math.min(0.3, q * 1.4);
        c.ear = -1;
        for (let i = 0; i < 5; i++) b.rect(76 + i * 10, 128 + ((i * 17) % 23) + q * 60, 1, 14, PAPER);
      }
      if (t < fallAt + 0.5) coyote(b, { ...c, y: c.y + dy(70) });
      if (t > cliffAt && t < fallAt) for (let i = 0; i < 3; i++) b.rect(c.x - 16 + i * 12 + 2 * Math.sin(t * 40 + i), 153 + (i % 2) * 2, 3, 1, PAPER);
      const land = t - fallAt - 0.42;
      if (land > 0 && land < 0.5) for (let i = 0; i < 5; i++) b.oval(96 + (i - 2) * 9 * (0.5 + land * 2), 214 - land * 16 - (i % 2) * 3, 6 * (1 - land * 1.8) + 1, 6 * (1 - land * 1.8) + 1, i % 2 ? '#ffe08a' : PAPER);
    },
    // the hero follows and stops at the edge in time
    hero: (t) => {
      const e = endX(t),
        x = Math.min(16, e - 20),
        stop = ramp(t, cliffAt - 0.05, cliffAt + 0.25);
      return blend({ ...STAND, k: 1.6, x, y: 150, ...run(t, 3.2) }, { ...STAND, k: 1.6, x: Math.min(e - 14, 40), y: 150, lean: t > notes ? 0.25 : -0.1, hop: 0, a1: [t > notes ? 2.4 : 0.5, 0.4], look: 1, down: t > fallAt ? 1.4 : 0, eye: t > notes ? 'wide' : 'open', mouth: t > notes ? 1 : 0 }, stop);
    },
    over(b, t) {
      const f = at(3, 'coyote') - 0.05,
        g = at(3, 'time') - 0.05;
      shout(b, 'COYOTE', 67, 42, PAPER, t, f, 12.75, 3);
      shout(b, 'TIME', 67, 70, GOLD, t, g, 12.75, 3);
      if (t > notes && t < fallAt + 0.1) big(b, '!', 118, 92 - 3 * Math.abs(Math.sin(t * 16)), RED, 3);
    },
  };

  // ---- F: how late?
  const cold = P.sky(['#101c48', '#1c3673', '#3563a8', '#6fa6d8', '#b5dcf2', '#eef9ff'], { stars: 26, foot: 190 });
  const cel = at(4, 'celeste'),
    tenth = at(4, 'tenth'),
    blinkAt = at(4, 'blink');
  const flakes = (b, t) => {
    for (let i = 0; i < 46; i++) {
      const z = 0.5 + chance(i),
        x = (chance(i * 3) * 160 - t * 14 * z + 1600) % 150,
        y = (chance(i * 5) * 240 + t * 30 * z) % 240;
      b.rect(x - 6, y, z > 1.1 ? 2 : 1, z > 1.1 ? 2 : 1, PAPER);
    }
  };
  const pine = (b, x, y, k = 1) => {
    b.rect(x - 1, y - 4, 3, 4, '#3e1b45');
    for (let j = 0; j < 3; j++) {
      const w = (11 - j * 2.6) * k,
        Y = y - 3 - j * 7 * k;
      b.poly([[x - w, Y], [x + w + 0.5, Y], [x + 0.25, Y - 11 * k]], '#1f5f6a');
      b.poly([[x - w * 0.55, Y - 5 * k], [x + w * 0.55, Y - 5 * k], [x + 0.25, Y - 11 * k]], '#eef9ff');
    }
  };
  const snowWorld = (b, t) => {
    b.put(cold);
    P.twinkle(b, t, 7, 5, 60);
    P.ridge(b, 'peak', 190, 112, 62, 24, '#3a5c9c', '#7fa8d8', 3, '#e6f4ff');
    P.ridge(b, 'peak', 200, 70, 38, 50 + t * 1.5, '#27437f', '#4f78b5', 6, '#b5d4f2');
  };
  const gap = (t) => clamp((t - tenth - 0.45) / 0.5); // the grace time running out, slowed down five times
  const howLate = {
    name: 'howlate',
    from: at(5 - 1, 'so') - 0.12,
    dur: 0.5,
    bg: snowWorld,
    fg(b, t, dy) {
      ground(b, 'snow', -10, 54, 150, dy, { id: 8 });
      ground(b, 'snow', 122, 170, 158, dy, { id: 80 });
      pine(b, 9, 150 + dy(9));
      pine(b, 25, 150 + dy(25), 0.7);
      for (let i = 0; i < 3; i++) {
        const on = t > at(4, 'how') + i * 0.2,
          x = 68 + i * 24;
        if (!on || t > cel - 0.05) continue;
        hero(b, { ...STAND, k: 1.45, x, y: 150 + i * i * 3, ...run(0.1 + i * 0.06, 3) }, t, ['#ffffff', '#b5dcf2', '#7fb0e0'][i]);
        big(b, '?', x + 2, 112 + i * i * 3 - 2 * Math.abs(Math.sin(t * 9 + i)), GOLD);
      }
      flakes(b, t);
      if (t > tenth - 0.3 && t < blinkAt - 1.05) {
        const u = gap(t),
          y = 78;
        b.rect(16, y, 103, 13, K);
        b.rect(18, y + 2, 99, 9, '#27376f');
        b.rect(18, y + 2, 99 * (1 - u), 9, u < 0.6 ? MINT : u < 0.85 ? GOLD : RED);
        b.rect(18, y + 2, 99 * (1 - u), 2, PAPER);
        for (let i = 1; i < 6; i++) b.rect(18 + i * 16.5, y + 2, 1, 9, K);
      }
    },
    hero: (t) => {
      const s = clamp((t - cel) / 0.45),
        u = gap(t);
      if (t < cel - 0.1) return { ...STAND, k: 1.6, x: 44, y: 150, a1: [1.5, 0.2], lean: 0.1, look: 1 };
      return { ...STAND, k: 1.8, ...run(cel + (t - cel) * (t > tenth - 0.3 ? 0.5 : 1), 2.8), x: mix(44, 64, s) + 26 * u, y: 150 + 8 * u * u, eye: 'wide', down: u, mouth: u };
    },
    over(b, t) {
      if (t > tenth - 0.1 && t < 21.1) {
        big(b, `${(0.1 * (1 - gap(t))).toFixed(2)} s`, 67, 70, GOLD, 4);
        if (t > tenth + 0.05) text(b, "Celeste's own code", 67, 30, PAPER, { edge: K });
      } else if (t > cel && t < tenth) shout(b, 'in Celeste', 67, 60, PAPER, t, cel);
    },
  };

  // ---- G: one blink, his face fills the screen
  const blink = {
    name: 'blink',
    from: at(4, 'which') - 0.05,
    dur: 0.42,
    bg: snowWorld,
    fg(b, t) {
      flakes(b, t);
    },
    hero: (t) => {
      const q = t - blinkAt,
        shut = q < 0 ? 0 : Math.min(ramp(q, 0, 0.07), 1 - ramp(q, 0.16, 0.26));
      return { ...STAND, k: 10.5, x: 50, y: 292 + Math.sin(t * 2.5) * 1.5, a1: [-0.9, 0.2], a2: [-0.9, 0.2], open: 1 - shut * 0.99, look: Math.sin(t * 3) * 0.5 };
    },
  };

  // ---- H: too early
  const day = P.sky(['#1c4f9f', '#2f7fc8', '#55b0e0', '#9adcea', '#dcf6e8', '#fff6d0'], { foot: 180 });
  const pr = at(5, 'press'),
    mem = at(5, 'remembers'),
    j1 = at(5, 'jump'),
    j2 = at(5, 'land');
  const early = {
    name: 'early',
    from: at(5, 'and') - 0.12,
    dur: 0.5,
    bg(b, t) {
      b.put(day);
      P.sun(b, 22, 84, 13, '#fffbe0', '#fff0a0');
      P.cloud(b, ((20 + t * 5) % 190) - 30, 70, '#ffffff', '#bfe6f2');
      P.cloud(b, ((120 + t * 3.4) % 190) - 30, 104, '#ffffff', '#bfe6f2');
      P.cloud(b, ((70 + t * 2.4) % 190) - 30, 128, '#e4f7ff', '#a5d8ea');
      P.ridge(b, 'hill', 196, 50, 30, t * 3, '#3f9f8f', '#7fd0a8', 11);
      P.ridge(b, 'hill', 210, 44, 22, t * 6 + 40, '#2b7a78', '#4fae90', 12);
    },
    fg(b, t, dy) {
      ground(b, 'grass', -6, 170, 154, dy, { id: 21 });
      P.relics(b, [['bone', 18, 206], ['gem', 66, 220], ['skull', 104, 200]], '#e8b8c8', '#fff6e0', dy);
      for (const [x, c] of [[8, RED], [20, PAPER], [112, GOLD], [126, RED]]) flower(b, x, 154 + dy(x), t, c);
      for (const [i, x] of [96, 109, 122].entries()) {
        const when = j2 + 0.12 + i * 0.1;
        if (t < when) coin(b, x, 108 - i * 5 + dy(x), t + i * 0.1, 4);
        else burst(b, x, 108 - i * 5, t - when, { n: 7, speed: 34, c: [GOLD, PAPER], fall: 30 });
      }
      const p = early.hero(t);
      if (t > pr && t < j1 - 0.1) {
        // still this far from the ground
        b.rect(p.x + 20, p.y, 1, 154 - p.y, RED);
        b.rect(p.x + 17, p.y, 7, 1, RED);
        b.rect(p.x + 17, 153, 7, 1, RED);
      }
      for (const q of [j1, j2]) {
        puff(b, early.hero(q).x, 154, t - q);
        burst(b, early.hero(q).x, 153, t - q, { n: 10, up: 20, c: [PAPER, MINT] });
      }
      if (t > j2 && t < 27.15) ghosts(b, (q) => early.hero(Math.max(j2, q)), t);
    },
    hero: (t) => {
      const base = { ...STAND, k: 2, ...DROP };
      if (t < j1) {
        const u = clamp((t - 22.5) / (j1 - 22.5));
        return { ...base, x: 48, y: mix(78, 154, u < 0.8 ? u * 0.5 : 0.4 + (u - 0.8) * 3), down: 1, a1: [2 + 0.3 * Math.sin(t * 18), 0.2], a2: [-2 - 0.3 * Math.sin(t * 18 + 1), -0.2], eye: t < pr ? 'open' : 'wide' };
      }
      if (t < j2) {
        const u = (t - j1) / (j2 - j1);
        return { ...base, ...(u < 0.55 ? LEAP : DROP), x: mix(48, 62, u), y: 154 - 40 * 4 * u * (1 - u), sq: u < 0.06 || u > 0.95 ? 0.8 : 1.05, eye: 'happy' };
      }
      const u = clamp((t - j2) / 1.1);
      return { ...base, ...LEAP, x: mix(62, 128, u), y: 154 - 46 * 4 * u * (1 - u), sq: u < 0.05 ? 0.8 : 1.05, eye: 'happy' };
    },
    over(b, t) {
      if (t > pr - 0.3 && t < mem - 0.1) {
        const u = back((t - pr + 0.3) / 0.25);
        P.button(b, 104, mix(-30, 70, u), ramp(t, pr, pr + 0.07) * (1 - ramp(t, pr + 0.35, pr + 0.45)), 16);
      }
      shout(b, 'too early', 67, 40, RED, t, at(5, 'too'), mem - 0.1);
      if (t >= mem - 0.1 && t < j1 + 0.02) {
        // the press waits in his head
        const u = back((t - mem + 0.1) / 0.22);
        P.bubble(b, 92, 62, 44 * u + 4, 34 * u + 2, -1);
        if (u > 0.6) {
          P.button(b, 92, 60, 0.4 + 0.4 * Math.sin(t * 12), 11);
          for (let i = 0; i < 4; i++) b.rect(80 + i * 7, 76, 4, 1, i < ((t * 8) % 5) ? '#2fbf71' : '#c9b8dc');
        }
      }
      if (t > j1 && t < j1 + 0.55) big(b, 'jump!', 100, 78 - 14 * (t - j1), MINT, 2);
    },
  };

  // ---- I: the corner
  const dark = P.sky(['#0f0c26', '#171338', '#221c50', '#30276a', '#413385'], { foot: 190 });
  const smack = at(6, 'head'),
    nudge = at(6, 'nudges');
  const cave = {
    name: 'corner',
    from: at(6, 'what') - 0.12,
    dur: 0.5,
    bg(b, t) {
      b.put(dark);
      P.ridge(b, 'peak', 190, 90, 26, 10, '#1d1840', '#352b66', 14);
      for (let i = 0; i < 9; i++) {
        const x = i * 17 - 3,
          h = 14 + chance(i * 3) * 26;
        b.poly([[x - 7, 0], [x + 9, 0], [x + 1, h]], '#2b2656');
        b.poly([[x - 7, 0], [x - 3, 0], [x + 1, h]], '#3f3878');
      }
      for (const [i, [x, y, c]] of [[8, 157, '#35e0c8'], [126, 157, '#ff4d9d'], [42, 157, '#c7a7ff'], [104, 157, '#35e0c8']].entries()) {
        const on = 0.6 + 0.4 * Math.sin(t * 3 + i * 2);
        b.fill(x - 13, y - 17, x + 13, y + 9, c, (X, Y) => Math.hypot(X - x, Y - y + 4) < 12 * on && bayer(X, Y) < 0.2);
        for (const [d, h] of [[-4, 8], [0, 14], [4, 9]]) {
          b.poly([[x + d - 2.5, y], [x + d + 2.5, y], [x + d + 1.5, y - h], [x + d, y - h - 3], [x + d - 1.5, y - h]], c);
          b.rect(x + d - 1, y - h, 1, h - 2, PAPER);
        }
      }
    },
    fg(b, t, dy) {
      ground(b, 'cave', -4, 150, 156, dy, { id: 11 });
      P.relics(b, [['gem', 24, 212], ['skull', 62, 200], ['gem', 104, 220], ['gem', 112, 198]], '#35e0c8', '#d8fff6', dy);
      const shake = t > smack && t < smack + 0.2 ? Math.round(Math.sin(t * 100)) : 0;
      ground(b, 'gold', 78, 142, 82 + shake, dy, { deep: 2, id: 14 });
      ground(b, 'gold', -22, 26, 82, dy, { deep: 2, id: 17 });
      b.rect(22, 144 + dy(22), 3, 12, '#8d4a26');
      b.poly([[20, 144 + dy(22)], [27, 144 + dy(22)], [23.5, 134 + dy(22) + Math.sin(t * 17) * 2]], GOLD);
      const s = t - smack;
      burst(b, 80, 99, s, { n: 9, speed: 50, c: [GOLD, PAPER, '#ffd05c'], fall: 60 });
      if (s > 0.1 && s < 1.15) {
        const p = cave.hero(t);
        for (let i = 0; i < 4; i++) {
          const a = t * 7 + (i / 4) * TAU;
          b.rect(p.x + Math.cos(a) * 13 - 1, p.y - 43 + Math.sin(a) * 3.5, 3, 3, i % 2 ? GOLD : PAPER);
        }
      }
      if (t > nudge - 0.05 && t < nudge + 0.75) {
        const o = Math.round(2 * Math.sin(t * 16));
        for (const [c, e] of [[K, 1], [MINT, 0]]) {
          b.rect(88 - e + o, 110 - e, 22 + 2 * e, 5 + 2 * e, c);
          b.poly([[89 + o + e, 104 - e * 2], [89 + o + e, 121 + e * 2], [79 + o - e * 2, 112.5]], c);
        }
      }
      if (t > nudge && t < nudge + 1) ghosts(b, (q) => cave.hero(Math.max(nudge - 0.2, q)), t, 3, 0.06);
      puff(b, 94, 82, t - nudge - 0.86);
    },
    hero: (t) => {
      const base = { ...STAND, k: 2 };
      const up = smack - 0.35;
      if (t < up) return { ...base, x: 72, y: 156, ...run(t, 2.4), look: 1 };
      if (t < smack) return { ...base, ...LEAP, hop: 0, x: 72, y: 156 - 16 * ramp(t, up, smack + 0.1), a1: [0.6, 0.4], look: 1 };
      if (t < smack + 0.95) {
        const q = t - smack;
        return { ...base, x: 72 - 6 * ramp(q, 0, 0.3), y: Math.min(156, 142 + 160 * q * q), sq: q < 0.12 ? 0.82 : 1, tilt: 0.15 * Math.sin(t * 9), eye: q < 0.15 ? 'shut' : 'wide', look: Math.sin(t * 9), lean: -0.12, l1: [0.3, 0], l2: [-0.3, 0] };
      }
      // again: the head meets the corner, the game moves him a little to the left, and up he goes
      const a = smack + 0.95,
        u = clamp((t - a) / (nudge - a)),
        v = clamp((t - nudge - 0.05) / 0.32),
        w = clamp((t - nudge - 0.3) / 0.56);
      const x = mix(66, 72, u) - 13 * back(v) + 35 * ramp(w, 0.35, 1),
        y = w > 0 ? mix(142, 82, w) - 26 * 4 * w * (1 - w) : mix(156, 142, u);
      return { ...base, ...(w >= 1 ? CHEER : LEAP), a1: w > 0 ? [1.8, 0.3] : [0.6, 0.4], x, y, eye: w > 0 ? 'happy' : 'open', look: 1 };
    },
    over(b, t) {
      shout(b, 'BONK!', 60, 66, RED, t, smack, at(6, 'it') - 0.02, 3);
      shout(b, '4 pixels', 67, 34, MINT, t, nudge + 0.05, 30.8);
    },
  };

  // ---- J: hard, and a hand
  const fire = P.sky(['#170a22', '#2e0f30', '#57163c', '#96283f', '#d9483c', '#ff8a3c'], { foot: 215 });
  const hard = at(7, 'hard'),
    help = at(7, 'helping');
  const castle = {
    name: 'hard',
    from: at(7, 'but') - 0.08,
    dur: 0.5,
    bg(b, t) {
      b.put(fire);
      for (let i = 0; i < 4; i++) {
        const x = i * 44 - 12 - ((t * 6) % 44) + 22;
        b.rect(x, 40, 12, 180, '#2a0f2e');
        b.rect(x, 40, 2, 180, '#4a1a3e');
        b.rect(x - 3, 40, 18, 5, '#3a1436');
        b.fill(x + 14, 60, x + 42, 100, '#ff8a3c', (X, Y) => Math.hypot(X - x - 28, Math.min(0, Y - 78)) < 8 && Y < 98);
        b.fill(x + 14, 60, x + 42, 100, '#ffc067', (X, Y) => Math.hypot(X - x - 28, Math.min(0, Y - 80)) < 5 && Y < 98);
        b.rect(x + 28, 68, 1, 30, '#2a0f2e');
      }
      for (let i = 0; i < 20; i++) {
        const q = (t * 0.35 + chance(i)) % 1;
        b.px(chance(i * 7) * W + 5 * Math.sin(t * 2 + i), 210 - q * 170, i % 2 ? GOLD : '#ff8a3c');
      }
    },
    fg(b, t, dy) {
      P.lava(b, 214 + Math.max(0, dy(60)), t);
      ground(b, 'brick', -12, 36, 154, dy, { id: 30, deep: 6 });
      ground(b, 'brick', 100, 148, 154, dy, { id: 33, deep: 6 });
      P.spikes(b, -4, 12, 154, dy);
      P.spikes(b, 108, 140, 154, dy);
      const roof = (x) => -dy(x);
      ground(b, 'brick', -12, 148, -6, roof, { id: 36, deep: 1 });
      const s1 = 112 + 16 * Math.sin(t * 3.2);
      b.rect(26, 10, 1, s1 - 10, K);
      b.rect(108, 10, 1, 196 - s1 - 10, K);
      P.saw(b, 26 - 6, s1 - 14 - dy(20), 12, t);
      P.saw(b, 114, 208 - s1 - 14 - dy(114), 12, -t);
      P.saw(b, 67 + 26 * Math.sin(t * 2.1), 186 + dy(67), 14, t);
      for (const [i, x] of [50, 86].entries()) {
        const q = (t * 0.9 + i * 0.5) % 1,
          y = 214 - 84 * 4 * q * (1 - q);
        b.oval(x, y + dy(x), 5, 5, '#ff5a3c');
        b.oval(x, y + dy(x), 3, 3, GOLD);
      }
      // the hand comes up under him
      if (t > help - 0.4) {
        const p = castle.hero(t);
        palm(b, 62, Math.max(p.y + 3, 250 - 330 * ramp(t, help - 0.4, help + 0.25)), 1.05);
      }
    },
    hero: (t) => {
      const base = { ...STAND, k: 1.8, eye: 'wide', mouth: 1 };
      const u = clamp((t - 30.8) / (help - 0.05 - 30.8));
      if (t < help) return { ...base, ...DROP, x: 64 + 3 * Math.sin(t * 5), y: 128 + 22 * u + 7 * Math.sin(t * 6), a1: [2 + 0.4 * Math.sin(t * 24), 0.2], a2: [-2 - 0.4 * Math.cos(t * 24), -0.2], l1: [0.5 + 0.4 * Math.sin(t * 20), -0.7], l2: [-0.4 + 0.4 * Math.cos(t * 20), -0.6], look: Math.sin(t * 7) };
      const w = ramp(t, help, help + 0.75);
      return { ...base, x: 64, y: mix(150, 126, w), a1: [0.6, 0.3], a2: [-0.6, 0.3], l1: [0.2, 0], l2: [-0.2, 0], eye: w > 0.5 ? 'open' : 'wide', look: w > 0.5 ? 0 : 1, down: 0.8 * (1 - w), mouth: w < 0.4 ? 1 : 0 };
    },
    over(b, t) {
      if (t < 31.28 || t > help - 0.1) return;
      const n = Math.floor(37 * (t - 30.9) ** 2.6 * 6) + 12;
      big(b, 'DEATHS', 67, 33, PAPER, 2);
      big(b, String(Math.min(999, n)), 67 + (t > hard ? Math.round(Math.sin(t * 70)) : 0), 70, RED, 4);
    },
  };

  // ---- K: the top
  const dawn = P.sky(['#2b4fa0', '#5a74c8', '#a889d0', '#e59ac0', '#ffb59a', '#ffdc94', '#fff6d0'], { foot: 180, stars: 10 });
  const win = at(7, 'succeed');
  const top = {
    name: 'top',
    from: at(7, 'its') - 0.12,
    dur: 0.5,
    bg(b, t) {
      b.put(dawn);
      for (let i = 0; i < 12; i++) {
        // rays turning behind the sun
        const a = (i / 12) * TAU + t * 0.12;
        b.fill(0, 30, W, 170, '#fff0b0', (x, y) => {
          const d = Math.atan2(y - 128, x - 67) - a,
            r = Math.abs(((d % TAU) + TAU * 1.5) % TAU - Math.PI);
          return r < 0.1 && bayer(x, y) < 0.45;
        });
      }
      P.sun(b, 67, 128, 30, '#fffbe0', '#ffe08a');
      P.cloud(b, ((10 + t * 4) % 190) - 30, 150, '#fff6e0', '#ffc9b0', 1);
      P.cloud(b, ((110 + t * 3) % 190) - 30, 138, '#ffe4d0', '#f2a8b0', 1);
      P.ridge(b, 'peak', 214, 60, 44, 10 + t * 2, '#7f78c8', '#b8a8e8', 21, '#fff6e0');
    },
    fg(b, t, dy) {
      const o = dy(67);
      ground(b, 'snow', 19, 115, 172, dy, { id: 60 });
      ground(b, 'snow', 35, 99, 156, dy, { id: 63, deep: 1 });
      // flag goes up as she says it
      const x = 92,
        up = ramp(t, at(7, 'creator'), win);
      b.rect(x, 96 + o, 2, 60, K);
      b.oval(x + 1, 95 + o, 2, 2, GOLD);
      const fy = mix(142, 99, up) + o;
      for (let i = 0; i < 24; i++) b.rect(x + 2 + i, fy + Math.round(Math.sin(t * 7 - i / 4) * (i / 12)), 1, 15, Math.floor(i / 6) % 2 ? RED : '#ff7a90');
      P.heart(b, x + 9, fy + 5 + Math.round(Math.sin(t * 7 - 3)), PAPER);
      if (t > win) {
        for (let i = 0; i < 46; i++) {
          const q = t - win - chance(i) * 0.25;
          if (q < 0) continue;
          const s = i % 2 ? 1 : -1;
          b.rect(67 + s * (62 - (20 + 60 * chance(i * 3)) * Math.min(q, 1) * 0.9), 158 - (150 + 80 * chance(i * 5)) * q + 150 * q * q, 2, Math.sin(t * 14 + i) > 0 ? 2 : 1, [RED, GOLD, MINT, '#35e0c8', '#c7a7ff'][i % 5]);
        }
      }
    },
    hero: (t) => {
      const u = clamp((t - 34.0) / 0.75),
        c = ramp(t, win - 0.1, win + 0.1),
        hop = t > win ? 9 * Math.abs(Math.sin((t - win) * 7)) : 0;
      const climb = { ...STAND, k: 2.3, x: mix(46, 64, u), y: mix(180, 156, back(u)), ...(u < 1 ? LEAP : {}), look: 1, eye: 'open' };
      return blend(climb, { ...STAND, ...CHEER, k: 2.3, x: 64, y: 156 - hop }, c);
    },
    over(b, t) {
      if (t < at(7, 'says') - 0.1) return;
      const u = back((t - at(7, 'says') + 0.1) / 0.25);
      plate(b, ['"it wants you to', 'succeed"', 'Maddy Thorson, Celeste'], 67, mix(-50, 28, u));
    },
  };

  // ---- L: the jump you are proud of
  const imp = at(8, 'impossible'),
    proud = at(8, 'proud');
  const hall = P.sky(['#120b30', '#1d1248', '#2d1a66', '#43217c', '#6a2a8f'], { foot: 200 });
  const cup = (b, x, y, k = 1) => {
    for (const [c, e] of [[K, 1], ['#ffd05c', 0]]) {
      b.fill(x - 24 * k, y - 34 * k, x + 24 * k, y, c, (X, Y) => {
        const u = Math.abs(X - x) / k,
          v = (y - Y) / k,
          o = e / k;
        const bowl = v > 12 - o && v < 32 + o && u < 5 + Math.sqrt(Math.max(0, v - 11)) * 2 + o,
          stem = v >= 4 && v <= 13 && u < 2.2 + o,
          foot = v > -o && v < 5 + o && u < 8 + o,
          r = Math.hypot(u - 13, v - 24),
          ear = u > 12 && r < 7 + o && r > 4 - o;
        return bowl || stem || foot || ear;
      });
    }
    b.fill(x - 9 * k, y - 30 * k, x - 5 * k, y - 16 * k, '#fff6b8', () => true);
    b.rect(x - 8 * k, y - 2 * k, 16 * k, 2 * k, '#c97a2a');
    b.fill(x + 5 * k, y - 31 * k, x + 13 * k, y - 13 * k, '#e8a23a', (X, Y) => (X - x) / k < 5 + Math.sqrt(Math.max(0, (y - Y) / k - 11)) * 2 - 0.5);
  };
  const stage = {
    name: 'proud',
    from: at(8, 'so') - 0.12,
    dur: 0.5,
    bg(b, t) {
      b.put(hall);
      for (const [i, x] of [12, 67, 122].entries()) {
        const a = Math.sin(t * 1.3 + i * 2) * 0.3;
        b.fill(0, 0, W, 170, i === 1 ? '#c7a7ff' : '#ff9ad0', (X, Y) => Math.abs(X - x - Y * Math.tan(a)) < 4 + Y * 0.16 && bayer(X, Y) < 0.3 - Y / 900);
      }
      for (let i = 0; i < 14; i++) b.rect(i * 10 + 1, 4, 4, 3, Math.floor(t * 6 + i) % 3 ? '#ffc067' : PAPER);
    },
    fg(b, t, dy) {
      const o = dy(67);
      b.rect(33, 146 + o, 70, 100, K);
      b.rect(34, 147 + o, 68, 100, '#c94b97');
      b.rect(34, 147 + o, 68, 3, '#ff9ad0');
      big(b, '1', 68, 165 + o, GOLD, 2);
      // the crowd, arms up, with flashes
      for (let r = 0; r < 2; r++) for (let i = 0; i < 9; i++) {
        const x = i * 17 - 4 + r * 8,
          y = 204 + r * 14 - 3 * Math.abs(Math.sin(t * 7 + i * 1.7 + r)) + dy(x),
          c = r ? '#1a1233' : '#33205f';
        b.oval(x, y, 6, 6, c);
        b.rect(x - 7, y + 5, 14, 60, c);
        if ((i + r) % 2) b.limb(x + 6, y + 6, x + 8, y - 9, 1.6, 1.6, c);
      }
      for (let i = 0; i < 6; i++) {
        const n = Math.floor(t * 5 + i * 0.37),
          q = (t * 5 + i * 0.37) % 1;
        if (q < 0.25 && chance(n * 7 + i) > 0.4) {
          const x = chance(n + i * 11) * W,
            y = 196 + chance(n * 3 + i) * 22 + o;
          b.oval(x, y, 4, 4, PAPER);
          b.rect(x - 7, y, 14, 1, PAPER);
          b.rect(x, y - 7, 1, 14, PAPER);
        }
      }
      const c = back(clamp((t - imp + 0.15) / 0.3));
      const p = stage.hero(t);
      cup(b, p.x, mix(-10, p.y - 45, c) + o, 0.95);
      if (t > proud) for (let i = 0; i < 5; i++) {
        const s = Math.sin(t * 9 + i * 1.9);
        if (s > 0.2) {
          const x = 67 + [-25, 22, -14, 28, 2][i],
            y = 72 + [0, 8, 26, 26, -8][i];
          b.rect(x - 2, y, 5, 1, PAPER);
          b.rect(x, y - 2, 1, 5, PAPER);
        }
      }
    },
    hero: (t) => ({ ...STAND, ...CHEER, k: 2.1, x: 67, y: 147 - 3 * Math.abs(Math.sin(t * 6)), eye: 'happy', mouth: 1, reach: 1.75, a1: [2.5, 0.25], a2: [-2.5, -0.25] }),
  };

  // ---- M: the replay shows where his feet were, and the reel starts again
  const were = at(8, 'were'),
    still = at(8, 'still');
  const replay = {
    name: 'replay',
    from: were - 0.3,
    dur: 0.45,
    bg: (b, t) => sunset(b, t - D),
    fg(b, t, dy) {
      ledge(b, t - D, dy);
      if (t > still - 0.1 && t < 41.75) {
        const on = Math.sin(t * 16) > -0.3;
        const c = on ? RED : PAPER;
        b.rect(38, 158, 28, 2, c);
        b.rect(37, 152, 2, 14, c);
        b.rect(65, 154, 2, 10, c);
      }
    },
    hero(t) {
      const back2 = airy(-0.02 + Math.min(0, t - D));
      if (t > 41.6) return airy(t - D);
      const u = ramp(t, were, still); // the tape runs back from the landing to the moment of the press
      const frozen = airy(mix(2.7, jumpA + 0.02, u));
      return blend(frozen, back2, ramp(t, 41.2, 41.6));
    },
    over(b, t) {
      if (t > 41.75) return air.over(b, 0);
      if (t < still + 0.1) for (let i = 0; i < 3; i++) {
        const y = ((i * 83 + t * 210) % 260) - 10;
        for (let x = 0; x < W; x++) if (chance(x + Math.floor(t * 30) * 7 + i) > 0.35) b.rect(x, y + chance(x + i) * 4, 1, 2, chance(x) > 0.5 ? PAPER : '#c7a7ff');
      }
      const o = t > 41.55 ? -60 * (t - 41.55) * 5 : 0;
      if (Math.sin(t * 9) > -0.6) b.oval(18, 27 + o, 4, 4, RED);
      big(b, 'REPLAY', 70, 34 + o, PAPER, 2);
      if (t < still) for (const x of [96, 106]) b.poly([[x + 10, 44], [x + 10, 58], [x, 51]], PAPER);
      else if (t > at(8, 'ground') - 0.1) shout(b, 'nope', 67, 62 + o, RED, t, at(8, 'ground') + 0.1, 41.75, 2);
    },
  };

  const scenes = [air, lateScene, bug, desk, desert, howLate, blink, early, cave, castle, top, stage, replay];
  const list = P.phrases(words.slice(1)); // the title says the first line
  const A = new P.Buf(),
    B = new P.Buf(),
    flat = () => 0;
  function hud(b, t) {
    const lives = t > 30.9 && t < 34 ? 1 : 3;
    for (let i = 0; i < 3; i++) P.heart(b, 6 + i * 9, 6, i < lives ? RED : '#5a3a86');
  }
  function frame(b, t) {
    let i = scenes.length - 1;
    while (i && t < scenes[i].from) i--;
    const now = scenes[i],
      old = scenes[i - 1],
      u = (t - now.from) / now.dur;
    if (!old || u >= 1) {
      now.bg(b, t);
      now.fg(b, t, flat);
      hero(b, now.hero(t), t);
      now.over?.(b, t);
    } else {
      // the sky dissolves, the old blocks drop out column by column and the new ones come up from below
      old.bg(A.clear(), t);
      now.bg(B.clear(), t);
      for (let y = 0, k = 0; y < H; y++) for (let x = 0; x < W; x++, k++) b.d[k] = (u * 1.5 - (x / W) * 0.5 > bayer(x, y) ? B : A).d[k];
      old.fg(b, t, (x) => 210 * clamp(u * 1.7 - (x / W) * 0.45) ** 2);
      now.fg(b, t, (x) => 130 * (1 - back((u - 0.2 - (x / W) * 0.25) / 0.55)));
      const e = u * u * (3 - 2 * u),
        p = blend({ ...STAND, ...old.hero(t) }, { ...STAND, ...now.hero(t) }, e);
      p.y -= 12 * 4 * e * (1 - e);
      hero(b, p, t);
      (u < 0.35 ? old : now).over?.(b, t);
    }
    hud(b, t);
    P.caption(b, list, t);
  }
  return { frame, scenes: scenes.map((q) => ({ name: q.name, from: q.from, dur: q.dur })) };
}
