"""LUCENT · SELENE: the real moon of tonight, over a dial of aventurine glass.

The moon is a small world with seas and craters, lit by the sun from the right side for every day of its month.
The dial is star glass: tilt the wrist and other sparks light up.
"""
import moon
from parts import *

f = Face('Lucent', 'Selene', 'Selene', 'Tonight’s real moon over a dial of star glass.')
cv = Canvas()
MAR = 'marcellus_regular'
TONES = [  # name, glass, sparks, second sparks, metal, ink
    ('Midnight', '#2b4fb0', '#ffe9c4', '#bcd4ff', '#ffffff', '#e6ecf6'),
    ('Black Sky', '#5a5f6b', '#ffffff', '#c9d4e6', '#ffffff', '#eceef2'),
    ('Copper Night', '#9a5a34', '#ffd9a0', '#ffb27a', '#ffdcb4', '#f8e8d4'),
    ('Aurora', '#1f8f78', '#d8ffe9', '#9ff0ff', '#ffffff', '#e6f7f0'),
    ('Nebula', '#7a3fb0', '#ffd6f4', '#b9c0ff', '#ffe6ee', '#f3e8f8'),
]
GLASS, SPARK, SPARK2, METAL, INK = (cfg('tone', i) for i in range(5))
RM = 112  # moon radius on the dial


D = 2 * RM + 2
moons = [f.art(f'moon_{i:02d}', im, x=240 - D // 2, y=240 - D // 2, trim=False, webp=90) for i, im in enumerate(moon.moons(D))]

# ---------- star glass ----------
r = cv.r
neb = lum_noise(cv, 70, 5, 5)
lum = (0.050 + 0.030 * neb) * (1.05 - 0.75 * smooth(110, 240, r))
lum = np.clip(lum, 0.004, None) + 0.10 * np.exp(-np.clip(r - 122, 0, None) / 16) * (r > 118)
glass = f.art('glass', finish(lumi(cv, lum, r - 240), tonemap=False), cv, webp=92)


def sparks(key, n, seed, big):
    g_ = np.random.default_rng(seed)
    m = np.zeros(cv.shape, np.float32)
    for _ in range(n):
        q_, t_ = 239 * math.sqrt(g_.random()), g_.uniform(0, 6.283)
        x_, y_ = q_ * math.sin(t_), -q_ * math.cos(t_)
        s_ = 0.24 + 0.55 * g_.random() ** 4
        v = cv.sub(x_ - 4, y_ - 4, x_ + 4, y_ + 4)
        m[v.sl] = np.maximum(m[v.sl], (0.18 + 0.82 * g_.random() ** 2.2) * np.exp(-(np.hypot(v.x - x_, v.y - y_) / s_) ** 2))
    for _ in range(big):  # a few flecks big enough to flare
        q_, t_ = g_.uniform(135, 225), g_.uniform(0, 6.283)
        x_, y_ = q_ * math.sin(t_), -q_ * math.cos(t_)
        v = cv.sub(x_ - 13, y_ - 13, x_ + 13, y_ + 13)
        dx, dy = np.abs(v.x - x_), np.abs(v.y - y_)
        k = g_.uniform(0.6, 1)
        if abs(x_) < 116 and -176 < y_ < -134 or abs(x_) < 58 and 130 < y_ < 176:
            continue  # a flare behind the words looks like a full stop
        fl = np.exp(-dx / (3.0 * k)) * np.exp(-(dy / 0.42) ** 2) + np.exp(-dy / (3.0 * k)) * np.exp(-(dx / 0.42) ** 2) + np.exp(-(np.hypot(dx, dy) / 1.1) ** 2)
        m[v.sl] = np.maximum(m[v.sl], np.clip(fl, 0, 1))
    t = cv.blank()
    t[..., :3] = 1
    t[..., 3] = m * cv.aa(r - 239)
    return f.art(key, finish(t, tonemap=False), cv)


stars = [sparks('sparks_0', 1500, 1, 0), sparks('sparks_1', 700, 2, 9), sparks('sparks_2', 700, 3, 8)]

# ---------- ring with the days of the moon ----------
t = cv.blank()
over(t, shadow(cv, cut(r - 118.5, r - RM - 0.5), 1.4, 2.6, 2.6, 0.7))
over(t, metal(cv, ring(cv.x, cv.y, RM + 3.4, 5.0), 'white', 2.5, 1.0, 'round', gain=1.1))
s_ = cv.blank()  # the ring drops a soft shadow on the moon, so the moon sits in a well
s_[..., 3] = np.clip(np.exp(-np.clip(RM - r, 0, None) / 5.0) * (0.45 + 0.45 * smooth(90, -90, cv.y + cv.x * 0.5)), 0, 1) * cv.aa(r - RM - 1)
over(t, s_)
ringS = f.art('ring', finish(t), cv)
t = cv.blank()
for i in range(30):
    v = cv.around(i * 12, 127, 8)
    c = circle(*rot(v.x, v.y, i * 12), 1.0 if i % 15 else 0.1, 0, -127)
    over(t[v.sl], fill(v, c, '#ffffff', 0.75))
v = cv.around(0, 127, 8)
over(t[v.sl], fill(v, np.abs(circle(v.x, v.y, 3.2, 0, -127)) - 0.55, '#ffffff'))
v = cv.around(180, 127, 8)
over(t[v.sl], fill(v, circle(v.x, v.y, 3.6, 0, 127), '#ffffff'))
days = f.art('days', finish(t, tonemap=False), cv)
v = cv.around(0, 127, 14)
pearl = art(f, 'pearl', v, shadow(v, circle(v.x, v.y, 4.6, 0, -127), 0.6, 1.4, 1.4, 0.7), metal(v, circle(v.x, v.y, 4.6, 0, -127), 'white', 4.6, 0.9, 'round', gain=1.25))

# ---------- hour stars ----------
t, ad = cv.blank(), cv.blank()
for i in range(12):
    R_ = 214
    v = cv.around(i * 30, R_, 26)
    xr, yr = rot(v.x, v.y, i * 30)
    yy = yr + R_
    big = i % 3 == 0
    a1, b1 = (18, 5.0) if big else (12, 3.4)
    dia = lambda A, B: (np.abs(xr) / B + np.abs(yy) / A - 1) * B * 0.92
    star = union(dia(a1, b1), dia(b1 * 1.0, a1 * 0.62)) if big else dia(a1, b1)
    over(t[v.sl], shadow(v, star, 1.0, 2.2, 1.8, 0.7))
    over(t[v.sl], metal(v, star, 'white', 4, 0.62, 'ridge', gain=1.2))
    over(ad[v.sl], fill(v, dia(a1 * 0.7, 1.6), '#ffffff', 0.8 if big else 0.5))
marks = f.art('marks', finish(t), cv)
marksA = f.art('marks_aod', finish(ad, tonemap=False), cv)


# ---------- hands: long thin lances ----------
def lance(key, L, W, tail):
    sh = lambda x, y: union(poly(x, y, [(0, -L), (W / 2, -L * 0.34), (1.7, -14), (1.7, tail), (-1.7, tail), (-1.7, -14), (-W / 2, -L * 0.34)]), circle(x, y, 6.2))
    return hand(f, key, sh, L + 2, W + 6, tail + 2, roof=True, blur=3.0, depth=0.75)


hour, minute = lance('hour', 138, 10.5, 24), lance('minute', 200, 8.6, 30)
v = cv_sub(6, 214, 50)
SEC = lambda x, y: union(capsule(x, y, 0, 44, 0, -206, 0.7), circle(x, y, 4.2), circle(x, y, 3.0, 0, 38))
sec = art(f, 'sec', v, metal(v, SEC(v.x, v.y), 'white', 1.2, 0.8, 'round', gain=1.15))
capS = cap(f, 'cap', 5.4, 1.9)

# ---------- settings ----------
f.colors('tone', 'Sky', [(n, argbs(*c)) for n, *c in TONES])
f.choice('side', 'Your half of the world', ['North', 'South'])
f.toggle('seconds', 'Seconds hand', False)
f.toggle('sparkle', 'Stars follow the wrist')

# ---------- scene ----------
AGE = '[MOON_PHASE_POSITION]'
S = '[SECOND_MILLISECOND]'


tonight = lambda: moon.tonight(moons)
twinkle = lambda i, k, off: transform('alpha', f'clamp(120 + 150 * sin(rad({TILT} * {k} + {S} * 12 + {off})), 25, 255)')
moving = lambda i, dx: [transform('x', f'{TILT} * {dx}')]
scene = [
    group('glassG', fade(1.0), sprite(glass, tintColor=GLASS), sprite(stars[0], tintColor=SPARK2, alpha=150)),
    Face.when('sparkle', group('sparksG', fade(0.9),
                               group('near1', *moving(1, 0.05), sprite(stars[1], twinkle(1, 9, 0), tintColor=SPARK, blendMode='SCREEN')),
                               group('near2', *moving(2, -0.05), sprite(stars[2], twinkle(2, 9, 180), tintColor=SPARK2, blendMode='SCREEN'))),
              group('sparksStill', fade(0.9), sprite(stars[1], tintColor=SPARK, alpha=190), sprite(stars[2], tintColor=SPARK2, alpha=150))),
    group('moonG', ambient('scaleX', 0.72, 1.0, 0, 'EASE_IN_OUT'), ambient('scaleY', 0.72, 1.0, 0, 'EASE_IN_OUT'), ambient('alpha', 165, 1.0),
          Face.pick('side', [group('north', tonight()), group('south', tonight(), angle=180, pivotX=0.5, pivotY=0.5)]), pivotX=0.5, pivotY=0.5),
    group('ringG', fade(0.7), sprite(ringS, tintColor=METAL), sprite(days, tintColor=INK), spin('age', f'{AGE} * 12.19', sprite(pearl, tintColor=METAL))),
    group('marksG', fade(0.8), sprite(marks, tintColor=METAL)),
    group('phaseG', fade(0.6), text(130, 74, 220, 24, template('%s', '[MOON_PHASE_TYPE_STRING]'), MAR, 17, INK, fit=1)),
    f.slot(1, 'Below the moon', 190, 376, 100, 34, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY',
           [day_text(100, 34, MAR, 20, INK), tag('Complication', a(type='SHORT_TEXT'), text(0, 0, 100, 34, template('%s', '[COMPLICATION.TEXT]'), MAR, 21, INK, fit=1))],
           ambient('alpha', 0), bounds='<BoundingBox x="0" y="0" width="100" height="34"/>', isCustomizable='TRUE'),
]
hs, hh = lit_hand('hour', HOUR_DEG, hour, (2, 4))
ms, mh_ = lit_hand('minute', MIN_DEG, minute, (3, 6))
scene += [
    group('shadowsG', fade(0.5), hs, ms),
    group('handsG', fade(0.8), hh, mh_, tintColor=METAL),
    group('secG', fade(0.4), Face.when('seconds', group('secI', sweep(sec, tintColor=METAL))), sprite(capS, tintColor=METAL)),
    group('aodG', awake(0.9, 0, 225), sprite(marksA, alpha=150), spin('hourAod', HOUR_DEG, sprite(hour['aod'])), spin('minuteAod', MIN_DEG, sprite(minute['aod'])), alpha=0),
]
f.write('\n'.join(scene), tone=0)
