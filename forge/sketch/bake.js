// Cuts the approved sketches into the parts of a watch face. bake.py runs it: bake.html?k=swirl
// put(name, x0, y0, w, h, draw, webp): a part, drawn in dial units (middle = 0,0), SS times finer and then made small.
const OUT = [], SS = 3, F = Object.fromEntries(FACES.map(f => [f.k, f]));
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
};
(async () => {
  const k = new URLSearchParams(location.search).get('k'); await Promise.all([...document.fonts].map(f => f.load())); const pre = document.createElement('pre');
  try { BAKE[k](F[k].L); pre.textContent = JSON.stringify({ L: F[k].L, n: F[k].n, s: F[k].s, parts: OUT }); } catch (e) { pre.textContent = JSON.stringify({ error: String(e.stack || e) }); }
  document.body.append(pre);
})();
