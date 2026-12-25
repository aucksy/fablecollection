// After Dark, second set, and Aloft. The same rules as faces.js: 480 wide, middle = 0,0.
const rnd = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const pol = (a, r) => [Math.sin(rad(a)) * r, -Math.cos(rad(a)) * r];
const duoOne = (g, c, x, y, size, ink, soft) => { g.font = `${size}px jost6`; const w = g.measureText(c.v).width, i = size * .82, X = x - (w + i + 5) / 2; icon(g, c.i, X + i / 2, y, i, soft); type(g, c.v, X + i + 5, y, 'jost6', size, ink, 0, 'left'); };
const duo = (g, d, aod, a, b, y = 21) => { duoOne(g, d.power, 0, -y, 25, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : a); duoOne(g, d.steps, 0, y, 25, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : b); };
const glow = (g, x, y, r, c, o = 1) => { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, alpha(c, o)); q.addColorStop(.45, alpha(c, o * .3)); q.addColorStop(1, alpha(c, 0)); disc(g, x, y, r, q); };
const bright = (cs, k) => ramp(cs, (k % 1 + 1) % 1 * .9999);

// ---------- Sequin: black scales, turned over where the time is ----------
let sq = { key: '' };
function sequin(g, t, d, p, aod) {
  fill(g, '#000');
  if (sq.key != t.hm) {
    const c = document.createElement('canvas'); c.width = c.height = 480; const q = c.getContext('2d'); q.translate(240, 240);
    type(q, t.h, 0, -82, 'outfit6', 214, '#fff', -4); type(q, t.m, 0, 82, 'outfit6', 214, '#fff', -4);
    const px = q.getImageData(0, 0, 480, 480).data, L = [];
    for (let j = 0, y = -232; y < 236; y += 9.2, j++) for (let x = -234 + (j % 2) * 6.6; x < 236; x += 13.2) {
      const r = Math.hypot(x, y); if (r > 232) continue; let s = 0; for (const [a, b] of [[0, 0], [-4, 0], [4, 0], [0, -4], [0, 4]]) s += px[(Math.round(y + 240 + b) * 480 + Math.round(x + 240 + a)) * 4 + 3] || 0;
      L.push([x, y, Math.max(0, Math.min(1, s / 1275 * 1.5 - .25)), rnd(x * 3.1 + y), r]);
    }
    sq = { key: t.hm, L };
  }
  const sweep = (t.s % 12) / 12 * 900 - 450;
  for (const [x, y, on, n, r] of sq.L) {
    const wave = Math.exp(-(((x + y * .5 - sweep) / 34) ** 2)), k = on > .5 ? 1 : 0;
    if (aod) { if (k) { ring(g, x, y, 5.6, 1.1, '#8f8c98', .25, Math.PI - .25); } continue; }
    const li = .5 + .5 * Math.sin(x * .021 - y * .017 + t.s * .52 + n * 1.1), h = 8.2 * (1 - .8 * wave * (k ? 1 : .5));
    g.beginPath(); g.ellipse(x, y, 7.6, h, 0, 0, TAU);
    if (k) { g.fillStyle = blend(ramp(p.c, .5 + y / 400 + (n - .5) * .16), li > .5 ? '#ffffff' : '#0a0610', Math.abs(li - .5) * (li > .5 ? 1.0 : 1.15)); g.fill(); g.beginPath(); g.ellipse(x, y + .6, 6.6, h * .84, 0, .35, Math.PI - .35); g.lineWidth = 1.1; g.strokeStyle = '#ffffff70'; g.stroke(); }
    else { const e = Math.max(0, 1 - (r / 232) ** 3), v = (.10 + .34 * li * li) * e + wave * .5 * e; g.fillStyle = blend('#000000', '#17151c', e); g.fill(); g.beginPath(); g.ellipse(x, y, 7, h * .9, 0, .3, Math.PI - .3); g.lineWidth = 1; g.strokeStyle = alpha(p.r, v); g.stroke(); }
  }
  duoOne(g, d.power, -176, 0, 22, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[0]); duoOne(g, d.steps, 176, 0, 22, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[p.c.length - 1]);
}
// ---------- Moire: two still-looking nets; where they agree, a hand of light appears ----------
function moire(g, t, d, p, aod) {
  fill(g, '#000');
  const fan = (r0, r1, n, off, tw, w, style) => { g.beginPath(); for (let i = 0; i < n; i++) { const a = i * 360 / n + off; for (let k = 0; k <= 8; k++) { const [x, y] = pol(a + tw * (k / 8) ** 1.3, mix(r0, r1, k / 8)); k ? g.lineTo(x, y) : g.moveTo(x, y); } } g.lineWidth = w; g.strokeStyle = style; g.stroke(); };
  const net = (r0, r1, n, at, tw, cs, thin) => {
    const q = g.createRadialGradient(0, 0, r0, 0, 0, r1); cs.forEach((c, i) => q.addColorStop(i / (cs.length - 1), aod ? '#8d8a96' : c));
    const s = 360 / n, a0 = at - tw, wob = 0; // the open slots of the black net meet the lines at the hand
    fan(r0, r1, n, a0, tw, thin, q); 
    // black bars, one more than lines: they hide each line that is not near the hand
    g.save(); const m = n + 1, S = 360 / m; g.beginPath();
    for (let i = 0; i < m; i++) { const b = a0 + S / 2 + i * S; for (let k = 0; k <= 8; k++) { const f = k / 8, r = mix(r0 - 2, r1 + 2, f), [x, y] = pol(b + (tw + 0) * f ** 1.3 + wob, r); k ? g.lineTo(x, y) : g.moveTo(x, y); } }
    g.restore();
    for (let i = 0; i < m; i++) { const b = a0 + i * S; g.beginPath(); for (let k = 0; k <= 8; k++) { const f = k / 8, r = mix(r0 - 2, r1 + 2, f), [x, y] = pol(b + S * .11 + tw * f ** 1.3, r); k ? g.lineTo(x, y) : g.moveTo(x, y); } for (let k = 8; k >= 0; k--) { const f = k / 8, r = mix(r0 - 2, r1 + 2, f), [x, y] = pol(b + S * .89 + tw * f ** 1.3, r); g.lineTo(x, y); } g.closePath(); g.fillStyle = '#000'; g.fill(); }
    if (!aod) { g.globalAlpha = .17; fan(r0, r1, n, a0, tw, thin * .6, q); fan(r0, r1, m, a0 + t.s * .05, -tw * .35, thin * .5, q); g.globalAlpha = 1; }
  };
  net(124, 218, 144, t.md, 34, p.c, 2.6); net(62, 114, 90, t.hd, 24, p.h, 2.6);
  for (let i = 0; i < 12; i++) { const [x, y] = pol(i * 30, 226); disc(g, x, y, i % 3 ? 1.8 : 3.2, aod ? '#6b6973' : i % 3 ? '#77747f' : '#fff'); }
  duo(g, d, aod, p.c[1], p.h[1], 17);
}
// ---------- Ferro: black liquid metal; two hidden magnets pull it up ----------
let FE = null;
function ferro(g, t, d, p, aod) {
  fill(g, '#000');
  if (!FE) { FE = []; for (let k = 0, r = 66; k < 9; k++, r += 17.6) { const n = Math.round(TAU * r / 18); for (let i = 0; i < n; i++) FE.push([(i + (k % 2) / 2) * 360 / n, r, rnd(i * 7 + k * 31)]); } FE.sort((a, b) => b[1] - a[1]); }
  const M = [[...pol(t.md, 158), p.c[1], 1], [...pol(t.hd, 90), p.c[0], .9]];
  const L = FE.map(([a, r, n]) => { const [x, y] = pol(a, r); let h = 0, w = 0; M.forEach(([mx, my, , s], i) => { const q = Math.exp(-(((x - mx) ** 2 + (y - my) ** 2) / 1650)) * s; if (q > h) { h = q; w = i; } }); return [x, y, h * (1 + .06 * Math.sin(t.s * 2.6 + n * 6)) + .05 + .022 * Math.sin(t.s * 1.1 + a / 20 + r / 25), w, a, r, n]; });
  for (const [x, y, h, w, a, r] of L) {
    const e = Math.max(0, 1 - Math.max(0, r - 170) / 50), H = 8 + h * 66, b = 10.5 + h * 3; if (aod && h < .3) continue;
    g.save(); g.translate(x, y); g.rotate(rad(a)); // up = away from the middle = towards the eye
    const cone = () => { g.beginPath(); g.moveTo(-b, 3); g.quadraticCurveTo(-b * .32, -H * .32, 0, -H); g.quadraticCurveTo(b * .32, -H * .32, b, 3); g.quadraticCurveTo(0, b * 1.15, -b, 3); g.closePath(); };
    const k = Math.min(1, h * 1.5 + .13) * e, C = blend(blend(p.c[2], '#000000', .35), M[w][2], Math.min(1, h * 1.6));
    cone(); if (aod) { g.lineWidth = 1.3; g.strokeStyle = '#8d8a96'; g.fillStyle = '#000'; g.fill(); g.stroke(); g.restore(); continue; }
    const q = g.createLinearGradient(-b, 0, b, 0); q.addColorStop(0, blend('#000000', C, .95 * k)); q.addColorStop(.17, blend('#000000', C, .30 * k)); q.addColorStop(.36, '#020104'); q.addColorStop(.56, blend('#020104', '#ffffff', .16 * k)); q.addColorStop(.66, blend('#020104', p.c[3], .75 * k)); q.addColorStop(.8, '#050308'); q.addColorStop(1, blend('#000000', C, .5 * k));
    g.fillStyle = q; g.fill(); if (h > .16) { g.beginPath(); g.moveTo(-b * .42, -2); g.quadraticCurveTo(-b * .16, -H * .4, -.4, -H * .93); g.lineWidth = 1.5; g.strokeStyle = alpha('#ffffff', Math.min(.95, h * 1.2) * e); g.lineCap = 'round'; g.stroke(); disc(g, 0, -H + 1.5, 1.7, alpha('#ffffff', Math.min(1, h * 1.3) * e)); }
    g.restore();
  }
  disc(g, 0, 0, 52, '#000'); for (let i = 0; i < 12; i++) { const [x, y] = pol(i * 30, 229); disc(g, x, y, i % 3 ? 1.6 : 3, aod ? '#6b6973' : '#8a8792'); }
  duo(g, d, aod, p.c[1], p.c[0], 17);
}
// ---------- Betta: two fish are the hands ----------
function betta(g, t, d, p, aod) {
  fill(g, '#000');
  for (let i = 0; i < 12; i++) { const [x, y] = pol(i * 30, 224); disc(g, x, y, i % 3 ? 2 : 3.6, aod ? '#6b6973' : i % 3 ? '#6d6a78' : '#ffffff'); }
  const fish = (deg, R, z, c, ph) => {
    const at = (s, o) => { const a = deg - s / R * 57.3; return pol(a, R + o); }; // s = way back along the ring, o = to the outside
    const sway = (s, k = 1) => Math.sin(s * .03 / z - t.s * 2.1 + ph) * 7 * z * Math.min(1, s / (90 * z)) * k;
    const line = (s0, s1, f, w, st) => { g.beginPath(); for (let k = 0; k <= 14; k++) { const u = k / 14, s = mix(s0, s1, u) * z, [x, y] = at(s, (f(u) * z) + sway(s)); k ? g.lineTo(x, y) : g.moveTo(x, y); } g.lineWidth = w; g.strokeStyle = st; g.stroke(); };
    g.lineCap = 'round';
    if (!aod) {
      g.globalCompositeOperation = 'lighter'; const N = 84;
      const [gx, gy] = at(60 * z, 0); glow(g, gx, gy, 120 * z, c[1], .20);
      for (let i = 0; i < N; i++) { const v = i / (N - 1) * 2 - 1, len = 226 - 46 * v * v + 16 * Math.sin(i * .9), fl = 7 * Math.sin(t.s * 1.7 + i * .23 + ph);
        line(66, len, u => v * (4 + 72 * u ** .85) + fl * u * u + 7 * Math.sin(u * 7 + i * .16 - t.s * 1.5) * u, 4.4 * z, alpha(c[i % 5 ? 1 : 2], .15)); if (i % 7 == 0) line(66, len, u => v * (4 + 72 * u ** .85) + fl * u * u + 7 * Math.sin(u * 7 + i * .16 - t.s * 1.5) * u, 1, alpha(c[0], .55)); }
      for (const sd of [1, -1]) for (let i = 0; i < 22; i++) { const k = i / 21; line(24 + k * 34, 62 + k * 52, u => sd * (6 + (sd > 0 ? 46 : 38) * Math.sin(Math.PI * (.12 + k * .66)) * u ** .75) + 4 * Math.sin(t.s * 2 + i * .4 + u * 3) * u, 2.2 * z, alpha(c[i % 2 ? 1 : 2], .30)); }
      g.globalCompositeOperation = 'source-over';
    }
    const body = [], back = []; for (let k = 0; k <= 16; k++) { const u = k / 16, s = u * 78 * z, w = 12.5 * z * Math.sin(Math.PI * Math.min(1, u ** .62 * .93 + .03)) + .8; body.push(at(s, w + sway(s))); back.unshift(at(s, -w + sway(s))); }
    g.beginPath(); [...body, ...back].forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath();
    if (aod) { g.fillStyle = '#000'; g.fill(); g.lineWidth = 1.8; g.strokeStyle = '#b3b0bc'; g.stroke(); for (const v of [-1, -.35, .35, 1]) line(74, 170, u => v * (4 + 40 * u), 1.4, '#77747f'); return; }
    const [x0, y0] = at(0, 0), [x1, y1] = at(80 * z, 0), q = g.createLinearGradient(x0, y0, x1, y1); q.addColorStop(0, '#ffffff'); q.addColorStop(.3, c[0]); q.addColorStop(1, c[1]); g.fillStyle = q; g.fill();
    for (let k = 1; k < 9; k++) line(16 + k * 6, 20 + k * 6, u => Math.sin((u - .5) * 3) * 7 * (1 - k / 14), 1.1, alpha(c[2], .55));
    const [ex, ey] = at(10 * z, 3.2 * z); disc(g, ex, ey, 2.8 * z, '#07060c'); disc(g, ex + .7, ey - .8, .9 * z, '#fff');
  };
  fish(t.md, 160, 1.08, p.c, 0); fish(t.hd, 102, .60, p.h, 2.4);
  duo(g, d, aod, p.c[0], p.h[0], 17);
}
// ---------- Dew: a drop of water runs over tiny numbers and makes one large ----------
let DW = null;
function dew(g, t, d, p, aod) {
  fill(g, '#000'); if (!DW) { DW = []; for (let i = 0; DW.length < 150 && i < 4000; i++) { const a = rnd(i) * TAU, r = 58 + rnd(i + .3) * 172, s = 1.4 + rnd(i + .7) ** 5 * 8.5, x = Math.cos(a) * r, y = Math.sin(a) * r; if (DW.every(q => Math.hypot(q[0] - x, q[1] - y) > q[2] + s + 3)) DW.push([x, y, s]); } }
  const md = t.md, hd = t.hd, m = Math.floor(t.md / 6 + .001), marks = big => {
    for (let i = 0; i < 60; i++) { const [x, y] = pol(i * 6, 186), c = aod ? '#6b6973' : ramp(p.c, i / 60); if (big || i % 5 == 0) { g.save(); g.translate(x, y); type(g, String(i).padStart(2, '0'), 0, 0, 'jost6', big ? 14.5 : 15, big ? '#fff' : aod ? '#9b98a3' : '#ffffffa8'); g.restore(); } else disc(g, x, y, 1.3, aod ? '#6b6973' : '#ffffff66'); }
    for (let i = 0; i < 12; i++) { const [x, y] = pol(i * 30, 104); type(g, String(i || 12), x, y, 'jost6', 17, big ? '#fff' : aod ? '#77747f' : alpha('#ffffff', .5)); }
  };
  if (!aod) for (const [x, y, s] of DW) { const c = bright(p.c, (Math.atan2(y, x) / TAU + 1.25)); g.beginPath(); g.arc(x, y, s, 0, TAU); g.fillStyle = blend('#000000', c, .13); g.fill(); ring(g, x, y, s - .4, .9, alpha(c, .55), .3, 2.6); disc(g, x - s * .35, y - s * .4, Math.max(.5, s * .17), '#ffffffd0'); }
  marks(false);
  const drop = (deg, R, r, k, ph, num, size) => {
    const [x, y] = pol(deg, R), wob = aod ? 0 : 1, c = bright(p.c, deg / 360), path = () => { g.beginPath(); for (let i = 0; i <= 72; i++) { const a = i / 72 * TAU, rr = r * (1 + wob * (.022 * Math.sin(a * 2 + t.s * 1.9 + ph) + .014 * Math.sin(a * 3 - t.s * 1.3))); i ? g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr) : g.moveTo(x + rr, y); } g.closePath(); };
    if (aod) { path(); g.fillStyle = '#000'; g.fill(); g.lineWidth = 1.6; g.strokeStyle = '#8d8a96'; g.stroke(); type(g, num, x, y, 'jost6', size, '#e4e1ea'); return; }
    glow(g, x + 10, y + 16, r * 1.75, c, .5); path(); g.fillStyle = '#05040a'; g.fill(); g.save(); path(); g.clip();
    let q = g.createRadialGradient(x + r * .34, y + r * .52, r * .05, x, y, r * 1.05); q.addColorStop(0, blend(c, '#ffffff', .35)); q.addColorStop(.42, blend('#07060e', c, .62)); q.addColorStop(.8, blend('#07060e', c, .2)); q.addColorStop(1, blend('#07060e', c, .75)); g.fillStyle = q; g.fillRect(x - r * 1.2, y - r * 1.2, r * 2.4, r * 2.4);
    type(g, num, x, y, 'jost6', size, '#fff'); g.restore();
    path(); g.lineWidth = 1.4; g.strokeStyle = alpha('#ffffff', .5); g.stroke();
    ring(g, x, y, r * .84, r * .07, '#ffffffd8', rad(198), rad(248)); disc(g, x - r * .10, y - r * .84, r * .04, '#ffffffc0'); ring(g, x, y, r * .87, r * .035, '#ffffff90', rad(28), rad(72));
  };
  drop(hd, 104, 45, 0, 0, t.h, 54); drop(md, 178, 56, 0, 2, t.m, 64);
  duo(g, d, aod, p.c[0], p.c[2], 17);
}
// ---------- Raven: twelve black feathers; the hour's feather wakes up ----------
function raven(g, t, d, p, aod) {
  fill(g, '#000'); const H = Math.floor(t.hd / 30 + .001) % 12, part = (t.hd % 30) / 30;
  const feather = i => {
    let df = Math.abs(i - H); df = Math.min(df, 12 - df); const on = i == H, N = 54; g.save(); g.rotate(rad(i * 30 + 7)); if (aod && !on) { g.beginPath(); g.moveTo(0, -84); g.quadraticCurveTo(-8, -150, 5, -212); g.lineWidth = 1.2; g.strokeStyle = '#4d4b55'; g.stroke(); g.restore(); return; }
    const spine = u => [-13 * Math.sin(u * Math.PI) + 8 * u, -mix(74, 222, u)], W = u => 41 * Math.sin(Math.PI * Math.min(1, .10 + u * .84)) ** .72;
    // body first, so a feather covers the one below
    g.beginPath(); for (let k = 0; k <= 20; k++) { const u = k / 20, [x, y] = spine(u); k ? g.lineTo(x - W(u), y - 10) : g.moveTo(x - W(u), y); } for (let k = 20; k >= 0; k--) { const u = k / 20, [x, y] = spine(u); g.lineTo(x + W(u) * .8, y - 10); } g.closePath(); g.fillStyle = '#030206'; if (!aod) { g.shadowColor = '#000'; g.shadowBlur = 14 * g.k; } g.fill(); g.shadowBlur = 0;
    g.lineCap = 'round';
    for (const sd of [-1, 1]) for (let k = 0; k < N; k++) {
      const u = k / (N - 1), [x, y] = spine(u), w = W(u) * (sd > 0 ? .8 : 1) * (.94 + .06 * Math.sin(k * 2.7 + i)), lit = on && u <= part + .02, sh = Math.exp(-(((u - ((t.s * .11 + i * .083) % 1.5) + .25) / .13) ** 2));
      const col = bright(p.c, u * .62 + sd * .10 + .12 + i * .012 + Math.sin(t.s * .4) * .05), o = aod ? (lit ? .75 : .3) : lit ? .95 : on ? .40 : Math.max(.20, .40 - df * .035) + sh * .5;
      if (aod && k % 3) continue; const x1 = x + sd * w, y1 = y - 16 - w * .34;
      const q = g.createLinearGradient(x, 0, x1, 0); const cc = aod ? '#a5a3ac' : col.startsWith('#') ? col : col; q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(.12, cc.replace('rgb(', 'rgba(').replace(')', `,${(o * .45).toFixed(3)})`)); q.addColorStop(.78, cc.replace('rgb(', 'rgba(').replace(')', `,${Math.min(1, o).toFixed(3)})`)); q.addColorStop(1, 'rgba(0,0,0,0)');
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + sd * w * .55, y - 2, x1, y1); g.lineWidth = lit ? 2.5 : 2; g.strokeStyle = aod ? alpha('#a5a3ac', o * .8) : q; g.stroke();
    }
    g.beginPath(); for (let k = 0; k <= 16; k++) { const [x, y] = spine(k / 16); k ? g.lineTo(x, y) : g.moveTo(x, y + 8); } g.lineWidth = 1.7; g.strokeStyle = aod ? '#c9c6d0' : on ? '#ffffff' : '#ffffff38'; g.stroke(); g.restore();
  };
  for (let k = 6; k >= 1; k--) { feather((H + k) % 12); if (k < 6) feather((H - k + 12) % 12); } feather(H);
  const q = g.createRadialGradient(0, 0, 76, 0, 0, 108); q.addColorStop(0, '#000'); q.addColorStop(1, '#0000'); disc(g, 0, 0, 108, q); disc(g, 0, 0, 77, '#000');
  type(g, t.hm, 0, 0, 'jost5', 58, aod ? '#dcd9e2' : '#fff', -1); duoOne(g, d.power, 0, -44, 21, aod ? '#8d8a96' : '#ffffffe0', bcol(p.c[1], aod)); duoOne(g, d.steps, 0, 44, 21, aod ? '#8d8a96' : '#ffffffe0', bcol(p.c[2], aod));
}
const bcol = (c, aod) => aod ? '#77747f' : c;
// ---------- Never: a triangle that cannot be; twelve blocks, one for each hour ----------
function never(g, t, d, p, aod) {
  fill(g, '#000'); const e = 43, st = 73, H = Math.floor(t.hd / 30 + .001) % 12, dir = [[-Math.cos(rad(30)), .5], [0, -1], [Math.cos(rad(30)), .5]], C = []; let x = st * 4 / Math.sqrt(3), y = 0;
  for (let i = 0; i < 12; i++) { C.push([x, y]); const v = dir[Math.floor(i / 4)]; x += v[0] * st; y += v[1] * st; }
  g.save(); g.translate(0, 22); g.rotate(-Math.PI / 2);
  const hx = (i, r = e) => [0, 1, 2, 3, 4, 5].map(k => [C[i][0] + Math.sin(k * Math.PI / 3) * r, C[i][1] - Math.cos(k * Math.PI / 3) * r]), poly = P => { g.beginPath(); P.forEach((q, n) => n ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); };
  const run = (t.s % 12), cube = i => {
    const P = hx(i), c0 = C[i], F = [[P[5], P[0], P[1], c0], [P[1], P[2], P[3], c0], [P[3], P[4], P[5], c0]], on = i == H, col = p.c.length ? bright(p.c, i / 12) : '', dd = Math.min(Math.abs(i - run), 12 - Math.abs(i - run)), fl = Math.exp(-dd * dd * 1.1);
    F.forEach((f, k) => { poly(f); if (aod) { g.fillStyle = on ? ['#5e5b66', '#45424c', '#2c2a32'][k] : '#000'; g.fill(); g.lineWidth = 1.3; g.strokeStyle = on ? '#dcd9e2' : '#5b5964'; g.stroke(); return; }
      const lv = on ? [.0, .30, .55][k] : [.66, .82, .915][k] - fl * [.40, .3, .2][k], q = g.createLinearGradient(f[0][0], f[0][1], f[2][0], f[2][1]), a = blend(col, on && !k ? '#ffffff' : '#000000', on && !k ? .35 : lv), b = blend(col, '#000000', Math.min(.96, lv + (on ? .12 : .12))); q.addColorStop(0, a); q.addColorStop(1, b); g.fillStyle = q; g.fill(); });
    if (!aod) { g.lineJoin = 'round'; g.lineWidth = on ? 2 : 1.3; g.strokeStyle = blend(col, '#ffffff', on ? .75 : .1 + fl * .5); g.globalAlpha = on ? 1 : .5 + fl * .5; F.forEach(f => { poly(f); g.stroke(); }); g.globalAlpha = 1; }
  };
  if (!aod) glow(g, ...C[H], 118, '#ffffff', .0); if (!aod) { g.save(); g.globalAlpha = .8; const c = bright(p.c, H / 12); const q = g.createRadialGradient(...C[H], 10, ...C[H], 120); q.addColorStop(0, c); q.addColorStop(1, c.replace('rgb(', 'rgba(').replace(')', ',0)')); g.globalAlpha = .42; disc(g, ...C[H], 120, q); g.restore(); }
  for (let i = 0; i < 12; i++) cube(i);
  g.save(); g.beginPath(); g.rect(-400, -400, 800, 800); hx(1, e + .8).forEach((q, n) => n ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.clip('evenodd'); cube(0); g.restore();
  g.restore();
  type(g, t.hm, 0, 32, 'jost6', 41, aod ? '#dcd9e2' : '#fff', -1); stack(g, d.power, -138, -92, 'jost6', 24, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[0]); stack(g, d.steps, 138, -92, 'jost6', 24, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[2]);
}
// ---------- Midnight: a black cat in the dark; the time is in its eyes ----------
function midnight(g, t, d, p, aod) {
  fill(g, '#000'); const bl = (u => u < .22 ? Math.abs(1 - u / .11) : 1)((t.s + 6) % 7.5 / 1), look = aod ? 0 : 3 * Math.sin(t.s * .5), W = 92, Hh = 74;
  const almond = (k, g2 = 0) => { g.beginPath(); g.moveTo(-W - g2, 14); g.bezierCurveTo(-W * .55, 14 - (Hh * 1.32 + g2) * k, W * .42, 6 - (Hh * 1.34 + g2) * k, W + g2, -16); g.bezierCurveTo(W * .82, -16 + (Hh * 1.12 + g2) * k, -W * .3, 14 + (Hh * 1.06 + g2) * k, -W - g2, 14); g.closePath(); };
  const rimc = (o, c = p.c[0]) => aod ? alpha('#77747f', o) : alpha(c, o);
  // ears and head: only the light on their edge
  for (const s of [-1, 1]) { g.save(); g.scale(s, 1); let q = lin(g, -100, -210, [rimc(0), rimc(.85), rimc(.15)]); g.beginPath(); g.moveTo(30, -112); g.quadraticCurveTo(56, -122, 72, -138); g.quadraticCurveTo(88, -184, 112, -196); g.quadraticCurveTo(142, -166, 156, -100); g.lineWidth = 2.6; g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = q; g.stroke();
    if (!aod) for (let i = 0; i < 26; i++) { const u = i / 25; g.beginPath(); const x = mix(84, 138, u), y = mix(-126, -106, u); g.moveTo(x, y); g.quadraticCurveTo(x + 8, y - 26, mix(100, 130, u), -140 - 34 * Math.sin(u * 3) + 8 * rnd(i)); g.lineWidth = 1.1; g.strokeStyle = alpha(p.c[1], .10 + .22 * rnd(i + 4)); g.stroke(); }
    for (let i = 0; i < 4; i++) { const y = 92 + i * 9, w = aod ? 0 : 3 * Math.sin(t.s * .9 + i); g.beginPath(); g.moveTo(34, y); g.quadraticCurveTo(104, y - 22 + i * 11, 190 - i * 9, y - 26 + i * 25 + w); const k = g.createLinearGradient(30, 0, 200, 0); k.addColorStop(0, rimc(0, p.c[1])); k.addColorStop(.35, rimc(.8, '#ffffff')); k.addColorStop(1, rimc(0, p.c[1])); g.lineWidth = 1.5; g.strokeStyle = k; g.stroke(); } g.restore(); }
  for (const s of [-1, 1]) {
    g.save(); g.translate(s * 104, -14); const flip = s; g.save(); g.scale(flip, 1); g.rotate(rad(-3));
    if (aod) { almond(1); g.lineWidth = 2; g.strokeStyle = '#8d8a96'; g.stroke(); }
    else {
      glow(g, 0, 0, 150, p.c[1], .30 * bl); g.save(); almond(bl); g.clip(); const q = g.createRadialGradient(look * flip, 4, 8, 0, 0, 100); q.addColorStop(0, p.c[0]); q.addColorStop(.42, p.c[1]); q.addColorStop(.78, p.c[2]); q.addColorStop(1, '#050308'); g.fillStyle = q; g.fillRect(-120, -120, 240, 240);
      for (let i = 0; i < 130; i++) { const a = i / 130 * TAU, r0 = 26 + 26 * rnd(i), r1 = 62 + 34 * rnd(i + .4); g.beginPath(); g.moveTo(Math.cos(a) * r0 + look * flip, Math.sin(a) * r0); g.lineTo(Math.cos(a + .05) * r1, Math.sin(a + .05) * r1); g.lineWidth = 1.3; g.strokeStyle = i % 2 ? alpha('#ffffff', .20) : alpha(p.c[2], .5); g.stroke(); }
      const s2 = lin(g, -90, -20, ['#000000e0', '#00000000']); g.fillStyle = s2; g.fillRect(-120, -120, 240, 110); g.restore();
      almond(bl); g.lineWidth = 2.4; g.strokeStyle = alpha(p.c[0], .95); g.stroke();
    }
    g.restore();
    if (aod) type(g, s < 0 ? t.h : t.m, 0, 0, 'outfit6', 78, '#dcd9e2', -3);
    else { g.save(); g.scale(flip, 1); g.rotate(rad(-3)); almond(bl); g.restore(); g.clip(); type(g, s < 0 ? t.h : t.m, look, 1, 'outfit6', 90, '#07040c', -3); g.beginPath(); g.ellipse(-52, -30, 10, 5.5, -.55, 0, TAU); g.fillStyle = '#ffffffd8'; g.fill(); disc(g, 40, 32, 4, '#ffffff90'); }
    g.restore();
  }
  g.beginPath(); g.moveTo(-13, 76); g.quadraticCurveTo(0, 70, 13, 76); g.quadraticCurveTo(8, 90, 0, 91); g.quadraticCurveTo(-8, 90, -13, 76); g.fillStyle = aod ? '#55535c' : lin(g, 72, 92, [p.nose, blend(p.nose, '#000000', .6)]); g.fill();
  g.beginPath(); g.moveTo(0, 91); g.lineTo(0, 100); g.moveTo(-20, 104); g.quadraticCurveTo(-7, 113, 0, 100); g.quadraticCurveTo(7, 113, 20, 104); g.lineWidth = 2; g.lineCap = 'round'; g.strokeStyle = rimc(.55, p.nose); g.stroke();
  duoOne(g, d.power, -52, 162, 25, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[0]); duoOne(g, d.steps, 52, 162, 25, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[0]);
}
// ---------- Aloft: five balloons; a high balloon is a big number ----------
function aloft(g, t, d, p, aod) {
  fill(g, aod ? '#000' : lin(g, -240, 240, p.bg)); const cs = [d.heart, d.steps, d.power, d.rain, d.sun], X = [-162, -84, 0, 84, 162], S = [.98, 1.12, 1.22, 1.12, .98];
  if (!aod) { const sun = g.createRadialGradient(0, 236, 10, 0, 236, 330); sun.addColorStop(0, alpha(p.sun, .95)); sun.addColorStop(1, alpha(p.sun, 0)); fill(g, sun); for (let k = 0; k < 3; k++) { g.fillStyle = lin(g, 150 + k * 24, 240, [alpha(blend2(p.hill, p.bg[2]), .55 + k * .15), alpha(p.mist, .75)]); g.beginPath(); g.moveTo(-250, 250); for (let x = -250; x <= 250; x += 10) g.lineTo(x, 168 + k * 24 + 9 * Math.sin(x * .017 + k * 2 + t.s * .06) + 5 * Math.sin(x * .041 + k)); g.lineTo(250, 250); g.fill(); } }
  type(g, t.hm, 0, -152, 'jost4', 88, aod ? '#e9e6ee' : p.ink, -2); type(g, d.date, 0, -98, 'jost6', 17, aod ? '#8d8894' : p.ink, 3);
  [0, 4, 1, 3, 2].forEach(i => {
    const c = cs[i], s = S[i], lim = [-6, -26, -34, -26, -6][i], y = mix(132, lim, c.f) + (aod ? 0 : 3.5 * Math.sin(t.s * .8 + i * 1.7)), col = p.c[i]; g.save(); g.translate(X[i], y); g.rotate(aod ? 0 : rad(1.6 * Math.sin(t.s * .6 + i))); g.scale(s, s);
    const env = w => { g.beginPath(); g.moveTo(-8 * Math.min(1, w + .2), 53); g.bezierCurveTo(-20 * w, 34, -43 * w, 18, -43 * w, -6); g.bezierCurveTo(-43 * w, -56, 43 * w, -56, 43 * w, -6); g.bezierCurveTo(43 * w, 18, 20 * w, 34, 8 * Math.min(1, w + .2), 53); g.closePath(); };
    if (aod) { env(1); g.fillStyle = '#000'; g.fill(); g.lineWidth = 1.6; g.strokeStyle = alpha(col, .7); g.stroke(); g.strokeRect(-6, 62, 12, 9); }
    else {
      g.lineWidth = 1.2; g.strokeStyle = alpha(p.ink, .6); g.beginPath(); g.moveTo(-7, 53); g.lineTo(-5, 64); g.moveTo(7, 53); g.lineTo(5, 64); g.stroke(); g.fillStyle = p.bask; g.beginPath(); g.roundRect(-7, 63, 14, 11, 3); g.fill();
      env(1); g.save(); g.clip(); g.fillStyle = col; g.fillRect(-60, -60, 120, 130); g.fillStyle = blend(col, '#ffffff', .34); env(.72); g.fill(); g.fillStyle = col; env(.40); g.fill(); g.fillStyle = blend(col, '#ffffff', .34); env(.13); g.fill();
      let q = g.createRadialGradient(-16, -26, 4, 0, -4, 60); q.addColorStop(0, '#ffffff8c'); q.addColorStop(.45, '#ffffff00'); q.addColorStop(1, alpha(blend2(col, p.ink), .55)); g.fillStyle = q; g.fillRect(-60, -60, 120, 130); g.fillStyle = blend(col, p.ink, .22); g.fillRect(-20, 47, 40, 9); g.restore();
      g.fillStyle = '#fffaf4ee'; g.beginPath(); g.roundRect(-33, -20, 66, 28, 14); g.fill();
    }
    icon(g, c.i, 0, aod ? -26 : -31, 15, aod ? '#8d8a96' : p.on); type(g, c.v, 0, -6, 'jost6', 23, aod ? '#c9c6d0' : p.on); g.restore();
  });
}
const blend2 = (a, b) => { const x = hex(a), y = hex(b); return '#' + x.map((v, i) => Math.round(mix(v, y[i], .5)).toString(16).padStart(2, '0')).join(''); };

const NEW = [
  { g: 1, k: 'midnight', n: 'Midnight', s: 'A black cat sits in the dark. You see its eyes, and the time is in them. It blinks.', draw: midnight, L: [{ n: 'Amber', c: ['#ffe58a', '#ffab2e', '#a8480f'] }, { n: 'Emerald', c: ['#d9ff9a', '#4fd67a', '#0c6a58'] }, { n: 'Ice', c: ['#e6fbff', '#6cc4ff', '#2a4fc0'] }, { n: 'Violet', c: ['#ffe0fb', '#d583ff', '#6a2ac0'] }] },
  { g: 1, k: 'betta', n: 'Betta', s: 'Two fish swim round and round. The large fish shows the minute, the small one the hour.', draw: betta, L: [{ n: 'Coral and blue', c: ['#ffd9c2', '#ff5a5a', '#ff9a3c'], h: ['#d6fbff', '#3f9dff', '#8a6bff'] }, { n: 'Violet and mint', c: ['#ffd6ff', '#a04aff', '#ff5fc0'], h: ['#e2ffe6', '#2fd6a0', '#9fe85f'] }, { n: 'Gold', c: ['#fff4d6', '#d99a3a', '#ffd98a'], h: ['#ffffff', '#c8b8a0', '#fff0d0'] }, { n: 'Sea', c: ['#d6fff8', '#12b8c8', '#3f7bff'], h: ['#ffe6f0', '#ff6fa0', '#ffb08a'] }] },
  { g: 1, k: 'sequin', n: 'Sequin', s: 'Black sequins cover the watch. Somebody stroked them, and they turned over into the time.', draw: sequin, L: [{ n: 'Mermaid', c: ['#4ff0d0', '#4f8bff', '#c45fff'], r: '#9fb4e8' }, { n: 'Rose gold', c: ['#ffe0c8', '#ff9f8a', '#e0608f'], r: '#e8b8b0' }, { n: 'Gold', c: ['#fff0b8', '#e8b450', '#b8702a'], r: '#d8c090' }, { n: 'Flame', c: ['#ffd84a', '#ff6a3a', '#e02a8a'], r: '#e0a898' }] },
  { g: 1, k: 'never', n: 'Never', s: 'Twelve blocks make a shape that cannot exist. The bright block is the hour.', draw: never, L: [{ n: 'Prism', c: ['#ff7a8a', '#ffc45a', '#4fe0b0', '#5a9bff', '#c77bff', '#ff7a8a'] }, { n: 'Gold', c: ['#fff0c0', '#e6b65c', '#c07a3a', '#e6b65c', '#fff0c0'] }, { n: 'Ice', c: ['#dff8ff', '#6fc0ff', '#5a6bff', '#6fc0ff', '#dff8ff'] }, { n: 'Sunset', c: ['#ffb35a', '#ff5f7a', '#a04ae0', '#ff5f7a', '#ffb35a'] }] },
  { g: 1, k: 'ferro', n: 'Ferro', s: 'Black liquid metal. Two hidden magnets pull it up into spikes: one is the hour, one is the minute.', draw: ferro, L: [{ n: 'Neon', c: ['#ff5fa0', '#3fc0ff', '#4a4a78', '#a06bff'] }, { n: 'Gold', c: ['#ffd27a', '#ff9a4a', '#5a4630', '#fff0c8'] }, { n: 'Acid', c: ['#d8ff4a', '#2fe0a8', '#2c5048', '#4fa0ff'] }, { n: 'Silver', c: ['#ffffff', '#a8c4ff', '#4a4e5c', '#e0e8ff'] }] },
  { g: 1, k: 'raven', n: 'Raven', s: 'Twelve black feathers. The feather of this hour wakes up, and color climbs it as the hour goes by.', draw: raven, L: [{ n: 'Oil', c: ['#4affc8', '#3f8bff', '#b45fff', '#ff6fb0'] }, { n: 'Phoenix', c: ['#ffe06a', '#ff8a3a', '#ff3f6a', '#b03fff'] }, { n: 'Peacock', c: ['#e8ff6a', '#2fd6a0', '#1f9bd8', '#5a5fff'] }, { n: 'Champagne', c: ['#fff6e0', '#ffd98a', '#ffa67a', '#ffe6c0'] }] },
  { g: 1, k: 'dew', n: 'Dew', s: 'Two drops of water run over tiny numbers. A number under a drop becomes large.', draw: dew, L: [{ n: 'Rainbow', c: ['#ff7a90', '#ffb85a', '#5fe0b0', '#5aa8ff', '#c080ff', '#ff7a90'] }, { n: 'Glacier', c: ['#bff0ff', '#5fb8ff', '#6f7fff', '#5fd8ff', '#bff0ff'] }, { n: 'Honey', c: ['#ffe6a0', '#ffb040', '#ff7a3a', '#ffc860', '#ffe6a0'] }, { n: 'Petal', c: ['#ffd0e0', '#ff7ab0', '#c07aff', '#ff9ac0', '#ffd0e0'] }] },
  { g: 1, k: 'moire', n: 'Moire', s: 'No hands. Two nets of thin lines cross, and light appears where the hands would be.', draw: moire, L: [{ n: 'Aurora', c: ['#4affc0', '#4aa8ff', '#b070ff'], h: ['#ffe08a', '#ff8a6a', '#ff5fa0'] }, { n: 'Gold', c: ['#fff4d0', '#ecc070', '#c8803a'], h: ['#ffffff', '#ffe8c0', '#e8b870'] }, { n: 'Rose', c: ['#ffe0ea', '#ff7aa8', '#a85fff'], h: ['#d8f4ff', '#7ac8ff', '#5f8fff'] }, { n: 'Lime', c: ['#f0ff8a', '#7ae05a', '#1fb8a0'], h: ['#ffffff', '#c8f0ff', '#7ab8ff'] }] },
];
const ALOFT = { k: 'aloft', n: 'Aloft', s: 'Five balloons over the morning mist. A high balloon is a big number.', draw: aloft, L: [
  { n: 'First light', bg: ['#a9cdf0', '#f4d4d2', '#ffe2bd'], sun: '#fff0c4', mist: '#fffaf4', hill: '#8f9ad0', ink: '#2c2f55', on: '#2c2f55', bask: '#8a5a3c', c: ['#f2607a', '#2fb39a', '#f59a3a', '#4f8fe0', '#f2be3a'] },
  { n: 'Dusk', bg: ['#2b2560', '#8a4a8c', '#f08a78'], sun: '#ffc07a', mist: '#5a3a78', hill: '#3a2468', ink: '#fff4ec', on: '#2b2560', bask: '#3a2040', c: ['#ff7a90', '#5fd0c0', '#ffb45a', '#7aa8ff', '#ffd76a'] },
  { n: 'Mint sky', bg: ['#8fdccc', '#d4f2e0', '#fff4d4'], sun: '#ffffff', mist: '#ffffff', hill: '#5fb8a4', ink: '#12454a', on: '#12454a', bask: '#7a5a3a', c: ['#ff8a7a', '#3fae8a', '#ffb04a', '#4fa4cc', '#e8c83a'] },
  { n: 'Lavender', bg: ['#b9b0f0', '#eccff0', '#ffe4e0'], sun: '#fff4e8', mist: '#ffffff', hill: '#a08adc', ink: '#38286a', on: '#38286a', bask: '#6a4a6a', c: ['#e870a8', '#7a80e8', '#f0a060', '#6ab0e8', '#e8c060'] }] };
{ const pink = ['#ff9a8a', '#ff9aa8', '#ffa8c0', '#ff8ac0']; NEW[0].L.forEach((l, i) => l.nose = pink[i]); }
FACES.splice(FACES.findIndex(f => f.k == 'rays'), 1, ALOFT); for (let i = FACES.length - 1; i >= 0; i--) if (FACES[i].g) FACES.splice(i, 1); FACES.push(...NEW);
