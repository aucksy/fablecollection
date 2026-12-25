// Cuts the approved sketches into the parts of a watch face. bake.py runs it: bake.html?k=swirl
// put(name, x0, y0, w, h, draw, webp): a part, drawn in dial units (middle = 0,0), SS times finer and then made small.
const X = {}, OUT = [], SS = 3, F = Object.fromEntries(FACES.map(f => [f.k, f]));
function put(name, x0, y0, w, h, draw, webp = 0) {
  const big = document.createElement('canvas'); big.width = w * SS; big.height = h * SS; const g = big.getContext('2d'); g.k = SS; g.setTransform(SS, 0, 0, SS, -x0 * SS, -y0 * SS);
  draw(g); const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d'); q.imageSmoothingQuality = 'high';
  let a = big; for (let s = SS; s > 2; s /= 2) { const m = document.createElement('canvas'); m.width = big.width / 2; m.height = big.height / 2; const n = m.getContext('2d'); n.imageSmoothingQuality = 'high'; n.drawImage(a, 0, 0, m.width, m.height); a = m; break; }
  q.drawImage(a, 0, 0, w, h); OUT.push({ name, x: x0 + 240, y: y0 + 240, w, h, webp, png: c.toDataURL('image/png').slice(22) });
}
const full = (name, draw, webp = 92) => put(name, -240, -240, 480, 480, draw, webp);
const W1 = '#ffffff', noon = { s: 0 };
const icons = ks => ks.forEach(k => put('ic_' + k, -14, -14, 28, 28, g => icon(g, k, 0, 0, 24, W1)));
const poly2 = (g, P, c, st) => { g.beginPath(); P.forEach((a, n) => n ? g.lineTo(a[0], a[1]) : g.moveTo(a[0], a[1])); if (c) { g.closePath(); g.fillStyle = c; g.fill(); } if (st) { g.strokeStyle = st; g.lineJoin = 'round'; g.stroke(); } };
ICON.moon = new Path2D('M20.500 14.200A8.800 8.800 0 1 1 9.800 3.500a7 7 0 0 0 10.700 10.700z');
const BAKE = {
  swirl(L) {
    icons(['power', 'steps', 'heart', 'sun', 'rain', 'moon']);
    L.forEach((p, n) => {
      full('bg' + n, g => { fill(g, p.bg); g.globalCompositeOperation = p.dark ? 'screen' : 'multiply'; p.c.forEach((c, i) => { g.save(); g.rotate(rad(i * 60)); blade(g); g.fillStyle = alpha(c, .24); g.fill(); g.restore(); }); });
      put('hub' + n, -136, -136, 272, 272, g => { g.shadowColor = p.dark ? '#000a' : alpha(p.ink, .25); g.shadowBlur = 26 * SS; g.shadowOffsetY = 6 * SS; disc(g, 0, 0, 94, p.mid); });
    });
    put('blade', -124, -240, 248, 204, g => { blade(g); g.fillStyle = lin(g, -230, -50, ['#ffffffff', '#ffffff80']); g.fill(); });
    put('line', -124, -240, 248, 204, g => { blade(g); g.lineWidth = 1.5; g.strokeStyle = W1; g.stroke(); });
    put('dot', -6, -6, 12, 12, g => disc(g, 0, 0, 3.5, W1));
  },
  columns(L) {
    icons(['heart', 'power', 'steps', 'sun', 'rain']); const w = 38, q = 20, H = 204, Y0 = [118, 158, 176, 158, 118];
    L.forEach((p, n) => full('bg' + n, g => {
      fill(g, lin(g, -240, 240, p.bg));
      Y0.forEach((y, i) => { const x = (i - 2) * 80, r = g.createRadialGradient(x + 26, y + 12, 4, x + 26, y + 12, 74); r.addColorStop(0, alpha(p.shade, .34)); r.addColorStop(1, alpha(p.shade, 0)); g.save(); g.translate(0, (y + 12) * .55); g.scale(1, .45); g.fillStyle = r; g.fillRect(-240, -240, 700, 700); g.restore(); });
    }));
    // solid shapes take the tower's color; the shade shapes take the color of the shadow
    put('flank', -w, 0, 76, H, g => { g.fillStyle = lin(g, 0, H, ['#ffffff0f', '#ffffff38']); g.fillRect(-w, 0, w, H); g.fillStyle = lin(g, 0, H, ['#ffffff4d', '#ffffff85']); g.fillRect(0, 0, w, H); });
    put('body', -w, 0, 76, H, g => { g.fillStyle = W1; g.fillRect(-w, 0, 76, H); });
    put('foot', -w, -1, 76, 23, g => poly2(g, [[-w, -1], [w, -1], [w, 0], [0, q], [-w, 0]], W1));
    put('footshade', -w, 0, 76, 22, g => { poly2(g, [[-w, 0], [0, 0], [0, q]], '#ffffff38'); poly2(g, [[w, 0], [0, 0], [0, q]], '#ffffff85'); });
    put('top', -w, -22, 76, 44, g => poly2(g, [[0, -q], [w, 0], [0, q], [-w, 0]], W1));
    put('gloss', -w, -22, 76, 44, g => poly2(g, [[0, -q], [w, 0], [0, q], [-w, 0]], lin(g, -q, q, ['#ffffff7a', '#ffffff1a'])));
    put('flanko', -40, 0, 80, H, g => { g.fillStyle = W1; for (const x of [-w, w]) g.fillRect(x - .7, 0, 1.4, H); });
    put('mido', -2, 0, 4, H, g => { g.fillStyle = W1; g.fillRect(-.7, 0, 1.4, H); });
    put('footo', -40, -2, 80, 26, g => { g.lineWidth = 1.4; poly2(g, [[-w, 0], [0, q], [w, 0]], 0, W1); });
    put('topo', -40, -23, 80, 46, g => { g.lineWidth = 1.4; poly2(g, [[0, -q], [w, 0], [0, q], [-w, 0], [0, -q]], 0, W1); });
  },
  pebbles(L) {
    icons(['steps', 'rain', 'heart', 'power', 'sun', 'moon']);
    L.forEach((p, n) => full('bg' + n, g => { fill(g, p.bg); PEB.forEach((b, i) => { g.fillStyle = i < 2 ? p.stone[i] : blend(p.c[i - 2], p.bg, p.light ? .55 : .27); g.fill(b.path); }); }));
    X.stones = PEB.map((b, i) => {
      const q = document.createElement('canvas').getContext('2d'); let x0 = 240, x1 = -240, y0 = 240, y1 = -240; for (let y = -240; y < 240; y += 2) for (let x = -240; x < 240; x += 2) if (q.isPointInPath(b.path, x, y)) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
      x0 -= 4; y0 -= 4; const w = x1 - x0 + 5, h = y1 - y0 + 5;
      if (i > 1) put('stone' + i, x0, y0, w, h, g => { g.fillStyle = W1; g.fill(b.path); });
      put('edge' + i, x0, y0, w, h, g => { g.lineWidth = 1.5; g.strokeStyle = W1; g.stroke(b.path); });
      return { x: b.x, y: b.y, top: b.top, low: b.low, box: [x0, y0, w, h] };
    });
    put('water', -150, -6, 300, 180, g => { g.beginPath(); g.moveTo(-160, 180); for (let x = -160; x <= 160; x += 4) g.lineTo(x, 3.5 * Math.sin(x / 19)); g.lineTo(160, 180); g.closePath(); g.fillStyle = W1; g.fill(); });
  },
  loop(L) {
    icons(['power', 'steps', 'heart', 'sun']); const N = LOOP.length;
    const seg = (g, a, b, c, w) => { g.beginPath(); for (let k = a; k <= b; k++) { const q = LOOP[((k % N) + N) % N]; k == a ? g.moveTo(q[0], q[1]) : g.lineTo(q[0], q[1]); } g.lineWidth = w; g.strokeStyle = c; g.stroke(); };
    L.forEach((p, n) => {
      const col = k => ramp([...p.c, p.c[0]], (k % N) / N);
      full('bg' + n, g => { const q = g.createRadialGradient(0, -40, 20, 0, 0, 240); q.addColorStop(0, p.glow); q.addColorStop(1, p.bg); fill(g, q); g.lineCap = g.lineJoin = 'round'; seg(g, 0, N, p.track, 15); for (let q = 0; q < 4; q++) for (let k = 90; k < 135; k++) seg(g, q * 135 + k, q * 135 + k + 1, col(q * 135 + k), 15); });
      for (let q = 0; q < 4; q++) { const a = rad(-135 + q * 90), x = Math.round(Math.cos(a) * 161), y = Math.round(Math.sin(a) * 161); put(`ring${n}_${q}`, x - 68, y - 68, 136, 136, g => { g.lineCap = 'round'; for (let k = 0; k < 90; k++) seg(g, q * 135 + k, q * 135 + k + 1, col(q * 135 + k), 17); }); }
      full('rest' + n, g => { g.lineCap = 'round'; for (let k = 0; k < N; k += 3) seg(g, k, k + 3, col(k), 2); }, 0);
      X['soft' + n] = [0, 1, 2, 3].map(q => toHex(col(q * 135 + 45)));
    });
    // the light that runs along the line: once round a ring, and along the bow between two rings
    put('runner', -68, -68, 136, 136, g => { for (let k = 0; k < 16; k++) { const a = rad(-90 + k * 3.6); disc(g, Math.cos(a) * 57, Math.sin(a) * 57, 4.6 * (1 - k / 22), `rgba(255,255,255,${.5 * (1 - k / 16)})`); } disc(g, 0, -57, 5, W1); });
    put('bow', -112, -112, 224, 112, g => { for (let k = 0; k < 16; k++) { const a = rad(-90 - k * 2); disc(g, Math.cos(a) * 104, Math.sin(a) * 104, 4.6 * (1 - k / 22), `rgba(255,255,255,${.5 * (1 - k / 16)})`); } disc(g, 0, -104, 5, W1); });
  },
  facet(L) {
    icons(['power', 'steps', 'heart', 'sun', 'rain', 'moon']); const T = 116, O = 276, at = (r, a) => [Math.cos(rad(a)) * r, Math.sin(rad(a)) * r], S = [.30, .02, .16, -.10, -.26, .10];
    const a = -90, v0 = at(T, a - 30), v1 = at(T, a + 30), o0 = at(O, a - 30), o1 = at(O, a + 30), m = at(T * .866, a), M = at(262 * .92, a), e0 = at(176, a - 30), e1 = at(176, a + 30);
    const C6 = [[v0, m, e0], [m, v1, e1], [m, e0, M], [m, M, e1], [e0, o0, M], [e1, M, o1]], tri = (g, P, c) => { poly2(g, P, c); g.lineWidth = .8; g.strokeStyle = c; g.stroke(); };
    L.forEach((p, n) => {
      full('bg' + n, g => { fill(g, p.bg); p.c.forEach((c, i) => { g.save(); g.rotate(rad(i * 60)); C6.forEach((f, k) => { const s = S[k], b = blend6(c, p.deep, .30); tri(g, f, s > 0 ? mixTo(b, W1, s * .35) : mixTo(b, p.deep, -s * .9)); }); g.restore(); }); });
      const H = [0, 1, 2, 3, 4, 5].map(i => at(T, i * 60 - 120));
      put('table' + n, -136, -124, 272, 248, g => { g.save(); g.shadowColor = '#0006'; g.shadowBlur = 18 * SS; poly2(g, H, lin(g, -110, 110, p.table, -60, 60)); g.restore(); g.lineWidth = 1.5; poly2(g, [...H, H[0]], 0, '#ffffff70'); });
    });
    // one cut of the gem, pointing up; the watch turns it and gives it a color
    put('cut', -136, -240, 272, 142, g => C6.forEach(f => tri(g, f, W1)));
    put('shine', -136, -240, 272, 142, g => C6.forEach((f, k) => S[k] > 0 && poly2(g, f, alpha(W1, S[k]))));
    put('shine2', -136, -240, 272, 142, g => C6.forEach((f, k) => poly2(g, f, alpha(W1, [.02, .26, .04, .20, .12, .02][k]))));
    put('shade', -136, -240, 272, 142, g => C6.forEach((f, k) => S[k] < 0 && poly2(g, f, alpha(W1, -S[k] * .9))));
    put('grow', -136, -240, 272, 240, g => { g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 238, rad(-122), rad(-58)); g.closePath(); g.fillStyle = W1; g.fill(); });
    put('rim', -136, -240, 272, 60, g => ring(g, 0, 0, 236, 2.4, W1, rad(-118), rad(-62)));
    put('edge', -136, -240, 272, 142, g => { g.lineWidth = 1.3; poly2(g, [v0, e0, at(226, a), e1, v1], 0, W1); });
  },
  elixir(L) {
    icons(['heart', 'power', 'steps', 'sun', 'rain']); const W = 74, Y0 = [-26, -40, -40, -40, -26], Y1 = [122, 190, 220, 190, 122], box = (g, y0, y1, o = 0) => { g.beginPath(); g.roundRect(-W / 2 + o, y0 + o, W - 2 * o, y1 - y0 - 2 * o, W / 2 - o); };
    L.forEach((p, n) => full('bg' + n, g => { fill(g, lin(g, -240, 240, p.bg)); Y0.forEach((y, i) => { g.save(); g.translate((i - 2) * 83, 0); box(g, y, Y1[i]); g.fillStyle = p.glass; g.fill(); g.restore(); }); }));
    [0, 1, 2].forEach(i => { const h = Y1[i] - Y0[i]; put('glass' + i, -38, 0, 76, h, g => { box(g, 0, h, .5); g.fillStyle = W1; g.fill(); }); put('rim' + i, -39, -1, 78, h + 2, g => { box(g, 0, h); g.lineWidth = 2; g.strokeStyle = W1; g.stroke(); });
      put('glint' + i, -30, 24, 10, Math.ceil(h * .42) + 4, g => { g.beginPath(); g.roundRect(-W / 2 + 9, 26, 5, h * .42, 3); g.fillStyle = W1; g.fill(); }); });
    put('wave', -64, -6, 128, 266, g => { g.beginPath(); g.moveTo(-70, 262); for (let k = -70; k <= 70; k += 2) g.lineTo(k, 4 * Math.sin(k / 15)); g.lineTo(70, 262); g.closePath(); g.fillStyle = W1; g.fill(); });
    put('deep', -64, 0, 128, 260, g => { g.fillStyle = lin(g, 0, 220, ['#ffffff00', '#ffffffff']); g.fillRect(-64, 0, 128, 260); });
    put('bubbles', -24, -30, 48, 60, g => [[-9, 18, 2.4], [12, 2, 3.4], [-3, -20, 4]].forEach(([x, y, r]) => { disc(g, x, y, r, '#ffffff80'); }));
  },
  weave(L) {
    icons(['power', 'heart', 'steps', 'sun', 'rain']); const S = 116, B = 104, R = 244, w = B / 2, pc = S / 2;
    const all = p => [[1, -S, 0, -R, R], [1, 0, 1, -R, R], [1, S, 2, -R, R], [0, -S, 3, -R, R], [0, S, 4, -R, R], [1, -S, 0, -S - pc, -pc], [1, S, 2, -S - pc, -pc], [1, 0, 1, pc, S + pc]];
    const rect = (g, [v, at, , a, b]) => { g.beginPath(); v ? g.rect(at - w, a, B, b - a) : g.rect(a, at - w, b - a, B); };
    L.forEach((p, n) => {
      full('bg' + n, g => { fill(g, p.bg); all(p).forEach(b => { rect(g, b); g.fillStyle = blend(p.c[b[2]], p.pale, .55); g.fill(); }); });
      full('over' + n, g => {
        const drop = (path, blur, y) => { g.save(); g.shadowColor = p.shade; g.shadowBlur = blur * SS; g.shadowOffsetY = y * SS; path(); g.fillStyle = '#000'; g.fill(); g.restore(); g.save(); g.globalCompositeOperation = 'destination-out'; path(); g.fill(); g.restore(); };
        all(p).forEach(b => { drop(() => rect(g, b), 16, 3); g.save(); rect(g, b); g.clip(); g.fillStyle = '#ffffff38'; for (const s of [-w + 5, w - 7]) b[0] ? g.fillRect(b[1] + s, -240, 2, 480) : g.fillRect(-240, b[1] + s, 480, 2); g.restore(); });
        drop(() => { g.beginPath(); g.rect(-R, -B / 2 - 3, 2 * R, B + 6); }, 20, 4); g.fillStyle = p.band; g.fillRect(-R, -B / 2 - 3, 2 * R, B + 6);
      }, 0);
      full('rest' + n, g => { all(p).forEach(b => { rect(g, b); g.fillStyle = '#000'; g.fill(); g.lineWidth = 1.4; g.strokeStyle = alpha(p.c[b[2]], .55); g.beginPath(); for (const s of [-w, w]) b[0] ? (g.moveTo(b[1] + s, b[3]), g.lineTo(b[1] + s, b[4])) : (g.moveTo(b[3], b[1] + s), g.lineTo(b[4], b[1] + s)); g.stroke(); }); g.fillStyle = '#000'; g.fillRect(-R, -B / 2 - 3, 2 * R, B + 6); });
    });
  },
  aloft(L) {
    icons(['heart', 'steps', 'power', 'rain', 'sun']); const S = [.98, 1.12, 1.22, 1.12, .98];
    const env = (g, w) => { g.beginPath(); g.moveTo(-8 * Math.min(1, w + .2), 53); g.bezierCurveTo(-20 * w, 34, -43 * w, 18, -43 * w, -6); g.bezierCurveTo(-43 * w, -56, 43 * w, -56, 43 * w, -6); g.bezierCurveTo(43 * w, 18, 20 * w, 34, 8 * Math.min(1, w + .2), 53); g.closePath(); };
    L.forEach((p, n) => {
      full('bg' + n, g => { fill(g, lin(g, -240, 240, p.bg)); const sun = g.createRadialGradient(0, 236, 10, 0, 236, 330); sun.addColorStop(0, alpha(p.sun, .95)); sun.addColorStop(1, alpha(p.sun, 0)); fill(g, sun); });
      for (let k = 0; k < 3; k++) put(`hill${n}_${k}`, -260, 150 + k * 24, 520, 90 - k * 24, g => { g.fillStyle = lin(g, 150 + k * 24, 240, [alpha(blend2(p.hill, p.bg[2]), .55 + k * .15), alpha(p.mist, .75)]); g.beginPath(); g.moveTo(-262, 250); for (let x = -262; x <= 262; x += 6) g.lineTo(x, 168 + k * 24 + 9 * Math.sin(x * .017 + k * 2) + 5 * Math.sin(x * .041 + k)); g.lineTo(262, 250); g.fill(); });
      p.c.forEach((col, i) => { const s = S[i], w = Math.ceil(46 * s), t = Math.ceil(48 * s), b = Math.ceil(76 * s); put(`balloon${n}_${i}`, -w, -t, 2 * w, t + b, g => {
        g.scale(s, s); g.lineWidth = 1.2; g.strokeStyle = alpha(p.ink, .6); g.beginPath(); g.moveTo(-7, 53); g.lineTo(-5, 64); g.moveTo(7, 53); g.lineTo(5, 64); g.stroke(); g.fillStyle = p.bask; g.beginPath(); g.roundRect(-7, 63, 14, 11, 3); g.fill();
        env(g, 1); g.save(); g.clip(); g.fillStyle = col; g.fillRect(-60, -60, 120, 130); g.fillStyle = blend(col, '#ffffff', .34); env(g, .72); g.fill(); g.fillStyle = col; env(g, .40); g.fill(); g.fillStyle = blend(col, '#ffffff', .34); env(g, .13); g.fill();
        let q = g.createRadialGradient(-16, -26, 4, 0, -4, 60); q.addColorStop(0, '#ffffff8c'); q.addColorStop(.45, '#ffffff00'); q.addColorStop(1, alpha(blend2(col, p.ink), .55)); g.fillStyle = q; g.fillRect(-60, -60, 120, 130); g.fillStyle = blend(col, p.ink, .22); g.fillRect(-20, 47, 40, 9); g.restore();
        g.fillStyle = '#fffaf4ee'; g.beginPath(); g.roundRect(-33, -20, 66, 28, 14); g.fill(); }); });
    });
    S.forEach((s, i) => { if (i > 2) return; const w = Math.ceil(46 * s), t = Math.ceil(48 * s), b = Math.ceil(76 * s); put('edge' + i, -w, -t, 2 * w, t + b, g => { g.scale(s, s); env(g, 1); g.lineWidth = 1.6; g.strokeStyle = W1; g.stroke(); g.strokeRect(-6, 62, 12, 9); }); put('hole' + i, -w, -t, 2 * w, t + b, g => { g.scale(s, s); env(g, 1); g.fillStyle = W1; g.fill(); }); });
  },
};
(async () => {
  const k = new URLSearchParams(location.search).get('k'); await Promise.all([...document.fonts].map(f => f.load())); const pre = document.createElement('pre');
  try { BAKE[k](F[k].L); pre.textContent = JSON.stringify({ L: F[k].L, n: F[k].n, s: F[k].s, X, parts: OUT }); } catch (e) { pre.textContent = JSON.stringify({ error: String(e.stack || e) }); }
  document.body.append(pre);
})();
