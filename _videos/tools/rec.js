// node studio/film/rec.js <wide|tall> shots 1.5,8,20   → still frames, to look before filming
// node studio/film/rec.js <wide|tall> film [sceneId]   → one encoded file per scene
// node studio/film/rec.js <wide|tall> meta             → only writes meta.json (scenes, cues, sound beats)
// node studio/film/rec.js tall cover                   → cover.png, drawn by the page's own window.__cover
// FILM_JOB_DIR may hold job.js (window.JOB) and timing.js (window.TIMING_ALL). make.js sets all of this up.
// Output goes to FILM_OUT, or the system temp folder. Fonts and the logo are read from the website's own assets.
const { spawn } = require('node:child_process'); const fs = require('node:fs'); const http = require('node:http'); const path = require('node:path');
const [fmt = 'wide', mode = 'shots', arg = ''] = process.argv.slice(2);
const W = fmt === 'tall' ? 1080 : 1920, H = fmt === 'tall' ? 1920 : 1080, FPS = 30, dir = path.join(process.env.FILM_OUT || path.join(require('node:os').tmpdir(), 'bluewater-film'), fmt);
const ASSETS = path.join(__dirname, '..', '..', 'apps', 'website', 'assets');
fs.mkdirSync(dir, { recursive: true });
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/job.js' || u === '/timing.js') { const jf = process.env.FILM_JOB_DIR && path.join(process.env.FILM_JOB_DIR, path.basename(u)); r.writeHead(200, { 'content-type': 'text/javascript' }); return r.end(jf && fs.existsSync(jf) ? fs.readFileSync(jf) : ''); } const f = u.startsWith('/brand/') ? path.join(__dirname, 'jobs', path.basename(u)) : u.startsWith('/fonts/') ? path.join(ASSETS, 'fonts', path.basename(u)) : u === '/logo.webp' ? path.join(ASSETS, 'img', 'logo.webp') : process.env.FILM_ROOT ? (() => { const root = path.resolve(process.env.FILM_ROOT), f = path.resolve(root, '.' + path.posix.normalize(u)); return f.startsWith(root + path.sep) ? f : path.join(root, '__none__'); })() : path.join(__dirname, path.basename(u)); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  await new Promise((r) => srv.listen(0, '127.0.0.1', r));
  const port = 8900 + Math.floor(Math.random() * 90);
  const profile = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'film-chrome-'));
  const chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--hide-scrollbars', '--no-first-run', '--disable-dev-shm-usage', `--user-data-dir=${profile}`, '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', `--remote-debugging-port=${port}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
  const done = (code) => { try { chrome.kill(); } catch {} srv.close(); process.exit(code); };
  let t; for (let i = 0; i < 150 && !t; i++) { await sleep(200); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
  if (!t) { console.error('Chrome did not open its control port within 30 seconds'); done(1); }
  const ws = new WebSocket(t.webSocketDebuggerUrl); let id = 0; const p = {};
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && p[d.id]) { p[d.id](d); delete p[d.id]; } };
  await new Promise((r) => ws.onopen = r);
  const send = (method, params = {}) => new Promise((res, rej) => { p[++id] = (d) => d.error ? rej(new Error(method + ': ' + d.error.message)) : res(d.result || {}); ws.send(JSON.stringify({ id, method, params })); });
  const ev = async (e) => { const r = await send('Runtime.evaluate', { expression: e, returnByValue: true }); if (r.exceptionDetails) throw new Error('page: ' + (r.exceptionDetails.exception && r.exceptionDetails.exception.description || r.exceptionDetails.text)); return r.result.value; };
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: `http://127.0.0.1:${srv.address().port}/${process.env.FILM_PAGE || 'film.html'}?fmt=${fmt}` });
  let ok = false; for (let i = 0; i < 100 && !ok; i++) { await sleep(150); try { ok = await ev('window.__ready === true'); } catch (e) { if (i > 20) throw e; } }
  if (!ok) { console.error('page never became ready'); done(1); }
  const meta = await ev('window.__meta');
  fs.writeFileSync(path.join(dir, 'meta.json'), JSON.stringify(meta));
  if (mode === 'meta') done(0);
  const shot = async (T) => { await ev(`__draw(${T})`); return Buffer.from((await send('Page.captureScreenshot', { format: 'jpeg', quality: 92 })).data, 'base64'); };
  // the cover is designed by the page itself (window.__cover draws it). A page without one has no cover: exit 3
  if (mode === 'cover') { if (!(await ev('typeof window.__cover === "function"'))) { console.error('NO COVER: this page does not define window.__cover'); done(3); return; } await ev('__cover()'); fs.writeFileSync(path.join(dir, 'cover.png'), Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).data, 'base64')); console.log('cover', path.join(dir, 'cover.png')); done(0); return; }
  if (mode === 'shots') {
    console.log(JSON.stringify(meta.scenes.map((s) => [s.id, +s.t0.toFixed(2), +s.len.toFixed(2), s.cue.map((c) => +c.toFixed(2))])), 'total', meta.total.toFixed(2));
    const t0 = Date.now(); const list = arg.split(',').filter(Boolean).map(Number);
    for (const T of list) fs.writeFileSync(path.join(dir, `shot-${T.toFixed(2)}.jpg`), await shot(T));
    console.log('ms per frame', Math.round((Date.now() - t0) / Math.max(1, list.length))); done(0);
  }
  let F = 0;
  for (let i = 0; i < meta.scenes.length; i++) {
    const s = meta.scenes[i], end = i === meta.scenes.length - 1 ? Math.round(meta.total * FPS) : Math.round(meta.scenes[i + 1].t0 * FPS), from = F; F = end;
    if (arg && arg !== s.id) continue;
    if (process.env.FILM_RESUME && fs.existsSync(path.join(dir, `${String(i + 1).padStart(2, '0')}-${s.id}.mp4`))) continue;   // a stopped run carries on where it left off
    const name = path.join(dir, `${String(i + 1).padStart(2, '0')}-${s.id}`), t0 = Date.now();
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', String(FPS), name + '.tmp.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
    const exit = new Promise((r) => ff.on('exit', r));
    for (let f = from; f < end; f++) { const b = await shot(f / FPS); if (!ff.stdin.write(b)) await new Promise((r) => ff.stdin.once('drain', r)); }
    ff.stdin.end(); const code = await exit;
    if (code !== 0) { console.error('ffmpeg failed on', s.id, code); done(1); }
    fs.renameSync(name + '.tmp.mp4', name + '.mp4');
    console.log(s.id, end - from, 'frames', Math.round((Date.now() - t0) / 1000) + 's');
  }
  done(0);
})().catch((e) => { console.error(e); process.exit(1); });
