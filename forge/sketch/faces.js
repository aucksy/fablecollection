// Eight moving sketches. Dial = 480 wide, middle = 0,0. draw(g, t, d, p, aod): t = time, d = data, p = colours.
const TAU = Math.PI * 2, rad = a => a * Math.PI / 180, mix = (a, b, k) => a + (b - a) * k;
const HX = new Map(), hex = c => { let v = HX.get(c); if (!v) { if (HX.size > 4000) HX.clear(); HX.set(c, v = hex0(c)); } return v; }, hex0 = c => c[0] == '#' ? [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)) : c.match(/[\d.]+/g).slice(0, 3).map(Number);
const blend = (a, b, k) => { const x = hex(a), y = hex(b); return `rgb(${x.map((v, i) => Math.round(mix(v, y[i], k))).join()})`; };
const ramp = (cs, k) => { k = Math.max(0, Math.min(.9999, k)) * (cs.length - 1); const i = Math.floor(k); return blend(cs[i], cs[i + 1], k - i); };
const alpha = (c, o) => `rgba(${hex(c).join()},${o})`;
const ICON = {
  power: 'M13.5 2 5 13.500h6L10 22l9-12h-6.200z',
  heart: 'M12 21C5 15.500 2 12.300 2 8.200A5.200 5.200 0 0 1 12 6a5.200 5.200 0 0 1 10 2.200c0 4.100-3 7.300-10 12.800z',
  rain: 'M12 2c4 5 7 9 7 13a7 7 0 0 1-14 0c0-4 3-8 7-13z',
  steps: 'M7.500 2c2.400 0 3.400 2.400 3.100 5.200-.2 1.800-.7 3-.9 4.400H5.500C4.900 9.600 4 7.800 4.200 6 4.400 3.600 5.500 2 7.500 2zM5.700 13.300h3.900c.2 2.800-.5 4.200-2 4.200s-2.100-1.400-1.900-4.200zM16.500 6c-2.400 0-3.400 2.400-3.100 5.200.2 1.800.7 3 .9 4.400h4.200c.6-2 1.500-3.800 1.300-5.600C19.600 7.600 18.500 6 16.500 6zM18.300 17.300h-3.900c-.2 2.800.5 4.200 2 4.200s2.100-1.400 1.900-4.200z',
  sun: 'M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zM11 1h2v4h-2zM11 19h2v4h-2zM1 11h4v2H1zM19 11h4v2h-4zM3.500 4.900l1.400-1.400 2.800 2.800-1.400 1.400zM16.300 17.700l1.400-1.400 2.800 2.800-1.400 1.400zM3.500 19.100l2.800-2.800 1.400 1.400-2.800 2.800zM16.300 6.300l2.800-2.800 1.400 1.400-2.800 2.800z',
  dusk: 'M2 17h20v2H2zM6 15a6 6 0 0 1 12 0zM11 3h2v4h-2zM3.500 7.400l1.400-1.400 2.600 2.600-1.400 1.400zM16.500 8.600 19.100 6l1.400 1.400-2.600 2.600z',
};
for (const k in ICON) ICON[k] = new Path2D(ICON[k]);
function icon(g, k, x, y, s, c) { g.save(); g.translate(x - s / 2, y - s / 2); g.scale(s / 24, s / 24); g.fillStyle = c; g.fill(ICON[k]); g.restore(); }
function type(g, s, x, y, font, size, c, sp = 0, al = 'center') {
  g.font = `${size}px ${font}`; g.letterSpacing = sp + 'px'; g.textAlign = al; g.textBaseline = 'alphabetic'; g.fillStyle = c;
  const m = g.measureText('0'); g.fillText(s, x + (al == 'center' ? sp / 2 : 0), y + m.actualBoundingBoxAscent / 2);
}
const disc = (g, x, y, r, c) => { g.beginPath(); g.arc(x, y, r, 0, TAU); g.fillStyle = c; g.fill(); };
const ring = (g, x, y, r, w, c, a = 0, b = TAU) => { g.beginPath(); g.arc(x, y, r, a, b); g.lineWidth = w; g.strokeStyle = c; g.stroke(); };
const fill = (g, c) => { g.fillStyle = c; g.fillRect(-240, -240, 480, 480); };
const two = n => String(n).padStart(2, '0');
const lin = (g, y0, y1, cs, x0 = 0, x1 = 0) => { const q = g.createLinearGradient(x0, y0, x1, y1); cs.forEach((c, i) => q.addColorStop(i / (cs.length - 1), c)); return q; };
const data = d => [d.power, d.steps, d.heart, d.sun, d.rain, d.dusk];
const stack = (g, c, x, y, font, size, ink, soft = ink) => { icon(g, c.i, x, y - size * .62, size * .86, soft); type(g, c.v, x, y + size * .5, font, size, ink); };

// ---------- 1 Swirl ----------
function blade(g) { g.beginPath(); g.moveTo(-6, -58); g.bezierCurveTo(-92, -84, -112, -176, -44, -224); g.bezierCurveTo(8, -238, 74, -224, 112, -184); g.bezierCurveTo(66, -168, 52, -112, 62, -44); g.closePath(); }
function swirl(g, t, d, p, aod) {
  fill(g, aod ? '#000' : p.bg); const cs = data(d);
  if (!aod) g.globalCompositeOperation = p.dark ? 'screen' : 'multiply';
  cs.forEach((c, i) => {
    g.save(); g.rotate(rad(i * 60));
    if (aod) { blade(g); g.lineWidth = 1.500; g.strokeStyle = alpha(p.c[i], .55); g.stroke(); }
    else {
      blade(g); g.fillStyle = alpha(p.c[i], p.dark ? .24 : .24); g.fill();
      const k = mix(.44, 1, c.f) * (1 + .006 * Math.sin(t.s * 1.05 + i)); g.rotate(rad(-26 * (1 - k))); g.scale(k, k); blade(g); g.fillStyle = lin(g, -230, -50, [alpha(p.c[i], 1), alpha(p.c[i], .5)]); g.fill();
    }
    g.restore();
  });
  g.globalCompositeOperation = 'source-over';
  cs.forEach((c, i) => { const a = rad(i * 60 - 90 + 3); stack(g, c, Math.cos(a) * 164, Math.sin(a) * 164, 'jost6', 27, aod ? '#a8a4ad' : p.ink); });
  if (!aod) { g.save(); g.shadowColor = p.dark ? '#000a' : alpha(p.ink, .25); g.shadowBlur = 26 * g.k; g.shadowOffsetY = 6 * g.k; disc(g, 0, 0, 94, p.mid); g.restore(); const a = rad(t.s * 6 - 90); disc(g, Math.cos(a) * 84, Math.sin(a) * 84, 3.500, p.sec); }
  else disc(g, 0, 0, 94, '#000');
  type(g, t.hm, 0, -8, 'jost4', 68, aod ? '#e9e6ee' : p.ink, -1); type(g, d.date, 0, 42, 'jost5', 19, aod ? '#8d8894' : p.ink, 1.500);
}
// ---------- 2 Columns ----------
function columns(g, t, d, p, aod) {
  fill(g, aod ? '#000' : lin(g, -240, 240, p.bg)); const cs = [d.heart, d.power, d.steps, d.sun, d.rain], w = 38, q = 20;
  if (!aod) cs.forEach((c, i) => { const x = (i - 2) * 80, y = [118, 158, 176, 158, 118][i]; const r = g.createRadialGradient(x + 26, y + 12, 4, x + 26, y + 12, 74); r.addColorStop(0, alpha(p.shade, .34)); r.addColorStop(1, alpha(p.shade, 0)); g.save(); g.translate(0, (y + 12) * .55); g.scale(1, .45); g.fillStyle = r; g.fillRect(-240, -240, 700, 700); g.restore(); });
  cs.forEach((c, i) => {
    const x = (i - 2) * 80, y0 = [118, 158, 176, 158, 118][i], y1 = y0 - 26 - mix(18, 176, c.f) * [.86, 1, 1, 1, .86][i], col = p.c[i];
    const path = (pts, f) => { g.beginPath(); pts.forEach((a, n) => n ? g.lineTo(a[0], a[1]) : g.moveTo(a[0], a[1])); g.closePath(); if (aod) { g.lineWidth = 1.300; g.strokeStyle = alpha(col, .6); g.stroke(); } else { g.fillStyle = f; g.fill(); } };
    path([[x - w, y1], [x, y1 + q], [x, y0 + q], [x - w, y0]], lin(g, y1, y0 + q, [blend(col, p.dim, .06), blend(col, p.dim, .22)]));
    path([[x + w, y1], [x, y1 + q], [x, y0 + q], [x + w, y0]], lin(g, y1, y0 + q, [blend(col, p.dim, .30), blend(col, p.dim, .52)]));
    path([[x, y1 - q], [x + w, y1], [x, y1 + q], [x - w, y1]], lin(g, y1 - q, y1 + q, [blend(col, '#ffffff', .48), blend(col, '#ffffff', .1)]));
    type(g, c.v, x, y1 - q - 17, 'outfit6', 24, aod ? '#a5a3ac' : p.ink); icon(g, c.i, x, y1 + 1, 21, aod ? '#8a8890' : p.on);
  });
  type(g, d.date, 0, -194, 'outfit6', 18, aod ? '#888' : p.ink, 3); type(g, t.hm, 0, -130, 'outfit3', 100, aod ? '#eee' : p.ink, -3);
}
// ---------- 3 Pebbles ----------
const SEEDS = [[-56, -40, 13200], [56, 44, 13200], [84, -148, 6000], [-60, -186, 3600], [-178, 40, 6400], [-88, 160, 5400], [52, 190, 3200], [188, -38, 5600]];
const PEB = SEEDS.map((s, i) => {
  let P = []; for (let k = 0; k < 18; k++) P.push([Math.cos(k / 18 * TAU) * 234, Math.sin(k / 18 * TAU) * 234]);
  SEEDS.forEach((o, j) => {
    if (i == j) return; const nx = o[0] - s[0], ny = o[1] - s[1], L = Math.hypot(nx, ny);
    const c = (o[0] ** 2 + o[1] ** 2 - o[2] - s[0] ** 2 - s[1] ** 2 + s[2]) / 2 / L - 3.500, f = q => (q[0] * nx + q[1] * ny) / L - c, Q = [];
    P.forEach((q, k) => { const r = P[(k + 1) % P.length], a = f(q), b = f(r); if (a <= 0) Q.push(q); if (a * b < 0) { const z = a / (a - b); Q.push([mix(q[0], r[0], z), mix(q[1], r[1], z)]); } }); P = Q;
  });
  P = P.filter((q, k) => { const r = P[(k + 1) % P.length]; return Math.hypot(q[0] - r[0], q[1] - r[1]) > 16; });
  for (let n = 0; n < 4; n++) P = P.flatMap((q, k) => { const r = P[(k + 1) % P.length], z = n ? .25 : .3; return [[mix(q[0], r[0], z), mix(q[1], r[1], z)], [mix(q[0], r[0], 1 - z), mix(q[1], r[1], 1 - z)]]; });
  let A = 0, X = 0, Y = 0; P.forEach((q, k) => { const r = P[(k + 1) % P.length], z = q[0] * r[1] - r[0] * q[1]; A += z; X += (q[0] + r[0]) * z; Y += (q[1] + r[1]) * z; });
  const path = new Path2D(); P.forEach((q, k) => k ? path.lineTo(q[0], q[1]) : path.moveTo(q[0], q[1])); path.closePath();
  return { path, x: X / 3 / A, y: Y / 3 / A, top: Math.min(...P.map(q => q[1])), low: Math.max(...P.map(q => q[1])) };
});
function pebbles(g, t, d, p, aod) {
  fill(g, aod ? '#000' : p.bg); const cs = [null, null, d.steps, d.rain, d.heart, d.power, d.sun, d.dusk];
  PEB.forEach((b, i) => {
    const c = cs[i];
    if (aod) { g.lineWidth = 1.500; g.strokeStyle = i < 2 ? '#5a5862' : alpha(p.c[i - 2], .5); g.stroke(b.path); }
    else if (!c) { g.fillStyle = p.stone[i]; g.fill(b.path); }
    else {
      g.save(); g.clip(b.path); fill(g, blend(p.c[i - 2], p.bg, p.light ? .55 : .27));
      const y = mix(b.low, b.top, c.f); g.beginPath(); g.moveTo(-240, 250);
      for (let x = -240; x <= 240; x += 6) g.lineTo(x, y + 3.500 * Math.sin(x / 19 + t.s * 1.300 + i)); g.lineTo(240, 250); g.closePath(); g.fillStyle = p.c[i - 2]; g.fill(); g.restore();
    }
    if (c) stack(g, c, b.x, b.y, 'outfit6', 25, aod ? '#a09da6' : p.on); else type(g, i ? t.m : t.h, b.x, b.y, 'outfit6', 104, aod ? '#ddd' : p.num[i], -3);
  });
}
// ---------- 4 Loop ----------
const LOOP = (() => { const P = [], C = 104, R = 57; for (let q = 0; q < 4; q++) { const a0 = -135 + q * 90; for (let k = 0; k < 90; k++) { const a = rad(a0 + 180 + k * 4 * -1); P.push([Math.cos(rad(a0)) * (C + R) + Math.cos(a) * R, Math.sin(rad(a0)) * (C + R) + Math.sin(a) * R, q]); } for (let k = 0; k < 45; k++) { const a = rad(a0 + k * 2); P.push([Math.cos(a) * C, Math.sin(a) * C, -1]); } } return P; })();
function loop(g, t, d, p, aod) {
  fill(g, aod ? '#000' : p.bg); if (!aod) { const q = g.createRadialGradient(0, -40, 20, 0, 0, 240); q.addColorStop(0, p.glow); q.addColorStop(1, p.bg); fill(g, q); }
  const N = LOOP.length, cs = [d.power, d.steps, d.heart, d.sun], col = k => ramp([...p.c, p.c[0]], (k % N) / N), W = aod ? 2 : 15; g.lineCap = 'round';
  const seg = (a, b, c, w) => { g.beginPath(); for (let k = a; k <= b; k++) { const q = LOOP[((k % N) + N) % N]; k == a ? g.moveTo(q[0], q[1]) : g.lineTo(q[0], q[1]); } g.lineWidth = w; g.strokeStyle = c; g.stroke(); };
  if (aod) { for (let k = 0; k < N; k += 5) seg(k, k + 5, col(k), 2); }
  else {
    seg(0, N, p.track, W);
    for (let q = 0; q < 4; q++) { const s = q * 135; for (let k = 0; k < 90 * cs[q].f; k += 3) seg(s + k, s + Math.min(k + 3, 90), col(s + k), W); for (let k = 90; k < 135; k += 3) seg(s + k, s + k + 3, col(s + k), W); }
    for (let k = 0; k < 26; k++) { const q = LOOP[Math.floor((t.s / 60 * N - k * .9 + 2 * N) % N)]; disc(g, q[0], q[1], 4.600 * (1 - k / 30), `rgba(255,255,255,${.5 * (1 - k / 26)})`); }
    const q = LOOP[Math.floor(t.s / 60 * N) % N]; disc(g, q[0], q[1], 5, '#fff');
  }
  cs.forEach((c, i) => { const a = rad(-135 + i * 90); stack(g, c, Math.cos(a) * 161, Math.sin(a) * 161, 'space5', 25, aod ? '#a5a5ad' : p.ink, aod ? '#777' : col(i * 135 + 45)); });
  type(g, t.hm, 0, -4, 'space5', 62, aod ? '#e8e8ee' : p.ink, -3); type(g, d.date, 0, 44, 'space5', 17, aod ? '#888' : p.soft, 1.500);
}
// ---------- 5 Facet ----------
function facet(g, t, d, p, aod) {
  fill(g, aod ? '#000' : p.bg); const cs = data(d), T = 116, O = 262, at = (r, a) => [Math.cos(rad(a)) * r, Math.sin(rad(a)) * r];
  const tri = (P, f) => { g.beginPath(); P.forEach((a, n) => n ? g.lineTo(a[0], a[1]) : g.moveTo(a[0], a[1])); g.closePath(); g.fillStyle = f; g.fill(); g.lineWidth = .8; g.strokeStyle = f; g.stroke(); };
  cs.forEach((c, i) => {
    const a = i * 60 - 90, v0 = at(T, a - 30), v1 = at(T, a + 30), o0 = at(O, a - 30), o1 = at(O, a + 30), m = at(T * .866, a), M = at(O * .92, a), e0 = at(176, a - 30), e1 = at(176, a + 30);
    const F = [[v0, m, e0], [m, v1, e1], [m, e0, M], [m, M, e1], [e0, o0, M], [e1, M, o1]], S = [.30, .02, .16, -.10, -.26, .10]; // how each cut stands to the lamp
    if (aod) { g.lineWidth = 1.200; g.strokeStyle = alpha(p.c[i], .5); g.beginPath(); [v0, e0, M, e1, v1].forEach((q, n) => n ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke(); }
    else {
      const paint = lit => F.forEach((f, n) => { const s = S[n] + .13 * Math.sin(t.s * .55 + n * 1.700 + i * 2.300), base = lit ? p.c[i] : blend6(p.c[i], p.deep, .30); tri(f, s > 0 ? mixTo(base, '#ffffff', s * (lit ? 1 : .35)) : mixTo(base, p.deep, -s * .9)); });
      paint(false); g.save(); g.beginPath(); const R = mix(T * .9, 236, c.f); g.arc(0, 0, R, rad(a - 30), rad(a + 30)); g.lineTo(0, 0); g.closePath(); g.clip(); paint(true); g.restore();
      g.lineWidth = 2; g.strokeStyle = '#ffffff90'; g.beginPath(); g.arc(0, 0, R, rad(a - 28), rad(a + 28)); if (c.f < .97) g.stroke();
    }
    const b = at(166, a); stack(g, c, b[0], b[1], 'jost6', 27, aod ? '#a5a3ac' : p.on);
  });
  const H = [0, 1, 2, 3, 4, 5].map(i => at(T, i * 60 - 120)); g.beginPath(); H.forEach((q, n) => n ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath();
  if (aod) { g.fillStyle = '#000'; g.fill(); } else { g.save(); g.shadowColor = '#0006'; g.shadowBlur = 18 * g.k; g.fillStyle = lin(g, -110, 110, p.table, -60, 60); g.fill(); g.restore(); g.lineWidth = 1.500; g.strokeStyle = '#ffffff70'; g.stroke(); }
  type(g, t.hm, 0, -8, 'jost4', 74, aod ? '#eee' : p.num, -1); type(g, d.date, 0, 46, 'jost5', 19, aod ? '#888' : p.num, 2);
}
const toHex = c => c[0] == '#' ? c : '#' + c.match(/\d+/g).slice(0, 3).map(v => (+v).toString(16).padStart(2, '0')).join('');
const mixTo = (a, b, k) => blend(toHex(a), toHex(b), Math.max(0, Math.min(1, k))), blend6 = (a, b, k) => toHex(blend(a, b, k));
// ---------- 6 Rays ----------
function rays(g, t, d, p, aod) {
  fill(g, aod ? '#000' : p.bg); const cs = [d.power, d.steps, d.heart, d.sun, d.rain], M = 31, D = 134, Q = 41; g.lineCap = 'round';
  cs.forEach((c, i) => {
    for (let k = 0; k < M; k++) {
      const u = (k + .5) / M, off = (u - .5) * 72, a = rad(i * 72 - 90 + off), h = D * Math.sin(rad(off)), on = u < c.f;
      const r0 = Math.abs(h) < Q ? D * Math.cos(rad(off)) + Math.sqrt(Q * Q - h * h) : 92 + (Math.abs(off) - 18) * .6, r1 = 196 + 34 * Math.cos(rad(off * 2.500)) + (on && !aod ? 1.500 * Math.sin(t.s * 1.600 - k * .35) : 0);
      const col = ramp([...p.c, p.c[0]], (i + u) / 5); g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); g.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
      g.lineWidth = aod ? 1 : on ? 4.200 : 1.600; g.strokeStyle = col; g.globalAlpha = aod ? (on ? .6 : 0) : on ? 1 : .38; g.stroke(); g.globalAlpha = 1;
    }
    const a = rad(i * 72 - 90); stack(g, c, Math.cos(a) * D, Math.sin(a) * D, 'jost5', 26, aod ? '#a5a3ac' : p.ink, aod ? '#777' : ramp([...p.c, p.c[0]], (i + .5) / 5));
  });
  const hand = (deg, L, w, c) => { g.save(); g.rotate(rad(deg)); if (!aod) { g.shadowColor = p.light ? '#0004' : '#000c'; g.shadowBlur = 8 * g.k; g.shadowOffsetY = 3 * g.k; } g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -L); g.lineWidth = w; g.strokeStyle = c; g.stroke(); g.restore(); };
  const ink = aod ? '#e6e6ea' : p.hand; hand(t.hd, 82, aod ? 6 : 11, ink); hand(t.md, 176, aod ? 4 : 7, ink);
  if (!aod) { hand(t.s * 6, 200, 2, p.sec); disc(g, 0, 0, 10, p.sec); disc(g, 0, 0, 4, p.bg); } else disc(g, 0, 0, 6, ink);
}
// ---------- 7 Elixir ----------
function elixir(g, t, d, p, aod) {
  fill(g, aod ? '#000' : lin(g, -240, 240, p.bg)); const cs = [d.heart, d.power, d.steps, d.sun, d.rain], W = 74;
  cs.forEach((c, i) => {
    const x = (i - 2) * 83, y0 = [-26, -40, -40, -40, -26][i], y1 = [122, 190, 220, 190, 122][i], box = () => { g.beginPath(); g.roundRect(x - W / 2, y0, W, y1 - y0, W / 2); };
    if (aod) { box(); g.lineWidth = 1.500; g.strokeStyle = alpha(p.c[i], .6); g.stroke(); const y = mix(y1 - 14, y0 + 8, c.f); g.beginPath(); g.moveTo(x - 24, y); g.lineTo(x + 24, y); g.stroke(); }
    else {
      box(); g.fillStyle = p.glass; g.fill(); g.save(); box(); g.clip(); const y = mix(y1 - 12, y0 + 8, c.f);
      for (const [o, dy, ph] of [[.42, -5, 2.200], [1, 0, 0]]) { g.beginPath(); g.moveTo(x - 50, 250); for (let k = -50; k <= 50; k += 4) g.lineTo(x + k, y + dy + 4 * Math.sin(k / 15 + t.s * 1.500 + i * 1.900 + ph)); g.lineTo(x + 50, 250); g.closePath(); g.globalAlpha = o; g.fillStyle = lin(g, y, y1, [p.c[i], p.e[i]]); g.fill(); g.globalAlpha = 1; }
      for (let b = 0; b < 3; b++) { const k = (t.s * .09 + b * .37 + i * .21) % 1, by = mix(y1, y + 8, k); disc(g, x + 15 * Math.sin(b * 2.600 + i), by, 2 + b, `rgba(255,255,255,${.5 * Math.sin(k * Math.PI)})`); }
      g.fillStyle = '#ffffff66'; g.beginPath(); g.roundRect(x - W / 2 + 9, y0 + 26, 5, (y1 - y0) * .42, 3); g.fill(); g.restore(); box(); g.lineWidth = 2; g.strokeStyle = p.rim; g.stroke();
    }
    stack(g, c, x, y1 - 46, 'jost6', 25, aod ? '#a5a3ac' : p.ink);
  });
  type(g, d.date, 0, -186, 'jost5', 19, aod ? '#888' : p.ink, 3); type(g, t.hm, 0, -112, 'jost3', 118, aod ? '#eee' : p.ink, -2);
}
// ---------- 8 Weave ----------
function weave(g, t, d, p, aod) {
  fill(g, aod ? '#000' : p.bg); const S = 116, B = 104, R = 240;
  const V = [d.power, d.heart, d.steps], H = [d.sun, d.rain];
  const band = (v, at, c, col, a, b) => { // one piece of a ribbon, from a to b along its length
    g.save(); const w = B / 2; const box = () => { g.beginPath(); v ? g.rect(at - w, a, B, b - a) : g.rect(a, at - w, b - a, B); };
    if (aod) { box(); g.fillStyle = '#000'; g.fill(); g.lineWidth = 1.200; g.strokeStyle = alpha(col, .55); g.beginPath(); for (const s of [-w, w]) v ? (g.moveTo(at + s, a), g.lineTo(at + s, b)) : (g.moveTo(a, at + s), g.lineTo(b, at + s)); g.stroke(); g.restore(); return; }
    g.shadowColor = p.shade; g.shadowBlur = 16 * g.k; g.shadowOffsetY = 3 * g.k; box(); g.fillStyle = blend(col, p.pale, .55); g.fill(); g.shadowColor = 'transparent'; box(); g.clip();
    const L = Math.sqrt(230 ** 2 - at ** 2), e = mix(-L, L, c.f); g.fillStyle = col; v ? g.fillRect(at - w, -e, B, 480) : g.fillRect(-240, at - w, 240 + e, B);
    g.fillStyle = '#ffffff38'; for (const s of [-w + 5, w - 7]) v ? g.fillRect(at + s, -240, 2, 480) : g.fillRect(-240, at + s, 480, 2); g.restore();
  };
  V.forEach((c, i) => band(1, (i - 1) * S, c, p.c[i], -R, R)); H.forEach((c, i) => band(0, (i * 2 - 1) * S, c, p.c[3 + i], -R, R));
  const pc = S / 2; band(1, -S, V[0], p.c[0], -S - pc, -pc); band(1, S, V[2], p.c[2], -S - pc, -pc); band(1, 0, V[1], p.c[1], pc, S + pc);
  if (!aod) { g.save(); g.shadowColor = p.shade; g.shadowBlur = 20 * g.k; g.shadowOffsetY = 4 * g.k; g.fillStyle = p.band; g.fillRect(-R, -B / 2 - 3, 480, B + 6); g.restore(); g.fillStyle = p.sec; g.fillRect(-R, B / 2 - 2, 480 * t.s / 60, 5); }
  else { g.fillStyle = '#000'; g.fillRect(-R, -B / 2 - 3, 480, B + 6); }
  const ink = aod ? '#a5a3ac' : p.ink; stack(g, V[0], -S + 6, -S + 6, 'arch7', 27, ink); stack(g, H[0], 0, -S - 4, 'arch7', 27, ink); stack(g, V[2], S - 6, -S + 6, 'arch7', 27, ink);
  icon(g, H[1].i, -S + 8, S - 2, 30, ink); type(g, H[1].v, S - 8, S - 2, 'arch7', 27, ink); stack(g, V[1], 0, S + 4, 'arch7', 27, ink);
  type(g, t.hm, 0, 0, 'arch7', 106, aod ? '#e6e6ea' : p.num, -4);
}

// ================= the black group: at most two numbers, nothing near the edge =================
const pair = (g, c, x, y, font, size, ink, soft) => { g.font = `${size}px ${font}`; g.letterSpacing = '0px'; const w = g.measureText(c.v).width, W = w + size * 1.05; icon(g, c.i, x - W / 2 + size * .42, y, size * .84, soft); type(g, c.v, x - W / 2 + size * 1.05, y, font, size, ink, 0, 'left'); };
const DIM = '#a5a3ac';
let PAD; const pad = (w, h) => { if (!PAD) PAD = document.createElement('canvas'); PAD.width = w; PAD.height = h; return PAD.getContext('2d', { willReadFrequently: true }); };
// ---------- Relief: lines that rise over the time ----------
const REL = {};
function heights(txt, font, size) {
  const key = txt + font + size; if (REL[key]) return REL[key]; const W = 400, H = 240, q = pad(W, H); q.fillStyle = '#000'; q.fillRect(0, 0, W, H); q.filter = 'blur(2.200px)'; q.translate(W / 2, H / 2); type(q, txt, 0, 0, font, size, '#fff', 2); return REL[key] = { W, H, a: q.getImageData(0, 0, W, H).data };
}
function relief(g, t, d, p, aod) {
  fill(g, '#000'); const m = heights(t.hm, 'outfit6', 138), at = (x, y) => { x = Math.round(x + m.W / 2); y = Math.round(y + m.H / 2); return x < 0 || y < 0 || x >= m.W || y >= m.H ? 0 : m.a[(y * m.W + x) * 4] / 255; };
  g.lineJoin = 'round';
  for (let k = 0, y = -92; y <= 96; y += aod ? 12 : 6.500, k++) {
    const L = 196 * Math.sqrt(Math.max(.05, 1 - (y / 150) ** 2)), pts = []; for (let x = -L; x <= L; x += 1.500) pts.push([x, y - 13 * at(x, y) - (aod ? 0 : 1.600 * Math.sin(x / 38 + t.s * .9 + k * .42)), at(x, y)]);
    g.beginPath(); pts.forEach((q, n) => n ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.lineTo(L, y + 14); g.lineTo(-L, y + 14); g.closePath(); g.fillStyle = '#000'; g.fill();
    const c = ramp(p.c, k / 29), run = hi => { g.beginPath(); let part = []; const put = () => { if (part.length > 4) part.forEach((q, n) => n ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); part = []; }; pts.forEach(q => { if ((q[2] > .5) == hi) part.push(q); else put(); }); put(); };
    const lg = g.createLinearGradient(-L, 0, L, 0), cc = toHex(c); lg.addColorStop(0, alpha(cc, 0)); lg.addColorStop(.2, alpha(cc, .34)); lg.addColorStop(.8, alpha(cc, .34)); lg.addColorStop(1, alpha(cc, 0));
    if (!aod) { run(false); g.lineWidth = 1.300; g.strokeStyle = lg; g.stroke(); } run(true); g.lineWidth = aod ? 1.600 : 3; g.strokeStyle = aod ? '#c9c7cf' : mixTo(cc, '#ffffff', .22); g.stroke();
  }
  pair(g, d.power, -58, 146, 'outfit6', 24, aod ? DIM : '#fff', aod ? DIM : toHex(ramp(p.c, .9))); pair(g, d.steps, 58, 146, 'outfit6', 24, aod ? DIM : '#fff', aod ? DIM : toHex(ramp(p.c, .9)));
}
// ---------- Veil: black figures in front of a colored mist ----------
function veil(g, t, d, p, aod) {
  fill(g, '#000');
  if (aod) { g.font = '166px outfit6'; g.letterSpacing = '-5px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 3; g.strokeStyle = '#b3b0bc'; for (const [x, y] of [[t.h, -57], [t.m, 73]]) { g.strokeText(x, -3, y); g.fillStyle = '#000'; g.fillText(x, -3, y); } }
  else {
    g.globalCompositeOperation = 'screen'; const b0 = g.createRadialGradient(0, 0, 60, 0, 0, 214); b0.addColorStop(0, alpha(p.c[0], .62)); b0.addColorStop(.62, alpha(p.c[1], .55)); b0.addColorStop(1, alpha(p.c[1], 0)); g.fillStyle = b0; g.fillRect(-240, -240, 480, 480);
    p.c.forEach((c, i) => { const a = t.s * TAU / 60 * (i % 2 ? 1 : -1) + i * 1.700, x = Math.cos(a) * 62, y = Math.sin(a * 1 + i) * 70, q = g.createRadialGradient(x, y, 0, x, y, 170); q.addColorStop(0, alpha(c, .95)); q.addColorStop(.45, alpha(c, .5)); q.addColorStop(1, alpha(c, 0)); g.fillStyle = q; g.fillRect(-240, -240, 480, 480); });
    g.globalCompositeOperation = 'multiply'; const q = g.createRadialGradient(0, 0, 130, 0, 0, 206); q.addColorStop(0, '#fff'); q.addColorStop(.5, '#9a9a9a'); q.addColorStop(1, '#000'); g.fillStyle = q; g.fillRect(-240, -240, 480, 480); g.globalCompositeOperation = 'source-over';
    type(g, t.h, 0, -65, 'outfit6', 166, '#000', -5); type(g, t.m, 0, 65, 'outfit6', 166, '#000', -5);
  }
  pair(g, d.power, 0, -192, 'outfit6', 23, aod ? DIM : '#fff', aod ? DIM : p.s); pair(g, d.steps, 0, 192, 'outfit6', 23, aod ? DIM : '#fff', aod ? DIM : p.s);
}
// ---------- Thread: one line writes the time ----------
const ONE = { // each figure stands on the line; [width, path, where the line goes on]
  0: [84, 'M42 0C78 0 78 -128 42 -128C6 -128 6 0 42 0', 0], 1: [54, 'M34 0L34 -128C28 -108 18 -98 4 -92', 0], 2: [84, 'M8 -92C10 -140 76 -138 74 -92C72 -60 28 -34 8 0', 0],
  3: [82, 'M10 -104C18 -138 72 -134 70 -98C69 -74 48 -68 32 -68C54 -68 76 -58 76 -34C76 -10 58 0 38 0', 0], 4: [88, 'M62 0L62 -128L6 -38L84 -38', 0], 5: [82, 'M70 -128L20 -128L14 -72C40 -88 76 -74 76 -40C76 -12 56 0 36 0', 0],
  6: [84, 'M62 -128C30 -108 8 -72 8 -40C8 -14 22 0 42 0C62 0 76 -16 76 -38C76 -60 62 -74 42 -74C24 -74 10 -60 8 -40', 0], 7: [80, 'M6 -128L74 -128C48 -88 32 -48 26 0', 0],
  8: [84, 'M42 0C66 0 78 -14 78 -34C78 -72 12 -62 12 -98C12 -118 24 -128 42 -128C60 -128 72 -118 72 -98C72 -62 6 -72 6 -34C6 -14 18 0 42 0', 0], 9: [84, 'M76 -88C74 -68 60 -54 42 -54C22 -54 8 -68 8 -90C8 -112 22 -128 42 -128C62 -128 76 -114 76 -88C76 -56 56 -20 26 0', 0] };
for (const k in ONE) ONE[k][1] = new Path2D(ONE[k][1]);
function thread(g, t, d, p, aod) {
  fill(g, '#000'); const k = .92, y = 34, ds = [...t.h, ':', ...t.m]; let W = 0; ds.forEach(c => W += c == ':' ? 26 : ONE[c][0] + 6); W *= k;
  const all = new Path2D(); all.moveTo(-196, y); all.lineTo(196, y); let x0 = -W / 2;
  ds.forEach(c => { if (c == ':') { x0 += 26 * k; return; } all.addPath(ONE[c][1], new DOMMatrix([k, 0, 0, k, x0 + 3, y])); x0 += (ONE[c][0] + 6) * k; });
  const paint = (w, c) => { g.lineWidth = w; g.strokeStyle = c; g.lineCap = g.lineJoin = 'round'; g.stroke(all); };
  const col = g.createLinearGradient(-200, 0, 200, 0); p.c.forEach((c, i) => col.addColorStop(i / (p.c.length - 1), c));
  if (aod) paint(2, '#bdbac4'); else { g.save(); g.shadowColor = alpha(p.c[1], .7); g.shadowBlur = 22 * g.k; paint(6, col); g.restore(); const x = mix(-196, 196, t.s / 60); disc(g, x, y, 9, '#000'); disc(g, x, y, 6, '#fff'); }
  const m = g.createLinearGradient(-200, 0, 200, 0); m.addColorStop(0, '#000'); m.addColorStop(.12, '#0000'); m.addColorStop(.88, '#0000'); m.addColorStop(1, '#000'); g.fillStyle = m; g.fillRect(-240, y - 7, 480, 14);
  pair(g, d.power, -62, 88, 'jost5', 27, aod ? DIM : '#fff', aod ? DIM : p.c[0]); pair(g, d.steps, 62, 88, 'jost5', 27, aod ? DIM : '#fff', aod ? DIM : p.c[p.c.length - 1]);
}
// ---------- Comet: two tails of light are the hands ----------
function comet(g, t, d, p, aod) {
  fill(g, '#000'); const tail = (deg, R, w, c, len) => {
    const a = rad(deg - 90), q = g.createConicGradient(a - rad(len), 0, 0); q.addColorStop(0, alpha(c, 0)); q.addColorStop(len / 360 * .55, alpha(c, .35)); q.addColorStop(len / 360, c); q.addColorStop(Math.min(1, len / 360 + .0005), alpha(c, 0)); q.addColorStop(1, alpha(c, 0));
    const x = Math.cos(a) * R, y = Math.sin(a) * R; if (aod) { ring(g, 0, 0, R, 2, '#55535c', a - rad(40), a); disc(g, x, y, w / 2, '#d8d6de'); return; }
    g.lineCap = 'butt'; ring(g, 0, 0, R, w, q, a - rad(len), a + .001); g.save(); g.shadowColor = c; g.shadowBlur = 34 * g.k; disc(g, x, y, w / 2 + .3, c); g.restore(); const h = g.createRadialGradient(x, y, 0, x, y, w / 2); h.addColorStop(0, '#fff'); h.addColorStop(.5, '#ffffffb0'); h.addColorStop(1, alpha(c, 0)); disc(g, x, y, w / 2, h);
  };
  for (let i = 0; i < 12; i++) { const a = rad(i * 30); disc(g, Math.cos(a) * 146, Math.sin(a) * 146, i % 3 ? 2 : 3.600, aod ? '#6b6973' : i % 3 ? '#8a8892' : '#fff'); }
  tail(t.hd, 108, 34, p.c[0], 150); tail(t.md, 184, 22, p.c[1], 250); if (!aod) { const a = rad(t.s * 6 - 90); disc(g, Math.cos(a) * 146, Math.sin(a) * 146, 5, p.c[2]); }
  stack(g, d.power, 0, -30, 'jost5', 28, aod ? DIM : '#fff', aod ? DIM : p.c[1]); stack(g, d.steps, 0, 38, 'jost5', 28, aod ? DIM : '#fff', aod ? DIM : p.c[0]);
}
// ---------- Fold: the figures are folded from one ribbon ----------
const BAND = { 0: [[0, 0], [1, 0], [1, 2], [0, 2], [0, 0]], 1: [[0, .5], [.62, 0], [.62, 2]], 2: [[0, 0], [1, 0], [1, .92], [0, 2], [1, 2]], 3: [[0, 0], [1, 0], [.35, .95], [1, .95], [1, 2], [0, 2]], 4: [[.12, 0], [0, 1.200], [1, 1.200], [1, 0], [1, 2]], 5: [[1, 0], [0, 0], [0, .92], [1, .92], [1, 2], [0, 2]], 6: [[1, 0], [0, 0], [0, 2], [1, 2], [1, .95], [0, .95]], 7: [[0, 0], [1, 0], [.3, 2]], 8: [[0, 1], [1, 1], [1, 0], [0, 0], [0, 2], [1, 2], [1, 1]], 9: [[1, 1.050], [0, 1.050], [0, 0], [1, 0], [1, 2], [0, 2]] };
function fold(g, t, d, p, aod) {
  fill(g, '#000'); const w = 66, h = 51, T = 25;
  const digit = (n, ox, oy, cs) => {
    const P = BAND[n].map(q => [ox + q[0] * w, oy + q[1] * h]), N = P.length - 1; g.lineCap = 'square'; g.lineJoin = 'miter';
    if (aod) { g.beginPath(); P.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.lineWidth = T; g.strokeStyle = '#a9a6b2'; g.stroke(); g.lineWidth = T - 4; g.strokeStyle = '#000'; g.stroke(); return; }
    for (let i = 0; i < N; i++) {
      const A = P[i], B = P[i + 1], L = Math.hypot(B[0] - A[0], B[1] - A[1]), u = [(B[0] - A[0]) / L * T / 2, (B[1] - A[1]) / L * T / 2], q = g.createLinearGradient(A[0] - u[0], A[1] - u[1], B[0] + u[0], B[1] + u[1]), c = toHex(ramp(cs, i / Math.max(1, N - 1) * .999));
      const e = T / (L + T); q.addColorStop(0, mixTo(c, '#ffffff', .30)); q.addColorStop(Math.min(.45, e), c); q.addColorStop(Math.max(.5, 1 - e * 1.300), c); q.addColorStop(1, mixTo(c, '#000000', n == 8 && i == N - 1 ? .06 : .52));
      g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.lineWidth = T; g.strokeStyle = q; g.stroke();
    }
  };
  const row = (s, y, cs) => { const W = s.length * w + (s.length - 1) * 48; [...s].forEach((c, i) => digit(+c, -W / 2 + i * (w + 48), y, cs)); };
  row(t.h, -126, p.a); row(t.m, 24, p.b); if (!aod) { g.fillStyle = '#ffffff22'; g.fillRect(-90, 0 - 1, 180, 2); g.fillStyle = p.a[0]; g.fillRect(-90, -1, 180 * t.s / 60, 2); } 
  stack(g, d.power, -166, 0, 'outfit6', 24, aod ? DIM : '#fff', aod ? DIM : p.a[1]); stack(g, d.steps, 166, 0, 'outfit6', 24, aod ? DIM : '#fff', aod ? DIM : p.b[1]);
}
// ---------- Mirror: the time stands on black water ----------
let MIR; function mirror(g, t, d, p, aod) {
  fill(g, '#000'); const y = 10, size = 138, k = g.k;
  if (!aod) {
    MIR = MIR || document.createElement('canvas'); MIR.width = 420 * k; MIR.height = 130 * k; const q = MIR.getContext('2d'); q.setTransform(k, 0, 0, -k, 210 * k, 0); q.font = `${size}px jost4`; type(q, t.hm, 0, -58, 'jost4', size, lin(q, 0, -118, p.c), -2);
    for (let s = 0; s < 118; s += 2) { const dx = (1 + s * .085) * Math.sin(s / 6.500 - t.s * 1.700) , o = .92 * (1 - s / 122) ** 1.300; g.globalAlpha = o; g.drawImage(MIR, 0, s * k, 420 * k, 2.200 * k, -210 + dx, y + 8 + s, 420, 2.200); } g.globalAlpha = 1;
    const l = g.createLinearGradient(-200, 0, 200, 0); l.addColorStop(0, alpha(p.c[0], 0)); l.addColorStop(.5, alpha(p.c[0], 1)); l.addColorStop(1, alpha(p.c[0], 0)); g.fillStyle = l; g.fillRect(-200, y - 1, 400, 2);
    const x = mix(-150, 150, t.s / 60), e = g.createRadialGradient(x, y, 0, x, y, 26); e.addColorStop(0, '#fff'); e.addColorStop(.15, alpha(p.c[0], .8)); e.addColorStop(1, alpha(p.c[0], 0)); g.save(); g.translate(0, y * .82); g.scale(1, .18); g.fillStyle = e; g.fillRect(x - 30, y - 30, 60, 60); g.restore();
  } else { g.fillStyle = '#3f3d46'; g.fillRect(-150, y - 1, 300, 1.500); }
  type(g, t.hm, 0, -52, 'jost4', size, aod ? '#d8d6de' : '#fff', -2); pair(g, d.power, 0, -146, 'jost5', 27, aod ? DIM : '#fff', aod ? DIM : p.c[0]); pair(g, d.steps, 0, 162, 'jost5', 27, aod ? DIM : '#fff', aod ? DIM : p.c[1]);
}
// ---------- Spiro: a drawing in light with as many tips as the hour ----------
function spiro(g, t, d, p, aod) {
  fill(g, '#000'); const n = +t.h, M = aod ? 3 : 26, turnA = aod ? 0 : t.s * TAU / 60 / n; if (!aod) g.globalCompositeOperation = 'lighter';
  for (let k = 0; k < M; k++) { const u = k / (M - 1); g.beginPath(); for (let a = 0; a <= 360; a += 1.500) { const th = rad(a), w = Math.cos(n * th + u * 3.300), r = 150 + 50 * w * (1 - .62 * u) - 22 * u; const x = Math.cos(th + turnA * (1 - 2 * u) - Math.PI / 2) * r, y = Math.sin(th + turnA * (1 - 2 * u) - Math.PI / 2) * r; a ? g.lineTo(x, y) : g.moveTo(x, y); } g.closePath(); g.lineWidth = 1.300; g.strokeStyle = aod ? '#66646e' : alpha(toHex(ramp(p.c, u)), .78); g.stroke(); }
  g.globalCompositeOperation = 'source-over'; type(g, t.hm, 0, 0, 'jost4', 66, aod ? '#e6e4ea' : '#fff', -1); pair(g, d.power, 0, -46, 'jost5', 22, aod ? DIM : '#fff', aod ? DIM : p.c[0]); pair(g, d.steps, 0, 48, 'jost5', 22, aod ? DIM : '#fff', aod ? DIM : p.c[p.c.length - 1]);
}
// ---------- Rim: black figures, only the light on their edges shows them ----------
function rim(g, t, d, p, aod) {
  fill(g, '#000'); const S = 196, rows = [[t.h, -80], [t.m, 80]];
  if (aod) { g.font = `${S}px outfit6`; g.letterSpacing = '-4px'; g.textAlign = 'center'; rows.forEach(([s, y]) => { const m = g.measureText('0').actualBoundingBoxAscent; g.lineWidth = 3; g.strokeStyle = '#b3b0bc'; g.strokeText(s, -2, y + m / 2); g.fillStyle = '#000'; g.fillText(s, -2, y + m / 2); }); }
  else rows.forEach(([s, y], i) => {
    const a = rad(t.s * 6), L = [Math.cos(a) * 1, Math.sin(a) * 1]; // the lamp goes round once a minute
    for (const [c, sx, bl, o] of [[p.c[0], -1, 30, .9], [p.c[1], 1, 30, .9]]) { g.save(); g.shadowColor = alpha(c, o); g.shadowBlur = bl * g.k; g.shadowOffsetX = (sx * 7 + L[0] * 3) * g.k; g.shadowOffsetY = (sx * 5 + L[1] * 3) * g.k; type(g, s, 0, y, 'outfit6', S, '#000', -4); g.restore(); }
    type(g, s, -3.200, y - 2.400, 'outfit6', S, mixTo(p.c[0], '#ffffff', .25), -4); type(g, s, 3.200, y + 2.400, 'outfit6', S, mixTo(p.c[1], '#ffffff', .15), -4); type(g, s, 0, y, 'outfit6', S, '#000', -4);
    const q = lin(g, y - 70, y + 70, ['#ffffff1c', '#ffffff00']); type(g, s, 0, y, 'outfit6', S, q, -4);
  });
  stack(g, d.power, -176, 0, 'outfit6', 24, aod ? DIM : '#fff', aod ? DIM : p.c[0]); stack(g, d.steps, 176, 0, 'outfit6', 24, aod ? DIM : '#fff', aod ? DIM : p.c[1]);
}

const FACES = [
  { k: 'swirl', n: 'Swirl', s: 'Six blades of colored glass. Each blade grows with its number.', draw: swirl, L: [
    { n: 'Morning', bg: '#fbf5ee', c: ['#ffb45e', '#ff8b7d', '#f58fc0', '#ab9cf2', '#7cc4f2', '#86d9b4'], ink: '#33243c', mid: '#ffffff', sec: '#ff6f61' },
    { n: 'Night glass', dark: 1, bg: '#0b0a14', c: ['#b8752a', '#b8463f', '#a83a78', '#5f4cc0', '#2878b4', '#2a9070'], ink: '#ffffff', mid: '#15121f', sec: '#ffb45e' },
    { n: 'Sorbet', bg: '#fff7f4', c: ['#ffa48f', '#ff8fa6', '#ffb199', '#ff9ec4', '#ffc58a', '#f7a6d8'], ink: '#5a1f38', mid: '#ffffff', sec: '#e8447a' },
    { n: 'Lagoon', bg: '#f2f8f7', c: ['#6fd0c0', '#5fb8d8', '#7fa4ea', '#6fc9e2', '#8fdca6', '#b7dd84'], ink: '#0f3442', mid: '#ffffff', sec: '#12899a' }] },
  { k: 'columns', n: 'Columns', s: 'Five towers. A tall tower means a big number.', draw: columns, L: [
    { n: 'Terrace', bg: ['#fdeee2', '#f7d9cd'], shade: '#7a3b4a', dim: '#5a2a52', c: ['#ff8f8a', '#ffbe6b', '#6cc9b4', '#ffd76e', '#7fb8f2'], ink: '#4a2340', on: '#4a2340' },
    { n: 'Blue hour', bg: ['#151a3c', '#2f3a72'], shade: '#060818', dim: '#141a44', c: ['#ff8fa8', '#ffc07a', '#6fe0c4', '#ffe08a', '#7fbcff'], ink: '#ffffff', on: '#1a1f47' },
    { n: 'Mint', bg: ['#e4f5ee', '#c5e6dc'], shade: '#1f5a52', dim: '#1a5560', c: ['#ff9f8a', '#ffcb70', '#5cc4a8', '#d8dd70', '#6fb8d8'], ink: '#14444a', on: '#14444a' },
    { n: 'Lilac', bg: ['#efe8fb', '#d9cdf3'], shade: '#4a3a80', dim: '#43327a', c: ['#f29ac4', '#f7b99a', '#9c8cf0', '#f3d58a', '#8fbdf5'], ink: '#33265e', on: '#33265e' }] },
  { k: 'pebbles', n: 'Pebbles', s: 'Smooth stones fit together. Water rises in each stone.', draw: pebbles, L: [
    { n: 'River', bg: '#101317', stone: ['#f4efe6', '#f4efe6'], num: ['#14202b', '#e0603f'], c: ['#5cc3b0', '#6fb1ea', '#ff8f80', '#ffc35c', '#b4a2f0', '#f4a6c0'], on: '#122029', off: '#ffffff' },
    { n: 'Seashell', light: 1, bg: '#f4ece4', stone: ['#27394a', '#27394a'], num: ['#fff6ec', '#ffb49a'], c: ['#8ccfc0', '#97c2ea', '#ffa596', '#ffcf82', '#c4b5f2', '#f6b6cc'], on: '#22303d', off: '#22303d' },
    { n: 'Forest', bg: '#0b1512', stone: ['#1f3b31', '#1f3b31'], num: ['#f0eed8', '#d8e07a'], c: ['#8fc06a', '#5fae96', '#e0a15a', '#d8d06a', '#7fb8a0', '#c9a889'], on: '#0f2019', off: '#ffffff' },
    { n: 'Berry', bg: '#160c18', stone: ['#ffd9dc', '#ffd9dc'], num: ['#4b1238', '#d6296c'], c: ['#f2759b', '#b78cf0', '#ff9a7a', '#ffc37c', '#8fa4f5', '#e58ad6'], on: '#2b0c26', off: '#ffffff' }] },
  { k: 'loop', n: 'Loop', s: 'One line that never ends. It draws four rings, and a light runs along it.', draw: loop, L: [
    { n: 'Opal', bg: '#071a1e', glow: '#12353a', track: '#1d3a40', c: ['#7ff0d0', '#6cc7ff', '#b79bff', '#ff9fc0', '#ffc68a'], ink: '#ffffff', soft: '#a9cfcf' },
    { n: 'Peach', bg: '#f8ece3', glow: '#fffaf5', track: '#ecd9cc', c: ['#ff9a76', '#ff7d92', '#d97fc4', '#ff9f6b', '#f7b955'], ink: '#4b2430', soft: '#8a5a60' },
    { n: 'Violet', bg: '#120c26', glow: '#2a1c52', track: '#2e2350', c: ['#ff8ed4', '#a98bff', '#6fa8ff', '#8ee6ff', '#d59bff'], ink: '#ffffff', soft: '#bfb0ea' },
    { n: 'Champagne', bg: '#15120f', glow: '#2b251e', track: '#37302a', c: ['#f6dfb4', '#e2b98c', '#f0d9c8', '#d8b0a0', '#fbeccc'], ink: '#fff8ec', soft: '#c9b79f' }] },
  { k: 'facet', n: 'Facet', s: 'A cut gem. Light fills each side as its number grows.', draw: facet, L: [
    { n: 'Tourmaline', bg: '#12091a', deep: '#1c0f2c', c: ['#ff9a8a', '#ff7aa8', '#c787f0', '#7c9bff', '#5fcfe0', '#7fe0b0'], table: ['#fff6f4', '#f3dcec'], num: '#3a1840', on: '#2a1030', off: '#ffffff' },
    { n: 'Emerald', bg: '#03150f', deep: '#042018', c: ['#7fe8b8', '#4fd0a0', '#36b58c', '#5fdcae', '#8ff0c6', '#48c496'], table: ['#0f5a45', '#073628'], num: '#eafff4', on: '#032318', off: '#eafff4' },
    { n: 'Sapphire', bg: '#050a20', deep: '#081236', c: ['#9cc4ff', '#6f9dff', '#5580f2', '#7fb2ff', '#a9d2ff', '#6a8cf5'], table: ['#1d3a8c', '#0c1c52'], num: '#ffffff', on: '#071238', off: '#ffffff' },
    { n: 'Champagne', bg: '#15100a', deep: '#2a1e10', c: ['#ffe9bf', '#f7d69a', '#eec384', '#ffe2b0', '#fff0d2', '#f0cd94'], table: ['#2e2417', '#171109'], num: '#ffecc8', on: '#2a1d0c', off: '#ffecc8' }] },
  { k: 'rays', n: 'Rays', s: 'Five shells of fine light. Bright lines count your number.', draw: rays, L: [
    { n: 'Peacock', bg: '#0a0f14', c: ['#4fe0c0', '#4aa8ff', '#9a7bff', '#ff7bb0', '#ffc46a'], ink: '#ffffff', hand: '#ffffff', sec: '#ffc46a' },
    { n: 'Porcelain', light: 1, bg: '#faf7f2', c: ['#1f9e94', '#2f74c9', '#7a5cc9', '#d64f86', '#e2953a'], ink: '#1f2430', hand: '#1f2430', sec: '#e0503a' },
    { n: 'Rose gold', bg: '#170f10', c: ['#ffd7b8', '#f2a68e', '#ff8fa0', '#e8b0a0', '#ffe6c4'], ink: '#fff3ea', hand: '#fff3ea', sec: '#ff8fa0' },
    { n: 'Glacier', bg: '#08111f', c: ['#e2f6ff', '#9ad8ff', '#5f9dff', '#8fb8ff', '#b8f0f0'], ink: '#ffffff', hand: '#ffffff', sec: '#7fd6ff' }] },
  { k: 'elixir', n: 'Elixir', s: 'Five glass bottles. Your day fills them.', draw: elixir, L: [
    { n: 'Parfum', bg: ['#fbf3ee', '#f1e2e2'], glass: '#ffffffa0', rim: '#ffffff', c: ['#ff9aa8', '#ffc07a', '#9adcb8', '#ffdf80', '#94c8f4'], e: ['#f2708c', '#ff9d5c', '#5fc29a', '#ffc04d', '#6aa4e8'], ink: '#3a2234' },
    { n: 'Midnight bar', bg: ['#14121f', '#262038'], glass: '#ffffff14', rim: '#ffffff38', c: ['#ff6f91', '#ffa552', '#3fcf9f', '#f2c03f', '#5aa9ff'], e: ['#b02a5c', '#c25a1c', '#157a62', '#b87f10', '#2a5cc4'], ink: '#ffffff' },
    { n: 'Citrus', bg: ['#fffbe8', '#f6efc4'], glass: '#ffffffb0', rim: '#ffffff', c: ['#ff9d7a', '#ffb84d', '#b9dc62', '#ffe05c', '#8fd8c8'], e: ['#ff7a52', '#ff9726', '#8cc23c', '#ffc928', '#55bfa9'], ink: '#33330f' },
    { n: 'Violet', bg: ['#f3eefb', '#dcd2f2'], glass: '#ffffffa0', rim: '#ffffff', c: ['#f4a3d2', '#c9a4f5', '#a3aef7', '#e3b0ee', '#a8d0f8'], e: ['#dd74b8', '#a57be6', '#7d8aec', '#c986dc', '#7cb0ee'], ink: '#2b1d50' }] },
  { k: 'weave', n: 'Weave', s: 'Silk ribbons cross. The strong color on each ribbon shows how much.', draw: weave, L: [
    { n: 'Market', bg: '#2a2036', pale: '#fff6ec', shade: '#1a0f2499', band: '#fff8ee', num: '#2a2036', sec: '#f0605a', c: ['#ffbe55', '#f5838c', '#5cc2ae', '#7fb6ee', '#b69cee'], ink: '#2a2036' },
    { n: 'Linen', bg: '#5a4c42', pale: '#fdf8f0', shade: '#3a2c2280', band: '#3d3230', num: '#fbf1e2', sec: '#e79a76', c: ['#e3b98f', '#d99b88', '#a9b896', '#c9b7a2', '#b3aebf'], ink: '#3a2d28' },
    { n: 'Lagoon', bg: '#06303c', pale: '#eefaf6', shade: '#032029a0', band: '#0a3a48', num: '#eafff8', sec: '#ffb48a', c: ['#8fe0c0', '#ffb79a', '#5cc4cc', '#7fb0e8', '#c6e58a'], ink: '#06303c' },
    { n: 'Rose', bg: '#4a1530', pale: '#fff1f1', shade: '#33081ea0', band: '#fff4f2', num: '#8a1c4c', sec: '#f2759b', c: ['#ffb199', '#f58cae', '#ffc98f', '#e39be0', '#f7a3a3'], ink: '#4a1530' }] },
  { g: 1, k: 'relief', n: 'Relief', s: 'Thin lines of light rise up and become the time.', draw: relief, L: [{ n: 'Dawn', c: ['#ff9d7a', '#ff7fae', '#a98bff', '#6fb7ff'] }, { n: 'Ice', c: ['#e8fbff', '#9fdcff', '#6fa8ff'] }, { n: 'Gold', c: ['#ffeec4', '#e9c27a', '#c98f4e'] }, { n: 'Jade', c: ['#d8ff9f', '#5fe0a8', '#3fb8d0'] }] },
  { g: 1, k: 'veil', n: 'Veil', s: 'The numbers are black. Colored mist moves behind them.', draw: veil, L: [{ n: 'Aurora', c: ['#22e0a8', '#4a7bff', '#b04aff'], s: '#7fe8c8' }, { n: 'Rose', c: ['#ff5f8f', '#ff9a4a', '#b84aff'], s: '#ff9ab8' }, { n: 'Amber', c: ['#ffb040', '#ff6a2a', '#ffd98a'], s: '#ffc878' }, { n: 'Lagoon', c: ['#20c8ff', '#2affc0', '#3a6bff'], s: '#7fe0ff' }] },
  { g: 1, k: 'thread', n: 'Thread', s: 'One line runs across the dark and writes the time.', draw: thread, L: [{ n: 'Sunset', c: ['#ffc46a', '#ff6f91', '#a98bff'] }, { n: 'Mint', c: ['#b8ff9f', '#4fe0c0', '#5fb0ff'] }, { n: 'Gold', c: ['#fff0c8', '#e4bd76', '#fff0c8'] }, { n: 'Pearl', c: ['#ffffff', '#cfd6e6', '#ffffff'] }] },
  { g: 1, k: 'comet', n: 'Comet', s: 'Two comets are the hands. Short tail: hour. Long tail: minute.', draw: comet, L: [{ n: 'Twins', c: ['#ff8f6b', '#6fc3ff', '#ffffff'] }, { n: 'Violet', c: ['#ff7ac0', '#9c8bff', '#ffffff'] }, { n: 'Gold', c: ['#fff0cf', '#e0b56a', '#ffffff'] }, { n: 'Green', c: ['#d6ff7a', '#3fe0a0', '#ffffff'] }] },
  { g: 1, k: 'fold', n: 'Fold', s: 'The numbers are folded from one ribbon.', draw: fold, L: [{ n: 'Candy', a: ['#ffc46a', '#ff7f7f', '#ff5fa8'], b: ['#8f7bff', '#5fa8ff', '#4fe0d0'] }, { n: 'Paper', a: ['#fff6e6', '#f0e2cc', '#e2ceb0'], b: ['#ff9a76', '#f57f66', '#e0645a'] }, { n: 'Gold', a: ['#ffeec4', '#e9c27a', '#d0a050'], b: ['#ffeec4', '#e9c27a', '#d0a050'] }, { n: 'Forest', a: ['#e4f58a', '#9adf7a', '#4fc48a'], b: ['#5fd8c0', '#3fb0c0', '#3f88c8'] }] },
  { g: 1, k: 'mirror', n: 'Mirror', s: 'The time stands on black water and shines back in color.', draw: mirror, L: [{ n: 'Dusk', c: ['#ff9a7a', '#e06ab8', '#6a6aff'] }, { n: 'Sea', c: ['#8ff0e0', '#3fb0ff', '#3f5fff'] }, { n: 'Gold', c: ['#ffe9b8', '#e0ac5c', '#8a5a2a'] }, { n: 'Rose', c: ['#ffd0dc', '#ff7fa8', '#b04a9a'] }] },
  { g: 1, k: 'spiro', n: 'Spiro', s: 'A drawing in light. It gets a new shape each hour.', draw: spiro, L: [{ n: 'Prism', c: ['#6fe0ff', '#8f8bff', '#ff7fc0', '#ffb870'] }, { n: 'Gold', c: ['#fff0c8', '#e4bd76', '#a86f3a'] }, { n: 'Aurora', c: ['#b8ff9f', '#3fe0b0', '#4f8fff'] }, { n: 'Rose', c: ['#ffe0d0', '#ff9aa8', '#c05fd0'] }] },
  { g: 1, k: 'rim', n: 'Rim', s: 'Black numbers. You see only the light on their edges.', draw: rim, L: [{ n: 'Neon', c: ['#ff5fa8', '#4fb8ff'] }, { n: 'Gold', c: ['#ffd98a', '#c8904a'] }, { n: 'Mint', c: ['#7affc0', '#5f8bff'] }, { n: 'Ember', c: ['#ff8a4a', '#ff3f6a'] }] },
];
const DAY = {
  morning: { power: .92, steps: .18, heart: .32, sun: .30, rain: .15, dusk: .10 }, now: { power: .78, steps: .64, heart: .45, sun: .70, rain: .20, dusk: .55 }, evening: { power: .24, steps: 1, heart: .62, sun: .42, rain: .60, dusk: .97 } };
function values(f, date) {
  const st = Math.round(f.steps * 1000) * 10;
  return { date, power: { i: 'power', f: f.power, v: Math.round(f.power * 100) + '%' }, steps: { i: 'steps', f: f.steps, v: st < 9950 ? (st / 1000).toFixed(1) + 'K' : Math.round(st / 1000) + 'K' }, heart: { i: 'heart', f: f.heart, v: String(Math.round(40 + f.heart * 80)) },
    sun: { i: 'sun', f: f.sun, v: Math.round(14 + f.sun * 10) + '°' }, rain: { i: 'rain', f: f.rain, v: Math.round(f.rain * 100) + '%' }, dusk: { i: 'dusk', f: f.dusk, v: '18:12' } };
}
function clock(h, m, s) { const H = h % 12 || 12; return { s, h: String(H), m: two(m), hm: `${H}:${two(m)}`, hd: (h % 12) * 30 + m / 2, md: m * 6 + s / 10 }; }
function paint(cv, face, look, t, d, aod) {
  const g = cv.getContext('2d'), k = cv.width / 480; g.k = k; g.setTransform(k, 0, 0, k, cv.width / 2, cv.height / 2); g.clearRect(-240, -240, 480, 480);
  g.save(); g.beginPath(); g.arc(0, 0, 239, 0, TAU); g.clip(); face.draw(g, t, d, face.L[look], aod); g.restore();
}
