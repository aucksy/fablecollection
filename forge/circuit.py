"""LUCENT · CIRCUIT: a running track round the time. The track fills with the steps of the day, and a light runs laps on it.

The owner's pick AP-04. Plates with a track-shaped hole lie over simple wedges of colour, so the filling and the light
follow the track without a path of their own.
"""
from parts import *

f = Face('Lucent', 'Circuit', 'Circuit', 'A track that fills with your steps.')
f.clock = 'DIGITAL'
cv = Canvas()
K = 480 / 450
LOOKS = [  # name, ground, track, ink, soft ink, colour
    ('Red track', '#0D0B0B', '#2A1214', '#F0EAEA', '#A39193', '#F25C4C'),
    ('Blue track', '#090D12', '#122030', '#E8EEF4', '#8C9CAE', '#4CA8F2'),
    ('Meadow', '#0A100A', '#16281A', '#E8F0E8', '#8FAA93', '#5CE87C'),
    ('Chalk', '#E8E6E2', '#D0CCC4', '#242420', '#625E57', '#D6382C'),
    ('Nocturne', '#0C0A12', '#1C1630', '#ECE8F4', '#9890AE', '#A87CF2'),
]
f.colors('look', 'Colours', [(n, argbs(*c)) for n, *c in LOOKS])
BG, TRACK, INK, SOFT, ACC = (cfg('look', i) for i in range(5))
BIGF, SMALL = 'jost_600', 'jost_600'

# ---------- the track ----------
loop = np.abs(box(cv.x, cv.y, 280 * K, 280 * K, 0, 0, 112 * K))
plate = lambda w: finish(fill(cv, w / 2 - loop, '#ffffff'), tonemap=False)
ground = f.art('ground', plate(17), cv, trim=False)
lane = f.art('lane', plate(11), cv, trim=False)
rnd = (np.arctan2(cv.y, cv.x) / (2 * np.pi) * 132) % 1 - 0.5
dots = art(f, 'dots', cv, fill(cv, np.hypot(rnd * 2 * np.pi * 155 / 132, loop) - 0.8, '#ffffff', 0.45), tone=False)

# the light: a band that is bright at its head and thin at its tail; its head is round
q = cv.sub(-190, -190, 190, 190)
a_ = (-np.degrees(q.th)) % 360  # degrees behind the head
t = q.blank()
t[..., :3] = 1
t[..., 3] = np.clip(1 - a_ / 52, 0, 1) ** 1.3 * 0.85 * (np.abs(q.r - 156) < 14)
comet = f.art('comet', finish(t, tonemap=False), q)
q = cv.sub(-8, -8, 8, 8)
dot = art(f, 'dot', q, fill(q, circle(q.x, q.y, 5.35), '#ffffff'), tone=False)

START = -11.3  # where the straight begins, as on a real track
FULL = 'clamp([STEP_COUNT] / 10000, 0.02, 1)'
END = f'({START} + 360 * {FULL})'
rho = lambda d: f'(156.45 - 6.2 * cos(rad(4 * {d})) - 0.95 * cos(rad(8 * {d})))'
S0 = START
r0 = 156.45 - 6.2 * math.cos(math.radians(4 * S0)) - 0.95 * math.cos(math.radians(8 * S0))
at = lambda x, y, *k: image(dot['res'], x, y, dot['w'], dot['h'], *k, tintColor=ACC)
h = dot['w'] / 2
way = draw(0, 0, 480, 480, tag('Arc', a(centerX=240, centerY=240, width=312, height=312, startAngle=S0, endAngle=S0 + 1, direction='CLOCKWISE'),
                               transform('endAngle', END), f'<Stroke color="{ACC}" thickness="34" cap="BUTT"/>'))
rect = lambda col: draw(0, 0, 480, 480, f'<Rectangle x="0" y="0" width="480" height="480"><Fill color="{col}"/></Rectangle>')

# ---------- small signs ----------
w = cv.sub(-11, -11, 11, 11)
lob = union(circle(np.abs(w.x), w.y, 4.3, 3.7, -2.6), poly(w.x, w.y, [(-7.6, -0.8), (0, -3.2), (7.6, -0.8), (0, 8.0)]))
heart = art(f, 'ic_heart', w, fill(w, lob, '#ffffff'), tone=False)
bolt = poly(w.x, w.y, [(2.8, -9), (-5.8, 1.6), (-0.6, 1.6), (-2.8, 9), (5.8, -2), (0.6, -2)]) - 0.3
batt = art(f, 'ic_batt', w, fill(w, bolt, '#ffffff'), tone=False)


def cell(sid, title, cx, pic, body):
    W, H = 104, 36
    line = lambda ic, tx: group('row', ic, text(30, 0, 74, H, tx, SMALL, 23, INK, align='START', fit=1), w=W, h=H)
    return f.slot(sid, title, round(cx - W / 2), 324, W, H, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [
        tag('Complication', a(type='EMPTY'), line(image(pic['res'], 5, 8, pic['w'], pic['h'], tintColor=ACC), body)),
        tag('Complication', a(type='SHORT_TEXT'), line(image('[COMPLICATION.MONOCHROMATIC_IMAGE]', 4, 8, 20, 20, tintColor=ACC), template('%s', '[COMPLICATION.TEXT]'))),
    ], ambient('alpha', 0), bounds=f'<BoundingBox x="0" y="0" width="{W}" height="{H}"/>', isCustomizable='TRUE')


TIME = template('%d:%s', '[IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12]', '[MINUTE_Z]')
thin = art(f, 'thin', cv, fill(cv, loop - 0.9, '#ffffff'), tone=False)
scene = [
    group('day', fade(0.8),
          rect(TRACK), sprite(dots, tintColor=SOFT), way,
          at(round(240 - h + r0 * math.sin(math.radians(S0))), round(240 - h - r0 * math.cos(math.radians(S0)))),
          at(0, 0, transform('x', f'{240 - h} + {rho(END)} * sin(rad({END}))'), transform('y', f'{240 - h} - {rho(END)} * cos(rad({END}))')),
          group('light', turn(72), sprite(comet), pivotX=0.5, pivotY=0.5),
          sprite(lane, tintColor=TRACK), sprite(ground, tintColor=BG),
          text(120, 118, 240, 28, template('%d STEPS', '[STEP_COUNT]'), SMALL, 19, SOFT, spacing=0.09),
          text(100, 170, 280, 112, TIME, BIGF, 94, INK, spacing=-0.02),
          text(110, 276, 260, 28, tag('Upper', '', template('%s %d %s', '[DAY_OF_WEEK_S]', '[DAY]', '[MONTH_S]')), SMALL, 19, SOFT, spacing=0.17)),
    cell(1, 'Left note', 194, heart, template('%s', '[HEART_RATE] &gt; 30 ? [HEART_RATE] : &quot;--&quot;')),
    cell(2, 'Right note', 308, batt, template('%d%%', '[BATTERY_PERCENT]')),
    group('night', awake(1.0), sprite(thin, tintColor='#ff77757c'), text(90, 170, 300, 112, TIME, 'jost_300', 94, '#ffe4e2e6', spacing=-0.01), alpha=0),
]
f.write('\n'.join(scene), look=0)
