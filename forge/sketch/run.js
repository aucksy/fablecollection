(async () => {
  const k = new URLSearchParams(location.search).get('k'); await Promise.all([...document.fonts].map(f => f.load())); const pre = document.createElement('pre');
  try { BAKE[k](F[k].L); pre.textContent = JSON.stringify({ L: F[k].L, n: F[k].n, s: F[k].s, X, parts: OUT }); } catch (e) { pre.textContent = JSON.stringify({ error: String(e.stack || e) }); }
  document.body.append(pre);
})();
