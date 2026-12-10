// Great Day films, shot inside the 3D street (assets/gd3d/scene.js). Same contract as the Bluewater studio pages:
// window.__meta, window.__draw(T), window.__ready, window.__cover, and words kept inside the safe zone.
// A film is a list of camera keys {t, p, pos, at, fov} and a list of words {t0, t1, lines, y, size}.
import { createWorld } from '../assets/gd3d/scene.js';

const W = 1080, H = 1920;
const SAFE = { x0: 65, x1: 888, y0: 288, y1: 1248 };
const cl = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const seg = (t, a, d) => cl((t - a) / d);
const io = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const eo = (x) => 1 - Math.pow(1 - x, 3);
const lerp = (a, b, k) => a + (b - a) * k;
const HEAD = '"Archivo Black", "Archivo", sans-serif', BODY = '"Inter", sans-serif';

export function film({ total, keys, words = [], end, events = [], cover, endLine = 'Building better days.', endLine2 = '' }) {
  const glc = document.getElementById('gl'), ov = document.getElementById('ov'), c = ov.getContext('2d');
  const world = createWorld(glc, { preserve: true, pixelRatio: 1, fov: 40 });
  world.resize(W, H);
  const logo = new Image(); logo.src = '../img/logo.webp';

  function at(T) {
    let i = 0; while (i < keys.length - 2 && T > keys[i + 1].t) i++;
    const a = keys[i], b = keys[i + 1], k = (b.ease === 'lin' ? (x) => x : io)(seg(T, a.t, b.t - a.t));
    return { p: lerp(a.p, b.p, k), pos: a.pos.map((v, j) => lerp(v, b.pos[j], k)), at: a.at.map((v, j) => lerp(v, b.at[j], k)), fov: lerp(a.fov || 40, b.fov || 40, k) };
  }
  function headline(s, x, y, k, size, col = '#ffffff', barOn = true) {
    if (k <= 0) return;
    c.save(); c.font = size + 'px ' + HEAD; c.letterSpacing = '-2px';
    const w = c.measureText(s).width, x0 = x - w / 2, p = io(cl(k));
    c.beginPath(); c.rect(x0 - 14, y - size * 1.05, (w + 28) * p, size * 1.45); c.clip();
    c.shadowColor = 'rgba(10,20,45,.55)'; c.shadowBlur = 26; c.shadowOffsetY = 3;
    c.fillStyle = col; c.textAlign = 'left'; c.fillText(s, x0, y); c.restore();
    if (barOn && p > 0 && p < 1) { c.fillStyle = '#F5B82E'; c.fillRect(x0 - 14 + (w + 28) * p, y - size * 0.98, 13, size * 1.28); }
  }
  function underline(s, x, y, size, k) {
    if (k <= 0) return; c.save(); c.font = size + 'px ' + HEAD; c.letterSpacing = '-2px';
    const w = c.measureText(s).width; c.fillStyle = '#F5B82E'; c.fillRect(x - w / 2 - 6, y + size * 0.13, (w + 12) * io(cl(k)), size * 0.15); c.restore();
  }
  function small(s, x, y, k, size = 40, col = 'rgba(255,255,255,.95)') {
    if (k <= 0) return; c.save(); c.globalAlpha = cl(k); c.font = '600 ' + size + 'px ' + BODY; c.textAlign = 'center';
    c.shadowColor = 'rgba(10,20,45,.6)'; c.shadowBlur = 16; c.fillStyle = col; c.fillText(s, x, y + (1 - eo(cl(k))) * 16); c.restore();
  }
  function shade(k) { // a soft dark gradient behind the words so they read on any frame
    if (k <= 0) return; const g = c.createLinearGradient(0, 180, 0, 1000); g.addColorStop(0, `rgba(12,24,52,${0.5 * k})`); g.addColorStop(1, 'rgba(12,24,52,0)'); c.fillStyle = g; c.fillRect(0, 0, W, 1100);
  }
  function endcard(u) {
    c.fillStyle = '#14254A'; c.fillRect(0, 0, W, H);
    const r = eo(seg(u, 0, 1.2)); const gl = c.createRadialGradient(540, 840, 10, 540, 840, 720);
    gl.addColorStop(0, `rgba(245,184,46,${0.3 * r})`); gl.addColorStop(1, 'rgba(245,184,46,0)'); c.fillStyle = gl; c.fillRect(0, 0, W, H);
    const a = eo(seg(u, 0.2, 0.7));
    if (logo.naturalWidth && a > 0) { const w = 620, h = (w * logo.naturalHeight) / logo.naturalWidth; c.save(); c.globalAlpha = a; c.drawImage(logo, 540 - w / 2, 760 - h / 2 + (1 - a) * 20, w, h); c.restore(); }
    small(endLine, 520, 1070, seg(u, 0.9, 0.5), 54, '#FBF8F2');
    if (endLine2) small(endLine2, 520, 1150, seg(u, 1.3, 0.5), 44, '#F5B82E');
  }
  function draw(T) {
    c.clearRect(0, 0, W, H);
    if (T >= end) { world.render(T, 1); endcard(T - end); }
    else {
      const s = at(T); world.setCamera(s.pos, s.at, s.fov); world.render(T, s.p);
      let sh = 0; for (const w of words) sh = Math.max(sh, seg(T, w.t0 - 0.3, 0.4) * (1 - seg(T, w.t1, 0.4)));
      shade(sh);
      for (const w of words) {
        const out = 1 - seg(T, w.t1, 0.35);
        if (T < w.t0 || out <= 0) continue;
        w.lines.forEach((ln, i) => {
          const k = seg(T, w.t0 + i * 0.28, 0.65) * out;
          if (w.small && i === w.lines.length - 1) small(ln, 476, w.y + i * w.size * 1.05, k, w.smallSize || 40);
          else { headline(ln, 476, w.y + i * w.size * 1.05, k, w.size, '#ffffff', out > 0.99); if (w.under === i) underline(ln, 476, w.y + i * w.size * 1.05, w.size, seg(T, w.t0 + i * 0.28 + 0.6, 0.5) * out); }
        });
      }
    }
    const f = seg(T, total - 0.5, 0.45); if (f > 0) { c.save(); c.globalAlpha = f; c.fillStyle = '#14254A'; c.fillRect(0, 0, W, H); c.restore(); }
  }
  window.__meta = { fmt: 'tall', w: W, h: H, total, events, scenes: [{ id: 's01', t0: 0, len: total, cue: [0, total], lines: [], sfx: [] }] };
  window.__draw = draw;
  // A designed cover: one strong frame of the film with its title set large in the safe middle of the frame.
  window.__cover = () => {
    const s = at(cover.t); world.setCamera(s.pos, s.at, s.fov); world.render(cover.t, s.p);
    c.clearRect(0, 0, W, H); shade(1.25);
    cover.lines.forEach((ln, i) => { headline(ln, 476, cover.y + i * cover.size * 1.04, 1, cover.size, '#ffffff', false); if (cover.under === i) underline(ln, 476, cover.y + i * cover.size * 1.04, cover.size, 1); });
  };
  Promise.all([new Promise((r) => { logo.onload = logo.onerror = r; }), document.fonts.load('80px "Archivo Black"'), document.fonts.load('600 40px "Inter"')])
    .then(() => { draw(+(new URLSearchParams(location.search).get('t') || 0)); window.__ready = true; });
  return { world, c, headline, underline, small, shade, SAFE };
}
