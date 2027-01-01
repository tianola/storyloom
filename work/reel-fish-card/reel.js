// "How did his fish use his credit card?", the first ClippinEvrythinggg video. Eighteen comic panels; the fish, the card and
// the console come back again and again. Every time comes from the word it belongs to.
import { clock, film, ramp, pop, shake, rays, flat, rush, look, put, shout, bang, balloon, note, panel, blob, poly, oval, slab, line, tone, starPts, INK, WHITE, CYAN, BLUE, PINK, YELLOW, RED, ORANGE, PURPLE, NIGHT } from '/tools/styles/comic/comic.js';
import { fish, man, tank, key, console_, camera, card, coin, critter } from '/tools/styles/comic/cast.js';
import { clamp, curve, mix, noise, TAU } from '/tools/styles/lib.js';

const UP = -Math.PI / 2, DOWN = Math.PI / 2, LEFT = Math.PI, RIGHT = 0;
const live = (c, x, y, k, a = 0.12) => put(c, x, y, { k, a }, () => { poly(c, starPts(152, 124, 12, 0.72, 3), RED, 14); c.textAlign = 'center'; c.font = '400 88px Bangers'; c.fillStyle = WHITE; c.fillText('LIVE', 0, 32); });
const lettered = (c, s, x, y, size, fill = INK, align = 'center') => { c.font = `400 ${size}px Bangers`; c.textAlign = align; c.fillStyle = fill; c.fillText(s, x, y); };
/** Where something thrown at a from p lands at q after d seconds: [x, y, share of the way]. */
const toss = (t, a, d, p, q, up = 200) => { const u = clamp((t - a) / d); return [mix(p[0], q[0], u), mix(p[1], q[1], u) - up * 4 * u * (1 - u), u]; };
const bag = (c) => { line(c, curve([[-50, -95], [-40, -165], [40, -165], [50, -95]], 8), 16); const b = poly(c, [[-105, -100], [105, -100], [125, 120], [-125, 120]], CYAN, 16); tone(c, b, BLUE, [-130, -100, 130, 120], (x, y) => 0.7 * clamp((x + 30) / 150), 18); lettered(c, 'STUFF', 0, 40, 84, WHITE); };
/** The table things stand on, so that the page does not end in plain colour. */
const desk = (c, color, y = 1290) => { const p = poly(c, [[-200, y], [1280, y - 24], [1280, 2300], [-200, 2300]], color, 20); tone(c, p, 'rgba(18,10,30,.30)', [-60, y, 1140, 1980], (X, Y) => 0.8 * clamp((Y - y - 120) / 620), 28); line(c, [[-200, y + 62], [1280, y + 38]], 11); };
const blink = (t, ...at) => at.some((a) => Math.abs(t - a) < 0.08);

export function build(W, H, words, T) {
  const at = clock(words);

  // 1 and 19: the fish with the card. t runs through 0 when the video starts again.
  const opening = (again) => (c, t, s) => {
    if (again) (t -= T), (s -= T);
    rays(c, s, { y: 900 });
    look(c, [540, 960, 1 + 0.012 * s]);
    const flash = again ? 0 : pop(t, at(1, 'credit') - 0.1, 0.3) * (1 - ramp(t, 3.2, 3.5)), shown = again ? pop(t, -1.15, 0.26) : 1;
    const shop = again ? 0 : pop(t, at(1, 'shopping') - 0.05) * (1 - ramp(t, 2.3, 2.5));
    const you = again ? 1 - ramp(t, -0.55, -0.25) : 0;
    put(c, 560, 890 + 16 * Math.sin(s * 3.2), { k: 1.42, a: -0.05 + 0.03 * Math.sin(s * 2.3) }, () => fish(c, t, {
      gaze: again ? [mix(0.1, 0.35, 1 - you), mix(0.1, 0.45, 1 - you)] : flash > 0.1 ? [0.35, 0.55] : [0.35, 0.45], lid: blink(t, 0.9, 2.9, -1.5) ? 1 : mix(0.34, 0.1, flash), mouth: flash > 0.3 ? 'grin' : 'smirk', fin: 0.5 - 0.35 * clamp(flash) + 0.4 * (1 - clamp(shown)),
      hold: (g) => put(g, 40 - 95 * flash, 30 + 20 * flash, { k: 0.72 * shown * (1 + 0.3 * flash), a: -0.42 + 0.3 * flash }, () => card(g)),
    }));
    put(c, 250, 1230, { k: shop, a: -0.14 }, () => bag(c));
    const up = again ? pop(t, -1.9) : 1;
    c.textAlign = 'center';
    put(c, 540, 250, { a: -0.055, k: up }, () => { shout(c, 'his fish went', 0, -10, 150, WHITE, 14); shout(c, 'shopping', 0, 175, 212, YELLOW, 16); });
    live(c, 905, 560, again ? pop(t, -1.6) : 1 + 0.45 * Math.max(0, pop(t, at(1, 'live'), 0.16) - ramp(t, 3.3, 3.55)));
  };

  // 2: what the fish was supposed to be doing
  const playing = (c, t, s) => {
    flat(c, PINK, '#c4125f', 'down');
    look(c, [540, 960, 1.02 + 0.02 * (s - 5)]);
    put(c, 540, 690, { a: -0.015 }, () => tank(c, t, 930, 640, () => put(c, -40 + 110 * Math.sin(t * 2.2), 20 + 24 * Math.sin(t * 3), { k: 0.72 }, () => fish(c, t, { gaze: [0.4, 0.9], lid: 0.12, mouth: 'grin', hold: null })), {}));
    desk(c, CYAN, 1240);
    const tap = [UP, 'A', RIGHT, 'B'][Math.floor(t * 4) % 4];
    put(c, 540, 1195, { k: 0.86, a: 0.02 }, () => console_(c, () => {
      rays(c, t, { x: 0, y: 0, a: '#fff3a8', b: WHITE, dot: null, n: 12 });
      c.fillStyle = '#58c95a'; c.fillRect(-300, 70, 600, 200);
      put(c, 120, 10, { k: 1.05 }, () => critter(c, t)); put(c, -130, 60, { k: 0.8, kx: -1 }, () => critter(c, t + 0.2));
      if (t % 0.5 < 0.2) bang(c, 'POW', 10, -95, 80, { fill: YELLOW });
    }, { press: tap }));
    note(c, 'Mutekimaru channel, Japan, January 2023', 540, 290, 52, pop(t, 5.5));
  };

  // 3: the camera that watches it
  const lens = (c, t, s) => {
    flat(c, YELLOW, ORANGE, 'down');
    look(c, [540, 960, 1.05 - 0.03 * (s - 6.5)]);
    put(c, 540, 1580, {}, () => tank(c, t, 1240, 1000, () => put(c, 60 * Math.sin(t * 3), -250, { k: 0.8, a: -0.25 }, () => fish(c, t, { gaze: [0.5, -0.9], lid: 0.1, mouth: 'o' }))));
    put(c, 540, 640 + 40 * (1 - pop(t, 6.3)), { k: 1.38, a: 0.05 * Math.sin(t * 2) }, () => camera(c, t, () => put(c, 24 * Math.sin(t * 3), 14, { k: 0.3 }, () => fish(c, t, { lid: 0.1, mouth: 'o' }))));
    for (const q of [0, 1]) line(c, curve([[790 + q * 60, 450 - q * 30], [870 + q * 60, 640], [790 + q * 60, 830 + q * 30]], 8), 16);
    for (const q of [0, 1]) line(c, curve([[290 - q * 60, 450 - q * 30], [210 - q * 60, 640], [290 - q * 60, 830 + q * 30]], 8), 16);
  };

  // 4: where the fish swims is what it presses
  const cells = [[LEFT, 0, 0], [UP, 1, 0], [RIGHT, 2, 0], [DOWN, 0, 1], ['B', 1, 1], ['A', 2, 1]], CW = 322, CH = 400;
  const grid = (c, t, s) => {
    flat(c, PURPLE, '#4a1fb0', 'down');
    look(c, [540, 960, 1.01 + 0.012 * (s - 8)]);
    const hops = [[7.9, 0], [at(2, 'swims') + 0.05, 1], [at(2, 'button') - 0.1, 4], [at(2, 'presses') + 0.02, 5], [99, 5]], i = Math.max(0, hops.findLastIndex(([a]) => t >= a)), now = hops[i][1], was = hops[Math.max(0, i - 1)][1], u = ramp(t, hops[i][0] - 0.02, hops[i][0] + 0.26);
    const mid = (n) => [(cells[n][1] - 1) * CW, (cells[n][2] - 0.5) * CH + 40], [X, Y] = mid(was).map((v, q) => mix(v, mid(now)[q], u));
    desk(c, ORANGE, 1270);
    put(c, 540, 860, {}, () => tank(c, t, 1000, 920, () => {
      for (const [n, [label, i, j]] of cells.entries()) {
        const x = (i - 1) * CW, y = (j - 0.5) * CH + 40, on = n === now && u > 0.5;
        c.fillStyle = on ? 'rgba(255,230,0,.82)' : 'rgba(255,255,255,.2)';
        c.fillRect(x - CW / 2 + 10, y - CH / 2 + 10, CW - 20, CH - 20);
        c.setLineDash([26, 20]); c.strokeStyle = WHITE; c.lineWidth = 9; c.strokeRect(x - CW / 2 + 10, y - CH / 2 + 10, CW - 20, CH - 20); c.setLineDash([]);
        put(c, x, y - 95, { k: on ? 1.12 : 1 }, () => key(c, 64, label, on ? YELLOW : WHITE, on ? 1 : 0));
      }
      put(c, X, Y + 75, { k: 0.5, a: 0.5 * (1 - u) * u * 4 * 0.3 }, () => fish(c, t, { gaze: [0.6, -0.3], lid: 0.2, beat: 11 }));
    }, { plant: false }));
    for (const [k, [a, n]] of hops.slice(1, 4).entries()) { const v = pop(t, a + 0.18, 0.2) * (1 - ramp(t, a + 0.62, a + 0.74)), [x, y] = mid(n); bang(c, 'click!', 540 + x * 0.85 + (k === 1 ? 210 : 0), 860 + y - 235, 104, { u: v, a: [-0.1, 0.1, -0.12][k], on: RED, fill: WHITE }); }
  };

  // 5: nobody in the chair
  const chair = (c, t, s) => {
    rays(c, s, { y: 620, a: ORANGE, b: YELLOW, dot: '#e0560a' });
    c.save();
    look(c, [540, 960, 1.02]);
    const spin = Math.cos((t - 10.9) * 2.6 * Math.exp(-(t - 10.9) * 0.35));
    put(c, 540, 660, { k: 1.06 }, () => {
      line(c, [[0, 200], [0, 420]], 46); for (const x of [-180, 0, 180]) { line(c, [[0, 400], [x, 470]], 34); oval(c, x, 492, 26, 26, '#30343f', 10); }
      put(c, 0, 0, { kx: 0.3 + 0.7 * Math.abs(spin) }, () => {
        const b = blob(c, [[-150, 130], [-190, -80], [-150, -290], [0, -330], [150, -290], [190, -80], [150, 130], [0, 150]], '#30343f', 20);
        tone(c, b, '#14161c', [-200, -330, 200, 150], (x) => 0.8 * clamp((x + 30) / 190), 22);
        blob(c, [[-70, 90], [-95, -90], [-60, -240], [0, -262], [60, -240], [95, -90], [70, 90]], PURPLE, 14);
        slab(c, -215, 110, 430, 110, 50, PURPLE, 19);
        for (const q of [-1, 1]) slab(c, q * 235 - 32, -30, 64, 130, 28, '#30343f', 15);
      });
    });
    for (const [x, y, k, a] of [[190, 400, 1, -0.25], [890, 380, 0.85, 0.2], [860, 760, 0.6, 0.1]]) bang(c, '?', x, y, 260 * k, { u: pop(t, at(3, 'he') + 0.12 * (1 - k)), a: a + 0.08 * Math.sin(t * 5), fill: WHITE });
    c.restore();
    const u = ramp(t, at(3, 'stepped') - 0.32, at(3, 'stepped') - 0.02);
    panel(c, [[36, 1030], [1044, 900], [1044, 1884], [36, 1884]], () => {
      flat(c, CYAN, BLUE, 'left');
      rush(c, t, WHITE, { n: 20, speed: 900, seed: 4 });
      const x = 470 + 300 * (t - 12.3);
      put(c, x, 1225 + 14 * Math.abs(Math.sin(t * 9)), { k: 0.58, a: 0.05 * Math.sin(t * 9) }, () => man(c, t, { mouth: 'whistle', headset: false }));
      put(c, x + 285, 1245 + 14 * Math.abs(Math.sin(t * 9)), { a: 0.06 }, () => { line(c, curve([[55, -38], [102, -30], [102, 34], [55, 40]], 8), 30); line(c, curve([[55, -38], [102, -30], [102, 34], [55, 40]], 8), 10, WHITE); slab(c, -58, -70, 116, 145, 16, WHITE, 15); line(c, curve([[-18, -95], [-34, -125], [-10, -150], [-24, -185]], 8), 11); });
    }, [0, 1100], u);
  };

  // 6: five hours in, the game crashes
  const crash = (c, t, s) => {
    const hit = at(3, 'crashed'), bad = t >= hit, [dx, dy] = shake(s, hit, 40, 0.5);
    if (bad) rays(c, s, { a: RED, b: '#ff7a2a', dot: '#b80f1a', y: 900 }); else flat(c, CYAN, BLUE, 'down');
    look(c, [540 + dx, 960 + dy, 1.02 + 0.05 * ramp(s, hit, hit + 0.1)]);
    const sec = 4 * 3600 + 56 * 60 + 50 + Math.floor(Math.max(0, Math.min(t, hit) - 13.2) * 7), pad = (n) => String(n).padStart(2, '0');
    put(c, 540, 380, { a: -0.03, k: 1 + 0.05 * Math.sin(t * 12) * (bad ? 0 : 1) }, () => { slab(c, -360, -115, 720, 230, 30, INK, 18); oval(c, -270, 0, 34, 34, bad ? '#701010' : RED, 10); lettered(c, `${Math.floor(sec / 3600)}:${pad(Math.floor(sec / 60) % 60)}:${pad(sec % 60)}`, 60, 58, 168, bad ? RED : WHITE); });
    desk(c, '#c4125f');
    put(c, 540, 845, { k: 1.12, a: bad ? 0.05 * Math.sin(t * 30) * (1 - ramp(t, hit, hit + 0.5)) - 0.04 : 0.01 }, () => console_(c, () => {
      if (bad) { c.fillStyle = INK; c.fillRect(-270, -180, 540, 360); lettered(c, 'ERROR', 0, 40, 170, RED); line(c, [[-270, -60], [-120, -20], [-60, -110], [60, 90], [120, 20], [270, 120]], 9, WHITE); line(c, [[-60, -110], [-20, -180]], 9, WHITE); line(c, [[60, 90], [20, 180]], 9, WHITE); }
      else { rays(c, t, { x: 0, y: 0, a: '#fff3a8', b: WHITE, dot: null, n: 12 }); c.fillStyle = '#ffcf6b'; c.fillRect(-300, 70, 600, 200); put(c, 20 * Math.sin(t * 4), 20, { k: 1.4 }, () => critter(c, t)); }
    }, { press: bad ? null : 'A' }));
    bang(c, 'crash!', 540, 1215, 215, { u: pop(t, hit + 0.06), a: -0.1, on: YELLOW, fill: WHITE });
  };

  // 7: the fish goes on, and so do the buttons
  const onward = (c, t, s) => {
    flat(c, CYAN, BLUE, 'up');
    rush(c, s, WHITE, { n: 30, speed: 3400 });
    look(c, [540, 960, 1.02]);
    const q = (t - 15.6) * 3.1, dir = Math.cos(q) >= 0 ? 1 : -1;
    put(c, 540 + 235 * Math.sin(q), 680 + 130 * Math.sin(q * 2), { k: 1.12, kx: dir * (0.55 + 0.45 * Math.min(1, Math.abs(Math.cos(q)) * 2)), a: dir * 0.22 * Math.cos(q * 2) }, () => fish(c, t, { gaze: [0.5, 0], lid: 0.28, beat: 15 }));
    const b = at(4, 'buttons') - 0.15, keys = [LEFT, UP, 'A', DOWN, 'B', RIGHT];
    keys.forEach((l, i) => {
      const on = t > b && Math.floor(t * 8) % 6 === [0, 3, 1, 5, 2, 4][i], x = 150 + i * 156;
      put(c, x, 1235 + 800 * (1 - clamp(pop(t, b + i * 0.05, 0.3))), { k: 1.06 }, () => key(c, 66, l, on ? YELLOW : WHITE, on ? 1 : 0));
      if (on) bang(c, 'click', x, 1095, 76, { a: 0.16 * (i % 2 ? 1 : -1), fill: YELLOW });
    });
  };

  // 8: the new name
  const rename = (c, t, s) => {
    flat(c, YELLOW, ORANGE, 'right');
    look(c, [540, 960, 1.02, -0.012]);
    const hit = at(4, 'changed') + 0.02, type = Math.floor(clamp((t - hit) / 0.55) * 9), name = 'ROWAWAWA¥';
    put(c, 540, 700, { a: -0.03 }, () => {
      const p = slab(c, -480, -330, 960, 620, 40, WHITE, 22);
      c.save(); c.clip(p); c.fillStyle = RED; c.fillRect(-500, -340, 1000, 215); c.restore(); lettered(c, 'hello, my name is', 0, -190, 110, WHITE);
      if (t < hit) lettered(c, 'MUTEKIMARU', 0, 130, 190, INK);
      else { lettered(c, 'MUTEKIMARU', 0, -45, 84, '#9a93a8'); line(c, [[-190, -72], [190, -78]], 12, RED); lettered(c, name.slice(0, type), 0, 170, 212, PINK); }
    });
    put(c, 560, 1235 + 20 * Math.sin(t * 6), { k: 0.82, a: -0.14 }, () => fish(c, t, { gaze: [0.15, -0.9], lid: 0.15, mouth: 'grin', beat: 12 }));
  };

  // 9: the shop
  const shop = (c, t, s) => {
    rays(c, s, { a: PINK, b: '#ff8fbd', dot: '#c4125f', y: 900 });
    look(c, [540, 960, 1.0 + 0.05 * (s - 20.4)]);
    const up = ramp(t, at(4, 'opened') + 0.12, at(4, 'shop') + 0.02);
    slab(c, 110, 560, 860, 800, 10, '#ffe9c9', 22);
    c.save(); c.beginPath(); c.rect(180, 640, 720, 700); c.clip();
    c.fillStyle = NIGHT; c.fillRect(180, 640, 720, 700);
    for (const [j, y] of [[0, 840], [1, 1040]]) { for (let i = 0; i < 5; i++) { const col = [CYAN, YELLOW, RED, '#9be15d', WHITE][(i + j * 2) % 5]; slab(c, 212 + i * 135, y - 125, 102, 120, 10, col, 10); } c.fillStyle = '#8c4a22'; c.fillRect(180, y, 720, 22); }
    put(c, mix(40, 560, up), 1150, { k: 0.85 }, () => fish(c, t, { gaze: [0.6, -0.4], lid: 0.05, mouth: 'grin', beat: 12 }));
    c.fillStyle = '#9fb0c4'; c.fillRect(180, 640, 720, 700 * (1 - up));
    for (let y = 700 * (1 - up); y > 0; y -= 58) line(c, [[180, 640 + y], [900, 640 + y]], 8);
    c.restore();
    c.strokeStyle = INK; c.lineWidth = 18; c.strokeRect(180, 640, 720, 700);
    for (let i = 0; i < 7; i++) { const x = 70 + i * 134.5; blob(c, [[x, 480], [x + 134, 480], [x + 134, 640], [x + 67, 706], [x, 640]], i % 2 ? WHITE : RED, 15, 3); }
    slab(c, 50, 410, 980, 90, 20, WHITE, 18);
    c.textAlign = 'center'; put(c, 540, 350, { a: -0.02 }, () => shout(c, 'online shop', 0, 20, 170, YELLOW, 14));
    bang(c, 'open!', 830, 760, 150, { u: pop(t, at(4, 'shop')), a: 0.14, on: CYAN, fill: WHITE });
  };

  // 10: everybody can see the card
  const leak = (c, t, s) => {
    const hit = at(4, 'card');
    rays(c, s, { a: RED, b: ORANGE, dot: '#b80f1a', y: 760 });
    const [dx, dy] = shake(s, hit, 20, 0.35);
    look(c, [540 + dx, 960 + dy, 1.0 + 0.025 * (s - 21.5)]);
    put(c, 540, 660, { a: 0.02 }, () => {
      slab(c, -90, 330, 180, 120, 10, '#30343f', 16); slab(c, -500, -370, 1000, 720, 36, '#30343f', 22);
      const p = slab(c, -455, -325, 910, 630, 16, '#bdf3ff', 14);
      c.save(); c.clip(p); rays(c, t, { x: 0, y: 0, a: CYAN, b: WHITE, dot: null }); put(c, 0, 10, { k: 1.66 * pop(t, hit - 0.08), a: -0.07 + 0.03 * Math.sin(t * 6) }, () => card(c)); c.restore();
    });
    live(c, 890, 320, 1 + 0.08 * Math.sin(t * 14));
    const say = [['no no no', 245, 1130, 0.1, 78], ['his card!', 800, 1150, 0.35, 84], ['?!?!', 200, 1275, 0.55, 74], ['somebody call him', 690, 1290, 0.78, 74]];
    for (const [l, x, y, d, z] of say) balloon(c, [l], x, y + 6 * Math.sin(t * 9 + x), z, [x < 540 ? -90 : 90, 105], pop(t, hit + d, 0.2));
  };

  // 11: the suspect
  const suspect = (c, t, s) => {
    flat(c, NIGHT, '#120a1e', 'down');
    c.fillStyle = YELLOW; c.beginPath(); c.moveTo(380, -50); c.lineTo(700, -50); c.lineTo(1180, 1960); c.lineTo(-100, 1960); c.fill();
    tone(c, null, ORANGE, [-100, 900, 1180, 1960], (x, y) => 0.5 * clamp((y - 1000) / 900) * (Math.abs(x - 540) < 200 + (y * 0.24) ? 1 : 0), 26);
    look(c, [540, 960, 1.0 + 0.06 * (s - 23.4)]);
    const g = Math.sin((t - 23.2) * 5.2);
    put(c, 350, 900, { k: 1.95, a: 0.02 * Math.sin(t * 20) }, () => fish(c, t, { gaze: [0.85 * Math.sign(g) * Math.min(1, Math.abs(g) * 3), 0.05], lid: 0.42, mouth: t > at(5, 'anything') ? 'o' : 'smirk', beat: 4, brow: 0.6 }));
    for (const [x, y, o] of [[900, 470, 0], [250, 480, 0.5]]) put(c, x, y + 130 * ((t * 1.1 + o) % 1), { k: 1.25 }, () => { const p = new Path2D(); p.moveTo(0, -60); p.bezierCurveTo(46, 0, 34, 40, 0, 40); p.bezierCurveTo(-34, 40, -46, 0, 0, -60); c.fillStyle = CYAN; c.fill(p); c.strokeStyle = INK; c.lineWidth = 11; c.stroke(p); });
    bang(c, '?', 905, 330, 300, { u: pop(t, at(5, 'buy')), a: 0.16 + 0.05 * Math.sin(t * 6), fill: WHITE });
  };

  // 12: four bucks
  const paid = (c, t, s) => {
    const hit = at(5, 'four') - 0.02, [dx, dy] = shake(s, hit, 24, 0.35);
    rays(c, s, { a: '#27c46b', b: '#9be15d', dot: '#128a46', y: 860 });
    look(c, [540 + dx, 960 + dy, 1.0 + 0.02 * (s - 25)]);
    const out = ramp(t, 24.95, hit + 0.1);
    c.save(); c.beginPath(); c.rect(0, 560, 1080, 1400); c.clip();
    put(c, 540, 560 - 640 * (1 - out), { a: 0.01 * Math.sin(t * 9) }, () => {
      const z = [[-300, 0], [300, 0], [300, 720]]; for (let i = 0; i <= 12; i++) z.push([300 - i * 50, i % 2 ? 690 : 740]);
      poly(c, z, WHITE, 18);
      lettered(c, 'store credit', 0, 150, 104, INK); c.setLineDash([20, 16]); line(c, [[-240, 195], [240, 195]], 8); c.setLineDash([]);
      lettered(c, '¥500', 0, 425, 262, PINK); lettered(c, 'about $4', 0, 540, 96, INK); lettered(c, 'sold to: a fish', 0, 640, 76, '#6b6480');
    });
    c.restore();
    slab(c, 130, 470, 820, 110, 30, '#30343f', 20); slab(c, 200, 530, 680, 22, 10, INK, 0);
    for (let i = 0; i < 9; i++) { const a = hit + (i % 5) * 0.11, u = t - a, x = 540 + (i - 4) * (110 + 60 * u), y = 560 - 900 * u + 1150 * u * u; if (u > 0 && y < 1800) put(c, x, y, { a: u * (i - 4) }, () => coin(c, 58, t * 9 + i)); }
    bang(c, 'ka-ching!', 540, 330, 220, { u: pop(t, hit), a: -0.06, on: RED, fill: YELLOW });
  };

  // 13: the camera looks at an empty tank
  const gone = (c, t, s) => {
    flat(c, '#35cdf0', '#149ed0', 'down');
    look(c, [540, 960, 1.03]);
    put(c, 540, 850, {}, () => tank(c, t, 1400, 1300, () => {
      const u = ramp(t, at(5, "wasn't") - 0.22, at(5, "wasn't") + 0.16);
      if (u < 1) put(c, 45 + 1150 * u, -30, { k: 1.16, kx: 1 + 0.35 * Math.sin(Math.PI * u) }, () => fish(c, t, { gaze: u > 0 ? [0.8, 0] : [0.1, 0.1], lid: 0.2, beat: u > 0 ? 24 : 7 }));
      if (u > 0.3) { // a dotted fish where the fish was
        const v = pop(t, at(5, "wasn't") + 0.05, 0.25);
        put(c, 45, -30, { k: 1.16 * v }, () => { c.setLineDash([34, 26]); c.lineDashOffset = -t * 60; line(c, curve([[-205, 0], [-140, -112], [0, -182], [150, -170], [255, -75], [272, 40], [205, 140], [60, 188], [-95, 145]], 10, true), 14, WHITE); line(c, [[-205, 0], [-380, -180], [-320, 0], [-370, 190], [-200, 10]], 14, WHITE); c.setLineDash([]); });
        for (let i = 0; i < 4; i++) line(c, [[330 - i * 60, -150 + i * 75], [560 - 20 * i, -150 + i * 75]], 16 * (1 - ramp(t, 28.2, 28.6)) + 0.01, WHITE);
      }
    }));
    c.setTransform(c.getTransform().a / 1.03, 0, 0, c.getTransform().a / 1.03, 0, 0);
    for (const [x, y, a, b] of [[90, 330, 1, 1], [990, 330, -1, 1], [90, 1340, 1, -1], [990, 1340, -1, -1]]) { line(c, [[x + a * 150, y], [x, y], [x, y + b * 150]], 40); line(c, [[x + a * 150, y], [x, y], [x, y + b * 150]], 20, WHITE); }
    const see = at(5, 'camera') - 0.05, none = at(5, 'fish', 2) - 0.1;
    if (t > see) { const y = 380 + 920 * Math.abs(((t - see) * 1.05) % 2 - 1); c.fillStyle = 'rgba(255,42,42,.30)'; c.fillRect(110, y - 60, 860, 60); line(c, [[110, y], [970, y]], 14, RED); }
    note(c, 'what the camera sees', 540, 235, 66, pop(t, at(5, 'shot') - 0.05));
    bang(c, 'no fish', 540, 860, 260, { u: pop(t, none) * (t % 0.34 < 0.26 || t < none + 0.4 ? 1 : 0.94), a: -0.07, on: RED, fill: WHITE });
  };

  // 14: so it presses A
  const press = (c, t, s) => {
    const hit = at(5, 'A', 2) + 0.02, d = clamp(pop(t, hit - 0.12, 0.16)), [dx, dy] = shake(s, hit, 52, 0.55);
    if (t < hit) flat(c, PURPLE, '#4a1fb0', 'down'); else rays(c, s, { a: PINK, b: YELLOW, dot: '#ff8a00', y: 1000 });
    look(c, [540 + dx, 960 + dy, 1.0 + 0.1 * ramp(s, 31.3, hit) - 0.06 * ramp(s, hit, hit + 0.15)]);
    put(c, 540, 1010, {}, () => key(c, 300, 'A', YELLOW, d));
    // the system's own finger: a glove on a steel arm
    const y = mix(430 + 20 * Math.sin(t * 5), 790, d);
    put(c, 600, y, { a: 0.14 }, () => {
      slab(c, -60, -1300, 120, 1120, 10, '#9fb0c4', 20); for (let i = 0; i < 9; i++) line(c, [[-58, -1220 + i * 115], [58, -1160 + i * 115]], 12);
      slab(c, -120, -230, 240, 90, 24, RED, 18);
      const g = blob(c, [[-135, -150], [135, -150], [170, -60], [150, 30], [60, 48], [52, 150], [0, 186], [-52, 150], [-58, 48], [-150, 20], [-170, -60]], WHITE, 20, 8);
      tone(c, g, '#b9c3d6', [-180, -160, 180, 190], (x) => 0.7 * clamp((x + 10) / 170), 20);
      for (const x of [-95, 95]) line(c, curve([[x - 30, 10], [x, -30], [x + 24, 6]], 8), 13);
    });
    bang(c, 'boop!', 285, 440, 180, { u: pop(t, hit + 0.02), a: -0.16, on: RED, fill: WHITE });
  };

  // 15: the haircut
  const haircut = (c, t, s) => {
    const snip = at(6, 'blue') + 0.02, blue = t >= snip, [dx, dy] = shake(s, snip, 20, 0.3);
    rays(c, s, { a: '#9be15d', b: YELLOW, dot: '#3fae4a', y: 800 });
    look(c, [540 + dx, 960 + dy, 1.0 + 0.02 * (s - 33)]);
    const r = oval(c, 540, 760, 400, 400, WHITE, 24), q = oval(c, 540, 760, 350, 350, blue ? CYAN : PINK, 18);
    c.save(); c.clip(q); tone(c, null, blue ? BLUE : '#c4125f', [180, 400, 900, 1120], (x, y) => 0.6 * clamp((y - 600) / 500), 24);
    put(c, 540, 800, { k: 0.84 }, () => man(c, t, { headset: false, hair: blue ? '#2f7bff' : '#4b2412', mouth: blue ? 'flat' : 'smile', gaze: blue ? [0.1, -0.9] : [0.2, 0], brow: blue ? 0.8 : 0 }));
    c.restore();
    c.strokeStyle = INK; c.lineWidth = 18; c.stroke(q);
    if (blue) for (let i = 0; i < 12; i++) { const u = t - snip, a = i * 0.52, x = 540 + 420 * Math.cos(a) * (0.5 + u), y = 560 + 200 * Math.sin(a) + 900 * u * u; if (y < 1900) put(c, x, y, { a: a + u * 6 }, () => line(c, curve([[-26, 0], [0, -16], [26, 4]], 6), 18, i % 2 ? '#4b2412' : '#2f7bff')); }
    for (let i = 0; i < 7; i++) { const [x, y, u] = toss(t, at(6, 'cashed') + i * 0.07, 0.5, [1200, 1000 + 30 * i], [470, 1230], 90); if (u > 0 && u < 1) put(c, x, y, { a: u * 5 }, () => coin(c, 62, t * 8 + i, 'P')); }
    const w = 0.35 * Math.abs(Math.sin(t * 13)) + 0.08;
    put(c, 330, 1225 + 14 * Math.sin(t * 6), { k: 0.82, a: -0.16 }, () => fish(c, t, {
      gaze: [0.4, -0.9], lid: 0.2, mouth: 'grin', beat: 10, fin: -0.5,
      hold: (g) => put(g, 60, 0, { k: 1.1, a: -0.45 }, () => { for (const d of [-1, 1]) put(g, 0, 0, { a: d * w }, () => { poly(g, [[-10, -15 * d], [230, -4 * d], [10, 20 * d]], '#dfe7f2', 13); for (const [w2, col] of [[34, INK], [14, RED]]) { g.strokeStyle = col; g.lineWidth = w2; g.beginPath(); g.ellipse(-58, 30 * d, 42, 34, 0, 0, TAU); g.stroke(); } }); oval(g, 0, 0, 12, 12, INK, 0); }),
    }));
    bang(c, 'snip!', 800, 440, 140, { u: pop(t, snip), a: 0.14, on: PINK, fill: WHITE });
    note(c, 'his profile picture', 540, 268, 66, pop(t, at(6, 'profile') - 0.25));
  };

  // 16: good night
  const night = (c, t, s) => {
    flat(c, NIGHT, '#4a36a0', 'up');
    look(c, [540, 960, 1.0 + 0.02 * (s - 36.5)]);
    for (let i = 0; i < 16; i++) { const x = (i * 377) % 1080, y = 90 + ((i * 211) % 760), k = 0.7 + 0.4 * Math.sin(t * 4 + i); put(c, x, y, { k, a: i }, () => { c.fillStyle = WHITE; c.beginPath(); starPts(20, 20, 4, 0.36).forEach(([a, b], j) => c[j ? 'lineTo' : 'moveTo'](a, b)); c.fill(); }); }
    const moon = oval(c, 800, 400, 165, 165, YELLOW, 18); tone(c, moon, ORANGE, [630, 230, 970, 570], (x, y) => 0.7 * clamp((x + y - 1180) / 260), 22);
    const off = t > at(7, 'sleep') + 0.02;
    slab(c, 40, 760, 1000, 620, 50, '#8c4a22', 22); slab(c, 90, 830, 900, 620, 40, WHITE, 16); slab(c, 190, 845, 700, 210, 80, '#bdf3ff', 16);
    put(c, 540, 1015 + 5 * Math.sin(t * 3), { k: 0.8 }, () => console_(c, () => { if (off) { for (const x of [-95, 95]) line(c, curve([[x - 50, -10], [x, 24], [x + 50, -10]], 8), 15, WHITE); line(c, curve([[-28, 70], [0, 84], [28, 70]], 8), 12, WHITE); } else { lettered(c, 'sleep?', 0, 0, 130, INK); put(c, 0, 90, {}, () => key(c, 44, 'A', YELLOW, t > at(7, 'put') ? 1 : 0)); } }, { off, press: t > at(7, 'put') && !off ? 'A' : null }));
    const u = ramp(t, 36.75, 37.4), b = blob(c, [[70, mix(1420, 1120, u)], [300, mix(1400, 1090, u)], [540, mix(1420, 1125, u)], [790, mix(1400, 1090, u)], [1010, mix(1420, 1120, u)], [1040, 1700], [40, 1700]], PINK, 20);
    tone(c, b, '#c4125f', [40, 1080, 1040, 1700], (x, y) => 0.7 * clamp((y - 1180) / 300), 26);
    put(c, 235, mix(760, 640, u), { k: 0.66, a: 0.16 + 0.05 * Math.sin(t * 3) }, () => fish(c, t, { gaze: [0.5, 0.8], lid: off ? 0.62 : 0.3, beat: 4 }));
    if (off) for (let i = 0; i < 3; i++) { const v = ((t - 37.9) * 0.9 + i * 0.33) % 1; bang(c, 'z', 640 + 130 * v + 40 * i, 900 - 330 * v, 90 + 110 * v, { u: Math.min(1, v * 5), a: 0.2 * Math.sin(t * 3 + i), fill: WHITE }); }
  };

  // 17: explaining this to somebody
  const call = (c, t, s) => {
    rays(c, s, { a: ORANGE, b: YELLOW, dot: '#e0560a', y: 1000 });
    look(c, [540, 960, 1.0 + 0.02 * (s - 38.6)]);
    put(c, 560, 1110, { k: 0.98, a: 0.012 * Math.sin(t * 15) }, () => man(c, t, { headset: false, hair: '#4b2412', mouth: 'open', gaze: [-0.5, 0.2], sweat: 1, brow: 0.7 }));
    put(c, 245, 1120, { k: 1.05, a: 0.2 + 0.03 * Math.sin(t * 13) }, () => { slab(c, -62, -190, 124, 380, 30, INK, 16); slab(c, -46, -165, 92, 320, 16, CYAN, 0); blob(c, [[-95, 40], [-60, 0], [70, 20], [95, 70], [90, 190], [20, 250], [-70, 210]], '#ffc79c', 16); for (const y of [70, 120, 168]) line(c, [[-80, y - 8], [-10, y]], 11); });
    for (let i = 0; i < 4; i++) { const a = at(8, 'four') - 0.15 + i * 0.1, u = t - a; if (u > 0) put(c, 180 + i * 240, 1290 - 1000 * u - 30 * i, { k: pop(t, a, 0.2), a: 0.1 * Math.sin(t * 8 + i) }, () => { for (const d of [-1, 1]) put(c, d * 44, -8, { kx: d, a: d * 0.55 * Math.sin(t * 24) }, () => blob(c, [[0, 0], [40, -60], [115, -66], [90, -24], [100, 4], [60, 16]], WHITE, 11, 6)); coin(c, 60, 0, '$'); }); }
    balloon(c, ['it was', 'my fish'], 730, 410, 124, [-130, 360], pop(t, at(8, 'ask') - 0.1));
  };

  return film(W, H, words, [
    { name: 'fish', whole: -1, draw: opening(false) },
    { name: 'playing', whole: at(2, 'playing') - 0.02, how: 'burst', focus: [700, 960], rays: [PINK, WHITE], draw: playing },
    { name: 'camera', whole: at(2, 'camera') + 0.02, how: 'slam', side: 'down', draw: lens },
    { name: 'grid', whole: at(2, 'fish') - 0.05, how: 'burst', focus: [540, 760], rays: [PURPLE, YELLOW], draw: grid },
    { name: 'chair', whole: at(3, 'where') + 0.02, how: 'burst', focus: [860, 1080], rays: [ORANGE, YELLOW], draw: chair },
    { name: 'crash', whole: at(3, 'five') - 0.05, how: 'slam', side: 'right', draw: crash },
    { name: 'onward', whole: at(4, 'fish'), how: 'burst', focus: [540, 950], rays: [CYAN, WHITE], draw: onward },
    { name: 'rename', whole: at(4, 'They') + 0.1, how: 'slam', side: 'left', draw: rename },
    { name: 'shop', whole: at(4, 'opened') + 0.22, how: 'burst', dur: 0.42, focus: [540, 800], rays: [PINK, WHITE], draw: shop },
    { name: 'leak', whole: at(4, 'put') + 0.1, how: 'slam', side: 'up', draw: leak },
    { name: 'suspect', whole: at(5, 'they') + 0.05, how: 'burst', focus: [540, 680], rays: [NIGHT, YELLOW], draw: suspect },
    { name: 'paid', whole: at(5, 'Yep') + 0.2, how: 'slam', side: 'right', draw: paid },
    { name: 'gone', whole: at(5, 'fish') + 0.1, how: 'burst', focus: [540, 950], rays: ['#35cdf0', WHITE], draw: gone },
    { name: 'press', whole: at(5, 'system') + 0.1, how: 'slam', side: 'up', draw: press },
    { name: 'haircut', whole: at(6, 'they') + 0.15, how: 'burst', focus: [540, 1000], rays: ['#9be15d', YELLOW], draw: haircut },
    { name: 'night', whole: at(7, 'they') + 0.15, how: 'burst', focus: [540, 760], rays: [NIGHT, PURPLE], draw: night },
    { name: 'call', whole: at(8, 'had') + 0.08, how: 'slam', side: 'left', draw: call },
    { name: 'again', whole: at(8, 'So') + 0.35, how: 'burst', focus: [700, 420], rays: [CYAN, WHITE], draw: opening(true) },
  ]);
}
