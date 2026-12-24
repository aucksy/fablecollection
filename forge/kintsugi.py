"""LUCENT · KINTSUGI: a broken plate. Each minute a little more gold closes the cracks. The owner's pick SP-04."""
import random
from svg import *

f = Face('Lucent', 'Kintsugi', 'Kintsugi', 'Each minute a little more gold closes the cracks.')
f.clock = 'DIGITAL'
RIM, GLAZE, LIGHT, FG, GOLD = looks(f, [
    ('Celadon', '#0B0D0C', '#B4C6BB', '#E0E9E2', '#253029', '#B98A2C'), ('Ink', '#000000', '#151618', '#2E3034', '#F1EDE2', '#DDB35A'),
    ('Indigo', '#060A14', '#1C2D52', '#35508A', '#F1F4FB', '#E6C16C'), ('Oxblood', '#0F0506', '#571B1E', '#8C3434', '#FCEEE3', '#EDC36A'),
    ('Porcelain', '#17181A', '#D9D8D2', '#FBFAF7', '#22252B', '#B88A2B')])
rnd = random.Random(41)
plate = svg(f, 'plate', '<circle cx="225" cy="225" r="215" fill="#fff"/>')
glow_ = svg(f, 'glow', '<circle cx="225" cy="225" r="215" fill="url(#g)"/>', '<radialGradient id="g" cx="36%" cy="30%" r="80%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
edge = svg(f, 'edge', '<circle cx="225" cy="225" r="213" fill="none" stroke="#000" stroke-width="5" opacity=".20"/><circle cx="225" cy="225" r="203" fill="none" stroke="#fff" stroke-width="2" opacity=".28"/>')
BOX = (52, 162, 398, 288)  # no crack behind the figures


def free(x, y):
    return not (BOX[0] < x < BOX[2] and BOX[1] < y < BOX[3]) and not (142 < x < 308 and 225 < y < 322)


cracks = []
start = [8, 47, 82, 118, 152, 199, 232, 262, 297, 333]
for a0 in start:
    x, y = 225 + 215 * math.sin(math.radians(a0)), 225 - 215 * math.cos(math.radians(a0))
    head = math.atan2(225 - y, 225 - x)
    pts = [(x, y)]
    for s in range(6):
        for t_ in range(60):
            h = head + rnd.uniform(-1.0, 1.0) * (0.75 if t_ < 30 else 1.7)
            L = rnd.uniform(23, 34)
            nx, ny = x + L * math.cos(h), y + L * math.sin(h)
            far = all(math.hypot(nx - q[0], ny - q[1]) > 21 for c in cracks for q in c) and all(math.hypot(nx - q[0], ny - q[1]) > 20 for q in pts[:-1])
            if free(nx, ny) and math.hypot(nx - 225, ny - 225) < 206 and far:
                x, y = nx, ny
                break
        pts.append((x, y))
    cracks.append(pts)
seg = []
for c in cracks:
    for i in range(6):
        seg.append((c[i], c[i + 1]))
path = lambda p: 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p)
hair = svg(f, 'hair', f'<path d="{"".join(path(c) for c in cracks)}" fill="none" stroke="#fff" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/>')
gold = []
for i, (p, q) in enumerate(seg):
    k = 5.6 - (i % 6) * .55
    gold.append(svg(f, f'g{i}', f'<path d="M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}" stroke="#fff" stroke-width="{k:.1f}" stroke-linecap="round"/>' + (f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{k * .8:.1f}" fill="#fff"/>' if i % 6 in (2, 5) else '')))
allg = svg(f, 'gold_all', ''.join(f'<path d="M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>' for p, q in seg))
M = '[MINUTE]'
order = [c * 6 + s for c in (0, 5, 2, 7, 9, 4, 1, 6, 3, 8) for s in range(6)]
SZ = 126
done(f, [
    group('day', fade(), floor_(RIM), sprite(plate, tintColor=GLAZE), sprite(glow_, tintColor=LIGHT), sprite(edge), sprite(hair, tintColor=FG, alpha=105),
          *[group(f's{n}', glide('alpha', f'{M} &gt;= {n} ? 255 : 0', 1.5, 'EASE_IN_OUT'), sprite(gold[i], tintColor=GOLD)) for n, i in enumerate(order)],
          group('shineG', *[group(f'z{k}', glide('alpha', f'([SECOND] + {k * 2}) % 10 &lt; 2 ? 150 : 0', 1.4, 'EASE_IN_OUT'), *[group(f'q{n}', transform('alpha', f'{M} &gt;= {n} ? 255 : 0'), sprite(gold[order[n]], tintColor='#ffFFF3CF')) for n in range(k * 6, k * 6 + 6)]) for k in range(5)]),
          group('newest', sway('alpha', 0, 200, 1), *[group(f'n{n}', transform('alpha', f'{M} == {n} ? 255 : 0'), sprite(gold[i], tintColor='#ffFFF3CF')) for n, i in enumerate(order)]),
          text(30, 164, 420, 148, TIME, 'archivo_600', SZ, FG)),
    note(f, 1, 'Below the time', 180, 298, 120, 30, 'archivo_600', 20, FG, DAY, spacing=0.08),
    group('night', awake(1.0), sprite(allg, tintColor=GOLD, alpha=170), text(30, 164, 420, 148, TIME, 'archivo_500', SZ, '#ffE2DED2'), alpha=0)])
