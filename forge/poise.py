"""LUCENT · POISE: a mobile that tells the time. It hangs in front of a gallery wall and it is always in balance.

The big disc is the hour, the small one is the minute, the seed is the second. Nothing is drawn flat: each piece
throws its own soft shadow, and the shadows slide when the wrist tilts, so the pieces really seem to float.
"""
from parts import *

f = Face('Lucent', 'Poise', 'Poise', 'A mobile in front of a wall. Always in balance.')
cv = Canvas()
SMALL = 'jost_500'
ROOMS = [  # name, wall, hour, minute, second, wire
    ('Gallery', '#f6f1e7', '#e4281c', '#1b1c1f', '#f7b90a', '#2b2b2d'),
    ('Night Room', '#34373f', '#ef3b2a', '#f3eee2', '#f9bf22', '#c9ccd2'),
    ('Blue Room', '#2c62ad', '#ff5638', '#f6f1e6', '#ffca3a', '#eef2f7'),
    ('Desert', '#e9c59b', '#1c5162', '#c9462c', '#fff4e2', '#3b2a1f'),
    ('Garden', '#b9dccb', '#ff6b4e', '#1d3b35', '#fffaf0', '#24423b'),
    ('Rose', '#f0c3c0', '#7c1f3a', '#1d2a52', '#fff3e6', '#4a2433'),
]
WALL, HOUR, MINUTE, SECOND, WIRE = (cfg('room', i) for i in range(5))

# ---------- wall ----------
n = lum_noise(cv, 1.1, 21, 2) * 0.007 + lum_noise(cv, 34, 22, 3) * 0.012
beam = smooth(-60, 60, cv.x * 0.80 + cv.y * 0.60 + 96) * smooth(150, 30, cv.x * 0.80 + cv.y * 0.60 - 40)  # a window throws light
lum = (0.70 + 0.10 * smooth(260, -260, cv.y + cv.x * 0.4) + 0.17 * beam + n) * (1 - 0.20 * smooth(150, 245, cv.r) ** 2)
wall = f.art('wall', finish(lumi(cv, lum, cv.r - 240), tonemap=False), cv, webp=95)
pits = cv.blank()  # twelve small dents pressed in the plaster
for i in range(12):
    v = cv.around(i * 30, 214, 14)
    big = i % 3 == 0
    a_ = math.radians(i * 30)
    X, Y = 214 * math.sin(a_), -214 * math.cos(a_)
    q_ = 4.6 if big else 2.9
    d = np.hypot(v.x - X, v.y - Y)
    side = ((v.x - X) * 0.6 + (v.y - Y) * 0.8) / q_
    m = v.aa(d - q_)
    t = v.blank()
    t[..., 3] = m * np.clip(0.46 - 0.34 * side, 0, 1)
    over(pits[v.sl], t)
    t = v.blank()
    t[..., :3] = 1
    t[..., 3] = np.exp(-np.abs(d - q_ - 0.5) / 0.7) * np.clip(side, 0, 1) * 0.55
    over(pits[v.sl], t)
pitsS = f.art('pits', finish(pits, tonemap=False), cv)


# ---------- pieces ----------
def enamel(v, sd, k=0.86):
    """Sheet metal under thick paint: flat, a soft roll at the edge, one broad reflection."""
    gx, gy = grad(sd, v.ss)
    edge = np.exp(-np.clip(-sd, 0, None) / 1.7)
    toward = -(gx * 0.55 + gy * 0.84)
    b = k * (1 + 0.012 * lum_noise(v, 1.6, 9, 2)) * (1 + 0.10 * smooth(60, -60, v.y * 0.8 + v.x * 0.5))
    b = b + edge * np.where(toward > 0, 0.40 * toward, 0.42 * toward)
    return lumi(v, np.clip(b, 0.03, 1.1), sd)


def piece(key, sd, box_, wire=None):
    v = cv.sub(*box_)
    s = sd(v.x, v.y)
    out = dict(body=art(f, key, v, enamel(v, s), tone=False))
    x0, y0, x1, y1 = box_
    vb = cv.sub(x0 - 24, y0 - 24, x1 + 24, y1 + 24)
    whole = sd(vb.x, vb.y)
    if wire:
        w_ = wire(v.x, v.y)
        out['wire'] = art(f, key + '_wire', v, lumi(v, 0.72 + 0.28 * smooth(0.8, -0.8, v.x), w_), tone=False)
        whole = union(whole, wire(vb.x, vb.y))
    for tag_, blur, dep in (('near', 2.4, 0.30), ('far', 8.5, 0.42)):
        out[tag_] = art(f, f'{key}_{tag_}', vb, shadow(vb, whole, 0, 0, blur, dep), tone=False)
    t = fill(v, np.abs(s + 1.3) - 1.2, '#ffffff')
    out['aod'] = art(f, key + '_aod', v, t, tone=False)
    if wire:
        out['aodw'] = art(f, key + '_aodw', v, fill(v, w_ + 0.3, '#ffffff'), tone=False)
    return out


leafy = lambda x, y, X, Y, a_, b_: (np.sqrt(((x - X) / a_) ** 2 + ((y - Y) / b_) ** 2) - 1) * min(a_, b_)
hour = piece('hour', lambda x, y: union(circle(x, y, 37, 0, -112), circle(x, y, 8, 0, 42)), (-42, -156, 42, 56), lambda x, y: capsule(x, y, 0, -78, 0, 36, 1.25))
minute = piece('minute', lambda x, y: union(circle(x, y, 19.5, 0, -178), circle(x, y, 5.5, 0, 58)), (-26, -204, 26, 70), lambda x, y: capsule(x, y, 0, -160, 0, 54, 1.05))
second = piece('second', lambda x, y: union(circle(x, y, 7.2, 0, -200), circle(x, y, 3.0, 0, 74)), (-14, -214, 14, 84), lambda x, y: capsule(x, y, 0, -194, 0, 72, 0.6))
plumb = piece('plumb', lambda x, y: leafy(x, y, 0, 108, 25, 25), (-32, 0, 32, 140), lambda x, y: capsule(x, y, 0, 0, 0, 84, 0.8))
v = cv.sub(-10, -10, 10, 10)
knot = art(f, 'knot', v, enamel(v, circle(v.x, v.y, 5.2)), metal(v, circle(v.x, v.y, 2.0), 'white', 1.2, 0.8, 'round'), tone=False)
v = cv.sub(-6, -240, 6, 4)
line = art(f, 'line', v, lumi(v, 0.72 + 0.28 * smooth(0.8, -0.8, v.x), box(v.x, v.y, 1.3, 240, 0, -120)), tone=False)
vb = cv.sub(-20, -240, 20, 14)
lineF = art(f, 'line_far', vb, shadow(vb, box(vb.x, vb.y, 1.3, 260, 0, -130), 0, 0, 5, 0.42), tone=False)

# ---------- settings ----------
f.colors('room', 'Room', [(n_, argbs(*c)) for n_, *c in ROOMS])
f.toggle('seconds', 'Seconds seed')

# ---------- scene ----------
AX, AY = 'clamp([ACCELEROMETER_ANGLE_X], -45, 45)', 'clamp([ACCELEROMETER_ANGLE_Y], -45, 45)'
LEAN = f'{AX} * 0.30'  # the plumb line feels the wrist, and inside that it breathes: BREATH
BREATH = sway('angle', -1.6, 1.6, 2)
SEC = turn(6)


def moved(name, deg, *kids):
    """deg is an expression, or a ready motion."""
    return group(name, deg, *kids, pivotX=0.5, pivotY=0.5) if deg.startswith('<') else spin(name, deg, *kids)


def cast(name, deg, p, depth):
    """The far shadow of a piece. The deeper the piece hangs, the further the shadow goes."""
    return group(name, transform('x', f'{depth * 0.62:g} + {AX} * {depth * 0.016:g}'), transform('y', f'{depth} + {AY} * {depth * 0.016:g}'), moved(name + 'T', deg, sprite(p['far'])))


def hang(name, deg, p, col, *extra):
    return [group(name + 'N', moved(name + 'NT', deg, sprite(p['near'])), x=1, y=3), moved(name, deg, sprite(p['wire'], tintColor=WIRE), sprite(p['body'], tintColor=col), *extra)]


label = lambda *t_: text(6, 17, 52, 30, template(*t_), SMALL, 25, WALL, fit=1)
ride = lambda n, k: group(n, transform('x', f'-1.89 * {LEAN}'), group(n + 'b', sway('x', 3.02, -3.02, 2), k, w=64, h=64), w=64, h=64)
date = f.slot(1, 'Hanging disc', 208, 316, 64, 64, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [
    tag('Complication', a(type='EMPTY'), ride('swing', label('%d', '[DAY]'))),
    tag('Complication', a(type='SHORT_TEXT'), ride('swing2', label('%s', '[COMPLICATION.TEXT]'))),
], ambient('alpha', 0), isCustomizable='TRUE')
scene = [
    group('room', fade(1.0), sprite(wall, tintColor=WALL), sprite(pitsS),
          group('lineS', transform('x', f'9 + {AX} * 0.2'), sprite(lineF), y=0), spin('plumbSL', LEAN, cast('plumbS', BREATH, plumb, 12)), cast('hourS', HOUR_DEG, hour, 17), cast('minuteS', MIN_DEG, minute, 24)),
    Face.when('seconds', group('secS', cast('secondS', SEC, second, 29), fade(0.4))),
    group('plumbG', fade(0.5), sprite(line, tintColor=WIRE), spin('plumbL', LEAN, *hang('plumb', BREATH, plumb, WIRE))),
    date,
    group('arms', fade(0.7), *hang('hour', HOUR_DEG, hour, HOUR), *hang('minute', MIN_DEG, minute, MINUTE)),
    Face.when('seconds', group('secG', *hang('second', SEC, second, SECOND), fade(0.4))),
    group('knotG', fade(0.7), sprite(knot, tintColor=WIRE)),
    spin('hourA', HOUR_DEG, sprite(hour['aodw'], ambient('alpha', 110, 1.0), tintColor='#ffffffff', alpha=0), sprite(hour['aod'], ambient('alpha', 255, 1.0), tintColor=HOUR, alpha=0)),
    spin('minuteA', MIN_DEG, sprite(minute['aodw'], ambient('alpha', 110, 1.0), tintColor='#ffffffff', alpha=0), sprite(minute['aod'], ambient('alpha', 255, 1.0), tintColor='#fff2efe8', alpha=0)),
]
f.write('\n'.join(scene), room=0)
