// "Why can't you hear an owl?", the first Creature Mechanics video. One owl, taken apart: what makes its wing quiet, what the
// quiet is for, and where it stops working. Every time comes from the word it belongs to.
import { clock, film, track, ramp, pop, ground, look, cut, sweep, engrave, round, oval, disc, sprite, put, once, pin, rattle, rings, letter, dots, BOARD, DEEP, CUT, DIM, FAINT, AMBER } from '/tools/styles/engrave/engrave.js';
import { feather, wing, foot, strike, head, flyer, sitter, branch, coatPigeon, mouse, fish, headBack, bed, dish, barn, rain } from '/tools/styles/engrave/cast.js';
import { noise, clamp, mix, curve, path, TAU } from '/tools/styles/lib.js';

const beat = (t, rate, top = 0.95, low = -0.75) => mix(low, top, 0.5 + 0.5 * Math.sin(t * rate)); // one wing beat, up and down
const blink = (t, ...at) => Math.max(0, ...at.map((a) => 1 - Math.abs(t - a) / 0.09));

export function build(W, H, words, T) {
  const at = clock(words);

  const grass = (c, t) => {for (let i = 0; i < 30; i++) sweep(c, [[i * 38 - 10, 1420], [i * 38 + 6 * Math.sin(t * 2 + i), 1330 - 30 * noise(i, 1)], [i * 38 + 22 + 12 * Math.sin(t * 2 + i), 1236 - 60 * noise(i, 4)]], 13, FAINT); };

  // 1 and 20: it comes straight at you. t runs through 0 when the video starts again.
  const opening = (again) => () => (c, t) => {
    if (again) t -= T;
    const near = ramp(t, 0.3, at(1, 'head')), k = mix(0.86, 1.16, near) + 0.02 * Math.min(0, t), tag = again ? 0 : pop(t, at(1, 'three') - 0.05) * 1;
    ground(c, t + 50, { flow: -60 });
    look(c, [540, 960, 1 + 0.01 * t]);
    flyer(c, 540, 905 + 30 * near + 10 * Math.sin(t * 5 + 1.2), k, { lift: 0.55 + 0.33 * Math.sin(t * 5), feet: near * 0.8, look: [0, 0.5], lid: blink(t, 1.3) });
    put(c, headBack(), 540, 1560, { k: 0.86 });
    if (tag > 0) { const x = 905; cut(c, [[x - 46, 1206], [x, 1206], [x + 46, 1206]], 12, AMBER); cut(c, [[x - 46, 1566], [x, 1566], [x + 46, 1566]], 12, AMBER); dots(c, [[x, 1222], [x, 1552]], 8); letter(c, '3 ft', x - 4, 1352, 92, AMBER, { k: tag }); }
    if (again || t < at(2, 'what')) { const q = again ? pop(t, -1.0, 0.26) : 1; letter(c, 'Why can’t you', 540, 226, 128, CUT, { k: q }); letter(c, 'hear an owl?', 540, 360, 134, AMBER, { k: again ? pop(t, -0.86, 0.26) : 1 }); }
  };

  // 2: every other bird
  const loud = () => (c, t) => {
    const l = at(2, 'loud'), m = 0.55 + 0.45 * pop(t, l), s = 7 * m;
    ground(c, t, { flow: 60 });
    look(c, [540 + s * noise(t * 17, 1), 960 + s * noise(t * 17, 5), 1]);
    for (const q of [-1, 1]) { rattle(c, 540 + q * 120, 820, 250, q > 0 ? -1.35 : Math.PI + 1.35, q > 0 ? -0.1 : Math.PI + 0.1, t, { n: 4, gap: 62, w: 16 * m, speed: 4.6 }); rattle(c, 540 + q * 120, 930, 330, q > 0 ? 0.25 : Math.PI - 0.25, q > 0 ? 0.95 : Math.PI - 0.95, t, { n: 3, gap: 60, w: 13 * m, speed: 4.6 }); }
    flyer(c, 540, 960 - 30 * Math.sin(t * 17), 0.94, { kind: 'pigeon', lift: beat(t, 17), look: [Math.sin(t * 4), 0], lid: blink(t, l + 0.5) });
    letter(c, 'FLAP', 250, 330, 150 * (0.9 + 0.1 * Math.sin(t * 17)), AMBER, { a: -0.14, k: pop(t, l - 0.02) }); letter(c, 'FLAP', 800, 400, 150 * (0.9 - 0.1 * Math.sin(t * 17)), AMBER, { a: 0.12, k: pop(t, l + 0.2) });
  };

  // 3: two of its feathers, rubbing
  const rub = () => {
    const A = sprite(1180, 420, 40, 210, (g) => feather(g, 1100, 300, { step: 15, ink: CUT })), B = sprite(1180, 420, 40, 210, (g) => feather(g, 1100, 300, { step: 15, ink: DIM, lead: 1 }));
    return (c, t) => {
      const s = Math.sin(t * 11), hit = Math.abs(Math.cos(t * 11));
      ground(c, t, { flow: 40 });
      put(c, B, -30 + 46 * s, 1180 + 20 * s, { a: -0.62 });
      put(c, A, 60 - 46 * s, 560 - 20 * s, { a: 0.44 });
      for (let i = 0; i < 26; i++) { const a = (i / 26) * TAU, r = 120 + 50 * noise(i, Math.floor(t * 12)), q = r + 70 + 130 * hit * (0.5 + 0.5 * noise(i, Math.floor(t * 12) + 7)), x = 560, y = 790; cut(c, [[x + r * Math.cos(a), y + r * Math.sin(a) * 0.8], [x + (r + q) * 0.5 * Math.cos(a + 0.06), y + (r + q) * 0.4 * Math.sin(a + 0.06)], [x + q * Math.cos(a), y + q * Math.sin(a) * 0.8]], 15, AMBER); }
      letter(c, 'krrsh', 560 + 8 * s, 300, 150, AMBER, { a: -0.05 });
    };
  };

  // 4: the rain jacket
  const jacket = () => (c, t) => {
    const s = t * 7.5;
    ground(c, t, { flow: 20 });
    engrave(c, [[-60, 1196], [1140, 1196], [1140, 1960], [-60, 1960]], (x, y) => 0.5 - (y - 1196) / 620 + 0.12 * noise(x / 90 + t * 5.4, y / 20), { a: 0, gap: 15, ink: FAINT });
    rattle(c, 440, 900, 330, 2.5, 3.9, t, { n: 3, gap: 50, w: 15, speed: 5 }); rattle(c, 640, 960, 330, -0.35, 0.6, t, { n: 3, gap: 50, w: 15, speed: 5 });
    coatPigeon(c, 530, 850, 1.38, s, 0.55 + 0.42 * Math.sin(s * 2));
    letter(c, 'swish', 290, 330, 128, AMBER, { a: -0.1, k: 0.9 + 0.12 * Math.sin(s * 2) }); letter(c, 'swish', 780, 410, 128, AMBER, { a: 0.08, k: 0.9 - 0.12 * Math.sin(s * 2) });
  };

  // 5: the owl, sitting there
  const perch = () => (c, t) => {
    const a = at(3, 'got');
    ground(c, t, { flow: 14 });
    look(c, [540, 960, 1 + 0.02 * (t - a)]);
    put(c, branch(), 540, 1276, { k: 1 });
    sitter(c, 540, 680, 1.24, { bob: 3 * Math.sin(t * 3), tilt: 0.34 * ramp(t, a - 0.25, a + 0.1), lid: blink(t, a - 0.2, a + 0.45), look: [0.6 * Math.sin(t * 1.4), 0] });
    letter(c, 'barn owl', 540, 300, 104, CUT);
  };

  // 6: velvet
  const velvet = () => {
    const F = sprite(1700, 900, 60, 450, (g) => feather(g, 1560, 780, { step: 26, bars: 2.5 }), 1);
    return (c, t) => {
      const v = at(3, 'velvet'), u = ramp(t, v - 0.3, v + 0.25), R = (x) => Math.sin(x / 130 - t * 6);
      ground(c, t, { flow: 14, air: 0.5 });
      look(c, [540, 960, 1 + 0.03 * (t - v)]);
      pin(c, 190, 1430, 1, -1.0, () => {
        put(c, F);
        for (let i = 0; i < 1500; i++) { // the nap: soft hairs standing on the vane, bent by something that strokes it
          const x = 110 + ((i * 193.7) % 1400), s = i % 2 ? 1 : -1, y = s * (22 + ((i * 71.3) % (s < 0 ? 245 : 455)) * Math.sqrt(1 - ((x + 40) / 1560) ** 7) * Math.min(1, (x / 1560) * 4)), l = (46 + 16 * noise(i, 3)) * u, b = 18 * R(x);
          if (l > 3) cut(c, [[x, y], [x + 7 + b * 0.4, y - l * 0.5], [x + 20 + b, y - l]], 6, AMBER);
        }
      });
      letter(c, 'velvet', 560, 320, 150, AMBER, { k: pop(t, v - 0.02) });
    };
  };

  // 7: the comb on the front of the wing
  const comb = () => (c, t) => {
    const a = at(3, 'comb'), u = ramp(t, a - 0.1, a + 0.35), z = track([0, 0, [540, 960, 1, 0]], [a + 0.55, 0.6, [690, 760, 1.5, 0.06]])(t);
    ground(c, t, { flow: 40 });
    c.save(); look(c, z);
    pin(c, 90, 1190, 1.34, 0.05 * Math.sin(t * 2.4), () => {
      wing(c, 0.62, 'owl');
    });
    c.restore();
    letter(c, 'the comb', 470, 300, 140, AMBER, { k: pop(t, a - 0.02) });
  };

  // 8: what it does to the air
  const air = () => (c, t) => {
    const a = at(4, 'chops'), no = at(4, 'whoosh'), go = ramp(t, a - 0.1, a + 0.95), X = 350, drift = t * 420;
    ground(c, t, { flow: 0, air: 0.4 });
    look(c, [540, 960, 1.02]);
    for (let j = 0; j < 7; j++) { // thick, curling air comes in from the right
      const y = 500 + j * 118;
      for (let i = 0; i < 5; i++) { const x = 1240 - ((drift + i * 210 + j * 77) % 1050); if (x < X + 70) continue; const q = clamp((x - X - 70) / 90); sweep(c, [[x + 150, y + 10], [x + 70, y - 34], [x, y - 8], [x - 24, y + 34], [x + 22, y + 46], [x + 36, y + 14]], 19 * q, CUT); }
      for (let n = 0; n < 5; n++) { const Y = y - 46 + n * 22; for (let i = 0; i < 4; i++) { const x = X - 40 - ((drift * 1.1 + i * 160 + n * 53 + j * 31) % 640); cut(c, [[x, Y], [x - 50, Y + 3 * Math.sin(x / 40)], [x - 104, Y]], 4.4, DIM); } }
    }
    engrave(c, curve([[X - 34, 380], [X + 12, 420], [X + 26, 800], [X + 8, 1290], [X - 40, 1330], [X - 74, 860]], 8, true), (x) => 0.35 + (x - X + 70) / 130, { a: 1.5, gap: 12 });
    for (let i = 0; i < 42; i++) { const y = 400 + i * 22, w = 5 * Math.sin(t * 15 + i * 0.7); sweep(c, [[X + 10, y], [X + 62, y - 12 + w * 0.4], [X + 112, y - 40 + w]], 15, AMBER); }
    // the word goes through the comb and comes out in slices
    c.font = '900 138px Vollkorn';
    const wide = c.measureText('WHOOSH').width, x0 = mix(1160, X + 96, ramp(t, at(4, "what's") + 0.1, at(4, 'for') + 0.1)) - (wide + 260) * go, Y = 890, gone = 1 - ramp(t, a + 0.75, a + 1.25);
    if (gone > 0) {
      c.save(); c.beginPath(); c.rect(X + 62, 300, 900, 1100); c.clip(); letter(c, 'WHOOSH', x0, Y, 138, CUT, { align: 'left', halo: 0.16 }); c.restore();
      for (let n = 0; n < 13; n++) { const y = Y - 112 + n * 10, k = 70 * go * noise(n, 4), h = 10 * (1 - 0.6 * go); c.save(); c.beginPath(); c.rect(-200, y + (n - 6) * 9 * go, X + 190, h); c.clip(); c.globalAlpha = gone; c.fillStyle = DIM; c.textAlign = 'left'; c.fillText('WHOOSH', x0 - 60 * go + k, Y + (n - 6) * 9 * go); c.restore(); }
    }
    letter(c, 'shh', 190, 340, 130, CUT, { k: pop(t, no - 0.1) });
  };

  // 9: the mouse that hears nothing
  const snack = () => (c, t) => {
    const m = at(5, 'maybe'), u = ramp(t, at(5, 'mouse') - 0.5, m + 0.4), k = mix(0.3, 0.84, u);
    ground(c, t, { flow: 20 });
    flyer(c, 540, mix(470, 560, u), k, { lift: 0.5 + 0.28 * Math.sin(t * 4.5), feet: u, look: [0, 1] });
    const f = c.createLinearGradient(0, 700, 0, 1180); f.addColorStop(0, `rgba(7,21,17,${0.6 - 0.5 * u})`); f.addColorStop(1, 'rgba(7,21,17,0)'); c.fillStyle = f; c.fillRect(0, 0, 1080, 1180);
    grass(c, t);
    mouse(c, 540, 1160, 1.02, { t, ears: [0.16 * Math.sin(t * 5), -0.16 * Math.sin(t * 4 + 1)], look: [Math.sin(t * 2), 0] });
  };

  // 10: and the owl that has to hear it
  const listen = () => (c, t) => {
    const a = at(5, 'hear', 2);
    ground(c, t, { flow: 0 });
    look(c, [540, 960, 1 + 0.025 * (t - a)]);
    rings(c, 540, 1235, 150, 880, t, { n: 5, a0: -Math.PI * 0.8, a1: -Math.PI * 0.2, w: 13, speed: 2.6 });
    pin(c, 540, 590, 2.05, 0.1 * Math.sin(t * 1.6), () => head(c, { look: [0, 1], lid: blink(t, a + 0.1) }));
    mouse(c, 540, 1270, 0.5, { t, ears: [0.1, -0.1] });
    letter(c, 'crunch', 800, 1180, 84, AMBER, { a: 0.1, k: 0.92 + 0.1 * Math.sin(t * 16) }); letter(c, 'crunch', 272, 1130, 84, AMBER, { a: -0.12, k: 0.92 - 0.1 * Math.sin(t * 16) });
  };

  // 11: caught, and then the light goes
  const grab = () => (c, t) => {
    const g = at(5, 'catch') + 0.1, off = ramp(t, at(5, 'total') - 0.12, at(5, 'total') + 0.1), u = ramp(t, g - 0.5, g), up = ramp(t, g + 0.25, g + 0.9), y = mix(-900, 330, u) - 190 * up;
    ground(c, t, { flow: 90 * u });
    look(c, [540 + 12 * noise(t * 20, 2) * (1 - ramp(t, g, g + 0.3)) * u, 960, 1]);
    grass(c, t);
    const shut = ramp(t, g - 0.16, g + 0.06);
    strike(c, 540, y + 330 + 70 * u, 1.22, shut, 'back');
    mouse(c, 540, 1090 - 190 * up, 0.94, { t, nib: 0, fear: u, ears: [0.5 * u, -0.5 * u], look: [0, -1] });
    strike(c, 540, y + 330 + 70 * u, 1.22, shut, 'front');
    if (off > 0) {
      c.fillStyle = `rgba(3,8,6,${0.985 * off})`; c.fillRect(-100, -100, 1300, 2150);
      const on = ramp(off, 0.7, 1);
      for (const s of [-1, 1]) { const b = 1 - blink(t, at(5, 'darkness') + 0.35); disc(c, 540 + s * 130, 640, 64, CUT, 63 * b * on); disc(c, 540 + s * 130, 640, 54, DEEP, 54 * b * on); disc(c, 540 + s * 130 - 18, 618, 13 * on, '#fff', 13 * b * on); }
      for (const s of [-1, 1]) { disc(c, 540 + s * 36, 1000, 15 * on, CUT); disc(c, 540 + s * 36, 1003, 9 * on, DEEP); }
    }
  };

  // 12: one ear up, one ear down
  const ears = () => (c, t) => {
    const a = at(6, 'higher'), e = at(6, "ear's"), u = ramp(t, e - 0.15, e + 0.25), v = ramp(t, a - 0.1, a + 0.3), tilt = 0.24 * Math.sin((t - at(6, 'how')) * 2.6) * (1 - u), hi = [214, -128], lo = [-214, 46];
    ground(c, t, { flow: 16 });
    look(c, [540, 960, 1 + 0.02 * (t - e)]);
    pin(c, 540, 800, 2.45, tilt, () => head(c, { look: [0.7 * Math.sin(t * 2.2) * (1 - u), 0], lid: blink(t, a + 0.5) }));
    for (const [x, y] of [hi, lo]) { const X = 540 + x * 1.2, Y = 800 + y * 1.5, s = Math.sign(x); if (u < 0.02) continue; disc(c, X, Y, 58 * u, BOARD, 104 * u, s * 0.2); disc(c, X, Y, 32 * u, AMBER, 76 * u, s * 0.2); disc(c, X + s * 3, Y, 17 * u, DEEP, 54 * u, s * 0.2); for (let i = 0; i < 26; i++) { const q = (i / 26) * TAU; cut(c, [1.12, 1.35, 1.62].map((r) => [X + 42 * r * u * Math.cos(q), Y + 86 * r * u * Math.sin(q)]), 8, AMBER); } }
    if (v > 0) { const Yh = 800 + hi[1] * 1.5, Yl = 800 + lo[1] * 1.5; dots(c, [[540 + 180, Yh], [mix(720, 90, v), Yh]], 8); dots(c, [[300, Yl], [mix(300, 990, v), Yl]], 8); const X = 972; cut(c, [[X, Yh + 20], [X, (Yh + Yl) / 2], [X, Yl - 16]], 16 * v, AMBER); for (const [y, s] of [[Yh + 14, 1], [Yl - 12, -1]]) for (const q of [-1, 1]) cut(c, [[X, y], [X + q * 14, y + s * 20], [X + q * 26, y + s * 40]], 13 * v, AMBER); }
  };

  // 13: the face is a dish
  const dishes = () => (c, t) => {
    const a = at(6, 'satellite');
    ground(c, t, { flow: 0 });
    look(c, [540, 960, 1.02]);
    for (let i = 0; i < 5; i++) { const u = ((t * 1.5 + i / 5) % 1), r = mix(980, 120, u); for (let k = 0; k < 13; k++) { const q = -2.5 + k * 0.155, s = (j) => [540 + r * Math.cos(q + j), 830 + r * Math.sin(q + j)]; cut(c, [s(0), s(0.05), s(0.11)], 15 * Math.sin(Math.PI * u), AMBER); } }
    engrave(c, [[-60, 1330], [1140, 1300], [1140, 1980], [-60, 1980]], (x, y) => 0.55 - (y - 1300) / 800 + 0.1 * Math.sin(x / 30 + Math.floor(y / 52) * 2), { a: -0.02, gap: 15, ink: DIM });
    dish(c, 540, 800, 0.88, 0.16 * Math.sin((t - a) * 2.3), () => { for (const s of [-1, 1]) { disc(c, s * 64, -12, 40, BOARD); disc(c, s * 64, -12, 34, DIM); disc(c, s * 64, -12, 30, DEEP); disc(c, s * 64 - 9, -22, 7, '#fff'); } });
  };

  // 14: rain
  const wet = () => (c, t) => {
    const a = at(7, 'waterproof'), u = ramp(t, at(7, 'soft') - 0.2, a + 0.3);
    ground(c, t, { flow: 0, air: 0 });
    rain(c, t, Math.round(110 * ramp(t, at(7, "what's") - 0.2, at(7, 'catch') + 0.5)), DIM, 6);
    put(c, branch(), 540, 1276);
    sitter(c, 540, 690 + 26 * u, 1.24, { bob: 26 * u, puff: 1 - 0.13 * u, headK: 1 - 0.06 * u, tilt: -0.1 * u + 0.05 * Math.sin(t * 22) * ramp(t, a + 0.25, a + 0.4), lid: 0.42 * u, look: [0, -0.7 * (1 - u)] });
    for (let i = 0; i < 13; i++) { // water running off it
      const q = (t * 1.15 + i * 0.37) % 1, f = u * Math.min(1, 6 * q, 5 * (1 - q)), x = 400 + ((i * 97) % 290), y = 640 + ((i * 151) % 480) + 300 * q * q;
      c.save(); c.translate(x, y); c.scale(f, f); path(c, curve([[0, -40], [15, 2], [12, 20], [0, 27], [-12, 20], [-15, 2]], 6, true), true); c.fillStyle = AMBER; c.strokeStyle = BOARD; c.lineWidth = 9; c.stroke(); c.fill(); c.restore();
    }
  };

  // 15: a wet wing is a loud wing
  const soggy = () => (c, t) => {
    const s = 7;
    ground(c, t, { flow: 0, air: 0 });
    look(c, [540 + s * noise(t * 15, 1), 960 + s * noise(t * 15, 5), 1]);
    rain(c, t, 90, DIM, 6);
    for (const q of [-1, 1]) rattle(c, 540 + q * 100, 860, 300, q > 0 ? -1.3 : Math.PI + 1.3, q > 0 ? 0.5 : Math.PI - 0.5, t, { n: 4, gap: 60, w: 17, speed: 4.4 });
    flyer(c, 540, 930 - 30 * Math.sin(t * 13), 0.9, { lift: beat(t, 13), lid: 0.35, look: [0, 0.6] });
    for (let i = 0; i < 34; i++) { const q = (t * 2.2 + i * 0.29) % 1, a = (i / 34) * TAU, r = 260 + 420 * q; cut(c, [[540 + r * Math.cos(a), 880 + r * 0.8 * Math.sin(a) + 160 * q * q], [540 + (r + 18) * Math.cos(a), 880 + (r + 18) * 0.8 * Math.sin(a) + 160 * q * q + 6], [540 + (r + 34) * Math.cos(a), 880 + (r + 34) * 0.8 * Math.sin(a) + 160 * q * q + 14]], 12 * (1 - q), CUT); }
    letter(c, 'FLOP', 250, 330, 150, AMBER, { a: -0.14, k: 0.9 + 0.12 * Math.sin(t * 13) }); letter(c, 'FLOP', 810, 400, 150, AMBER, { a: 0.12, k: 0.9 - 0.12 * Math.sin(t * 13) });
  };

  // 16: so it stays in
  const indoors = () => (c, t) => {
    const a = at(7, 'stays');
    ground(c, t, { flow: 0, air: 0 });
    look(c, [540, 960, 1.04 + 0.03 * (t - a)]);
    put(c, barn(), 540, 830, { k: 1 });
    c.save(); c.beginPath(); c.arc(540, 830, 348, 0, TAU); c.clip(); sitter(c, 540, 880 + 5 * Math.sin(t * 2), 1.34, { tilt: 0.1 * Math.sin(t * 1.3), lid: 0.38, look: [0.9 * Math.sin(t * 1.3), 0.5] }); c.restore();
    rain(c, t, 110, CUT, 7);
  };

  // 17: the ones that fish
  const fisher = () => (c, t) => {
    const l = at(8, "they're"), m = pop(t, l - 0.05), s = 6 * m;
    ground(c, t, { flow: 30 });
    look(c, [540 + s * noise(t * 15, 1), 960 + s * noise(t * 15, 5), 1]);
    if (m > 0) for (const q of [-1, 1]) rattle(c, 540 + q * 100, 760, 300, q > 0 ? -1.3 : Math.PI + 1.3, q > 0 ? 0.35 : Math.PI - 0.35, t, { n: 4, gap: 60, w: 17 * m, speed: 4.4 });
    flyer(c, 540, 850 - 26 * Math.sin(t * 11), 0.9, { kind: 'fish', lift: beat(t, 11, 0.95, -0.5), feet: 1, look: [0, 1], lid: blink(t, l - 0.2) });
    for (let j = 0; j < 9; j++) for (let i = -1; i < 9; i++) { const x = i * 150 + (j % 2) * 75 + 40 * Math.sin(t * 1.5 + j), y = 1560 + j * 44; sweep(c, [[x, y + 8], [x + 38, y - 9 + 5 * Math.sin(t * 4 + i)], [x + 76, y + 6], [x + 116, y - 6], [x + 140, y + 4]], 9, j < 2 ? CUT : FAINT); }
    fish(c, 330 + 40 * Math.sin(t * 1.1), 1740, 0.62, t); fish(c, 850 + 30 * Math.sin(t), 1830, 0.42, t + 2);
    letter(c, 'FLAP', 250, 300, 150, AMBER, { a: -0.14, k: m * (0.95 + 0.1 * Math.sin(t * 11)) }); letter(c, 'FLAP', 810, 370, 150, AMBER, { a: 0.12, k: m * (0.95 - 0.1 * Math.sin(t * 11)) });
  };

  // 18: under water nobody cares
  const below = () => (c, t) => {
    const a = at(8, 'hear');
    ground(c, t, { flow: 0, air: 0, dark: 0.3 });
    look(c, [540, 960, 1 + 0.02 * (t - a)]);
    flyer(c, 540, 190, 0.62, { kind: 'fish', lift: beat(t, 11, 0.9, -0.4), feet: 1, look: [0, 1] });
    for (const q of [-1, 1]) rattle(c, 540, 200, 190, q > 0 ? 0.25 : Math.PI - 0.25, q > 0 ? 1.15 : Math.PI - 1.15, t, { n: 3, gap: 50, w: 13, speed: 4.4 });
    engrave(c, [[-60, 520], ...Array.from({ length: 41 }, (_, i) => [-60 + i * 30, 520 + 13 * Math.sin(i * 0.9 + t * 4)]), [1140, 1980], [-60, 1980]], (x, y) => 0.34 - (y - 520) / 2000 + 0.1 * Math.sin(y / 30 + x / 160 + t * 2), { a: 0, gap: 17, ink: FAINT, edge: 9, ground: '#071713' });
    fish(c, 580 + 22 * Math.sin(t * 1.7), 960 + 12 * Math.sin(t * 2.3), 1.3, t);
    for (let i = 0; i < 9; i++) { const q = (t * 0.55 + i / 9) % 1, x = 905 + 26 * Math.sin(i * 2 + q * 7), y = 950 - 400 * q; path(c, oval(x, y, 9 + (i % 3) * 6), true); c.strokeStyle = CUT; c.lineWidth = 4; c.stroke(); }
    fish(c, 190 + 50 * Math.sin(t * 0.8), 1610, 0.44, t + 1); fish(c, 850 - 40 * Math.sin(t * 0.8), 1720, 0.5, t + 3);
  };

  // 19: last night
  const night = () => (c, t) => {
    const a = at(9, 'flew') - 0.35, b = at(9, 'night') + 0.55, u = clamp((t - a) / (b - a)), x = mix(-420, 1480, u);
    ground(c, t, { flow: 8, dark: 0.35 });
    look(c, [540, 960, 1.0 + 0.02 * u]);
    disc(c, 800, 420, 120, CUT); for (const [X, Y, r] of [[770, 390, 24], [836, 450, 32], [770, 466, 14]]) { path(c, oval(X, Y, r), true); c.strokeStyle = DIM; c.lineWidth = 5; c.stroke(); }
    for (let i = 0; i < 40; i++) { const q = 3 + 4 * (0.5 + 0.5 * Math.sin(t * 2 + i)); disc(c, (i * 271) % 1080, 60 + ((i * 131) % 760), q, i % 3 ? DIM : CUT); }
    bed(c, 540, 1230, 0.98, t);
    flyer(c, x, 720 - 60 * Math.sin(u * Math.PI), 0.66, { a: 0.16 - 0.1 * u, lift: 0.28 + 0.16 * Math.sin(t * 3), look: [-0.4, 1] });
    for (let i = 0; i < 3; i++) { const q = (t * 0.45 + i / 3) % 1; letter(c, 'z', 330 + 60 * q + 20 * Math.sin(q * 6), 1000 - 190 * q, 50 + 50 * q, DIM, { k: Math.sin(Math.PI * q) }); }
  };

  return film(W, H, words, [
    { name: 'owl', whole: 0, dur: 1, make: opening(false) },
    { name: 'loud', whole: at(2, 'what') + 0.35, dur: 0.62, from: [540, 800], make: loud },
    { name: 'rub', whole: at(2, 'feathers') + 0.1, dur: 0.6, from: [200, 700], make: rub },
    { name: 'jacket', whole: at(2, 'kinda') + 0.25, dur: 0.56, from: [560, 790], make: jacket },
    { name: 'perch', whole: at(3, 'so') + 0.25, dur: 0.6, from: [540, 800], make: perch },
    { name: 'velvet', whole: at(3, 'feathers') + 0.05, dur: 0.56, from: [540, 1000], make: velvet },
    { name: 'comb', whole: at(3, 'wing') + 0.1, dur: 0.56, from: [100, 1300], make: comb },
    { name: 'air', whole: at(4, "what's") + 0.3, dur: 0.6, from: [900, 700], make: air },
    { name: 'snack', whole: at(5, 'is') + 0.3, dur: 0.6, from: [540, 1160], make: snack },
    { name: 'listen', whole: at(5, 'but') + 0.3, dur: 0.56, from: [540, 560], make: listen },
    { name: 'grab', whole: at(5, "'cause") + 0.1, dur: 0.5, from: [540, 300], make: grab },
    { name: 'ears', whole: at(6, 'how') + 0.3, dur: 0.56, from: [540, 800], make: ears },
    { name: 'dish', whole: at(6, 'whole') + 0.1, dur: 0.6, from: [540, 800], make: dishes },
    { name: 'wet', whole: at(7, 'so') + 0.3, dur: 0.6, from: [540, 200], make: wet },
    { name: 'soggy', whole: at(7, 'rains') + 0.05, dur: 0.56, from: [540, 800], make: soggy },
    { name: 'indoors', whole: at(7, 'mostly') + 0.15, dur: 0.56, from: [540, 830], make: indoors },
    { name: 'fisher', whole: at(8, 'owls') + 0.2, dur: 0.6, from: [540, 700], make: fisher },
    { name: 'below', whole: at(8, 'fish', 2) + 0.05, dur: 0.6, kind: 'scale', from: [540, 1750], make: below },
    { name: 'night', whole: at(9, 'so') + 0.3, dur: 0.6, kind: 'scale', from: [530, 960], make: night },
    { name: 'again', whole: at(9, 'how') + 0.35, dur: 0.6, from: [1000, 700], make: opening(true) },
  ]);
}
