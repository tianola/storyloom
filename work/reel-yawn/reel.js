// "Why does watching somebody else yawn make you yawn?" Twelve drawings on one wall, joined by one brush line.
import { mix, smooth, TAU } from '/tools/styles/lib.js';
import { wall, brush, blob, dot, text, digit, CELL, INK, PAPER, RED, WHITE } from '/tools/styles/line/line.js';
import { person, dog, lion } from '/tools/styles/line/cast.js';

export function build(W, H, words, D) {
  const at = (line, word, nth = 0) => {
    const hit = words[line].filter((w) => w.w.toLowerCase().replace(/[^\w']/g, '') === word)[nth];
    if (!hit) throw new Error(`"${word}" is not in line ${line + 1}`);
    return hit.s;
  };
  /** A yawn that opens at a, is widest for `hold` seconds, and closes. */
  const yawn = (t, a, hold = 0.9) => smooth(a, a + 0.45, t) * (1 - smooth(a + 0.45 + hold, a + 0.9 + hold, t));
  const late = (p) => smooth(0.7, 1, p);
  const blink = (t, n) => ((t * 0.37 + n * 0.29) % 1 < 0.035 ? 0.1 : 1);
  const loop = (t) => (t > D / 2 ? t - D : t);
  const bob = (t, n) => 6 * Math.sin(t * 2.6 + n);

  // ---- 1 and 12: the yawner and the two who catch it
  const hook = (t) => {
    const u = loop(t);
    return [
      person({ x: 350, y: 900, k: 1.04, hair: 'spikes', yawn: (1 - smooth(1.5, 2, u)) * (0.94 + 0.06 * Math.sin(u * 5)), look: [0.8, 0] }),
      person({ x: 885, y: 1185, k: 0.42, hair: 'curls', yawn: yawn(u, at(0, 'yawn', 1) - 0.4, 0.5), look: [-1, -0.4 + 0.3 * Math.sin(u)], wide: 0, a: 0.06 }),
      person({ x: 845, y: 715, k: 0.55, hair: 'bun', yawn: yawn(u, at(0, 'else') - 0.35, 1.1), look: [-1, 0.5], a: -0.07 }),
    ];
  };
  const hookLine = (out) => (t) => {
    const [a, b, c] = hook(t);
    return [
      [1112, 1720, 20], [900, 1755, 22], [640, 1690, 24], [420, 1735, 24], [180, 1700, 24], [70, 1640, 22], [130, 1500, 22], [250, 1440, 21],
      ...a.line, [460, 1470, 20], [600, 1540, 21], [740, 1510, 18], ...b.line, [960, 1420, 13], [1040, 1350, 13], [1046, 1130, 12], [980, 1000, 12], [830, 1005, 13], ...c.line,
      ...(out ? [[930, 1010, 13], [1010, 1000, 15], [1112, 960, 17]] : []),
    ];
  };
  const hookOver = (c, t, p) => hook(t).forEach((f) => f.draw(c, late(p)));

  // ---- 2: the reader
  const study = at(1, 'study'), reader = (t) => person({ x: 540, y: 610, k: 0.78, hair: 'long', yawn: yawn(t, study - 0.2, 1.4), look: [0.35 * Math.sin(t * 5), 1], eyes: 0.9 * blink(t, 1) });
  const book = [[806, 990], [806, 992], [680, 975], [540, 1030], [540, 1032], [400, 975], [274, 990], [274, 992], [262, 1295], [262, 1297], [400, 1282], [540, 1338], [540, 1340], [680, 1282], [818, 1295], [818, 1297], [806, 994]];
  // ---- 3: ten people, three of them yawning
  const thirty = at(1, 'thirty'), three = [1, 5, 9], ten = (t) => [...Array(10)].map((_, i) => {
    const r = i < 3 ? 0 : i < 7 ? 1 : 2, n = r === 1 ? 4 : 3, j = i - [0, 3, 7][r], q = r === 1 ? n - 1 - j : j;
    const hit = three.indexOf(i), tired = i === 5 ? smooth(8.4, 9.2, t) : 0;
    return person({
      x: 540 + (q - (n - 1) / 2) * 246, y: 690 + 262 * r + 0.5 * bob(t, i), k: 0.31, back: r === 1, hair: ['tuft', 'spikes', 'bun', 'curls', 'bald', 'spikes', 'tuft', 'hat', 'bun', 'curls'][i],
      yawn: hit < 0 ? 0 : Math.max(yawn(t, at(1, 'yawned') - 0.3 + 0.18 * hit, 2.2), i === 5 ? 0.75 * yawn(t, at(2, 'tired') + 0.1, 0.5) : 0), eyes: Math.min(blink(t, i), 1 - 0.6 * tired), look: hit < 0 ? [Math.sin(t * 1.3 + i), 0.4] : [0, 1], glasses: i === 4, beard: i === 7, w: 0.95,
    });
  });
  const ring = (x, y) => [...Array(9)].map((_, i) => [x + 40 * Math.cos(-0.6 - i * 0.785), y + 46 * Math.sin(-0.6 - i * 0.785), 24]);
  const percent = [...ring(735, 322), [890, 262, 20], [892, 262, 20], [715, 525, 24], [717, 525, 14], [790, 500, 14], ...ring(868, 474)];
  // ---- 4: the baby
  const womb = at(2, 'babies'), night = at(2, 'up'), baby = (t) => person({ x: 415 + 0.6 * bob(t, 0), y: 790 + bob(t * 0.8, 1), k: 0.6, a: -0.16 + 0.04 * Math.sin(t * 1.7), hair: 'tuft', yawn: yawn(t, at(2, 'yawn') - 0.35, 1.3), eyes: smooth(night - 0.1, night + 0.1, t) * blink(t, 3), look: [0, -0.9] });
  const mum = [
    [1000, 230, 20], [930, 300, 18], [950, 385, 18], [1015, 370, 18], [1010, 295, 18], [920, 262, 19], [800, 236, 20], [700, 262, 20], [628, 330, 19], [612, 370, 18], [566, 412, 18], [566, 414, 18], [604, 424, 17], [596, 452, 16], [612, 470, 16], [600, 500, 17], [650, 532, 19], [700, 528, 18],
    [690, 580, 19], [600, 590, 20], [470, 560, 22], [300, 590, 24], [160, 710, 26], [100, 880, 26], [130, 1060, 25], [250, 1200, 24], [420, 1262, 23], [600, 1256, 22], [560, 1330, 20], [400, 1390, 20], [160, 1360, 20], [-70, 1300, 20],
  ];
  const back = [[860, 246, 15], [902, 310, 19], [908, 390, 20], [860, 470, 19], [830, 560, 20], [900, 690, 22], [930, 880, 22], [920, 1060, 22], [980, 1200, 22], [940, 1330, 20], [800, 1370, 19]];
  const cord = (t) => [[690, 1240, 13], [770, 1160, 13], [760, 1060, 13], [700, 1080, 13], [730, 1150, 13], [640, 1130, 13], [545, 1085 + bob(t, 2), 13]];
  const body = (t) => {
    const y = bob(t * 0.8, 1), kick = 26 * Math.max(0, Math.sin(t * 3.1));
    return [[505, 985 + y, 15], [600, 955 + y, 17], [680, 1030 + y, 19], [670, 1130 + y, 19], [580, 1190 + y, 19], [440, 1165 + y, 18], [330, 1080 + y - kick, 18], [290, 1085 + y - kick, 17], [300, 1125 + y - kick, 17], [385, 1190 + y - kick, 16], [330, 1215 + y - kick, 16], [325, 1217 + y - kick, 16], [440, 1212 + y - kick * 0.5, 16], [470, 1175 + y, 15], [440, 1100 + y, 13], [520, 1040 + y, 15], [440, 1055 + y, 16], [385, 1035 + y, 16], [350, 1050 + y, 15], [372, 1080 + y, 14], [440, 1078 + y, 14]];
  };
  // ---- 5: more air
  const mask = at(3, 'pure') - 0.25, breath = (t) => person({ x: 430, y: 745, k: 0.94, hair: 'curls', yawn: Math.max(yawn(t, at(3, 'more') - 0.3, 0.55), yawn(t, at(3, 'yawned') - 0.35, 1)), eyes: blink(t, 5), look: [0.9, 0.7], back: true, brow: smooth(mask, mask + 0.2, t) });
  const tank = [[1112, 1300, 20], [1040, 1330, 20], [960, 1322, 20], [840, 1326, 20], [786, 1300, 20], [780, 1080, 20], [800, 1000, 20], [880, 960, 19], [960, 1000, 20], [984, 1080, 20], [980, 1300, 20], [930, 1336, 18]];
  // ---- 6: the hot head, from the side
  const hot = at(4, 'hot') - 0.25, side = [
    [1112, 1290, 20], [980, 1330, 21], [850, 1270, 22], [800, 1130, 22], [850, 960, 23], [910, 780, 24], [880, 570, 25], [760, 430, 25], [570, 380, 25], [390, 420, 24], [290, 520, 23], [262, 640, 21], [240, 710, 20], [160, 830, 20], [150, 862, 19], [215, 880, 18], [222, 905, 16],
    [186, 940, 17], [188, 942, 17], [232, 966, 15], [196, 996, 17], [198, 998, 17], [226, 1040, 18], [214, 1100, 20], [290, 1160, 22], [430, 1150, 21], [500, 1180, 20], [510, 1300, 20], [470, 1450, 20], [480, 1600, 20], [540, 1735, 20],
  ];
  const brain = (g) => [[350, 610], [390, 500], [520, 450], [670, 470], [790, 560], [810, 680], [730, 750], [600, 740], [480, 730], [390, 700]].map(([x, y]) => [580 + (x - 580) * g, 600 + (y - 600) * g]);
  const folds = [[370, 620, 12], [430, 540, 16], [500, 600, 16], [450, 680, 15], [530, 700, 15], [580, 600, 16], [540, 500, 16], [640, 480, 16], [680, 570, 16], [620, 660, 16], [690, 710, 15], [760, 640, 16], [720, 560, 15], [780, 600, 10]];
  // ---- 7: the cold pack
  const cold = at(4, 'cold'), land = at(4, 'forehead') - 0.1, bagY = (t) => 250 * (smooth(land - 0.35, land, t) - 1) + 14 * Math.sin((t - land) * 26) * Math.exp(-(t - land) * 6) * (t > land);
  const cooled = (t) => person({ x: 560, y: 830, k: 0.92, hair: 'bald', yawn: smooth(cold - 0.2, cold + 0.2, t) * (1 - smooth(at(4, 'stopped') - 0.15, at(4, 'stopped') + 0.3, t)), smile: 1.6, eyes: blink(t, 2), look: [0, -0.9 * (1 - smooth(at(4, 'catching'), at(4, 'catching') + 0.3, t))], brow: 0.6 });
  // ---- 8: the camp
  const camp = at(5, 'contagious'), wake = at(5, 'wakes') - 0.1, trio = (t) => [0, 1, 2].map((i) => person({
    x: [205, 540, 875][i], y: [800, 660, 800][i] + 0.7 * bob(t, i), k: 0.5, a: (i - 1) * 0.05, hair: ['curls', 'long', 'hat'][i], beard: i === 2,
    yawn: yawn(t, camp - 0.35 + 0.5 * i, 0.55), eyes: smooth(wake + 0.2 * i, wake + 0.2 * i + 0.15, t), wide: smooth(wake + 0.2 * i, wake + 0.2 * i + 0.15, t) * 0.8, look: [Math.sin(t * 3 + i), 0], w: 0.95,
  }));
  // ---- 9: the lion
  const roar = at(5, 'lion'), looks = at(5, "somebody's"), beast = (t) => lion({ x: 540, y: 640, k: 0.86, t, from: 1.45, look: [Math.sin(t * 2), 0.9], yawn: yawn(t, at(5, 'looking') - 0.1, 0.6) });
  const heads = (t) => [0, 1, 2].map((i) => person({ x: 220 + 320 * i, y: 1235 + 30 * (1 - smooth(looks, looks + 0.2, t)), k: 0.3, hair: ['curls', 'long', 'hat'][i], wide: 1, look: i === 1 ? [0, -1] : [Math.sin(t * 4 + i) * 0.8, -0.8], smile: -0.8, w: 0.95 }));
  // ---- 10: who you catch it from
  const family = at(6, 'family') - 0.25, friend = at(6, 'friends') - 0.25, stranger = at(6, 'strangers') - 0.2;
  const podium = [[540, 230, 20], [800, 290, 20], [1010, 420, 20], [1046, 700, 20], [1040, 1000, 21], [1044, 1330, 22], [1042, 1332, 22], [1040, 1150, 22], [1040, 1148, 22], [722, 1152, 22], [720, 1150, 22], [722, 920, 23], [720, 918, 23], [362, 922, 23], [360, 920, 23], [362, 1036, 22], [360, 1038, 22], [44, 1040, 22], [42, 1042, 22], [46, 1330, 22], [44, 1332, 22], [-70, 1340, 20]];
  const mumK = (t) => person({ x: 470, y: 690, k: 0.52, hair: 'bun', yawn: yawn(t, family + 0.15, 1.1), eyes: blink(t, 1), w: 0.95 });
  const kid = (t) => person({ x: 655, y: 790, k: 0.32, hair: 'tuft', yawn: yawn(t, family + 0.4, 1), look: [-1, -0.6], w: 0.95 });
  const pal = (t) => person({ x: 200, y: 850, k: 0.42, hair: 'spikes', glasses: true, yawn: yawn(t, friend + 0.3, 0.8), look: [1, -0.3], w: 0.95 });
  const odd = (t, o = {}) => person({ x: 882, y: 978, k: 0.38, hair: 'hat', beard: true, look: [-1, -0.2 + 0.4 * Math.sin(t * 2)], smile: -0.4, eyes: 0.6 * blink(t, 4) + 0.2, yawn: 0.3 * yawn(t, stranger + 0.7, 0.3), w: 0.95, ...o });
  // ---- 11: the dog
  const guest = at(7, 'stranger') - 0.45, all = at(7, '29') - 0.1, back21 = at(7, '21') - 0.15, bark = at(7, 'yawned', 1) - 0.3;
  const rex = (t) => dog({ x: 400, y: 900, k: 0.84, yawn: yawn(t, bark, 1.6), look: 0.9 * smooth(guest, guest + 0.4, t), wag: Math.sin(t * 7) });
  const caller = (t) => odd(t, { x: 890, y: 690, k: 0.5, yawn: yawn(t, at(7, 'yawned') - 0.25, 1.2), eyes: 1, look: [-1, 0.6] });

  const scenes = [
    { name: 'hook', from: -2, dur: 1, cell: [0, 0], line: hookLine(false), over: hookOver, extra: [{ from: at(1, 'you') - 0.35, dur: 0.3, line: (t) => hookLine(true)(t).slice(-4) }] },
    {
      name: 'reader', from: at(1, 'you') - 0.12, dur: 1, cell: [1, 0],
      line: (t) => [[-70, 960, 17], [40, 1010, 19], [120, 1130, 20], [170, 1010, 20], [330, 940, 20], [470, 960, 18], ...reader(t).line, [640, 950, 18], [780, 930, 20], [900, 1000, 20], [930, 1130, 20], [860, 1180, 19], [810, 1100, 19], ...book, [830, 1200, 18], [900, 1330, 19], [1020, 1330, 19], [1110, 1250, 19]],
      under(c, t, p) { if (p > 0.55) { const u = smooth(0.7, 0.95, p); blob(c, book.map(([x, y]) => [mix(540, x, u), mix(1150, y, u)]), RED); } },
      over(c, t, p) {
        reader(t).draw(c, late(p));
        if (p < 0.9) return;
        text(c, 'ALL ABOUT', 540, 1130, 62, WHITE); text(c, 'YAWNING', 540, 1236, 104, WHITE);
        for (const s of [-1, 1]) for (const i of [0, 1, 2]) brush(c, [[540 + s * 300, 1120 + 44 * i, 20], [540 + s * 250, 1112 + 44 * i, 25], [540 + s * 226, 1118 + 44 * i, 16]], { dry: false });
      },
    },
    {
      name: 'crowd', from: thirty - 0.3, dur: 1.15, cell: [2, 0],
      line(t) {
        const f = ten(t), run = (a, b) => f.slice(a, b).flatMap((q) => q.line);
        return [[-70, 1250, 19], [-20, 900, 20], [40, 560, 22], [130, 380, 26], ...digit(3, 200, 255, 0.92, 40), [330, 560, 16], ...digit(0, 430, 252, 0.92, 40), [640, 210, 18], ...percent, [960, 560, 16], [1000, 610, 14], [600, 560, 12], [100, 600, 13], [130, 800, 13],
          ...run(0, 3), [960, 850, 13], [1050, 920, 14], [1030, 1090, 14], ...run(3, 7), [60, 1130, 13], [40, 1280, 14], [160, 1360, 14], ...run(7, 10), [940, 1400, 16], [820, 1480, 18], [620, 1540, 19], [560, 1640, 20], [1000, 1735, 20]];
      },
      over(c, t, p) {
        ten(t).forEach((f, i) => f.draw(c, smooth(0.55 + 0.035 * i, 0.72 + 0.035 * i, p)));
        const u = smooth(at(2, 'just'), at(2, 'just') + 0.3, t), [x, y] = [508, 985];
        if (u > 0) for (let i = 0; i < 3; i++) { const q = (t * 0.6 + i / 3) % 1; c.globalAlpha = u * smooth(0, 0.2, q) * (1 - smooth(0.75, 1, q)); const X = x + 32 * q + 8 * Math.sin(t * 4 + i), Y = y - 120 * q; dot(c, X, Y - 14 - 10 * q, 22 + 20 * q, undefined, PAPER); text(c, 'z', X, Y, 40 + 46 * q, RED); c.globalAlpha = 1; }
      },
    },
    {
      name: 'womb', from: womb - 0.62, dur: 0.85, cell: [2, 1], line: () => mum,
      extra: [{ from: womb - 0.2, dur: 0.4, line: () => back }, { from: womb + 0.05, dur: 0.35, line: cord }, { from: womb + 0.2, dur: 0.4, line: body }, { from: womb, dur: 0.5, line: (t) => baby(t).line.slice(1, -1) }],
      over(c, t) {
        baby(t).draw(c, smooth(womb + 0.3, womb + 0.6, t));
        brush(c, [[666, 372, 8], [694, 392, 17], [726, 376, 7]], { to: smooth(womb - 0.1, womb + 0.1, t), dry: false });
        const n = smooth(night - 0.15, night + 0.15, t);
        if (n > 0) {
          blob(c, [[250, 270], [170, 310], [150, 400], [210, 470], [300, 470], [230, 420], [212, 340]].map(([x, y]) => [230 + (x - 230) * n, 370 + (y - 370) * n]), WHITE);
          brush(c, [[250, 270, 9], [170, 310, 16], [150, 400, 18], [210, 470, 16], [300, 470, 8], [230, 420, 12], [212, 340, 12], [250, 270, 8]], { to: n, dry: false });
          for (const [i, [x, y]] of [[370, 330], [440, 440], [90, 540], [470, 260]].entries()) star(c, x, y, (15 + 6 * Math.sin(t * 5 + i * 2)) * n);
        }
      },
    },
    {
      name: 'air', from: at(3, 'do') - 0.12, dur: 0.85, cell: [1, 1],
      line: (t) => [...tank, [1000, 1500, 18], [700, 1530, 18], [560, 1400, 18], ...breath(t).line, [340, 1260, 18], [180, 1300, 20], [60, 1360, 20], [-70, 1290, 20]],
      under(c, t, p) { if (p > 0.4) { const u = smooth(0.4, 0.7, p); blob(c, [[786, 1300], [782, 1080], [800, 1004], [880, 964], [960, 1004], [982, 1080], [978, 1300], [880, 1322]].map(([x, y]) => [x, mix(1320, y, u)]), RED); } },
      over(c, t, p) {
        breath(t).draw(c, late(p));
        text(c, 'O', 860, 1200, 130 * late(p) + 1, WHITE); text(c, '2', 918, 1222, 76 * late(p) + 1, WHITE);
        brush(c, [[880, 960, 16], [880, 910, 18], [930, 896, 16]], { to: late(p), dry: false });
        // gulping air before the mask comes
        const gulp = smooth(at(3, 'more') - 0.2, at(3, 'more'), t) * (1 - smooth(mask - 0.2, mask, t));
        if (gulp > 0) for (let i = 0; i < 4; i++) { const q = (t * 1.6 + i / 4) % 1, x = mix(980, 600, q), y = mix(520 + 130 * i, 830, q); c.globalAlpha = gulp * Math.sin(q * Math.PI); brush(c, [[x + 120, y - 20, 5], [x + 60, y + 14, 14], [x, y, 6]], { dry: false }); c.globalAlpha = 1; }
        const m = smooth(mask - 0.1, mask + 0.2, t);
        if (m <= 0) return;
        const f = breath(t), J = f.chin[1] - 745 - 329, s = 1 + J / 300, dx = 420 * (1 - m), cup = [[-130, 8], [-150, 120], [-128, 230], [-50, 292], [50, 292], [128, 230], [150, 120], [130, 8], [0, -30]].map(([u, v]) => [430 + dx + u * s, 755 + (v - 10) * s + 10]);
        c.globalAlpha = 0.45; blob(c, cup, WHITE); c.globalAlpha = 1;
        brush(c, cup.map(([x, y]) => [x, y, 17]), { close: true, dry: false });
        const low = cup[4];
        brush(c, [[low[0] - 30, low[1], 24], [low[0] + 60, low[1] + 80, 22], [720, 1120 + 20 * Math.sin(t * 6), 22], [740, 960, 21], [840, 880, 20], [900, 896, 18]], { to: smooth(mask + 0.05, mask + 0.35, t) });
        for (const d of [-1, 1]) brush(c, [[430 + dx + d * 138 * s, 800, 10], [430 + d * 230, 740, 12]], { dry: false, to: smooth(mask + 0.2, mask + 0.35, t) });
      },
    },
    {
      name: 'hot', from: at(4, 'so') - 0.12, dur: 0.85, cell: [0, 1], line: () => side,
      under(c, t) { const g = smooth(at(4, 'brain') - 0.2, at(4, 'brain') + 0.15, t); if (g > 0) blob(c, brain(g * (1 + 0.035 * Math.sin(t * 11) * smooth(hot, hot + 0.2, t))), RED); },
      over(c, t, p) {
        brush(c, folds, { to: smooth(at(4, 'brain') - 0.1, at(4, 'brain') + 0.35, t), dry: false });
        brush(c, [[300, 716, 8], [340, 690, 20], [392, 706, 8]], { to: late(p), dry: false });
        brush(c, [[290, 790, 8], [330, 812, 20], [384, 792, 9]], { to: late(p), dry: false });
        brush(c, [[610, 850, 16], [660, 800, 18], [716, 850, 18], [690, 930, 17], [640, 940, 14], [650, 880, 11]], { to: late(p), dry: false });
        const h = smooth(hot, hot + 0.25, t);
        if (h <= 0) return;
        for (let i = 0; i < 4; i++) {
          const x = 400 + 125 * i, q = (t * 0.9 + i * 0.27) % 1, y = 355 - 120 * q;
          c.globalAlpha = h * Math.sin(q * Math.PI);
          brush(c, [[x, y, 7], [x + 26, y - 34, 17], [x - 14, y - 74, 17], [x + 16, y - 116, 6]], { dry: false, ink: RED });
          c.globalAlpha = 1;
        }
        for (let i = 0; i < 3; i++) { const q = (t * 0.8 + i / 3) % 1; drop(c, 300 - 60 * i - 70 * q, 560 + 60 * i + 260 * q * q, 17 * h * (1 - smooth(0.8, 1, q))); }
      },
    },
    {
      name: 'cold', from: at(4, 'something') - 0.4, dur: 0.9, cell: [0, 2],
      line: (t) => [[540, 235, 20], [350, 300, 20], [180, 420, 21], [100, 640, 22], [70, 900, 23], [90, 1130, 23], [220, 1230, 22], [420, 1270, 20], ...cooled(t).line, [680, 1270, 20], [860, 1240, 21], [980, 1330, 20], [1110, 1260, 20]],
      over(c, t, p) {
        cooled(t).draw(c, late(p));
        const y = bagY(t), u = smooth(cold - 0.35, cold - 0.05, t);
        if (u <= 0) return;
        const bag = [[330, 560], [350, 470], [470, 440], [640, 440], [770, 470], [800, 560], [720, 640], [560, 662], [400, 640]].map(([a, b]) => [a, b + y]);
        blob(c, bag, WHITE);
        brush(c, bag.map(([a, b]) => [a, b, 22]), { close: true, to: u });
        for (const [a, b] of [[450, 540], [570, 570], [680, 530]]) brush(c, [[a - 34, b + y - 24, 10], [a + 30, b + y - 30, 11], [a + 36, b + y + 24, 11], [a - 28, b + y + 30, 11], [a - 34, b + y - 22, 10]], { dry: false, to: u });
        brush(c, [[540, 442 + y, 20], [500, 380 + y, 18], [560, 400 + y, 18], [620, 370 + y, 18], [580, 442 + y, 18]], { to: u, dry: false });
        // the hand that holds it
        for (const i of [0, 1, 2]) brush(c, [[180 + 30 * i, 430 + 34 * i, 20], [300, 480 + 40 * i + y * 0.3, 24], [372, 490 + 40 * i + y, 18]], { to: smooth(land - 0.1, land + 0.1, t), dry: false });
        for (let i = 0; i < 9; i++) { const q = (t * 0.45 + i * 0.37) % 1; flake(c, 120 + ((i * 397) % 860), 520 + 700 * q, 20 * smooth(land, land + 0.2, t) * Math.sin(q * Math.PI), t + i); }
      },
    },
    {
      name: 'camp', from: at(5, 'but') - 0.12, dur: 0.95, cell: [1, 2],
      line(t) {
        const f = trio(t);
        return [[-70, 1260, 20], [20, 1270, 20], [50, 1120, 20], [100, 1040, 19], [170, 1030, 17], ...f[0].line, [250, 1030, 17], [330, 1060, 18], [350, 1000, 18], [420, 900, 18], [500, 886, 17], ...f[1].line, [590, 886, 17], [670, 910, 18], [730, 1010, 18], [750, 1060, 18], [830, 1030, 17], ...f[2].line, [920, 1030, 17], [1000, 1050, 19], [1040, 1140, 20], [1050, 1280, 20], [1110, 1270, 20]];
      },
      over(c, t, p) {
        trio(t).forEach((f, i) => f.draw(c, smooth(0.45 + 0.12 * i, 0.75 + 0.12 * i, p)));
        const u = late(p), F = (n, s) => [[-120, 0], [-100, -120], [-50, -90], [-20, -250 - 40 * Math.sin(t * 9 + n)], [40, -130], [80, -180 - 30 * Math.sin(t * 11 + n)], [118, -60], [110, 10], [0, 26]].map(([x, y]) => [540 + x * s * u, 1310 + y * s * u]);
        if (u > 0) { blob(c, F(0, 1), RED); blob(c, F(2, 0.55), WHITE); brush(c, F(0, 1).map(([x, y]) => [x, y, 14]), { close: true, dry: false, to: u }); }
        for (const s of [-1, 1]) brush(c, [[540 - 150 * s, 1346, 16], [540, 1322, 28], [540 + 150 * s, 1300, 18]], { to: u });
        for (let i = 0; i < 5; i++) { const q = (t * 0.7 + i / 5) % 1; dot(c, 540 + 90 * Math.sin(i * 3 + t * 2) * q, 1090 - 150 * q, 7 * (1 - q) * u, undefined, RED); }
        for (const [i, [x, y]] of [[150, 320], [330, 420], [760, 340], [960, 440], [540, 290]].entries()) star(c, x, y, (15 + 6 * Math.sin(t * 4 + i * 2)) * u);
      },
    },
    {
      name: 'lion', from: roar - 0.62, dur: 0.8, cell: [2, 2],
      line(t) { const h = heads(t); return [[-70, 1270, 20], [20, 1340, 18], [120, 1390, 13], ...h[0].line, [330, 1410, 13], [440, 1400, 13], ...h[1].line, [650, 1410, 13], [760, 1400, 13], ...h[2].line, [960, 1400, 14], [1050, 1300, 17], [1056, 1100, 19], [900, 1080, 20], [640, 1060, 20], ...beast(t).line]; },
      extra: [{ from: at(6, 'who') - 0.3, dur: 0.3, line: (t) => [beast(t).line.at(-1), [300, 1060, 19], [60, 1100, 20], [30, 1400, 20], [180, 1580, 20], [540, 1735, 20]] }],
      under(c, t, p) { if (p > 0.6) { const l = beast(t).line, u = smooth(0.7, 1, p); blob(c, l.map(([x, y]) => [mix(540, x, u), mix(640, y, u)]), RED); blob(c, [...Array(12)].map((_, i) => [540 + 250 * u * Math.cos((i / 12) * TAU), 640 + 262 * u * Math.sin((i / 12) * TAU)]), PAPER); } },
      over(c, t, p) {
        beast(t).draw(c, late(p));
        heads(t).forEach((f) => f.draw(c, smooth(0.4, 0.7, p)));
        for (let i = 0; i < 13; i++) { const x = 40 + 84 * i, s = 14 * Math.sin(t * 2.2 + i), h = 70 + ((i * 53) % 60); if (Math.abs(x - 540) > 330) brush(c, [[x, 1060, 18], [x + s * 0.4, 1060 - h * 0.6, 14], [x + s, 1060 - h * 1.5, 3]], { to: late(p), dry: false }); }
      },
    },
    {
      name: 'podium', from: at(6, 'who') - 0.05, dur: 1, cell: [2, 3], line: () => podium,
      extra: [
        { from: family - 0.2, dur: 0.4, line: (t) => [[400, 918, 14], ...mumK(t).line, [530, 914, 14]] }, { from: family, dur: 0.4, line: (t) => [[610, 916, 11], ...kid(t).line, [704, 914, 11]] },
        { from: friend - 0.2, dur: 0.4, line: (t) => [[110, 1036, 14], ...pal(t).line, [290, 1034, 14]] }, { from: stranger - 0.2, dur: 0.4, line: (t) => [[800, 1148, 14], ...odd(t).line, [964, 1146, 14]] },
      ],
      over(c, t) {
        const q = smooth(at(6, 'who'), at(6, 'who') + 0.35, t) * (1 - smooth(family - 0.1, family + 0.1, t));
        if (q > 0) { brush(c, [[430, 560], [450, 440], [560, 390], [670, 450], [660, 570], [560, 650], [548, 740]].map(([x, y]) => [x, y + 8 * Math.sin(t * 5), 46]), { ink: RED, to: q }); dot(c, 548, 830 + 8 * Math.sin(t * 5), 30 * q, undefined, RED); }
        mumK(t).draw(c, smooth(family, family + 0.35, t)); kid(t).draw(c, smooth(family + 0.2, family + 0.5, t)); pal(t).draw(c, smooth(friend, friend + 0.35, t)); odd(t).draw(c, smooth(stranger, stranger + 0.35, t));
        for (const [d, x, y, k, a] of [[1, 490, 990, 0.8, family], [2, 130, 1100, 0.64, friend], [3, 818, 1206, 0.38, stranger]]) brush(c, digit(d, x, y, k, 40), { ink: RED, to: smooth(a, a + 0.35, t) });
      },
    },
    {
      name: 'dog', from: at(7, 'and') - 0.15, dur: 0.9, cell: [1, 3],
      line: (t) => [[1112, 1340, 20], [1000, 1400, 21], [820, 1390, 21], ...rex(t).line, [60, 1440, 20], [20, 1600, 20], [200, 1720, 20], [80, 1760, 20], [-70, 1720, 20]],
      extra: [
        { from: guest, dur: 0.45, line: (t) => [[1090, 1160, 18], [1040, 1000, 18], [960, 930, 17], ...caller(t).line, [790, 940, 17], [760, 1040, 18], [780, 1180, 18]] },
        { from: all, dur: 0.4, line: () => [...digit(2, 500, 262, 0.62, 34), ...digit(9, 640, 262, 0.62, 34)] },
        { from: back21, dur: 0.4, ink: RED, line: () => [...digit(2, 180, 262, 0.62, 40), ...digit(1, 320, 262, 0.62, 40)] },
        { from: back21 + 0.35, dur: 0.15, line: () => [[476, 250, 12], [440, 460, 18]] },
      ],
      over(c, t, p) { rex(t).draw(c, late(p)); caller(t).draw(c, smooth(guest + 0.2, guest + 0.5, t)); },
    },
    { name: 'again', from: at(8, 'this') - 0.18, dur: 0.85, cell: [0, 3], line: hookLine(false), over: hookOver },
  ];

  function star(c, x, y, r) { if (r > 1) for (let i = 0; i < 2; i++) { const a = i * 1.57 + 0.2; brush(c, [[x - r * Math.cos(a), y - r * Math.sin(a), 4], [x, y, 9], [x + r * Math.cos(a), y + r * Math.sin(a), 4]], { dry: false }); } }
  function flake(c, x, y, r, t) { if (r > 2) for (let i = 0; i < 3; i++) { const a = i * 1.047 + t * 0.6; brush(c, [[x - r * Math.cos(a), y - r * Math.sin(a), 6], [x + r * Math.cos(a), y + r * Math.sin(a), 6]], { dry: false, ink: WHITE }); } }
  function drop(c, x, y, r) { if (r > 1) { blob(c, [[x, y - r * 2], [x + r, y], [x, y + r], [x - r, y]], WHITE); brush(c, [[x, y - r * 2, 5], [x + r, y, 7], [x, y + r, 8], [x - r, y, 7]], { close: true, dry: false }); } }

  // ---- the camera: each move goes from wherever it is to a place on the wall
  const spot = (n, dx = 0, dy = 0, z = 1) => [n[0] * CELL[0] + 540 + dx, n[1] * CELL[1] + 960 + dy, z];
  const cell = Object.fromEntries(scenes.map((s) => [s.name, s])), far = at(8, 'so') - 0.15, near = at(8, 'this') - 0.12;
  const go = (name, dx, dy, z, dur = 0.62) => ({ at: cell[name].from, dur, to: spot(cell[name].cell, dx, dy, z) });
  const moves = [
    go('reader'), go('crowd'),
    { at: at(2, 'so') - 0.1, dur: 0.7, to: spot([2, 0], -123, 0, 2.3) },
    go('womb', 0, 0, 1, 0.75), go('air'), go('hot'), go('cold', 0, 0, 1, 0.7), go('camp'), go('lion'), go('podium', 0, 0, 1, 0.75),
    { at: family - 0.1, dur: 0.5, to: spot([2, 3], 10, 25, 1.32) }, { at: friend - 0.1, dur: 0.45, to: spot([2, 3], -170, 40, 1.3) }, { at: stranger - 0.05, dur: 0.5, to: spot([2, 3], 180, 90, 1.3) },
    go('dog'),
    { at: far, dur: 0.6, to: [CELL[0] + 540, 1.5 * CELL[1] + 960, 0.292] },
    { at: near, dur: 0.7, to: spot([0, 3]) },
  ];
  const camera = (t) => {
    let p = spot([0, 0]);
    for (const m of moves) {
      const u = smooth(m.at, m.at + m.dur, t);
      if (u > 0) p = [mix(p[0], m.to[0], u), mix(p[1], m.to[1], u), Math.exp(mix(Math.log(p[2]), Math.log(m.to[2]), u))];
    }
    const w = (n) => Math.sin((TAU * n * t) / D);
    return [p[0] + (9 * w(9)) / p[2], p[1] + (7 * w(13)) / p[2], p[2] * (1 + 0.012 * w(11))];
  };
  // the crowd's tired face is not on the caption's row: zooming in puts it in the middle of the frame
  moves[2].to[1] = 952 - 0.02 * 960;

  const gone = at(1, 'you') - 0.2;
  return wall({
    W, H, words, scenes, camera,
    title: { rows: ['Why do you yawn', 'when they do?'], shown: (t) => (t < D / 2 ? 1 - smooth(gone, gone + 0.3, t) : smooth(D - 0.75, D - 0.2, t)) },
    labels: [
      [at(1, 'yawned'), at(2, 'so') - 0.1, 'after 5 minutes of reading (Provine)'],
      [at(4, 'people'), at(5, 'but') - 0.1, 'caught a yawn: warm pack 41%, cold pack 9%'],
      [at(7, 'of'), far - 0.05, 'Biology Letters, 2008'],
    ],
  });
}
