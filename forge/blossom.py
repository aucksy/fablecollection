"""LUCENT · BLOSSOM: a field of small glass flowers. A new one opens each minute. The owner's pick MV-10."""
from svg import *

f = Face('Lucent', 'Blossom', 'Blossom', 'A new flower opens each minute.')
f.clock = 'DIGITAL'
BG, FG, SUB, ACC, DARK = looks(f, [
    ('Rose', '#180F13', '#F0D6DC', '#96707E', '#E8A0B4', '#271A22'), ('Cobalt', '#0C1224', '#EDE8DA', '#6E7796', '#6E8EE8', '#151E3C'),
    ('Garden', '#101711', '#DFEAD8', '#78896F', '#A8C878', '#1B271E'), ('Amber', '#170F08', '#F0DFC2', '#94815F', '#E09A40', '#271C0B'),
    ('Violet', '#100E10', '#ECE6EE', '#7E7680', '#C288D8', '#1D1A20')])
glow_ = soft(f, 50, 46, 64)
flower = lambda k: f'<g fill="#fff"><circle r="{4.4 * k}"/>' + ''.join(f'<circle cy="{-9.4 * k}" r="{3.6 * k}" opacity=".72" transform="rotate({i * 60})"/>' for i in range(6)) + '</g>'
spots, n = [], 0
while len(spots) < 60:  # the places of a sunflower's seeds, without the ones behind the time
    a_, r = n * 137.508, 21.6 * math.sqrt(n + 0.5)
    x, y = 225 + r * math.sin(math.radians(a_)), 225 - r * math.cos(math.radians(a_))
    n += 1
    if not (abs(x - 225) < 168 and abs(y - 225) < 62):
        spots.append((x, y, r))
print('flowers reach', max(s[2] for s in spots))
order = sorted(range(60), key=lambda i: (i * 37) % 60)
spots = [spots[i] for i in order]
one = svg(f, 'flower', f'<g transform="translate(225 225)">{flower(1)}</g>')
field = svg(f, 'field', ''.join(f'<g transform="translate({x:.1f} {y:.1f}) rotate({i * 23})">{flower(0.8)}</g>' for i, (x, y, r) in enumerate(spots)), trim=False)
halo = svg(f, 'halo', '<circle cx="225" cy="225" r="17" fill="none" stroke="#fff" stroke-width="1.6"/>')


def open_(i):
    x, y, r = spots[i]
    on = f'[MINUTE] &gt;= {i}'
    return put(one, x, y, *[glide(t, f'{on} ? 1 : 0.3', 1.6, 'OVERSHOOT') for t in ('scaleX', 'scaleY')], glide('alpha', f'{on} ? 255 : 0', 0.8), tintColor=(ACC, FG)[i % 3 == 1], pivotX=0.5, pivotY=0.5, angle=i * 23 % 60)


pick_ = lambda v: ' '.join(f'([MINUTE] == {i} ? {v[i]} : 0) +' for i in range(60)).rstrip('+')
now = [group(f'now{i}', transform('alpha', f'[MINUTE] == {i} ? 255 : 0'), put(halo, spots[i][0], spots[i][1], tintColor=ACC)) for i in range(60)]
twinkle = [sway('alpha', 150, 255, 3), sway('alpha', 255, 160, 2), sway('alpha', 170, 255, 5)]
P = (74, 188, 332, 104)
done(f, [
    group('day', fade(), floor_(BG), sprite(glow_, tintColor=DARK), arc(240, 240, 226, 0, 360, SUB, 1, cap='BUTT'),
          sprite(field, tintColor=SUB, alpha=80),
          *[group(f'bed{k}', twinkle[k], *[open_(i) for i in range(k, 60, 3)]) for k in range(3)], group('nowG', sway('alpha', 90, 255, 1), *now),
          rect(*P, DARK, 10), draw(P[0], P[1], P[2], P[3], f'<RoundRectangle x="1" y="1" width="{P[2] - 2}" height="{P[3] - 2}" cornerRadiusX="10" cornerRadiusY="10">{line(SUB, 1.4)}</RoundRectangle>'),
          text(80, 184, 320, 82, TIME, 'bodonimoda_600', 68, FG)),
    note(f, 1, 'Under the time', 150, 259, 180, 28, 'archivo_600', 18, SUB, DAY, spacing=0.12),
    group('night', awake(1.0), sprite(field, tintColor=ACC, alpha=70), text(80, 196, 320, 88, TIME, 'bodonimoda_400', 72, '#ffF0E8EC'), alpha=0)])
