"""LUCENT · HORIZON: a living sky. Its colours follow the real hour, all day, without a single jump.

The sky is four grey shapes. Twenty-five pairs of colours, one for each hour, are blended by the watch itself.
The sun and tonight's moon cross the sky. The hills move apart when the wrist tilts. Rain and snow fall when they fall outside.
"""
from PIL import Image

import moon
from parts import *

f = Face('Lucent', 'Horizon', 'Horizon', 'A living sky that follows your real day.')
f.clock = 'DIGITAL'
cv = Canvas()
NUM, SMALL = 'jost_300', 'jost_500'
HZ = 292  # the horizon, from the top

ZEN = ['#040817', '#04081a', '#050a1e', '#070d28', '#0d1638', '#1c2a5c', '#31508f', '#3f74bd', '#4289d8', '#3a8ae2', '#3286e0', '#2c80de', '#2a7cdc',
       '#2d7ddb', '#3480d8', '#3d7fce', '#4a78bd', '#4c62a6', '#3c417f', '#252a5c', '#141c44', '#0b1432', '#070d26', '#050a1d', '#040817']
HOR = ['#0f1a38', '#0f1a38', '#101c3c', '#14203f', '#27305a', '#8a5a7c', '#ff9d73', '#ffd3a6', '#d8ebf6', '#c9e7fb', '#c0e4fc', '#bce2fc', '#bbe1fc',
       '#bfe2fb', '#c9e4f7', '#dfe6e6', '#f6dcb4', '#ffbf7e', '#ff8357', '#c2557a', '#563a74', '#26295a', '#162046', '#111b3b', '#0f1a38']


def mixc(*parts):
    """Blend colours: (colour, weight) pairs, weights need not add up to one (that darkens)."""
    c = sum(hexrgb(h) * w for h, w in parts)
    return '#ff' + ''.join(f'{int(round(min(1, max(0, k)) * 255)):02x}' for k in c)


DAYPART = '[SECONDS_IN_DAY] / 86400'
hourly = lambda cols: transform('tintColor', f"extractColorFromColors({' '.join(cols)}, true, {DAYPART})")
glowk = [0.55 if h in (5, 6, 7, 17, 18, 19) else 0.0 for h in range(25)]
RIDGE = [
    [mixc((HOR[h], 0.62), (ZEN[h], 0.28)) for h in range(25)],
    [mixc((HOR[h], 0.36), (ZEN[h], 0.36)) for h in range(25)],
    [mixc((HOR[h], 0.16), (ZEN[h], 0.30)) for h in range(25)],
    [mixc((HOR[h], 0.045), (ZEN[h], 0.13)) for h in range(25)],
]
CLOUD = [mixc((HOR[h], 0.80), ('#ffffff', 0.25 if 6 <= h <= 18 else 0.02)) for h in range(25)]

# ---------- sky ----------
W = cv.blank()
W[..., :3] = 1
band = W.copy()
band[..., 3] = smooth(-250, HZ - 240 + 24, cv.y) ** 1.9
band = f.art('sky_low', finish(band, tonemap=False), cv, webp=95)
flat = f.art('sky_flat', Image.new('RGBA', (48, 48), (255, 255, 255, 255)), trim=False)
v = cv.sub(-170, -170, 170, 170)
r = np.hypot(v.x, v.y)
t = v.blank()
t[..., :3] = 1
t[..., 3] = np.clip(0.75 * np.exp(-r / 26) + 0.42 * np.exp(-(r / 74) ** 1.3), 0, 1) * smooth(168, 90, r)
halo = f.art('sun_halo', finish(t, tonemap=False), v)
v = cv.sub(-24, -24, 24, 24)
t = v.blank()
t[..., :3] = 1
t[..., 3] = np.clip(v.aa(circle(v.x, v.y, 17), 1.5) + 0.35 * np.exp(-np.clip(np.hypot(v.x, v.y) - 17, 0, None) / 3), 0, 1)
sun = f.art('sun', finish(t, tonemap=False), v)
g_ = np.random.default_rng(12)
m = np.zeros(cv.shape, np.float32)
for k in range(420):
    x_, y_ = g_.uniform(-236, 236), -238 + 270 * g_.random() ** 1.15
    s_, b_ = 0.30 + 0.55 * g_.random() ** 5, 0.25 + 0.75 * g_.random() ** 2
    w_ = cv.sub(x_ - 5, y_ - 5, x_ + 5, y_ + 5)
    m[w_.sl] = np.maximum(m[w_.sl], b_ * np.exp(-(np.hypot(w_.x - x_, w_.y - y_) / s_) ** 2))
milky = np.exp(-((cv.x * 0.5 + cv.y + 110) / 46) ** 2) * np.clip(0.5 + 0.35 * lum_noise(cv, 26, 3, 6), 0, 1.4) * 0.20
t = W.copy()
t[..., 3] = np.clip(m + milky, 0, 1) * smooth(HZ - 240, HZ - 300, cv.y)
stars = f.art('stars', finish(t, tonemap=False), cv)
MD = 50
def only_light(im):
    """The dark side of a real moon is never darker than the sky. (A blend mode in a group does not reach the sky, so the picture does it.)"""
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255
    rgb = a[..., :3] * a[..., 3:]
    rgb *= 0.30 + 0.70 * smooth(0.24, 0.50, rgb.max(-1))[..., None]  # only a breath of light on the dark side
    k = np.clip(rgb.max(-1) * 1.6 - 0.04, 0.02, 1) * (a[..., 3] > 0)
    out = np.dstack([np.clip(rgb / np.maximum(k, 0.02)[..., None], 0, 1), k])
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')


moons = [f.art(f'moon_{i:02d}', im, x=240 - MD // 2, y=240 - MD // 2, trim=False, webp=92) for i, im in enumerate(map(only_light, moon.moons(MD)))]


# ---------- clouds ----------
def clouds(key, seed, cover, y0, y1, wide=720, high=150):
    c = Canvas(wide, 1.0)
    c = c.sub(-wide / 2, 0, wide / 2, high)
    big = lum_noise(c, 74, seed, 7)
    st = cv2.resize(big, None, fx=1, fy=0.55, interpolation=cv2.INTER_AREA)
    st = cv2.resize(st, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_CUBIC)
    yy = np.linspace(0, 1, c.shape[0])[:, None]
    dens = smooth(cover, cover + 1.5, st) * smooth(0, 0.35, yy) * smooth(1, 0.6, yy)
    xx = np.linspace(0, 1, c.shape[1])[None]
    dens *= smooth(0, 0.08, xx) * smooth(1, 0.92, xx)
    lift = np.clip(0.80 + 0.5 * (dens - cv2.GaussianBlur(np.roll(dens, 7, 0), (0, 0), 5)), 0.5, 1)
    im = np.dstack([np.repeat(lift[..., None], 3, 2), dens * 0.85]).astype(np.float32)
    im = np.clip(im * 255, 0, 255).astype(np.uint8)
    return f.art(key, Image.fromarray(im, 'RGBA'), x=240 - wide // 2, y=y0, trim=False, webp=88)


cl = [clouds('cloud_0', 5, 0.35, 70, 0), clouds('cloud_1', 11, 0.10, 150, 0)]


# ---------- hills ----------
def ridge(key, seed, base, amp, rough, trees=0, top_light=0.0):
    wide = 600
    c = Canvas(wide, 3).sub(-wide / 2, -200, wide / 2, 260)
    g = np.random.default_rng(seed)
    xs = c.x[0]
    y = np.zeros_like(xs)
    k, am = 1.0, 1.0
    for o in range(8):
        ph, fr = g.uniform(0, 6.28), g.uniform(0.8, 1.2)
        s_ = np.sin(xs / wide * 6.283 * k * 1.7 * fr + ph)
        y += am * ((1 - np.abs(s_)) * 2 - 1 if o < 6 and rough > 0.5 else s_)
        k *= 1.95
        am *= 0.36 + 0.14 * rough
    y = base - 240 - amp * y
    h = bare = c.y - y[None]
    if trees:
        for j in range(trees):
            tx = g.uniform(-290, 290)
            hh = g.uniform(10, 24)
            by = float(np.interp(tx, xs, y)) + 3
            u = (by - c.y) / hh
            w = hh * 0.20 * (1 - u) * (0.72 + 0.28 * ((u * 5.5) % 1 < 0.55))
            tree = np.where((u > 0) & (u < 1), w - np.abs(c.x - tx), -9)
            h = np.maximum(h, tree)
    a_ = c.aa(-h)
    t = c.blank()
    mist = 1 - 0.30 * np.exp(-np.clip(h, 0, None) / 60)  # valleys fill with haze, so ridges stand out
    t[..., :3] = (0.70 + 0.30 * np.exp(-np.clip(h, 0, None) / 38))[..., None]
    t[..., 3] = a_
    spr = f.art(key, finish(t, tonemap=False, size=(c.shape[1] // 3, c.shape[0] // 3)), c, trim=False, webp=92)
    ln = c.blank()
    ln[..., :3] = 1
    ln[..., 3] = c.aa(np.abs(bare) - 0.6)
    return spr, (f.art(key + '_line', finish(ln, tonemap=False, size=(c.shape[1] // 3, c.shape[0] // 3)), c) if key in ('hill_1', 'hill_3') else None)


hills = [ridge('hill_0', 4, 246, 26, 1.0), ridge('hill_1', 21, 268, 24, 0.9), ridge('hill_2', 8, 292, 15, 0.6, 0), ridge('hill_3', 15, 318, 10, 0.3, 60)]

# ---------- weather ----------
v = cv.sub(-240, -240, 240, 240)


def drops(key, n, seed, snow):
    g = np.random.default_rng(seed)
    m = np.zeros((480, 480), np.float32)
    im = Image.new('L', (480 * 3, 480 * 3), 0)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x_, y_, z_ = g.uniform(0, 1440), g.uniform(0, 1440), g.uniform(0.4, 1)
        for ox in (0,):
            for oy in (-1440, 0, 1440):
                if snow:
                    q = 5.5 * z_
                    d.ellipse([x_ - q, y_ + oy - q, x_ + q, y_ + oy + q], fill=int(230 * z_))
                else:
                    d.line([x_, y_ + oy, x_ - 13 * z_, y_ + oy + 62 * z_], fill=int(150 * z_), width=3)
    m = np.asarray(im.resize((480, 480), Image.BOX), np.float32)
    return f.art(key, Image.fromarray(np.dstack([np.full((480, 480, 3), 255, np.float32), m]).astype(np.uint8), 'RGBA'), trim=False)


rain, snow = drops('rain', 90, 1, False), drops('snow', 90, 2, True)

# ---------- settings ----------
f.colors('ink', 'Time colour', [('White', ['#ffffffff']), ('Sun', ['#ffffd9a0']), ('Rose', ['#ffffc4c4']), ('Mint', ['#ffc4ffe4']), ('Sky', ['#ffc4e2ff'])])
f.toggle('weather', 'Real weather')
f.toggle('parallax', 'Hills follow the wrist')
INK = cfg('ink')

# ---------- scene ----------
HR = '([SECONDS_IN_DAY] / 3600)'
sx = f'240 - 178 * cos(rad(({HR} - 6) * 15))'
sy = f'{HZ - 20} - 214 * sin(rad(({HR} - 6) * 15))'
mx_ = f'240 - 178 * cos(rad(({HR} + ({HR} &lt; 12 ? 6 : -18)) * 15))'
my_ = f'{HZ - 26} - 200 * sin(rad(({HR} + ({HR} &lt; 12 ? 6 : -18)) * 15))'
night = f'clamp(({HR} &lt; 12 ? 6.1 - {HR} : {HR} - 18.4) * 170, 0, 255)'
dayl = f'clamp(({HR} &lt; 12 ? {HR} - 5.2 : 19.0 - {HR}) * 300, 0, 255)'
SUNC = [mixc(('#fff4d8', 1)) if 8 <= h <= 15 else mixc(('#ffd08a', 1)) if h in (7, 16) else mixc(('#ff9c62', 1)) for h in range(25)]
at = lambda spr, X, Y, *kids, **kw: image(spr['res'], 0, 0, spr['w'], spr['h'], transform('x', f'{X} - {spr["w"] / 2}'), transform('y', f'{Y} - {spr["h"] / 2}'), *kids, **kw)
WC = '[WEATHER.CONDITION]'
isin = lambda *n: '([WEATHER.IS_AVAILABLE] &amp;&amp; (' + ' || '.join(f'{WC} == {k}' for k in n) + '))'
wet, white, grey = isin(4, 6, 9, 10, 12), isin(5, 7, 11), isin(2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13)
slide = lambda i, k: transform('x', f'{hills[i][0]["x"]} + clamp({TILT} * {k}, -56, 56)')


def hill(i, k):
    s_ = hills[i][0]
    still = sprite(s_, hourly(RIDGE[i]))
    return Face.when('parallax', image(s_['res'], s_['x'], s_['y'], s_['w'], s_['h'], slide(i, k), hourly(RIDGE[i])), still)


cloud = lambda i, sp, a0, a1: image(cl[i]['res'], cl[i]['x'], cl[i]['y'], cl[i]['w'], cl[i]['h'], transform('x', f'{cl[i]["x"]} + {sp} * sin(rad([MINUTE_SECOND] * 6)) + {TILT} * {0.12 + 0.1 * i}'),
                                    transform('alpha', f'{grey} ? {a1} : {a0}'), hourly(CLOUD))


def fall(spr, secs):
    """Three sheets, one under the other, secs seconds each. A sheet goes back to the top out of sight."""
    step = lambda k: f'(({NEXT} + {secs * k}) % {3 * secs})'
    return [image(spr['res'], 0, 0, 480, 480, glide('y', f'-480 + {480 // secs} * {step(k)}'), transform('alpha', f'{step(k)} == 0 ? 0 : 255')) for k in range(3)]


TIME = template('%d:%s', '[IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12]', '[MINUTE_Z]')
scene = [
    group('sky', fade(1.0),
          image('sky_flat', 0, 0, 480, 480, hourly(['#ff' + c[1:] for c in ZEN])),
          sprite(stars, transform('alpha', night)),
          sprite(band, hourly(['#ff' + c[1:] for c in HOR])),
          group('sunG', transform('alpha', dayl), at(halo, sx, sy, hourly(SUNC)), at(sun, sx, sy, hourly([mixc((c, 0.6), ('#ffffff', 0.45)) for c in ('#' + k[3:] for k in SUNC)]))),
          group('moonG', transform('alpha', night), group('moonAt', transform('x', f'{mx_} - 240'), transform('y', f'{my_} - 240'), moon.tonight(moons))),
          cloud(0, 60, 120, 235), cloud(1, -46, 150, 255),
          hill(0, 0.10), hill(1, 0.22), hill(2, 0.40)),
    Face.when('weather', group('weatherG', fade(0.5), cond(wet, group('rainG', *fall(rain, 1)), cond(white, group('snowG', *fall(snow, 10)), None, 'white'), 'wet'))),
    group('front', fade(1.0), hill(3, 0.72)),
    group('time', text(40, 318, 400, 96, TIME, NUM, 94, INK)),
    group('dateG', ambient('alpha', 0, 0.6), text(120, 408, 240, 26, tag('Upper', '', template('%s %d', '[DAY_OF_WEEK_F]', '[DAY]')), SMALL, 17, INK, spacing=0.10, fit=1, alpha=215)),
    Face.when('weather', group('tempG', fade(0.5), cond('[WEATHER.IS_AVAILABLE]', text(190, 436, 100, 26, template('%d°', '[WEATHER.TEMPERATURE]'), SMALL, 19, INK, alpha=230)))),
    f.slot(1, 'In the sky', 180, 34, 120, 56, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [short_text(120, 56, SMALL, 24, INK)], ambient('alpha', 0),
           bounds='<BoundingBox x="0" y="0" width="120" height="56"/>', isCustomizable='TRUE'),
    group('rest', awake(1.0, 0, 200), sprite(hills[1][1], alpha=95), sprite(hills[3][1], alpha=170),
          group('orbDay', transform('alpha', dayl), at(sun, sx, sy, tintColor='#ffffd9a0', alpha=170)),
          group('orbNight', transform('alpha', night), group('moonAt2', transform('x', f'{mx_} - 240'), transform('y', f'{my_} - 240'), moon.tonight(moons, alpha=170))), alpha=0),
]
f.write('\n'.join(scene), preview_time='17:28:36')
