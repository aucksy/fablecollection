"""LUCENT · GT: a racing chronograph. The three small dials are not decoration: battery, steps and the 24-hour day.

The two side dials are slots. Until their owner picks something else they show the watch's own data, with a real needle.
"""
from parts import *

f = Face('Lucent', 'GT', 'GT', 'A racing chronograph. Its small dials show real data.')
cv = Canvas()
NUM, NUMF = 'sairasemicondensed_600', font('sairasemicondensed_600')
BOLD = font('sairasemicondensed_700')
TONES = [  # name, dial, small dials, accent, ink, small ink (the watch allows five colours in one theme)
    ('Panda', '#f4eee0', '#26272b', '#ff3b2f', '#17181b', '#f3efe6'),
    ('Reverse', '#2b2d32', '#efe9da', '#ff4a36', '#f3efe6', '#17181b'),
    ('Racing Green', '#1c5a40', '#efe6cd', '#ffb52e', '#f5efdc', '#12281f'),
    ('Gulf', '#9fd0ee', '#1d2f55', '#ff7a1f', '#10203c', '#eaf4fb'),
    ('Rosso', '#c01c2b', '#1c1c1f', '#ffe04a', '#fff1ea', '#f4efe8'),
    ('Titanium', '#b4b9c0', '#34373c', '#ffd21f', '#131417', '#eef0f2'),
]
DIAL, SUB, ACC, INK, INK2 = (cfg('tone', i) for i in range(5))
BEZ, METAL = '#ff1c1d20', '#ffffffff'
R = 198
SUBS = [(-87, 0, 50), (87, 0, 50), (0, 92, 54)]  # battery, steps, day

# ---------- dial ----------
r = cv.r
wells = np.minimum.reduce([circle(cv.x, cv.y, q, X, Y) for X, Y, q in SUBS])
lum = 0.98 * (1 + 0.03 * lum_noise(cv, 1.2, 4, 2)) * (0.70 + 0.36 * smooth(230, -230, cv.x * 0.6 + cv.y))
lum *= 1 - 0.55 * np.exp(-np.clip(R - r, 0, None) / 6)
dial = lumi(cv, lum, r - R - 1)
dial[..., 3] *= 1 - cv.aa(wells)
dialS = f.art('dial', finish(dial, tonemap=False), cv)

snail = cv.blank()
for X, Y, q in SUBS:
    w = cv.sub(X - q - 4, Y - q - 4, X + q + 4, Y + q + 4)
    x, y = w.x - X, w.y - Y
    d, t = np.hypot(x, y), np.arctan2(x, -y)
    groove = 0.5 + 0.5 * np.cos(2 * np.pi * d / 2.1)
    shine = 0.30 + 0.62 * np.abs(np.cos(t + 0.65)) ** 3
    b = lumi(w, (0.17 + 0.30 * shine * (0.45 + 0.55 * groove)) * (1 - 0.45 * np.exp(-np.clip(q - d, 0, None) / 5)), d - q)
    m = w.aa(d - q)
    lip = cv2.GaussianBlur(1 - m, (0, 0), 3 * w.ss)
    lip = cv2.warpAffine(lip, np.float32([[1, 0, 2 * w.ss], [0, 1, 4 * w.ss]]), (w.shape[1], w.shape[0]), borderValue=1)
    s = w.blank()
    s[..., 3] = np.clip(lip * 0.9, 0, 0.8) * m
    over(b, s)
    over(snail[w.sl], b)
snailS = f.art('snail', finish(snail, tonemap=False), cv)

# ---------- bezel and metal ----------
bz = ring(cv.x, cv.y, 220, 38)
b = metal(cv, bz, 'white', h=bevel(bz, 3, 0.55, 'round'), gain=0.42)
b[..., :3] = b[..., :3] * 0.7 + 0.08
bezel = f.art('bezel', finish(b), cv)
wrapd = lambda a_: (cv.th - math.radians(a_) + np.pi) % (2 * np.pi) - np.pi
g = cv.blank()
g[..., :3] = 1
g[..., 3] = np.clip((np.exp(-wrapd(-36) ** 2 / 0.10) + 0.6 * np.exp(-wrapd(150) ** 2 / 0.08)) * 0.36, 0, 1) * cv.aa(bz + 1.2)
gloss = f.art('gloss', finish(g, tonemap=False), cv)
mt = cv.blank()
over(mt, metal(cv, ring(cv.x, cv.y, 238.4, 3.2), 'white', 1.6, 0.9, 'round', gain=0.95))
over(mt, metal(cv, ring(cv.x, cv.y, R + 1.5, 3.6), 'white', 1.8, 0.9, 'round', gain=0.95))
for X, Y, q in SUBS:
    w = cv.sub(X - q - 6, Y - q - 6, X + q + 6, Y + q + 6)
    c = ring(w.x, w.y, q + 0.4, 3.4, X, Y)
    over(mt[w.sl], metal(w, c, 'white', 1.7, 0.95, 'round', gain=1.05))
lume = cv.blank()
glow_sd = np.full(cv.shape, 99.0, np.float32)
for i in range(12):
    if i in (3, 9):
        continue
    L = 28 if i != 6 else 11
    w = cv.around(i * 30, 176, 26)
    xr, yr = rot(w.x, w.y, i * 30)
    y0 = -R + 6 + L / 2 + 6
    offs = (-6.5, 6.5) if i == 0 else (0,)
    sd = union(*[box(xr, yr, 9, L, o, y0, 1) for o in offs])
    over(mt[w.sl], shadow(w, sd, 1.3, 2.6, 2.0, 0.6))
    over(mt[w.sl], metal(w, sd, 'white', 2.4, 0.9, 'round', gain=1.15))
    ls = union(*[box(xr, yr, 3.6, L - 6, o, y0, 0.8) for o in offs])
    over(lume[w.sl], fill(w, ls - 0.5, '#151515'))
    over(lume[w.sl], lumi(w, 0.90 - 0.3 * np.exp(-np.clip(-ls, 0, None)), ls))
    glow_sd[w.sl] = np.minimum(glow_sd[w.sl], ls)
metalS = f.art('metal', finish(mt), cv)
lumeS = f.art('lume', finish(lume, tonemap=False), cv)

# ---------- printing ----------
eng = np.zeros(cv.shape, np.float32)


def ringtext(s, deg, rad, size, fnt, dst, track=0.4):
    """Letters set one by one along the ring."""
    f_ = ImageFont.truetype(fnt, 100)
    ws = [f_.getlength(c) * size / 100 + track for c in s]
    a_ = deg - math.degrees(sum(ws) / 2 / rad)
    for c, w_ in zip(s, ws):
        mid = a_ + math.degrees(w_ / 2 / rad)
        w = cv.around(mid, rad, size)
        dst[w.sl] = np.maximum(dst[w.sl], inscribe(w, c, fnt, size, rad * math.sin(math.radians(mid)), -rad * math.cos(math.radians(mid)), 0, mid))
        a_ += math.degrees(w_ / rad)


for v_ in (400, 300, 240, 200, 180, 160, 140, 130, 120, 110, 100, 90, 80, 75, 70, 65, 60):
    deg = 3600 / v_ * 6
    if v_ == 60:
        deg = 360
    ringtext(str(v_), deg, 222, 16.5, BOLD, eng)
    w = cv.around(deg, 206, 8)
    xr, yr = rot(w.x, w.y, deg)
    eng[w.sl] = np.maximum(eng[w.sl], w.aa(poly(xr, yr, [(-2.6, -209.5), (2.6, -209.5), (0, -203.5)])))
ringtext('TACHYMETER', 26, 222, 11.5, NUMF, eng, 1.1)
t = cv.blank()
t[..., :3] = 1
t[..., 3] = eng * 0.95
engS = f.art('engraving', finish(t, tonemap=False), cv)

p1 = cv.blank()
for i in range(300):
    if i % 5 == 0:
        L_, w0 = (9, 1.7) if i % 25 == 0 else (6, 1.2)
    else:
        L_, w0 = 3.6, 0.7
    w = cv.around(i * 1.2, 191, 8)
    xr, yr = rot(w.x, w.y, i * 1.2)
    over(p1[w.sl], fill(w, box(xr, yr, w0, L_, 0, -195 + L_ / 2), '#ffffff', 0.9))
w = cv.sub(-70, -128, 70, -76)
over(p1[w.sl], mask_fill(w, inscribe(w, 'DIALED', BOLD, 20, 0, -110, 2.2), '#ffffff', 0.97))
p1[..., 3] *= 1 - cv.aa(wells - 3)
printS = f.art('print', finish(p1, tonemap=False), cv)
p2 = cv.blank()
for k, (X, Y, q) in enumerate(SUBS):
    w = cv.sub(X - q, Y - q, X + q, Y + q)
    day = k == 2
    n, span, a0 = (24, 360, 0) if day else (20, 270, -135)
    for i in range(n if day else n + 1):
        deg = a0 + span / n * i
        big = i % (3 if day else 5) == 0
        xr, yr = rot(w.x - X, w.y - Y, deg)
        over(p2[w.sl], fill(w, box(xr, yr, 1.6 if big else 0.9, 6 if big else 4, 0, -(q - 3.5) + (3 if big else 2)), '#ffffff', 0.95))
    for deg, s in ([(0, '24'), (90, '6'), (180, '12'), (270, '18')] if day else []):
        rr = q - 17.5
        over(p2[w.sl], mask_fill(w, inscribe(w, s, BOLD, 13, X + rr * math.sin(math.radians(deg)), Y - rr * math.cos(math.radians(deg))), '#ffffff', 0.97))
w = cv.sub(-10, -10, 10, 10)
bat = union(np.maximum(box(w.x, w.y, 9, 15, 0, 1, 2), -box(w.x, w.y, 5.6, 11.6, 0, 1, 1)), box(w.x, w.y, 4, 2.4, 0, -7.6, 0.8), box(w.x, w.y, 4, 6, 0, 3, 0.4))
batS = art(f, 'ic_battery', w, fill(w, bat, '#ffffff'), tone=False)


def foot(q, X, Y, s_, m):
    x, y = rot(q.x - X, q.y - Y, 10 * m)
    sole = circle(x / 0.72, y, 3.9, 0, -2.6) * 0.8
    return union(sole, capsule(x, y, 0, -1, 0.3 * m, 2.6, 1.9), circle(x, y, 2.0, 0.3 * m, 5.6))


stepS = art(f, 'ic_steps', w, fill(w, union(foot(w, -4.1, 2, 1, -1), foot(w, 4.1, -2.4, 1, 1)), '#ffffff'), tone=False)
print2 = f.art('print_small', finish(p2, tonemap=False), cv)

# ---------- hands ----------
SW = lambda L, W: (lambda x, y: union(poly(x, y, [(0, -L), (W / 2, -L + W * 0.9), (W / 2 * 0.62, -16), (2.6, -10), (2.6, 26), (-2.6, 26), (-2.6, -10), (-W / 2 * 0.62, -16), (-W / 2, -L + W * 0.9)]) - 0.6, circle(x, y, 9)))
SL = lambda L, W: (lambda x, y: poly(x, y, [(0, -L + W * 0.55), (W / 2 - 3.2, -L + W * 1.0), (W / 2 * 0.62 - 2.7, -40), (-W / 2 * 0.62 + 2.7, -40), (-W / 2 + 3.2, -L + W * 1.0)]))
hour = hand(f, 'hour', SW(116, 15.5), 118, 18, 28, roof=True, lume=SL(116, 15.5), blur=3.4, depth=0.65)
minute = hand(f, 'minute', SW(178, 13.5), 180, 16, 28, roof=True, lume=SL(178, 13.5), blur=3.6, depth=0.65)
glowS = glow_art(f, 'glow', cv, glow_sd)
SEC = lambda x, y: union(capsule(x, y, 0, 40, 0, -190, 0.95), circle(x, y, 6.4), poly(x, y, [(-3.2, 58), (3.2, 58), (1.6, 34), (-1.6, 34)]))
v = cv_sub(9, 196, 62)
sec = art(f, 'sec', v, lumi(v, 0.80 + 0.35 * smooth(1.2, -1.2, v.x), SEC(v.x, v.y)), tone=False)
vb = cv_sub(20, 206, 74)
secsh = art(f, 'sec_shadow', vb, shadow(vb, SEC(vb.x, vb.y), 0, 0, 2.6, 0.5), tone=False)
v = cv.sub(-7, -46, 7, 14)
nd = lambda q: union(poly(q.x, q.y, [(0, -41), (2.4, -4), (1.5, 11), (-1.5, 11), (-2.4, -4)]), circle(q.x, q.y, 4.6))
needle = art(f, 'needle', v, lumi(v, 0.72 + 0.28 * smooth(1, -1, v.x), nd(v)), metal(v, circle(v.x, v.y, 2.2), 'white', 1.2, 0.8, 'round'), tone=False)
vb = cv.sub(-14, -54, 14, 22)
needsh = art(f, 'needle_shadow', vb, shadow(vb, nd(vb), 0, 0, 1.8, 0.5), tone=False)
capS = cap(f, 'cap', 5.4, 1.8)

# ---------- settings ----------
f.colors('tone', 'Colours', [(n, argbs(*c)) for n, *c in TONES])
f.colors('lume', 'Lume', [('Green', ['#ff8dffb0']), ('Blue', ['#ff6fd6ff']), ('Vintage', ['#ffffc98a'])])
f.toggle('seconds', 'Seconds hand')
LUME = cfg('lume')


# ---------- small dials ----------
def pointer(deg):
    """A needle in a slot's own 110 x 110 box."""
    s_ = lambda spr: image(spr['res'], spr['x'] - 185, spr['y'] - 185, spr['w'], spr['h'])
    t_ = lambda spr: image(spr['res'], spr['x'] - 185, spr['y'] - 185, spr['w'], spr['h'], tintColor=ACC)
    return [group('nShadow', transform('angle', deg), s_(needsh), x=1, y=3, w=110, h=110, pivotX=0.5, pivotY=0.5),
            group('nHand', transform('angle', deg), t_(needle), w=110, h=110, pivotX=0.5, pivotY=0.5)]


C = '[COMPLICATION.RANGED_VALUE_%s]'
val = f'clamp(({C % "VALUE"} - {C % "MIN"}) / ({C % "MAX"} - {C % "MIN"}), 0, 1)'
icon = lambda y=20: image('[COMPLICATION.MONOCHROMATIC_IMAGE]', 46, y, 18, 18, tintColor=INK2)


def small(sid, title, x, y, own, label, pic):
    val_ = lambda *t_: text(25, 70, 60, 20, template(*t_), NUM, 16, INK2, fit=1)
    mine = image(pic['res'], 45, 19, 20, 20, tintColor=INK2)
    return f.slot(sid, title, 240 + x - 55, 240 + y - 55, 110, 110, ['RANGED_VALUE', 'SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [
        tag('Complication', a(type='EMPTY'), mine, val_(*label), *pointer(f'-135 + 270 * {own}')),
        tag('Complication', a(type='RANGED_VALUE'), icon(), val_('%s', '[COMPLICATION.TEXT]'), *pointer(f'-135 + 270 * {val}')),
        tag('Complication', a(type='SHORT_TEXT'), icon(25), text(20, 45, 70, 28, template('%s', '[COMPLICATION.TEXT]'), NUM, 24, INK2, fit=1)),
    ], ambient('alpha', 0), isCustomizable='TRUE')


hs, hh = lit_hand('hour', HOUR_DEG, hour, (2, 4))
ms, mh = lit_hand('minute', MIN_DEG, minute, (3, 6))
day = [group('dayShadow', transform('angle', '[HOUR_0_23_MINUTE] * 15'), sprite(needsh), x=1, y=95), group('dayHand', transform('angle', '[HOUR_0_23_MINUTE] * 15'), sprite(needle, tintColor=ACC), x=0, y=92)]
glows = [sprite(glowS), spin('hourGlow', HOUR_DEG, sprite(hour['glow'])), spin('minuteGlow', MIN_DEG, sprite(minute['glow']))]
scene = [
    group('base', fade(1.0), sprite(snailS, tintColor=SUB), sprite(snailS, tintColor=SUB, blendMode='PLUS', alpha=150), sprite(dialS, tintColor=DIAL),
          sprite(bezel, tintColor=BEZ), spin('glossTurn', f'{TILT} * 1.1', sprite(gloss, blendMode='SCREEN')), sprite(engS, tintColor='#ffeef0f2')),
    group('prints', fade(0.8), sprite(printS, tintColor=INK), sprite(print2, tintColor=INK2), sprite(metalS, tintColor=METAL), sprite(lumeS, tintColor='#fff1f3e4')),
    group('dateG', fade(0.6), text(170, 138, 140, 20, tag('Upper', '', template('%s %d', '[DAY_OF_WEEK_S]', '[DAY]')), NUM, 15, INK, spacing=0.12)),
    group('dayG', fade(0.6), *day),
    small(1, 'Left dial', -87, 0, '[BATTERY_PERCENT] / 100', ('%d%%', '[BATTERY_PERCENT]'), batS),
    small(2, 'Right dial', 87, 0, 'clamp([STEP_COUNT] / 10000, 0, 1)', ('%.1fK', '[STEP_COUNT] / 1000'), stepS),
    group('shadowsG', fade(0.5), hs, ms),
    group('handsG', fade(0.8), group('hT', hh, tintColor=METAL), spin('hL', HOUR_DEG, sprite(hour['lume'], tintColor='#fff1f3e4')), group('mT', mh, tintColor=METAL), spin('mL', MIN_DEG, sprite(minute['lume'], tintColor='#fff1f3e4'))),
    group('secG', fade(0.4), Face.when('seconds', group('secI', sweep(secsh, 4, 8), sweep(sec, tintColor=ACC))), sprite(capS, tintColor=METAL)),
    group('lumeG', awake(1.0), *glows, tintColor=LUME, alpha=0),
]
f.write('\n'.join(scene), tone=0)
