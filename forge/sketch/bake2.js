// After Dark: the parts of the eight dark faces.
const blackToAlpha = (g, w, h) => { const c = g.canvas, d = g.getImageData(0, 0, c.width, c.height), a = d.data; for (let i = 0; i < a.length; i += 4) { const m = Math.max(a[i], a[i + 1], a[i + 2]); if (m) { a[i] = a[i] * 255 / m; a[i + 1] = a[i + 1] * 255 / m; a[i + 2] = a[i + 2] * 255 / m; } a[i + 3] = m; } g.putImageData(d, 0, 0); };
Object.assign(BAKE, {
  midnight(L) {
    icons(['power', 'steps']); const W = 92, Hh = 74, AG = '#8d8a96';
    const almond = (g, g2 = 0) => { g.beginPath(); g.moveTo(-W - g2, 14); g.bezierCurveTo(-W * .55, 14 - Hh * 1.32 - g2, W * .42, 6 - Hh * 1.34 - g2, W + g2, -16); g.bezierCurveTo(W * .82, -16 + Hh * 1.12 + g2, -W * .3, 14 + Hh * 1.06 + g2, -W - g2, 14); g.closePath(); };
    const cat = (g, p) => { const c0 = p ? p.c[0] : '#77747f', c1 = p ? p.c[1] : '#77747f', nose = p ? p.nose : '#77747f';
      for (const s of [-1, 1]) { g.save(); g.scale(s, 1); g.beginPath(); g.moveTo(30, -112); g.quadraticCurveTo(56, -122, 72, -138); g.quadraticCurveTo(88, -184, 112, -196); g.quadraticCurveTo(142, -166, 156, -100); g.lineWidth = 2.6; g.lineJoin = g.lineCap = 'round'; g.strokeStyle = lin(g, -100, -210, [alpha(c0, 0), alpha(c0, .85), alpha(c0, .15)]); g.stroke();
        if (p) for (let i = 0; i < 26; i++) { const u = i / 25; g.beginPath(); const x = mix(84, 138, u), y = mix(-126, -106, u); g.moveTo(x, y); g.quadraticCurveTo(x + 8, y - 26, mix(100, 130, u), -140 - 34 * Math.sin(u * 3) + 8 * rnd(i)); g.lineWidth = 1.1; g.strokeStyle = alpha(c1, .10 + .22 * rnd(i + 4)); g.stroke(); } g.restore(); }
      g.beginPath(); g.moveTo(-13, 76); g.quadraticCurveTo(0, 70, 13, 76); g.quadraticCurveTo(8, 90, 0, 91); g.quadraticCurveTo(-8, 90, -13, 76); g.fillStyle = p ? lin(g, 72, 92, [nose, blend(nose, '#000000', .6)]) : '#55535c'; g.fill();
      g.beginPath(); g.moveTo(0, 91); g.lineTo(0, 100); g.moveTo(-20, 104); g.quadraticCurveTo(-7, 113, 0, 100); g.quadraticCurveTo(7, 113, 20, 104); g.lineWidth = 2; g.lineCap = 'round'; g.strokeStyle = alpha(nose, .55); g.stroke(); };
    const whisk = (g, s) => { g.scale(s, 1); for (let i = 0; i < 4; i++) { const y = 92 + i * 9; g.beginPath(); g.moveTo(34, y); g.quadraticCurveTo(104, y - 22 + i * 11, 190 - i * 9, y - 26 + i * 25); const k = g.createLinearGradient(30, 0, 200, 0); k.addColorStop(0, '#ffffff00'); k.addColorStop(.35, '#ffffffcc'); k.addColorStop(1, '#ffffff00'); g.lineWidth = 1.5; g.strokeStyle = k; g.stroke(); } };
    const eye = (g, s, fn) => { g.save(); g.scale(s, 1); g.rotate(rad(-3)); fn(); g.restore(); };
    L.forEach((p, n) => {
      full('cat' + n, g => { fill(g, '#000'); cat(g, p); });
      for (const s of [-1, 1]) put(`eye${n}${s < 0 ? 'l' : 'r'}`, -104, -80, 208, 160, g => eye(g, s, () => {
        g.save(); almond(g); g.clip(); const q = g.createRadialGradient(0, 4, 8, 0, 0, 100); q.addColorStop(0, p.c[0]); q.addColorStop(.42, p.c[1]); q.addColorStop(.78, p.c[2]); q.addColorStop(1, '#050308'); g.fillStyle = q; g.fillRect(-120, -120, 240, 240);
        for (let i = 0; i < 130; i++) { const a = i / 130 * TAU, r0 = 26 + 26 * rnd(i), r1 = 62 + 34 * rnd(i + .4); g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); g.lineTo(Math.cos(a + .05) * r1, Math.sin(a + .05) * r1); g.lineWidth = 1.3; g.strokeStyle = i % 2 ? alpha('#ffffff', .20) : alpha(p.c[2], .5); g.stroke(); }
        g.fillStyle = lin(g, -90, -20, ['#000000e0', '#00000000']); g.fillRect(-120, -120, 240, 110); g.restore(); almond(g); g.lineWidth = 2.4; g.strokeStyle = alpha(p.c[0], .95); g.stroke(); }));
    });
    put('spark', -66, -40, 116, 80, g => { g.beginPath(); g.ellipse(-52, -30, 10, 5.5, -.55, 0, TAU); g.fillStyle = '#ffffffd8'; g.fill(); disc(g, 40, 32, 4, '#ffffff90'); });
    put('glow', -150, -150, 300, 300, g => glow(g, 0, 0, 150, W1, 1)); put('whiskl', -200, 40, 180, 130, g => whisk(g, -1)); put('whiskr', 20, 40, 180, 130, g => whisk(g, 1));
    full('rest', g => { fill(g, '#000'); cat(g); for (const s of [-1, 1]) { g.save(); g.translate(s * 104, -14); eye(g, s, () => { almond(g); g.lineWidth = 2; g.strokeStyle = AG; g.stroke(); }); g.restore(); } });
  },
  sequin(L) {
    icons(['power', 'steps']); const cells = []; for (let j = 0, y = -230; y < 236; y += 9.2, j++) for (let x = -231 + (j % 2) * 6.6; x < 236; x += 13.2) if (Math.hypot(x, y) < 232) cells.push([x, y, rnd(x * 3.1 + y)]);
    const flap = (g, x, y) => { g.beginPath(); g.ellipse(x, y, 7.6, 8.2, 0, 0, TAU); }, lip = (g, x, y, c, o = .35) => { g.beginPath(); g.ellipse(x, y + .6, 6.6, 6.9, 0, o, Math.PI - o); g.lineWidth = 1.1; g.strokeStyle = c; g.stroke(); };
    L.forEach((p, n) => {
      full('black' + n, g => { fill(g, '#000'); for (const [x, y, k] of cells) { const e = Math.max(0, 1 - (Math.hypot(x, y) / 232) ** 3), li = .5 + .5 * Math.sin(x * .021 - y * .017 + k * 1.1); flap(g, x, y); g.fillStyle = blend('#000000', '#17151c', e); g.fill(); g.beginPath(); g.ellipse(x, y, 7, 7.4, 0, .3, Math.PI - .3); g.lineWidth = 1; g.strokeStyle = alpha(p.r, (.10 + .34 * li * li) * e); g.stroke(); } }, 94);
      put('color' + n, -140, -170, 280, 340, g => { for (const [x, y, k] of cells) { flap(g, x, y); g.fillStyle = ramp(p.c, .5 + y / 400 + (k - .5) * .16); g.fill(); } }, 94);
    });
    [0, 2.6].forEach((ph, i) => put('shim' + i, -140, -170, 280, 340, g => { for (const [x, y, k] of cells) { const li = .5 + .5 * Math.sin(x * .021 - y * .017 + ph + k * 2.4), o = Math.abs(li - .5); g.globalCompositeOperation = 'destination-out'; flap(g, x, y); g.fillStyle = '#000'; g.fill(); g.globalCompositeOperation = 'source-over'; g.fillStyle = li > .5 ? alpha(W1, o) : alpha('#0a0610', o * 1.15); g.fill(); if (!i) lip(g, x, y, '#ffffff70'); } }, 88));
    // one figure = the scales that lie on it; the same grid fits at all four places (66 and 82.8 are whole steps of it)
    const spots = []; for (let j = -10; j <= 10; j++) for (let i = -6; i <= 6; i++) spots.push([i * 13.2 + ((j + 100) % 2 ? 6.6 : 0), j * 9.2]);
    const c = document.createElement('canvas'); c.width = c.height = 240; const q = c.getContext('2d', { willReadFrequently: true });
    for (let d = 0; d < 10; d++) { q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, 240, 240); q.translate(120, 120); type(q, String(d), 0, 0, 'outfit6', 214, '#fff'); const px = q.getImageData(0, 0, 240, 240).data;
      const on = spots.filter(([x, y]) => { let s = 0; for (const [a, b] of [[0, 0], [-4, 0], [4, 0], [0, -4], [0, 4]]) s += px[(Math.round(y + 120 + b) * 240 + Math.round(x + 120 + a)) * 4 + 3] || 0; return s / 1275 * 1.5 - .25 > .5; });
      put('n' + d, -76, -90, 152, 180, g => on.forEach(([x, y]) => { flap(g, x, y); g.fillStyle = W1; g.fill(); })); put('o' + d, -76, -90, 152, 180, g => on.forEach(([x, y]) => { g.beginPath(); g.arc(x, y, 5.6, .25, Math.PI - .25); g.lineWidth = 1.2; g.strokeStyle = '#8f8c98'; g.stroke(); })); }
    put('sweep', -240, -240, 200, 480, g => { const k = g.createLinearGradient(-240, 0, -40, 0); k.addColorStop(0, '#ffffff00'); k.addColorStop(.5, '#ffffffff'); k.addColorStop(1, '#ffffff00'); g.fillStyle = k; g.fillRect(-240, -240, 200, 480); });
  },
  betta(L) {
    icons(['power', 'steps']); const R = 160, z = 1.08, at = (s, o) => pol(-s / R * 57.3, R + o); // the head at twelve; it swims with the clock
    const line = (g, s0, s1, f, w, st) => { g.beginPath(); for (let k = 0; k <= 14; k++) { const u = k / 14, [x, y] = at(mix(s0, s1, u) * z, f(u) * z); k ? g.lineTo(x, y) : g.moveTo(x, y); } g.lineWidth = w; g.strokeStyle = st; g.lineCap = 'round'; g.stroke(); };
    const box = [-250, -240, 260, 270], N = 84, tail = i => { const v = i / (N - 1) * 2 - 1; return [226 - 46 * v * v + 16 * Math.sin(i * .9), u => v * (4 + 72 * u ** .85) + 7 * Math.sin(u * 7 + i * .16) * u]; };
    put('tail0', ...box, g => { g.globalCompositeOperation = 'lighter'; for (let i = 0; i < N; i++) if (i % 5) line(g, 66, ...tail(i), 4.4 * z, '#ffffff24'); }, 90);
    put('tail1', ...box, g => { g.globalCompositeOperation = 'lighter'; for (let i = 0; i < N; i++) if (i % 3 == 0) line(g, 66, ...tail(i), 4.4 * z, '#ffffff2c'); for (const sd of [1, -1]) for (let i = 0; i < 22; i++) { const k = i / 21; line(g, 24 + k * 34, 62 + k * 52, u => sd * (6 + (sd > 0 ? 46 : 38) * Math.sin(Math.PI * (.12 + k * .66)) * u ** .75), 2.4 * z, '#ffffff50'); } }, 90);
    put('tail2', ...box, g => { for (let i = 0; i < N; i += 7) line(g, 66, ...tail(i), 1.1, '#ffffff99'); }, 90);
    const body = g => { const A = [], B = []; for (let k = 0; k <= 16; k++) { const u = k / 16, s = u * 78 * z, w = 12.5 * z * Math.sin(Math.PI * Math.min(1, u ** .62 * .93 + .03)) + .8; A.push(at(s, w)); B.unshift(at(s, -w)); } poly2(g, [...A, ...B], W1); };
    const fish = (g, c) => { const [x0, y0] = at(0, 0), [x1, y1] = at(80 * z, 0), q = g.createLinearGradient(x0, y0, x1, y1); q.addColorStop(0, '#ffffff'); q.addColorStop(.3, c[0]); q.addColorStop(1, c[1]); g.save(); body(g); g.globalCompositeOperation = 'source-in'; g.fillStyle = q; g.fillRect(-250, -250, 500, 500); g.restore(); for (let k = 1; k < 9; k++) line(g, 16 + k * 6, 20 + k * 6, u => Math.sin((u - .5) * 3) * 7 * (1 - k / 14), 1.1, alpha(c[2], .55)); const [ex, ey] = at(10 * z, 3.2 * z); disc(g, ex, ey, 2.8 * z, '#07060c'); disc(g, ex + .7, ey - .8, .9 * z, '#fff'); };
    L.forEach((p, n) => { put('big' + n, -100, -180, 110, 60, g => fish(g, p.c)); put('small' + n, -100, -180, 110, 60, g => fish(g, p.h)); });
    put('rest', ...box, g => { body(g); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#000'; g.fillRect(-250, -250, 500, 500); g.globalCompositeOperation = 'source-over'; const A = [], B = []; for (let k = 0; k <= 16; k++) { const u = k / 16, s = u * 78 * z, w = 12.5 * z * Math.sin(Math.PI * Math.min(1, u ** .62 * .93 + .03)) + .8; A.push(at(s, w)); B.unshift(at(s, -w)); } g.lineWidth = 1.8; poly2(g, [...A, ...B, A[0]], 0, '#b3b0bc'); for (const v of [-1, -.35, .35, 1]) line(g, 74, 170, u => v * (4 + 40 * u), 1.4, '#77747f'); });
    put('glow', -130, -130, 260, 260, g => glow(g, 0, 0, 130, W1, 1)); full('dots', g => { for (let i = 0; i < 12; i++) { const [x, y] = pol(i * 30, 224); disc(g, x, y, i % 3 ? 2 : 3.6, i % 3 ? '#6d6a78' : '#ffffff'); } }, 0);
  },
  raven(L) {
    icons(['power', 'steps']); const N = 54, spine = u => [-13 * Math.sin(u * Math.PI) + 8 * u, -mix(74, 222, u)], W = u => 41 * Math.sin(Math.PI * Math.min(1, .10 + u * .84)) ** .72, box = [-48, -236, 90, 172];
    const body = g => { g.beginPath(); for (let k = 0; k <= 20; k++) { const u = k / 20, [x, y] = spine(u); k ? g.lineTo(x - W(u), y - 10) : g.moveTo(x - W(u), y); } for (let k = 20; k >= 0; k--) { const u = k / 20, [x, y] = spine(u); g.lineTo(x + W(u) * .8, y - 10); } g.closePath(); g.fillStyle = '#030206'; g.shadowColor = '#000'; g.shadowBlur = 5 * SS; g.fill(); g.shadowBlur = 0; };
    const barbs = (g, col, o, lw, step = 1) => { g.lineCap = 'round'; for (const sd of [-1, 1]) for (let k = 0; k < N; k += step) { const u = k / (N - 1), [x, y] = spine(u), w = W(u) * (sd > 0 ? .8 : 1) * (.94 + .06 * Math.sin(k * 2.7)), x1 = x + sd * w, q = g.createLinearGradient(x, 0, x1, 0), c = col(u, sd); q.addColorStop(0, alpha(c, 0)); q.addColorStop(.12, alpha(c, o * .45)); q.addColorStop(.78, alpha(c, o)); q.addColorStop(1, alpha(c, 0)); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + sd * w * .55, y - 2, x1, y - 16 - w * .34); g.lineWidth = lw; g.strokeStyle = q; g.stroke(); } };
    const quill = (g, c) => { g.beginPath(); for (let k = 0; k <= 16; k++) { const [x, y] = spine(k / 16); k ? g.lineTo(x, y) : g.moveTo(x, y + 8); } g.lineWidth = 1.7; g.strokeStyle = c; g.stroke(); };
    L.forEach((p, n) => { const col = (u, sd) => toHex(bright(p.c, u * .62 + sd * .10 + .12)); put('plume' + n, ...box, g => { body(g); barbs(g, col, .34, 2); quill(g, '#ffffff38'); }); put('lit' + n, ...box, g => { barbs(g, col, .95, 2.6); }); });
    put('quill', ...box, g => quill(g, W1)); put('soft', -48, 0, 90, 200, g => { g.fillStyle = lin(g, 0, 16, ['#ffffff00', '#ffffffff']); g.fillRect(-48, 0, 90, 200); });
    put('restline', ...box, g => { g.beginPath(); g.moveTo(0, -84); g.quadraticCurveTo(-8, -150, 5, -212); g.lineWidth = 1.2; g.strokeStyle = '#4d4b55'; g.stroke(); });
    put('restdim', ...box, g => { barbs(g, () => '#a5a3ac', .28, 1.8, 3); quill(g, '#c9c6d0'); }); put('restlit', ...box, g => barbs(g, () => '#c9c6d0', .9, 1.8, 3));
    put('core', -108, -108, 216, 216, g => { const q = g.createRadialGradient(0, 0, 76, 0, 0, 108); q.addColorStop(0, '#000'); q.addColorStop(1, '#0000'); disc(g, 0, 0, 108, q); });
  },
});
