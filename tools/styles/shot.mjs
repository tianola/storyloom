// Stills of the channel looks, drawn in headless Chromium.
//   node tools/styles/shot.mjs --out DIR [--looks body-signals,space-oddity] [--w 1080] [--at 0]
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const arg = (name, fallback) => {
  const i = process.argv.indexOf('--' + name);
  return i < 0 ? fallback : process.argv[i + 1];
};
const here = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(import.meta.url)('playwright');
const all = fs.readdirSync(path.join(here, 'looks')).map((f) => path.basename(f, '.js'));
const looks = arg('looks') ? arg('looks').split(',') : all,
  out = path.resolve(arg('out')),
  times = arg('at', '0').split(',').map(Number);
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.woff': 'font/woff', '.woff2': 'font/woff2' };

const server = http.createServer((request, response) => {
  const url = decodeURIComponent(request.url.split('?')[0]);
  fs.readFile(path.join(here, path.normalize(url === '/' ? '/index.html' : url)), (error, body) => {
    response.writeHead(error ? 404 : 200, { 'content-type': TYPES[path.extname(url === '/' ? 'index.html' : url)] || 'application/octet-stream' });
    response.end(body);
  });
});
await new Promise((done) => server.listen(0, '127.0.0.1', done));
fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
let failed = 0;
for (const look of looks) {
  const page = await browser.newPage(),
    said = [];
  page.on('pageerror', (e) => said.push(e.message));
  page.on('console', (m) => m.type() === 'error' && said.push(m.text()));
  try {
    await page.goto(`http://127.0.0.1:${server.address().port}/?look=${look}&w=${arg('w', 1080)}`);
    await page.waitForFunction(() => window.look, null, { timeout: 120000 });
    for (const t of times) {
      const url = await page.evaluate((t) => window.look.shot(t), t);
      const name = times.length > 1 ? `${look}-${t.toFixed(2)}.jpg` : `${look}.jpg`;
      fs.writeFileSync(path.join(out, name), Buffer.from(url.split(',')[1], 'base64'));
      console.log(name);
    }
  } catch (e) {
    failed++;
    console.error(`${look}: ${[...said, e.message.split('\n')[0]].join(' | ')}`);
  }
  await page.close();
}
await browser.close();
server.close();
process.exitCode = failed ? 1 : 0;
