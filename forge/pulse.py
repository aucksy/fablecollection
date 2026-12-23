"""LUCENT · PULSE: a ball of living glass that beats with your own heart.

Two sheets of silk light turn against each other inside the glass. The watch reads the heart and sets the beat;
the colour follows the effort, from a calm blue to a hot red. Two thin arcs hold the day: steps and battery.
"""
from parts import *

f = Face('Lucent', 'Pulse', 'Pulse', 'A light that beats with your own heart.')
f.clock = 'DIGITAL'
cv = Canvas()
NUM, SMALL = 'spacegrotesk_500', 'archivo_600'
R = 158  # the ball
LOOKS = [  # name, deep, first silk, second silk, rim, ink for small text
    ('Ocean', '#0b2a6e', '#22b8ff', '#7a5cff', '#9fe0ff', '#cfeaff'),
    ('Aurora', '#0a4a3c', '#2dffa8', '#3a8dff', '#b8ffe0', '#d2ffec'),
    ('Ember', '#5a1405', '#ff8a2a', '#ff2d6a', '#ffd2a0', '#ffe4cc'),
    ('Orchid', '#3a0f5e', '#ff5ad0', '#7a6bff', '#ffc8f2', '#fbdcff'),
    ('Pearl', '#20242b', '#a89f92', '#71829a', '#e4e6ea', '#f1f2f4'),
]
DEEP, SILK1, SILK2, RIM, SOFT = (cfg('look', i) for i in range(5))

# ---------- the heart ----------
BPM = '([HEART_RATE] &gt; 30 ? [HEART_RATE] : 60)'  # no reading yet: a calm breath
S = '[SECOND_MILLISECOND]'
P1 = f'fract({S} * {BPM} / 60)'
P2 = f'fract({S} * {BPM} / 60 + 0.70)'
thump = lambda p, k: f'({k} * {p} * exp(1 - {k} * {p}))'
BEAT = f'({thump(P1, 13)} + 0.55 * {thump(P2, 15)})'  # lub, dub

# ---------- light ----------
q = cv.sub(-R - 6, -R - 6, R + 6, R + 6)
x, y = q.x / R, q.y / R
rr = np.hypot(x, y)
z = np.sqrt(np.clip(1 - rr * rr, 0, 1))
ball = q.aa(q.r - R)


def silk(seed, bands, sharp):
    """Folded light: a warped field, read as thin bright creases."""
    W_ = cv.shape[1]
    n = lambda s, sc: cv2.GaussianBlur(lum_noise(q, sc, s, 1), (0, 0), 14 * q.ss)
    wx, wy = n(seed, 120), n(seed + 1, 120)
    k = 0.62 + 0.38 * (1 - z)  # the glass bends it near the edge
    fx = x / k * 1.1 + wx * 0.42
    fy = y / k * 1.1 + wy * 0.42
    field = np.sin(fx * 2.1 + 1.3 * np.sin(fy * 1.7 + seed)) + 0.8 * np.cos(fy * 2.3 + 1.1 * np.sin(fx * 1.9 + seed * 2))
    crease = (1 - np.abs(np.sin(field * bands))) ** sharp
    veil = 0.5 + 0.5 * np.sin(field * bands * 0.5 + 0.6)
    lum = 0.95 * crease + 0.42 * veil ** 2
    return np.clip(lum * smooth(1.0, 0.62, rr), 0, 1)


def light(m):
    t = q.blank()
    t[..., :3] = 1
    t[..., 3] = np.clip(m, 0, 1)
    return t


s1 = f.art('silk_a', finish(light(silk(3, 1.5, 5)), tonemap=False), q)
s2 = f.art('silk_b', finish(light(silk(11, 1.15, 7) * 0.9), tonemap=False), q)
core = f.art('core', finish(light(ball * (0.10 + 0.75 * np.clip(y * 0.55 + 0.45, 0, 1) ** 1.6 * (0.35 + 0.65 * rr))), tonemap=False), q)
fres = np.clip(rr, 0, 1) ** 9
rim = f.art('rim', finish(light(ball * (fres * (0.35 + 0.65 * smooth(-0.9, 0.9, y * 0.8 - x * 0.35)) + 0.55 * np.clip(rr, 0, 1) ** 26)), tonemap=False), q)
gl = np.exp(-(((x + 0.34) * 0.82 + (y + 0.66) * 0.55) ** 2 / 0.075 + (-(x + 0.34) * 0.55 + (y + 0.66) * 0.82) ** 2 / 0.010)) * 0.75
gl += 0.35 * np.exp(-((x - 0.45) ** 2 / 0.012 + (y - 0.72) ** 2 / 0.004))
gloss = f.art('gloss', finish(light(gl * ball), tonemap=False), q)
veil = cv.sub(-150, -52, 150, 54)
t = veil.blank()
t[..., 3] = 0.50 * np.exp(-np.clip(box(veil.x, veil.y, 200, 40, 0, 0, 14), 0, None) / 13) * smooth(52, 32, np.abs(veil.y)) * smooth(150, 118, np.abs(veil.x))
shade = f.art('shade', finish(t, tonemap=False), veil)  # keeps the time easy to read
h_ = cv.blank()
h_[..., :3] = 1
h_[..., 3] = np.exp(-np.clip(cv.r - R + 6, 0, None) / 20) * 0.62 * smooth(239, 196, cv.r)
halo = f.art('halo', finish(h_, tonemap=False), cv, webp=90)
q2 = cv.sub(-R - 4, -R - 4, R + 4, R + 4)
ringA = f.art('ring_aod', finish(fill(q2, np.abs(q2.r - R + 1.2) - 0.8, '#ffffff', 0.35 + 0.65 * smooth(-R, R, q2.y - 0.4 * q2.x)), tonemap=False), q2)

# ---------- small signs ----------
w = cv.sub(-10, -10, 10, 10)
hx, hy = np.abs(w.x), w.y + 1
heart_sd = np.where(hx + hy > 0, 0, 0)
lobes = union(circle(np.abs(w.x), w.y, 4.1, 3.5, -2.4), poly(w.x, w.y, [(-7.2, -0.6), (0, -3.0), (7.2, -0.6), (0, 7.6)]))
heart = art(f, 'ic_heart', w, fill(w, lobes, '#ffffff'), tone=False)
bat = poly(w.x, w.y, [(2.6, -8.6), (-5.4, 1.4), (-0.6, 1.4), (-2.6, 8.6), (5.4, -1.8), (0.6, -1.8)]) - 0.4
batS = art(f, 'ic_battery', w, fill(w, bat, '#ffffff'), tone=False)


def foot(q_, X, Y, m):
    a_, b_ = rot(q_.x - X, q_.y - Y, 10 * m)
    return union(circle(a_ / 0.72, b_, 3.9, 0, -2.6) * 0.8, capsule(a_, b_, 0, -1, 0.3 * m, 2.6, 1.9), circle(a_, b_, 2.0, 0.3 * m, 5.6))


stepS = art(f, 'ic_steps', w, fill(w, union(foot(w, -4.1, 2, -1), foot(w, 4.1, -2.4, 1)), '#ffffff'), tone=False)

# ---------- settings ----------
f.toggle('effort', 'Colour follows your heart')
f.colors('look', 'Colours', [(n, argbs(*c)) for n, *c in LOOKS])

# ---------- the ball, twice: coloured by the heart, or by choice ----------
EFF = f'clamp(({BPM} - 50) / 110, 0, 1)'
ZONES = dict(deep=['#0b2a6e', '#0a4a5e', '#0a5a34', '#5e3a04', '#6a0c14'], a=['#22b8ff', '#1fe0e0', '#5dff7a', '#ffb52e', '#ff4a2a'],
             b=['#7a5cff', '#3a8dff', '#18c8b0', '#ff6a2a', '#ff2d7a'], rim=['#9fe0ff', '#b4fff4', '#d8ffc8', '#ffe6a8', '#ffc4b0'])
heat = lambda k: transform('tintColor', f"extractColorFromColors({' '.join('#ff' + c[1:] for c in ZONES[k])}, true, {EFF})")


def orb(deep, a_, b_, rim_):
    """Each colour is either a fixed tint or a Transform that lives inside the image."""
    def lay(spr, col, *kids, **kw):
        return sprite(spr, *([col] if col.startswith('<') else []), *kids, **({} if col.startswith('<') else dict(tintColor=col)), **kw)
    grow = lambda k: [transform('scaleX', f'1 + {k} * {BEAT}'), transform('scaleY', f'1 + {k} * {BEAT}')]
    mid = dict(pivotX=0.5, pivotY=0.5)
    out = lambda s: ambient('alpha', 0, s)
    turn_ = lambda n, spr, col, secs, sgn: group(n, transform('angle', f'{sgn}{S} * {360 / secs:g}'), lay(spr, col, blendMode='SCREEN'), **mid)
    return group('orb', *[
        group('haloG', *grow(0.07), out(0.8), lay(halo, a_, transform('alpha', f'clamp(105 + 150 * {BEAT}, 0, 255)')), **mid),
        group('ballG', *grow(0.028), out(0.6), lay(core, deep), turn_('silkA', s1, a_, 60, ''), turn_('silkB', s2, b_, 30, '-'),
              lay(core, a_, transform('alpha', f'clamp(150 * {BEAT}, 0, 160)'), blendMode='SCREEN'), lay(rim, rim_, blendMode='SCREEN'), **mid),
        spin('glossTurn', f'{TILT} * 0.35', sprite(gloss, alpha=210), out(0.4)),
    ])


# ---------- the day, as two arcs ----------
RA = 222
C = '[COMPLICATION.RANGED_VALUE_%s]'
val = f'clamp(({C % "VALUE"} - {C % "MIN"}) / ({C % "MAX"} - {C % "MIN"}), 0, 1)'


def arc(a0, a1, way, col, th=7, end=None):
    A_ = tag('Arc', a(centerX=240, centerY=240, width=2 * RA, height=2 * RA, startAngle=a0, endAngle=a1, direction=way),
             transform('endAngle' if way == 'CLOCKWISE' else 'startAngle', end) if end else '', f'<Stroke color="{col}" thickness="{th}" cap="ROUND"/>')
    return draw(0, 0, 480, 480, A_)


def gauge(sid, title, left, own, words, pic):
    # left runs up from 226 to 314 degrees; right runs up from 134 to 46
    a0, a1 = (226, 314) if left else (46, 134)
    prog = lambda v: arc(a0, a0 + 0.5, 'CLOCKWISE', SILK1, end=f'{a0} + {a1 - a0} * {v}') if left else arc(a1 - 0.5, a1, 'CLOCKWISE', SILK2, end=None).replace(
        f'endAngle="{a1}" direction="CLOCKWISE">', f'endAngle="{a1}" direction="CLOCKWISE">\n<Transform target="startAngle" value="{a1} - {a1 - a0} * {v}"/>')
    track = arc(a0, a1, 'CLOCKWISE', '#ff1b1f28')
    tx = 204 if left else 156
    lab = lambda *t_: tag('PartText', a(x=0, y=0, width=480, height=480), tag('TextCircular', a(
        centerX=240, centerY=240, width=2 * 222, height=2 * 222, align='CENTER', startAngle=tx - 9 + 18, endAngle=tx - 9, direction='COUNTER_CLOCKWISE'), tag('Font', a(family=SMALL, size=17, color=SOFT), template(*t_))))
    ia = 217.5 if left else 142.5
    ix, iy = 240 + 222 * math.sin(math.radians(ia)), 240 - 222 * math.cos(math.radians(ia))
    icon = lambda res: group('i', image(res, 0, 0, 18, 18, tintColor=SOFT), x=round(ix - 9), y=round(iy - 9), w=18, h=18, angle=ia - 180, pivotX=0.5, pivotY=0.5)
    return f.slot(sid, title, 0, 0, 480, 480, ['RANGED_VALUE', 'SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [
        tag('Complication', a(type='EMPTY'), track, prog(own), lab(*words), icon(pic['res'])),
        tag('Complication', a(type='RANGED_VALUE'), track, prog(val), lab('%s', '[COMPLICATION.TEXT]'), icon('[COMPLICATION.MONOCHROMATIC_IMAGE]')),
        tag('Complication', a(type='SHORT_TEXT'), track, lab('%s', '[COMPLICATION.TEXT]'), icon('[COMPLICATION.MONOCHROMATIC_IMAGE]')),
    ], ambient('alpha', 0), bounds=f'<BoundingArc centerX="240" centerY="240" width="450" height="450" thickness="34" startAngle="{192 if left else 44}" endAngle="{316 if left else 168}"/>', isCustomizable='TRUE')


TIME = template('%d:%s', '[IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12]', '[MINUTE_Z]')
scene = [
    Face.when('effort', orb(heat('deep'), heat('a'), heat('b'), heat('rim')), orb(DEEP, SILK1, SILK2, RIM)),
    sprite(ringA, ambient('alpha', 150, 1.0), tintColor=RIM, alpha=0),
    gauge(1, 'Left arc', True, 'clamp([STEP_COUNT] / 10000, 0, 1)', ('%.1fK', '[STEP_COUNT] / 1000'), stepS),
    gauge(2, 'Right arc', False, '[BATTERY_PERCENT] / 100', ('%d%%', '[BATTERY_PERCENT]'), batS),
    group('small', fade(0.6),
          text(160, 138, 160, 26, tag('Upper', '', template('%s %d', '[DAY_OF_WEEK_S]', '[DAY]')), SMALL, 19, '#ffffffff', spacing=0.10),
          image(heart['res'], 206, 311, heart['w'], heart['h'], transform('alpha', f'clamp(150 + 105 * {BEAT}, 0, 255)'), tintColor='#ffffffff'),
          text(230, 305, 60, 28, template('%s', '[HEART_RATE] &gt; 30 ? [HEART_RATE] : &quot;--&quot;'), SMALL, 21, '#ffffffff', align='START')),
    group('time', sprite(shade, ambient('alpha', 0)), text(80, 180, 320, 120, TIME, NUM, 104, '#ffffffff', spacing=-0.03)),
]
f.write('\n'.join(scene), look=0)
