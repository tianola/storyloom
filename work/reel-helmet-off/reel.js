// "Would your head explode in space?", the first Space Oddity video. Seventeen posters, no cuts: the ink of one runs
// into the next. Every time comes from the word it belongs to.
import { clock } from '/tools/cubes/kit.js';
import { film, lettering, makeGiant, ease, ramp, spring, lin, rad, put, disc, move, line, sky, stars, rays, rings, ball, ringed, rainbowText, NIGHT, PLUM, ROSE, FIRE, SUN, CREAM, TEAL } from '/tools/styles/poster/poster.js';
import { head, bust, arm, helmet, astronaut, between } from '/tools/styles/poster/cast.js';
import { curve, path, mix, clamp, noise, rng, TAU } from '/tools/styles/lib.js';

export function build(W, H, words, T) {
  const at = clock(words), giant = makeGiant(W, H), scenes = [];
  const scene = (name, from, dur, origin, draw) => scenes.push({ name, from, dur, origin, draw });
  const shake = (t, a) => [a * noise(t * 23, 1), a * noise(t * 21, 7)];

  // ---- 1 and 17: the helmet comes off. s is the time from the first frame, so the end runs into the start.
  const off = at(1, 'off'), boom = at(1, 'explode');
  function hook(c, s) {
    sky(c, s, [240, 1500, 1250], [ROSE, PLUM, NIGHT]);
    ringed(c, 905, 1130 + 10 * Math.sin(s * 0.8), 205, s);
    ball(c, 130, 720 + 8 * Math.sin(s), 88, CREAM, SUN);
    const lift = ease(ramp(s, -1.0, 0.0)) * 0.42 + ease(ramp(s, 0, off + 0.25)) * 0.58, big = s > 1.5 ? ease(ramp(s, at(1, 'head') - 0.1, boom + 0.5)) : 0, [jx, jy] = shake(s, 16 * big);
    move(c, 540, 1065 + 10 * Math.sin(s * 1.6), 1 + 0.03 * Math.sin(s * 0.9), 0.02 * Math.sin(s * 1.3), () => {
      const go = s > 1.5 ? ease(ramp(s, at(1, 'space'), boom + 0.3)) : 0, r = mix(262, 222, clamp(lift * 2.4));
      const hx = mix(0, 215, lift) + 420 * go, hy = -6 - 328 * clamp(lift / 0.42) - 14 * Math.sin(s * 1.4) * lift - 130 * go, ha = 0.2 * clamp(lift / 0.42) + 0.3 * lift + 0.8 * go;
      move(c, 0, 236, 1, 0, () => bust(c));
      if (lift < 0.2) move(c, hx, hy, 1, ha, () => helmet(c, s, r, false));
      const gone = s > 1.5 ? ramp(s, at(1, 'would') - 0.1, at(1, 'would') + 0.1) : 0;
      move(c, jx, jy, mix(0.76, 0.94, clamp(lift * 3)) * (1 + 0.55 * big + 0.03 * big * Math.sin(s * 40)), 0.05 * Math.sin(s * 2) + 0.06 * big * Math.sin(s * 31), () =>
        head(c, s, { puff: 0.1 + 1.0 * big, look: [mix(0.75 * lift, 0, gone), mix(-0.6 * lift, 0, gone)], worry: 0.5 + 0.7 * big, mouth: 0.1 + 0.25 * lift + 0.5 * big, wide: 46, open: 1 + 0.2 * big }));
      move(c, hx, hy, 1, ha, () => helmet(c, s, r, true));
      const grip = (sx) => [hx + Math.cos(ha) * r * 0.86 * sx - Math.sin(ha) * r * 0.75, hy + Math.sin(ha) * r * 0.86 * sx + Math.cos(ha) * r * 0.75];
      const wave = (sx) => [sx * (375 + 12 * Math.sin(s * 26)), -90 + 14 * Math.sin(s * 23 + sx)], free = [ease(ramp(s, 0.1, off + 0.1)), go];
      [-1, 1].forEach((sx, i) => { const b = grip(sx).map((v, q) => mix(v, wave(sx)[q], free[i])); arm(c, [sx * 405, 250], [sx * 560, 330], b, 118); });
    });
    if (big > 0.55) for (let i = 0; i < 14; i++) { const a = i * 0.449, r = 480 + 240 * (big - 0.55) + 30 * Math.sin(s * 30 + i * 2); if (Math.sin(a) < 0.3) line(c, [[540 + Math.cos(a) * r, 960 + Math.sin(a) * r], [540 + Math.cos(a) * (r + 130), 960 + Math.sin(a) * (r + 130)]], 20, [SUN, CREAM, FIRE][i % 3]); }
  }
  scene('hook', -1, 0.1, [540, 960], hook);

  // ---- 2: rubber cheeks
  const nope = at(2, 'nope'), tough = at(2, 'tough'), puff = at(2, 'puff');
  scene('tough', nope - 0.62, 0.62, [540, 960], (c, t) => {
    rays(c, 540, 900, 24, t * 0.12, [TEAL, '#19706f']);
    rings(c, 540, 900, 560, 62, [NIGHT, ROSE, FIRE, SUN, CREAM]);
    const pull = Math.max(0, ease(ramp(t, at(2, "skin's") - 0.15, tough + 0.05)) - spring(t - at(2, 'that') + 0.05, 11)), no = 40 * Math.sin((t - nope) * 17) * (1 - ramp(t, nope + 0.5, nope + 0.85));
    move(c, 540, 930, 1.02, 0, () => {
      move(c, 0, 236, 1, 0, () => bust(c));
      move(c, no, 0, 1 + 0.02 * Math.sin(t * 5), no * 0.002, () => head(c, t, { puff: 0.05 + 2.1 * pull, worry: -0.2 + 0.5 * Math.abs(pull), open: 1 - 0.35 * clamp(pull), look: [no / 60, 0.1], wide: 60 + 74 * clamp(pull), mouth: 0.05 + 0.24 * clamp(pull), smile: 0.8 }));
      const x = 262 + 175 * pull + 210 * (1 - ramp(t, nope + 0.2, nope + 0.65));
      arm(c, [405, 250], [600, 380], [x + 24, 128], 118);
      arm(c, [-405, 250], [-600, 380], [-x - 24, 128], 118);
    });
  });

  // ---- 3: the balloon
  scene('balloon', puff - 0.42, 0.5, [540, 930], (c, t) => {
    sky(c, t, [260, 420, 1250], [FIRE, ROSE, PLUM, NIGHT]);
    ball(c, 890, 420, 130, SUN, FIRE);
    ball(c, 170, 1180, 82, CREAM, TEAL);
    const f = spring(t - puff + 0.1, 6.5), up = 80 * ramp(t, puff, puff + 1.6);
    c.beginPath();
    for (let i = 0; i <= 24; i++) c.lineTo(540 + 46 * Math.sin(i * 0.5 - t * 4) * (i / 24), 1090 - up + i * 40);
    c.lineWidth = 24; c.strokeStyle = NIGHT; c.stroke(); c.lineWidth = 9; c.strokeStyle = CREAM; c.stroke();
    move(c, 540, 930 - up, 0.98 + 0.05 * f, 0.1 * Math.sin(t * 2.3), () => {
      astronaut(c, t, { ...between({ l: [[-120, 0], [-170, 120]], r: [[120, 0], [170, 120]] }, { l: [[-310, -150], [-385, -235]], r: [[310, -150], [385, -235]], ll: [[-130, 260], [-190, 335]], rl: [[130, 260], [190, 335]], fat: 1 }, f), fat: Math.max(0, f + 0.03 * Math.sin(t * 9)), face: { open: 1.15, mouth: 0.3, wide: 34, worry: 0.8, look: [Math.sin(t * 5) * 0.7, 0.6] } });
      c.beginPath(); c.moveTo(-26, 262); c.lineTo(26, 262); c.lineTo(0, 226); c.closePath(); if (f > 0.6) put(c, FIRE, 11);
    });
  });

  // ---- 4: ice
  const freeze = at(3, 'freeze'), away = at(3, 'away'), R = rng(8), shards = Array.from({ length: 26 }, () => [R() * TAU, 0.4 + R(), R(), R() * 6]);
  scene('freeze', freeze - 0.62, 0.62, [540, 900], (c, t) => {
    c.fillStyle = lin(c, 0, 0, 0, 1920, [NIGHT, NIGHT, TEAL]); c.fillRect(0, 0, 1080, 1920);
    stars(c, t);
    for (let i = 0; i < 16; i++) { const x = (i * 211 + 40 * Math.sin(t + i)) % 1080, y = (i * 337 + t * 130) % 1920; for (let q = 0; q < 3; q++) line(c, [[x + Math.cos(q * 1.047 + t) * 22, y + Math.sin(q * 1.047 + t) * 22], [x - Math.cos(q * 1.047 + t) * 22, y - Math.sin(q * 1.047 + t) * 22]], 6, CREAM); }
    const crack = ramp(t, at(3, 'not') - 0.05, away + 0.1), shiver = 7 * Math.sin(t * 60) * (1 - crack);
    move(c, 540 + shiver, 850, 1, 0.03 * Math.sin(t * 2), () => {
      const gone = ease(ramp(crack, 0.35, 0.7));
      if (gone < 1) {
        c.globalAlpha = 1 - gone;
        c.beginPath(); c.moveTo(-330, -440); c.lineTo(-250, -520); c.lineTo(390, -520); c.lineTo(390, 380); c.lineTo(310, 470); c.lineTo(-330, 470); c.closePath(); put(c, TEAL, 16);
        c.fillStyle = lin(c, -330, -440, 310, 470, [CREAM, TEAL, TEAL, CREAM]); c.fillRect(-330, -440, 640, 910);
        c.beginPath(); c.moveTo(-330, -440); c.lineTo(-250, -520); c.lineTo(390, -520); c.lineTo(310, -440); c.closePath(); c.fillStyle = CREAM; c.fill();
        c.globalAlpha = 1;
      }
      astronaut(c, t, { l: [[-150, 20], [-40, 60]], r: [[150, 20], [40, 60]], ll: [[-50, 250], [-46, 360]], rl: [[50, 250], [46, 360]], face: { tint: gone < 0.5 ? 1 : 0, open: 0.55 + 0.5 * gone, mouth: 0.22, wide: 70 + 5 * Math.sin(t * 70), worry: 1 - gone, look: [0, 0] } });
      if (gone < 1) {
        c.globalAlpha = 1 - gone;
        c.lineWidth = 16; c.strokeStyle = CREAM; c.strokeRect(-330, -440, 640, 910);
        for (const [x, y, l] of [[-280, -330, 220], [-225, -330, 120], [250, 150, 200], [195, 260, 110]]) line(c, [[x, y], [x + 8, y + l]], 24, CREAM);
        for (let i = 0; i < 9; i++) { const l = 60 + 46 * (i % 3); c.beginPath(); c.moveTo(-330 + i * 72, 462); c.lineTo(-296 + i * 72, 462 + l); c.lineTo(-262 + i * 72, 462); c.closePath(); put(c, CREAM, 9); }
        c.globalAlpha = 1;
        c.globalAlpha = 1 - gone;
        const n = Math.floor(clamp(crack / 0.35) * 9);
        for (let q = 0; q < 3; q++) { const p = [[-20 + q * 40, -60]]; for (let i = 1; i <= n; i++) p.push([(q - 1) * i * 40 + 34 * noise(i * 2.2, q * 5), -60 + (q % 2 ? -1 : 1) * i * 48 + 30 * noise(i, q)]); line(c, p, 22, NIGHT); line(c, p, 8, CREAM); }
        c.globalAlpha = 1;
      }
      const fly = ramp(crack, 0.35, 1) + Math.max(0, t - away - 0.1);
      if (fly > 0) for (const [a, v, z, o] of shards) move(c, Math.cos(a) * (240 + 760 * fly * v), Math.sin(a) * (320 + 760 * fly * v), 0.6 + z, o + fly * 5 * (z - 0.5), () => { c.beginPath(); c.moveTo(-34, -20); c.lineTo(30, -42); c.lineTo(44, 26); c.lineTo(-14, 42); c.closePath(); put(c, lin(c, -30, -30, 40, 40, [CREAM, TEAL]), 9); });
    });
  });

  // ---- 5: the thermos. The empty gap in its wall is space, so it has stars in it.
  const thermos = at(3, 'thermos');
  scene('thermos', at(3, 'empty') - 0.5, 0.6, [540, 1000], (c, t) => {
    rays(c, 540, 1010, 20, -t * 0.1, [SUN, FIRE]);
    move(c, 540, 905, 0.94, 0.025 * Math.sin(t * 1.5), () => {
      const cap = 30 * Math.sin(t * 1.7) - 26;
      c.beginPath(); c.roundRect(-190, -640 + cap, 380, 190, [60, 60, 20, 20]); put(c, lin(c, -190, 0, 190, 0, [CREAM, SUN, FIRE, ROSE]), 16);
      for (const y of [-590, -550, -510]) line(c, [[-168, y + cap], [168, y + cap]], 12, ROSE);
      const wall = (g) => { c.beginPath(); c.moveTo(-190 + g, -420 + g * 0.4); c.lineTo(190 - g, -420 + g * 0.4); c.bezierCurveTo(200 - g, -330, 345 - g, -350, 345 - g, -220); c.lineTo(345 - g, 420 - g); c.quadraticCurveTo(345 - g, 480 - g, 280 - g, 480 - g); c.lineTo(-280 + g, 480 - g); c.quadraticCurveTo(-345 + g, 480 - g, -345 + g, 420 - g); c.lineTo(-345 + g, -220); c.bezierCurveTo(-345 + g, -350, -200 + g, -330, -190 + g, -420 + g * 0.4); c.closePath(); };
      wall(0); put(c, lin(c, -345, 0, 345, 0, [TEAL, CREAM, TEAL, NIGHT]), 18);
      wall(34); c.fillStyle = NIGHT; c.fill();
      c.save(); wall(34); c.clip(); c.translate(-540, -930); stars(c, t, [0, 60]); c.restore();
      wall(94); put(c, rad(c, 0, 120, 40, 620, [CREAM, SUN, FIRE, ROSE]), 9, CREAM);
      for (let i = 0; i < 7; i++) for (const s of [-1, 1]) { // the warmth goes out, meets the gap and turns back
        const u = (t * 0.8 + i * 0.29) % 1, x = s * (130 + 108 * Math.sin(Math.PI * u)), y = -230 + i * 100, p = [];
        for (let q = -5; q <= 5; q++) p.push([x + 9 * Math.sin(q * 0.9 + t * 9), y + q * 7]);
        line(c, p, 13, u < 0.5 ? ROSE : CREAM);
      }
      move(c, 0, 95 + 8 * Math.sin(t * 2.6), 0.8, 0.03 * Math.sin(t * 3), () => { astronaut(c, t, { l: [[-150, 10], [-52, -62]], r: [[150, 10], [58, -62]], face: { open: 0.05, smile: 1.1, mouth: 0, wide: 70 } });
        c.beginPath(); c.roundRect(-52, -128, 104, 100, [8, 8, 30, 30]); put(c, lin(c, -50, 0, 50, 0, [CREAM, TEAL]), 12);
        for (const x of [-22, 22]) { const p = []; for (let q = 0; q < 8; q++) p.push([x + 9 * Math.sin(q * 0.9 - t * 6), -142 - q * 9]); line(c, p, 9, CREAM); } });
    });
  });

  // ---- 6: the held breath
  const breath = at(4, 'breath'), worst = at(4, 'worst');
  scene('breath', at(4, 'could') - 0.42, 0.55, [540, 1000], (c, t) => {
    rays(c, 540, 930, 18, t * 0.1, [ROSE, PLUM]);
    rings(c, 540, 930, 480, 50, [NIGHT, TEAL, CREAM]);
    const p = ease(ramp(t, at(4, 'hold') - 0.25, breath + 0.15)), strain = ramp(t, worst - 0.2, worst + 0.8), [x, y] = shake(t, 10 * strain);
    move(c, 540 + x, 930 + y, 1.03 + 0.1 * p, 0.03 * Math.sin(t * 3), () => {
      move(c, 0, 236, 1, 0, () => bust(c));
      head(c, t, { puff: 0.1 + 1.45 * p + 0.06 * Math.sin(t * 22) * strain, open: 1 - 0.1 * p + 0.25 * strain, look: [0.5 * Math.sin(t * 4) * (1 - strain), -0.3 * p], worry: 0.2 + strain, mouth: p > 0.5 ? 0 : 0.3 * (1 - p), wide: mix(56, 24, p), smile: -0.4 * p });
      if (strain > 0) for (let i = 0; i < 3; i++) { const u = (t * 1.5 + i * 0.33) % 1; move(c, 232 + 40 * i, -150 + u * 240, 1, 0.3, () => { c.beginPath(); c.moveTo(0, -38); c.quadraticCurveTo(34, 14, 0, 26); c.quadraticCurveTo(-34, 14, 0, -38); put(c, TEAL, 8); }); }
    });
  });

  // ---- 7: the lungs
  const rips = at(4, 'rips'), swell = at(4, 'swells');
  scene('lungs', at(4, 'air') - 0.52, 0.56, [540, 1100], (c, t) => {
    c.fillStyle = rad(c, 540, 860, 80, 1100, [TEAL, NIGHT]); c.fillRect(0, 0, 1080, 1920);
    stars(c, t);
    const k = 0.78 + 0.05 * Math.sin(t * 5) + 0.36 * ease(ramp(t, swell - 0.05, rips)), torn = spring(t - rips + 0.03, 10), [x, y] = shake(t, 14 * ramp(t, swell, rips) * (1 - 0.6 * ramp(t, rips + 0.3, rips + 0.6)));
    c.beginPath(); c.moveTo(430, 200); c.lineTo(430, 400); c.bezierCurveTo(400, 470, 120, 450, 70, 640); c.lineTo(0, 1500); c.lineTo(0, 1920); c.lineTo(1080, 1920); c.lineTo(1080, 1500); c.lineTo(1010, 640); c.bezierCurveTo(960, 450, 680, 470, 650, 400); c.lineTo(650, 200); c.closePath();
    put(c, lin(c, 0, 380, 0, 1600, [PLUM, NIGHT]), 14, SUN);
    for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { c.beginPath(); c.moveTo(540 + s * 40, 610 + i * 118); c.bezierCurveTo(540 + s * 230, 540 + i * 118, 540 + s * 440 * k, 600 + i * 118, 540 + s * 415, 760 + i * 112); c.lineWidth = 34; c.strokeStyle = PLUM; c.stroke(); c.lineWidth = 14; c.strokeStyle = ROSE; c.stroke(); }
    move(c, 540 + x, 850 + y, 1, 0, () => {
      line(c, [[0, -520], [0, -250]], 96, NIGHT); line(c, [[0, -520], [0, -250]], 66, CREAM);
      for (let i = 0; i < 8; i++) line(c, [[-28, -500 + i * 34], [28, -500 + i * 34]], 9, FIRE);
      for (const s of [-1, 1]) {
        line(c, curve([[0, -262], [s * 60, -200], [s * 130, -110]], 8), 74, NIGHT); line(c, curve([[0, -262], [s * 60, -200], [s * 130, -110]], 8), 46, CREAM);
        move(c, s * 205, 60, k, 0, () => {
          c.scale(s, 1);
          const L = curve([[-120, -270], [-20, -330], [90, -210], [165, 20], [190, 250], [120, 330], [-20, 270], [-140, 230], [-150, 60], [-96, -60], [-130, -170]], 9, true);
          path(c, L, true); put(c, rad(c, -30, -130, 20, 540, [CREAM, SUN, FIRE, ROSE]), 16);
          c.save(); path(c, L, true); c.clip();
          for (const b of [[[-110, -90], [10, -120], [70, -200]], [[-110, -90], [20, 0], [130, 60]], [[-60, -40], [0, 130], [90, 240]], [[-60, -40], [-60, 120], [-90, 210]], [[20, 0], [70, 90], [150, 180]]]) line(c, curve(b, 8), 17, ROSE);
          if (torn > 0) for (const [a, b, w] of [[[-60, -210], [120, -60], 46], [[150, 60], [-60, 190], 60], [[-100, 40], [20, 110], 34]]) {
            const p = [], q = []; for (let i = 0; i <= 8; i++) { const u = i / 8, X = mix(a[0], b[0], u) + (i % 2 ? 15 : -15), Y = mix(a[1], b[1], u) + (i % 2 ? 20 : -20), g = w * torn * Math.sin(Math.PI * u); p.push([X, Y - g]); q.unshift([X, Y + g]); }
            path(c, [...p, ...q], true); put(c, NIGHT, 12, CREAM);
          }
          c.restore();
        });
      }
      if (torn > 0) for (let i = 0; i < 22; i++) { const u = ((t - rips) * 1.3 + i * 0.13) % 1, a = i * 2.4, s = i % 2 ? 1 : -1, r = 60 + 430 * u; disc(c, s * 220 + Math.cos(a) * r, 40 + Math.sin(a) * r, 30 * (1 - u) + 6); put(c, i % 3 ? CREAM : TEAL, 7); }
    });
  });

  // ---- 8: ten, fifteen
  const ten = at(5, 'ten'), fifteen = at(5, 'fifteen');
  scene('ten', at(5, 'then') + 0.02, 0.6, [540, 850], (c, t) => {
    sky(c, t, [540, 860, 1000], [ROSE, PLUM, NIGHT]);
    const u = ramp(t, ten - 0.25, at(5, "you're")), hit = spring(t - ten + 0.12, 9), more = spring(t - fifteen + 0.1, 9);
    disc(c, 540, 860, 470); put(c, PLUM, 18, CREAM);
    c.beginPath(); c.moveTo(540, 860); c.arc(540, 860, 470, -Math.PI / 2, -Math.PI / 2 + TAU * u); c.closePath(); c.fillStyle = rad(c, 540, 860, 60, 480, [SUN, FIRE]); c.fill();
    for (let i = 0; i < 60; i++) { const a = (i / 60) * TAU - Math.PI / 2, l = i % 5 ? 24 : 54; line(c, [[540 + Math.cos(a) * 446, 860 + Math.sin(a) * 446], [540 + Math.cos(a) * (446 - l), 860 + Math.sin(a) * (446 - l)]], i % 5 ? 7 : 13, CREAM); }
    c.beginPath(); c.roundRect(490, 298, 100, 84, 18); put(c, SUN, 14);
    const a = -Math.PI / 2 + TAU * u; line(c, [[540, 860], [540 + Math.cos(a) * 420, 860 + Math.sin(a) * 420]], 26, NIGHT); line(c, [[540, 860], [540 + Math.cos(a) * 415, 860 + Math.sin(a) * 415]], 11, CREAM);
    if (t < ten - 0.13) move(c, 540, 960, 1, 0.12 * Math.sin(t * 9), () => rainbowText(c, '?', 0, 0, 440, 1));
    else if (t < fifteen - 0.1) move(c, 540, 875, 0.6 + 0.4 * hit, 0.04 * Math.sin(t * 4), () => rainbowText(c, '10', 0, 135, 400, 0.4 + 0.6 * hit));
    else move(c, 540, 875, 0.75 + 0.25 * more, 0.04 * Math.sin(t * 4), () => rainbowText(c, '15', 0, 135, 400, 0.4 + 0.6 * more));
  });

  // ---- 9: out cold, and the question
  const cold = at(5, 'cold'), know = at(6, 'how');
  scene('cold', at(5, 'and') - 0.12, 0.55, [540, 820], (c, t) => {
    c.fillStyle = NIGHT; c.fillRect(0, 0, 1080, 1920);
    stars(c, t, [30, 10]);
    giant(c, t, 980, 1840, 760);
    const u = t - cold, q = spring(t - know + 0.05, 7);
    if (q > 0) move(c, 610, 900, q, 0.06 * Math.sin(t * 3), () => rainbowText(c, '?', 0, 0, 700, q));
    move(c, 500 + 26 * u - 260 * q, 830 - 10 * u + 250 * q, 1.02 - 0.42 * clamp(q), -0.5 + 0.34 * u, () =>
      astronaut(c, t, { l: [[-190, -150 + 16 * Math.sin(t * 2)], [-290, -190 + 26 * Math.sin(t * 2 + 1)]], r: [[190, -60], [290, -90 + 26 * Math.sin(t * 2.2)]], ll: [[-90, 260], [-150, 360 + 14 * Math.sin(t * 1.8)]], rl: [[80, 250], [40, 370]], tilt: 0.3 + 0.06 * Math.sin(t * 2), fat: 0.18, face: { open: Math.max(0, 1 - 1.2 * ramp(t, cold - 0.15, cold + 0.1)), mouth: 0.18, wide: 34, worry: 0.3 } }));
    [0, 0.33, 0.66].forEach((o) => { const v = (t * 0.6 + o) % 1; if (t < cold || t > know - 0.1) return; c.globalAlpha = Math.sin(Math.PI * v); c.font = `400 ${70 + 80 * v}px Righteous`; c.textAlign = 'center'; c.lineWidth = 20; c.strokeStyle = NIGHT; const X = 690 + 190 * v + 24 * Math.sin(v * 8), Y = 600 - 260 * v; c.strokeText('z', X, Y); c.fillStyle = SUN; c.fillText('z', X, Y); c.globalAlpha = 1; });
  });

  // ---- 10: 1966
  const y66 = at(6, '1966');
  scene('1966', y66 - 0.6, 0.62, [540, 1050], (c, t) => {
    c.fillStyle = CREAM; c.fillRect(0, 0, 1080, 1920);
    [ROSE, FIRE, SUN, TEAL, NIGHT].forEach((h, i) => { const r = 830 - i * 92; c.beginPath(); c.arc(540, 1060, r, Math.PI, TAU); c.lineTo(540 + r, 1920); c.lineTo(540 - r, 1920); c.closePath(); c.fillStyle = h; c.fill(); });
    c.save(); c.beginPath(); c.arc(540, 1060, 462, Math.PI, TAU); c.lineTo(1002, 1920); c.lineTo(78, 1920); c.clip(); c.fillStyle = lin(c, 0, 600, 0, 1500, [NIGHT, PLUM]); c.fillRect(0, 0, 1080, 1920); stars(c, t);
    const up = ease(ramp(t, y66 - 0.3, y66 + 1.5)); // a rocket on its way
    move(c, 800, 1240 - 640 * up, 0.8, 0.12, () => { for (let i = 0; i < 9; i++) { disc(c, 14 * Math.sin(i * 2 + t * 9), 130 + i * 48, 26 + i * 8); c.fillStyle = [CREAM, SUN, FIRE][i % 3]; c.fill(); } c.beginPath(); c.moveTo(0, -150); c.quadraticCurveTo(70, -60, 46, 110); c.lineTo(-46, 110); c.quadraticCurveTo(-70, -60, 0, -150); put(c, lin(c, -50, 0, 50, 0, [CREAM, SUN]), 12); for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 48, 30); c.lineTo(s * 96, 130); c.lineTo(s * 44, 106); c.closePath(); put(c, FIRE, 11); } disc(c, 0, -30, 22); put(c, TEAL, 9); });
    c.restore();
    c.font = '400 300px Righteous'; c.textAlign = 'center';
    [...'1966'].forEach((d, i) => { const s = spring(t - y66 + 0.12 - i * 0.07, 8); if (s <= 0) return; move(c, 225 + i * 210, 1000 + 10 * Math.sin(t * 4 + i), s, 0, () => rainbowText(c, d, 0, 110, 300, 0.62)); });
  });

  // ---- 11 and 13: the chamber
  const pop = at(6, 'popped'), air = at(7, 'air');
  function chamber(c, t, lit) {
    c.fillStyle = NIGHT; c.fillRect(0, 0, 1080, 1920);
    const m = [[760, TEAL], [690, NIGHT], [670, '#19706f'], [590, NIGHT], [574, TEAL], [500, NIGHT], [486, '#19706f'], [420, NIGHT]];
    m.forEach(([r, h]) => { disc(c, 540, 840, r); c.fillStyle = h === NIGHT ? NIGHT : lin(c, 540 - r, 840 - r, 540 + r, 840 + r, lit ? [CREAM, h, NIGHT] : [h, NIGHT, NIGHT]); c.fill(); });
    disc(c, 540, 840, 410); c.fillStyle = rad(c, 540, 760, 40, 430, lit ? [TEAL, PLUM, NIGHT] : [PLUM, NIGHT]); c.fill();
    for (let i = 0; i < 20; i++) { const a = (i / 20) * TAU; disc(c, 540 + Math.cos(a) * 632, 840 + Math.sin(a) * 632, 17); put(c, lit ? SUN : PLUM, 8); }
    for (const s of [-1, 1]) { c.beginPath(); c.roundRect(540 + s * 300 - 60, 430, 120, 56, 28); put(c, lit ? CREAM : PLUM, 12); }
    c.beginPath(); c.moveTo(-40, 1330); c.lineTo(1120, 1330); c.lineTo(1120, 1960); c.lineTo(-40, 1960); c.closePath(); put(c, lin(c, 0, 1330, 0, 1800, lit ? [TEAL, NIGHT] : [PLUM, NIGHT]), 14);
    for (let i = -6; i <= 6; i++) line(c, [[540 + i * 90, 1344], [540 + i * 260, 1920]], 8, NIGHT);
  }
  scene('chamber', at(6, 'testing') - 0.5, 0.62, [540, 900], (c, t) => {
    chamber(c, t, true);
    const p = t - pop, d = ease(ramp(p, 0, 0.5)), kneel = ease(ramp(p, 0.35, 1.2)), alarm = p > 0 && Math.sin(t * 16) > 0;
    if (alarm) for (const s of [-1, 1]) { disc(c, 540 + s * 300, 458, 62, 36); put(c, FIRE, 12); for (let i = 0; i < 7; i++) { const a = Math.PI + (i / 6) * Math.PI; line(c, [[540 + s * 300 + Math.cos(a) * 88, 446 + Math.sin(a) * 88], [540 + s * 300 + Math.cos(a) * 128, 446 + Math.sin(a) * 128]], 13, SUN); } }
    const X = 560 + (p > 0 ? 12 * Math.sin(t * 40) * (1 - d) : 0), Y = 950 + 130 * kneel, chest = [X + 40, Y - 20];
    const wall = [-20, 700], end = p < 0 ? chest : [mix(chest[0], 200 + 90 * Math.sin(t * 13), d), mix(chest[1], 800 + 170 * Math.sin(t * 17 + 1), d)];
    move(c, X, Y - 20, 1.08, 0.1 * kneel + 0.02 * Math.sin(t * 3), () => astronaut(c, t, { ...between({ l: [[-170, 0], [-190, -130 + 30 * Math.sin(t * 5)]], r: [[160, 20], [180, 140]] }, { l: [[-160, -10], [-60, -230]], r: [[160, -10], [66, -230]], ll: [[-100, 210], [-150, 270]], rl: [[100, 210], [150, 270]] }, d), bare: false, fat: p < 0 ? 0.16 : 0.16 - 0.3 * d + 0.03 * Math.sin(t * 30) * (1 - d), tilt: 0.12 * kneel, face: { who: 'guy', open: p < 0 ? 1 : 1.2 - 0.5 * kneel, worry: p < 0 ? 0 : 1, mouth: p < 0 ? 0 : 0.4, wide: 44, smile: 0.7, look: [p < 0 ? Math.sin(t * 3) * 0.5 : -0.5, 0.2] } }));
    const h = curve([wall, [180, 900 + 40 * Math.sin(t * 2)], p < 0 ? [360, 1050] : [mix(360, 120, d), 1000 + 90 * Math.sin(t * 15)], end], 12);
    line(c, h, 62, NIGHT); line(c, h, 38, FIRE);
    for (let i = 2; i < h.length; i += 3) { const [x, y] = h[i], n = Math.atan2(y - h[i - 1][1], x - h[i - 1][0]) + Math.PI / 2; line(c, [[x - Math.cos(n) * 17, y - Math.sin(n) * 17], [x + Math.cos(n) * 17, y + Math.sin(n) * 17]], 9, SUN); }
    disc(c, ...end, 36); put(c, CREAM, 11);
    if (p > 0) { const n = h.at(-3), a = Math.atan2(end[1] - n[1], end[0] - n[0]); for (let i = 0; i < 12; i++) { const u = (t * 2.6 + i / 12) % 1, b = a + 0.5 * noise(i * 3, 1); disc(c, end[0] + Math.cos(b) * (50 + 330 * u), end[1] + Math.sin(b) * (50 + 330 * u), 14 + 32 * u); c.globalAlpha = 1 - u; put(c, i % 3 ? CREAM : TEAL, 6); c.globalAlpha = 1; }
      const s = clamp(1 - p * 2.4); if (s > 0) move(c, chest[0], chest[1], 1.1 - 0.4 * s, 0, () => { c.beginPath(); for (let i = 0; i < 20; i++) { const a2 = (i / 20) * TAU, r = i % 2 ? 90 : 200; c.lineTo(Math.cos(a2) * r, Math.sin(a2) * r); } c.closePath(); put(c, SUN, 14); }); }
  });

  // ---- 12: the tongue
  const spit = at(6, 'spit'), Q = rng(4), bubbles = Array.from({ length: 34 }, () => [Q(), Q(), Q(), Q()]);
  scene('tongue', spit - 0.66, 0.66, [540, 900], (c, t) => {
    c.fillStyle = rad(c, 540, 700, 200, 1300, [SUN, FIRE, ROSE]); c.fillRect(0, 0, 1080, 1920);
    const open = 0.94 + 0.05 * Math.sin(t * 6);
    move(c, 540, 900, 1.02, 0.015 * Math.sin(t * 4), () => {
      const lips = curve([[-480, -40], [-250, -270], [0, -215], [250, -270], [480, -40], [370, 260 * open], [0, 440 * open], [-370, 260 * open]], 12, true), inside = curve([[-390, -30], [-200, -165], [0, -130], [200, -165], [390, -30], [290, 190 * open], [0, 320 * open], [-290, 190 * open]], 12, true);
      path(c, lips, true); put(c, lin(c, 0, -270, 0, 440, [FIRE, ROSE, PLUM]), 20);
      path(c, inside, true); put(c, NIGHT, 14);
      c.save(); path(c, inside, true); c.clip();
      for (let i = -4; i <= 4; i++) { c.beginPath(); c.roundRect(i * 88 - 41, -230, 82, 172 - Math.abs(i) * 9, 24); put(c, lin(c, 0, -170, 0, -60, [CREAM, CREAM, SUN]), 7); }
      const T2 = curve([[-290, 330], [-250, 100], [-120, 20 + 8 * Math.sin(t * 9)], [0, 46], [120, 20 + 8 * Math.sin(t * 9 + 1)], [250, 100], [290, 330]], 10);
      path(c, [...T2, [290, 600], [-290, 600]], true); put(c, rad(c, -40, 90, 30, 420, [FIRE, ROSE, PLUM]), 14);
      line(c, curve([[0, 70], [10, 170], [0, 330]], 8), 13, PLUM);
      c.restore();
      const heat = ramp(t, spit - 0.2, at(6, 'boiling') + 0.1);
      for (const [a, b, r, o] of bubbles) {
        const u = (t * (0.7 + 0.5 * b) + o) % 1, x = -240 + 480 * a, y0 = 60 + 170 * b + 40 * Math.abs(a - 0.5), size = (18 + 46 * r) * heat;
        if (u < 0.55) { const g = size * Math.sin((u / 0.55) * Math.PI * 0.5); if (g < 2) continue; disc(c, x, y0 - g * 0.6, g); put(c, rad(c, x - g * 0.3, y0 - g, 1, g * 1.5, [CREAM, TEAL]), 7); disc(c, x - g * 0.35, y0 - g, g * 0.2); c.fillStyle = CREAM; c.fill(); }
        else if (u < 0.66) for (let i = 0; i < 6; i++) { const q = i * 1.047; line(c, [[x + Math.cos(q) * size * 1.1, y0 - size * 0.6 + Math.sin(q) * size * 1.1], [x + Math.cos(q) * size * 1.6, y0 - size * 0.6 + Math.sin(q) * size * 1.6]], 9, CREAM); }
      }
      for (let i = 0; i < 6; i++) { const p = [], v = (t * 0.7 + i / 6) % 1; for (let q = 0; q < 12; q++) p.push([-260 + i * 104 + 30 * Math.sin(q * 0.7 - t * 5 + i), 20 - v * 560 - q * 17]); c.globalAlpha = heat * Math.sin(Math.PI * v); line(c, p, 30, NIGHT); line(c, p, 15, CREAM); c.globalAlpha = 1; }
      path(c, curve([[-500, -250], [-300, -400], [0, -345], [300, -400], [500, -250], [280, -290], [0, -262], [-280, -290]], 10, true), true); put(c, lin(c, 0, -400, 0, -260, [PLUM, NIGHT]), 14);
      for (let i = -9; i <= 9; i++) line(c, [[i * 44, -350 - 22 * Math.sin(Math.abs(i) * 0.4)], [i * 48, -286]], 7, PLUM);
    });
  });

  scene('floor', at(7) - 0.36, 0.6, [540, 1100], (c, t) => {
    const fill = ease(ramp(t, air - 0.35, at(7, 'in') + 0.2));
    chamber(c, t, fill > 0.35);
    if (fill > 0) for (let i = 0; i < 15; i++) { // air pours in from both sides
      const s = i % 2 ? 1 : -1, p = [], v = t * 2.2 + i * 0.7, y = 640 + (i * 83) % 640;
      for (let q = 0; q < 16; q++) { const u = q / 15; p.push([540 + s * (620 - 760 * u * fill), y + 60 * Math.sin(u * 5 - v * 2) * u]); }
      const l = p.slice(0, 2 + Math.floor(14 * fill)); line(c, l, 40, NIGHT); line(c, l, 22, [CREAM, TEAL, SUN][i % 3]);
    }
    move(c, 560, 1180, 0.86, 1.5, () => astronaut(c, t, { l: [[-140, 80], [-150, 190]], r: [[150, -60], [190, -170]], bare: false, face: { who: 'guy', open: 0, mouth: 0.1, wide: 34, worry: 0.2 } }));
    move(c, 540, 560, 0.94, 0, () => { // the gauge
      disc(c, 0, 0, 212); put(c, rad(c, -60, -70, 30, 330, [CREAM, CREAM, SUN]), 20);
      for (let i = 0; i <= 10; i++) { const a = -3.7 + (i / 10) * 4.26; line(c, [[Math.cos(a) * 184, Math.sin(a) * 184], [Math.cos(a) * 146, Math.sin(a) * 146]], 13, i < 3 ? ROSE : TEAL); }
      c.fillStyle = NIGHT; c.font = '400 58px Righteous'; c.textAlign = 'center'; c.fillText('AIR', 0, 122);
      const a = -3.7 + 4.0 * fill + 0.05 * Math.sin(t * 24); line(c, [[0, 0], [Math.cos(a) * 158, Math.sin(a) * 158]], 20, FIRE); disc(c, 0, 0, 26); put(c, NIGHT, 0);
    });
  });

  // ---- 14: awake
  const woke = at(7, 'woke');
  scene('awake', woke - 0.52, 0.52, [540, 950], (c, t) => {
    rays(c, 540, 950, 22, t * 0.25, [SUN, CREAM]);
    rings(c, 540, 950, 520, 56, [NIGHT, FIRE, ROSE, TEAL]);
    const w = spring(t - woke + 0.04, 12), gasp = ramp(t, woke, woke + 0.25);
    move(c, 540, 960 - 34 * w, 1.08 + 0.08 * w, 0.03 * Math.sin(t * 9) * w, () => {
      move(c, 0, 236, 1, 0, () => bust(c));
      head(c, t, { who: 'guy', open: Math.max(0, 1.3 * w), mouth: 0.1 + 0.75 * gasp, wide: 60, worry: 0.9 * gasp, look: [0.3 * Math.sin(t * 7), 0] });
    });
    if (w > 0) for (let i = 0; i < 12; i++) { const a = i * 0.524 + 0.2, r = 420 + 90 * w; if (Math.sin(a) < 0.4) line(c, [[540 + Math.cos(a) * r, 930 + Math.sin(a) * r], [540 + Math.cos(a) * (r + 90), 930 + Math.sin(a) * (r + 90)]], 22, NIGHT); }
  });

  // ---- 15: lunch
  const munch = at(7, 'for');
  scene('lunch', at(7, 'went') - 0.22, 0.52, [540, 1000], (c, t) => {
    c.fillStyle = lin(c, 0, 100, 0, 1200, [TEAL, CREAM, SUN]); c.fillRect(0, 0, 1080, 1920);
    disc(c, 540, 760, 420); c.fillStyle = lin(c, 0, 340, 0, 1180, [SUN, FIRE, ROSE]); c.fill();
    for (let i = 0; i < 6; i++) { c.fillStyle = CREAM; c.fillRect(100, 760 + i * 62 + ((t * 14) % 62), 880, 8 + i * 5); }
    [[1080, ROSE, 60], [1190, PLUM, 44], [1300, NIGHT, 30]].forEach(([y, h, a], i) => { c.beginPath(); c.moveTo(-10, 1920); for (let x = -10; x <= 1100; x += 30) c.lineTo(x, y + a * Math.sin(x * 0.006 + i * 2 + t * 0.4)); c.lineTo(1100, 1920); c.fillStyle = h; c.fill(); });
    const bite = ramp(t, munch, munch + 0.12), chew = bite * 15 * (0.5 + 0.5 * Math.sin(t * 19)), near = ease(ramp(t, munch - 0.4, munch - 0.03));
    move(c, 540, 860, 1, 0.02 * Math.sin(t * 5), () => {
      move(c, 0, 236, 1, 0, () => bust(c));
      head(c, t, { who: 'guy', open: bite > 0.5 ? 0.05 : 1, smile: 1, mouth: bite > 0.5 ? 0.02 : 0.2 + 0.7 * near, wide: 70, puff: 0.75 * bite, chew, worry: -0.4, look: [0, 0.7] });
      const y = mix(430, 262, near) + 150 * ease(ramp(t, munch + 0.08, munch + 0.36));
      for (const q of [-1, 1]) arm(c, [q * 405, 250], [q * 590, 450], [q * 262, y + 20], 118);
      move(c, 0, y, 1.06, 0.03 * Math.sin(t * 7), () => { // the sandwich
        const slab = (y0, h, ink, wob, r = 20) => { c.beginPath(); c.roundRect(-250, y0, 500, h, r); put(c, ink, 13); if (wob) { c.beginPath(); for (let i = 0; i <= 12; i++) c.lineTo(-262 + i * 43.6, y0 + h * 0.5 + (i % 2 ? 26 : -8)); c.lineWidth = 34; c.strokeStyle = NIGHT; c.stroke(); c.lineWidth = 20; c.strokeStyle = ink; c.stroke(); } };
        slab(84, 66, lin(c, -250, 0, 250, 0, [SUN, CREAM, FIRE])); slab(54, 34, ROSE); slab(22, 24, TEAL, true); slab(-4, 28, SUN);
        c.beginPath(); c.moveTo(-250, 0); c.quadraticCurveTo(-250, -112, -110, -112); c.lineTo(110, -112); c.quadraticCurveTo(250, -112, 250, 0); c.closePath(); put(c, lin(c, -250, -100, 250, 10, [CREAM, SUN, FIRE]), 13);
        if (bite > 0) { c.beginPath(); c.rect(-300, -127, 600, 400); c.clip(); for (const [x, r] of [[-52, 46], [0, 52], [52, 46]]) { disc(c, x, -116, r * bite, r * 1.6 * bite); put(c, CREAM, 10); } c.fillStyle = CREAM; c.fillRect(-108, -190, 216, 72); }
      });
      if (bite > 0) for (let i = 0; i < 9; i++) { const u = (t * 1.6 + i / 9) % 1; disc(c, (i - 4) * 46, y - 60 + 430 * u * u, 11); put(c, i % 2 ? SUN : CREAM, 6); }
    });
  });

  // ---- 16: alone
  const two = at(8, 'two'), alone = at(8);
  scene('alone', alone - 0.3, 0.66, [430, 1300], (c, t) => {
    sky(c, t, [880, 640, 620], [PLUM, NIGHT]);
    const u = ramp(t, alone - 0.3, at(8, 'still'));
    ball(c, 890, 400 + 20 * u, 92, CREAM, SUN);
    giant(c, t, 430 - 40 * u, 1560 - 60 * u, 800);
    const small = mix(0.62, 0.34, ease(ramp(t, alone - 0.2, two - 0.2))), s = spring(t - two + 0.12, 8);
    move(c, 560 + 50 * Math.sin(t * 0.7), 790 - 60 * u, small, 0.35 + 0.25 * Math.sin(t * 0.9), () => astronaut(c, t, { l: [[-170, -140], [-230, -250 + 50 * Math.sin(t * 8)]], r: [[170, -140], [230, -250 - 50 * Math.sin(t * 8)]], ll: [[-90, 240], [-130, 350]], rl: [[90, 240], [60, 370]], face: { open: 1.1, mouth: 0.5, wide: 50, worry: 1 } }));
    if (s > 0) { const left = Math.max(0, 120 - Math.floor(Math.max(0, t - two - 0.35) * 14)); move(c, 540, 1130, 0.5 + 0.5 * s, 0.03 * Math.sin(t * 5), () => rainbowText(c, `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`, 0, 100, 290, 0.8 * s)); }
  });
  scene('again', at(8, 'still') - 0.5, 0.56, [540, 1000], (c, t) => hook(c, t - T));

  const L = (s, from, to) => [s, from, to];
  return film(W, H, scenes, lettering({
    words, many: 4,
    title: { rows: [['Would your', CREAM], ['head explode', SUN], ['in space?', CREAM]], until: boom + 0.1, again: T - 0.42 },
    labels: [
      L('the wall of a thermos is empty, like space', at(3, 'empty') + 0.1, at(4) - 0.2),
      L('passed out in 12 to 15 seconds', fifteen + 0.1, at(5, "you're") - 0.02),
      L('NASA, Houston, 14 December 1966', at(6, 'spacesuit'), spit - 0.35),
    ],
  }));
}
