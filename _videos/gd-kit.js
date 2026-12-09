// Great Day Developments film kit (2026-12-09). The same rules as the Bluewater studio: every page draws any frame from
// its time alone, sets window.__meta, window.__draw(T), window.__ready and window.__cover, and keeps words inside SAFE.
// The look is the website's: warm white, deep navy, sunshine yellow, warm wood, flat shapes, no outlines.
window.GD = (function () {
  var W = 1080, H = 1920;
  var C = { cream: '#FBF8F2', paper: '#F3EDE1', navy: '#14254A', navy2: '#1E3366', navy3: '#2A4A86', sun: '#F5B82E', sun2: '#FFE6A6', wood: '#C98A4B',
    sky1: '#DCE9F7', sky2: '#FFF4DC', mtn: '#B8C9E4', mtn2: '#A3B7D9', lawn: '#CFDDBF', lawn2: '#B7C9A4', leaf: '#7FA77A', leaf2: '#6E9869', trunk: '#7A5A3C' };
  var cl = function (x) { return x < 0 ? 0 : x > 1 ? 1 : x; }, seg = function (t, a, d) { return cl((t - a) / d); };
  var io = function (x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }, eo = function (x) { return 1 - Math.pow(1 - x, 3); };
  var back = function (x) { var k = x - 1; return 1 + 2.70158 * k * k * k + 1.70158 * k * k; }, lerp = function (a, b, k) { return a + (b - a) * k; };
  function rng(seed) { var s = seed >>> 0; return function () { s = (s + 0x6D2B79F5) >>> 0; var t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function hex(h) { if (h.indexOf('rgb') === 0) return h.slice(h.indexOf('(') + 1, -1).split(',').map(Number); h = h.replace('#', ''); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }
  function mix(a, b, k) { var x = hex(a), y = hex(b); return 'rgb(' + x.map(function (v, i) { return Math.round(lerp(v, y[i], cl(k))); }).join(',') + ')'; }
  var SAFE = { x0: 65, x1: 888, y0: 288, y1: 1248, top: 240, bottom: 1500, right: 960 };
  var HEAD = '"Archivo Black", "Archivo", sans-serif', BODY = '"Inter", sans-serif';

  function sky(c, top, bot, y0, y1) { var g = c.createLinearGradient(0, y0 || 0, 0, y1 || H); g.addColorStop(0, top || C.sky1); g.addColorStop(1, bot || C.sky2); c.fillStyle = g; c.fillRect(0, 0, W, H); }
  function mountains(c, g, k, col1, col2) { k = k || 1; c.fillStyle = col1 || C.mtn; c.beginPath(); c.moveTo(-20, g);
    [[-20, 330], [110, 230], [220, 290], [360, 140], [470, 240], [580, 190], [700, 270], [820, 130], [930, 230], [1100, 180]].forEach(function (p) { c.lineTo(p[0], g - p[1] * k); }); c.lineTo(1100, g); c.fill();
    c.fillStyle = 'rgba(255,255,255,.85)'; [[360, 140], [820, 130]].forEach(function (p) { var y = g - p[1] * k; c.beginPath(); c.moveTo(p[0], y); c.lineTo(p[0] + 42, y + 40 * k); c.lineTo(p[0] + 16, y + 34 * k); c.lineTo(p[0], y + 48 * k); c.lineTo(p[0] - 16, y + 34 * k); c.lineTo(p[0] - 42, y + 40 * k); c.fill(); });
    c.fillStyle = col2 || C.mtn2; c.beginPath(); c.moveTo(-20, g); [[-20, 120], [160, 190], [360, 130], [560, 200], [760, 140], [960, 190], [1100, 140]].forEach(function (p) { c.lineTo(p[0], g - p[1] * k * 0.75); }); c.lineTo(1100, g); c.fill(); }
  function ground(c, g, col) { c.fillStyle = col || C.lawn; c.fillRect(0, g, W, H - g); c.fillStyle = C.lawn2; c.fillRect(0, g, W, 8); }
  function sunDisc(c, x, y, r, a, rays, spin) { c.save(); c.globalAlpha = a == null ? 1 : a; c.fillStyle = C.sun; if (rays) { c.translate(x, y); c.rotate(spin || 0); for (var i = 0; i < 12; i++) { c.rotate(Math.PI / 6); c.beginPath(); c.moveTo(r * 1.25, -7); c.lineTo(r * 1.25 + rays, 0); c.lineTo(r * 1.25, 7); c.fill(); } c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = a == null ? 1 : a; }
    c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.restore(); }
  function tree(c, x, g, h, r, col) { c.fillStyle = C.trunk; c.fillRect(x - 6, g - h + r, 12, h - r); c.fillStyle = col || C.leaf; c.beginPath(); c.ellipse(x, g - h + r, r * 0.8, r, 0, 0, 7); c.fill(); c.fillStyle = C.leaf2; c.beginPath(); c.ellipse(x - r * 0.3, g - h + r * 1.2, r * 0.45, r * 0.55, 0, 0, 7); c.fill(); }
  function rect(c, x, y, w, h, col) { c.fillStyle = col; c.fillRect(x, y, w, h); }
  function tri(c, a, b, d, col) { c.fillStyle = col; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.lineTo(d[0], d[1]); c.closePath(); c.fill(); }

  // The tired 1960s and 70s house. age 0 is the day it was finished, 1 is sixty years on. Drawn around its centre at ground g.
  var OLDP = [{ wall: '#E8DCC0', brick: '#C2805A', roof: '#86654A', win: '#A9C3D6', door: '#6B523C' }, { wall: '#DCD3BE', brick: '#B07A5C', roof: '#6D6458', win: '#9FB6C4', door: '#4E5B66' },
    { wall: '#E6D2B5', brick: '#A86F55', roof: '#7A5A44', win: '#A6BCC8', door: '#7A4B3A' }, { wall: '#D9D8CC', brick: '#9C7A63', roof: '#5E5A53', win: '#9DB0BA', door: '#5A4636' }];
  function oldHouse(c, x, g, s, age, p) { p = OLDP[p || 0]; age = age || 0; var tired = function (col) { return mix(col, '#8E8A80', age * 0.45); };
    c.save(); c.translate(x, g); c.scale(s, s);
    rect(c, -200, -190, 400, 190, tired(p.wall)); rect(c, -200, -90, 400, 90, tired(p.brick));
    c.fillStyle = 'rgba(80,50,30,' + (0.35 + age * 0.2) + ')'; for (var y = -78; y < 0; y += 14) c.fillRect(-200, y, 400, 2);
    var sag = age * 10; c.fillStyle = tired(p.roof); c.beginPath(); c.moveTo(-218, -186); c.quadraticCurveTo(0, -228 + sag * 2.2, 218, -186 + sag * 0.3); c.lineTo(0, -232 + sag); c.closePath(); c.fill();
    rect(c, -218, -190, 436, 8, mix(p.roof, '#3A2F25', 0.3));
    if (age > 0.45) { c.fillStyle = 'rgba(110,140,80,' + cl((age - 0.45) * 2) * 0.8 + ')'; [[-120, -200, 34], [60, -206, 26], [150, -196, 20]].forEach(function (m) { c.beginPath(); c.ellipse(m[0], m[1], m[2], 9, 0.05, 0, 7); c.fill(); }); }
    rect(c, -210, -112, 420, 10, tired('#8F8577')); for (var i = -204; i < 210; i += 18) rect(c, i, -132 + (age > 0.6 && i > 120 ? 6 : 0), 4, 22, tired('#8F8577'));
    var win = mix(p.win, '#7E8C93', age * 0.6); rect(c, -178, -170, 110, 34, win); rect(c, 68, -170, 110, 34, win); rect(c, -125, -170, 3, 34, '#E9E1CF'); rect(c, 121, -170, 3, 34, '#E9E1CF');
    rect(c, -164, -68, 66, 44, win); rect(c, 100, -68, 66, 44, win); rect(c, -30, -78, 60, 78, tired(p.door));
    if (age > 0.7) { c.strokeStyle = 'rgba(60,40,30,.55)'; c.lineWidth = 3; c.beginPath(); c.moveTo(-60, -186); c.lineTo(-52, -150); c.lineTo(-64, -128); c.stroke(); c.beginPath(); c.moveTo(150, -88); c.lineTo(160, -60); c.lineTo(152, -40); c.stroke();
      c.save(); c.translate(206, -186); c.rotate(0.5 * cl((age - 0.7) * 3.3)); rect(c, 0, 0, 7, 70, mix(p.roof, '#3A2F25', 0.3)); c.restore(); }
    if (age > 0.88) { c.globalAlpha = cl((age - 0.88) * 8); c.fillStyle = '#3F6FB5'; c.beginPath(); c.moveTo(-40, -224); c.lineTo(50, -230); c.lineTo(70, -204); c.lineTo(-30, -198); c.closePath(); c.fill(); c.globalAlpha = 1; }
    c.fillStyle = 'rgba(0,0,0,' + age * 0.08 + ')'; c.fillRect(-200, -190, 400, 190);
    c.restore(); }

  // The new home. b runs the build: slab, framing, roof, then the finished home. 1 is finished.
  var NEWP = [{ body: '#1E3366', roof: '#14254A', clad: '#C98A4B', garage: '#F3EDE1' }, { body: '#F3EDE1', roof: '#22252B', clad: '#C98A4B', garage: '#22252B' },
    { body: '#7E9C86', roof: '#14254A', clad: '#E6C9A0', garage: '#F3EDE1' }, { body: '#3A3F47', roof: '#22252B', clad: '#C98A4B', garage: '#F3EDE1' }];
  function newHome(c, x, g, s, b, p, lit) { p = NEWP[p || 0]; b = b == null ? 1 : b; lit = lit == null ? 1 : lit; c.save(); c.translate(x, g); c.scale(s, s);
    var f1 = eo(seg(b, 0, 0.18)), f2 = eo(seg(b, 0.18, 0.3)), f3 = eo(seg(b, 0.48, 0.2)), f4 = io(seg(b, 0.68, 0.32));
    if (f1 > 0) rect(c, -250 * f1, -12, 500 * f1, 12, '#9AA6B8');
    if (f2 > 0 && f4 < 1) { c.fillStyle = C.wood; var hh = 208 * f2; for (var sx = -232; sx <= 100; sx += 24) c.fillRect(sx, -12 - hh, 7, hh); var gh = 108 * f2; for (sx = 108; sx <= 232; sx += 24) c.fillRect(sx, -12 - gh, 7, gh);
      if (f2 > 0.95) { c.fillRect(-236, -224, 344, 9); c.fillRect(104, -124, 134, 8); c.fillRect(-236, -120, 344, 7); } }
    if (f3 > 0 && f4 < 1) { c.strokeStyle = C.wood; c.lineWidth = 9; c.lineCap = 'round'; c.beginPath(); c.moveTo(-250, -214); c.lineTo(lerp(-250, -65, f3), lerp(-214, -356, f3)); c.stroke(); if (f3 > 0.5) { var k = (f3 - 0.5) * 2; c.beginPath(); c.moveTo(-65, -356); c.lineTo(lerp(-65, 120, k), lerp(-356, -214, k)); c.stroke(); c.beginPath(); c.moveTo(-65, -356); c.lineTo(-65, lerp(-356, -224, k)); c.stroke(); } }
    if (f4 > 0) { c.globalAlpha = f4;
      rect(c, 100, -120, 140, 120, p.garage); rect(c, 92, -128, 156, 10, C.navy);
      rect(c, -235, -220, 340, 220, p.body); rect(c, -15, -220, 120, 220, p.clad); c.fillStyle = 'rgba(120,70,30,.45)'; for (var lx = -3; lx < 105; lx += 12) c.fillRect(lx, -220, 2, 220);
      tri(c, [-257, -208], [-65, -360], [127, -208], p.roof); tri(c, [-235, -220], [-65, -345], [105, -220], p.body);
      var glow = mix('#C7D3E0', C.sun2, lit); tri(c, [-105, -262], [-65, -302], [-25, -262], glow);
      rect(c, -209, -190, 170, 120, glow); c.strokeStyle = C.navy; c.lineWidth = 6; c.strokeRect(-209, -190, 170, 120); rect(c, -127, -190, 6, 120, C.navy); rect(c, -209, -132, 170, 5, C.navy);
      rect(c, -209, -50, 170, 40, glow); c.lineWidth = 5; c.strokeRect(-209, -50, 170, 40);
      rect(c, 5, -100, 62, 100, C.navy); rect(c, 55, -54, 5, 12, C.sun); rect(c, -5, -112, 84, 10, C.navy);
      rect(c, 125, -90, 90, 56, glow); c.strokeRect(125, -90, 90, 56);
      c.globalAlpha = 1; rect(c, -260, -8, 520, 8, '#9AA6B8'); }
    c.restore(); }

  // only the lit windows of a finished new home, for drawing over a night tint
  function windows(c, x, g, s, a) { if (a <= 0) return; c.save(); c.translate(x, g); c.scale(s, s); c.globalAlpha = a; c.fillStyle = C.sun2; c.fillRect(-206, -187, 164, 114); c.fillRect(-206, -47, 164, 34); c.fillRect(128, -87, 84, 50);
    c.beginPath(); c.moveTo(-105, -262); c.lineTo(-65, -302); c.lineTo(-25, -262); c.fill(); c.fillStyle = C.navy; c.fillRect(-127, -187, 6, 114); c.fillRect(-206, -132, 164, 5); c.restore(); }
  function crane(c, x, g, h, jib, hookX, hookY) { c.fillStyle = C.sun; c.fillRect(x - 12, g - h, 24, h); c.strokeStyle = '#D69A12'; c.lineWidth = 3; for (var y = g - h; y < g; y += 40) { c.beginPath(); c.moveTo(x - 12, y); c.lineTo(x + 12, y + 40); c.stroke(); }
    c.fillStyle = C.sun; c.fillRect(x - jib * 0.8, g - h - 18, jib, 18); c.fillRect(x + jib * 0.2 - 70, g - h - 4, 70, 34); c.fillStyle = C.navy; c.fillRect(x - 30, g - h - 70, 60, 52);
    c.strokeStyle = C.navy; c.lineWidth = 3; c.beginPath(); c.moveTo(hookX, g - h); c.lineTo(hookX, hookY); c.stroke(); c.fillStyle = C.navy; c.fillRect(hookX - 12, hookY, 24, 14); }

  function person(c, x, g, s, body, head, hair) { c.save(); c.translate(x, g); c.scale(s, s); c.fillStyle = body; c.beginPath(); c.roundRect(-34, -150, 68, 150, 30); c.fill();
    c.fillStyle = head || '#E9B48F'; c.beginPath(); c.arc(0, -184, 34, 0, 7); c.fill(); if (hair) { c.fillStyle = hair; c.beginPath(); c.arc(0, -192, 35, Math.PI * 1.05, -0.05); c.fill(); } c.restore(); }

  function say(c, s, x, y, k, size, col, font, align) { if (k <= 0) return; c.save(); c.globalAlpha = cl(k); c.font = (font || HEAD).indexOf('px') > 0 ? font : size + 'px ' + (font || HEAD); c.textAlign = align || 'center'; c.fillStyle = col || C.navy; c.letterSpacing = '-1px'; c.fillText(s, x, y + (1 - eo(cl(k))) * 22); c.restore(); }
  // a headline that wipes in under a sun bar, the website's move
  function headline(c, s, x, y, k, size, col, bar) { if (k <= 0) return; c.save(); c.font = size + 'px ' + HEAD; c.letterSpacing = '-2px'; var w = c.measureText(s).width, x0 = x - w / 2, p = io(cl(k));
    c.beginPath(); c.rect(x0 - 10, y - size, (w + 20) * p, size * 1.4); c.clip(); c.fillStyle = col || C.navy; c.textAlign = 'left'; c.fillText(s, x0, y); c.restore();
    if (bar !== false && p > 0 && p < 1) { c.fillStyle = C.sun; c.fillRect(x0 - 10 + (w + 20) * p, y - size * 0.95, 12, size * 1.25); } }
  function underline(c, s, x, y, size, k) { if (k <= 0) return; c.save(); c.font = size + 'px ' + HEAD; c.letterSpacing = '-2px'; var w = c.measureText(s).width; c.fillStyle = C.sun; c.fillRect(x - w / 2 - 6, y + size * 0.12, (w + 12) * io(cl(k)), size * 0.16); c.restore(); }

  function go(total, events, draw, cover) { var logo = new Image(); logo.src = 'gdlogo.webp'; GD.logo = logo; window.__cover = cover;
    window.__meta = { fmt: 'tall', w: W, h: H, total: total, events: events || [], scenes: [{ id: 's01', t0: 0, len: total, cue: [0, total], lines: [], sfx: [] }] }; window.__draw = draw;
    Promise.all([new Promise(function (r) { logo.onload = logo.onerror = r; }), document.fonts.load('80px "Archivo Black"'), document.fonts.load('700 40px "Inter"'), document.fonts.ready]).then(function () { draw(+(new URLSearchParams(location.search).get('t') || 0)); window.__ready = true; }); }
  function mark(c, a, y, w) { var L = GD.logo; if (a <= 0 || !L.naturalWidth) return; w = w || 460; var h = w * L.naturalHeight / L.naturalWidth; c.save(); c.globalAlpha = cl(a); c.drawImage(L, W / 2 - w / 2, y - h / 2 + (1 - eo(cl(a))) * 20, w, h); c.restore(); }
  // the end card every Great Day film shares: navy, the sun coming up behind the mark, one quiet line
  function endcard(c, u, line, line2) { rect(c, 0, 0, W, H, C.navy); var r = eo(seg(u, 0, 1.2)); var gl = c.createRadialGradient(540, 860, 10, 540, 860, 700); gl.addColorStop(0, 'rgba(245,184,46,' + 0.28 * r + ')'); gl.addColorStop(1, 'rgba(245,184,46,0)'); c.fillStyle = gl; c.fillRect(0, 0, W, H);
    mark(c, eo(seg(u, 0.2, 0.7)), 760, 600); say(c, line, 520, 1060, seg(u, 0.9, 0.5), 58, C.cream); if (line2) say(c, line2, 540, 1150, seg(u, 1.4, 0.5), 40, C.sun, '700 40px ' + BODY); }
  function fade(c, T, total) { var f = seg(T, total - 0.5, 0.45); if (f > 0) { c.save(); c.globalAlpha = f; c.fillStyle = C.navy; c.fillRect(0, 0, W, H); c.restore(); } }
  return { W: W, H: H, C: C, SAFE: SAFE, HEAD: HEAD, BODY: BODY, cl: cl, seg: seg, io: io, eo: eo, back: back, lerp: lerp, rng: rng, mix: mix, sky: sky, mountains: mountains, ground: ground, sunDisc: sunDisc, tree: tree, rect: rect, tri: tri,
    oldHouse: oldHouse, newHome: newHome, windows: windows, crane: crane, person: person, say: say, headline: headline, underline: underline, go: go, mark: mark, endcard: endcard, fade: fade };
})();
