// Shared by the tools: a tiny local server, and a real browser without a window. No packages, nothing leaves the computer.
import { spawn, spawnSync } from 'node:child_process'; import { createServer } from 'node:http'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
export const KIT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const sleep = ms => new Promise(r => setTimeout(r, ms));
export const fail = msg => { console.error('\n' + msg + '\n'); process.exit(1); };
export const has = cmd => spawnSync(cmd, ['-version'], { stdio: 'ignore' }).status === 0;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.png': 'image/png', '.jpg': 'image/jpeg' };

export async function serve({ port = 0, onPost } = {}) {
  const server = createServer(async (req, res) => {
    if (req.method === 'POST' && onPost) { const parts = []; for await (const p of req) parts.push(p); await onPost(req.url, Buffer.concat(parts)); return res.end('ok'); }
    const file = path.join(KIT, decodeURIComponent(new URL(req.url, 'http://x').pathname)); // only files inside the kit
    if (!file.startsWith(KIT + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { res.statusCode = 404; return res.end('not found'); }
    res.setHeader('Content-Type', TYPES[path.extname(file)] ?? 'application/octet-stream'); res.setHeader('Cache-Control', 'no-store'); fs.createReadStream(file).pipe(res);
  });
  await new Promise((ok, no) => server.on('error', no).listen(port, '127.0.0.1', ok));
  return { url: `http://127.0.0.1:${server.address().port}/`, close: () => { server.closeAllConnections(); server.close(); } };
}
export function findBrowser() {
  if (process.env.BROWSER_PATH) return fs.existsSync(process.env.BROWSER_PATH) ? process.env.BROWSER_PATH : null;
  const win = ['PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA'].map(k => process.env[k]).filter(Boolean).flatMap(p => ['Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe'].map(f => path.join(p, f)));
  const mac = ['Google Chrome', 'Microsoft Edge', 'Chromium'].map(n => `/Applications/${n}.app/Contents/MacOS/${n}`), linux = ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge'].flatMap(n => (process.env.PATH ?? '').split(path.delimiter).map(d => path.join(d, n)));
  return { win32: win, darwin: mac }[process.platform]?.find(f => fs.existsSync(f)) ?? (process.platform === 'linux' ? linux.find(f => fs.existsSync(f)) : null) ?? null;
}
// opens the scene in a hidden browser and gives back run(code) and shot()
export async function openFilm(server, scene, { width, height, query = '' }) {
  const exe = findBrowser(); if (!exe) fail('No Chrome, Edge or Chromium found. Install one, or set BROWSER_PATH to its program file.');
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'cartoon-host-')), args = ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, `--window-size=${width},${height}`, '--hide-scrollbars', '--mute-audio', '--no-first-run', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', ...(process.platform === 'win32' ? ['--use-angle=d3d11'] : []), 'about:blank'];
  const browser = spawn(exe, args, { stdio: 'ignore' }); let ws;
  const close = async () => { try { ws?.send(JSON.stringify({ id: 0, method: 'Browser.close' })); } catch {} for (let i = 0; i < 30 && browser.exitCode === null; i++) await sleep(100); browser.kill(); try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 8, retryDelay: 300 }); } catch { console.warn('Could not clean up ' + profile); } };
  try {
    let page; const portFile = path.join(profile, 'DevToolsActivePort');
    for (let i = 0; i < 150 && !page; i++) { await sleep(200); try { const port = fs.readFileSync(portFile, 'utf8').split('\n')[0]; page = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(p => p.type === 'page'); } catch {} }
    if (!page) throw new Error('The browser did not start: ' + exe);
    ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
    let id = 0; const waiting = new Map(); ws.onmessage = e => { const m = JSON.parse(e.data); waiting.get(m.id)?.(m); waiting.delete(m.id); }; ws.onclose = () => { for (const f of waiting.values()) f({ error: 'the browser closed' }); };
    const cdp = async (method, params = {}) => { const m = await new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({ id, method, params })); }); if (m.error || m.result?.exceptionDetails) throw new Error(m.result?.exceptionDetails?.exception?.description ?? JSON.stringify(m.error)); return m.result; };
    const run = async code => (await cdp('Runtime.evaluate', { expression: code, returnByValue: true, awaitPromise: true })).result.value;
    await cdp('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    await cdp('Page.navigate', { url: `${server.url}page.html?scene=${encodeURIComponent(scene)}&w=${width}&h=${height}${query}` });
    for (const t0 = Date.now(); ;) { const s = await run('window.__error ?? (window.__film ? "ready" : "")').catch(() => ''); if (s === 'ready') break; if (s) throw new Error(s); if (Date.now() - t0 > 240000) throw new Error('The scene took more than 4 minutes to load'); await sleep(250); }
    return { run, close };
  } catch (e) { await close(); throw e; }
}
// "--size 1080x1920 --fps 30 hello 1 2" -> { size, fps, _: ['hello', '1', '2'] }
export function readArgs(flags) { const out = { _: [] }, a = process.argv.slice(2); for (let i = 0; i < a.length; i++) { if (!a[i].startsWith('--')) { out._.push(a[i]); continue; } const k = a[i].slice(2); if (!(k in flags)) fail(`Unknown option --${k}. Options: ${Object.keys(flags).map(f => '--' + f).join(' ')}`); out[k] = flags[k] === true ? true : a[++i] ?? fail(`--${k} needs a value`); } return out; }
export const readSize = (s, d) => { const m = /^(\d+)x(\d+)$/.exec(s ?? d); if (!m || +m[1] % 2 || +m[2] % 2) fail('--size looks like 1920x1080 or 1080x1920, even numbers'); return { width: +m[1], height: +m[2] }; };
