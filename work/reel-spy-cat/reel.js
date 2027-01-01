// "Why did the CIA bug a cat?", the first Buried File video. Fifteen sheets of one case file; the cat and the red gear come
// back again and again. Every time comes from the word it belongs to.
import { clock, film, track, ramp, pop, sheet, look, put, piece, scrap, strip, tag, stamp, pencil, ring, question, line, RED, INK, PAPER, WHITE, MANILA } from '/tools/styles/paper/paper.js';
import { CHEST, frontCat, sideCat, talker, suit, sitter, bench, tree, crown, van, wheel, cab, mic, box, recorder, mug } from '/tools/styles/paper/cast.js';
import { curve, clamp, mix, noise } from '/tools/styles/lib.js';

const once = (f) => { let v; return () => (v ??= f()); };
const talk = (t, on, off) => (t > on && t < off ? clamp(0.5 + 1.1 * noise(t * 7.3, 4)) : 0);
const fly = (t, a, d, p, q, up = 160) => { const u = ramp(t, a, a + d); return [mix(p[0], q[0], u), mix(p[1], q[1], u) - up * 4 * u * (1 - u), u]; };
const tickMark = (x, y, k) => curve([[-90, 0], [-30, 80], [120, -130]], 14).map(([a, b]) => [x + a * k, y + b * k]);
const dashes = (c, pts, w, color, gap = [26, 20]) => { c.save(); c.setLineDash(gap); line(c, pts, w, color); c.restore(); };
const ground = (h, fill) => scrap(1500, h, fill, undefined, 14);

export function build(W, H, words, T) {
  const at = clock(words);
  const cat = once(frontCat), walker = once(sideCat), MIC = once(mic), BOX = once(box), SUIT = once(suit),
    officer = once(() => talker({ hair: 40 }));
  const coil = once(() => piece(200, 200, (g) => { for (let i = 0; i < 3; i++) { g.strokeStyle = WHITE; g.lineWidth = 17; g.beginPath(); g.arc(100, 100, 48 + i * 16, 0, 6.3); g.stroke(); } for (let i = 0; i < 3; i++) { g.strokeStyle = RED; g.lineWidth = 9; g.beginPath(); g.arc(100, 100, 48 + i * 16, 0, 6.3); g.stroke(); } }));
  const CAT = [540, 1236, 1.1], HEART = [540, 1236 + CHEST * 1.1];

  // 1 and 15: the cat, the microphone and the title. t runs through 0 when the video starts again.
  const title = once(() => [strip('WHY DID THE CIA', 118), strip('BUG A CAT?', 140, RED, '#fff')]);
  const opening = (again) => () => {
    const open = again ? () => 0 : track([0, 0, 0], [1.72, 0.3, 1], [2.55, 0.26, 0]);
    return (c, t, s) => {
      sheet(c, 'folder');
      if (again) (t -= T), (s -= T);
      const u = again ? 0 : ramp(t, 1.5, 1.98), [x, y] = fly(t, 1.5, 0.48, [905, 1130], HEART, 210), gulp = again ? 0 : 0.035 * Math.sin(ramp(t, 2.5, 2.95) * Math.PI);
      look(c, [540, 960, 1 + 0.012 * Math.min(s, 0) + 0.014 * Math.max(s, 0)]);
      const small = (g) => put(g, MIC(), 0, CHEST, { k: 0.52, a: 0.1, lift: 0.4 });
      cat()(c, CAT[0], CAT[1], CAT[2] * (1 + gulp), {
        gaze: again ? [mix(-0.9, 0.55, ramp(t, -1.1, -0.75)), 0.25] : t > 2.55 ? [0, 0.1] : [0.55 * (1 - u), 0.25 + 0.7 * u], tilt: again ? 0.04 : 0.04 - 0.1 * ramp(t, 2.5, 2.8),
        lid: Math.abs(t - 0.75) < 0.07 || Math.abs(t - 2.8) < 0.1 ? 1 : 0, open: open(t), wag: 0.13 * Math.sin(t * 3.4), hold: u >= 1 ? small : null,
      });
      if (u < 1) {
        pencil(c, ring(905, 1130, 128, 215), 13, u > 0 ? 1 - u * 2 : 1);
        put(c, MIC(), x, y, { k: mix(0.98, 0.57, u), a: 0.16 + 0.06 * Math.sin(t * 5) - 0.1 * u });
      }
      const k = again ? pop(t, -1.15, 0.26) : 1, [a, b] = title();
      if (k > 0.02) { put(c, a, 540, 212, { a: -0.022, k, still: true }); put(c, b, 548, 372, { a: 0.016, k: again ? pop(t, -1.02, 0.26) : 1, still: true }); }
    };
  };

  // 2: two men on a bench, and nobody looks at the cat
  const park = () => {
    const B = bench(), L = sitter(true), R = sitter(false), l = talker({ hat: true, glasses: true }), r = talker({ hat: true, moustache: true }), t1 = tree(1), t2 = tree(5), lawn = ground(900, '#4b5337'), path = ground(700, '#a48a60'), grass = ground(420, '#363c27'), year = strip('THE 1960s', 130, RED, '#fff');
    return (c, t, s) => {
      sheet(c, 'news');
      look(c, [540, 960, 1.02 + 0.012 * (s - 3.5)]);
      put(c, t1, 120, 700, { k: 1.05 }); put(c, t2, 985, 720, { k: 1.0 });
      put(c, lawn, 540, 1640, { still: true }); put(c, path, 540, 1650, { still: true, a: 0.012 }); put(c, grass, 540, 1890, { still: true, a: -0.02 });
      put(c, B, 540, 1020, { k: 1.06 });
      const lean = 0.09 * ramp(t, 4.2, 4.6), a = talk(t, 4.3, 5.7), b = talk(t + 9, 14.6, 16.6);
      put(c, L, 320, 960); put(c, R, 760, 960);
      l(c, 320, 706, 0.8, { a: lean + 0.02 * Math.sin(t * 3), jaw: a }); r(c, 760, 706, 0.8, { a: -lean + 0.02 * Math.sin(t * 2.6 + 1), jaw: b });
      const x = mix(-420, 1000, clamp((t - at(2, 'nobody') + 0.45) / 2.0));
      walker()(c, x, 1352, 0.86, { step: x / 105, wag: 0.12 * Math.sin(t * 4), nod: -0.04 });
      put(c, year, 540, 236, { k: pop(t, at(2, 'sixties') - 0.05, 0.26), a: -0.03, still: true });
    };
  };

  // 3: where the gear goes
  const EAR = [757, 735], NECK = [622, 905], WIRE = curve([[622, 905], [560, 868], [460, 852], [380, 862], [346, 924], [236, 892], [165, 792], [175, 672], [135, 592]], 12);
  const gear = () => {
    const head = strip('SUBJECT: 1 CAT', 120), names = [tag('microphone', 'in the ear'), tag('transmitter', 'under the skin'), tag('antenna', 'through the fur')], flap = piece(150, 116, (g) => { g.fillStyle = WHITE; g.fillRect(0, 0, 150, 116); g.strokeStyle = '#c9c1a8'; g.lineWidth = 3; g.strokeRect(10, 10, 130, 96); });
    const m = at(3, "mic's"), x = at(3, "transmitter's"), w = at(3, "antenna's"), cam = track([0, 0, [560, 960, 1, 0]], [m + 0.3, 0.6, [742, 860, 1.62, 0.02]], [x + 0.2, 0.5, [620, 960, 1.62, -0.02]], [w + 0.75, 0.75, [530, 950, 1.06, 0]]);
    return (c, t, s) => {
      sheet(c, 'cream');
      look(c, cam(s));
      c.strokeStyle = 'rgba(95,106,60,.30)'; c.lineWidth = 2;
      for (let i = -4; i < 28; i++) { c.beginPath(); c.moveTo(i * 60, -400); c.lineTo(i * 60, 2300); c.moveTo(-300, i * 90 - 100); c.lineTo(1400, i * 90 - 100); c.stroke(); }
      put(c, head, 540, 270, { a: -0.018, still: true });
      const open = track([0, 0, 0], [x + 0.18, 0.2, 1], [x + 0.95, 0.22, 0])(t), into = fly(t, x + 0.1, 0.42, [1010, 1080], NECK, 60);
      walker()(c, 560, 1200, 1, {
        gait: 0, wag: 0.05 * Math.sin(t * 2.2), nod: 0.03 * Math.sin(t * 2) + 0.05 * pop(t, at(3, 'ear'), 0.3),
        over: (g) => {
          if (open < 0.02 && t > x + 0.9) dashes(g, [[-13, -352], [137, -352], [137, -238], [-13, -238], [-13, -352]], 7, RED, [16, 13]);
          if (open < 0.02) return;
          g.save(); g.beginPath(); g.rect(-13, -353, 150, 116); g.clip(); g.fillStyle = '#7d120d'; g.fillRect(-13, -353, 150, 116); if (into[2] >= 1) put(g, BOX(), 62, -295, { k: 0.52, lift: 0.4 }); g.restore();
          put(g, flap, -13, -295, { kx: Math.cos(open * 2.6), pin: [-75, 0], still: true, lift: 0.6 });
        },
      });
      if (t > x && into[2] < 1) put(c, BOX(), into[0], into[1], { k: mix(1, 0.52, into[2]), a: 0.2 * (1 - into[2]) });
      const [X, Y, u] = fly(t, m - 0.05, 0.42, [1120, 560], EAR, 60);
      if (t > m - 0.05) put(c, MIC(), X, Y, { k: mix(0.8, 0.3, u), a: mix(0.9, 0.35, u) });
      pencil(c, ring(EAR[0], EAR[1], 66, 78), 9, ramp(t, at(3, 'ear') - 0.05, at(3, 'ear') + 0.3));
      pencil(c, WIRE, 11, ramp(t, w + 0.02, w + 0.95));
      const far = ramp(t, w, w + 0.6), z = mix(0.72, 1, far);
      put(c, names[0], mix(824, 830, far), mix(622, 560, far), { k: z * pop(t, at(3, 'ear'), 0.24), a: 0.03, still: true });
      put(c, names[1], mix(640, 800, far), mix(1068, 1120, far), { k: z * pop(t, at(3, 'skin') - 0.1, 0.24), a: -0.03, still: true });
      put(c, names[2], 330, 480, { k: pop(t, at(3, 'woven') + 0.2, 0.24), a: -0.02, still: true });
    };
  };

  // 4: the tape turns
  const works = () => {
    const R = recorder(), good = at(4, 'gear');
    return (c, t, s) => {
      sheet(c, 'kraft');
      look(c, [540, 960, 1 + 0.03 * (s - 14.9)]);
      const cord = curve([[540, 1240], [420, 1330], [250, 1290], [180, 1120], [190, 520], [260, 400]], 12);
      line(c, cord, 20, WHITE); line(c, cord, 12, INK);
      put(c, MIC(), 262, 330, { a: 0.5 + 0.05 * Math.sin(t * 4), k: 0.9 });
      R(c, 560, 850, 1.05, t, clamp(0.5 + 0.55 * noise(t * 6, 2)));
      pencil(c, tickMark(560, 850, 2.6), 36, ramp(t, good + 0.1, good + 0.38));
    };
  };

  // 5: where it was meant to go, and where it went
  const map = () => {
    const tops = [1, 2, 3].map(crown);
    const seat = piece(200, 90, (g) => { g.fillStyle = WHITE; g.fillRect(0, 0, 200, 90); g.fillStyle = INK; for (let i = 0; i < 3; i++) g.fillRect(10, 12 + i * 24, 180, 17); }), start = [170, 1240], goal = [840, 470];
    const roam = curve([start, [330, 1130], [560, 1260], [840, 1210], [930, 980], [720, 860], [430, 960], [200, 860], [160, 600], [330, 430], [560, 560], [500, 760], [330, 700], [420, 300], [200, 250]], 16), plan = tag('the plan'), a = at(4, 'just') - 0.05, b = at(4, 'like') + 0.35;
    return (c, t, s) => {
      sheet(c, 'folder');
      look(c, [540, 960, 1.03, 0.02 * Math.sin(s)]);
      for (const [p, w] of [[[[-60, 1330], [260, 1180], [560, 900], [840, 560], [1140, 300]], 120], [[[-60, 420], [300, 560], [560, 900], [760, 1200], [1140, 1290]], 96]]) { line(c, curve(p, 14), w + 16, WHITE); line(c, curve(p, 14), w, '#cfc39a'); }
      [[90, 960], [360, 1330], [620, 1090], [980, 1130], [990, 760], [660, 330], [90, 300], [470, 230], [250, 760], [1000, 160]].forEach(([x, y], i) => put(c, tops[i % 3], x, y, { k: 0.8 + 0.12 * (i % 4) }));
      put(c, seat, ...goal, { a: -0.7 }); pencil(c, ring(...goal, 130, 110), 11, 1);
      dashes(c, [start, [goal[0] - 80, goal[1] + 92]], 11, INK);
      put(c, plan, 640, 650, { a: -0.86, k: 0.85, still: true });
      const u = clamp((t - a) / (b - a)), i = Math.min(roam.length - 2, Math.floor(u * (roam.length - 1))), [x, y] = roam[i], dir = roam[i + 1][0] >= x ? 1 : -1;
      pencil(c, roam, 14, u);
      c.save(); c.translate(x, y + 50); c.scale(dir, 1); walker()(c, 0, 0, 0.5, { step: u * 16, gait: u < 1 ? 1 : 0 }); c.restore();
    };
  };

  // 6: because it's a cat
  const shove = () => {
    const M = mug('CIA'), table = scrap(1300, 900, '#c4a677', undefined, 5), notes = scrap(520, 420, WHITE, (g) => { g.fillStyle = INK; g.font = '400 52px "Special Elite"'; g.fillText('field test', 0, -110); g.font = '400 36px "Special Elite"'; ['cat went: wherever', 'cat listened: no'].forEach((l, i) => g.fillText(l, 0, -20 + i * 62)); }), hit = at(4, 'cat', 2) + 0.05, reach = track([0, 0, 0.42], [hit, 0.5, 1.2]);
    return (c, t, s) => {
      sheet(c, 'red');
      look(c, [540, 960, 1.02 + 0.03 * (s - 18.5)]);
      const a = reach(t), fall = Math.max(0, t - hit + 0.06), tip = 548 + 345 * Math.sin(a), mx = Math.max(815, tip + 88) + 170 * fall;
      cat()(c, 450, 1290, 1.12, { gaze: t > hit + 0.1 ? [0, 0.1] : [0.1, 0.15], tilt: -0.05 - 0.05 * ramp(t, hit, hit + 0.3), wag: 0.12 * Math.sin(t * 5), lid: Math.abs(t - hit - 0.45) < 0.09 ? 1 : 0, arm: { at: [88, -40], a: a } });
      put(c, table, 258, 1636, { still: true }); put(c, notes, 330, 1730, { a: -0.09, still: true });
      put(c, M, mx, 1078 + 2600 * fall * fall, { a: 5 * fall, k: 0.98 });
    };
  };

  // 7: the cat is gone from the page
  const gone = () => {
    const shade = (s) => { const g = s.cv.getContext('2d'); return piece(s.w, s.h, (q) => { q.drawImage(g.canvas, 0, 0, s.w, s.h); q.globalCompositeOperation = 'source-in'; q.fillStyle = '#23130d'; q.fillRect(0, 0, s.w, s.h); }); }, { head, body } = cat(), h = shade(head), b = shade(body);
    return (c, t, s) => {
      sheet(c, 'folder');
      look(c, [540, 960, 1 + 0.02 * (s - 20)]);
      c.save(); c.translate(CAT[0], CAT[1]); c.scale(CAT[2], CAT[2]);
      for (const [q, x, y] of [[b, 0, 0], [h, 0, -440]]) { c.save(); c.shadowColor = WHITE; c.shadowBlur = 0; for (const [i, j] of [[5, 7], [-4, -4]]) { c.shadowOffsetX = i * (W / 1080); c.shadowOffsetY = j * (W / 1080); c.drawImage(q.cv, x - q.w / 2, y - q.h / 2, q.w, q.h); } c.restore(); }
      for (const [q, x, y] of [[b, 0, 0], [h, 0, -440]]) c.drawImage(q.cv, x - q.w / 2, y - q.h / 2, q.w, q.h);
      c.restore();
      const w = at(5, 'happened');
      pencil(c, question(540, 1000, 2.2), 42, ramp(t, w - 0.1, w + 0.4));
      if (t > w + 0.42) pencil(c, [[534, 1262], [546, 1266], [540, 1274]], 54, 1);
    };
  };

  // 8 and 10: the man who told the story
  const photo = once(() => { const p = piece(900, 1130, (g) => { g.fillStyle = WHITE; g.fillRect(0, 0, 900, 1130); const q = g.createLinearGradient(0, 0, 900, 1000); q.addColorStop(0, '#8f8b80'); q.addColorStop(1, '#5c5950'); g.fillStyle = q; g.fillRect(34, 34, 832, 1000); }); return p; });
  const man = (c, t, jaw, a = 0) => {
    put(c, photo(), 540, 850, { a: 0.012, still: true });
    c.save(); c.beginPath(); c.rect(124, 300, 832, 1016); c.clip();
    put(c, SUIT(), 540, 1130, { k: 1.12 });
    officer()(c, 540, 925, 1.42, { a, jaw });
    c.save(); c.translate(540, 925); c.rotate(a); c.fillStyle = INK; c.fillRect(-172, -364, 344, 98); c.restore();
    c.restore();
  };
  const witness = () => {
    const who = tag('ex-CIA officer', 'told the story');
    return (c, t, s) => { sheet(c, 'kraft'); look(c, [540, 960, 1.02 + 0.03 * (s - 21), -0.015]); man(c, t, talk(t, 21.6, 30), 0.03 * Math.sin(t * 4)); put(c, who, 400, 214, { k: pop(t, at(5, 'guy') - 0.3, 0.24), a: -0.03, still: true }); };
  };
  const joke = () => {
    const S = stamp('JOKE', 330), src = tag('“meant to be a joke”', 'cia.gov, Spy Cats: Acoustikitty'), hit = at(6, 'joking'), q = at(6, 'true');
    return (c, t, s) => {
      const shake = t > hit ? 14 * Math.exp(-(t - hit) * 9) : 0;
      sheet(c, 'kraft');
      look(c, [540 + shake * noise(t * 30, 1), 960 + shake * noise(t * 30, 2), 1.02 + 0.02 * (s - 25), 0.012]);
      const laugh = t > hit ? 0.55 + 0.45 * Math.sin((t - hit) * 26) : 0;
      man(c, t, laugh, 0.02 * Math.sin(t * 3) - 0.12 * ramp(t, hit, hit + 0.2));
      const off = 1 - ramp(t, hit - 0.25, hit);
      if (off > 0.05) { pencil(c, question(830, 560, 1.5), 28, ramp(t, q - 0.15, q + 0.25) * off); if (t > q + 0.27) pencil(c, [[826, 744], [834, 748], [830, 752]], 40, off); }
      put(c, src, 540, 214, { k: pop(t, at(6, 'cia'), 0.24), a: -0.02, still: true });
      if (t > hit - 0.1) { c.save(); c.globalAlpha = 0.93 * ramp(t, hit - 0.1, hit - 0.03); put(c, S, 540, 1010, { a: -0.2, k: 1 + 0.9 * (1 - ramp(t, hit - 0.1, hit + 0.02)), lift: 0, still: true }); c.restore(); }
    };
  };

  // 9: the van, the cab and a cat made of paper
  const crash = () => {
    const V = van(), C = cab(), WH = wheel(), road = ground(1000, '#2b2a26'), kerb = ground(500, '#8d887a'), t1 = tree(3), hit = at(5, 'ran') + 0.05, door = piece(120, 330, (g) => { g.fillStyle = WHITE; g.fillRect(0, 0, 120, 330); g.fillStyle = '#57544c'; g.fillRect(8, 8, 104, 314); g.fillStyle = '#1a1916'; g.fillRect(24, 34, 72, 96); });
    return (c, t, s) => {
      const near = t > hit - 0.25 && t < hit + 0.5 ? 9 : 0;
      sheet(c, 'news');
      look(c, [540 + near * noise(s * 28, 1), 960 + near * noise(s * 28, 2), 1.02]);
      put(c, t1, 960, 640, { k: 1.1 });
      put(c, road, 540, 1620, { still: true }); put(c, kerb, 540, 1850, { still: true, a: 0.01 });
      dashes(c, [[-100, 1350], [1200, 1350]], 14, WHITE, [110, 80]);
      const x = mix(330, 790, clamp((t - at(5, 'got') + 0.1) / 1.4)), up = Math.max(0, t - hit);
      
      put(c, V, 160, 900, { k: 1.04 });
      for (const X of [190, 720]) put(c, WH, 160 + (X - 450) * 1.04, 900 + (396 - 235) * 1.04, { k: 1.04, lift: 0.4 });
      put(c, door, 612, 885, { pin: [-60, 0], kx: mix(0.08, 0.95, ramp(t, at(5, 'got') - 0.25, at(5, 'got') + 0.1)), k: 1.02, still: true });
      if (!up) { c.save(); c.beginPath(); c.rect(622, 0, 900, 1920); c.clip(); walker()(c, x, 1262, 0.82, { step: x / 95 }); c.restore(); }
      const cx = 1720 - 2350 * clamp((t - hit + 0.48) / 1.15), dip = 5 * Math.sin(t * 25);
      put(c, C, cx, 1050 + dip, { k: 1.06, lift: 1.4 });
      for (const X of [196, 770]) put(c, WH, cx + (X - 490) * 1.06, 1050 + (340 - 215) * 1.06, { a: -t * 14, k: 1.04, lift: 0.4 });
      if (up) { // flat as a sheet of paper, turning over as it comes down
        const y = 1080 - 1900 * up + 2050 * up * up * (up < 0.46 ? 1 : 0.46 / up) + (up > 0.46 ? 330 * (up - 0.46) : 0);
        c.save(); c.translate(780 - 330 * up + 70 * Math.sin(up * 7), y - 60); c.rotate(0.5 * Math.sin(up * 6) - 0.4 * up); c.scale(1, Math.cos(up * 6.2) || 0.02); walker()(c, 0, 190, 0.86, { gait: 0, wag: 0.4 }); c.restore();
      }
    };
  };

  // 11: everything comes out again
  const undone = () => {
    const a = at(6, 'took'), open = track([0, 0, 0], [a, 0.24, 1], [at(6, 'cat') - 0.02, 0.26, 0]), fine = at(6, 'fine'), out = [[MIC, a - 0.02, [135, 1010], 0.85, -0.3], [BOX, a + 0.2, [945, 1130], 0.95, 0.15], [coil, a + 0.42, [945, 900], 1.05, 0.4]], ok = tag('unharmed', 'says the CIA');
    return (c, t, s) => {
      sheet(c, 'folder');
      look(c, [540, 960, 1 + 0.02 * (s - 28)]);
      const joy = ramp(t, fine - 0.4, fine - 0.2);
      cat()(c, CAT[0], CAT[1] - 26 * Math.abs(Math.sin(joy * 6.28)), CAT[2], { gaze: [0.5 * Math.sin(t * 5), 0.8], open: open(t), wag: 0.2 * Math.sin(t * 6), happy: joy, lid: joy, tilt: 0.09 * joy });
      for (const [what, on, to, k, turn] of out) { if (t < on) continue; const [x, y, u] = fly(t, on, 0.36, HEART, to, 170); put(c, what(), x, y, { k: mix(0.45, k, u), a: turn * u + 2 * (1 - u) * turn, lift: 1 + 1.5 * u * (1 - u) }); }
      put(c, ok, 540, 262, { k: pop(t, fine - 0.1, 0.24), a: -0.025, still: true });
    };
  };

  // 12: the memo itself. Words and gaps as in the released copy; a number is a gap that long in letters.
  const TEXT = [
    ['MEMORANDUM FOR:', 14], [], ['SUBJECT:', 5, 'Views on Trained Cats', 6], ['              for', 9, 'Use'], [],
    ['    1.  Our final examination of trained cats', 8], ['for', 9, 'use in the', 17, 'convinced'], ['us that the program would not lend itself in a practical'], ['sense to our highly specialized needs.  Repeated checks'], ['on the state of training and equipment showed us that it'], ['was indeed possible to train', 26], [54], ['locations; we were not able to visualize', 13], [8, 'use for this technique under conditions that'], ['prevail', 14], ['    2.  We have satisfied ourselves that it is indeed'], ['possible', 45], [42, 'This is in'], ['itself a remarkable scientific achievement.  Knowing that'], ['cats can indeed be trained to move short distances', 5],
  ];
  const memo = () => {
    const P = [900, 1240], CH = 13.9, LH = 47, X0 = 62, Y0 = 170, holes = [];
    TEXT.forEach((l, i) => { let x = 0; for (const p of l) { if (typeof p === 'number') { holes.push([X0 + (x + 1) * CH, Y0 + i * LH - 31, p * CH, 42]); x += p + 2; } else x += p.length; } });
    const page = piece(...P, (g) => {
      g.fillStyle = '#f6f0dd'; g.fillRect(0, 0, ...P); g.fillStyle = INK; g.font = '400 25px "Special Elite"';
      TEXT.forEach((l, i) => { let x = 0; for (const p of l) { if (typeof p === 'number') { x += p + 2; continue; } [...p].forEach((ch, n) => g.fillText(ch, X0 + (x + n) * CH, Y0 + i * LH)); x += p.length; } });
      for (const [x, y, w, h] of holes) { g.fillStyle = '#5d0f0b'; g.fillRect(x, y, w, h); g.fillStyle = 'rgba(10,2,1,.55)'; g.fillRect(x, y, w, 9); g.fillRect(x, y, 7, h); }
      g.fillStyle = '#6a6250'; g.font = '400 24px "Special Elite"'; g.fillText('3-67', 800, 70);
    });
    const slips = holes.map(([x, y, w, h], i) => ({ x: x + w / 2 - P[0] / 2, y: y + h / 2 - P[1] / 2, s: piece(w + 6, h + 6, (g) => { g.fillStyle = '#f1e9d2'; g.fillRect(0, 0, w + 6, h + 6); g.fillStyle = '#4b463a'; for (let q = 10; q < w - 8; q += 15) g.fillRect(q, 12 + 3 * noise(q, i), 10, 19); }) }));
    const cover = piece(960, 1300, (g) => { g.fillStyle = '#b3a273'; g.fillRect(0, 0, 960, 1300); g.fillStyle = MANILA; g.fillRect(5, 5, 950, 1290); g.strokeStyle = 'rgba(90,74,34,.4)'; g.lineWidth = 4; g.strokeRect(28, 28, 904, 1244); }), inner = piece(960, 1300, (g) => { g.fillStyle = '#c9bc90'; g.fillRect(0, 0, 960, 1300); });
    const label = scrap(640, 250, WHITE, (g) => { g.fillStyle = INK; g.font = '400 92px Anton'; g.fillText('TRAINED CATS', 0, 6); g.font = '400 46px "Special Elite"'; g.fillStyle = '#6a6250'; g.fillText('CIA, 1967', 0, 78); }, 5);
    const S = stamp('1967', 200), src = tag('CIA memo, March 1967', 'National Security Archive'), secret = stamp('RELEASED', 140);
    const o = at(7, 'this') + 0.12, y = at(7, '1967'), v = at(7, 'views'), l = at(7, 'whole'), cam = track([0, 0, [540, 930, 0.97, -0.02]], [o + 0.6, 0.5, [540, 900, 1.02, 0]], [v + 0.25, 0.6, [505, 500, 1.72, 0.015]], [l + 0.1, 0.55, [540, 900, 1.06, -0.01]]);
    return (c, t, s) => {
      sheet(c, 'dusk');
      look(c, cam(s));
      put(c, inner, 550, 900, { still: true, a: 0.01 });
      put(c, page, 540, 890, { still: true });
      slips.forEach((q, i) => {
        const f = t - l - 0.02 - 0.055 * i, d = Math.max(0, f);
        put(c, q.s, 540 + q.x + 90 * Math.sin(d * 5 + i) * Math.min(1, d * 2), 890 + q.y + 1500 * d * d, { a: d * (i % 2 ? 1.6 : -1.3), still: !d, lift: d ? 1 : 0.25 });
      });
      pencil(c, [[330, 554], [520, 562], [646, 552]], 9, ramp(t, v + 0.1, v + 0.75));
      if (t > y - 0.08 && t < l + 3) { c.save(); c.globalAlpha = 0.9; put(c, S, 780, 322, { a: -0.1, k: 0.66 + 0.7 * (1 - ramp(t, y - 0.08, y + 0.03)), lift: 0, still: true }); c.restore(); }
      const turn = Math.cos(ramp(t, o - 0.1, o + 0.42) * Math.PI);
      if (turn > -0.98) { put(c, turn > 0 ? cover : inner, 70, 900, { pin: [-480, 0], kx: turn, still: true, lift: 1.4 }); if (turn > 0.03) { c.save(); c.translate(70, 900); c.scale(turn, 1); put(c, label, 480, -260, { a: -0.02, still: true }); put(c, secret, 500, 180, { a: -0.18, lift: 0, still: true }); c.restore(); } }
      put(c, src, 420, 196, { k: pop(t, at(7, 'real'), 0.24) * (1 - ramp(t, v - 0.35, v - 0.15)), a: -0.02, still: true });
    };
  };

  // 13: short distances
  const short = () => {
    const quote = scrap(960, 440, WHITE, (g) => { g.fillStyle = INK; g.font = '400 86px "Special Elite"'; ['“cats can indeed be', 'trained to move', 'short distances”'].forEach((l, i) => g.fillText(l, 0, -88 + i * 124)); }, 8), src = tag('CIA memo, March 1967', 'National Security Archive');
    const rule = piece(1300, 130, (g) => { g.fillStyle = WHITE; g.fillRect(0, 0, 1300, 130); g.fillStyle = '#d9b64c'; g.fillRect(6, 6, 1288, 118); g.fillStyle = INK; g.font = '400 44px Anton'; for (let i = 0; i < 53; i++) { g.fillRect(20 + i * 24, 6, i % 4 ? 3 : 6, i % 4 ? 26 : 48); if (i % 4 === 0) g.fillText(String(i / 4), 30 + i * 24, 92); } }), a = at(8, 'train') - 0.1, b = at(8, 'short') + 0.05;
    return (c, t, s) => {
      sheet(c, 'cream');
      look(c, [540, 960, 1 + 0.02 * (s - 38)]);
      put(c, quote, 540, 362, { a: -0.015, still: true });
      put(c, src, 700, 634, { a: 0.02, still: true });
      pencil(c, curve([[190, 538], [500, 550], [860, 534]], 14), 13, ramp(t, at(8, 'short'), at(8, 'distances') + 0.4));
      put(c, rule, 540, 1296, { a: 0.006, still: true });
      const u = clamp((t - a) / (b - a)), x = mix(300, 610, u), stop = ramp(t, b, b + 0.15);
      walker()(c, x, 1226, 0.98, { step: u * 3.0, gait: 1 - stop, nod: 0.16 * ramp(t, b + 0.25, b + 0.5), wag: 0.12 * Math.sin(t * 5) });
      if (t > b) pencil(c, [[300, 1262], [450, 1266], [610, 1261]], 12, ramp(t, b, b + 0.3));
    };
  };

  // 14: and yours has just left the room
  const leaves = () => {
    const floor = ground(900, '#8a6c42'), door = piece(400, 900, (g) => { g.fillStyle = WHITE; g.fillRect(0, 0, 400, 900); g.fillStyle = '#b9b4a4'; g.fillRect(8, 8, 384, 884); g.strokeStyle = '#7f7a6c'; g.lineWidth = 8; g.strokeRect(56, 60, 288, 330); g.strokeRect(56, 450, 288, 380); g.fillStyle = INK; g.beginPath(); g.arc(352, 460, 19, 0, 7); g.fill(); }), frame = piece(330, 400, (g) => { g.fillStyle = INK; g.fillRect(0, 0, 330, 400); g.fillStyle = WHITE; g.fillRect(16, 16, 298, 368); g.fillStyle = '#8a8d74'; g.fillRect(34, 34, 262, 332); }), bowl = mug('CAT');
    const a = at(8, 'yours') - 0.35, b = at(8, 'room') + 0.3;
    return (c, t, s) => {
      sheet(c, 'folder');
      look(c, [540, 960, 1.02 + 0.05 * ramp(s, 40.6, 42.2)]);
      put(c, floor, 540, 1680, { still: true });
      c.fillStyle = WHITE; c.fillRect(536, 318, 464, 926); c.fillStyle = '#100f0b'; c.fillRect(560, 342, 416, 902);
      const x = mix(230, 1180, clamp((t - a) / (b - a)));
      c.save(); c.beginPath(); c.rect(-200, 0, 1176, 1920); c.clip(); walker()(c, x, 1300, 0.9, { step: x / 108, wag: 0.16 * Math.sin(t * 5) }); c.restore();
      put(c, door, 562, 792, { pin: [-200, 0], kx: 0.30 + 0.05 * Math.sin(t * 2), still: true, lift: 1.2 });
      put(c, frame, 270, 560, { a: 0.03, still: true });
      c.save(); c.beginPath(); c.rect(138, 394, 264, 332); c.clip(); cat()(c, 270, 690, 0.36, { gaze: [clamp((x - 270) / 400, -1, 1), 0.3] }); c.restore();
    };
  };

  return film(W, H, words, [
    { name: 'cat', whole: 0, dur: 1, make: opening(false) },
    { name: 'park', whole: at(2, 'sixties') + 0.1, dur: 0.6, how: 'tear', make: park },
    { name: 'gear', whole: at(3, 'where') + 0.05, dur: 0.62, how: 'turn', make: gear },
    { name: 'works', whole: at(4, 'did') + 0.12, dur: 0.55, how: 'drop', make: works },
    { name: 'map', whole: at(4, 'cat') + 0.12, dur: 0.55, how: 'tear', make: map },
    { name: 'shove', whole: at(4, 'because') + 0.25, dur: 0.5, how: 'drop', make: shove },
    { name: 'gone', whole: at(5, 'what') + 0.1, dur: 0.55, how: 'turn', make: gone },
    { name: 'witness', whole: at(5, 'ex-CIA') + 0.05, dur: 0.5, how: 'drop', make: witness },
    { name: 'crash', whole: at(5, 'got') + 0.05, dur: 0.5, how: 'tear', make: crash },
    { name: 'joke', whole: at(6, 'that') + 0.02, dur: 0.5, how: 'drop', make: joke },
    { name: 'undone', whole: at(6, 'they') + 0.08, dur: 0.5, how: 'tear', make: undone },
    { name: 'memo', whole: at(7, 'how') + 0.05, dur: 0.55, how: 'drop', make: memo },
    { name: 'short', whole: at(8, 'can') + 0.1, dur: 0.55, how: 'turn', make: short },
    { name: 'leaves', whole: at(8, 'if') + 0.12, dur: 0.55, how: 'drop', make: leaves },
    { name: 'again', whole: at(8, "who's") + 0.4, dur: 0.6, how: 'tear', make: opening(true) },
  ]);
}
