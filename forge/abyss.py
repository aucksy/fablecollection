"""LUCENT · ABYSS: a dive watch. By day, light ripples down from the surface. In the dark, only the lume is left.

The always-on screen IS the lume: the same markers and hands, charged and glowing. Nothing is redrawn as a thin outline.
"""
from parts import *

f = Face('Lucent', 'Abyss', 'Abyss', 'Water light by day. Glowing lume in the dark.')
cv = Canvas()
SANS, BOLD = font('barlowsemicondensed_600'), font('sairasemicondensed_700')

TONES = [  # name, dial, bezel, metal, minute hand, ink
    ('Abyss', '#1f9fc9', '#24405c', '#ffffff', '#ff7a2f', '#eef6fa'),
    ('Black Reef', '#7d868f', '#4a4e55', '#ffffff', '#ffffff', '#f2f4f5'),
    ('Kelp', '#2ca37c', '#1d4a3d', '#fff2dc', '#fff2dc', '#f0f7ee'),
    ('Coral', '#ff6a4a', '#5a2a26', '#ffffff', '#ffffff', '#fff3ee'),
    ('Wreck Bronze', '#c98a4e', '#5b3d26', '#ffc88a', '#ffc88a', '#fbeedd'),
    ('Orchid Bay', '#a06be0', '#3c2c5c', '#ffffff', '#ffd34d', '#f4effb'),
]
LUMES = [('Blue', '#59d8ff'), ('Green', '#7dff9a'), ('Orange', '#ffa14a'), ('Moon white', '#e6f0ff')]
DIAL, BEZEL, METAL, MIN, INK = (cfg('tone', i) for i in range(5))
LUME = cfg('lume')
R = 203  # dial edge


# ---------- dial: light at the surface, black at the bottom ----------
r = cv.r
depth = smooth(215, -235, cv.y + 0.18 * cv.x)
tex = lum_noise(cv, 1.3, 4, 2)
lum = 0.015 + 0.62 * depth ** 2.1 * (1 - 0.35 * smooth(60, 210, r))
lum = lum * (1 + 0.075 * tex)
lum *= 1 - 0.75 * np.exp(-(np.clip(R - r, 0, None) / 7.0))  # the dial sinks under the rehaut
dial = f.art('dial', finish(lumi(cv, lum, r - R - 2), tonemap=False), cv)


# ---------- water light ----------
def ripple(n, cells, seed):
    """A seamless tile: light gathers on the borders between wobbling cells, like sun through small waves."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[:n, :n] / n * cells
    k = 2 * np.pi / cells
    wx = xx + 0.22 * np.sin(k * 2 * yy + 1) + 0.12 * np.sin(k * 3 * xx + 2)
    wy = yy + 0.22 * np.sin(k * 2 * xx + 0.4) + 0.12 * np.sin(k * 3 * yy + 4)
    p = rng.random((cells, cells, 2))
    d1, d2 = np.full((n, n), 9.0), np.full((n, n), 9.0)
    cx, cy = np.floor(wx).astype(int), np.floor(wy).astype(int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            q = p[(cy + dy) % cells, (cx + dx) % cells]
            d = np.hypot(cx + dx + q[..., 0] - wx, cy + dy + q[..., 1] - wy)
            d2 = np.where(d < d1, d1, np.minimum(d2, d))
            d1 = np.minimum(d1, d)
    e = d2 - d1
    return np.clip(np.exp(-e / 0.06) * 0.75 + np.exp(-e / 0.25) * 0.30, 0, 1).astype(np.float32)


for i, (cells, seed) in enumerate(((7, 3), (9, 11))):
    c = cv2.GaussianBlur(ripple(420, cells, seed), (0, 0), 1.0)
    im = np.dstack([np.full((420, 420, 3), 255, np.float32), c * 255]).astype(np.uint8)
    f.art(f'water_{i}', Image.fromarray(im, 'RGBA'), trim=False)
m = np.zeros(cv.shape + (4,), np.float32)
m[..., :3] = 1
m[..., 3] = depth ** 2.4 * smooth(R, R - 26, r)
wmask = f.art('water_mask', finish(m, tonemap=False), cv, trim=False)

# ---------- bezel: glossy ceramic, engraved and filled with platinum ----------
bz = ring(cv.x, cv.y, 222.5, 31)
h = bevel(bz, 3.2, 0.55, 'round')
b = metal(cv, bz, 'white', h=h, gain=0.42)
b[..., :3] = b[..., :3] * 0.75 + 0.07
gloss = np.exp(-((cv.th - math.radians(-36) + np.pi) % (2 * np.pi) - np.pi) ** 2 / 0.13) + 0.6 * np.exp(-((cv.th - math.radians(148) + np.pi) % (2 * np.pi) - np.pi) ** 2 / 0.09)
bezel = f.art('bezel', finish(b), cv)
g = cv.blank()
g[..., :3] = 1
g[..., 3] = np.clip(gloss * 0.40 * (0.45 + 0.55 * smooth(236, 214, r)), 0, 1) * cv.aa(bz + 1.2)
gloss = f.art('gloss', finish(g, tonemap=False), cv)
teeth = metal(cv, r - 240, 'white', h=2.2 * np.cos(cv.th * 120) * smooth(236, 239, r), gain=0.75)
teeth[..., 3] *= cv.aa(236.8 - r)
over(teeth, lumi(cv, 0.9 * np.clip(np.cos(cv.th + 0.6), 0.12, 1), ring(cv.x, cv.y, R + 1.5, 3.4)))
steel = f.art('steel', finish(teeth), cv)

eng = np.zeros(cv.shape, np.float32)  # engraving coverage
for i in range(60):
    if i == 0:
        continue
    if i % 10 == 0:
        v = cv.around(i * 6, 221.5, 26)
        flip = 180 if 15 < i < 45 else 0
        eng[v.sl] = np.maximum(eng[v.sl], inscribe(v, str(i), BOLD, 25, 221.5 * math.sin(math.radians(i * 6)), -221.5 * math.cos(math.radians(i * 6)), 0.6, i * 6 + flip))
    elif i % 5 == 0 or i < 15:
        v = cv.around(i * 6, 221.5, 14)
        xr, yr = rot(v.x, v.y, i * 6)
        q = box(xr, yr, 5.6, 17, 0, -221.5, 1) if i % 5 == 0 else box(xr, yr, 1.9, 10, 0, -221.5, 0.6)
        eng[v.sl] = np.maximum(eng[v.sl], v.aa(q))
e = cv.blank()
e[..., :3] = (0.62 + 0.30 * smooth(200, -200, cv.y + cv.x))[..., None]
e[..., 3] = eng
sh = cv.blank()
sh[..., 3] = np.clip(cv2.GaussianBlur(eng, (0, 0), 1.0 * cv.ss) * 0.7, 0, 1)
engr = f.art('engraving', finish(over(sh, e)), cv)

# ---------- printing ----------
pr = cv.blank()
for i in range(60):
    v = cv.around(i * 6, 194, 9)
    xr, yr = rot(v.x, v.y, i * 6)
    over(pr[v.sl], fill(v, box(xr, yr, 2.6 if i % 5 == 0 else 1.3, 9 if i % 5 == 0 else 7, 0, -194.5), '#ffffff', 0.95 if i % 5 == 0 else 0.70))
v = cv.sub(-80, -108, 80, -60)
over(pr[v.sl], mask_fill(v, inscribe(v, 'DIALED', BOLD, 19, 0, -88, 2.6), '#ffffff', 0.95))
over(pr[v.sl], mask_fill(v, inscribe(v, 'ABYSS', SANS, 12, 0, -70, 3.2), '#ffffff', 0.80))
prints = f.art('print', finish(pr, tonemap=False), cv)

# ---------- markers: a steel cup, filled with lume ----------
RM = 164
shapes = {}
for i in range(12):
    if i == 3:
        continue  # the window lives here
    if i == 0:
        shapes[i] = lambda x, y: poly(x, y, [(-17, -RM - 17), (17, -RM - 17), (0, -RM + 21)]) - 1.5
    elif i in (6, 9):
        shapes[i] = lambda x, y: box(x, y, 15, 38, 0, -RM - 1, 2)
    else:
        shapes[i] = lambda x, y: circle(x, y, 13, 0, -RM)
marks, lum_all = cv.blank(), np.full(cv.shape, 99.0, np.float32)
lday = cv.blank()
for i, fn in shapes.items():
    v = cv.around(i * 30, RM, 46)
    xr, yr = rot(v.x, v.y, i * 30)
    sd = fn(xr, yr)
    over(marks[v.sl], shadow(v, sd - 2.8, 1.5, 3.0, 2.6, 0.7))
    over(marks[v.sl], metal(v, sd - 2.8, 'white', 2.8, 1.0, 'round', gain=1.2))
    over(marks[v.sl], fill(v, sd, '#1b1c1f'))
    dome = 0.86 - 0.30 * np.exp(-np.clip(-sd, 0, None) / 1.8) - 0.0050 * ((v.x - v.x.mean()) + 1.3 * (v.y - v.y.mean())) + 0.012 * lum_noise(v, 1.6, 8 + i)
    over(lday[v.sl], lumi(v, dome, sd + 0.3))
    lum_all[v.sl] = np.minimum(lum_all[v.sl], sd + 0.6)
v = cv.around(0, 222, 20)  # the pearl on the bezel
pearl = circle(v.x, v.y, 7.6, 0, -222)
over(marks[v.sl], metal(v, pearl - 2, 'white', 2.2, 0.9, 'round', gain=1.1))
over(lday[v.sl], lumi(v, 0.95 - 0.35 * np.exp(-np.clip(-pearl, 0, None) / 1.6), pearl))
lum_all[v.sl] = np.minimum(lum_all[v.sl], pearl)
marksS = f.art('marks', finish(marks), cv)
ldayS = f.art('lume_day', finish(lday, tonemap=False), cv)
glowS = glow_art(f, 'lume_glow', cv, lum_all)

# ---------- window at three ----------
v = cv.sub(120, -30, 206, 30)
wsd = box(v.x, v.y, 46, 32, 159, 0, 2.5)
win = f.art('window', finish(window(v, wsd, '#101216', 2.6)), v)

# ---------- hands ----------
HOUR = lambda x, y: union(poly(x, y, [(0, -112), (15, -84), (6.2, -84), (6.2, 26), (-6.2, 26), (-6.2, -84), (-15, -84)]) - 1.0, circle(x, y, 12.5))
hourL = lambda x, y: np.minimum(poly(x, y, [(0, -106), (10.6, -87), (-10.6, -87)]), box(x, y, 6.6, 54, 0, -51, 1))
MINU = lambda x, y: union(poly(x, y, [(0, -182), (9.0, -164), (7.0, -30), (5.6, -12), (5.6, 30), (-5.6, 30), (-5.6, -12), (-7.0, -30), (-9.0, -164)]) - 0.8, circle(x, y, 11))
minL = lambda x, y: poly(x, y, [(0, -175), (5.4, -162), (3.8, -44), (-3.8, -44), (-5.4, -162)])
hour = hand(f, 'hour', HOUR, 112, 32, 28, lume=hourL, blur=3.6, depth=0.7)
minute = hand(f, 'minute', MINU, 184, 20, 32, lume=minL, blur=3.8, depth=0.7)
SEC = lambda x, y: union(capsule(x, y, 0, 52, 0, -188, 1.0), circle(x, y, 8.4, 0, -128), circle(x, y, 7), box(x, y, 6, 18, 0, 46, 2))
v = cv_sub(12, 196, 62)
secs = art(f, 'sec', v, metal(v, SEC(v.x, v.y), 'white', 1.3, 0.8, 'round', gain=1.1), lumi(v, 0.93 - 0.3 * np.exp(-np.clip(5.9 - np.hypot(v.x, v.y + 128), 0, None)), circle(v.x, v.y, 5.9, 0, -128)))
vb = cv_sub(26, 208, 76)
secsh = art(f, 'sec_shadow', vb, shadow(vb, SEC(vb.x, vb.y), 0, 0, 2.8, 0.5), tone=False)
capS = cap(f, 'cap', 6.2, 2.2)

# ---------- settings ----------
f.colors('tone', 'Water', [(n, argbs(*c)) for n, *c in TONES])
f.colors('lume', 'Lume', [(n, argbs(c)) for n, c in LUMES])
f.toggle('water', 'Water light')
f.toggle('night', 'Glow after dark')

# ---------- scene ----------
drift = lambda res, sx, sy, k: group(res + 'G', transform('x', f'{TILT} * {k}'), image(res, 30, 30, 420, 420, glide('x', f'30 + {sx} * sin(rad({NEXT} * 6))'),
                                                                                    glide('y', f'20 + {sy} * cos(rad({NEXT} * 6))'), tintColor=INK, alpha=105))
dark = '([HOUR_0_23] &gt;= 20 || [HOUR_0_23] &lt; 6)'
hs, hh = lit_hand('hour', HOUR_DEG, hour, (2, 4))
ms, mh = lit_hand('minute', MIN_DEG, minute, (3, 6))
glows = lambda n: [sprite(glowS), spin(f'hourGlow{n}', HOUR_DEG, sprite(hour['glow'])), spin(f'minuteGlow{n}', MIN_DEG, sprite(minute['glow']))]
scene = [
    group('dial', fade(1.0), sprite(dial, tintColor=DIAL)),
    Face.when('water', group('water', fade(0.6), group('waterIn', sprite(wmask, renderMode='MASK'), drift('water_0', 16, 9, 0.35), drift('water_1', -13, 12, 0.6)))),
    group('printG', fade(0.8), sprite(prints, tintColor=INK)),
    group('bezelG', fade(1.0), sprite(bezel, tintColor=BEZEL), sprite(steel, tintColor=METAL),
          spin('glossTurn', f'{TILT} * 1.1', sprite(gloss, blendMode='SCREEN')), sprite(engr, tintColor=INK)),
    group('marksG', fade(0.8), sprite(marksS, tintColor=METAL), sprite(ldayS, tintColor='#fff1f6e6'), sprite(win, tintColor=METAL)),
    f.slot(1, 'Window', 376, 224, 46, 32, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY',
           [day_text(46, 32, 'sairasemicondensed_700', 25, '#fff4f6f8', weekday=False), short_text(46, 32, 'sairasemicondensed_700', 24, '#fff4f6f8', title=False, icon=0.4)], ambient('alpha', 0),
           bounds='<BoundingBox x="0" y="0" width="46" height="32"/>', isCustomizable='TRUE'),
    f.slot(2, 'Above six', 196, 298, 88, 54, ['SHORT_TEXT', 'EMPTY'], 'WATCH_BATTERY', 'SHORT_TEXT',
           [short_text(88, 54, 'sairasemicondensed_600', 23, INK, title=True)], ambient('alpha', 0), isCustomizable='TRUE'),
    group('shadowsG', fade(0.5), hs, ms),
    group('handsG', fade(0.8), group('hourTint', hh, tintColor=METAL), spin('hourLume', HOUR_DEG, sprite(hour['lume'], tintColor='#fff1f6e6')),
          group('minuteTint', mh, tintColor=MIN), spin('minuteLume', MIN_DEG, sprite(minute['lume'], tintColor='#fff1f6e6'))),
    Face.when('night', group('nightGlow', transform('alpha', f'{dark} ? 200 : 0'), group('nightIn', fade(0.3), *glows('N'), tintColor=LUME))),
    group('secondsG', fade(0.4), sweep(secsh, 4, 8), sweep(secs, tintColor=METAL), sprite(capS, tintColor=METAL)),
    group('lumeG', awake(1.0), *glows('A'), tintColor=LUME, alpha=0),
]
f.write('\n'.join(scene), tone=0)
