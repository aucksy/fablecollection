// After Dark: Zip, Serpent, Insomnia. They take the places of Never, Ferro and Moire.
const poly = (g, P) => { g.beginPath(); P.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); };

// ---------- Zip: a black dress; the zip opens as the hour goes by ----------
function zip(g, t, d, p, aod) {
  fill(g, '#000'); const f = (t.md / 360) % 1, ys = mix(66, 154, f), W = 196, hw = y => y >= ys ? 0 : W * ((ys - y) / (ys + 240)) ** .6;
  const L = []; for (let k = 0; k <= 90; k++) { const y = ys - (ys + 246) * (k / 90) ** 1.6; L.push([hw(y), y]); }
  const open = (o = 0) => { g.beginPath(); L.forEach(([x, y], i) => i ? g.lineTo(-x - o, y) : g.moveTo(-x - o, y)); [...L].reverse().forEach(([x, y]) => g.lineTo(x + o, y)); g.closePath(); };
  if (!aod) {
    // the cloth: a soft light on black leather
    for (const s of [-1, 1]) glow(g, s * 190, 60, 170, p.c[1], .10);
    g.save(); open(); g.clip(); g.fillStyle = lin(g, -240, ys, p.c); g.fillRect(-240, -240, 480, 480);
    // silk: long folds that move slowly
    for (let i = 0; i < 46; i++) { const u = i / 45, a = Math.sin(i * .62 + t.s * .22) + .5 * Math.sin(i * 1.37 - t.s * .15), x0 = mix(-230, 230, u); g.beginPath(); for (let k = 0; k <= 12; k++) { const v = k / 12, y = mix(-245, ys + 4, v), x = x0 * mix(1.05, .06, v ** 1.5) + 13 * Math.sin(v * 4.6 + i * .16 + t.s * .3) * (1 - v); k ? g.lineTo(x, y) : g.moveTo(x, y); } g.lineWidth = 15 * mix(1, .55, u * 0); g.strokeStyle = a > 0 ? alpha('#ffffff', .11 * a) : alpha(p.deep, -.26 * a); g.stroke(); }
    const s2 = lin(g, -30, ys, [alpha(p.deep, 0), alpha(p.deep, .75)]); g.fillStyle = s2; g.fillRect(-240, -30, 480, 300);
    g.shadowColor = '#000'; g.shadowBlur = 26 * g.k; open(9); g.lineWidth = 20; g.strokeStyle = '#000'; g.stroke(); g.stroke(); g.restore();
  }
  // tape and seam
  for (const s of [-1, 1]) {
    const side = o => { g.beginPath(); L.forEach(([x, y], i) => i ? g.lineTo(s * (x + o), y) : (g.moveTo(s * o, 250), g.lineTo(s * o, y))); };
    if (!aod) { side(11); g.lineWidth = 19; g.strokeStyle = '#15131a'; g.stroke(); side(21); g.lineWidth = 1.2; g.strokeStyle = '#ffffff2e'; g.stroke(); side(29); g.setLineDash([7, 5]); g.lineWidth = 1.7; g.strokeStyle = alpha(p.m[1], .75); g.stroke(); g.setLineDash([]); }
    else { side(12); g.lineWidth = 1.2; g.strokeStyle = '#4d4b55'; g.stroke(); }
  }
  // teeth
  const tooth = (x, y, a, s) => { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.roundRect(-7, -3.1, 14, 6.2, 2.2); if (aod) { g.fillStyle = '#8d8a96'; g.fill(); } else { const q = g.createLinearGradient(0, -3, 0, 3); q.addColorStop(0, p.m[0]); q.addColorStop(.45, p.m[1]); q.addColorStop(1, p.m[2]); g.fillStyle = q; g.fill(); } g.restore(); };
  let run = 0, next = 6; for (let i = 1; i < L.length; i++) { const [x0, y0] = L[i - 1], [x1, y1] = L[i], n = Math.hypot(x1 - x0, y1 - y0); while (next <= run + n) { const u = (next - run) / n, x = mix(x0, x1, u), y = mix(y0, y1, u), a = Math.atan2(y1 - y0, x1 - x0) + Math.PI / 2; if (Math.hypot(x, y) < 246) { tooth(x + 1, y, a, 1); tooth(-x - 1, y, -a, -1); } next += aod ? 15 : 9.6; } run += n; }
  for (let y = ys + 14, i = 0; y < 246; y += 4.8, i++) if (!aod || i % 3 == 0) tooth(i % 2 ? 3.4 : -3.4, y, 0, 1);
  // the slider and its pull
  g.save(); g.translate(0, ys); const sl = () => { g.beginPath(); g.moveTo(-23, -16); g.quadraticCurveTo(0, -26, 23, -16); g.quadraticCurveTo(24, 4, 13, 24); g.quadraticCurveTo(0, 30, -13, 24); g.quadraticCurveTo(-24, 4, -23, -16); g.closePath(); }, sw = aod ? 0 : 7 * Math.sin(t.s * 1.6) * (1 - .4 * Math.sin(t.s * .21));
  if (aod) { sl(); g.fillStyle = '#000'; g.fill(); g.lineWidth = 1.8; g.strokeStyle = '#b3b0bc'; g.stroke(); }
  else { g.shadowColor = '#000c'; g.shadowBlur = 14 * g.k; g.shadowOffsetY = 5 * g.k; sl(); const q = g.createLinearGradient(-23, -18, 20, 26); q.addColorStop(0, p.m[0]); q.addColorStop(.35, p.m[1]); q.addColorStop(.62, p.m[2]); q.addColorStop(.8, p.m[1]); q.addColorStop(1, p.m[2]); g.fillStyle = q; g.fill(); g.shadowColor = '#0000'; sl(); g.lineWidth = 1.2; g.strokeStyle = alpha(p.m[0], .8); g.stroke(); }
  g.translate(0, 2); g.rotate(rad(sw)); g.beginPath(); g.roundRect(-10.5, 0, 21, 62, 10.5); g.moveTo(5.5, 48); g.arc(0, 48, 5.5, 0, TAU); if (aod) { g.fillStyle = '#000'; g.fill('evenodd'); g.lineWidth = 1.6; g.strokeStyle = '#b3b0bc'; g.stroke(); } else { g.shadowColor = '#000'; g.shadowBlur = 12 * g.k; const q = g.createLinearGradient(-11, 0, 11, 0); q.addColorStop(0, p.m[2]); q.addColorStop(.28, p.m[0]); q.addColorStop(.6, p.m[1]); q.addColorStop(1, p.m[2]); g.fillStyle = q; g.fill('evenodd'); g.shadowColor = '#0000'; g.beginPath(); g.roundRect(-5, 9, 10, 25, 5); g.fillStyle = alpha(p.m[2], .6); g.fill(); }
  g.restore();
  type(g, t.hm, 0, -98, 'jost6', 92, aod ? '#dcd9e2' : '#fff', -2);
  duoOne(g, d.power, -142, 116, 25, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.m[1]); duoOne(g, d.steps, 142, 116, 25, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.m[1]);
}

// ---------- Serpent: one snake; the head is the minute, the tip of the tail is the hour ----------
function serpent(g, t, d, p, aod) {
  fill(g, '#000'); for (let i = 0; i < 12; i++) { const [x, y] = pol(i * 30, 232); disc(g, x, y, i % 3 ? 1.6 : 3, aod ? '#6b6973' : i % 3 ? '#6d6a78' : '#fff'); }
  const len = 366 + ((t.md - t.hd - 6) % 360 + 360) % 360, pitch = 47, R = a => 199 - pitch * a / 360, total = (a => rad(a) * (199 - pitch * a / 720))(len), breathe = aod ? 0 : 1;
  const at = (a, o) => pol(t.md - a, R(a) + o + breathe * 2.2 * Math.sin(a * .06 - t.s * 1.4) * Math.min(1, a / 60)); // a = way back from the nose, in degrees
  const wid = a => { const s = a / len; return 19.5 * Math.min(1, .60 + .40 * Math.min(1, Math.max(0, a - 16) / 60)) * Math.min(1, ((1 - s) / .42) ** .72) + .7; };
  const edge = o => { const A = [], B = []; for (let a = 9; a <= len; a += 4) { const w = wid(a) + o; A.push(at(a, w)); B.unshift(at(a, -w)); } A.push(at(len, 0)); return [...A, ...B]; };
  if (aod) { poly(g, edge(0)); g.lineWidth = 1.5; g.strokeStyle = '#77747f'; g.stroke(); for (let a = 26, i = 0; a < len - 20; a += 13, i++) { const w = wid(a) * .5; poly(g, [at(a - 4, 0), at(a, w), at(a + 4, 0), at(a, -w), at(a - 4, 0)]); g.lineWidth = 1; g.strokeStyle = '#55535c'; g.stroke(); } }
  else {
    // inner coils first; each part throws a shadow on the part inside it
    const CS = p.c.map(hex), LN = hex(p.line), hue = (k, o) => { k = (k % 1 + 1) % 1 * .9999 * (CS.length - 1); const i = Math.floor(k), f = k - i, A = CS[i], B = CS[i + 1]; for (let q = 0; q < 3; q++) o[q] = A[q] + (B[q] - A[q]) * f; }, C = [0, 0, 0];
    g.save(); poly(g, edge(.6)); g.closePath(); g.clip('nonzero'); let row = 0; for (let a = len - 1; a > 14; row++) {
      const r = R(a), w = wid(a), st = Math.max(3.2, w * .40), da = st / r * 57.3, [mx, my] = at(a, 0), dir = Math.atan2(my, mx);
      const back = .5 + .5 * Math.cos(a / 15 * TAU / 1.0), hot = Math.exp(-((((a / 57.3 * 1.4 - t.s * .9) % 7 + 7) % 7 - 3.5) ** 2) * 1.6);
      const n = 4; for (let j = -n - 1; j <= n; j++) {
        const v = Math.max(-.995, Math.min(.995, (j + (row % 2 ? .5 : 0)) / n)); if (Math.abs(j + (row % 2 ? .5 : 0)) > n + .1) continue; const [x, y] = at(a, v * w), nx = Math.cos(dir) * v, ny = Math.sin(dir) * v;
        const lam = Math.max(0, .30 + .70 * Math.sqrt(1 - v * v) * .62 + (-nx * .42 - ny * .62)), spec = Math.max(0, -nx * .5 - ny * .72 + Math.sqrt(1 - v * v) * .52 - .52) * 1.5;
        const dia = Math.abs(v) < back * .82, edgeD = Math.abs(Math.abs(v) - back * .82) < .16;
        hue(a / 300 + v * .16 + t.s * .012, C); const br = Math.min(1, (dia ? .98 : .34) * lam + .06 + hot * .22 * lam), le = edgeD ? .62 * Math.min(1, lam + .1) : 0, wh = spec > .02 ? Math.min(.85, spec * (dia ? 1 : .62) + hot * .12) : 0;
        for (let q = 0; q < 3; q++) { let z = C[q] * br; z += (LN[q] - z) * le; C[q] = Math.round(z + (255 - z) * wh); }
        g.beginPath(); g.ellipse(x, y, w / n * .66 * Math.max(.35, Math.sqrt(1 - v * v * .8)), st * 1.02, dir, 0, TAU); g.fillStyle = `rgb(${C[0]},${C[1]},${C[2]})`; g.fill(); if (w > 6) { g.lineWidth = .8; g.strokeStyle = '#000000a8'; g.stroke(); }
      }
      a -= da;
    }
    g.restore();
  }
  // head
  g.save(); const [hx, hy] = pol(t.md, R(0)); g.translate(hx, hy); g.rotate(rad(t.md)); // the nose looks to +x
  const tg = aod ? 0 : Math.max(0, Math.sin(t.s * 1.05)) ** 6 * (1 + .25 * Math.sin(t.s * 40)); if (tg > .03) { g.lineWidth = 1.9; g.lineCap = 'round'; g.strokeStyle = p.tongue; g.beginPath(); g.moveTo(2, 0); g.lineTo(2 + 16 * tg, 0); g.lineTo(2 + 24 * tg, -5 * tg); g.moveTo(2 + 16 * tg, 0); g.lineTo(2 + 24 * tg, 5 * tg); g.stroke(); }
  const hd = () => { g.beginPath(); g.moveTo(4, 0); g.bezierCurveTo(4, -9, -6, -12, -15, -17); g.bezierCurveTo(-28, -24, -46, -21, -54, -11); g.quadraticCurveTo(-58, 0, -54, 11); g.bezierCurveTo(-46, 21, -28, 24, -15, 17); g.bezierCurveTo(-6, 12, 4, 9, 4, 0); g.closePath(); };
  if (aod) { hd(); g.fillStyle = '#000'; g.fill(); g.lineWidth = 1.8; g.strokeStyle = '#c9c6d0'; g.stroke(); disc(g, -18, -10, 2.4, '#dcd9e2'); disc(g, -18, 10, 2.4, '#dcd9e2'); }
  else {
    g.shadowColor = '#000'; g.shadowBlur = 16 * g.k; hd(); const c = bright(p.c, t.s * .012), a = rad(-t.md), lx = Math.cos(a - 2.2) * 20, ly = Math.sin(a - 2.2) * 20, q = g.createRadialGradient(-28 + lx, ly, 2, -26, 0, 38); q.addColorStop(0, blend(c, '#ffffff', .62)); q.addColorStop(.4, c); q.addColorStop(1, blend('#000000', c, .22)); g.fillStyle = q; g.fill(); g.shadowColor = '#0000';
    hd(); g.save(); g.clip(); g.lineWidth = .9; g.strokeStyle = '#00000059'; for (let i = 0; i < 9; i++) for (let j = -5; j <= 5; j++) { g.beginPath(); g.arc(-56 + i * 6.4 + 3, (j + (i % 2) / 2) * 6, 3.9, 1.7, 4.6); g.stroke(); } g.lineWidth = 2.6; g.strokeStyle = p.line; g.beginPath(); g.moveTo(-60, -14); g.quadraticCurveTo(-34, -7, -8, 0); g.quadraticCurveTo(-34, 7, -60, 14); g.stroke(); g.restore();
    hd(); g.lineWidth = 1.2; g.strokeStyle = blend(c, '#ffffff', .4); g.stroke();
    for (const s of [-1, 1]) { g.save(); g.translate(-19, s * 12.5); g.rotate(s * .5); g.beginPath(); g.ellipse(0, 0, 5.6, 3.9, 0, 0, TAU); g.fillStyle = p.eye; g.fill(); g.beginPath(); g.ellipse(0, 0, 4.4, 1.1, 0, 0, TAU); g.fillStyle = '#000'; g.fill(); disc(g, 1.6, -1.4, .9, '#fff'); g.restore(); disc(g, -2, s * 3.4, 1, '#000'); }
  }
  g.restore();
  type(g, t.hm, 0, 0, 'jost5', 60, aod ? '#dcd9e2' : '#fff', -1); duoOne(g, d.power, 0, -46, 21, aod ? '#8d8a96' : '#fff', bcol(p.c[1], aod)); duoOne(g, d.steps, 0, 46, 21, aod ? '#8d8a96' : '#fff', bcol(p.c[1], aod));
}

// ---------- Insomnia: a dark house; the people who are awake write the time with their windows ----------
const DIG = { 0: '111101101101111', 1: '010110010010111', 2: '111001111100111', 3: '111001011001111', 4: '101101111001001', 5: '111100111001111', 6: '111100111101111', 7: '111001001010010', 8: '111101111101111', 9: '111101111001111' };
function insomnia(g, t, d, p, aod) {
  fill(g, '#000'); const cw = 31, ch = 31.5, x0 = -4.5 * cw, y0 = -5.5 * ch + 6, ww = 23.5, wh = 25;
  const lit = (c, r) => { const top = r < 5, s = top ? t.h : t.m, rr = top ? r : r - 6; if (rr < 0 || rr > 4 || r == 5) return false; if (s.length == 1) return c > 2 && c < 6 && DIG[s][rr * 3 + c - 3] == '1'; const n = c >= 1 && c <= 3 ? 0 : c >= 5 && c <= 7 ? 1 : -1; return n >= 0 && DIG[s[n]][rr * 3 + (n ? c - 5 : c - 1)] == '1'; };
  if (!aod) {
    glow(g, 0, 40, 250, p.sky, .26);
    for (let i = 0; i < 46; i++) { const a = rnd(i + 9) * TAU, r = 60 + rnd(i + 5.5) * 172, x = Math.cos(a) * r, y = Math.sin(a) * r; if (Math.abs(x) > 158 || y < -196) disc(g, x, y, .7 + rnd(i) * 1, alpha('#ffffff', .25 + .5 * Math.abs(Math.sin(t.s * .7 + i * 2)))); }
    const mx = 181, my = -84; glow(g, mx, my, 46, p.moon, .28); g.save(); g.translate(mx, my); g.rotate(.35); g.beginPath(); g.arc(0, 0, 15, -Math.PI / 2, Math.PI / 2); g.ellipse(0, 0, 7, 15, 0, Math.PI / 2, -Math.PI / 2, true); g.closePath(); g.fillStyle = p.moon; g.fill(); g.restore();
    // house
    g.fillStyle = lin(g, y0 - 14, 240, [p.wall[0], p.wall[1]]); g.beginPath(); g.roundRect(x0 - 9, y0 - 11, 9 * cw + 18, 460, 4); g.fill(); g.fillStyle = blend(p.wall[0], '#ffffff', .16); g.fillRect(x0 - 14, y0 - 16, 9 * cw + 28, 5);
    g.lineWidth = 2; g.strokeStyle = blend(p.wall[0], '#ffffff', .2); g.beginPath(); g.moveTo(58, y0 - 16); g.lineTo(58, y0 - 50); g.moveTo(50, y0 - 38); g.lineTo(66, y0 - 38); g.stroke(); g.fillStyle = blend(p.wall[0], '#ffffff', .1); g.beginPath(); g.moveTo(-72, y0 - 36); g.lineTo(-54, y0 - 47); g.lineTo(-36, y0 - 36); g.closePath(); g.fill(); g.fillRect(-70, y0 - 35, 32, 14); g.fillRect(-67, y0 - 21, 3, 6); g.fillRect(-45, y0 - 21, 3, 6);
    const b = .5 + .5 * Math.sin(t.s * 2.4); disc(g, 58, y0 - 51, 2.6, alpha('#ff4a4a', .4 + .6 * b)); glow(g, 58, y0 - 51, 14, '#ff4a4a', .5 * b);
  }
  for (let r = 0; r < 14; r++) for (let c = 0; c < 9; c++) {
    const x = x0 + c * cw + (cw - ww) / 2, y = y0 + r * ch + (ch - wh) / 2, on = lit(c, r), id = c * 7.3 + r * 13.7 + +t.h * .31 + +t.m * .77, k = rnd(id), k2 = rnd(id + 3.3); if (Math.hypot(x + ww / 2, y + wh / 2) > 246) continue;
    if (aod) { if (on) { g.fillStyle = '#a5a3ac'; g.fillRect(x + 5, y + 5, ww - 10, wh - 10); } continue; }
    const box = () => { g.beginPath(); g.roundRect(x, y, ww, wh, 2); };
    if (!on) { box(); g.fillStyle = lin(g, y, y + wh, ['#0a0b14', '#040408']); g.fill(); g.fillStyle = '#ffffff0a'; g.fillRect(x + ww / 2 - .6, y, 1.2, wh); continue; }
    const kind = Math.floor(k2 * 8), tv = kind == 5, fl = tv ? .82 + .18 * Math.sin(t.s * 7 + k * 9) * Math.sin(t.s * 3.1 + k) : 1, col = tv ? p.tv : p.c[Math.floor(k * p.c.length)], cx = x + ww / 2, dk = p.ink;
    g.globalCompositeOperation = 'lighter'; glow(g, cx, y + wh / 2, 34, col, .20 * fl); g.globalCompositeOperation = 'source-over';
    g.save(); box(); g.clip(); const q = g.createRadialGradient(cx + (k - .5) * 10, y + 5, 1, cx, y + 10, 26); q.addColorStop(0, blend(col, '#ffffff', .72 * fl)); q.addColorStop(.5, blend('#000000', col, fl)); q.addColorStop(1, blend(col, dk, .34)); g.fillStyle = q; g.fillRect(x, y, ww, wh);
    if (kind == 0 || kind == 6) { g.fillStyle = alpha(dk, .34); for (const s of [0, 1]) { g.beginPath(); const e = s ? x + ww : x, m = s ? -1 : 1; g.moveTo(e, y); g.lineTo(e + m * 9, y); g.quadraticCurveTo(e + m * 8, y + 13, e + m * 3.5, y + wh); g.lineTo(e, y + wh); g.fill(); } }
    if (kind == 1) { const mv = 3 * Math.sin(t.s * .5 + k * 9); g.fillStyle = dk; g.beginPath(); g.arc(cx + mv, y + 11, 4, 0, TAU); g.fill(); g.beginPath(); g.roundRect(cx + mv - 6.5, y + 15.5, 13, 14, 5); g.fill(); }
    if (kind == 2) { g.fillStyle = dk; g.beginPath(); g.ellipse(cx + 1, y + wh - 4, 5, 6, 0, 0, TAU); g.fill(); g.beginPath(); g.arc(cx - 2, y + wh - 11, 3.6, 0, TAU); g.fill(); g.beginPath(); g.moveTo(cx - 5.4, y + wh - 12); g.lineTo(cx - 5, y + wh - 18); g.lineTo(cx - 2, y + wh - 14); g.lineTo(cx + .8, y + wh - 18); g.lineTo(cx + 1.5, y + wh - 12); g.fill(); g.lineWidth = 1.8; g.strokeStyle = dk; g.beginPath(); g.moveTo(cx + 5, y + wh - 2); g.quadraticCurveTo(cx + 11, y + wh - 6, cx + 8 + 2 * Math.sin(t.s * 1.7), y + wh - 13); g.stroke(); }
    if (kind == 3) { g.fillStyle = dk; g.fillRect(cx - 4, y + wh - 6, 8, 6); g.lineWidth = 1.7; g.strokeStyle = dk; for (let i = -2; i < 3; i++) { g.beginPath(); g.moveTo(cx, y + wh - 6); g.quadraticCurveTo(cx + i * 2, y + wh - 13, cx + i * 4.2, y + wh - 14 + Math.abs(i) * 1.7); g.stroke(); } }
    if (kind == 4) { g.fillStyle = alpha(dk, .30); for (let i = 0; i < 5; i++) g.fillRect(x, y + i * 3, ww, 1.4); }
    if (kind == 7) { g.fillStyle = dk; g.fillRect(cx - .6, y, 1.2, 6); g.beginPath(); g.moveTo(cx - 5.5, y + 10); g.lineTo(cx - 2, y + 5.5); g.lineTo(cx + 2, y + 5.5); g.lineTo(cx + 5.5, y + 10); g.fill(); }
    g.fillStyle = alpha(dk, .5); g.fillRect(cx - .7, y, 1.4, wh); g.restore();
    g.fillStyle = blend(p.wall[0], col, .5); g.fillRect(x - 2, y + wh, ww + 4, 1.8);
  }
  if (!aod) { const q = lin(g, 176, 238, ['#00000000', '#000000f0']); g.fillStyle = q; g.fillRect(-240, 176, 480, 70); }
  stack(g, d.power, -190, 8, 'jost6', 24, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[1]); stack(g, d.steps, 190, 8, 'jost6', 24, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[1]);
}
// ---------- Lantern: a small walker lights the time in the dark ----------
function lantern(g, t, d, p, aod) {
  fill(g, '#000'); const gy = 40, span = 172, cyc = (t.s / 60) % 1, dirn = cyc < .5 ? 1 : -1, u = cyc < .5 ? cyc * 2 : 2 - cyc * 2, wx = aod ? 0 : mix(-span, span, u), y = gy + 40;
  g.font = '200px outfit6'; g.letterSpacing = '-6px'; const wH = g.measureText(t.h).width, wM = g.measureText(t.m).width, gap = 40, k = Math.min(1.06, 424 / (wH + wM + gap)), size = 200 * k, xh = -(wH + wM + gap) * k / 2 + wH * k / 2, xm = xh + (wH + wM) * k / 2 + gap * k;
  const cap = size * .70, cy = gy - cap / 2, lx = wx + dirn * 25 * 1.4, ly = y - 33 * 1.4 + (aod ? 0 : 1.2 * Math.sin(t.s * 6)), fl = aod ? 1 : 1 + .035 * Math.sin(t.s * 9) + .03 * Math.sin(t.s * 5.3);
  const nums = (st, dx = 0, dy = 0) => { type(g, t.h, xh + dx, cy + dy, 'outfit6', size, st, -6 * k); type(g, t.m, xm + dx, cy + dy, 'outfit6', size, st, -6 * k); };
  if (aod) { g.font = `${size}px outfit6`; g.letterSpacing = -6 * k + 'px'; g.save(); g.lineWidth = 4; g.lineJoin = 'round'; g.strokeStyle = '#a5a3ac'; g.textAlign = 'center'; const m = g.measureText('0'); g.font = `${size}px outfit6`; for (const [s, x] of [[t.h, xh], [t.m, xm]]) g.strokeText(s, x - 3 * k, cy + g.measureText('0').actualBoundingBoxAscent / 2); g.restore(); nums('#000'); }
  else {
    const lamp = (R, cs, yy = ly) => { const q = g.createRadialGradient(lx, yy, 4, lx, yy, R); cs.forEach(([o, c]) => q.addColorStop(o, c)); return q; };
    glow(g, lx, ly, 235 * fl, p.c[1], .30);
    // thickness: the side of each number that looks away from the light
    for (let i = 11; i > 0; i--) nums(lamp(330, [[0, blend('#000000', p.c[2], .75)], [.5, blend('#000000', p.c[2], .34)], [1, blend('#000000', p.c[3], .22)]]), i * .75 * Math.max(-1, Math.min(1, (0 - lx) / 90)), -i * .7);
    nums(lamp(355 * fl, [[0, '#ffffff'], [.10, p.c[0]], [.34, p.c[1]], [.66, p.c[2]], [1, p.c[3]]]));
    // wet floor
    g.save(); g.beginPath(); g.rect(-240, gy, 480, 220); g.clip(); g.translate(0, gy * 2 + 1); g.scale(1, -1); g.globalAlpha = .55; nums(lamp(300 * fl, [[0, p.c[1]], [.4, p.c[2]], [1, p.c[3]]], gy * 2 - ly)); g.restore();
    g.fillStyle = lin(g, gy, gy + 104, ['#00000040', '#000000']); g.fillRect(-240, gy, 480, 220);
    g.save(); g.translate(lx, y + 1); g.scale(1, .17); glow(g, 0, 0, 175 * fl, p.c[1], .85); g.restore();
    for (let i = 0; i < 16; i++) { const a = t.s * (.12 + rnd(i) * .2) + i * 2.4, R = 26 + rnd(i + .5) * 88, x = lx + Math.cos(a) * R, yy = ly - 26 + Math.sin(a * 1.3) * R * .55; disc(g, x, yy, .8 + rnd(i + 2) * .9, alpha(p.c[0], .25 + .6 * Math.abs(Math.sin(t.s * 1.3 + i)))); }
  }
  // walker and dog, two dark shapes with light on the front
  const ink = aod ? '#c9c6d0' : '#050308', rim = aod ? '#c9c6d0' : p.c[0], st = t.s * 4.6, w = aod ? .4 : Math.sin(st);
  g.save(); g.translate(wx, y); g.scale(dirn * 1.4, 1.4); g.lineCap = 'round'; g.lineJoin = 'round';
  if (!aod) { g.fillStyle = '#000000b0'; g.beginPath(); g.ellipse(-26, 1.5, 34, 3.4, 0, 0, TAU); g.fill(); }
  g.lineWidth = 5; g.strokeStyle = ink; g.beginPath(); g.moveTo(0, -18); g.lineTo(6.5 * w, 0); g.moveTo(0, -18); g.lineTo(-6.5 * w, 0); g.stroke();
  const coat = () => { g.beginPath(); g.moveTo(-3, -47); g.quadraticCurveTo(-11, -36, -12.5, -13); g.lineTo(9.5 + w, -13); g.quadraticCurveTo(8, -36, 4.5, -47); g.closePath(); }; coat(); g.fillStyle = ink; g.fill(); g.lineWidth = 1.5; g.strokeStyle = rim; g.beginPath(); g.moveTo(4.5, -47); g.quadraticCurveTo(8, -36, 9.5 + w, -13); g.stroke();
  disc(g, 1.5, -52.5, 6, ink); g.lineWidth = 1.5; g.strokeStyle = rim; g.beginPath(); g.arc(1.5, -52.5, 6, -.9, 1.2); g.stroke(); g.fillStyle = ink; g.beginPath(); g.roundRect(-9, -58, 21, 3.4, 1.7); g.roundRect(-4.5, -66, 12, 10, 3); g.fill(); g.lineWidth = 1.2; g.beginPath(); g.moveTo(12, -56.5); g.lineTo(7.5, -57.6); g.lineTo(7.5, -65); g.stroke();
  g.lineWidth = 4; g.strokeStyle = ink; g.beginPath(); g.moveTo(1, -41); g.lineTo(17, -42); g.stroke(); g.lineWidth = 1.2; g.strokeStyle = rim; g.beginPath(); g.moveTo(4, -43); g.lineTo(18, -44); g.stroke();
  const L = 25, lt = -33 + (aod ? 0 : 1.2 * Math.sin(t.s * 6)); g.beginPath(); g.moveTo(18, -43); g.lineTo(L, lt - 9); g.stroke(); g.beginPath(); g.roundRect(L - 5, lt - 7, 10, 14, 3); g.fillStyle = aod ? '#000' : '#fffdf0'; g.fill(); g.lineWidth = 1.6; g.strokeStyle = aod ? '#dcd9e2' : p.c[1]; g.stroke();
  g.translate(-36, 0); g.fillStyle = ink; g.beginPath(); g.roundRect(-11, -14.5, 21, 8.5, 4); g.fill(); g.beginPath(); g.ellipse(12, -17, 5.2, 4.2, .25, 0, TAU); g.fill(); g.beginPath(); g.moveTo(9, -19); g.lineTo(8, -25.5); g.lineTo(13, -20.5); g.fill(); g.lineWidth = 2.6; g.strokeStyle = ink; g.beginPath(); for (const [x, q] of [[-8, 0], [-6, 2], [6, 1], [8, 3]]) { g.moveTo(x, -8); g.lineTo(x + (aod ? 0 : 4 * Math.sin(st * 1.5 + q * 1.6)), 0); } g.moveTo(-10, -12); g.quadraticCurveTo(-16, -15, -17 , -21 + (aod ? 0 : 3 * Math.sin(t.s * 11))); g.stroke();
  if (!aod) { g.lineWidth = 1.2; g.strokeStyle = alpha(p.c[0], .85); g.beginPath(); g.moveTo(-8, -14.6); g.lineTo(7, -14.8); g.moveTo(13, -20.4); g.quadraticCurveTo(17.5, -18.6, 17, -15.6); g.stroke(); }
  g.restore();
  duoOne(g, d.power, -58, 146, 26, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[1]); duoOne(g, d.steps, 58, 146, 26, aod ? '#9b98a3' : '#fff', aod ? '#77747f' : p.c[1]);
}
{
  const put = (k, f) => { const i = FACES.findIndex(x => x.k == k); FACES[i] = { g: 1, ...f }; };
  put('never', { k: 'zip', n: 'Zip', s: 'A black dress with a zip. It opens a little each minute, and silk comes out.', draw: zip, L: [
    { n: 'Fuchsia silk', c: ['#ff4f9a', '#d81f8c', '#5a1a9a'], deep: '#2a0430', m: ['#fff3cf', '#e0b45c', '#7a5120'] }, { n: 'Ocean silk', c: ['#2fd8d0', '#1f7fe0', '#2a2aa8'], deep: '#040a38', m: ['#ffffff', '#c3cad8', '#5a6070'] },
    { n: 'Red silk', c: ['#ff5a3a', '#d8202f', '#6a0a28'], deep: '#2a0008', m: ['#fff3cf', '#e0b45c', '#7a5120'] }, { n: 'Emerald silk', c: ['#3fe08a', '#0f9a6a', '#0a4a5a'], deep: '#01201c', m: ['#ffe9dc', '#e0a58a', '#7a4636'] }] });
  put('ferro', { k: 'serpent', n: 'Serpent', s: 'One snake is both hands. Its head shows the minute. The tip of its tail shows the hour.', draw: serpent, L: [
    { n: 'Emerald', c: ['#1fd68a', '#4fe0c0', '#1f9ad8', '#1fd68a'], line: '#ffe3a0', eye: '#ffd24a', tongue: '#ff5a6a' }, { n: 'Coral', c: ['#ff5a4a', '#ff9a4a', '#ff4a8a', '#ff5a4a'], line: '#fff0d8', eye: '#ffe06a', tongue: '#ff8aa0' },
    { n: 'Amethyst', c: ['#a45aff', '#e06aff', '#5a7aff', '#a45aff'], line: '#ffd8f0', eye: '#8affe0', tongue: '#ff6a9a' }, { n: 'Gold', c: ['#e8b04a', '#ffdc8a', '#c87a3a', '#e8b04a'], line: '#fffaf0', eye: '#7affc0', tongue: '#ff6a5a' }] });
  put('dew', { k: 'lantern', n: 'Lantern', s: 'A small man and his dog walk past the time all night. The numbers shine where his lantern is.', draw: lantern, L: [
    { n: 'Oil lamp', c: ['#fff0c0', '#ffb648', '#c2562a', '#4a2a5e'] }, { n: 'Moon lamp', c: ['#f0fbff', '#8ad0ff', '#3f6ad8', '#2a2a6a'] },
    { n: 'Rose lamp', c: ['#ffe8ee', '#ff8fae', '#c03f8a', '#46286e'] }, { n: 'Firefly', c: ['#fbffd0', '#c4f05a', '#2f9a6a', '#124a58'] }] });
  put('moire', { k: 'insomnia', n: 'Insomnia', s: 'A dark house at night. The people who are awake write the time with their windows.', draw: insomnia, L: [
    { n: 'Warm lamps', c: ['#ffd070', '#ffb648', '#ff9a4a', '#ffc85a'], tv: '#8fc8ff', ink: '#3a1606', wall: ['#20202e', '#101018'], sky: '#3a3f7a', moon: '#fff3d0' }, { n: 'Party', c: ['#ff6fae', '#ffb84a', '#4fd8e0', '#a98aff', '#ff6fae'], tv: '#7ab8ff', ink: '#1c0a30', wall: ['#241c30', '#120e1a'], sky: '#5a2f7a', moon: '#ffe0f0' },
    { n: 'Mint', c: ['#8affc8', '#4fe0b0', '#c8ff9a', '#6ff0d8'], tv: '#b8d8ff', ink: '#04281e', wall: ['#1a2628', '#0c1214'], sky: '#1f5a5a', moon: '#eafff4' }, { n: 'Moonlight', c: ['#d8e8ff', '#a8c8ff', '#f0f4ff', '#bcd4ff'], tv: '#ffffff', ink: '#0c1838', wall: ['#1c2234', '#0c101a'], sky: '#2a4a8a', moon: '#ffffff' }] });
}
{ const best = ['zip', 'insomnia', 'midnight', 'lantern', 'serpent', 'sequin', 'betta', 'raven'], D = best.map(k => FACES.find(f => f.k == k)); FACES.splice(FACES.findIndex(f => f.g), 8, ...D); }
