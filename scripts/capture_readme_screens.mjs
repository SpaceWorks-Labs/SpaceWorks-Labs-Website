// Captures the README gallery: docs/readme/screens/<area>-light.webp and -dark.webp, top of each page.
//
//   npm run build && npm run readme:screens
//
// Serves dist/ itself on a random local port (or uses BASE_URL), drives Chromium over the DevTools protocol and saves
// WebP straight from Page.captureScreenshot. CHROME_PATH overrides the browser (default: Playwright's Chromium).
// Dark is the site's own switch (localStorage 'makerspace.theme'); the cold-start splash is skipped.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const DIST = path.join(ROOT, 'dist');
const OUT = path.join(ROOT, 'docs/readme/screens');
const CHROME = process.env.CHROME_PATH || path.join(os.homedir(),
  'Library/Caches/ms-playwright/chromium-1255/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing');

const DESKTOP = { width: 1440, height: 1000, scale: 1, mobile: false };
const PHONE = { width: 390, height: 844, scale: 2, mobile: true };
const SHOTS = [
  ['home', '/', DESKTOP], ['platform', '/platform/', DESKTOP], ['tinkerspace', '/tinkerspace/', DESKTOP],
  ['compare', '/compare/', DESKTOP], ['guide-hackerspace', '/guides/hackerspace-software/', DESKTOP],
  ['compare-fabman', '/compare/fab-manager-alternative/', DESKTOP], ['home-ml', '/ml/', DESKTOP],
  ['country-india', '/makerspace-software/india/', DESKTOP], ['docs', '/docs/', DESKTOP],
  ['design-system', '/design-system/', DESKTOP], ['home-phone', '/', PHONE], ['tinkerspace-phone', '/tinkerspace/', PHONE],
];

const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ico': 'image/x-icon', '.woff2': 'font/woff2',
  '.json': 'application/json', '.txt': 'text/plain; charset=utf-8', '.md': 'text/markdown; charset=utf-8', '.webmanifest': 'application/manifest+json' };

function serveDist() {
  if (!fs.existsSync(path.join(DIST, 'index.html'))) throw new Error('dist/ is missing: run npm run build first');
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    let file = path.join(DIST, url);
    if (!file.startsWith(DIST)) { res.writeHead(403).end(); return; }
    if (fs.existsSync(file) && fs.statSync(file).isDirectory()) {
      if (!url.endsWith('/')) { res.writeHead(308, { Location: url + '/' }).end(); return; }
      file = path.join(file, 'index.html');
    }
    const found = fs.existsSync(file);
    res.writeHead(found ? 200 : 404, { 'Content-Type': TYPES[path.extname(found ? file : '.html')] || 'application/octet-stream' });
    res.end(fs.readFileSync(found ? file : path.join(DIST, '404.html')));
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(server)));
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function main() {
  const server = process.env.BASE_URL ? null : await serveDist();
  const base = (process.env.BASE_URL || `http://127.0.0.1:${server.address().port}`).replace(/\/$/, '');
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'sw-readme-'));
  const port = 9400 + Math.floor(Math.random() * 500);
  const chrome = spawn(CHROME, ['--headless=new', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });
  let version;
  for (let i = 0; i < 50 && !version; i++) {
    try { version = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch { await sleep(200); }
  }
  if (!version) throw new Error(`Chromium did not start: ${CHROME} (set CHROME_PATH)`);
  const ws = new WebSocket(version.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
  let id = 0; const pending = new Map();
  ws.onmessage = m => { const d = JSON.parse(m.data); if (pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); } };
  const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
    const n = ++id; pending.set(n, d => d.error ? reject(new Error(`${method}: ${d.error.message}`)) : resolve(d.result));
    ws.send(JSON.stringify({ id: n, method, params, sessionId }));
  });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const S = (method, params) => send(method, params, sessionId);
  const evaluate = expression => S('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  await S('Page.enable');
  fs.mkdirSync(OUT, { recursive: true });

  try {
    for (const [area, url, view] of SHOTS) {
      for (const theme of ['light', 'dark']) {
        await S('Emulation.setDeviceMetricsOverride', { width: view.width, height: view.height, deviceScaleFactor: view.scale, mobile: view.mobile });
        await S('Page.navigate', { url: base + '/' });
        await sleep(400);
        await evaluate(`localStorage.setItem('makerspace.theme', '${theme}'); sessionStorage.setItem('sw.splash', '1')`);
        await S('Page.navigate', { url: base + url });
        await sleep(1500);
        await evaluate('document.fonts.ready.then(() => window.scrollTo(0, 0))');
        await sleep(1500); // page-enter and reveal motion settle
        const { data } = await S('Page.captureScreenshot', { format: 'webp', quality: 86 });
        const file = path.join(OUT, `${area}-${theme}.webp`);
        fs.writeFileSync(file, Buffer.from(data, 'base64'));
        console.log(path.relative(ROOT, file));
      }
    }
  } finally {
    ws.close(); server?.close();
    const exited = new Promise(resolve => chrome.once('exit', resolve));
    chrome.kill();
    await exited;
    fs.rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  }
}

main().catch(err => { console.error(err.message); process.exit(1); });
