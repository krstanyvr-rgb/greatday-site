// Great Day Developments, the 3D street (2026-12-09).
// One real-time scene, built from code for Great Day: a 33 by 122 foot Vancouver lot with a tired 1970s house on it,
// the North Shore mountains behind. The story runs on a single number p from 0 to 1:
//   0.00 the old house on a grey morning
//   0.18 it comes down, piece by piece, and the lot is cleared
//   0.32 the new home is built: slab, studs, the second floor, trusses, the roof, cladding and glass
//   0.72 finished in golden light, the SOLD sign drops in, the lights come on
//   0.82 the camera rises and the whole street turns new, then the rows behind it: a community
// The website drives p from scrolling. The films drive p and the camera from their own clock. Nothing here is a real
// Great Day project; it is an illustration of what the company does.
import * as THREE from '../vendor/three.module.js';

const C = {
  lawn: 0xa9c493, lawn2: 0xb3cc9c, lot: 0xa2bd8b, road: 0x5f646c, walk: 0xd6d1c6, curb: 0xc3beb3,
  stucco: 0xd8ccb0, brick: 0xa4664a, oldRoof: 0x6a5a4b, oldTrim: 0xe7dfcd, oldWin: 0x4f6475, rail: 0x8c8477,
  navy: 0x1e3366, navyDeep: 0x14254a, wood: 0xc98a4b, cream: 0xf3ede1, roof: 0x24272d, concrete: 0xb9b6ae,
  stud: 0xd9b07a, glass: 0x2a3b55, glow: 0xffc76a, sun: 0xf5b82e, trunk: 0x6b4f37, fir: 0x2f5a46, fir2: 0x3b6b52, leaf: 0x6f9a62,
};
const cl = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const seg = (p, a, b) => cl((p - a) / (b - a));
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const out = (x) => 1 - Math.pow(1 - x, 3);
const back = (x) => { const k = x - 1; return 1 + 2.4 * k * k * k + 1.4 * k * k; };
const lerp = (a, b, k) => a + (b - a) * k;
const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: o.r ?? 0.86, metalness: o.m ?? 0, emissive: o.e ?? 0x000000, emissiveIntensity: o.ei ?? 0, flatShading: o.flat ?? false, transparent: !!o.t, opacity: o.o ?? 1 });
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

function box(w, h, d, m, x = 0, y = 0, z = 0, shadow = true) {
  const g = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  g.position.set(x, y, z); g.castShadow = shadow; g.receiveShadow = true; return g;
}
// A gable prism: a triangle of width w and height h, extruded along z for length d, sitting on y=0.
function gable(w, h, d, m) {
  const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(0, h); s.closePath();
  const geo = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); geo.translate(0, 0, -d / 2);
  const mesh = new THREE.Mesh(geo, m); mesh.castShadow = true; mesh.receiveShadow = true; return mesh;
}
// A low hip roof for the old house: a squashed pyramid.
function hip(w, d, h, m) {
  const geo = new THREE.ConeGeometry(Math.SQRT1_2, 1, 4, 1); geo.rotateY(Math.PI / 4); geo.translate(0, 0.5, 0);
  const mesh = new THREE.Mesh(geo, m); mesh.scale.set(w, h, d); mesh.castShadow = true; mesh.receiveShadow = true; return mesh;
}

/* ───────────────────────── The old house ───────────────────────── */
function oldHouse(seed = 1, palette = 0) {
  const r = rng(seed);
  const walls = [C.stucco, 0xd1c9b8, 0xdcc8a6][palette % 3], bricks = [C.brick, 0x9a6a55, 0x8f5d48][palette % 3];
  const g = new THREE.Group(), parts = [];
  const add = (mesh) => { g.add(mesh); parts.push(mesh); return mesh; };
  const W = 8.4, D = 11, H1 = 2.7, H2 = 2.8;
  add(box(W, H1, D, mat(bricks), 0, H1 / 2, -D / 2));
  add(box(W, H2, D, mat(walls), 0, H1 + H2 / 2, -D / 2));
  add(box(W + 0.5, 0.18, 2.2, mat(C.oldTrim), 0, H1, 1.0));               // balcony deck
  for (let i = 0; i < 15; i++) add(box(0.07, 0.9, 0.07, mat(C.rail), -W / 2 + 0.1 + i * (W / 14), H1 + 0.55, 2.0, false));
  add(box(W + 0.5, 0.08, 0.1, mat(C.rail), 0, H1 + 1.0, 2.05, false));
  for (const x of [-2.5, 2.5]) add(box(2.2, 1.2, 0.08, mat(C.oldWin, { r: 0.35 }), x, H1 + 1.5, 0.03, false));
  for (const x of [-2.7, 2.7]) add(box(1.5, 1.0, 0.08, mat(C.oldWin, { r: 0.35 }), x, 1.4, 0.03, false));
  add(box(1.0, 2.1, 0.1, mat(0x5b4434), 0, 1.05, 0.04, false));
  const roof = add(hip(W + 1.2, D + 1.2, 1.5, mat(C.oldRoof)));
  roof.position.set(0, H1 + H2, -D / 2);
  add(box(0.8, 1.6, 0.8, mat(bricks), 2.6, H1 + H2 + 0.9, -7));             // chimney
  // moss and a blue tarp: sixty years of weather
  const moss = mat(0x6f8a52); for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.5 + r() * 0.4, 8, 6), moss); m.scale.y = 0.18; m.position.set(-3 + r() * 6, H1 + H2 + 0.5 + r() * 0.4, -2 - r() * 7); add(m); }
  const tarp = add(box(2.6, 0.05, 2.0, mat(0x3f6fb5, { r: 0.5 }), -1.2, H1 + H2 + 0.75, -3.4, false)); tarp.rotation.x = -0.25;
  g.userData.parts = parts.map((m) => ({ m, base: m.position.clone(), rot: m.rotation.clone(), sc: m.scale.clone(), dx: (r() - 0.5) * 2, dz: (r() - 0.5) * 2, spin: (r() - 0.5) * 2, delay: r() }));
  return g;
}
// k from 0 (standing) to 1 (gone). Pieces lift, tumble and shrink into the ground like a fast demolition.
function demolish(house, k) {
  const parts = house.userData.parts;
  for (const p of parts) {
    const t = cl((k - p.delay * 0.45) / 0.55);
    const up = Math.sin(Math.PI * t) * 2.2 * (1 - p.delay * 0.4);
    p.m.position.set(p.base.x + p.dx * t * 1.4, p.base.y + up - t * t * p.base.y, p.base.z + p.dz * t * 1.4);
    p.m.rotation.set(p.rot.x + p.spin * t * 0.9, p.rot.y + p.spin * t * 0.6, p.rot.z + p.dz * t * 0.5);
    const s = 1 - out(cl((t - 0.55) / 0.45));
    p.m.scale.copy(p.sc).multiplyScalar(s < 0.001 ? 0.001 : s);
    p.m.visible = s > 0.002;
  }
}

/* ───────────────────────── The new home ───────────────────────── */
const NEW = [
  { body: C.navy, clad: C.wood, trim: C.cream, roof: C.roof },
  { body: 0xf1ece2, clad: C.wood, trim: 0x22252b, roof: 0x22252b },
  { body: 0x7e9c86, clad: 0xe6c9a0, trim: C.cream, roof: C.navyDeep },
  { body: 0x3a3f47, clad: C.wood, trim: C.cream, roof: 0x1f2226 },
];
function newHome(palette = 0, { framing = true } = {}) {
  const P = NEW[palette % NEW.length];
  const g = new THREE.Group();
  const W = 8.2, D = 12, F1 = 3.0, F2 = 2.8, PEAK = 3.4;
  const parts = { slab: [], studs1: [], plate: [], studs2: [], truss: [], roof: [], clad: [], glass: [], garage: [] };
  const put = (key, m) => { g.add(m); parts[key].push(m); return m; };
  put('slab', box(W + 0.6, 0.35, D + 0.6, mat(C.concrete), 0, 0.175, -D / 2));
  put('slab', box(3.6, 0.3, 6.5, mat(C.concrete), W / 2 + 1.9, 0.15, -3.4));
  if (framing) {
    const sm = mat(C.stud, { r: 0.75 });
    const studGeo = new THREE.BoxGeometry(0.09, 1, 0.14);
    const ring = (y0, h, key) => {
      const pts = [];
      for (let x = -W / 2; x <= W / 2 + 0.01; x += 0.6) { pts.push([x, -0.07]); pts.push([x, -D + 0.07]); }
      for (let z = -0.6; z > -D + 0.3; z -= 0.6) { pts.push([-W / 2 + 0.05, z]); pts.push([W / 2 - 0.05, z]); }
      const inst = new THREE.InstancedMesh(studGeo, sm, pts.length); inst.castShadow = true; inst.receiveShadow = true;
      inst.userData = { pts, y0, h };
      put(key, inst);
      return inst;
    };
    ring(0.35, F1, 'studs1');
    put('plate', box(W + 0.2, 0.3, D + 0.2, mat(0xcfa36e), 0, 0.35 + F1 + 0.15, -D / 2));
    ring(0.35 + F1 + 0.3, F2, 'studs2');
    const tm = mat(C.stud, { r: 0.75 });
    for (let i = 0; i <= 16; i++) {
      const z = -i * (D / 16);
      const t = new THREE.Group();
      const top = 0.35 + F1 + 0.3 + F2;
      const L = Math.hypot(W / 2 + 0.4, PEAK);
      const a = Math.atan2(PEAK, W / 2 + 0.4);
      const left = box(L, 0.14, 0.08, tm, -(W / 2 + 0.4) / 2, PEAK / 2, 0); left.rotation.z = a;
      const right = box(L, 0.14, 0.08, tm, (W / 2 + 0.4) / 2, PEAK / 2, 0); right.rotation.z = -a;
      const chord = box(W + 0.8, 0.12, 0.08, tm, 0, 0.06, 0);
      const king = box(0.1, PEAK, 0.08, tm, 0, PEAK / 2, 0);
      t.add(left, right, chord, king); t.position.set(0, top, z); t.userData.top = top;
      put('truss', t);
    }
  }
  const top = 0.35 + F1 + 0.3 + F2;
  // finished shell
  const bodyM = mat(P.body), cladM = mat(P.clad, { r: 0.7 }), trimM = mat(P.trim), roofM = mat(P.roof, { r: 0.6 });
  put('clad', box(W, top - 0.35, D, bodyM, 0, 0.35 + (top - 0.35) / 2, -D / 2));
  put('clad', box(3.1, top - 0.35, 0.06, cladM, 1.9, 0.35 + (top - 0.35) / 2, 0.035));
  for (let i = 0; i < 14; i++) put('clad', box(0.03, top - 0.4, 0.04, mat(0x9b6630), 0.42 + i * 0.21, 0.35 + (top - 0.35) / 2, 0.08, false));
  const gab = gable(W + 0.2, PEAK, D, bodyM); gab.position.set(0, top, -D / 2); put('clad', gab);
  const L = Math.hypot(W / 2 + 0.55, PEAK + 0.12);
  const a = Math.atan2(PEAK + 0.12, W / 2 + 0.55);
  for (const side of [-1, 1]) { const rp = box(L, 0.22, D + 0.9, roofM, side * (W / 2 + 0.55) / 2, top + (PEAK + 0.12) / 2 + 0.05, -D / 2); rp.rotation.z = -side * a; put('roof', rp); }
  put('roof', box(0.28, 0.28, D + 0.9, roofM, 0, top + PEAK + 0.12, -D / 2));
  // glass: big front window, upper window, attic triangle, side windows
  const gm = mat(C.glass, { r: 0.15, m: 0.1, e: C.glow, ei: 0 });
  const win = (w, h, x, y, z = 0.05) => { put('glass', box(w, h, 0.08, gm, x, y, z, false)); put('clad', box(w + 0.2, 0.12, 0.14, trimM, x, y - h / 2 - 0.06, z + 0.02, false)); };
  win(3.0, 2.3, -2.2, 1.75); win(3.0, 1.8, -2.2, 0.35 + F1 + 0.3 + 1.3); win(1.1, 2.1, 1.9, 0.35 + F1 + 0.3 + 1.2);
  const attic = gable(1.6, 1.1, 0.08, gm); attic.position.set(-0.0, top + 0.8, 0.07); put('glass', attic);
  put('clad', box(1.1, 2.3, 0.1, mat(C.navyDeep), 1.9, 1.5, 0.07, false));                 // door
  put('clad', box(2.0, 0.12, 1.2, trimM, 1.9, 2.75, 0.55));                                 // canopy
  for (const z of [-3.5, -7.5]) for (const y of [1.8, 4.7]) put('glass', box(0.08, 1.4, 1.8, gm, -W / 2 - 0.04, y, z, false));
  // garage
  put('garage', box(3.4, 3.0, 6.2, mat(P.trim === C.cream ? C.cream : 0xe9e4da), W / 2 + 1.9, 0.3 + 1.5, -3.4));
  put('garage', box(3.7, 0.22, 6.5, mat(P.roof), W / 2 + 1.9, 3.4, -3.4));
  put('garage', box(2.8, 2.2, 0.08, mat(0x30343b, { r: 0.5 }), W / 2 + 1.9, 1.4, -0.28, false));
  g.userData = { parts, glassMat: gm, top, W, D };
  return g;
}

// b from 0 to 1 runs the build. Studs rise wall by wall, trusses swing up one after another, then the shell closes.
function build(home, b) {
  const P = home.userData.parts, dummy = new THREE.Object3D();
  const sSlab = out(seg(b, 0.0, 0.1)), s1 = seg(b, 0.1, 0.32), sPlate = out(seg(b, 0.3, 0.36)), s2 = seg(b, 0.36, 0.52), sTruss = seg(b, 0.52, 0.66), sRoof = out(seg(b, 0.66, 0.76)), sClad = ease(seg(b, 0.74, 0.94)), sGar = out(seg(b, 0.8, 0.96));
  for (const m of P.slab) { m.scale.set(1, Math.max(0.001, sSlab), 1); m.visible = sSlab > 0.001; }
  const studs = (inst, k) => {
    const { pts, y0, h } = inst.userData; const n = pts.length;
    for (let i = 0; i < n; i++) {
      const t = out(cl(k * 1.6 - (i / n) * 0.6));
      dummy.position.set(pts[i][0], y0 + (h * t) / 2, pts[i][1]); dummy.scale.set(1, Math.max(0.001, h * t), 1); dummy.updateMatrix(); inst.setMatrixAt(i, dummy.matrix);
    }
    inst.instanceMatrix.needsUpdate = true; inst.visible = k > 0 && sClad < 0.98;
  };
  for (const m of P.studs1) studs(m, s1);
  for (const m of P.studs2) studs(m, s2);
  for (const m of P.plate) { m.scale.set(Math.max(0.001, sPlate), 1, Math.max(0.001, sPlate)); m.visible = sPlate > 0.001 && sClad < 0.98; }
  P.truss.forEach((t, i) => { const k = back(cl(sTruss * 1.5 - (i / P.truss.length) * 0.5)); t.scale.set(1, Math.max(0.001, k), 1); t.visible = k > 0.001 && sClad < 0.98; });
  for (const m of P.roof) { m.scale.set(1, 1, Math.max(0.001, sRoof)); m.visible = sRoof > 0.001; }
  for (const m of [...P.clad, ...P.glass]) { m.visible = sClad > 0.001; m.scale.set(1, Math.max(0.001, sClad), 1); }
  for (const m of P.garage) { m.visible = sGar > 0.001; m.scale.set(1, Math.max(0.001, sGar), 1); }
}
function lights(home, k) { home.userData.glassMat.emissiveIntensity = 1.6 * k; home.userData.glassMat.color.setHex(k > 0.05 ? 0x6b5a3a : C.glass); }

/* ───────────────────────── Nature ───────────────────────── */
function fir(h, seed) {
  const r = rng(seed), g = new THREE.Group();
  g.add(box(0.35, h * 0.25, 0.35, mat(C.trunk), 0, h * 0.125, 0));
  const col = r() > 0.5 ? C.fir : C.fir2;
  for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(h * (0.32 - i * 0.07), h * 0.45, 7), mat(col, { flat: true })); c.position.y = h * (0.35 + i * 0.2); c.castShadow = true; c.receiveShadow = true; g.add(c); }
  return g;
}
function leafy(h, seed) {
  const r = rng(seed), g = new THREE.Group();
  g.add(box(0.3, h * 0.45, 0.3, mat(C.trunk), 0, h * 0.225, 0));
  for (let i = 0; i < 3; i++) { const s = new THREE.Mesh(new THREE.IcosahedronGeometry(h * (0.26 - i * 0.03), 0), mat(i ? C.leaf : 0x5f8a55, { flat: true })); s.position.set((r() - 0.5) * h * 0.3, h * (0.62 + r() * 0.15), (r() - 0.5) * h * 0.3); s.castShadow = true; g.add(s); }
  return g;
}
// A mountain range as one painted strip: sharp peaks from a handful of random summits, snow only on the tops.
function ridge(z, base, amp, seed, colTop, colBot, snowFrac) {
  const r = rng(seed), N = 420, X0 = -1800, X1 = 1800, pos = [], col = [], idx = [];
  const peaks = []; for (let i = 0; i < 16; i++) peaks.push({ c: X0 + r() * (X1 - X0), w: 120 + r() * 260, h: 0.35 + r() * 0.65 });
  const top = new THREE.Color(colTop), bot = new THREE.Color(colBot), snow = new THREE.Color(0xf4f6fb);
  for (let i = 0; i <= N; i++) {
    const x = X0 + (X1 - X0) * (i / N);
    let h = 0.12 + 0.04 * Math.sin(x * 0.013 + seed);
    for (const pk of peaks) { const d = Math.abs(x - pk.c) / pk.w; if (d < 1) h = Math.max(h, pk.h * Math.pow(1 - d, 1.35) + 0.03 * Math.sin(x * 0.09)); }
    const y = base + amp * h;
    pos.push(x, y, z, x, -10, z);
    const c = snowFrac && h > snowFrac ? snow : top.clone().lerp(bot, 0.15 * (1 - h));
    col.push(c.r, c.g, c.b, bot.r, bot.g, bot.b);
    if (i < N) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx);
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, fog: true, side: THREE.DoubleSide }));
}
function mountains() {
  const g = new THREE.Group();
  g.add(ridge(-950, 40, 400, 3, 0x8aa2c8, 0xb8c6dc, 0.84));
  g.add(ridge(-680, 20, 220, 9, 0x6f8bb5, 0x9fb2cf, 0.9));
  g.add(ridge(-440, 0, 80, 15, 0x5e7d6f, 0x8ea596, 0));
  return g;
}

/* ───────────────────────── The sign ───────────────────────── */
function soldSign() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 320; const x = cv.getContext('2d');
  x.fillStyle = '#f5b82e'; x.fillRect(0, 0, 512, 320); x.fillStyle = '#14254a'; x.fillRect(16, 16, 480, 288);
  x.fillStyle = '#fbf8f2'; x.textAlign = 'center'; x.font = '900 128px Archivo, Arial Black, sans-serif'; x.fillText('SOLD', 256, 175);
  x.fillStyle = '#f5b82e'; x.font = '700 34px Inter, Arial, sans-serif'; x.fillText('Great Day Developments', 256, 245);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const g = new THREE.Group();
  g.add(box(0.12, 2.4, 0.12, mat(0xf3ede1), -0.9, 1.2, 0), box(0.12, 2.4, 0.12, mat(0xf3ede1), 0.9, 1.2, 0));
  const panel = new THREE.Mesh(new THREE.BoxGeometry(2.0, 1.25, 0.06), [mat(0x14254a), mat(0x14254a), mat(0x14254a), mat(0x14254a), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6 }), mat(0x14254a)]);
  panel.position.y = 1.75; panel.castShadow = true; g.add(panel);
  return g;
}

/* ───────────────────────── The crane ───────────────────────── */
function crane() {
  const g = new THREE.Group(), y = mat(C.sun, { r: 0.6 }), dark = mat(0x2a2f37);
  const H = 26, J = 30;
  for (let i = 0; i < H; i += 2) { g.add(box(1.4, 0.12, 0.12, y, 0, i + 1, 0.7, true)); g.add(box(1.4, 0.12, 0.12, y, 0, i + 1, -0.7, true)); g.add(box(0.12, 0.12, 1.4, y, 0.7, i + 1, 0, true)); g.add(box(0.12, 0.12, 1.4, y, -0.7, i + 1, 0, true)); }
  for (const [x, z] of [[0.7, 0.7], [0.7, -0.7], [-0.7, 0.7], [-0.7, -0.7]]) g.add(box(0.16, H, 0.16, y, x, H / 2, z));
  const top = new THREE.Group(); top.position.y = H;
  top.add(box(J, 0.7, 0.9, y, J / 2 - 6, 0.6, 0)); top.add(box(6, 0.8, 1.2, y, -6, 0.6, 0)); top.add(box(2.4, 1.6, 2.2, dark, -9, 0.2, 0));
  top.add(box(1.6, 1.4, 1.6, mat(0xf3ede1), 0.6, -0.4, 1.3));
  const cable = box(0.05, 1, 0.05, dark, 14, 0, 0, false); top.add(cable);
  const hook = box(0.5, 0.5, 0.5, dark, 14, 0, 0); top.add(hook);
  g.add(top); g.userData = { top, cable, hook, H };
  return g;
}

/* ───────────────────────── Sky ───────────────────────── */
function skyDome() {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(0x9fb8da) }, mid: { value: new THREE.Color(0xdfe7f1) }, bot: { value: new THREE.Color(0xf3ead8) }, sunDir: { value: new THREE.Vector3(0, 0.3, -1) }, sunCol: { value: new THREE.Color(0xffe1a0) }, sunK: { value: 0.0 } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 mid; uniform vec3 bot; uniform vec3 sunDir; uniform vec3 sunCol; uniform float sunK; varying vec3 vP;' +
      'void main(){ float y = vP.y; vec3 c = y > 0.08 ? mix(mid, top, smoothstep(0.08, 0.7, y)) : mix(bot, mid, smoothstep(-0.05, 0.08, y));' +
      ' float s = max(dot(normalize(vP), normalize(sunDir)), 0.0); c += sunCol * (pow(s, 600.0) * 1.6 + pow(s, 18.0) * 0.35) * sunK; gl_FragColor = vec4(c, 1.0); }',
  });
  return new THREE.Mesh(new THREE.SphereGeometry(1500, 32, 16), m);
}

// Time of day across the story: a grey morning, a clear build day, golden hour, then a warm sunset over the community.
const MOODS = [
  { p: 0.00, top: 0x9fb0c6, mid: 0xd3dae2, bot: 0xe6e3dc, sun: 0xe9edf2, sunI: 1.5, hemi: 1.05, sunEl: 0.6, sunAz: -0.7, sunK: 0.0 },
  { p: 0.30, top: 0x7fa8dc, mid: 0xd5e3f3, bot: 0xf3ecdc, sun: 0xfff3dc, sunI: 2.8, hemi: 0.85, sunEl: 0.75, sunAz: -0.7, sunK: 0.5 },
  { p: 0.70, top: 0x7d9fd0, mid: 0xf3dcb8, bot: 0xf8d6a2, sun: 0xffd494, sunI: 3.0, hemi: 0.7, sunEl: 0.32, sunAz: -0.9, sunK: 1.0 },
  { p: 1.00, top: 0x6283bb, mid: 0xf2c49a, bot: 0xf7cb8c, sun: 0xffbf7a, sunI: 2.6, hemi: 0.65, sunEl: 0.22, sunAz: -1.1, sunK: 1.0 },
];
function mood(p) {
  let i = 0; while (i < MOODS.length - 2 && p > MOODS[i + 1].p) i++;
  const a = MOODS[i], b = MOODS[i + 1], k = ease(seg(p, a.p, b.p));
  const col = (x, y) => new THREE.Color(x).lerp(new THREE.Color(y), k);
  return { top: col(a.top, b.top), mid: col(a.mid, b.mid), bot: col(a.bot, b.bot), sun: col(a.sun, b.sun), sunI: lerp(a.sunI, b.sunI, k), hemi: lerp(a.hemi, b.hemi, k), sunEl: lerp(a.sunEl, b.sunEl, k), sunAz: lerp(a.sunAz, b.sunAz, k), sunK: lerp(a.sunK, b.sunK, k) };
}

/* ───────────────────────── Camera path ───────────────────────── */
const SHOTS = [
  { p: 0.00, pos: [13, 3.0, 16], at: [0, 3.2, -5] },
  { p: 0.16, pos: [9, 3.6, 15], at: [0, 3.2, -5] },
  { p: 0.32, pos: [-12, 7.5, 14], at: [0, 2.0, -6] },
  { p: 0.48, pos: [-9, 5.2, 11], at: [0, 3.4, -6] },
  { p: 0.62, pos: [-6, 9.5, 17], at: [0, 4.8, -6] },
  { p: 0.74, pos: [6.5, 2.3, 13.5], at: [0.6, 3.8, -5] },
  { p: 0.84, pos: [16, 9, 26], at: [0, 2.5, -6] },
  { p: 1.00, pos: [46, 58, 78], at: [0, 0, -18] },
];
function shot(p) {
  let i = 0; while (i < SHOTS.length - 2 && p > SHOTS[i + 1].p) i++;
  const a = SHOTS[i], b = SHOTS[i + 1], k = ease(seg(p, a.p, b.p));
  return { pos: a.pos.map((v, j) => lerp(v, b.pos[j], k)), at: a.at.map((v, j) => lerp(v, b.at[j], k)) };
}

/* ───────────────────────── The world ───────────────────────── */
export function createWorld(canvas, opts = {}) {
  const small = Math.min(window.innerWidth, window.innerHeight) < 700;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: !!opts.preserve, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, opts.pixelRatio || (small ? 1.5 : 2)));
  renderer.shadowMap.enabled = opts.shadows !== false; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.22; renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xdfe7f1, 120, 900);
  const sky = skyDome(); scene.add(sky);
  const camera = new THREE.PerspectiveCamera(opts.fov || 38, 1, 0.3, 3000);
  const hemi = new THREE.HemisphereLight(0xdfe9ff, 0x9a8c70, 0.8); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.castShadow = true;
  sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.04;
  const sc = sun.shadow.camera; sc.near = 1; sc.far = 260; sc.left = -30; sc.right = 30; sc.top = 30; sc.bottom = -30;
  scene.add(sun, sun.target);

  // ground, street and lots
  const ground = box(2400, 0.2, 2400, mat(C.lawn), 0, -0.1, 0, false); ground.castShadow = false; scene.add(ground);
  scene.add(box(400, 0.06, 8, mat(C.road, { r: 0.95 }), 0, 0.01, 10.5, false));
  for (const z of [5.7, 15.3]) scene.add(box(400, 0.12, 1.6, mat(C.walk), 0, 0.06, z, false));
  for (let i = -20; i < 20; i++) scene.add(box(1.8, 0.07, 0.16, mat(0xe9e3d3), i * 6, 0.05, 10.5, false));
  scene.add(box(400, 0.06, 7, mat(C.road, { r: 0.95 }), 0, 0.01, -47, false));                         // the lane behind
  for (let i = -6; i <= 6; i++) { const l = box(13.6, 0.04, 36, mat(i % 2 ? C.lawn2 : C.lot), i * 14, 0.02, -18, false); l.castShadow = false; scene.add(l); scene.add(box(3.2, 0.06, 5.4, mat(C.walk), i * 14 + 6.0, 0.04, 2.6, false)); for (let k = 0; k < 12; k++) scene.add(box(0.08, 0.8, 0.08, mat(0xf1ece2), i * 14 - 6.9, 0.4, -1 - k * 3, false)); }
  scene.add(mountains());

  // the hero lot: old house, then the new home and its sign
  const hero = new THREE.Group(); scene.add(hero);
  const old = oldHouse(3, 0); old.userData.roofW = 9.6; old.userData.roofD = 12.2; hero.add(old);
  const home = newHome(0); hero.add(home);
  const sign = soldSign(); sign.position.set(-2.4, 0, 4.4); sign.rotation.y = 0.3; hero.add(sign);
  const stakes = new THREE.Group(); for (const [x, z] of [[-4.6, 0.6], [4.6, 0.6], [-4.6, -12.6], [4.6, -12.6]]) stakes.add(box(0.08, 0.9, 0.08, mat(0xff8a3d), x, 0.45, z, false)); hero.add(stakes);
  const crn = crane(); crn.position.set(-9.5, 0, -16); hero.add(crn);
  const heroTrees = [fir(9, 11), leafy(6, 12)]; heroTrees[0].position.set(-4.6, 0, -15); heroTrees[1].position.set(7.8, 0, 4.6); heroTrees.forEach((t) => hero.add(t));

  // the street: neighbours start old and turn new in the last part of the story
  const street = [];
  const r = rng(41);
  const slots = [];
  for (let i = -5; i <= 5; i++) if (i) slots.push({ x: i * 14, z: 0, ry: 0, wave: Math.abs(i) });
  for (let i = -5; i <= 5; i++) slots.push({ x: i * 14 + 7, z: 24, ry: Math.PI, wave: 1.5 + Math.abs(i) * 0.9 });
  for (let i = -6; i <= 6; i++) slots.push({ x: i * 14, z: -54, ry: 0, wave: 3 + Math.abs(i) * 0.7 });
  for (let i = -6; i <= 6; i++) slots.push({ x: i * 14 + 7, z: -78, ry: Math.PI, wave: 4 + Math.abs(i) * 0.6 });
  slots.forEach((s, idx) => {
    const g = new THREE.Group(); g.position.set(s.x, 0, s.z + (s.ry ? -0 : 0)); g.rotation.y = s.ry;
    const o = oldHouse(100 + idx, idx % 3); o.userData.roofW = 9.6; o.userData.roofD = 12.2; g.add(o);
    const n = newHome(1 + (idx % 3), { framing: false }); build(n, 1); g.add(n); n.visible = false;
    if (r() > 0.35) { const t = r() > 0.5 ? fir(7 + r() * 5, idx) : leafy(5 + r() * 2, idx); t.position.set(4 + r(), 0, -14 - r() * 3); g.add(t); }
    scene.add(g); street.push({ g, o, n, wave: s.wave, gone: false });
  });
  // a few big firs and a park at the end of the street
  for (let i = 0; i < 26; i++) { const t = fir(10 + r() * 8, 300 + i); t.position.set(-70 + r() * 140, 0, -100 - r() * 60); scene.add(t); }
  for (let i = 0; i < 14; i++) { const t = (r() > 0.4 ? leafy : fir)(6 + r() * 4, 400 + i); t.position.set(62 + r() * 18, 0, -40 + r() * 70); scene.add(t); }

  let story = 0, override = null, W = 1, H = 1;
  function resize(w, h) { W = w; H = h; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  function setStory(p) { story = cl(p); }
  function setCamera(pos, at, fov) { override = pos ? { pos, at, fov } : null; }

  function apply(p, time) {
    // old house comes down, the lot is staked, the home is built and lit, the sign drops in
    const dem = seg(p, 0.17, 0.3);
    demolish(old, ease(dem)); old.visible = dem < 1;
    stakes.visible = p > 0.27 && p < 0.42; stakes.children.forEach((s, i) => { s.scale.y = Math.max(0.001, out(seg(p, 0.27 + i * 0.01, 0.31 + i * 0.01))); });
    const b = seg(p, 0.32, 0.72); build(home, b); home.visible = b > 0;
    lights(home, out(seg(p, 0.76, 0.82)));
    const sd = seg(p, 0.73, 0.78); sign.visible = sd > 0; sign.position.y = (1 - back(sd)) * 6; sign.rotation.z = (1 - sd) * 0.2;
    heroTrees[1].scale.setScalar(lerp(0.85, 1.05, seg(p, 0.6, 0.9)));
    const ck = out(seg(p, 0.3, 0.36)) * (1 - out(seg(p, 0.72, 0.78)));
    crn.visible = ck > 0.01; crn.scale.set(1, Math.max(0.001, ck), 1);
    crn.userData.top.rotation.y = -0.9 + Math.sin(seg(p, 0.34, 0.72) * Math.PI * 3) * 0.7;
    const drop = 6 + Math.sin(seg(p, 0.34, 0.72) * Math.PI * 6) * 5; crn.userData.cable.scale.y = drop; crn.userData.cable.position.y = -drop / 2; crn.userData.hook.position.y = -drop;
    // the street turns new
    const sp = seg(p, 0.82, 1.0);
    for (const s of street) {
      const k = cl(sp * 7.5 - s.wave * 0.8);
      demolish(s.o, ease(cl(k * 2))); s.o.visible = k < 0.5;
      const rise = back(cl(k * 2 - 1)); s.n.visible = k > 0.5; s.n.scale.set(1, Math.max(0.001, rise), 1);
      lights(s.n, k > 0.95 ? out(seg(p, 0.92, 1.0)) * 0.9 : 0);
    }
    // light
    const m = mood(p);
    sky.material.uniforms.top.value.copy(m.top); sky.material.uniforms.mid.value.copy(m.mid); sky.material.uniforms.bot.value.copy(m.bot);
    scene.fog.color.copy(m.mid).lerp(m.bot, 0.5);
    const dir = new THREE.Vector3(Math.sin(m.sunAz) * Math.cos(m.sunEl), Math.sin(m.sunEl), Math.cos(m.sunAz) * Math.cos(m.sunEl));
    sky.material.uniforms.sunDir.value.copy(dir); sky.material.uniforms.sunCol.value.copy(m.sun); sky.material.uniforms.sunK.value = m.sunK;
    hemi.intensity = m.hemi; sun.intensity = m.sunI; sun.color.copy(m.sun);
    const focus = p > 0.84 ? new THREE.Vector3(0, 0, -20) : new THREE.Vector3(0, 0, -5);
    const span = lerp(22, 110, seg(p, 0.84, 1));
    sc.left = -span; sc.right = span; sc.top = span; sc.bottom = -span; sc.far = 200 + span * 2; sc.updateProjectionMatrix();
    sun.position.copy(focus).addScaledVector(dir, 80 + span); sun.target.position.copy(focus);
    // camera, with a slow breath so it never feels frozen
    const s = override || shot(p);
    const breath = override ? 0 : 1;
    // A tall phone screen sees less width, so the camera steps back along its line of sight to keep the house whole.
    const far = !override && camera.aspect < 1.2 ? 1 + Math.min(0.25, (1.2 - camera.aspect) * 0.35) : 1;
    if (!override) {
      // Keep the width a wide screen sees: a taller screen gets a wider vertical view, within reason.
      const baseV = opts.fov || 38, ref = 1.6, hHalf = Math.atan(Math.tan((baseV * Math.PI) / 360) * ref);
      const want = camera.aspect < ref ? Math.min(68, (2 * Math.atan(Math.tan(hHalf) / camera.aspect) * 180) / Math.PI) : baseV;
      if (Math.abs(camera.fov - want) > 0.01) { camera.fov = want; camera.updateProjectionMatrix(); }
    }
    const px = s.at[0] + (s.pos[0] - s.at[0]) * far, py = s.at[1] + (s.pos[1] - s.at[1]) * (far > 1 ? 1 + (far - 1) * 0.6 : 1), pz = s.at[2] + (s.pos[2] - s.at[2]) * far;
    camera.position.set(px + Math.sin(time * 0.21) * 0.35 * breath, py + Math.sin(time * 0.17) * 0.12 * breath, pz);
    camera.lookAt(s.at[0], s.at[1], s.at[2]);
    if (override && override.fov && camera.fov !== override.fov) { camera.fov = override.fov; camera.updateProjectionMatrix(); }
  }
  function render(time = 0, p = story) { apply(p, time); renderer.render(scene, camera); }
  return { renderer, scene, camera, resize, setStory, setCamera, render, get story() { return story; } };
}
