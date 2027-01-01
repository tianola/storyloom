// "Why was this tower fixed in secret?", the first Ground Zero video: Citicorp Center, New York, 1978.
// Every time comes from the word it belongs to. Orange is only for what fails, or could.
import { clock, film, ramp, pop, camera, LINE, HOT, BLUE } from '/tools/styles/blueprint/blueprint.js';
import { tower, roof, LEG, EAVE, sparks, wind, person, mini, digits } from '/tools/styles/blueprint/cast.js';
import { mix, clamp, noise, curve, TAU } from '/tools/styles/lib.js';

const blink = (t, n = 0) => ((t * 0.31 + n * 0.37) % 1 < 0.04 ? 0 : 1);
const talk = (t, a, b) => (t > a && t < b ? clamp(0.5 + 1.1 * noise(t * 7, 3)) : 0);
const WARN = 'rgba(255,122,47,.28)', GLASS = 'rgba(232,243,255,.12)', DARK = '#08296b';

export function build(W, H, words, D) {
  const at = clock(words);

  // ---- 1 and 20: the tower from the street, welders' light at its joints. t runs through 0 when the video starts again.
  const street = (t) => { const a = 0.62 + 0.05 * t; return camera({ eye: [8.6 * Math.sin(a), 0.5, 8.6 * Math.cos(a)], look: [0, 5.0, 0], F: 1290, cx: 540, cy: 1110 }); };
  const ground = (p, P, n = 7) => { for (let i = -n; i <= n; i++) { p.line([P([i, 0, -n]), P([i, 0, 2.2])], { w: 2, a: 0.28 }); if (i < 3) p.line([P([-n, 0, i]), P([n, 0, i])], { w: 2, a: 0.28 }); } };
  const opening = (again) => (p, t) => {
    if (again) t -= D;
    const P = street(t);
    ground(p, P);
    tower(p, P, { skin: 0.13 });
    [[0, 2], [1, 3], [0, 5], [1, 1], [0, 3], [1, 5]].forEach(([f, i], n) => {
      const on = clamp(1.5 * Math.sin(t * 2.2 + n * 2.1) + 0.9), y = mix(LEG, EAVE, i / 6), [x, z] = f ? [1, 0] : [0, 1], q = P([x, y, z]);
      sparks(p, q[0], q[1], t + n * 3.3, { k: 0.0062 * q[2], n: 11, on });
    });
  };

  // ---- 2: the welder at a joint
  const weld = at(1, 'welding');
  const welder = (p, t) => {
    p.place({ x: 540, y: 950, k: 1.02 + 0.05 * (t - weld), a: -0.02 }, () => {
      // the brace and the plate that goes over its joint
      p.line([[1130, 560], [610, 1390]], { w: 9 }); p.line([[1010, 480], [480, 1330]], { w: 9 });
      p.line([[905, 655], [1030, 733], [745, 1190], [620, 1112]], { w: 11, close: true, fill: BLUE });
      for (let i = 0; i < 4; i++) for (const s of [0, 1]) { const q = i / 3.4 + 0.06; p.ring(mix(922, 642, q) + 62 * s, mix(700, 1110, q) + 38 * s, 13, 13, { w: 6, n: 8 }); }
    });
    const jit = [5 * noise(t * 9, 1), 4 * noise(t * 9, 4)], tip = [640 + jit[0], 1060 + 46 * Math.sin(t * 2.2) + jit[1]];
    person(p, 300, 800, 1.28, { hat: 'mask', look: [1, 0.3], a: 0.14 });
    p.line([[150, 1330], [330, 1290], [470, 1180]], { w: 46, ink: LINE }); p.line([[150, 1330], [330, 1290], [470, 1180]], { w: 28, ink: BLUE });
    p.ring(480, 1172, 46, 40, { w: 9, fill: BLUE, n: 12 });
    p.line([[500, 1160], [560, 1090], tip], { w: 12 });
    sparks(p, tip[0], tip[1], t, { k: 1.5, n: 26 });
  };

  // ---- 3: the tower among its neighbours, at night
  const TOWN = [[-4.6, 1.5, 1.3, 4.2], [-3.4, -2.6, 1.2, 6.6], [3.6, -2.8, 1.3, 5.4], [4.6, 1.2, 1.2, 3.4], [-1.6, 4.4, 1.1, 2.2], [2.2, 4.6, 1.2, 2.9], [0.5, -5, 1.5, 7.6], [-6.8, -3.2, 1.3, 4.8], [6.9, -3.6, 1.4, 6.9], [-5.9, 4.2, 1.2, 2.6], [6, 4.4, 1.1, 2.3]];
  const block = (p, P, x, z, r, h, o = {}) => {
    const q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [x + a * r, z + b * r]), low = q.map(([a, b]) => P([a, 0, b])), high = q.map(([a, b]) => P([a, h, b])), w = o.w ?? 4;
    p.line(high, { w, close: true, fill: BLUE });
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4, n = [[0, -1], [1, 0], [0, 1], [-1, 0]][i]; if ((P.eye[0] - x - n[0] * r) * n[0] + (P.eye[2] - z - n[1] * r) * n[1] <= 0) continue; p.line([low[i], low[j], high[j], high[i]], { w, close: true, fill: BLUE, a: o.a ?? 0.8 }); for (let k = 1; k < 4; k++) p.line([P([mix(q[i][0], q[j][0], k / 4), 0, mix(q[i][1], q[j][1], k / 4)]), P([mix(q[i][0], q[j][0], k / 4), h * 0.96, mix(q[i][1], q[j][1], k / 4)])], { w: 1.6, a: 0.35 }); }
  };
  const night = at(1, 'every');
  const skyline = (p, t) => {
    const a = 0.5 + 0.09 * (t - 2), P = camera({ eye: [17 * Math.sin(a), 8.6, 17 * Math.cos(a)], look: [0, 4.9, 0], F: 1520, cx: 540, cy: 1065 });
    const far = [...TOWN].sort((u, v) => Math.hypot(P.eye[0] - v[0], P.eye[2] - v[1]) - Math.hypot(P.eye[0] - u[0], P.eye[2] - u[1])), m = pop(t, night - 0.1, 0.35);
    p.place({ x: 250, y: 640, k: m }, () => p.line([...Array(15)].map((_, i) => { const q = -1.1 + i * 0.27; return [250 + 78 * Math.cos(q + 1.9), 640 + 78 * Math.sin(q + 1.9)]; }).concat([...Array(9)].map((_, i) => { const q = 2.68 - i * 0.44; return [278 + 62 * Math.cos(q + 1.9), 626 + 62 * Math.sin(q + 1.9)]; })), { w: 7, close: true, fill: GLASS }));
    for (let i = 0; i < 9; i++) { const X = [120, 400, 340, 760, 900, 830, 980, 690, 130][i], Y = [520, 560, 760, 540, 690, 830, 560, 690, 850][i], r = (11 + 4 * Math.sin(t * 5 + i * 2)) * m; p.line([[X - r, Y], [X + r, Y]], { w: 4 }); p.line([[X, Y - r], [X, Y + r]], { w: 4 }); }
    for (const [x, z, r, h] of far.filter(([x, z]) => x * P.eye[0] + z * P.eye[2] < 0)) block(p, P, x, z, r, h);
    tower(p, P, { skin: 0.3, back: 0 });
    for (const [x, z, r, h] of far.filter(([x, z]) => x * P.eye[0] + z * P.eye[2] >= 0)) block(p, P, x, z, r, h);
    for (let i = 0; i < 5; i++) { const q = P(i % 2 ? [1, mix(LEG, EAVE, (i + 1) / 6), 0] : [0, mix(LEG, EAVE, (i + 1) / 6), 1]); sparks(p, q[0], q[1], t + i, { k: 0.62, n: 10, on: clamp(1.4 * Math.sin(t * 3 + i * 1.9) + 0.9) }); }
  };

  // ---- 4: the engineer and his sums
  const figured = at(2, 'figured'), sums = (p, t) => {
    const u = ramp(t, figured - 0.1, figured + 0.25);
    person(p, 540, 830, 1.5, { glasses: true, tie: true, brow: mix(-0.2, 1.3, u), look: [mix(0.3 * Math.sin(t * 3), 0, u), mix(0.9, 0, u)], mouth: 0.75 * u, blink: blink(t, 1) });
    if (u > 0) for (const s of [-1, 1]) { const q = (t * 1.2 + (s > 0 ? 0.5 : 0)) % 1; p.curve([[540 + s * 172, 690 + 130 * q], [540 + s * 186, 722 + 130 * q], [540 + s * 172, 738 + 130 * q], [540 + s * 158, 722 + 130 * q]], { w: 5, close: true, n: 4, a: u * (1 - q) }); }
    // the board he is leaning on, with the tower on it
    p.line([[70, 1330], [1010, 1330], [1110, 1800], [-30, 1800]], { w: 10, close: true, fill: BLUE });
    p.place({ x: 540, y: 1580, a: 1.35, k: 1 }, () => { p.box(470, 1300, 130, 560, { w: 6 }); for (let i = 0; i < 6; i++) p.line([[470, 1310 + i * 88], [535, 1390 + i * 88], [600, 1310 + i * 88]], { w: 6, ink: u > 0.4 ? HOT : LINE }); });
    const pen = [770 + 26 * Math.sin(t * 9) * (1 - u), 1400 + 10 * Math.cos(t * 13) * (1 - u) - 60 * u];
    p.line([[925, 1230], [880, 1340], pen], { w: 12 }); p.ring(pen[0], pen[1], 40, 34, { w: 9, fill: BLUE, n: 12 }); p.line([[pen[0] - 12, pen[1] - 50], [pen[0] - 52, pen[1] + 62]], { w: 9 });
    for (let i = 0; i < 3; i++) p.text(['40% MORE', '?', '!!'][i], [150, 300, 880][i], [620, 800, 640][i], { face: 'stencil', size: [70, 110, 120][i], ink: HOT, a: i === 1 ? 1 - u : u });
  };

  // ---- 5: a storm pushes it over
  const knock = at(2, 'knock'), over = (p, t) => {
    const a = 0.28 * ramp(t, knock - 0.15, knock + 0.55) + 0.012 * Math.sin(t * 9), P = camera({ eye: [3.2, 4.6, 19], look: [0, 5.2, 0], F: 1690, cx: 560, cy: 960 }), c = Math.cos(a), s = Math.sin(a);
    ground(p, P, 6);
    tower(p, P, { skin: 0.02, back: 0.1, w: 1.1, a: 0.3, bend: ([x, y, z]) => (y < 0.01 ? [x, y, z] : [1 + (x - 1) * c + y * s, y * c - (x - 1) * s, z]), hot: (f, i) => a > 0.06 && i < 4, legs: a > 0.08 ? HOT : LINE });
    wind(p, 330, 760, 0.04, t, { n: 6, gap: 104, len: 250, run: 330, w: 8, speed: 2.1 });
  };

  // ---- 6: three floors in section, people at work
  const floors = (p, t) => {
    const a = 0.02 * Math.sin(t * 3.2), typing = (i) => 0.25 + 0.16 * Math.sin(t * 15 + i * 2);
    p.place({ x: 540, y: 950, k: 1 + 0.03 * (t - 8), a }, () => {
      p.line([[110, 470], [970, 470], [970, 1420], [110, 1420]], { w: 11, close: true, fill: GLASS });
      for (const y of [770, 1080, 1390]) { p.line([[110, y], [970, y]], { w: 9 }); p.line([[110, y + 18], [970, y + 18]], { w: 4 }); }
      p.line([[110, 480], [540, 1400], [970, 480]], { w: 16, a: 0.45 });
      const desk = (x, y, s) => { p.line([[x - 90, y - 88], [x + 90, y - 88]], { w: 9 }); for (const q of [-80, 80]) p.line([[x + q, y - 88], [x + q, y]], { w: 6 }); p.box(x - 34 + 20 * s, y - 158, 76, 60, { w: 7, fill: BLUE }); };
      desk(400, 770, 1); mini(p, 268, 768, 0.84, { sit: 1, arm: typing(0) });
      desk(700, 770, -1); mini(p, 834, 768, 0.84, { sit: 1, arm: typing(1), face: -1 });
      mini(p, 250 + 60 * ((t * 1.3) % 6), 1078, 0.84, { step: t * 8 });
      desk(700, 1080, -1); mini(p, 834, 1078, 0.84, { sit: 1, arm: typing(2), face: -1 });
      p.box(180, 1235, 84, 154, { w: 7, fill: BLUE }); p.ring(222, 1222, 36, 24, { w: 7, n: 12 });
      mini(p, 350, 1388, 0.84, { arm: 0.9 + 0.2 * Math.sin(t * 3), face: -1 }); mini(p, 470, 1388, 0.84, { face: -1, arm: 0.2 });
      desk(740, 1390, -1); mini(p, 874, 1388, 0.84, { sit: 1, arm: typing(3), face: -1 });
    });
  };

  // ---- 7: the block from above, with the church on its corner
  const church = at(3, 'church') - 0.25;
  const plan = (p, t) => {
    const u = pop(t, church, 0.4), P = camera({ eye: [5.4, 9.2, 7.6], look: [0, 0.3, 0.2], F: 1560, cx: 540, cy: 930 }), flat = (pts, o) => p.line(pts.map(([x, z]) => P([x, o.y ?? 0, z])), o);
    flat([[-3, -3], [3, -3], [3, 3], [-3, 3]], { w: 7, close: true, fill: GLASS });
    flat([[-1.9, -2.6], [1.9, -2.6], [1.9, 1.2], [-1.9, 1.2]], { w: 7, close: true, dash: [26, 18], y: 1.9 });
    for (const [x, z] of [[-1.9, -2.6], [1.9, -2.6], [1.9, 1.2], [-1.9, 1.2]]) {
      const bad = x < 0 && z > 0, k = 0.22;
      for (const [a, b] of [[-k, -k], [k, -k], [k, k], [-k, k]]) p.line([P([x + a, 0, z + b]), P([x + a, 1.9, z + b])], { w: 7, ink: bad && u > 0.5 ? HOT : LINE });
      for (const y of [0, 1.9]) flat([[x - k, z - k], [x + k, z - k], [x + k, z + k], [x - k, z + k]], { w: 5, close: true, y, ink: bad && u > 0.5 ? HOT : LINE });
    }
    if (u > 0) { // the church, dropped on the corner where a leg should stand
      const cx = -1.75, cz = 1.35, k = 1.05 * Math.min(1, u), drop = 2.2 * (1 - Math.min(1, u)), q = (x, y, z) => P([cx + x * k, y * k + drop, cz + z * k]), b = 0.95, o = { w: 8, close: true, fill: BLUE };
      p.line([q(b, 0, -b), q(b, 1.1, -b), q(b, 1.9, 0), q(b, 1.1, b), q(b, 0, b)], o);
      p.line([q(-b, 0, b), q(-b, 1.1, b), q(b, 1.1, b), q(b, 0, b)], o);
      p.line([q(-b, 1.1, b), q(-b, 1.9, 0), q(b, 1.9, 0), q(b, 1.1, b)], o);
      p.line([q(b, 0, -0.26), q(b, 0.62, -0.26), q(b, 0.82, 0), q(b, 0.62, 0.26), q(b, 0, 0.26)], { w: 6 });
      for (const x of [-0.5, 0, 0.5]) p.line([q(x - 0.14, 0.25, b), q(x - 0.14, 0.8, b), q(x + 0.14, 0.8, b), q(x + 0.14, 0.25, b)], { w: 5, close: true });
      p.line([q(b, 1.9, 0), q(b, 3.0, 0)], { w: 9 }); p.line([q(b, 2.65, -0.28), q(b, 2.65, 0.28)], { w: 9 });
    }
  };

  // ---- 8: the legs walk from the corners to the middle
  const middle = at(3, 'middle'), base = (p, t) => {
    const a = 0.66 - 0.12 * (t - 13), P = camera({ eye: [7.4 * Math.sin(a), 1.0, 7.4 * Math.cos(a)], look: [0, 1.75, 0], F: 1500, cx: 540, cy: 1010 }), u = ramp(t, at(3, 'went', 2) - 0.05, middle + 0.1);
    ground(p, P, 5);
    tower(p, P, { corner: 1, floors: 12, w: 0.62, skin: 0.13, top: 4.3, legW: 0, legs: LINE });
    tower(p, P, { corner: 1 - u, floors: 0, braces: 0, w: 1, skin: 0, top: LEG + 0.01, legs: LINE, core: false, back: 0.3, legW: 1.5 });
    if (u > 0.95) for (const [x, z] of [[1, 1], [-1, 1], [1, -1]]) { const q = P([x, LEG, z]), b = P([x, 0, z]), v = ramp(t, middle + 0.1, middle + 0.35); p.line([q, b], { w: 5, dash: [18, 16], a: 0.9, ink: HOT, to: v }); }
    const g = pop(t, church - 9, 0.1) && u > 0.9; if (g) { const q = P([0, LEG * 0.5, 1]); p.place({ x: q[0], y: q[1] + 180, k: 0.5 }, () => mini(p, q[0] - 240, q[1] + 180, 1, { step: t * 6 })); }
  };

  // ---- 9: the floor plan in the wind: flat, then on the corner
  const turnTo = at(4, 'corner'), winds = (p, t) => {
    const u = ramp(t, at(4, 'hits') - 0.1, turnTo + 0.1), d = mix(0, -Math.PI / 4, u), cx = 560, cy = 960, r = 300;
    p.place({ x: cx, y: cy, k: 1, dx: 12 * Math.sin(t * 7) * u + 14 }, () => {
      p.box(cx - r, cy - r, 2 * r, 2 * r, { w: 10, fill: GLASS });
      for (let i = -3; i <= 3; i++) { p.line([[cx - r, cy + i * 84], [cx + r, cy + i * 84]], { w: 1.8, a: 0.4 }); p.line([[cx + i * 84, cy - r], [cx + i * 84, cy + r]], { w: 1.8, a: 0.4 }); }
      p.box(cx - 62, cy - 62, 124, 124, { w: 7, fill: BLUE }); p.line([[cx - 62, cy - 62], [cx + 62, cy + 62]], { w: 4 }); p.line([[cx + 62, cy - 62], [cx - 62, cy + 62]], { w: 4 });
      for (const [x, y] of [[0, -r], [r, 0], [0, r], [-r, 0]]) p.box(cx + x - 34, cy + y - 34, 68, 68, { w: 9, fill: BLUE });
      // the sides that take it
      p.line([[cx - r - 3, cy - r], [cx - r - 3, cy - 36]], { w: 20, ink: u > 0.5 ? HOT : LINE }); p.line([[cx - r - 3, cy + 36], [cx - r - 3, cy + r]], { w: 20, ink: u > 0.5 ? HOT : LINE });
      if (u > 0) { p.line([[cx - r, cy + r + 3], [cx - 36, cy + r + 3]], { w: 20, ink: HOT, to: u }); p.line([[cx + 36, cy + r + 3], [cx + r, cy + r + 3]], { w: 20, ink: HOT, to: ramp(u, 0.5, 1) }); }
    });
    const back = mix(r, r * 1.414, u) + 30;
    wind(p, cx - back * Math.cos(d) - 20 * Math.cos(d), cy - back * Math.sin(d) - 20 * Math.sin(d), d, t, { n: 5, gap: mix(120, 88, u), len: 120, run: 250, w: 9, speed: 2 });
    p.text('FROM ABOVE', cx + r, cy - r - 62, { align: 'right', size: 46 });
  };

  // ---- 10: one tier of braces under load
  const strain = at(4, 'braces'), brace = (p, t) => {
    const s = 7 * Math.sin(t * 41) * ramp(t, strain, strain + 0.3), L = (a, b, o) => p.line([a, b], o);
    for (const y of [520, 1380]) { p.box(90, y - 20, 900, 40, { w: 8, fill: BLUE }); }
    for (const x of [110, 970]) p.box(x - 24, 500, 48, 900, { w: 8, fill: BLUE });
    p.box(512, 500, 56, 900, { w: 8, fill: BLUE });
    for (let i = 1; i < 7; i++) L([134, 520 + i * 123], [946, 520 + i * 123], { w: 3, a: 0.5 });
    for (const q of [-1, 1]) { const A = [540 + q * 410, 545], B = [540 + q * 20 + s, 1360], n = [26, 13 * q]; p.line([[A[0] - n[0], A[1] - n[1]], [B[0] - n[0], B[1] - n[1]], [B[0] + n[0], B[1] + n[1]], [A[0] + n[0], A[1] + n[1]]], { w: 11, ink: HOT, close: true, fill: BLUE }); const M = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2]; p.ring(M[0], M[1], 78 + 5 * Math.sin(t * 12), undefined, { w: 7, a: ramp(t, strain + 0.1, strain + 0.3), ink: HOT }); }
  };

  // ---- 11: the joint, bolted and then welded
  const bolted = at(4, 'bolted'), welded = at(4, 'welded'), joint = (p, t) => {
    const u = ramp(t, welded - 0.25, welded + 0.1), g = 16 * (1 - u) * (0.7 + 0.3 * Math.sin(t * 30)), run = ramp(t, welded - 0.1, welded + 0.65);
    p.place({ x: 540, y: 930, k: 1, a: -0.3 }, () => {
      for (const s of [-1, 1]) {
        const x = s < 0 ? -140 : 540 + g, l = 680 - g, y = 800;
        p.box(x, y, l, 260, { w: 11, fill: BLUE }); p.line([[x, y + 46], [x + l, y + 46]], { w: 6 }); p.line([[x, y + 214], [x + l, y + 214]], { w: 6 });
      }
      if (u < 1) p.line([[540, 790], [540 + 8, 850], [540 - 4, 930], [540 + 10, 1010], [540, 1070]], { w: 10, ink: HOT, a: 1 - u });
      p.place({ x: 540, y: 930, k: 1 }, () => p.line([[300, 826], [780, 826], [780, 1034], [300, 1034]], { w: 10, close: true, fill: u > 0.3 ? 'rgba(232,243,255,.2)' : BLUE }));
      for (let i = 0; i < 4; i++) for (const y of [880, 980]) { const x = 352 + i * 125 + (i > 1 ? g : -g) * 0.6, r = 27; p.ring(x, y, r, r, { n: 6, turn: t * 0 + i, w: 8, ink: u > 0.5 ? LINE : HOT, fill: BLUE }); p.ring(x, y, 11, 11, { n: 8, w: 5, ink: u > 0.5 ? LINE : HOT }); }
      if (u > 0) { const edge = [[300, 826], [780, 826], [780, 1034], [300, 1034], [300, 826]]; p.line(edge, { w: 26, to: run }); let far = run * 1376, q = edge[0]; for (let i = 1; i < 5; i++) { const d = Math.hypot(edge[i][0] - edge[i - 1][0], edge[i][1] - edge[i - 1][1]); if (far <= d) { q = [mix(edge[i - 1][0], edge[i][0], far / d), mix(edge[i - 1][1], edge[i][1], far / d)]; break; } far -= d; q = edge[i]; } const [X, Y] = p.at(q), m = p.m; p.m = [1, 0, 0, 1, 0, 0]; sparks(p, X, Y, t, { k: 1.1, n: 20, on: run < 1 ? 1 : 0 }); p.m = m; }
    });
    p.text(u > 0.5 ? 'WELDED' : 'BOLTED', 130, 620, { face: 'stencil', size: 130, ink: u > 0.5 ? LINE : HOT });
  };

  // ---- 12: the storm
  const storm = (p, t) => {
    const puff = curve([[170, 860], [110, 740], [200, 620], [330, 630], [420, 500], [600, 480], [710, 590], [850, 580], [960, 700], [900, 850], [760, 880], [540, 890], [320, 885]].map(([x, y], i) => [x + 8 * Math.sin(t * 3 + i), y + 8 * Math.cos(t * 2.6 + i * 2)]), 5, true);
    for (let i = 0; i < 26; i++) { const q = (t * 1.9 + i * 0.377) % 1, x = 170 + ((i * 167) % 760) - 90 * q, y = 900 + 620 * q; p.line([[x, y], [x - 16, y + 84]], { w: 6, a: Math.sin(q * Math.PI) }); }
    const f = Math.floor(t * 5) % 2; p.line([[560, 870], [470, 1060], [570, 1050], [450, 1330]].map(([x, y]) => [x + 130 * f, y]), { w: 16, ink: HOT });
    p.line(puff, { w: 11, close: true, fill: BLUE });
    p.curve([[300, 740], [380, 690], [450, 740], [430, 790]], { w: 8 }); p.curve([[600, 720], [690, 660], [770, 720], [740, 780]], { w: 8 });
  };

  // ---- 13: the block on the roof that steadies the tower, until the power goes
  const out = at(5, 'out') + 0.1, damper = (p, t) => {
    const u = ramp(t, out - 0.05, out + 0.25), x = 540 + 120 * Math.sin(3.4 * Math.min(t, out + 0.15)), ink = u > 0.5 ? HOT : LINE;
    p.line([[60, 1380], [60, 880], [1020, 470], [1020, 1380]], { w: 11, close: true, fill: GLASS });
    p.line([[60, 1300], [1020, 1300]], { w: 9 }); for (let i = 0; i < 16; i++) p.line([[66 + i * 60, 1378], [110 + i * 60, 1304]], { w: 3, a: 0.6 });
    for (const s of [-1, 1]) { const e = s < 0 ? 72 : 1008, b = x + s * 220, n = 9, pts = [[e, 1130]]; for (let i = 1; i < n * 2; i++) pts.push([mix(e, b, i / (n * 2)), 1130 + (i % 2 ? -34 : 34)]); pts.push([b, 1130]); p.line(pts, { w: 8, ink }); }
    p.line([[x - 220, 980], [x + 220, 980], [x + 220, 1270], [x - 220, 1270]], { w: 12, close: true, ink, fill: BLUE });
    p.line([[x - 220, 1284], [x + 220, 1284]], { w: 5, ink, a: 1 - u });
    p.text('410', x, 1120, { face: 'stencil', size: 150, align: 'center', ink }); p.text('TONS', x, 1215, { face: 'stencil', size: 84, align: 'center', ink });
    // the lamp goes out with the power
    p.line([[760, 585], [760, 690]], { w: 6 }); p.ring(760, 735, 46, 46, { w: 8, fill: u > 0.5 ? DARK : 'rgba(232,243,255,.85)' });
    if (u < 0.5) for (let i = 0; i < 8; i++) { const a = i * 0.785; p.line([[760 + 64 * Math.cos(a), 735 + 64 * Math.sin(a)], [760 + 92 * Math.cos(a), 735 + 92 * Math.sin(a)]], { w: 6 }); }
    else { p.line([[715, 690], [805, 780]], { w: 10, ink: HOT }); p.line([[805, 690], [715, 780]], { w: 10, ink: HOT }); }
  };

  // ---- 14: sixteen years
  const sixteen = at(5, 'sixteen'), years = (p, t) => {
    digits(p, '16', 540, 510, 2.9 + 0.05 * (t - sixteen), { ink: HOT, w: 13 });
    for (let i = 0; i < 16; i++) {
      const x = 145 + (i % 8) * 100, y = 1130 + 110 * Math.floor(i / 8), on = ramp(t, sixteen - 0.1 + i * 0.045, sixteen + 0.05 + i * 0.045), last = i === 15;
      p.box(x, y, 84, 88, { w: 6, ink: last && on > 0.5 ? HOT : LINE, fill: last && on > 0.5 ? WARN : BLUE });
      if (last) { if (on > 0) { p.line([[x + 52, y + 12], [x + 26, y + 48], [x + 52, y + 46], [x + 30, y + 78]], { w: 8, ink: HOT, to: on }); } } else if (on > 0) p.line([[x + 18, y + 46], [x + 36, y + 66], [x + 68, y + 24]], { w: 7, to: on });
    }
  };

  // ---- 15: the people who were not told
  const crowd = (p, t) => {
    const up = ramp(t, at(6, 'how'), at(6, 'bad') + 0.1);
    [[250, 760, 0.86, 'hair', 0], [830, 760, 0.86, 'bald', 1], [540, 700, 0.92, 'bun', 2], [330, 1060, 1.04, 'bald', 3], [770, 1060, 1.04, 'hair', 4]].forEach(([x, y, k, hat, i]) => person(p, x, y + 6 * Math.sin(t * 2 + i), k, { hat, glasses: i === 1 || i === 3, tie: i === 1 || i === 3, look: [mix(0.8 * Math.sin(t * 1.7 + i * 2), 0.25 * Math.sin(t * 3 + i), up), mix(0.2, -0.9, up)], brow: up, blink: blink(t, i), smile: 0.3 - up, mouth: i === 2 || i === 4 ? 0.35 * up : 0 }));
  };

  // ---- 16: what the bank told the papers
  const danger = at(6, 'danger'), release = (p, t) => {
    p.place({ x: 540, y: 940, a: -0.035 + 0.01 * Math.sin(t * 1.4), k: 1 }, () => {
      p.box(170, 480, 740, 940, { w: 10, fill: '#e8f3ff' });
      p.text('CITIBANK', 230, 590, { face: 'stencil', size: 74, ink: '#0f4cb5' }); p.text('AUGUST 8, 1978', 850, 586, { size: 38, ink: '#0f4cb5', align: 'right' });
      p.line([[230, 618], [850, 618]], { w: 6, ink: LINE });
      const ink = '#0f4cb5';
      ['The engineers “have assured us', 'that there is no danger.”'].forEach((s, i) => p.text(s, 230, 700 + 56 * i, { size: 46, ink }));
      for (let i = 0; i < 9; i++) p.items.push({ kind: 'fill', p: [[230, 830 + i * 62], [[850, 820, 846, 600, 850, 800, 838, 850, 520][i], 830 + i * 62], [[850, 820, 846, 600, 850, 800, 838, 850, 520][i], 840 + i * 62], [230, 840 + i * 62]].map((q) => p.at(q)), fill: '#9db8e6', a: 1 });
      const u = pop(t, danger - 0.05, 0.24);
      if (u > 0) p.place({ x: 560, y: 1060, k: 1.9 - 0.9 * u, a: -0.16 }, () => { p.box(250, 960, 620, 190, { w: 15, ink: HOT, fill: 'rgba(232,243,255,.86)' }); p.text('NO DANGER', 560, 1102, { face: 'stencil', size: 136, ink: HOT, align: 'center' }); });
    });
  };

  // ---- 17: eight at night to four in the morning
  const eight = at(6, 'eight'), four = at(6, 'four'), shift = (p, t) => {
    const h = mix(8, 16, ramp(t, eight + 0.15, four + 0.1)), cx = 540, cy = 790, r = 318, hand = (q, l, w, o = {}) => p.line([[cx - 30 * Math.sin(q), cy + 30 * Math.cos(q)], [cx + l * Math.sin(q), cy - l * Math.cos(q)]], { w, ...o });
    p.ring(cx, cy, r, r, { w: 13, n: 40, fill: GLASS });
    for (let i = 0; i < 12; i++) { const a = (i * TAU) / 12; p.line([[cx + (r - 20) * Math.sin(a), cy - (r - 20) * Math.cos(a)], [cx + (r - (i % 3 ? 48 : 64)) * Math.sin(a), cy - (r - (i % 3 ? 48 : 64)) * Math.cos(a)]], { w: i % 3 ? 7 : 12 }); }
    p.text('8', cx - 232, cy + 172, { face: 'stencil', size: 120, align: 'center', ink: h < 9 ? HOT : LINE }); p.text('4', cx + 232, cy + 172, { face: 'stencil', size: 120, align: 'center', ink: h > 15.3 ? HOT : LINE });
    if (h > 8.05) { const a0 = (8 / 12) * TAU - Math.PI / 2; p.line([...Array(20)].map((_, i) => { const a = a0 + ((h - 8) / 12) * TAU * (i / 19); return [cx + 210 * Math.cos(a), cy + 210 * Math.sin(a)]; }), { w: 12, ink: HOT }); }
    hand((h / 12) * TAU, 170, 20); hand(h * TAU, 270, 11); p.ring(cx, cy, 16, 16, { w: 10, n: 10 });
    const go = ramp(t, at(6, 'welders') - 0.3, eight), leave = ramp(t, at(6, 'left') - 0.1, four + 0.5);
    for (let i = 0; i < 3; i++) { const x = leave > 0 ? mix(360 + i * 190, 1220 + i * 190, leave) : mix(-420 + i * 190, 360 + i * 190, go); mini(p, x, 1372, 0.74, { step: go < 1 || leave > 0 ? t * 9 + i : 0, hat: true, box: i % 2 === 0, arm: 0 }); }
    p.line([[40, 1380], [1040, 1380]], { w: 7 });
  };

  // ---- 18: the hurricane comes up the coast and turns away
  const COAST = [[-70, 1290], [60, 1235], [170, 1190], [262, 1152], [318, 1110], [300, 1050], [318, 980], [372, 905], [402, 850], [420, 905], [452, 840], [500, 770], [548, 708], [590, 652], [606, 600], [700, 566], [806, 538], [800, 560], [690, 606], [640, 628], [720, 560], [800, 520], [880, 500], [902, 452], [950, 470], [966, 432], [916, 410], [940, 330], [1000, 250], [1150, 180]];
  const away = at(7, 'turned'), turnBack = (t) => ramp(t, away - 0.2, away + 0.9), NY = [600, 628], coast = (p, t) => {
    const u = ramp(t, at(7, 'hurricane') - 0.4, away - 0.1), v = turnBack(t), x = mix(mix(610, 700, u), 1010, v), y = mix(mix(1090, 900, u), 900, v), spin = -t * 3.1;
    p.line([[-70, 1290], ...COAST, [1150, -60], [-70, -60]], { w: 0, close: true, fill: 'rgba(232,243,255,.17)' }); p.line(COAST, { w: 9 });
    for (let i = 0; i < 6; i++) p.line([[40 + i * 84, 1560 + i * 40], [160 + i * 84, 1520 + i * 40]], { w: 3, a: 0.3 });
    const pulse = (t * 1.4) % 1; p.ring(NY[0], NY[1], 14, 14, { w: 12, n: 10 }); p.ring(NY[0], NY[1], 20 + 46 * pulse, undefined, { w: 5, a: 1 - pulse });
    p.text('NEW YORK', NY[0] - 46, NY[1] - 22, { face: 'stencil', size: 66, align: 'right' });
    // where it was going, and where it went
    if (v < 1) p.arrow([x - 8, y - 190], [mix(x, NY[0], 0.72), mix(y, NY[1], 0.78)], { w: 8, ink: HOT, dash: [24, 18], a: (1 - v) * u });
    for (let arm = 0; arm < 4; arm++) p.line([...Array(15)].map((_, i) => { const q = i / 14, a = spin + arm * 1.571 + q * 3.2, r = 34 + 150 * q ** 1.1; return [x + r * Math.cos(a), y + r * Math.sin(a)]; }), { w: 15, ink: HOT });
    p.ring(x, y, 30, 30, { w: 10, ink: HOT, n: 14, fill: BLUE });
    p.text('ELLA', x, y + 238, { face: 'stencil', size: 60, ink: HOT, align: 'center' });
  };

  // ---- 19: seventeen years, and the magazine
  const seventeen = at(8, 'seventeen'), print = (p, t) => {
    const y = 1978 + Math.round(17 * ramp(t, seventeen - 0.2, at(8, 'years')));
    p.box(150, 480, 780, 920, { w: 10, fill: GLASS }); p.line([[186, 480], [186, 1400]], { w: 5 });
    digits(p, String(y), 556, 540, 1.28, { w: 9, hatch: false });
    p.line([[220, 800], [890, 800]], { w: 7 });
    const P = camera({ eye: [9, 2, 14], look: [0, 5.5, 0], F: 690, cx: 400, cy: 1110 }), u = ramp(t, at(8, 'out'), seventeen + 0.3);
    tower(p, P, { floors: 10, w: 1.3, skin: 0.14, back: 0 });
    for (let i = 0; i < 8; i++) p.line([[590, 880 + i * 62], [[880, 850, 872, 720, 880, 860, 884, 760][i], 880 + i * 62]], { w: 9, to: clamp(u * 9 - i) });
  };

  // ---- 20: the model in the wind tunnel
  const check = (p, t) => {
    const a = (t - 38) * 0.9, P = camera({ eye: [15 * Math.sin(0.4 + a), 7, 15 * Math.cos(0.4 + a)], look: [0, 5.6, 0], F: 1010, cx: 700, cy: 900 });
    p.ring(700, 1310, 230, 60, { w: 9, n: 26, fill: GLASS }); p.ring(700, 1338, 230, 60, { w: 5, n: 15, from: 0, span: Math.PI });
    tower(p, P, { floors: 12, skin: 0.16, w: 1.2, back: 0.1 });
    wind(p, 560, 860, 0, t, { n: 7, gap: 104, len: 210, run: 260, w: 6, speed: 1.7, a: 0.9 });
    person(p, 285, 1000, 1.02, { glasses: true, hat: 'bun', look: [1, -0.3], blink: blink(t, 2), brow: 0.4 + 0.3 * Math.sin(t * 3), body: true });
    p.box(330, 1230, 230, 160, { w: 9, fill: BLUE }); for (let i = 0; i < 4; i++) p.line([[355, 1262 + i * 33], [355 + 170 * clamp((t - 38.3 - i * 0.25) / 0.4), 1262 + i * 33]], { w: 8 });
  };

  // ---- 21: standing, with the same wind on its corner
  const fine = at(8, 'fine'), stands = (p, t) => {
    const P = camera({ eye: [9, 3.2, 13], look: [0, 5.4, 0], F: 1390, cx: 590, cy: 985 });
    ground(p, P, 6); tower(p, P, { skin: 0.2 });
    wind(p, 420, 860, 0.03, t, { n: 6, gap: 110, len: 210, run: 330, w: 7, speed: 1.9 });
    p.line([[760, 700], [826, 790], [960, 590]], { w: 26, to: ramp(t, fine, fine + 0.3) });
  };

  // ---- 22: somebody's bedroom, and a noise above it
  const noiseAt = at(9, 'noise') - 0.1, bed = (p, t) => {
    const u = ramp(t, noiseAt, noiseAt + 0.2), knock2 = Math.abs(Math.sin(t * 13)) * u;
    p.box(90, 470, 900, 920, { w: 12, fill: GLASS }); p.line([[90, 850], [990, 850]], { w: 12 }); p.line([[90, 880], [990, 880]], { w: 6 });
    for (let i = 0; i < 15; i++) p.line([[96 + i * 60, 878], [126 + i * 60, 852]], { w: 3, a: 0.6 });
    // upstairs
    mini(p, 430, 846, 0.98, { hat: true, arm: 0.1 + 0.2 * Math.sin(t * 7) }); p.line([[505, 708], [560, 790], [590, 838]], { w: 10 });
    sparks(p, 600, 838, t, { k: 1.0, n: 20, down: 0.4 }); p.box(690, 760, 150, 86, { w: 8, fill: BLUE }); p.line([[735, 760], [735, 736], [795, 736], [795, 760]], { w: 7 });
    for (let i = 0; i < 3; i++) { const r = 60 + 46 * i; p.ring(600, 884, r, r * 0.6, { from: 0.5, span: 2.1, n: 9, w: 7, a: u * (0.4 + 0.6 * Math.abs(Math.sin(t * 13 - i))) }); }
    // downstairs
    p.line([[150, 1080], [150, 1385]], { w: 13 }); p.line([[920, 1230], [920, 1385]], { w: 13 }); p.line([[150, 1310], [920, 1310]], { w: 10 });
    p.curve([[170, 1290], [190, 1200], [320, 1180], [390, 1230], [380, 1300]], { w: 9, fill: BLUE, close: true });
    person(p, 300, 1150, 0.72, { hat: 'hair', body: false, look: [0.5 * u, mix(0.2, -1, u)], blink: u > 0.3 ? 1 : 0, brow: 1.4 * u, mouth: 0.3 * u, a: -0.16 + 0.03 * knock2 });
    p.curve([[350, 1305], [370, 1225], [500, 1200], [640, 1175], [800, 1200], [900, 1235], [915, 1305]], { w: 10, fill: BLUE });
    for (const x of [470, 620, 770]) p.curve([[x, 1210 - 14], [x + 24, 1260], [x + 10, 1304]], { w: 5 });
    p.box(700, 960, 190, 150, { w: 8, fill: DARK }); p.line([[795, 960], [795, 1110]], { w: 5 }); p.ring(748, 1012, 17, 17, { w: 6, n: 10 });
  };

  const S = (name, whole, draw, dur) => ({ name, whole, draw, dur });
  return film(W, H, words, [
    S('tower', -1, opening(false)),
    S('welder', weld + 0.12, welder, 0.5),
    S('skyline', at(1, 'skyscraper') + 0.1, skyline),
    S('engineer', at(2, 'engineer') + 0.05, sums),
    S('over', at(2, 'storm') + 0.15, over, 0.55),
    S('floors', at(2, 'people') + 0.15, floors),
    S('plan', at(3, 'wrong'), plan),
    S('legs', at(3, 'legs') + 0.05, base),
    S('wind', at(4, 'fine'), winds),
    S('brace', at(4, 'braces') + 0.05, brace, 0.5),
    S('joint', bolted + 0.1, joint, 0.45),
    S('storm', at(5, 'storm') + 0.05, storm),
    S('damper', at(5, 'power'), damper, 0.5),
    S('sixteen', sixteen + 0.05, years),
    S('people', at(6, 'people') - 0.1, crowd),
    S('release', at(6, 'said') - 0.1, release),
    S('clock', at(6, 'welders') + 0.15, shift, 0.5),
    S('coast', at(7, 'hurricane'), coast),
    S('print', at(8, 'out') + 0.1, print),
    S('tunnel', at(8, 'engineers') + 0.1, check),
    S('fine', at(8, 'might\'ve') + 0.2, stands),
    S('bed', at(9, 'what\'s'), bed),
    S('again', D - 0.03, opening(true), 0.66),
  ], {
    title: { rows: ['WHY WAS THIS TOWER', 'FIXED IN SECRET?'], size: 120, shown: (t) => (t < 1 ? 1 : t > D - 0.5 ? ramp(t, D - 0.45, D - 0.05) : 1 - ramp(t, 3.3, 3.6)) },
    labels: [
      [at(2, 'engineer'), at(2, 'storm') - 0.3, 'Citicorp Center, New York, 1978'],
      [at(3, 'church'), at(3, 'legs') - 0.4, 'St. Peter’s Church, on the same block'],
      [at(5, 'power'), at(5, 'sixteen') - 0.5, 'Roof damper, works on electricity'],
      [at(5, 'sixteen'), at(5, 'so') + 0.4, 'The engineer’s own estimate'],
      [at(6, 'said'), danger + 0.5, 'The bank’s press release'],
      [at(7, 'hurricane'), away + 0.5, 'Hurricane Ella, September 1, 1978'],
      [seventeen, at(8, 'later') + 0.3, 'The New Yorker, May 1995'],
      [at(8, 'engineers') + 0.1, at(8, 'again') + 0.3, 'NIST wind study, 2019'],
    ],
  });
}
