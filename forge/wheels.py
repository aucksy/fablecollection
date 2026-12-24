"""LUCENT · WHEELS: four wheels with figures roll the time, two small ones roll the seconds. The owner's pick 11."""
from svg import *

f = Face('Lucent', 'Wheels', 'Wheels', 'Four wheels roll the time.')
f.clock = 'DIGITAL'
BG, PLATE, WIN, FG, ACC = looks(f, [
    ('Brass', '#121110', '#25221B', '#080807', '#F3E9CD', '#D9AE48'), ('Club green', '#E9E1CE', '#1D5A3D', '#F8F3E4', '#173C2A', '#9C6D14'),
    ('Red pawl', '#1F2125', '#353940', '#121418', '#F0F0F2', '#E2463A'), ('Steel blue', '#0C1422', '#1D2A44', '#070C17', '#E3EAF5', '#8FB4E8'),
    ('Rose', '#F0DADF', '#D9A8B4', '#FCF4F5', '#54323F', '#B84F75')])
SZ, PITCH, WH, WW = 118, 124, 150, 84  # figures, the way from one figure to the next, the windows (dial units)
CY = 232
XC = (75, 169, 311, 405)  # middle of each window
S2, P2, H2, W2, CY2 = 34, 40, 44, 32, 372
XS = (221, 259)
big = digits(f, 'b', 'archivo_700', SZ, w=WW, h=100)
small = digits(f, 's', 'archivo_700', S2, w=W2, h=32)


def drum(name, spr, x, cy, pitch, val, n, col, secs, ease):
    out = []
    for d in range(n):
        rel = f'({d} - {val} + {n}) % {n}'
        s = spr[d]
        y0 = round(cy - s['h'] / 2)
        out.append(image(s['res'], round(x - s['w'] / 2), y0, s['w'], s['h'], glide('y', f'{rel} == 0 ? {y0} : ({rel} == {n - 1} ? {y0 - pitch} : {y0 + pitch})', secs, ease),
                         transform('alpha', f'({rel} &lt; 2 || {rel} == {n - 1}) ? 255 : 0'), tintColor=col))
    return group(name, *out)


HV = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
hole = lambda x, y, w, h, r: f'M{(x - w / 2) / K + r:.2f} {(y - h / 2) / K:.2f}h{w / K - 2 * r:.2f}a{r} {r} 0 0 1 {r} {r}v{h / K - 2 * r:.2f}a{r} {r} 0 0 1 -{r} {r}h-{w / K - 2 * r:.2f}a{r} {r} 0 0 1 -{r} -{r}v-{h / K - 2 * r:.2f}a{r} {r} 0 0 1 {r} -{r}z'
WINS = ''.join(hole(x, CY, WW, WH, 9) for x in XC) + ''.join(hole(x, CY2, W2, H2, 5) for x in XS)
PL = hole(240, CY, 452, 190, 22)
SPL = hole(240, CY2, 92, 64, 12)
ground = svg(f, 'ground', f'<path fill-rule="evenodd" d="M-5 -5H455V455H-5Z{hole(240, CY, 446, 184, 20)}{hole(240, CY2, 86, 58, 10)}" fill="#fff"/>', trim=False)
plate = svg(f, 'plate', f'<path fill-rule="evenodd" d="{PL}{WINS}{SPL}" fill="#fff"/>')
edge = svg(f, 'edge', f'<g fill="none" stroke="#fff" stroke-width="1.4"><path d="{PL}{SPL}" opacity=".20"/></g><g fill="none" stroke="#000" stroke-width="2"><path d="{WINS}" opacity=".32"/></g>')
rnd = svg(f, 'round', ''.join(f'<rect x="{(x - WW / 2) / K:.2f}" y="{(CY - WH / 2) / K:.2f}" width="{WW / K:.2f}" height="{WH / K:.2f}" fill="url(#r)"/>' for x in XC) +
          ''.join(f'<rect x="{(x - W2 / 2) / K:.2f}" y="{(CY2 - H2 / 2) / K:.2f}" width="{W2 / K:.2f}" height="{H2 / K:.2f}" fill="url(#r)"/>' for x in XS), vgrad('r', (0, '#000', .62), (.24, '#000', 0), (.76, '#000', 0), (1, '#000', .62)))
pawl = svg(f, 'pawl', f'<path d="M{225 - 8} 225L{225 + 7} {225 - 9}V{225 + 9}Z" fill="#fff"/>')
kick = lambda i, when: group(f'pawl{i}', glide('x', f'{when} ? 6 : 0', 0.25, 'EASE_OUT'), put(pawl, (XC[i] + WW / 2 - 1) / K, CY / K, tintColor=ACC))
H1V, H2V, M1V, M2V = f'floor({HV} / 10)', f'({HV} % 10)', 'floor([MINUTE] / 10)', '([MINUTE] % 10)'
S59 = '[SECOND] == 59'
roll = lambda s: [drum('h1', big, XC[0], CY, PITCH, H1V, 3, FG, s, 'OVERSHOOT'), drum('h2', big, XC[1], CY, PITCH, H2V, 10, FG, s, 'OVERSHOOT'),
                  drum('m1', big, XC[2], CY, PITCH, M1V, 6, FG, s, 'OVERSHOOT'), drum('m2', big, XC[3], CY, PITCH, M2V, 10, FG, s, 'OVERSHOOT')]
still = lambda x, v: [number(big, x, CY, v, '#ffE6E2D6')]
done(f, [
    group('day', fade(), floor_(WIN), *roll(0.7),
          drum('s1', small, XS[0], CY2, P2, 'floor([SECOND] / 10)', 6, ACC, 0.35, 'EASE_OUT'), drum('s2', small, XS[1], CY2, P2, '([SECOND] % 10)', 10, ACC, 0.35, 'EASE_OUT'),
          sprite(rnd, alpha=150), sprite(ground, tintColor=BG), sprite(plate, tintColor=PLATE), sprite(edge),
          kick(0, f'[MINUTE] == 59 &amp;&amp; {S59} &amp;&amp; {HV} % 10 == 9'), kick(1, f'[MINUTE] == 59 &amp;&amp; {S59}'), kick(2, f'[MINUTE] % 10 == 9 &amp;&amp; {S59}'), kick(3, S59),
          disc(240, CY - 28, 7, ACC), disc(240, CY + 28, 7, ACC)),
    note(f, 1, 'Over the wheels', 140, 82, 200, 34, 'archivo_700', 23, ACC, DAY, spacing=0.16),
    group('night', awake(1.0), sprite(edge, alpha=0), *[k for x, v in zip(XC, (H1V, H2V, M1V, M2V)) for k in number(big, x, CY, v, '#ffDDD8CB')],
          *[draw(round(x - WW / 2), CY - WH // 2, WW, WH, f'<RoundRectangle x="1" y="1" width="{WW - 2}" height="{WH - 2}" cornerRadiusX="9" cornerRadiusY="9">{line(ACC, 1.4)}</RoundRectangle>', alpha=120) for x in XC],
          disc(240, CY - 28, 6, ACC), disc(240, CY + 28, 6, ACC), alpha=0)])
