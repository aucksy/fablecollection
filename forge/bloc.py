"""LUCENT · BLOC: a painting that paints itself again each minute.

Black bars, blocks of colour, and the time. When the minute turns, the bars glide to a new place, so a day holds
1440 pictures. The places come from the golden ratio: two minutes next to each other never look alike.
Small squares run along the bars, as the traffic does in a city seen from above. The black one is the second hand.
"""
from parts import *

f = Face('Lucent', 'Bloc', 'Bloc', 'A new painting each minute. 1440 in a day.')
f.clock = 'DIGITAL'
cv = Canvas()
FAT, SMALL = 'archivo_black', 'archivo_700'
PAINTS = [  # name, ground, first, second, third, bars
    ('Primary', '#f4f0e6', '#e2311f', '#2150ab', '#f7c81c', '#151517'),
    ('After Dark', '#17181c', '#e2311f', '#2a5fc4', '#f7c81c', '#f1ede2'),
    ('Terrace', '#f5eadb', '#e27a5c', '#2f6f79', '#f1bd6c', '#22272b'),
    ('Pop', '#fff1ee', '#ff3f82', '#4430d8', '#ffd21a', '#190f33'),
    ('Orchard', '#efe9d6', '#cc4b28', '#1f6146', '#e8b51f', '#17211b'),
    ('Winter', '#eef1f4', '#8fb4d4', '#23374f', '#d9a441', '#131a22'),
]
GROUND, P1, P2, P3, BAR = (cfg('paint', i) for i in range(5))
T = 13  # bar width

# ---------- paint ----------
n = np.random.default_rng(8)
stroke = cv2.GaussianBlur(n.normal(size=cv.shape).astype(np.float32), (0, 0), sigmaX=26 * cv.ss, sigmaY=1.3 * cv.ss)
stroke /= stroke.std()
weave = np.sin(cv.x * 2 * np.pi / 2.4) * np.sin(cv.y * 2 * np.pi / 2.4)
lum = 0.94 + 0.014 * stroke + 0.012 * weave + 0.02 * lum_noise(cv, 40, 4, 2)
lum *= 1 - 0.16 * smooth(170, 246, cv.r) ** 2
surf = f.art('canvas', finish(lumi(cv, np.clip(lum, 0, 1), cv.r - 240), tonemap=False), cv, webp=93)

# ---------- settings ----------
f.colors('paint', 'Paint', [(n_, argbs(*c)) for n_, *c in PAINTS])
f.toggle('traffic', 'Moving squares')

# ---------- where the bars go ----------
S = '[SECOND_MILLISECOND]'
N = '([HOUR_0_23] * 60 + [MINUTE])'
GLIDE = f'(clamp({S} / 1.4, 0, 1) * clamp({S} / 1.4, 0, 1) * (3 - 2 * clamp({S} / 1.4, 0, 1)))'


def place(lo, hi, seed, step=0.618034):
    """A place for this minute, and a soft walk to it from the place of the minute before."""
    at = lambda m: f'fract(({m}) * {step} + {seed})'
    return f'({lo} + {hi - lo} * ({at(N + " + 9")} + ({at(N + " + 10")} - {at(N + " + 9")}) * {GLIDE}))'


TOP = place(132, 186, 0.10, 0.754878)  # upper edge of the band that holds the time
BAND = 150
U1, U2 = place(96, 214, 0.31), place(268, 398, 0.77, 0.569840)
L1, L2 = place(78, 190, 0.52, 0.569840), place(250, 392, 0.05)
UM = place(-92, -34, 0.44)   # a bar inside the upper left block, measured from the band
LM = place(44, 98, 0.63)     # and one inside the lower right block
C_ = lambda col: f'<Fill color="{col}"/>'
rect = lambda x, y, w, h, col: draw(x, y, w, h, f'<Rectangle x="0" y="0" width="{w}" height="{h}">{C_(col)}</Rectangle>')
at = lambda name, tx, ty, *k: group(name, *([transform('x', tx)] if tx else []), *([transform('y', ty)] if ty else []), *k)
vbar = lambda y0, y1: rect(-T // 2, y0, T, y1 - y0, BAR)
hbar = lambda x0, x1: rect(x0, -T // 2, x1 - x0, T, BAR)
spot = lambda col, k=11: rect(-k // 2, -k // 2, k, k, col)


def run(name, along, period, seed, lo, hi, back=False):
    """A square that crosses the picture and starts again out of sight."""
    t_ = f'fract({S} / {period} + {seed})'
    return f'{lo} + {hi - lo} * {"(1 - " + t_ + ")" if back else t_}'


# Everything above the band is drawn from the band's upper edge; everything below, from its lower edge.
upper = at('upper', None, TOP,
           rect(-10, -200, 500, 200, P1),
           at('u2', U1, None, rect(0, -200, 480, 200, GROUND)),
           at('u3', U2, None, rect(0, -200, 300, 200, P3)),
           at('u3b', U2, None, at('u3c', None, UM, rect(0, -200, 300, 200, GROUND), hbar(0, 300))),
           at('ub1', U1, None, vbar(-200, 0)), at('ub2', U2, None, vbar(-200, 0)))
lower = at('lower', None, f'{TOP} + {BAND}',
           rect(-10, 0, 500, 240, GROUND),
           at('l2', L1, None, rect(0, 0, 480, 240, P2)),
           at('l3', L2, None, rect(0, 0, 300, 240, GROUND)),
           at('l3b', L2, None, at('l3c', None, LM, rect(0, 0, 300, 240, P1), hbar(0, 300))),
           at('lb1', L1, None, vbar(0, 240)), at('lb2', L2, None, vbar(0, 240)))
bars = [at('hb1', None, TOP, hbar(-10, 490)), at('hb2', None, f'{TOP} + {BAND}', hbar(-10, 490))]
traffic = cond('[CONFIGURATION.traffic]', group(
    'traffic',
    at('t1', None, TOP, at('t1x', run('a', 'x', 15, 0.2, -12, 492), None, spot(P3)), at('t2x', run('b', 'x', 20, 0.7, -12, 492, True), None, spot(P1))),
    at('t3', None, f'{TOP} + {BAND}', at('t3x', run('c', 'x', 12, 0.5, -12, 492, True), None, spot(P3)), at('t4x', run('d', 'x', 30, 0.1, -12, 492), None, spot(P2))),
    at('t5', U1, None, at('t5y', None, run('e', 'y', 10, 0.3, -12, 130), spot(P2))),
    at('t6', L2, None, at('t6y', None, run('g', 'y', 12, 0.6, 330, 492, True), spot(P3)))), name='go')

HR = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
TIME = template('%d:%s', HR, '[MINUTE_Z]')
clock = lambda col, *k, **kw: text(20, 6, 440, 112, TIME, FAT, 116, col, *k, **kw)
line = lambda *k: at('aodBand', None, TOP, *k)
thin = lambda x0, x1: rect(x0, -1, x1 - x0, 2, '#ff8d8a84')
slot_ = lambda sid, title, x, al, mine: f.slot(sid, title, x, 238, 150, 80, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [
    tag('Complication', a(type='EMPTY'), group('ride', transform('y', f'{TOP} + 114 - 238'), text(0, 0, 150, 26, tag('Upper', '', mine), SMALL, 20, BAR, align=al, spacing=0.07), w=150, h=80)),
    tag('Complication', a(type='SHORT_TEXT'), group('ride2', transform('y', f'{TOP} + 114 - 238'), text(0, 0, 150, 26, tag('Upper', '', template('%s', '[COMPLICATION.TEXT]')), SMALL, 20, BAR, align=al, fit=1), w=150, h=80)),
], ambient('alpha', 0), bounds='<BoundingBox x="0" y="0" width="150" height="80"/>', isCustomizable='TRUE')
scene = [
    group('painting', fade(0.9), rect(0, 0, 480, 480, GROUND), upper, lower, *bars, traffic, sprite(surf, blendMode='MULTIPLY')),
    at('second', run('s', 'x', 60, 0, -8, 488), f'{TOP} + {BAND}', fade(0.3), rect(-9, -9, 18, 18, BAR), rect(-5, -5, 10, 10, GROUND)),
    at('time', None, TOP, clock(BAR, ambient('alpha', 0))),
    slot_(1, 'Left note', 74, 'START', template('%s %d', '[DAY_OF_WEEK_S]', '[DAY]')),
    slot_(2, 'Right note', 256, 'END', template('%d%%', '[BATTERY_PERCENT]')),
    group('aod', awake(1.0), line(thin(-10, 490), clock('#ffd9d5cb')), at('aodLow', None, f'{TOP} + {BAND}', thin(-10, 490)),
          at('a1', U1, None, at('a1y', None, f'{TOP} - 200', rect(-1, 0, 2, 200, P1))), at('a2', L2, None, at('a2y', None, f'{TOP} + {BAND}', rect(-1, 0, 2, 240, P3))), alpha=0),
]
f.write('\n'.join(scene), paint=0)
