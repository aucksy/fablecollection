"""LUCENT · GARDEN: one flower tells the hour. One petal for each hour; the vine on the edge grows the minutes.

The owner's pick KN-05. Petals point at the hours like the numbers of a clock: at ten there are ten, and two lie on the ground.
"""
from parts import *

f = Face('Lucent', 'Garden', 'Garden', 'One petal for each hour. The vine grows the minutes.')
f.clock = 'DIGITAL'
cv = Canvas()
K = 480 / 450
LOOKS = [  # name, ground, petal, petal heart, stem, soil
    ('Night garden', '#0D1208', '#E8A0B4', '#C47890', '#5A7E46', '#21190F'),
    ('Morning', '#F2EAD9', '#F0806A', '#D2583F', '#4F7F52', '#3A2B1F'),
    ('Lavender', '#110F22', '#B9A5F2', '#8A72D0', '#4F8172', '#1E1930'),
    ('Snow', '#0E1A22', '#EDF1F2', '#B4C6D0', '#5B8A7C', '#16262F'),
    ('Poppy', '#140B0A', '#F0503C', '#B52A24', '#6F8A45', '#27160F'),
]
f.colors('look', 'Colours', [(n, argbs(*c)) for n, *c in LOOKS])
BG, PETAL, HEART, STEM, SOIL = (cfg('look', i) for i in range(5))
CREAM, GOLD = '#ffF3E9DC', '#ffE8C464'
CX, CY = 240, 186
H12 = '[HOUR_1_12]'

# ---------- pieces (drawn once, coloured by the watch) ----------
ell = lambda x, y, rx, ry, cx=0, cy=0: (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry)
mid = (30 + 21) * K
q = cv.sub(-24, -112, 24, 4)
pet = art(f, 'petal', q, fill(q, ell(q.x, q.y, 17 * K, 35 * K, 0, -mid), '#ffffff'), tone=False)
pin = art(f, 'petal_in', q, fill(q, ell(q.x, q.y, 8 * K, 29 * K, 0, -mid), '#ffffff', 0.5), tone=False)
pol = art(f, 'petal_line', q, fill(q, np.abs(ell(q.x, q.y, 14 * K, 34 * K, 0, -mid)) - 0.8, '#ffffff'), tone=False)
q = cv.sub(-24, -24, 24, 24)
fal = art(f, 'fallen', q, fill(q, ell(q.x, q.y, 17, 8), '#ffffff'), tone=False)
lf = art(f, 'leaf', q, fill(q, ell(q.x, q.y, 5.6, 10), '#ffffff'), tone=False)
blf = art(f, 'big_leaf', q, fill(q, ell(*rot(q.x, q.y, -32), 18, 7.6), '#ffffff'), tone=False)
q = cv.sub(-24, -60, 24, 220)
y0, y1 = CY + 32 - 240, 392 - 240
tt = np.clip((q.y - y0) / (y1 - y0), 0, 1)
sx = -23 * tt * (1 - tt)
stem = art(f, 'stem', q, fill(q, np.maximum(np.abs(q.x - sx) - 2.7, np.maximum(y0 - 30 - q.y, q.y - y1)), '#ffffff'), tone=False)
stl = art(f, 'stem_line', q, fill(q, np.maximum(np.abs(q.x - sx) - 0.8, np.maximum(y0 - 14 - q.y, q.y - y1)), '#ffffff'), tone=False)
soil = art(f, 'soil', cv, fill(cv, 146 + 28 * (cv.x / 208) ** 2 - cv.y, '#ffffff'), tone=False)
q = cv.sub(-6, -6, 6, 6)
dew = art(f, 'dew', q, fill(q, circle(q.x, q.y, 4.6), '#ffffff'), tone=False)

# ---------- the flower ----------
bend = lambda i: glide('angle', f'floor(([SECOND] + {i % 4}) / 2) % 2 == 0 ? {i * 30 + 2.4:g} : {i * 30 - 2.4:g}', 2, 'EASE_IN_OUT')


def petal(i):
    """Petal i points at i o'clock. It opens when its hour comes."""
    on = f'{H12} &gt;= {i}'
    open_ = [glide('scaleX', f'{on} ? 1 : 0.2', 1.6, 'EASE_OUT'), glide('scaleY', f'{on} ? 1 : 0.2', 1.6, 'EASE_OUT'), glide('alpha', f'{on} ? 255 : 0', 0.6)]
    return group(f'petal{i}', bend(i), group('open', *open_, sprite(pet, tintColor=PETAL), sprite(pin, tintColor=HEART), pivotX=0.5, pivotY=0.5), pivotX=0.5, pivotY=0.5)


spots = [(168, 399), (322, 400), (206, 394), (283, 394), (129, 405), (241, 397), (188, 400), (300, 399), (148, 409), (222, 401), (264, 400), (112, 413)]
turns = (-18, 14, 30, -28, 8, -10, 22, -6, -30, 12, 34, -14)


def ground(j):
    """A petal that is not on the flower lies on the ground. At one o'clock they all come down."""
    x, y = spots[j]
    on = f'12 - {H12} &gt; {j}'
    return group(f'ground{j}', glide('y', f'{on} ? 0 : -190', 1.4, 'EASE_IN'), glide('alpha', f'{on} ? 215 : 0', 0.5),
                 image(fal['res'], x - fal['w'] // 2, y - fal['h'] // 2, fal['w'], fal['h'], tintColor=HEART, angle=turns[j], pivotX=0.5, pivotY=0.5))


# ---------- the vine ----------
R = 221
vine = draw(0, 0, 480, 480, tag('Arc', a(centerX=240, centerY=240, width=2 * R, height=2 * R, startAngle=0, endAngle=1, direction='CLOCKWISE'),
                                transform('endAngle', '1 + [MINUTE] * 6 + [SECOND] * 0.1'), f'<Stroke color="{STEM}" thickness="3" cap="ROUND"/>'))


def leaf_(k):
    ang = k * 30
    x, y = 240 + R * math.sin(math.radians(ang)), 240 - R * math.cos(math.radians(ang))
    on = f'[MINUTE] &gt;= {k * 5}'
    return image(lf['res'], round(x - lf['w'] / 2), round(y - lf['h'] / 2), lf['w'], lf['h'], glide('scaleX', f'{on} ? 1 : 0.2', 1.2, 'EASE_OUT'),
                 glide('scaleY', f'{on} ? 1 : 0.2', 1.2, 'EASE_OUT'), transform('alpha', f'{on} ? 255 : 0'), tintColor=STEM, angle=ang + 40, pivotX=0.5, pivotY=0.5)


# ---------- the sign in the soil ----------
box_ = lambda x, y, w, h, r, col: draw(x, y, w, h, f'<RoundRectangle x="0" y="0" width="{w}" height="{h}" cornerRadiusX="{r}" cornerRadiusY="{r}"><Fill color="{col}"/></RoundRectangle>')
SX, SY, SW, SH = 304, 330, 104, 32
sign = f.slot(1, 'Sign', SX, SY, SW, SH, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [
    day_text(SW, SH, 'archivo_700', 19, '#ffF6EBD2'),
    tag('Complication', a(type='SHORT_TEXT'), text(4, 0, SW - 8, SH, tag('Upper', '', template('%s', '[COMPLICATION.TEXT]')), 'archivo_700', 19, '#ffF6EBD2', fit=1)),
], ambient('alpha', 0), bounds=f'<BoundingBox x="0" y="0" width="{SW}" height="{SH}"/>', isCustomizable='TRUE')

TIME = template('%d:%s', '[IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12]', '[MINUTE_Z]')
DY = CY - 240
flower = group('flower', *[petal(i) for i in range(1, 13)],
               draw(222, 222, 36, 36, f'<Ellipse x="0" y="0" width="36" height="36"><Fill color="{GOLD}"/></Ellipse>'),
               group('dewTurn', glide('angle', f'{H12} * 30', 1.6, 'EASE_OUT'), image(dew['res'], 240 - dew['w'] // 2, 240 - 70, dew['w'], dew['h'], sway('alpha', 90, 255, 2), tintColor='#ffE6F5FA'), pivotX=0.5, pivotY=0.5),
               y=DY)
outline = group('outline', *[group(f'line{i}', transform('alpha', f'{H12} &gt;= {i} ? 255 : 0'), sprite(pol, tintColor=PETAL), angle=i * 30, pivotX=0.5, pivotY=0.5) for i in range(1, 13)],
                draw(222, 222, 36, 36, f'<Ellipse x="2" y="2" width="32" height="32"><Stroke color="{GOLD}" thickness="1.6"/></Ellipse>'), y=DY)
scene = [
    group('day', fade(0.8),
          draw(0, 0, 480, 480, f'<Rectangle x="0" y="0" width="480" height="480"><Fill color="{BG}"/></Rectangle>'),
          sprite(stem, tintColor=STEM), image(blf['res'], 190, 300, blf['w'], blf['h'], tintColor=STEM),
          box_(352, 350, 8, 56, 1, '#ff5A452E'),
          sprite(soil, tintColor=SOIL), *[ground(j) for j in range(12)],
          flower, box_(SX, SY, SW, SH, 4, '#ff6E563A'),
          vine, *[leaf_(k) for k in range(1, 12)],
          text(140, 408, 200, 50, TIME, 'jost_500', 45, CREAM, spacing=0.04)),
    sign,
    group('night', awake(1.0), sprite(stl, tintColor=STEM), outline, text(120, 400, 240, 60, TIME, 'jost_300', 50, '#ffE8E2DC', spacing=0.04), alpha=0),
]
f.write('\n'.join(scene), look=0)
