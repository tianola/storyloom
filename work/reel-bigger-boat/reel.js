// "Jaws' best line was a complaint", the first Scene Off Script video. Sixteen pictures on one lit cloth; the shark, the tiny
// boat and the cut-out words come back. Every time comes from the word it belongs to. The people are our own puppets, not portraits.
import { clock, film, track, ramp, pop, INK, GLOW, RED, GREEN, BLUE, AMBER, FLOOR, solid, pierce, dot, gem, leaf, slab, pane, stick, limb, cut, plate, at, swell, water } from '/tools/styles/shadow/shadow.js';
import { person, head, arm, shark, dinghy, tug, smoke, barge, fishingBoat, speedboat, liner, camera, clapper, typewriter, strip, scissors, gull } from '/tools/styles/shadow/cast.js';
import { clamp, mix, noise, TAU } from '/tools/styles/lib.js';

const talk = (t, on, off) => (t > on && t < off ? clamp(0.5 + 1.2 * noise(t * 7.3, on)) : 0);
const rock = (x, t, amp = 16) => [swell(x, t, amp), (swell(x + 60, t, amp) - swell(x - 60, t, amp)) / 150];

export function build(W, H, words, T) {
  const w = clock(words);
  const sun = (c, x, y, r, t) => { c.fillStyle = '#7a2208'; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); for (let i = 0; i < 16; i++) { const a = (i / 16) * TAU + t * 0.12; stick(c, [[x + (r + 22) * Math.cos(a), y + (r + 22) * Math.sin(a)], [x + (r + 62) * Math.cos(a), y + (r + 62) * Math.sin(a)]], 14, '#7a2208'); } };
  const isles = (c, y, t, ink = '#123c4c') => { c.fillStyle = ink; for (const [x, r] of [[120, 190], [360, 120], [900, 230], [1120, 160]]) { c.beginPath(); c.ellipse(x - t * 4, y + 30, r, r * 0.42, 0, Math.PI, TAU); c.fill(); } c.fillRect(890 - t * 4, y - 190, 34, 160); };

  // 1 and 16: the man in the tiny boat and what is behind him. t runs through 0 when the video starts again.
  const opening = (again) => ({
    light: 'sea', focus: [640, 900],
    far: (c, t) => { isles(c, 860, again ? t - T : t); },
    near(c, t) {
      if (again) t -= T;
      const turn = again ? 0 : ramp(t, 0.95, 1.25), bite = again ? 0 : track([0, 0, 0], [3.1, 0.35, 1], [3.9, 0.16, 0])(t), [y, a] = rock(250, t, 18), rise = again ? 0 : ramp(t, 0.1, 3.0);
      water(c, 1040, t, { dye: '#1f6f8c', seed: 1, amp: 20 });
      at(c, 800 - 40 * rise - 50 * bite, 1010 - 50 * rise + 10 * Math.sin(t * 1.9), { a: 0.52 + 0.04 * Math.sin(t * 1.3) + 0.06 * bite, kx: -0.98, ky: 0.98 }, () => shark(c, { jaw: (0.62 + 0.3 * rise + 0.06 * Math.sin(t * 2.4)) * (1 - 0.9 * bite), t, look: 1 }));
      water(c, 1112, t, { dye: BLUE, seed: 3, amp: 18 });
      at(c, 248 - 16 * bite, 1138 + y, { a: a + 0.05 * bite, k: 0.98 }, () => {
        at(c, -10, -40, { kx: mix(-0.72, 0.72, turn), ky: 0.72 }, () => person(c, { coat: 'stripes', rod: false, lean: -0.1 * turn - 0.16 * bite, near: turn > 0.5 ? [2.2 + 0.2 * Math.sin(t * 16), 2.9] : [0.5, 1.2], back: turn > 0.5 ? [-1.9, -2.8 + 0.2 * Math.sin(t * 15)] : [0.2, 0.8], face: { hat: 'cap', jaw: turn * (0.8 + 0.2 * Math.sin(t * 14)), wide: turn, a: -0.1 * turn } }));
        dinghy(c, t * 2);
      });
      water(c, 1190, t, { seed: 5, amp: 14 });
    },
  });

  const SEA = (c, t, y = 1160) => { water(c, y - 64, t, { dye: '#1f6f8c', seed: 1, amp: 18 }); water(c, y - 20, t, { dye: BLUE, seed: 2, amp: 16 }); };

  // 2: filming on the water
  const filming = {
    name: 'filming', whole: w(2, 'filming'), dur: 0.7, how: 'lamp', focus: [470, 740], light: 'amber',
    far: (c, t) => { sun(c, 790, 420, 120, t); isles(c, 980, t, '#7a2208'); },
    near(c, t) {
      SEA(c, t, 1150);
      gull(c, 180 + t * 22, 330, t); gull(c, 330 + t * 18, 400, t + 1, 0.7);
      const [y, a] = rock(430, t, 20), [y2, a2] = rock(900, t, 20);
      at(c, 380, 1130 + y, { a }, () => {
        at(c, -140, -50, { k: 0.92 }, () => person(c, { coat: 'vest', rod: false, step: 0, lean: 0.14, near: [1.35, 1.5], back: [1.0, 1.7], face: { hat: 'brim', a: 0.06 } }));
        at(c, 90, -316, { a: 0.03 * Math.sin(t * 2) }, () => camera(c, t));
        slab(c, -290, -50, 590, 74, 10); for (let i = 0; i < 9; i++) pane(c, -268 + i * 64, -32, 46, 16, i % 2 ? AMBER : RED);
      });
      at(c, 880, 1150 + y2, { a: a2, kx: -0.8, ky: 0.8 }, () => { at(c, 0, -40, { k: 0.8 }, () => person(c, { coat: 'stripes', rod: false, near: [1.2 + 0.5 * Math.sin(t * 4), 1.9 + 0.5 * Math.sin(t * 4)], face: { hat: 'cap', jaw: talk(t, 0, 99) } })); dinghy(c, t); });
      water(c, 1196, t, { seed: 5, amp: 14 });
    },
  };

  // 3: the barge, and along the rope to the boat that has to pull it
  const pan = track([0, 0, 0], [w(2, 'boat') + 0.35, 0.85, 1]), zoom = track([0, 0, 1], [w(2, 'way') + 0.35, 0.5, 1.35]);
  const gear = {
    name: 'barge', whole: w(2, "gear's"), dur: 0.5, how: 'slide', dir: -1, light: 'sea',
    far: (c, t) => isles(c, 900, t),
    near(c, t) {
      const u = pan(t), z = zoom(t);
      c.translate(540, 1100); c.scale(z, z); c.translate(-540 - 960 * u, -1100);
      const [y, a] = rock(540, t, 12), [y2, a2] = rock(1500, t, 26), tip = 0.07 * Math.sin(t * 5) * u;
      water(c, 1080, t, { dye: '#1f6f8c', seed: 1, amp: 18, x1: 2400 }); water(c, 1124, t, { dye: BLUE, seed: 2, x1: 2400 });
      at(c, 540, 1110 + y, { a: a * 0.5 }, () => {
        slab(c, -380, -210, 180, 160, 8); for (let i = 0; i < 2; i++) { stick(c, [[-368, -198 + i * 2], [-212, -64]], 7, GLOW); } pane(c, -364, -192, 148, 20, RED);
        slab(c, -350, -340, 130, 136, 8); cut(c, 'FOOD', -285, -256, 40, AMBER);
        solid(c, [[-340, -340], [-300, -378], [-262, -350], [-232, -372], [-228, -340]], 6);
        at(c, -60, -330, { k: 0.86 }, () => camera(c, t));
        for (const [x, h, q] of [[120, 470, -0.5], [250, 380, 0.35]]) { stick(c, [[x, -50], [x, -h]], 13); at(c, x, -h, { a: q + 0.06 * Math.sin(t * 2 + x) }, () => { solid(c, [[-66, -46], [50, -66], [50, 66], [-66, 46]], 0); pane(c, 54, -62, 13, 124, GLOW); pane(c, -40, -18, 62, 36, AMBER); }); }
        slab(c, 300, -170, 100, 120, 8); for (let i = 0; i < 3; i++) pane(c, 314, -154 + i * 34, 72, 16, i % 2 ? GLOW : GREEN);
        barge(c, 'S.S. Garage Sale');
      });
      const from = [965, 1080 + y], to = [1362, 1086 + y2], sag = 26 + 16 * Math.sin(t * 3);
      stick(c, [from, [1060, from[1] + sag], [1200, from[1] + sag * 1.25], [1290, to[1] + sag * 0.8], to], 9);
      at(c, 1480, 1112 + y2, { a: a2 + tip - 0.1 * u, k: 0.9 }, () => {
        at(c, 96, -40, { k: 0.5 }, () => person(c, { coat: 'scales', rod: false, lean: 0.25 + 0.1 * Math.sin(t * 9), near: [2.3, 2.7], back: [1.8, 2.3], face: { hat: 'beanie', jaw: 0.7, beard: true } }));
        tug(c, t * 2);
      });
      water(c, 1176, t, { seed: 5, amp: 16, x1: 2500 });
    },
  };

  // 4: two producers behind their papers, and a purse
  const P = w(3, 'producers'), ST = w(3, 'stingy');
  const producers = {
    name: 'producers', whole: w(3, 'who') + 0.1, dur: 0.6, how: 'drop', light: 'green',
    far: (c) => { for (const x of [60, 420, 780]) { slab(c, x, 330, 250, 460, 120, '#1f3f16'); } },
    near(c, t) {
      const open = ramp(t, P - 0.3, P + 0.15), purse = pop(t, ST - 0.42, 0.3), gape = ramp(t, ST - 0.05, ST + 0.2);
      for (const [x, s, hat, coat] of [[270, 1, 'bowler', 'suit'], [810, -1, 'bowler', 'suit']]) {
        const puff = 0.03 * Math.sin(t * 2 + x), grab = s > 0 ? 0 : ramp(t, ST - 0.3, ST);
        at(c, x, 1120, { kx: 1.28 * s, ky: 1.28 }, () => {
          slab(c, -130, -330, 120, 420, 50); for (let i = 0; i < 4; i++) dot(c, -100, -280 + i * 60, 7, RED);
          person(c, { coat, rod: false, belly: 46, lean: puff, near: [mix(1.0, 0.75, open), mix(1.75, 1.3, open)], back: [0.9, mix(1.7, 1.2, open)], hold: () => {}, face: { hat, beard: s < 0, glasses: s > 0, look: 1, a: 0.06 * open - 0.05 * purse, jaw: 0.12 } });
          at(c, 70, -262, { a: -0.12 }, () => { slab(c, 0, -8, 64, 16, 6); dot(c, 64, 0, 9, RED); smoke(c, 70, -8, t * 0.7, 0.62, 1); });
        });
        at(c, x + s * 150, mix(915, 1420, open), { a: s * mix(0.03, 0.3, open), k: 0.78 }, () => { slab(c, -150, -190, 300, 350, 6); cut(c, 'MONEY', 0, -110, 74, GLOW); for (let i = 0; i < 6; i++) { pane(c, -128, -74 + i * 36, 120, 11, GLOW, 2); pane(c, 10, -74 + i * 36, i % 2 ? 90 : 118, 11, GLOW, 2); } });
      }
      slab(c, -20, 1130, 1120, 200, 10); for (let i = 0; i < 12; i++) gem(c, 45 + i * 90, 1210, 20, 30, i % 2 ? AMBER : GREEN);
      if (purse > 0.02) at(c, 540, 1010, { k: 1.5 * purse }, () => {
        solid(c, [[-90, -20], [90, -20], [116, 60], [60, 110], [-60, 110], [-116, 60]], 8);
        for (let i = 0; i < 13; i++) { const a = -0.25 + (i / 12) * (Math.PI + 0.5); dot(c, 92 * Math.cos(a), 30 + 66 * Math.sin(a), 5, i % 2 ? RED : GLOW); }
        for (const s of [-1, 1]) at(c, s * 88, -18, { a: s * 0.9 * gape }, () => { slab(c, s > 0 ? -88 : 0, -14, 88, 20, 8); dot(c, s * -80, -18, 9, AMBER); });
        cut(c, '$', 0, 82, 84, AMBER);
        for (let i = 0; i < 3; i++) { const u = clamp((t - ST - i * 0.16) / 1.3); if (u > 0) at(c, (i - 1) * 90 * u + 26 * Math.sin(t * 6 + i * 2), -40 - 250 * u, { k: 0.5 + 0.35 * u }, () => { const f = Math.abs(Math.sin(t * 16 + i)); for (const s of [-1, 1]) { solid(c, [[0, 10], [s * 64 * f, -44], [s * 76 * f, 6], [s * 30 * f, 34]], 6); dot(c, s * 44 * f, -12, 9 * f, RED); } limb(c, [0, -14], [0, 34], 7, 4); }); }
      });
    },
  };

  // 5: everybody tells them, and then it is a joke
  const Y = w(3, "you're"), J = w(4, 'joke'), CAST = [['cap', 'stripes'], ['bun', 'scales'], ['beanie', 'vest'], ['brim', 'slicker'], ['curls', 'stripes'], ['phones', 'scales']];
  const shout = {
    name: 'everyone', whole: w(3, 'everyone') + 0.1, dur: 0.5, how: 'slide', dir: 1, light: 'amber',
    far: (c, t) => sun(c, 540, 560, 200, t),
    near(c, t) {
      const laugh = ramp(t, J - 0.1, J + 0.2), b = pop(t, Y - 0.06, 0.32), grow = pop(t, w(3, 'bigger') - 0.05, 0.3);
      CAST.forEach(([hat, coat], i) => {
        const back = i % 2, x = 100 + i * 176, in_ = pop(t, w(3, 'everyone') - 0.3 + i * 0.09, 0.3), hop = (laugh ? 22 : 12) * Math.abs(Math.sin(t * (laugh ? 11 : 7) + i * 1.3)), s = i < 3 ? 1 : -1;
        at(c, x, 1370 + (back ? -96 : 20) + 560 * (1 - in_) - hop, { kx: 1.22 * s, ky: 1.22 }, () => person(c, { coat, lean: mix(0.06, -0.14, laugh) + 0.04 * Math.sin(t * 6 + i), near: laugh > 0.5 ? [0.5, 2.0 + 0.2 * Math.sin(t * 13 + i)] : [2.2 + 0.25 * Math.sin(t * 8 + i), 2.7 + 0.2 * Math.sin(t * 8 + i)], back: laugh > 0.5 ? [0.2, 1.6] : [1.9, 2.4 + 0.3 * Math.sin(t * 7 + i)], face: { hat, jaw: laugh > 0.5 ? 0.55 + 0.45 * Math.sin(t * 13 + i) : talk(t + i * 1.7, 0, 99) + 0.1, beard: i === 2, glasses: i === 3, a: mix(-0.14, -0.3, laugh) } }));
      });
      if (b > 0.02) at(c, 540, 470, { a: -0.03 + 0.02 * Math.sin(t * 3) + laugh * 0.05 * Math.sin(t * 11), k: b }, () => {
        plate(c, ['You’re gonna need', 'a bigger boat!'], 92, { tail: [-120, 330] });
        if (grow > 0.02 && !laugh) for (let i = 0; i < 9; i++) { const a = Math.PI * (1.06 + 0.11 * i); stick(c, [[490 * Math.cos(a), 150 * Math.sin(a) - 40], [(490 + 60 * grow) * Math.cos(a), (150 + 76 * grow) * Math.sin(a) - 40]], 11); }
      });
    },
  };

  // 6 and 7: the joke at work. The board comes up on its rod each time the words are said
  const board = (c, t, when, x, lean) => { const u = pop(t, when - 0.1, 0.34); if (u > 0.01) at(c, x, 318 + 1150 * (1 - u), { a: lean + 0.02 * Math.sin(t * 9) }, () => plate(c, ['Bigger boat!'], 118, { rod: -lean * 900, inks: [AMBER] })); };
  const LATE = w(4, 'late');
  const lunch = {
    name: 'lunch', whole: w(4, 'Lunch'), dur: 0.55, how: 'swing', dir: 1, light: 'red',
    far: (c, t) => { c.fillStyle = '#6a1408'; c.beginPath(); c.arc(880, 600, 160, 0, TAU); c.fill(); },
    near(c, t) {
      const up = ramp(t, LATE - 0.2, LATE + 0.12), q = (t - w(4, 'Lunch')) * 5;
      at(c, 850, 620, { k: 0.9 }, () => { c.fillStyle = INK; c.beginPath(); c.arc(0, 0, 170, 0, TAU); c.fill(); pierce(c, GLOW, () => c.arc(0, 0, 138, 0, TAU)); for (let i = 0; i < 12; i++) gem(c, 0, 0, 0, 0); for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; c.fillStyle = INK; c.beginPath(); c.arc(112 * Math.sin(a), 112 * Math.cos(a), i % 3 ? 6 : 12, 0, TAU); c.fill(); } stick(c, [[0, 0], [96 * Math.sin(q), -96 * Math.cos(q)]], 11); stick(c, [[0, 0], [62 * Math.sin(q / 6 + 0.4), -62 * Math.cos(q / 6 + 0.4)]], 15); dot(c, 0, 0, 7, RED); });
      at(c, 235, 1150, { k: 1.16 }, () => person(c, { coat: 'stripes', rod: false, near: [1.0, mix(1.9, 1.2, up)], back: [0.9, 2.1], holdBack: () => at(c, 34, 0, { a: 0 }, () => { stick(c, [[0, -10], [110, -10]], 9); for (let i = -1; i < 2; i++) stick(c, [[104, -10 + i * 16], [150, -10 + i * 16]], 7); }), face: { hat: 'cap', jaw: up * 0.8, wide: up, look: 1, a: 0.08 } }));
      slab(c, -20, 1140, 1120, 190, 10); for (let i = 0; i < 12; i++) leaf(c, 45 + i * 90, 1215, 34, 12, 1.57, i % 2 ? AMBER : RED);
      at(c, 700, 1130, {}, () => {
        solid(c, [[-270, -30], [270, -30], [220, 10], [-220, 10]], 0); for (let i = 0; i < 9; i++) dot(c, -200 + i * 50, -12, 6, i % 2 ? RED : AMBER);
        if (up > 0.1) { stick(c, [[-130, -62], [90, -62]], 10); for (let i = 0; i < 5; i++) stick(c, [[-90 + i * 36, -96 + i * 4], [-104 + i * 36, -62], [-90 + i * 36, -32 - i * 4]], 8); solid(c, [[86, -98], [160, -62], [86, -28]], 0); dot(c, 112, -68, 6, GLOW); solid(c, [[-126, -62], [-176, -100], [-164, -62], [-176, -30]], 0); }
        at(c, 30 * up, -30 - 260 * up, { a: 0.35 * up }, () => { solid(c, [[-220, 0], [-206, -120], [-110, -206], [0, -226], [110, -206], [206, -120], [220, 0]], 8); c.fillStyle = INK; c.beginPath(); c.arc(0, -240, 24, 0, TAU); c.fill(); for (let i = 0; i < 5; i++) leaf(c, -130 + i * 65, -90 - 40 * Math.sin((i / 4) * Math.PI), 46, 10, 1.57 + (i - 2) * 0.2, i % 2 ? GLOW : AMBER); });
      });
      board(c, t, w(4, 'Bigger'), 520, -0.035);
    },
  };
  const waves = {
    name: 'waves', whole: w(4, 'Waves') + 0.05, dur: 0.55, how: 'slide', dir: -1, light: 'sea',
    far: (c, t) => isles(c, 800 + 40 * Math.sin(t * 2), t),
    near(c, t) {
      const r = 0.3 * Math.sin(t * 3.6), amp = 46;
      water(c, 1000, t * 1.6, { dye: '#1f6f8c', seed: 1, amp, run: 140 }); water(c, 1070, t * 1.6, { dye: BLUE, seed: 2, amp, run: 140 });
      at(c, 540, 1120 + 1.2 * swell(540, t * 1.6, 34), { a: r, k: 0.95 }, () => {
        slab(c, -330, -50, 660, 80, 10); for (let i = 0; i < 10; i++) pane(c, -308 + i * 64, -30, 46, 18, i % 2 ? AMBER : RED);
        at(c, 60, -340, { a: -0.5 * r + 0.05 * noise(t * 20, 2), k: 1.12 }, () => camera(c, t * 2));
        at(c, -160, -330, { a: 1.1 + r * 1.4 }, () => person(c, { coat: 'vest', rod: false, step: t * 9, near: [1.4, 1.5], back: [1.2, 1.6], face: { hat: 'brim', jaw: 0.9, wide: 1, a: -0.5 } }));
      });
      water(c, 1160, t * 1.6, { seed: 5, amp: 34, run: 140 });
      for (let i = 0; i < 16; i++) { const u = (t * 1.1 + i * 0.37) % 1, x = 90 + ((i * 263) % 900); dot(c, x + 80 * u, 1120 - 520 * u * (1 - u) * (1 + (i % 3) * 0.5), 9 * (1 - u) + 3, i % 2 ? GLOW : BLUE); }
      board(c, t, w(4, 'Bigger', 2), 550, 0.035);
    },
  };

  // 8: how does it get in the movie
  const MV = w(5, 'movie');
  const board8 = {
    name: 'clapper', whole: w(5, 'how') + 0.05, dur: 0.6, how: 'drop', light: 'amber',
    far: (c, t) => { for (let i = 0; i < 8; i++) { const a = -Math.PI / 2 + (i - 3.5) * 0.33 + 0.05 * Math.sin(t); stick(c, [[540, 1290], [540 + 1300 * Math.cos(a), 1290 + 1300 * Math.sin(a)]], 60, '#7a2208'); } },
    near(c, t) {
      const snap = track([0, 0, 1], [MV + 0.02, 0.09, 0])(t), hit = Math.exp(-Math.max(0, t - MV) * 7) * (t > MV), into = ramp(t, w(5, 'get') - 0.1, MV - 0.1);
      at(c, 540, 860 + 10 * hit, { a: 0.03 * Math.sin(t * 2) - 0.05 * hit, k: 1.62 }, () => {
        stick(c, [[0, 200], [0, 900]], 26);
        clapper(c, snap, ['JAWS', '1974']);
      });
      if (into > 0 && into < 1) at(c, mix(-200, 540, into), mix(420, 640, into) - 130 * Math.sin(into * Math.PI), { k: 0.9 - 0.5 * into, a: 0.2 - 0.3 * into }, () => plate(c, ['bigger boat'], 90, { inks: [AMBER] }));
      if (hit > 0.05) for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU, r = 430 + 180 * (1 - hit); gem(c, 540 + r * Math.cos(a), 560 + r * 0.5 * Math.sin(a), 15 * hit + 3, 24 * hit + 3, i % 2 ? RED : GLOW); }
    },
  };

  // 9: the writer
  const writer = {
    name: 'writer', whole: w(5, 'writer'), dur: 0.5, how: 'slide', dir: 1, light: 'green',
    far: (c) => { slab(c, 560, 300, 330, 420, 10, '#1f3f16'); stick(c, [[725, 300], [725, 720]], 18, '#c9d36a'); stick(c, [[560, 510], [890, 510]], 18, '#c9d36a'); },
    near(c, t) {
      const hit = Math.sin(t * 24);
      at(c, 300, 1110, { k: 1.42 }, () => person(c, { coat: 'scales', rod: false, lean: 0.1, near: [0.8, 1.5 + 0.1 * hit], back: [0.9, 1.5 - 0.1 * hit], face: { hat: 'curls', glasses: true, beard: true, look: 0.6, jaw: talk(t, 24.9, 25.6) * 0.6, a: 0.08 } }));
      slab(c, -20, 1130, 1120, 200, 10); for (let i = 0; i < 12; i++) gem(c, 45 + i * 90, 1212, 18, 28, i % 2 ? GREEN : AMBER);
      at(c, 700, 1130, { k: 1.35 }, () => typewriter(c, t, true));
      for (let i = 0; i < 4; i++) at(c, 930 + 30 * (i % 2), 1118 - i * 16, { a: 0.04 * (i - 2) }, () => slab(c, -80, -7, 160, 13, 3));
    },
  };

  // 10: the line slipped into scene after scene, and the scissors
  const SL = w(5, 'slipping'), KEPT = w(5, 'kept', 2), ONE = w(5, 'one');
  const roll = track([0, 0, 0], [SL + 0.45, 0.3, 1], [w(5, 'into') + 0.35, 0.3, 2], [KEPT + 0.1, 0.4, 3]);
  const takes = {
    name: 'takes', whole: w(5, 'Scheider') + 0.1, dur: 0.6, how: 'drop', light: 'amber', focus: [540, 760],
    far: (c, t) => sun(c, 540, 700, 260, t),
    near(c, t) {
      const r = roll(t), snip = ramp(t, KEPT - 0.1, ONE), cutoff = ramp(t, ONE - 0.08, ONE + 0.3);
      const shot = (_, i) => {
        const on = Math.abs(i - r) < 0.55, say = pop(t, [SL - 0.5, SL + 0.4, w(5, 'scenes') - 0.2, KEPT][i], 0.25);
        if (i === 0) { slab(c, -128, 84, 256, 60, 0); pane(c, -110, -104, 60, 70, BLUE); }
        if (i === 1) { stick(c, [[-128, 100], [128, 100]], 50); stick(c, [[90, 100], [90, -110]], 14); solid(c, [[90, -110], [20, -70], [90, -60]], 0); }
        if (i === 2) { slab(c, -128, 96, 256, 50, 0); slab(c, 40, 20, 90, 90, 6); }
        if (i === 3) { at(c, 66, 118, { a: -0.9, kx: 0.3, ky: 0.3 }, () => shark(c, { jaw: 0.8, t })); stick(c, [[-128, 112], [128, 112]], 40); }
        at(c, -44, 118, { k: 0.42 }, () => person(c, { coat: 'stripes', rod: false, lean: 0.03 * Math.sin(t * 5 + i), near: on ? [1.3, 2.2] : [0.3, 0.8], face: { hat: 'cap', jaw: on ? talk(t, 0, 99) : 0, a: -0.05 } }));
        if (say > 0.02) at(c, 42, -76, { k: 0.3 * say }, () => plate(c, ['bigger', 'boat'], 84, { tail: [-130, 190], inks: [GLOW, AMBER] }));
      };
      at(c, 540 - (r - 1.5) * 690 - (1 - cutoff) * 0, 720, { a: -0.03 + 0.02 * Math.sin(t * 2), k: 2.38 }, () => {
        c.save(); c.translate(-cutoff * 560, cutoff * cutoff * 300); c.rotate(-0.5 * cutoff); c.beginPath(); c.rect(-700, -300, 992, 700); c.clip(); strip(c, 4, shot); c.restore();
        c.save(); c.beginPath(); c.rect(292, -300, 400, 700); c.clip(); strip(c, 4, shot); c.restore();
      });
      if (t > KEPT - 0.45) at(c, mix(140, 195, snip), mix(1500, 1130, ramp(t, KEPT - 0.45, KEPT - 0.1)) - 190 * snip + 900 * cutoff, { k: 1.7 }, () => scissors(c, 0.5 + 0.5 * Math.cos((t - KEPT) * 15)));
    },
  };

  // 11: the one they kept
  const SEEN = w(5, 'seen');
  const real = {
    name: 'kept', whole: w(5, 'just') + 0.05, dur: 0.5, how: 'lamp', focus: [330, 900], light: 'red',
    far: (c, t) => sun(c, 300, 420, 130, t),
    near(c, t) {
      const up = pop(t, SEEN - 0.15, 0.5), back = ramp(t, w(5, 'shark') - 0.1, w(5, 'shark') + 0.7), say = pop(t, w(5, 'shark') + 0.1, 0.26);
      water(c, 1010, t, { dye: '#1f6f8c', seed: 1, amp: 20 });
      at(c, 850, 1330 - 400 * up, { a: 0.95 - 0.1 * back, kx: -0.96, ky: 0.96 }, () => shark(c, { jaw: 0.35 + 0.55 * up + 0.08 * Math.sin(t * 8), t, look: 1 }));
      water(c, 1090, t, { dye: BLUE, seed: 2, amp: 18 });
      if (up > 0.2) for (let i = 0; i < 12; i++) { const u = clamp((t - SEEN + 0.1) / 1.1), a = -Math.PI * (0.15 + 0.06 * i); dot(c, 720 + Math.cos(a) * 560 * u, 1080 + Math.sin(a) * 620 * u + 620 * u * u, 15 * (1 - u) + 1, i % 2 ? GLOW : BLUE); }
      at(c, 330 - 120 * back, 1010, { kx: 1.12, ky: 1.12 }, () => person(c, { coat: 'stripes', rod: false, step: -t * 6 * (back > 0 && back < 1 ? 1 : 0), lean: -0.06 - 0.1 * back, near: [0.5, 1.0 + 0.1 * Math.sin(t * 13)], back: [-0.3, 0.1], face: { hat: 'cap', wide: up, look: 1, jaw: 0.25 + 0.3 * up, a: -0.08 } }));
      slab(c, -20, 1216, 620, 110, 6); stick(c, [[596, 1220], [596, 1100]], 16); stick(c, [[596, 1110], [-20, 1110]], 7);
      if (say > 0.02) at(c, 430, 380, { k: say, a: -0.03 }, () => plate(c, ['Bigger boat'], 92, { tail: [-150, 190], inks: [AMBER] }));
      water(c, 1210, t, { seed: 5, amp: 12 });
    },
  };

  // 12: did he make it up?
  const UP = w(6, 'up');
  const doubt = {
    name: 'doubt', whole: w(6, 'did') + 0.15, dur: 0.6, how: 'swing', dir: -1, light: 'night', focus: [480, 800],
    far: (c, t) => { c.fillStyle = '#24245a'; for (let i = 0; i < 9; i++) { c.beginPath(); c.arc(100 + i * 120, 300 + 90 * Math.sin(i * 2 + t * 0.5), 26 + 9 * (i % 3), 0, TAU); c.fill(); } },
    near(c, t) {
      const q = pop(t, w(6, 'really') - 0.05, 0.35), turn = ramp(t, w(6, 'Well') - 0.1, w(6, 'Well') + 0.3);
      at(c, 350, 1290, { k: 2.12, a: 0.02 * Math.sin(t * 2) }, () => { solid(c, [[-170, 20], [-120, -50], [-30, -66], [40, -60], [110, -30], [150, 20]], 8); for (let i = 0; i < 7; i++) pierce(c, i % 2 ? RED : GLOW, () => c.roundRect(-118 + i * 32, -18, 18, 40, 4)); at(c, 0, -66, { k: 1.45 }, () => head(c, { hat: 'cap', look: Math.sin(t * 2.4), a: -0.1 + 0.03 * Math.sin(t * 2), jaw: 0.1 })); });
      if (q > 0.02) at(c, 830, 440, { k: 0.95 * q, a: 0.06 + 0.04 * Math.sin(t * 4) }, () => { stick(c, [[0, 0], [60, 900]], 11); c.fillStyle = INK; c.beginPath(); c.arc(0, 0, 200, 0, TAU); c.fill(); for (let i = 0; i < 20; i++) dot(c, 180 * Math.cos((i / 20) * TAU + t), 180 * Math.sin((i / 20) * TAU + t), 6, i % 2 ? RED : GLOW); c.scale(Math.max(0.04, Math.abs(Math.cos(turn * Math.PI))), 1); turn < 0.5 ? cut(c, '?', 0, 108, 310, AMBER) : cut(c, 'Hmm', 0, 42, 118, GLOW); });
      at(c, 690, 1400, { k: 1.9, a: 0.05 * Math.sin(t * 5) * turn }, () => { limb(c, [60, 80], [0, -40 - 105 * turn], 46, 34); solid(c, [[-30, -130 * turn - 20], [-56, -190 * turn - 20], [-44, -204 * turn - 20], [-14, -168 * turn - 20], [22, -160 * turn - 20], [32, -120 * turn]], 8); });
    },
  };

  // 13: an old interview
  const interview = {
    name: 'interview', whole: w(6, 'interview') - 0.2, dur: 0.6, how: 'drop', light: 'amber',
    far: () => {},
    near(c, t) {
      const on = talk(t, 34, 36);
      at(c, 540, 830, { a: 0.008 * Math.sin(t * 3) }, () => {
        stick(c, [[-20, -380], [-210, -560]], 11); stick(c, [[20, -380], [190, -580]], 11); dot(c, -210, -560, 13, RED); dot(c, 190, -580, 13, RED);
        for (const s of [-1, 1]) stick(c, [[s * 300, 300], [s * 350, 470]], 30);
        slab(c, -470, -390, 940, 720, 70);
        pierce(c, '#bfe3dc', () => c.roundRect(-420, -340, 650, 610, 60));
        c.save(); c.beginPath(); c.roundRect(-420, -340, 650, 610, 60); c.clip();
        c.fillStyle = 'rgba(22,10,6,.16)'; for (let y = -340 - ((t * 60) % 26); y < 280; y += 26) c.fillRect(-420, y, 650, 9);
        at(c, -270, 250, { k: 1.12 }, () => person(c, { coat: 'stripes', rod: false, near: [0.7, 1.5 + 0.3 * Math.sin(t * 5)], face: { hat: 'cap', jaw: on, a: 0.04 * Math.sin(t * 4) } }));
        at(c, 110, 250, { kx: -1.12, ky: 1.12 }, () => person(c, { coat: 'suit', rod: false, near: [1.3, 1.75], hold: () => { limb(c, [20, 0], [70, 0], 9, 9); c.fillStyle = INK; c.beginPath(); c.arc(88, 0, 24, 0, TAU); c.fill(); dot(c, 88, 0, 9, RED); }, face: { hat: 'bun', jaw: 0 } }));
        c.restore();
        for (let i = 0; i < 2; i++) at(c, 350, -240 + i * 170, { a: i ? 0.6 : t * 0.6 }, () => { pierce(c, AMBER, () => c.arc(0, 0, 54, 0, TAU)); stick(c, [[0, 0], [0, -44]], 14); });
        for (let i = 0; i < 6; i++) pane(c, 296, 90 + i * 30, 108, 13, i % 2 ? GLOW : RED, 4);
      });
      slab(c, -20, 1240, 1120, 80, 0);
    },
  };

  // 14: in the script
  const AL = w(6, 'always');
  const script = {
    name: 'script', whole: AL + 0.05, dur: 0.6, how: 'lamp', focus: [540, 760], light: 'green',
    far: () => {},
    near(c, t) {
      const mark = ramp(t, w(6, 'script') - 0.15, w(6, 'script') + 0.4);
      at(c, 540, 760, { a: -0.04 + 0.015 * Math.sin(t * 2), k: 1.06 }, () => {
        at(c, 24, 22, { a: 0.05 }, () => slab(c, -390, -520, 780, 1060, 10));
        slab(c, -390, -520, 780, 1060, 10);
        for (let i = 0; i < 3; i++) pierce(c, '#c9d36a', () => c.arc(-346, -380 + i * 380, 17, 0, TAU));
        cut(c, 'SCRIPT', 20, -400, 92, GLOW);
        for (const [y, l, x] of [[-330, 560, -280], [-286, 500, -280], [-242, 540, -280], [-170, 300, -150], [-126, 340, -170], [190, 540, -280], [234, 560, -280], [278, 420, -280], [350, 320, -160], [394, 280, -140], [438, 340, -170]]) pane(c, x, y, l, 15, GLOW, 4);
        if (mark > 0) { c.save(); c.globalAlpha = 0.9; c.fillStyle = '#8c1a10'; c.fillRect(-330, -74, 680 * mark, 206); c.restore(); }
        cut(c, 'bigger', 20, 10, 112, AMBER); cut(c, 'boat', 20, 106, 112, AMBER);
      });
      at(c, mix(200, 900, mark), 880 + 12 * Math.sin(mark * 20), { a: 0.35 }, () => { slab(c, -24, 30, 48, 420, 10); solid(c, [[-24, 34], [24, 34], [0, -24]], 0); for (let i = 0; i < 4; i++) pane(c, -12, 90 + i * 60, 24, 34, i % 2 ? RED : AMBER); });
      c.save(); c.translate(mix(230, 930, mark), 1330); limb(c, [110, 120], [-60, -150], 70, 52); dot(c, 20, -10, 10, RED); c.restore();
    },
  };

  // 15: the boat in the movie goes down
  const SP = w(7, 'speedboat'), RIP = w(7, 'ripped'), SINK = w(7, 'sank');
  const wreck = {
    name: 'wreck', whole: w(7, 'boat'), dur: 0.65, how: 'slide', dir: -1, light: 'sea',
    far: (c, t) => isles(c, 850, t),
    near(c, t) {
      const [y, a] = rock(420, t, 16), go = Math.max(0, t - RIP), down = ramp(t, SINK - 0.1, SINK + 2.6), tug_ = Math.exp(-go * 4) * (go > 0), panic = ramp(t, RIP, RIP + 0.3), yell = ramp(t, w(7, 'yelling') - 0.4, w(7, 'yelling'));
      const X = 400 + 26 * tug_, bx = track([0, 0, 1400], [SP + 0.45, 0.6, 850])(t) + 900 * go * go * 1.4, [y2] = rock(bx, t * 1.5, 16);
      c.translate(330, 1190); c.scale(1.24, 1.24); c.translate(-330, -1190);
      water(c, 1020, t, { dye: '#1f6f8c', seed: 1, amp: 20 });
      at(c, X, 1070 + y + 330 * down, { a: a - 0.42 * down - 0.1 * tug_, k: 0.98 }, () => {
        const wave = (q) => [2.3 + 0.5 * Math.sin(t * 15 + q), 2.9 + 0.4 * Math.sin(t * 15 + q)];
        at(c, 250, -110, { k: 0.56 }, () => person(c, { coat: 'stripes', rod: false, near: panic ? wave(0) : [0.4, 1], back: panic ? wave(2) : [0, 0.4], face: { hat: 'cap', jaw: panic * talk(t, 0, 99), a: -0.1 } }));
        at(c, 128, -66, { k: 0.56 }, () => person(c, { coat: 'vest', rod: false, near: panic ? wave(1) : [0.6, 1.3], back: panic ? wave(3) : [0, 0.4], face: { hat: 'curls', glasses: true, beard: true, jaw: panic * talk(t + 2, 0, 99), a: -0.1 } }));
        at(c, -215, -66, { kx: 0.56, ky: 0.56 }, () => person(c, { coat: 'scales', rod: false, near: panic ? [2.7, 3.0] : [0.8, 1.7], back: panic ? [2.9, 3.1] : [0.6, 1.6], face: { hat: 'phones', jaw: panic * 0.5, a: -0.1 } }));
        const lift = pop(t, RIP + 0.1, 0.35); // the sound man saved his recorder
        at(c, mix(-160, -200, lift), mix(-150, -300, lift), { a: 0.05 * Math.sin(t * 12), k: 0.72 }, () => { slab(c, -90, -56, 180, 96, 10); for (const s of [-1, 1]) at(c, s * 42, -20, { a: t * 3 }, () => { pierce(c, GLOW, () => c.arc(0, 0, 27, 0, TAU)); for (let i = 0; i < 3; i++) stick(c, [[0, 0], [24 * Math.cos((i / 3) * TAU), 24 * Math.sin((i / 3) * TAU)]], 7); }); pane(c, -66, 16, 132, 12, RED); });
        fishingBoat(c, t, { hole: ramp(t, RIP, RIP + 0.15) });
      });
      water(c, 1084, t, { dye: BLUE, seed: 2, amp: 18 });
      if (go > 0 && go < 1.6) at(c, 330 + 620 * go, 1120 - 900 * go + 900 * go * go, { a: go * 7 }, () => { slab(c, -130, -26, 260, 52, 4); for (let i = 0; i < 4; i++) dot(c, -96 + i * 64, 0, 7, i % 2 ? RED : GLOW); });
      const rope = clamp((bx - 850) / 120);
      if (t > SP && go < 0.12) stick(c, [[X - 120, 1120], [mix(620, 660, rope), 1180 - 50 * rope], [bx - 170, 1080 + y2]], 9);
      at(c, bx, 1130 + y2, { a: -0.07 - 0.1 * clamp(go * 3), k: 1.0 }, () => { at(c, 0, -46, { k: 0.5 }, () => person(c, { coat: 'slicker', rod: false, lean: 0.2, near: [1.3, 1.5], face: { hat: 'beanie', a: 0.1 } })); speedboat(c); for (let i = 0; i < 9; i++) { const u = (t * 2.4 + i / 9) % 1; dot(c, -190 - 190 * u, 20 - 150 * u * (1 - u) * (1 + (i % 3)), 11 * (1 - u) + 2, i % 2 ? GLOW : BLUE); } });
      if (yell > 0.02) at(c, 560, 490, { k: 0.95 * pop(t, w(7, 'yelling') - 0.1, 0.3), a: 0.05 + 0.03 * Math.sin(t * 15) }, () => plate(c, ['HELP!'], 150, { tail: [-190, 260], inks: [RED] }));
      water(c, 1168, t, { seed: 5, amp: 14 });
      if (down > 0.1) for (let i = 0; i < 12; i++) { const u = (t * 0.9 + i * 0.31) % 1; dot(c, 160 + ((i * 97) % 520), 1200 - 130 * u, 5 + 13 * u * (1 - u) * 2, i % 2 ? GLOW : '#8fe0e8'); }
    },
  };

  // 16: a bigger boat
  const YE = w(8, 'yeah'), BB = w(8, 'bigger');
  const bigger = {
    name: 'liner', whole: YE + 0.1, dur: 0.7, how: 'slide', dir: 1, light: 'amber', focus: [800, 900],
    far: (c, t) => sun(c, 820, 360, 120, t),
    near(c, t) {
      const u = clamp((t - YE + 0.6) / 2.6), [y, a] = rock(200, t, 20), wave = 0.4 * Math.sin(t * 11);
      water(c, 1000, t, { dye: '#1f6f8c', seed: 1, amp: 14 });
      at(c, mix(980, 800, u), 1040 + swell(600, t * 0.7, 8), { a: 0.008 * Math.sin(t), k: 1.04 + 0.1 * u }, () => liner(c, t));
      water(c, 1090, t, { dye: BLUE, seed: 2, amp: 16 });
      at(c, 190, 1150 + y, { a, k: 0.9 }, () => { at(c, 0, -40, { k: 0.72 }, () => person(c, { coat: 'stripes', rod: false, near: [2.5 + wave, 2.9 + wave], face: { hat: 'cap', jaw: 0.6, a: -0.3 } })); dinghy(c, t * 2); });
      water(c, 1198, t, { seed: 5, amp: 13 });
    },
  };

  const first = { name: 'shark', whole: -1, ...opening(false) }, last = { name: 'shark again', whole: T - 0.1, dur: 0.7, how: 'lamp', ...opening(true) };
  const beats = [[1.2, 0.5], [3.7, 0.5], [w(3, 'bigger'), 0.9], [J, 1.4], [w(4, 'Bigger'), 0.8], [w(4, 'Bigger', 2), 0.8], [SEEN + 0.1, 1.0], [RIP, 0.7], [BB, 0.8]];
  const down = track([0, 0, 1], [w(2, 'filming') + 0.1, 0.8, 0], [T, 0.75, 1]);
  return film(W, H, words, [first, filming, gear, producers, shout, lunch, waves, board8, writer, takes, real, doubt, interview, script, wreck, bigger, last], {
    title: [['Jaws’ best line', 104], ['was a complaint', 104]],
    down,
    mood: (t) => beats.reduce((m, [s, d]) => Math.max(m, t > s && t < s + d ? Math.sin(((t - s) / d) * Math.PI) : 0), 0),
  });
}
