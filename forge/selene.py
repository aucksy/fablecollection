"""LUCENT · SELENE: the real moon of tonight, over a dial of aventurine glass.

The moon is a small world with seas and craters, lit by the sun from the right side for every day of its month.
The dial is star glass: tilt the wrist and other sparks light up.
"""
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
rng = np.random.default_rng(42)


# ---------- the moon ----------
def moon_maps(n):
    """Height and colour of the near side, on a unit disc. Seas sit where the real ones sit."""
    a_ = (np.arange(n, dtype=np.float32) + 0.5) / n * 2 - 1
    x, y = np.meshgrid(a_, a_)
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    mv = Canvas(2.0, n / 2.0)
    warp = [lum_noise(mv, 0.30, s_, 6) for s_ in (5, 6)]
    wx, wy = x + 0.052 * warp[0], y + 0.052 * warp[1]
    sea = np.zeros_like(x)
    for cx, cy, rx, ry, k in [(-.25, -.53, .29, .27, 1), (.27, -.45, .19, .17, 1), (.46, -.14, .23, .19, 1), (.80, -.29, .085, .12, 1), (.72, .10, .12, .18, .9),
                              (.52, .27, .09, .10, .85), (-.25, .36, .20, .15, .85), (-.58, .41, .10, .11, .95), (-.70, -.32, .20, .30, .9), (-.64, .02, .20, .22, .8),
                              (-.38, .14, .16, .13, .8), (0, -.82, .34, .045, .7), (.06, -.23, .09, .07, .75), (-.48, -.20, .20, .16, .75), (.31, -.27, .12, .10, .8)]:
        d = np.hypot((wx - cx) / rx, (wy - cy) / ry)
        sea = 1 - (1 - sea) * (1 - k * smooth(1.30, 0.62, d))
    fine, mid = lum_noise(mv, 0.05, 9, 5), lum_noise(mv, 0.16, 15, 5)
    sea = np.clip(sea * (1 + 0.16 * mid), 0, 1)
    alb = 0.77 + 0.055 * fine + 0.035 * mid - sea * (0.35 + 0.03 * fine)
    h = (1 - 0.75 * sea) * 0.0045 * lum_noise(mv, 0.06, 11, 5)
    cr = [(-.14, .69, .040, 1), (-.33, -.17, .046, 1), (-.60, -.14, .022, 1), (-.67, -.40, .020, 1), (.86, .15, .05, .3), (-.05, -.11, .05, .1), (.02, .22, .055, .1),
          (-.03, .15, .045, .1), (.33, .37, .04, .1), (-.12, .84, .05, .1), (.18, .60, .04, .1), (-.42, .72, .05, .1)]
    for _ in range(900):  # small craters, crowded in the southern highlands
        t_, q_ = rng.uniform(0, 2 * np.pi), math.sqrt(rng.uniform(0, 0.97))
        px, py = q_ * math.cos(t_), q_ * math.sin(t_)
        if sea[int((py + 1) / 2 * (n - 1)), int((px + 1) / 2 * (n - 1))] > 0.4 and rng.random() < 0.85:
            continue
        if py < 0 and rng.random() < 0.35:
            continue
        cr.append((px, py, 0.005 + 0.024 * rng.random() ** 4.0, 0.10))
    rays = np.zeros_like(x)
    for px, py, r_, bright in cr:
        fz = max(0.25, math.sqrt(max(0.0, 1 - px * px - py * py)))  # craters flatten towards the limb
        ang = math.atan2(py, px)
        half = r_ * 3.2
        i0, i1 = [int(np.clip((v + 1) / 2 * n, 0, n)) for v in (px - half, px + half)]
        j0, j1 = [int(np.clip((v + 1) / 2 * n, 0, n)) for v in (py - half, py + half)]
        if i1 <= i0 or j1 <= j0:
            continue
        s_ = (slice(j0, j1), slice(i0, i1))
        u = ((x[s_] - px) * math.cos(ang) + (y[s_] - py) * math.sin(ang)) / fz
        w = -(x[s_] - px) * math.sin(ang) + (y[s_] - py) * math.cos(ang)
        d = np.hypot(u, w) / r_
        h[s_] += r_ * (0.30 if r_ > 0.02 else 0.22) * (np.exp(-((d - 1) / 0.22) ** 2) * 0.55 - np.exp(-(d / 0.72) ** 4) * 0.75)
        alb[s_] += bright * 0.16 * np.exp(-(d / 1.3) ** 2)
        if bright == 1:
            dx, dy = x - px, y - py
            dd, tt = np.hypot(dx, dy), np.arctan2(dy, dx)
            k = np.random.default_rng(int(abs(px) * 1e4)).uniform(0, 6.28, 5)
            streak = np.clip(sum(np.cos(tt * m + k[i]) for i, m in enumerate((5, 9, 13, 17, 23))) / 2.4, 0, 1) ** 1.6
            reach = 0.62 if py > 0.6 else 0.20
            rays = np.maximum(rays, (streak * 0.6 + 0.12) * np.exp(-dd / (reach * 0.55)) * (r_ / 0.044))
    alb = np.clip(alb + 0.26 * rays, 0.15, 1.05)
    tint = np.stack([1.0 + 0.02 * (1 - sea), 0.975 + 0 * sea, 0.93 + 0.055 * sea], -1)
    return x, y, z, h, alb, tint


N = 660
mx, my, mz, mh, malb, mtint = moon_maps(N)
gy, gx = np.gradient(cv2.GaussianBlur(mh, (0, 0), 0.8), 2 / N)
mn = np.stack([mx - gx * 1.0, my - gy * 1.0, mz], -1)
mn /= np.linalg.norm(mn, axis=-1, keepdims=True) + 1e-6
disc = np.clip((1 - np.hypot(mx, my)) * N / 2, 0, 1)
D = 2 * RM + 2
moons = []
for i in range(30):
    p = 2 * math.pi * (i + 0.5) / 29.53
    L = np.array([math.sin(p), 0, -math.cos(p)])
    nl = np.clip(mn @ L, 0, None)
    smoothnl = np.clip(mx * L[0] + mz * L[2], 0, None)
    lit = nl / (nl + np.clip(mz, 0.05, 1) + 1e-4) * 2 * smooth(0, 0.09, smoothnl)
    earth = 0.020 + 0.022 * max(0.0, math.cos(p))
    rgb = malb[..., None] * mtint * (0.80 * lit[..., None]) + malb[..., None] * earth * np.array([0.72, 0.88, 1.15]) * (0.5 + 0.5 * mz[..., None])
    im = np.dstack([rgb * 1.02, disc]).astype(np.float32)
    moons.append(f.art(f'moon_{i:02d}', finish(im, (D, D)), x=240 - D // 2, y=240 - D // 2, trim=False, webp=90))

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


def tonight():
    """One picture for each day of the moon's age: a tree of questions, five deep, so the watch never asks thirty."""
    def pick(lo, hi):
        if hi - lo == 1:
            return sprite(moons[lo])
        mid = (lo + hi) // 2
        return cond(f'{AGE} &lt; {mid}', pick(lo, mid), pick(mid, hi), f'd{lo}_{hi}')
    return pick(0, 30)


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
    group('phaseG', fade(0.6), text(130, 74, 220, 24, template('%s', '[MOON_PHASE_TYPE_STRING]'), MAR, 17, INK, fit=1, spacing=0.06)),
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
