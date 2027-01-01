// "Can a balloon kill an iPhone?" Everything is sewn. One orange thread runs through the whole film.
import { clamp, mix, smooth, noise, TAU } from '/tools/styles/lib.js';
import { film, patch, round, oval, poly, ring, text, INK, BLUE, LIME, ORANGE, WHITE, GREY, PINK, DARK, ICE, SKIN, YELLOW, RED, PALE, BROWN } from '/tools/styles/thread/thread.js';
import { phone, mini, balloon, atom, chip, fork, person, cross, late } from '/tools/styles/thread/cast.js';

const UP = Math.PI / 2;
export function build(W, H, words, D) {
  const at = (line, word, nth = 0) => {
    const hit = words[line - 1].filter((w) => w.w.toLowerCase().replace(/[^\w']/g, '') === word)[nth];
    if (!hit) throw new Error(`"${word}" is not in line ${line}`);
    return hit.s;
  };
  /** A scene is whole 0.08 s after its word starts. */
  const land = (s, dur = 0.62) => ({ from: s + 0.08 - dur, dur });
  const sway = (t, n = 0, a = 9) => a * Math.sin(t * 2.3 + n);
  const hum = (t) => Math.sin(Math.floor(t * 30 + 1e-6) * 2.1);      // the fork's two extreme positions, frame after frame

  // ---- the hook, also the last picture: a balloon that holds a phone by a string
  const down = at(1, 'shut') - 0.05;
  const up = (u) => [770 + 12 * Math.sin(u * 1.5), 640 + 12 * Math.sin(u * 2.1)], hang = (u) => [375 + 10 * Math.sin(u * 1.5 - 0.7), 985 + 12 * Math.sin(u * 2.1 - 0.7), -0.13 + 0.04 * Math.sin(u * 1.5 - 1)];
  const hook = (u) => (p) => {
    const off = smooth(down, down + 0.35, u), jolt = 24 * Math.exp(-(u - down) * 5) * Math.sin((u - down) * 30) * (u > down);
    p.put(text('CAN A BALLOON', 116, INK), 540, 190);
    p.put(text('KILL AN iPHONE?', 116, BLUE), 540, 318);
    const [x, y, r] = hang(u);
    p.at(x + jolt, y + 26 * off, r, 1, () => phone(p, { off, t: u, mood: { look: [0.9, -0.9], smile: 0.9, dead: off, n: 1 } }));
    const [X, Y] = up(u);
    p.at(X, Y, 0.06 * Math.sin(u * 1.7), 0.98, () => balloon(p, { t: u, look: [-0.9 + 1.5 * smooth(down + 0.3, down + 0.5, u), 0.7 - smooth(down + 0.3, down + 0.5, u)] }));
  };
  const string = (u) => {
    const [X, Y] = up(u), [x, y] = hang(u), d = 26 * smooth(down, down + 0.35, u);
    return [[X, Y + 246], [X - 20, Y + 330], [x + 190, y + 60 + d], [x, y + 128 + d], [x - 186, y + 120 + d], [x - 210, y + 250], [x - 60, 1400], [500, 1590], [800, 1640], [965, 1480], [960 + sway(u), 1220]];
  };

  // ---- line 1: the hospital
  const hard = at(1, 'found');
  const hospital = (p, t) => {
    p.put(text('MORRIS HOSPITAL', 84, INK), 540, 178); p.put(text('near Chicago', 58, BLUE), 540, 262);
    p.put(patch('wing', round(880, 420, 16), '#cfd6e4', { angle: 0, gap: 7 }), 540, 1100);
    p.put(patch('block', round(560, 740, 18), WHITE, { angle: UP, gap: 7, long: 110 }), 540, 940);
    p.put(patch('roof', round(620, 40, 10), INK, { angle: UP, gap: 6 }), 540, 566);
    p.put(patch('sign', oval(92), WHITE, { gap: 6 }), 540, 480);
    p.put(patch('plus', (g) => { round(118, 42, 6)(g); round(42, 118, 6)(g); }, RED, { angle: 0.5, gap: 6, soft: false }), 540, 480, { s: 1 + 0.05 * Math.sin(t * 6) });
    const spots = [];
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) spots.push([360 + 120 * i, 660 + 118 * j]);
    for (const x of [172, 908]) for (let j = 0; j < 3; j++) spots.push([x, 970 + 112 * j]);
    spots.forEach(([x, y], i) => {
      const o = smooth(0, 0.16, t - hard - ((i * 7) % spots.length) * 0.055);
      if (i === 13 || i === 14) return;
      if (o < 1) p.put(patch('pane', round(74, 76, 8), YELLOW, { angle: UP, gap: 6 }), x, y);
      p.put(patch('pane', round(74, 76, 8), DARK, { angle: UP, gap: 6, soft: false }), x, y, { sew: o });
      if (o > 0.9) cross(p, x, y, 14, 8, WHITE);
    });
    p.put(patch('door', round(170, 190, 12), BLUE, { angle: UP, gap: 6 }), 540, 1216);
    p.put(patch('doorline', round(10, 180, 3), WHITE, { gap: 5, soft: false }), 540, 1220);
    const van = 1250 - 430 * smooth(at(1, 'one') - 0.1, hard + 0.3, t);
    p.at(van, 1236 + 3 * Math.sin(t * 30), 0, 1, () => {
      p.put(patch('van', poly([[-170, 70], [-170, -60], [-150, -84], [150, -84], [170, -60], [170, 70]]), WHITE, { angle: UP, gap: 6 }));
      p.put(patch('stripe', round(340, 28, 4), RED, { angle: UP, gap: 5, soft: false }), 0, 22);
      p.put(patch('glass', round(84, 62, 10), ICE, { gap: 5, soft: false }), -112, -36);
      p.put(patch('siren', round(54, 26, 10), Math.sin(t * 16) > 0 ? RED : BLUE, { gap: 5 }), -40, -98);
      for (const x of [-96, 96]) p.put(patch('wheel', (g) => { oval(36)(g); }, INK, { angle: 0.8, gap: 5 }), x, 72, { r: -t * 6 });
    });
  };
  // ---- line 2: 2018, forty of them, an apple
  const year = (p, t) => {
    p.put(patch('pad', round(820, 690, 30), WHITE, { gap: 7.5, long: 120 }), 540, 900);
    p.put(patch('padtop', round(820, 170, 30), RED, { angle: UP, gap: 7 }), 540, 620);
    for (const x of [300, 540, 780]) p.rope([[x, 590], [x - 14, 530], [x + 6, 480], [x + 24, 530], [x + 10, 600]], 20, INK);
    p.put(text('OCTOBER', 110, WHITE), 540, 634);
    p.put(text('2018', 330, INK), 540, 960, { s: 1 + 0.02 * Math.sin(t * 5) });
  };
  const died = at(2, 'died'), forty = at(2, 'forty');
  const many = (p, t) => {
    p.put(text('ABOUT 40 DEVICES', 100, INK), 540, 212);
    p.put(text('ALL OF THEM APPLE', 92, RED), 540, 330, { sew: smooth(at(2, 'every'), at(2, 'single') + 0.25, t) });
    for (let i = 0; i < 40; i++) {
      const c = i % 8, r = Math.floor(i / 8), a = died - 0.15 + 0.09 * (c * 0.7 + r) + 0.05 * ((i * 5) % 4);
      const off = smooth(a, a + 0.2, t), fall = Math.exp(-(t - a) * 6) * Math.sin((t - a) * 26) * (t > a);
      p.at(113 + 122 * c, 500 + 192 * r + 5 * Math.sin(t * 3 + i * 1.7), 0.04 * Math.sin(t * 2 + i) + 0.2 * fall + off * 0.1 * Math.sin(i * 7), 1.06, () => mini(p, { off, watch: (i * 7 + 2) % 10 < 3 }));
    }
  };
  const apple = (p, t) => {
    p.at(540, 900, 0.05 * Math.sin(t * 4), 1, () => {
      p.satin([[0, -270], [14, -330], [56, -390]], 34, BROWN, 6);
      p.put(patch('leaf', poly([[40, -330], [110, -420], [240, -430], [190, -330], [110, -296]], true), LIME, { angle: -0.6, gap: 6 }), 0, 0, { r: 0.04 * Math.sin(t * 5) });
      p.put(patch('apple', poly([[0, -262], [-130, -310], [-290, -220], [-330, -20], [-250, 220], [-110, 340], [0, 312], [110, 340], [250, 220], [330, -20], [290, -220], [130, -310]], true), RED, { angle: 0.5, gap: 7.5, long: 90 }));
      p.put(patch('appleshine', poly([[-236, -40], [-222, -140], [-160, -206], [-140, -186], [-184, -120], [-200, -36]], true), WHITE, { angle: 0.9, gap: 6, soft: false }));
      const e = [-0.9 + 1.8 * (Math.sin(t * 3) > 0), 0];
      p.at(0, 30, 0, 1.7, () => { for (const s of [-1, 1]) { p.put(patch('white', oval(34, 40), WHITE, { gap: 6, soft: false }), s * 56, -20); p.put(patch('eye', oval(22, 30), INK, { gap: 5, soft: false }), s * 56 + e[0] * 10, -16, { s: 0.75 }); } p.satin([[-36, 62], [0, 48], [36, 62]], 13, INK, 5); });
    });
  };
  // ---- line 3: the two phones, the machine, the leak
  const two = (p, t) => {
    const k = at(3, 'android');
    p.put(text('iPHONE', 92, INK), 290, 470); p.put(text('ANDROID', 92, '#4f8f0e'), 790, 470, { sew: late(t, k - 0.4, 0.35) });
    p.at(290, 900 + 18, -0.16, 1.05, () => phone(p, { off: 1, t, mood: { dead: 1 } }));
    const hop = t > k - 0.1 ? 46 * Math.abs(Math.sin((t - k) * 7)) * Math.exp(-(t - k) * 0.8) : 0;
    p.at(790, 900 - hop, 0.05 * Math.sin(t * 5), 1.05, () => phone(p, { android: true, t, mood: { look: [-1, 0.3], smile: 1, n: 3 } }));
  };
  const cool = at(3, 'cooled') - 0.1, liquid = at(3, 'liquid');
  const mri = (p, t) => {
    p.put(text('MRI', 190, INK), 540, 260);
    p.put(patch('base', poly([[-330, 0], [330, 0], [380, 150], [-380, 150]]), GREY, { angle: UP, gap: 7 }), 540, 1180);
    p.put(patch('shell', (g) => { oval(400)(g); g.globalCompositeOperation = 'destination-out'; oval(196)(g); }, WHITE, { angle: 0.35, gap: 7.5, long: 110 }), 540, 860);
    p.put(patch('bore', oval(204), INK, { gap: 7, soft: false }), 540, 860);
    p.put(patch('tank', ring(300, 120), BLUE, { angle: 0, gap: 7, long: 70, soft: false }), 540, 860, { sew: late(t, cool, 0.6), back: true });
    p.put(patch('glow', ring(214, 20), LIME, { angle: 1, gap: 6, soft: false }), 540, 860, { r: t * 1.5 });
    const out = smooth(at(3, 'new'), cool + 0.2, t);
    p.at(540, 900 + 30 * (1 - out), 0, 0.8 + 0.2 * out, () => {
      for (const s of [-1, 1]) { p.put(patch('sock', poly([[-38, 60], [-46, -30], [-30, -84], [14, -92], [44, -50], [38, 60]], true), PINK, { gap: 6 }), s * 62, 30, { r: s * 0.16 + 0.08 * Math.sin(t * 7 + s) }); }
      p.put(patch('bed', round(330, 76, 24), PALE, { angle: UP, gap: 7 }), 0, 122); p.put(patch('bedfoot', round(150, 250, 16), GREY, { gap: 7 }), 0, 286);
    });
    if (t > liquid - 0.15) for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU + t * 0.9, s = late(t, liquid - 0.15 + 0.04 * i, 0.2); if (s > 0) atom(p, 540 + 300 * Math.cos(a), 860 + 300 * Math.sin(a), s, 0.2 * Math.sin(t * 4 + i)); }
  };
  const leaked = at(3, 'leaked');
  const house = (p, t) => {
    p.put(text('THE HELIUM GOT OUT', 88, INK), 540, 240);
    p.put(patch('walls', round(960, 930, 20), INK, { angle: UP, gap: 7.5, long: 100 }), 540, 860);
    const tint = ['#ffd9c2', '#d4e8ff', '#e6f6c8', '#ffe9a8', '#e9ddff', '#ffd3e2'];
    for (let i = 0; i < 6; i++) { const x = 308 + 464 * (i % 2), y = 560 + 300 * Math.floor(i / 2); p.put(patch('room', round(438, 274, 10), tint[i], { angle: 0, gap: 7.5, long: 120, soft: false }), x, y); }
    for (const [x, y] of [[540, 590], [540, 890], [540, 1190], [300, 710], [780, 1010], [780, 710]]) p.put(patch(x === 540 ? 'gapv' : 'gaph', x === 540 ? round(34, 120, 4) : round(120, 34, 4), '#ffe9a8', { gap: 6, soft: false }), x, y);
    // the machine in the cellar
    p.at(190, 1160, 0, 0.3, () => { p.put(patch('shell', (g) => { oval(400)(g); g.globalCompositeOperation = 'destination-out'; oval(196)(g); }, WHITE, { angle: 0.35, gap: 7.5, long: 110 })); p.put(patch('tank', ring(300, 120), BLUE, { angle: 0, gap: 7, long: 70, soft: false })); p.put(patch('bore', oval(204), INK, { gap: 7, soft: false })); });
    const homes = [[420, 1180, 3.2], [880, 1180, 3.5], [660, 880, 3.9], [180, 880, 4.2], [420, 570, 4.6], [890, 570, 4.9]];
    homes.forEach(([x, y, d], i) => { const off = smooth(0, 0.2, t - leaked - 0.35 * (d - 2.8)); p.at(x, y + 30, 0.05 * Math.sin(t * 3 + i), 1, () => mini(p, { off, watch: i === 3 })); });
    const way = [[190, 1160], [420, 1100], [540, 1190], [700, 1140], [790, 1010], [860, 860], [680, 820], [540, 890], [360, 850], [300, 710], [260, 560], [420, 500], [540, 590], [700, 520], [880, 500]];
    for (let i = 0; i < 16; i++) {
      const g = clamp((t - leaked + 0.45) * 7.2 - i * 0.62, 0, 13.99), k = Math.floor(g), u = g - k; if (g <= 0) continue;
      const [a, b] = [way[k], way[k + 1]], stop = 13.9 - i * 0.85, hold = g > stop && stop > 0;
      const q = hold ? stop : g, K = Math.floor(q), U = q - K, [A, B] = [way[K], way[K + 1]];
      atom(p, mix(A[0], B[0], U) + 26 * noise(i * 3, t * 1.3), mix(A[1], B[1], U) + 26 * noise(i * 5, t * 1.3 + 7), 0.72, 0.3 * Math.sin(t * 3 + i));
    }
  };
  // ---- line 4: why a phone cares
  const why = (p, t) => {
    p.at(540, 860, 0.06 * Math.sin(t * 2.4), 1.28, () => phone(p, { t, mood: { look: [Math.sin(t * 2.6), -0.5], smile: -0.35, brow: 0.9 } }));
    for (let i = 0; i < 7; i++) { const q = (t * 0.22 + i / 7) % 1; atom(p, mix(-60, 1140, q), 520 + ((i * 227) % 760) + 40 * Math.sin(t * 2 + i), i % 2 ? 1 : 0.8, 0.3 * Math.sin(t * 2 + i)); }
  };
  const tiny = at(4, 'tiny');
  const finger = (p, t) => {
    const y = 6 * Math.sin(t * 3);
    p.satin([[-60, 1640], [120, 1420], [330, 1160], [480, 930 + y]], (u) => 250 - 70 * u * u, SKIN, 8);
    p.put(patch('tip', oval(92, 88), SKIN, { angle: 2.25, gap: 8, soft: false }), 486, 918 + y);
    p.put(patch('nail', poly([[-50, 64], [-66, -10], [-34, -70], [34, -70], [66, -10], [50, 64]], true), '#ffd9c4', { angle: UP, gap: 6, soft: false }), 418, 1012 + y, { r: 0.68 });
    p.at(566, 798 + y, 0.1 * Math.sin(t * 2), 0.5, () => chip(p));
    const g = late(t, tiny + 0.1, 0.35);
    if (g > 0.05) { const r = 150; p.dash(Array.from({ length: 25 }, (_, i) => [566 + r * g * Math.cos(i / 24 * TAU), 798 + y + r * g * Math.sin(i / 24 * TAU)]), 11, PINK, { on: 30, off: 20, shift: t * 60 }); }
    p.put(text('SILICON', 130, BLUE), 540, 300, { sew: late(t, at(4, 'piece'), 0.4) });
  };
  const waves = (p, t, x, y, a = 1) => { for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const q = (t * 2.4 + i / 3) % 1, r = 170 + 170 * q, n = 9; if (q < 0.9) p.satin(Array.from({ length: n }, (_, k) => { const b = (k / (n - 1) - 0.5) * 1.1; return [x + s * r * Math.cos(b), y + r * Math.sin(b)]; }), 15 * Math.sin(Math.PI * q) * a + 3, ORANGE, 6); } };
  const shaking = (p, t) => {
    p.put(text('THOUSANDS', 132, INK), 540, 196); p.put(text('OF TIMES A SECOND', 88, BLUE), 540, 310, { sew: late(t, at(4, 'times') - 0.1, 0.4) });
    waves(p, t, 540, 660);
    p.at(540 + 4 * hum(t + 0.3), 900, 0, 1.12, () => fork(p, 20 * hum(t)));
  };
  const clockFace = (p, r, t, speed = 1) => {
    p.put(patch(`clock ${r}`, oval(r), WHITE, { angle: 0.4, gap: 7 })); p.put(patch(`rim ${r}`, ring(r, 26), INK, { angle: 0.4, gap: 6, soft: false }));
    for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; p.satin([[0.74 * r * Math.cos(a), 0.74 * r * Math.sin(a)], [0.86 * r * Math.cos(a), 0.86 * r * Math.sin(a)]], i % 3 ? 9 : 16, INK, 5); }
    const a = t * 5 * speed, b = t * 0.9 * speed;
    p.satin([[0, 0], [0.46 * r * Math.sin(b), -0.46 * r * Math.cos(b)]], 20, INK, 5); p.satin([[0, 0], [0.68 * r * Math.sin(a), -0.68 * r * Math.cos(a)]], 13, RED, 5);
    p.put(patch('pin', oval(17), RED, { gap: 5, soft: false }));
  };
  const runs = (p, t) => {
    const beat = 1 + 0.035 * Math.max(0, Math.sin(t * 11));
    p.at(540, 860, 0, 1.3, () => {
      phone(p, { t, still: true });
      const bits = [[-90, -185, 'cam'], [82, -185, 'cell'], [-88, 216, 'note'], [86, 216, 'wifi']];
      bits.forEach(([x, y], i) => { p.rope([[0, 15], [x * 0.55, y * 0.45 + 15 * Math.sin(t * 3 + i)], [x, y]], 13, i % 2 ? PINK : BLUE); });
      bits.forEach(([x, y], i) => p.at(x, y, 0, 0.9 + 0.1 * Math.max(0, Math.sin(t * 11 - 1)), () => {
        p.put(patch('tile', round(94, 94, 24), [BLUE, LIME, PINK, YELLOW][i], { angle: 0.5 * i, gap: 6 }));
        if (i === 0) { p.put(patch('lens', oval(28), WHITE, { gap: 5, soft: false })); p.put(patch('lensin', oval(14), INK, { gap: 5, soft: false })); }
        if (i === 1) p.put(patch('bolt', poly([[8, -34], [-22, 6], [-2, 6], [-8, 34], [22, -6], [2, -6]]), WHITE, { angle: 0.3, gap: 5, soft: false }));
        if (i === 2) { p.satin([[-12, 20], [-12, -26], [20, -30], [20, 12]], 8, WHITE, 4); for (const x of [-20, 12]) p.put(patch('notehead', oval(13, 10), WHITE, { gap: 4, soft: false }), x, x > 0 ? 16 : 24); }
        if (i === 3) for (const k of [-1, 0, 1]) p.satin([[k * 24, 26], [k * 24, 14 - 18 * (k + 1)]], 15, INK, 5);
      }));
      p.at(0, 15, 0, beat, () => clockFace(p, 112, t));
    });
  };
  // ---- line 5: the sealed box
  const seal = at(5, 'sealed'), he = at(5, "helium's"), stop = at(5, 'stops') - 0.05;
  const box = (p, t) => {
    p.put(text('VACUUM', 120, BLUE), 540, 250, { sew: late(t, at(5, 'vacuum') - 0.15, 0.35) });
    p.at(540 * 0.16, 860 * 0.16, 0, 0.84, () => {
      p.put(patch('hull', round(780, 860, 46), GREY, { angle: 0.6, gap: 7.5, long: 60 }), 540, 860);
      p.put(patch('hollow', round(640, 720, 20), INK, { angle: 0, gap: 7.5, long: 120, soft: false }), 540, 860);
      const live = 1 - smooth(he + 0.9, stop, t), froze = smooth(stop - 0.1, stop + 0.15, t);
      p.at(540, 880, 0.07 * froze, 0.92, () => fork(p, (20 * live + 26 * (1 - live) * (1 - froze) * Math.sin(t * 9)) * hum(t) - 26 * froze));
      // ordinary air cannot get in
      for (let i = 0; i < 6; i++) {
        const s = i % 2 ? 1 : -1, y = 520 + ((i * 263) % 680), q = Math.abs(((t * 0.9 + i * 0.31) % 1) * 2 - 1), x = 540 + s * (448 + 190 * q);
        p.at(x, y, t * 2 + i, 0.9, () => { p.put(patch('air', (g) => { oval(36, 36, -26)(g); oval(36, 36, 26)(g); }, PINK, { gap: 6 })); });
      }
      // helium can
      for (let i = 0; i < 12; i++) {
        const a = he - 0.2 + i * 0.1, q = clamp((t - a) / 0.9); if (q <= 0) continue;
        const s = i % 2 ? 1 : -1, y = 560 + ((i * 197) % 600), X = 540 + s * (140 + ((i * 61) % 130)), e = 1 - (1 - q) ** 2;
        atom(p, mix(540 + s * 680, X, e) + 22 * noise(i * 4, t * 1.6) * q, y + 22 * noise(i * 9, t * 1.6) * q, 0.9, 0.4 * Math.sin(t * 2.4 + i));
      }
      if (froze > 0) cross(p, 540, 830, 190, 60, RED, froze);
    });
  };
  // ---- line 6: the test
  const guy = (p, t) => {
    const lift = smooth(at(6, 'guy') - 0.1, at(6, 'tried') + 0.1, t);
    p.at(430, 660, 0, 1.18, () => {
      person(p, { t, look: [0.9, 0.9 - 0.6 * lift], smile: 0.9, brow: 0.5, hands: [[-196, 480], [300, 318 - 120 * lift]] });
      p.at(300, 530 - 120 * lift, 0.07 * Math.sin(t * 3), 0.66, () => bag(p, t, 0));
      p.put(patch('hand', oval(44, 40), SKIN, { gap: 6 }), 300, 318 - 120 * lift);
    });
  };
  const froze = at(6, 'froze'), eight = at(6, 'eight');
  const dial = ['0:00', '0:50', '1:40', '2:30', '3:20', '4:10', '5:00', '5:50', '6:40', '7:30', '8:20'];
  function bag(p, t, big) {
    p.put(patch('bag', poly([[-250, -330], [250, -330], [272, 0], [262, 372], [0, 396], [-262, 372], [-272, 0]]), '#dbe7f6', { angle: 0.25, gap: 7.5, long: 120 }));
    p.put(patch('bagshine', poly([[-232, -270], [-206, -270], [-226, 60], [-246, 60]]), WHITE, { angle: 0.2, gap: 6, soft: false }));
    const run = clamp((t - at(6, 'bag') + 0.1) / (froze + 0.1 - at(6, 'bag') + 0.1)), k = big ? Math.floor(run * 10) : 0, dead = big ? late(t, froze, 0.25) : 0;
    p.at(0, 40, 0.03 * Math.sin(t * 20) * big * (1 - dead) * run, 0.86, () => phone(p, { t, mood: { dead, smile: big ? 0.5 - run : 0.5, look: [0, big ? -0.8 : 0], brow: big ? run : 0 }, over: () => p.put(text(dial[k], 110, dead > 0.5 ? RED : INK), 0, 168) }));
    for (let i = 0; i < 9; i++) { const s = i % 2 ? 1 : -1; atom(p, s * (200 + 18 * Math.sin(t * 2 + i)), -240 + 68 * i + 16 * Math.cos(t * 2.6 + i * 2), 0.74, 0.4 * Math.sin(t * 2 + i)); }
    p.put(patch('zip', round(540, 50, 12), BLUE, { angle: UP, gap: 6 }), 0, -330);
    p.put(patch('zipline', round(500, 10, 4), WHITE, { angle: UP, gap: 5, soft: false }), 0, -330);
  }
  const test = (p, t) => {
    p.put(text('8 MINUTES', 140, RED), 540, 260, { sew: late(t, eight - 0.2, 0.35) });
    const k = t > froze ? 16 * Math.exp(-(t - froze) * 7) * Math.sin((t - froze) * 40) : 0;
    p.at(540 + k, 900, 0, 1.14, () => bag(p, t, 1));
  };
  // ---- line 7: the other phones
  const fine = (p, t) => {
    p.at(540, 860, 0.05 * Math.sin(t * 5), 1.28, () => phone(p, { android: true, t, mood: { smile: 1, look: [Math.sin(t * 3), -0.2], n: 4 } }));
    for (let i = 0; i < 8; i++) { const a = i * 0.785 + 0.3, q = Math.abs(Math.sin(t * 2.6 + i * 1.3)), rx = 330 + 150 * q, ry = 520 + 90 * q; atom(p, 540 + rx * Math.cos(a), 860 + ry * Math.sin(a) * 0.86, 0.95, 0.5 * Math.sin(t * 4 + i)); }
  };
  const quartz = (p, t) => {
    p.put(text('QUARTZ', 150, PINK), 540, 250);
    p.at(540, 860, 0.04 * Math.sin(t * 2), 1, () => {
      const part = (n, pts, ink, a) => p.put(patch(n, poly(pts), ink, { angle: a, gap: 7, long: 90 }));
      part('smallL', [[-300, 420], [-330, 60], [-260, -60], [-180, 40], [-130, 420]], '#c77bd8', 1.3); part('smallR', [[130, 420], [190, 120], [270, 20], [330, 140], [290, 420]], '#ff9fc4', 1.8);
      part('leftf', [[-170, 420], [-180, -210], [-20, -420], [-60, -180], [-60, 420]], PINK, 1.5); part('midf', [[-60, 420], [-60, -180], [-20, -420], [90, -180], [90, 420]], '#ffd3e2', UP); part('rightf', [[90, 420], [90, -180], [-20, -420], [180, -230], [170, 420]], '#c42763', 1.7);
      p.put(patch('rock', poly([[-380, 440], [-300, 360], [-120, 390], [40, 350], [240, 384], [380, 440], [300, 480], [-300, 480]], true), GREY, { angle: 0.1, gap: 7 }));
      for (let i = 0; i < 4; i++) { const g = Math.max(0, Math.sin(t * 5 + i * 1.7)), x = [-230, 130, 20, 280][i], y = [-170, -330, 60, -60][i]; if (g > 0.1) { p.satin([[x - 46 * g, y], [x, y], [x + 46 * g, y]], (u) => 3 + 16 * Math.sin(Math.PI * u), WHITE, 5); p.satin([[x, y - 60 * g], [x, y], [x, y + 60 * g]], (u) => 3 + 16 * Math.sin(Math.PI * u), WHITE, 5); } }
    });
    for (let i = 0; i < 4; i++) { const q = Math.abs(((t * 0.8 + i * 0.27) % 1) * 2 - 1), s = i % 2 ? 1 : -1; atom(p, 540 + s * (300 + 170 * q), 560 + 150 * i, 0.9, 0.5 * Math.sin(t * 4 + i)); }
  };
  // ---- line 8: dead for good?
  const grave = (p, t) => {
    p.put(patch('hill', poly([[-620, 690], [-620, 40], [-300, -30], [0, -50], [300, -30], [620, 40], [620, 690]], false), '#5da012', { angle: 1.35, gap: 7.5, long: 44 }), 540, 1290);
    p.put(patch('stone', (g) => { g.beginPath(); g.roundRect(-290, -400, 580, 820, [290, 290, 10, 10]); g.fill(); }, GREY, { angle: 0.15, gap: 7.5, long: 100 }), 540, 860);
    p.put(text('R.I.P.', 150, INK), 540, 640);
    p.at(540, 940, 0.03 * Math.sin(t * 3), 0.66, () => phone(p, { off: 1, mood: { dead: 1 } }));
    for (const [x, c, n] of [[190, PINK, 0], [900, YELLOW, 2]]) { const b = 12 * Math.sin(t * 3 + n); p.satin([[x, 1330], [x + 6, 1240], [x + b, 1150]], 15, '#3f7808', 5); for (let i = 0; i < 6; i++) { const a = i * 1.047 + t * 0.3; p.put(patch('petal', oval(26, 18), c, { angle: 1, gap: 5 }), x + b + 34 * Math.cos(a), 1150 + 34 * Math.sin(a), { r: a }); } p.put(patch('pin', oval(17), RED, { gap: 5, soft: false }), x + b, 1150); }
  };
  const pull = at(8, 'unplugged');
  const plugAt = (t) => [620 + 190 * smooth(pull - 0.02, pull + 0.3, t), 800 + 30 * Math.sin(t * 4) * late(t, pull, 0.3)];
  const plug = (p, t) => {
    p.at(300, 800, 0, 1, () => {
      p.put(patch('plate', round(390, 520, 44), WHITE, { angle: 0, gap: 7.5, long: 110 }));
      p.put(patch('well', oval(148), PALE, { angle: 0.8, gap: 7 }));
      for (const s of [-1, 1]) p.put(patch('slot', round(24, 74, 10), INK, { gap: 5, soft: false }), s * 48, 0);
    });
    const [x, y] = plugAt(t);
    p.at(x, y, 0.1 * late(t, pull, 0.3), 1.1, () => {
      for (const s of [-1, 1]) p.put(patch('prong', round(130, 26, 8), '#c5cad6', { angle: UP, gap: 5 }), -150, s * 42);
      p.put(patch('plug', poly([[-90, -100], [30, -100], [110, -46], [110, 46], [30, 100], [-90, 100]]), ORANGE, { angle: UP, gap: 7 }));
    });
    const g = late(t, pull, 0.2);
    if (g > 0 && t < pull + 1) for (let i = 0; i < 6; i++) { const a = -0.9 + i * 0.36, r = 70 + 60 * g; p.satin([[520 + r * Math.cos(a), 800 + r * Math.sin(a) * 1.5], [520 + (r + 46) * Math.cos(a), 800 + (r + 46) * Math.sin(a) * 1.5]], 14, YELLOW, 5); }
  };
  const week = at(8, 'week'), leaks = at(8, 'leaks');
  const days = (p, t) => {
    p.put(text('ABOUT A WEEK', 122, INK), 540, 260);
    [...'MTWTFSS'].forEach((s, i) => {
      const x = i < 4 ? 180 + 240 * i : 300 + 240 * (i - 4), y = i < 4 ? 720 : 1040;
      p.at(x, y + 6 * Math.sin(t * 3 + i), 0.03 * Math.sin(t * 2 + i), 1, () => {
        p.put(patch('day', round(214, 270, 24), WHITE, { angle: UP, gap: 7 })); p.put(patch('dayhead', round(214, 64, 20), i > 4 ? RED : BLUE, { angle: UP, gap: 6, soft: false }), 0, -103);
        p.put(text(s, 130, INK), 0, 34);
        cross(p, 0, 34, 76, 20, ORANGE, late(t, week - 0.1 + 0.075 * i, 0.16));
      });
    });
  };
  const wake = at(8, 'back');
  const awake = (p, t) => {
    const off = 1 - smooth(wake, wake + 0.3, t), jump = t > wake ? 50 * Math.abs(Math.sin((t - wake) * 8)) * Math.exp(-(t - wake) * 2) : 0;
    p.at(540, 880 - jump, 0.04 * Math.sin(t * 3), 1.22, () => phone(p, { off, t, mood: { dead: off > 0.5 ? 1 : 0, smile: 1, look: [0, -0.8] } }));
    for (let i = 0; i < 12; i++) { const q = clamp((t - leaks + 0.35 - i * 0.05) / 1.5), a = i * 2.4; if (q <= 0) continue; atom(p, 540 + (60 + 620 * q) * Math.cos(a), 860 + (60 + 760 * q) * Math.sin(a) - 120 * q, 0.5 + 0.6 * Math.min(1, q * 3), 0.4 * Math.sin(t * 4 + i)); }
  };
  // ---- line 9: the party
  const party = (p, t) => {
    for (const [x, y, c, n, k] of [[190, 560, PINK, 0, 0.62], [890, 520, BLUE, 2, 0.66], [360, 420, YELLOW, 4, 0.5]]) { const X = x + 12 * Math.sin(t * 1.8 + n), Y = y + 12 * Math.sin(t * 2.3 + n); p.rope([[X, Y + 240 * k], [X + 16 * Math.sin(t * 2 + n), Y + 420 * k + 60], [540, 1110]], 9, WHITE); p.at(X, Y, 0.06 * Math.sin(t * 2 + n), k, () => balloon(p, { ink: c, t })); }
    p.at(600, 740, 0.12 * Math.sin(t * 2.2), 0.72, () => {
      phone(p, { off: 1, mood: { dead: 1 } });
      p.put(patch('hat', poly([[-120, 0], [0, -230], [120, 0]]), ORANGE, { angle: 0.5, gap: 6 }), 0, -306); p.put(patch('pom', oval(34), WHITE, { gap: 6 }), 0, -536);
      for (const [x, y] of [[-40, -350], [30, -390], [-4, -450], [60, -336]]) p.put(patch('spot', oval(13), YELLOW, { gap: 5, soft: false }), x, y);
    });
    p.put(patch('plateau', round(860, 50, 24), ICE, { angle: UP, gap: 7 }), 540, 1322);
    p.put(patch('cake', round(700, 250, 26), '#ffb7cf', { angle: UP, gap: 7.5, long: 90 }), 540, 1190);
    p.put(patch('icing', (g) => { round(720, 70, 30, 0, -20)(g); for (let i = 0; i < 7; i++) oval(50, 46 + 26 * (i % 2), -306 + 102 * i, 14)(g); }, WHITE, { angle: UP, gap: 7, soft: false }), 540, 1090);
    for (let i = 0; i < 5; i++) { const x = 270 + 135 * i; p.satin([[x, 1066], [x, 970]], 24, [BLUE, LIME, PINK, BLUE, LIME][i], 6); p.put(patch('flame', poly([[0, -46], [-20, 4], [0, 24], [20, 4]], true), YELLOW, { gap: 5 }), x, 940, { s: 1 + 0.16 * Math.sin(t * 19 + i * 2), r: 0.14 * Math.sin(t * 13 + i) }); }
  };

  const tail = (x, y, t) => [[x - 560, 1640], [x - 260, 1710], [x - 40, 1600], [x + 30, 1380], [x + sway(t), y]];
  const scenes = [
    { name: 'hook', from: -2, dur: 1, draw: (p, t) => hook(t)(p), thread: string },
    { name: 'hospital', ...land(at(1, 'hospital'), 0.7), draw: hospital, thread: (t) => [[-60, 1420], [200, 1400], [520, 1420], [760, 1600], [960, 1560], [1010, 1380], [990 + sway(t), 900]] },
    { name: '2018', ...land(at(2, '2018')), sweep: [1, 0.3], draw: year, thread: (t) => [[460, 1640], [760, 1710], [960, 1600], [1030, 1380], [1012 + sway(t), 1130]] },
    { name: 'forty', ...land(forty), draw: many, thread: (t) => [[-60, 1640], [200, 1560], [420, 1680], [560, 1660], [640 + sway(t), 1620]] , sweep: [-0.3, 1] },
    { name: 'apple', ...land(at(2, 'apple'), 0.7), draw: apple, sweep: [0, -1], thread: (t) => [[560, 540], [700, 470], [860, 520], [980, 700], [1000, 1000], [900, 1300], [700, 1620], [320, 1700], [130, 1560], [120 + sway(t), 1180]] },
    { name: 'two', ...land(at(3, 'iphone')), draw: two, sweep: [1, 0.2], thread: (t) => [[-60, 1640], [200, 1710], [560, 1690], [860, 1640], [900, 1540], [700, 1500], [550, 1420], [545 + sway(t), 1270]] },
    { name: 'mri', ...land(at(3, 'mri'), 0.74), draw: mri, sweep: [0.2, 1], thread: (t) => [[940, 900], [1020, 1080], [980, 1330], [760, 1620], [360, 1690], [110, 1580], [80, 1300], [100 + sway(t), 720]] },
    { name: 'house', ...land(leaked, 0.66), draw: house, sweep: [1, -0.2], thread: (t) => [[190, 1160], [60, 1300], [120, 1560], [420, 1680], [760, 1660], [960, 1660], [1000 + sway(t), 1560]] },
    { name: 'why', ...land(at(4, 'phone')), draw: why, sweep: [0.3, -1], thread: (t) => tail(930, 1130, t) },
    { name: 'finger', ...land(tiny), draw: finger, sweep: [1, 1], thread: (t) => [[630, 830], [760, 900], [860, 1080], [760, 1300], [700, 1600], [900, 1680], [1000, 1480], [960 + sway(t), 1060]] },
    { name: 'shakes', ...land(at(4, 'shakes')), draw: shaking, sweep: [-1, 0.4], thread: (t) => [[540, 1270], [520, 1400], [380, 1620], [620, 1710], [880, 1620], [980, 1400], [970 + sway(t), 1130]] },
    { name: 'runs', ...land(at(4, 'phone', 1)), draw: runs, sweep: [0, 1], thread: (t) => tail(930, 1000, t) },
    { name: 'box', ...land(seal), draw: box, sweep: [0.6, -1], cam: (t) => { const z = smooth(he, he + 1.2, t); return [540, 900 - 20 * z, 1 + 0.1 * z + 0.008 * Math.sin(t * 2)]; }, thread: (t) => [[540, 1200], [570, 1360], [400, 1600], [160, 1660], [60, 1500], [90, 1380], [70 + sway(t), 760]] },
    { name: 'guy', ...land(at(6, 'it')), draw: guy, sweep: [1, 0.3], thread: (t) => [[-60, 1500], [200, 1640], [560, 1700], [860, 1640], [1000, 1400], [985 + sway(t), 700]] },
    { name: 'test', ...land(at(6, 'bag')), draw: test, sweep: [0.2, 1], thread: (t) => [[780, 530], [940, 470], [1010, 640], [1000, 1000], [960, 1400], [620, 1680], [240, 1640], [90, 1400], [100 + sway(t), 860]] },
    { name: 'fine', ...land(at(7, 'androids')), draw: fine, sweep: [-1, 0.3], thread: (t) => tail(980, 620, t) },
    { name: 'quartz', ...land(at(7, 'quartz')), draw: quartz, sweep: [0, -1], thread: (t) => [[300, 1330], [200, 1480], [330, 1680], [700, 1700], [940, 1560], [1000, 1300], [985 + sway(t), 840]] },
    { name: 'grave', ...land(at(8, 'dead')), draw: grave, sweep: [0.4, 1], thread: (t) => [[-60, 1640], [260, 1700], [620, 1600], [900, 1660], [1020, 1440], [1000, 1180], [960 + sway(t), 700]] },
    { name: 'plug', ...land(pull - 0.12, 0.56), draw: plug, sweep: [1, 0], thread: (t) => { const [x, y] = plugAt(t); return [[x + 118, y + 8], [x + 210, y + 60], [960, 1100], [800, 1240], [560, 1180], [360, 1330], [420, 1600], [700, 1680], [900, 1600], [880 + sway(t), 1380]]; } },
    { name: 'week', ...land(week, 0.56), draw: days, sweep: [1, 0.5], thread: (t) => [[-60, 1560], [240, 1660], [520, 1600], [800, 1680], [980, 1540], [1000, 1330], [985 + sway(t), 1170]] },
    { name: 'awake', ...land(leaks, 0.5), draw: awake, sweep: [0, 1], thread: (t) => tail(960, 940, t) },
    { name: 'party', ...land(at(9, 'birthday'), 0.7), draw: party, sweep: [-0.5, 1], thread: (t) => [[-60, 1500], [150, 1640], [500, 1690], [840, 1640], [1010, 1400], [1000 + sway(t), 1060]] },
    { name: 'again', ...land(at(9, 'balloons'), 0.66), draw: (p, t) => hook(t - D)(p), thread: (t) => string(t - D), cam: (t) => [540 + 10 * Math.sin((t - D) * 0.7), 900 + 8 * Math.sin((t - D) * 0.5), 1 + 0.02 * Math.sin((t - D) * 0.9 + 1)], sweep: [0, -1] },
  ];
  return film({ W, H, words, scenes });
}
