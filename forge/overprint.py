"""LUCENT · OVERPRINT: a two-ink poster. The hour is one ink, the minute is another, and where they cross there is a third.

Real presses do this with MULTIPLY; so does the watch. A round of halftone dots goes about the sheet once a minute.
At night the sheet turns black and the inks turn to light (SCREEN). A tilt of the wrist slips the plates a little.
"""
from parts import *

f = Face('Lucent', 'Overprint', 'Overprint', 'Two inks, one sheet. The time is where they meet.')
f.clock = 'DIGITAL'
cv = Canvas()
FAT, SMALL = font('archivo_black'), 'archivo_700'
INKS = [  # name, hour, minute, dots, small print by day, small print by night
    ('Candy', '#ff4c96', '#2a78e0', '#ffd62e', '#27356b', '#ffd9e8'),
    ('Citrus', '#ff6a2b', '#00a08c', '#ffd62e', '#14463f', '#ffe9b8'),
    ('Signal', '#f2402f', '#3a55c8', '#8fd6c4', '#1f2a5c', '#ffd8d0'),
    ('Garden', '#1fa35f', '#f0569a', '#ffb347', '#1c4a33', '#d2f5dc'),
    ('Grape', '#8a5be0', '#ff8a3c', '#7fd8f0', '#3b2570', '#e4d8ff'),
    ('Press', '#3a3a40', '#ef3b2a', '#c9c2b2', '#2a2a2e', '#f1ece0'),
]
A, B, C, DAY_INK, NIGHT_INK = (cfg('inks', i) for i in range(5))
H, CW = 174, 152  # digit height and cell width
HX, HY, MX, MY = 72, 78, 104, 228  # top left corners of the two plates

# ---------- the sheet ----------
r = cv.r
fib = lum_noise(cv, 0.7, 11, 2) * 0.020 + lum_noise(cv, 7, 12) * 0.012
sheet = cv.blank()
lum = 0.86 * (1 + fib)
sheet[..., 0], sheet[..., 1], sheet[..., 2], sheet[..., 3] = lum, lum * 0.945, lum * 0.835, 1
paper = f.art('paper', finish(sheet, tonemap=False), cv, webp=92)
sheet[..., 0], sheet[..., 1], sheet[..., 2] = 0.0045 * (1 + 6 * fib), 0.0045 * (1 + 6 * fib), 0.0060 * (1 + 6 * fib)
black = f.art('paper_night', finish(sheet, tonemap=False), cv, webp=92)

# ---------- the plates ----------


def ink(q, m, seed):
    """Drum ink: a little uneven, with pinholes where the paper shows."""
    cloud = lum_noise(q, 9, seed)
    speck = lum_noise(q, 0.75, seed + 50)
    keep = 0.965 + 0.03 * np.tanh(cloud) - 0.55 * smooth(2.25, 3.3, speck + 0.35 * cloud) - 0.05 * np.abs(np.tanh(speck))
    out = q.blank()
    out[..., :3] = 1
    out[..., 3] = np.clip(m * keep, 0, 1)
    return out


fill_, line_ = [], []
for d in range(10):
    q = cv.sub(-CW / 2 - 8, -H / 2 - 8, CW / 2 + 8, H / 2 + 8)
    size = 250
    m = inscribe(q, str(d), FAT, size, 0, 0)
    k = H / ((np.ptp(np.where(m.max(1) > 0.5)[0]) + 1) / q.ss)
    m = inscribe(q, str(d), FAT, size * k, 0, 0)
    wide = (np.ptp(np.where(m.max(0) > 0.5)[0]) + 1) / q.ss
    fill_.append(f.art(f'plate_{d}', finish(ink(q, m, 20 + d), tonemap=False), x=0, y=0, trim=False))
    sd = sd_mask(m, q.ss)
    line_.append(f.art(f'line_{d}', finish(fill(q, np.abs(sd + 1.4) - 1.25, '#ffffff'), tonemap=False), x=0, y=0, trim=False))
print('digit box', q.shape[1] / q.ss, q.shape[0] / q.ss, 'last width', wide)

RD = 88
q = cv.sub(-RD - 4, -RD - 4, RD + 4, RD + 4)
a15, P = math.radians(24), 7.6
u, w_ = (q.x * math.cos(a15) + q.y * math.sin(a15)) / P, (-q.x * math.sin(a15) + q.y * math.cos(a15)) / P
du, dv = u - np.round(u), w_ - np.round(w_)
cxx, cyy = (np.round(u) * math.cos(a15) - np.round(w_) * math.sin(a15)) * P, (np.round(u) * math.sin(a15) + np.round(w_) * math.cos(a15)) * P
tone_ = np.clip(0.5 + (cxx * 0.55 + cyy * 0.85) / (2 * RD), 0, 1)  # light at the top, full at the foot
dot = np.hypot(du, dv) * P - P * (0.12 + 0.66 * tone_)
m = q.aa(dot) * (np.hypot(cxx, cyy) < RD - 2)
dots = f.art('dots', finish(ink(q, m, 77), tonemap=False), q)

# ---------- printer's marks ----------
q = cv.sub(-236, -16, -204, 16)
x, y = q.x + 220, q.y
marks = art(f, 'register', q, fill(q, union(np.abs(np.hypot(x, y) - 5.5) - 0.6, box(x, y, 20, 1.2), box(x, y, 1.2, 20)), '#ffffff'), tone=False)
q = cv.sub(208, -30, 236, 30)
sw = [art(f, f'swatch_{i}', q, ink(q, q.aa(circle(q.x, q.y, 6.5, 226 * math.cos(math.radians(k)), 226 * math.sin(math.radians(k)))), 90 + i), tone=False) for i, k in enumerate((-4.2, 0, 4.2))]

# ---------- settings ----------
f.colors('inks', 'Inks', [(n, argbs(*c)) for n, *c in INKS])
f.choice('sheet', 'Paper', ['Follows the day', 'Light', 'Dark'])
f.toggle('dots', 'Moving dots')

# ---------- scene ----------
HR = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
DIG = [f'floor({HR} / 10)', f'{HR} % 10', 'floor([MINUTE] / 10)', '[MINUTE] % 10']
SLIP = lambda axis, k: f'clamp([ACCELEROMETER_ANGLE_{axis}], -45, 45) * {k}'
S = '[SECOND_MILLISECOND]'


def switch(expr, nodes):
    return tag('Condition', '', tag('Expressions', '', *[f'<Expression name="is{d}">{expr} == {d}</Expression>' for d in range(len(nodes))]),
               *[tag('Compare', a(expression=f'is{d}'), n) for d, n in enumerate(nodes)])


def number(which, X, Y, sprites, slip, *kids, **kw):
    """Two digits on one plate."""
    digit = lambda i: switch(DIG[which + i], [image(s['res'], X - 8 + CW * i, Y - 8, s['w'], s['h'], *kids, **kw) for s in sprites])
    n = ('hour', 'minute')[which // 2]
    return group(n + 'Plate', transform('x', SLIP('X', slip)), transform('y', SLIP('Y', slip)), digit(0), digit(1))


def sheet_of(pap, how, small):
    out = lambda s: ambient('alpha', 0, s)
    orbit = [transform('x', f'{240 - RD} + 112 * sin(rad({S} * 6))'), transform('y', f'{240 - RD} - 112 * cos(rad({S} * 6))')]
    return '\n'.join([
        sprite(pap, out(1.0)),
        Face.when('dots', image(dots['res'], 240 - RD, 128 - RD, dots['w'], dots['h'], *orbit, out(0.3), tintColor=C, blendMode=how)),
        number(0, HX, HY, fill_, 0.13, out(0.5), tintColor=A, blendMode=how),
        number(2, MX, MY, fill_, -0.13, out(0.7), tintColor=B, blendMode=how),
        sprite(marks, out(1.0), tintColor=small),
        *[sprite(s, out(1.0), tintColor=t, blendMode=how) for s, t in zip(sw, (A, B, C))],
        *rims(small),
    ])


RINGT = 219


def ring_text(body, top, ink_, size=17):
    ang = a(startAngle=-60, endAngle=60, direction='CLOCKWISE') if top else a(startAngle=240, endAngle=120, direction='COUNTER_CLOCKWISE')
    R_ = RINGT if top else RINGT + 11.5
    return tag('PartText', a(x=0, y=0, width=480, height=480),
               tag('TextCircular', a(centerX=240, centerY=240, width=2 * R_, height=2 * R_, align='CENTER') + ang,
                   tag('Font', a(family=SMALL, size=size, color=ink_, letterSpacing=0.12), tag('Upper', '', body))))


def rims(ink_):
    full = lambda top: ring_text(template('%s  %s', '[COMPLICATION.TITLE]', '[COMPLICATION.TEXT]'), top, ink_)
    bare = lambda top: ring_text(template('%s', '[COMPLICATION.TEXT]'), top, ink_)
    other = lambda top: tag('Complication', a(type='SHORT_TEXT'), cond(NULL('TITLE'), full(top), bare(top)))
    arc = lambda s, e: f'<BoundingArc centerX="240" centerY="240" width="450" height="450" thickness="30" startAngle="{s}" endAngle="{e}"/>'
    today = ring_text(template('%s %d %s', '[DAY_OF_WEEK_F]', '[DAY]', '[MONTH_F]'), True, ink_)
    mine = ring_text(template('%d steps  %d%%', '[STEP_COUNT]', '[BATTERY_PERCENT]'), False, ink_)
    return [f.slot(1, 'Top edge', 0, 0, 480, 480, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [tag('Complication', a(type='EMPTY'), today), other(True)], ambient('alpha', 0), bounds=arc(-50, 50), isCustomizable='TRUE'),
            f.slot(2, 'Bottom edge', 0, 0, 480, 480, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [tag('Complication', a(type='EMPTY'), mine), other(False)], ambient('alpha', 0), bounds=arc(130, 230), isCustomizable='TRUE')]


light, dark = sheet_of(paper, 'MULTIPLY', DAY_INK), sheet_of(black, 'SCREEN', NIGHT_INK)
aod = lambda which, X, Y, t: '\n'.join(switch(DIG[which + i], [image(s['res'], X - 8 + CW * i, Y - 8, s['w'], s['h'], ambient('alpha', 230, 1.0), tintColor=t, alpha=0) for s in line_]) for i in (0, 1))
scene = [
    Face.pick('sheet', [cond('[HOUR_0_23] &gt;= 7 &amp;&amp; [HOUR_0_23] &lt; 19', light, dark, 'isDay'), light, dark]),
    aod(0, HX, HY, A), aod(2, MX, MY, B),
]
f.write('\n'.join(scene), inks=0)
