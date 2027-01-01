// Frames of a reel, drawn in headless Chromium. tools/make_reel.py runs this; by hand:
//   node tools/cubes/render.mjs --reel work/reel-paper-mill --out DIR [--w 1080] [--fps 60] [--from 0] [--to 27.4] [--every 1] [--at 0,2.4] [--gl d3d11]
// "page" in reel.json names another drawing page than the cubes. A frame depends only on its time, so several runs can share one folder. Frames that exist are skipped.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const arg = (name, fallback) => {
  const i = process.argv.indexOf('--' + name);
  return i < 0 ? fallback : process.argv[i + 1];
};
const here = path.dirname(fileURLToPath(import.meta.url)),
  root = path.resolve(here, '../..');
const { chromium } = createRequire(import.meta.url)('playwright');
const reel = path.resolve(arg('reel')),
  about = JSON.parse(fs.readFileSync(path.join(reel, 'reel.json'), 'utf8'));
const out = arg('out'),
  width = +arg('w', 1080),
  fps = +arg('fps', about.fps),
  modules = arg('modules', path.join(here, 'node_modules'));
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };

const server = http.createServer((request, response) => {
  const url = decodeURIComponent(request.url.split('?')[0]);
  const file = url.startsWith('/node_modules/')
    ? path.join(modules, url.slice(14))
    : url.startsWith('/reel/')
      ? path.join(reel, url.slice(6))
      : path.join(root, url);
  fs.readFile(file, (error, body) => {
    response.writeHead(error ? 404 : 200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' });
    response.end(body);
  });
});
await new Promise((done) => server.listen(0, '127.0.0.1', done));
fs.mkdirSync(out, { recursive: true });

const name = (f) => `f${String(f).padStart(5, '0')}.jpg`,
  frames = [];
if (arg('at')) for (const t of arg('at').split(',')) frames.push([+t, Math.round(t * fps), `t${(+t).toFixed(2).padStart(5, '0')}.jpg`]);
else
  for (let f = Math.round(+arg('from', 0) * fps); f < Math.round(+arg('to', about.duration) * fps); f += +arg('every', 1))
    frames.push([f / fps, f, name(f)]);
const todo = frames.filter(([, , file]) => arg('at') || !fs.existsSync(path.join(out, file)));

const browser = await chromium.launch({ args: ['--use-angle=' + arg('gl', 'swiftshader'), '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 360, height: 640 } });
let broken;
const failed = new Promise((_, reject) => page.on('pageerror', (error) => reject((broken = error))));
failed.catch(() => {});
page.on('console', (message) => message.type() === 'error' && console.error(message.text().slice(0, 1500)));
await page.goto(`http://127.0.0.1:${server.address().port}${about.page || '/tools/cubes/index.html'}?w=${width}&reel=/reel`);
await Promise.race([page.waitForFunction('window.reel', null, { timeout: 180000 }), failed]);
// a scene's sound goes in the middle of its change (reel.json, cues)
if (arg('at'))
  for (const { name, from, dur } of await page.evaluate('window.reel.scenes'))
    console.log(`${name.padEnd(12)} from ${from.toFixed(2)}  whole at ${(from + dur).toFixed(2)}  sound at ${(from + dur / 2).toFixed(2)}`);
const start = Date.now();
for (const [i, [t, f, file]] of todo.entries()) {
  const data = await page.evaluate(([t, f, dt]) => window.reel.shot(t, f, dt), [t, f, 1 / fps]);
  if (broken) throw broken;
  // written whole under another name first, so an interrupted run leaves no half frame to skip
  fs.writeFileSync(path.join(out, file + '.part'), Buffer.from(data.slice(23), 'base64'));
  fs.renameSync(path.join(out, file + '.part'), path.join(out, file));
  if ((i + 1) % 50 === 0 || i + 1 === todo.length)
    console.log(`${i + 1} / ${todo.length}  ${((Date.now() - start) / 1000 / (i + 1)).toFixed(2)} s a frame`);
}
await browser.close();
server.close();
