// node pick.js <id> ... : the drawing code of a pick as SVG, shortened to read. Themes first, then the shapes (450 x 450).
const fs = require('fs'), path = require('path'), vm = require('vm');
const SRC = path.join(__dirname, '../../../designs/picker/src');
const el = () => ({ style: {}, setAttribute() {}, appendChild() {}, append() {}, getContext: () => ({}), attachShadow: () => ({}), classList: { add() {} } });
const w = { console, Math, Date, JSON, setTimeout, performance: { now: () => 0 }, document: { createElement: el, createElementNS: el, addEventListener() {}, head: el(), body: el(), documentElement: el() }, addEventListener() {}, matchMedia: () => ({ matches: false }) };
w.window = w; w.self = w; vm.createContext(w);
const order = ['core.js', ...fs.readdirSync(path.join(SRC, 'm')).filter(f => f !== 'core.js').sort()];
for (const f of order) { try { vm.runInContext(fs.readFileSync(path.join(SRC, 'm', f), 'utf8'), w, { filename: f }); } catch (e) { console.error(f, e.message); } }
const C4 = JSON.parse(fs.readFileSync(path.join(SRC, 'c4.json'), 'utf8'));
const FF = [['Bodoni', 'D'], ['Outfit', 'O'], ['Jost', 'J'], ['Mono', 'M'], ['Shoulders', 'B'], ['Cormorant', 'C'], ['Marcellus', 'L'], ['Barlow', 'W'], ['Archivo Black', 'K']];
function short(s) {
  s = s.replace(/\s+/g, ' ').replace(/<!--.*?-->/g, '').replace(/(\d+\.\d\d)\d+/g, '$1').replace(/\.00\b/g, '')
    .replace(/ (font-family|style)="[^"]*font-family[^"]*"| font-family="[^"]*"/g, m => ' ff=' + ((FF.find(f => m.includes(f[0])) || [0, 'A'])[1]))
    .replace(/ letter-spacing="0"| text-anchor="middle"| dominant-baseline="central"/g, '').replace(/stroke-linecap="round"/g, 'RND').replace(/stroke-width/g, 'sw')
    .replace(/<animate(Transform|Motion)?\b[^>]*?(\/>|>.*?<\/animate(Transform|Motion)?>)/g, m => '{' + (m.match(/values="[^"]*"/) || [''])[0] + (m.match(/dur="[^"]*"/) || [''])[0] + '}')
    .replace(/<(\w+)/g, '\n<$1').replace(/\n<(stop|tspan)/g, '<$1').replace(/"/g, '');
  const out = []; let last = '', n = 0;
  for (const l of s.split('\n')) { // many shapes that differ only in numbers: show two and count the rest
    const k = l.replace(/-?[\d.]+/g, '#'); if (k === last) { n++; if (n < 2) out.push(l); continue; }
    if (n > 1) out.push('   ... ' + (n - 1) + ' more like it'); last = k; n = 0; out.push(l);
  }
  if (n > 1) out.push('   ... ' + (n - 1) + ' more like it');
  return out.join('\n');
}
for (const id of process.argv.slice(2)) {
  const f = w.WF.faces[id];
  if (f) {
    Object.assign(w.WF.TIME, { h: 10, m: 9, s: 31 });
    console.log('##', id, f.name, '\n' + f.themes.map(t => Object.entries(t).slice(1).map(e => e.join(':')).join(' ')).join('\n'));
    console.log(short(f.render(f.themes[0], 'active', (f.configs && f.configs.default) || {}, 'u', null)));
  } else if (C4[id]) console.log('##', id, C4[id].name, '\n' + short(C4[id].svg));
  else console.log('##', id, 'is an aom face');
}
