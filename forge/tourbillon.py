"""LUCENT · TOURBILLON: a flying tourbillon at six. The cage turns once a minute, so it is also the seconds hand.

Every moving part is lit live: the steel turns, the shine stays where the lamp is. The balance swings, the spring breathes,
the escape wheel steps five times a second. The power reserve at twelve is the watch's real battery.
"""
from parts import *

f = Face('Lucent', 'Tourbillon', 'Tourbillon', 'A living machine at six o’clock. Its power reserve is your battery.')
cv = Canvas()
MAR, COR = font('marcellus_regular'), font('cormorant_garamond_bold')

TONES = [  # name, dial, chapter ring, metal, ink, lift (a second pass of light, for pale dials)
    ('Night Blue', '#3d6fd6', '#24345c', '#ffe0b8', '#f3e9d8', '#000000'),
    ('Ivory', '#fff3dc', '#fffaf0', '#e0a86a', '#2a1b0d', '#fff0d2'),
    ('Onyx', '#6d7178', '#3b3d42', '#ffffff', '#e9eaec', '#000000'),
    ('Imperial Green', '#1f9a6a', '#173f30', '#ffdf9e', '#f2ead2', '#000000'),
    ('Burgundy', '#c92f4c', '#541a27', '#ffd3bf', '#f8e4da', '#000000'),
    ('Ice', '#c4e4f4', '#eef6fa', '#6f8fb8', '#14283a', '#b4dcf0'),
]
DIAL, RING, METAL, INK, LIFT = (cfg('tone', i) for i in range(5))
TY = 101  # tourbillon centre below the dial centre
RA = 81   # aperture radius
K = 1.16  # size of the machine
RD = 188  # inner dial radius

# ---------- dial: waves that spread from the tourbillon ----------
dx, dy = cv.x, cv.y - TY
rr, th = np.hypot(dx, dy), np.arctan2(dx, -dy)
near, far = smooth(135, 175, rr), smooth(225, 255, rr)
wave = rr + 1.9 * (np.sin(th * 48) * (1 - near) + np.sin(th * 96) * near * (1 - far) + np.sin(th * 144) * far)
h = 0.95 * np.abs(np.sin(np.pi * wave / 6.2)) ** 0.8
nx, ny, nz = normals(cv2.GaussianBlur(h.astype(np.float32), (0, 0), 0.5 * cv.ss), cv.ss)
lum = 0.055 + 0.42 * env(*reflect(nx, ny, nz)) ** 1.35
beam = 0.36 + 0.95 * np.exp(-((th - math.radians(-20) + np.pi) % (2 * np.pi) - np.pi) ** 2 / 0.16) + 0.30 * np.exp(-((th - math.radians(52) + np.pi) % (2 * np.pi) - np.pi) ** 2 / 0.10)
lum = lum * beam * (1 - 0.45 * smooth(90, 190, cv.r))
lum *= 1 - 0.7 * np.exp(-np.clip(RD - cv.r, 0, None) / 6.0)
dial = f.art('dial', finish(lumi(cv, lum, cv.r - RD - 1), tonemap=False), cv)
# the same waves, seen by a second lamp that moves with the wrist
hit = np.clip(reflect(nx, ny, nz)[0] * 0.45 - reflect(nx, ny, nz)[1] * 0.5 + reflect(nx, ny, nz)[2] * 0.74, 0, 1) ** 10
g = lumi(cv, np.ones(cv.shape, np.float32), a=np.clip(hit * 0.55 * np.exp(-(th / 0.42) ** 2) * smooth(60, 110, rr), 0, 1) * cv.aa(cv.r - RD + 3))
glint = f.art('glint', finish(g, tonemap=False), cv)

# ---------- chapter ring: satin, with a polished step on both sides ----------
rg = ring(cv.x, cv.y, 214, 51)
circ = np.random.default_rng(4).normal(size=900).astype(np.float32)
circ = np.convolve(circ, np.ones(2) / 2, 'same')
line = circ[np.clip((cv.r * 3.2).astype(int), 0, 899)]
sat = 0.36 + 0.20 * np.cos(cv.th * 2 + 1.25) + 0.06 * np.cos(cv.th * 4 + 0.4)
ringL = lumi(cv, sat * (1 + 0.06 * line), rg)
over(ringL, metal(cv, ring(cv.x, cv.y, RD + 1.2, 3.6), 'white', 1.8, 0.9, 'round', gain=0.9))
over(ringL, metal(cv, ring(cv.x, cv.y, 238.2, 3.4), 'white', 1.7, 0.9, 'round', gain=0.8))
ringS = f.art('chapter', finish(ringL), cv)

pr = cv.blank()
for i in range(60):
    v = cv.around(i * 6, 231, 8)
    xr, yr = rot(v.x, v.y, i * 6)
    over(pr[v.sl], fill(v, box(xr, yr, 1.1, 6, 0, -231.5) if i % 5 else circle(xr, yr, 2.0, 0, -231.5), '#ffffff', 0.9))
# power reserve scale at twelve
PY = -84
for k in range(11):
    ang = -60 + 12 * k
    xr, yr = rot(cv.x, cv.y - PY, ang)
    v_ = box(xr, yr, 1.7 if k % 5 == 0 else 1.0, 8 if k % 5 == 0 else 5.5, 0, -(47 if k % 5 == 0 else 48.2))
    over(pr, fill(cv, v_, '#ffffff', 0.92))
xr = np.hypot(cv.x, cv.y - PY)
arc = np.maximum(np.abs(xr - 52.5) - 0.55, np.abs(np.degrees(np.arctan2(cv.x, -(cv.y - PY)))) - 61)
over(pr, fill(cv, arc, '#ffffff', 0.85))
v = cv.sub(-70, -66, 70, -36)
over(pr[v.sl], mask_fill(v, inscribe(v, 'DIALED', MAR, 16, 0, -52, 4.2), '#ffffff', 0.95))
prints = f.art('print', finish(pr, tonemap=False), cv)

# ---------- applied numerals and batons ----------
ap = cv.blank()
for i in range(12):
    if i == 6:
        continue
    v = cv.around(i * 30, 209, 34)
    xr, yr = rot(v.x, v.y, i * 30)
    if i % 3 == 0:
        cx, cy = 208 * math.sin(math.radians(i * 30)), -208 * math.cos(math.radians(i * 30))
        m = inscribe(v, {0: 'XII', 3: 'III', 9: 'IX'}[i], COR, 38, cx, cy, 0.4)
        sd = sd_mask(m, v.ss) - 0.25
        over(ap[v.sl], shadow(v, sd, 1.0, 2.0, 1.6, 0.55))
        over(ap[v.sl], metal(v, sd, 'white', 1.6, 0.9, 'round', gain=1.15))
    else:
        sd = poly(xr, yr, [(-3.2, -222), (3.2, -222), (1.5, -194), (-1.5, -194)])
        over(ap[v.sl], shadow(v, sd, 1.1, 2.2, 1.8, 0.6))
        over(ap[v.sl], metal(v, sd, 'white', 3, 0.7, 'ridge', gain=1.1))
applied = f.art('applied', finish(ap), cv)

# ---------- the opening ----------
v = cv.sub(-RA - 14, TY - RA - 14, RA + 14, TY + RA + 14)
o = circle(v.x, v.y - TY, RA)
t = v.blank()
floor = lumi(v, perlage(v, 13) * (0.62 - 0.25 * smooth(0, RA, np.hypot(v.x, v.y - TY))), o)
over(t, shadow(v, o - 6, 0.8, 1.8, 2.0, 0.5))
over(t, floor)
m = v.aa(o)
lip = cv2.GaussianBlur(1 - m, (0, 0), 6 * v.ss)
lip = cv2.warpAffine(lip, np.float32([[1, 0, 4 * v.ss], [0, 1, 8 * v.ss]]), (v.shape[1], v.shape[0]), borderValue=1)
s = v.blank()
s[..., 3] = np.clip(lip * 1.15, 0, 0.92) * m
over(t, s)
well = f.art('well', finish(t), v)
t = v.blank()  # polished step, then a seconds scale
over(t, metal(v, cut(o - 6.5, o), 'white', h=-np.abs(o - 3.2) * 0.95 + 3, gain=1.05))
rim = f.art('well_rim', finish(t), v)

# ---------- the machine (drawn round the origin, then placed) ----------
q = cv.sub(-64 * K, -64 * K, 64 * K, 64 * K).zoom(K)
qx, qy, qr = q.x, q.y, np.hypot(q.x, q.y)
RUBY = '#ff2a55'
# fixed fourth wheel under the cage
fw = cut(gear(qx, qy, 45, 64, 3.0), circle(qx, qy, 36))
fixed = art(f, 'fixed_wheel', q, shadow(q, fw, 1.0, 2.4, 2.0, 0.6), metal(q, fw, 'gold', 1.2, 0.7, gain=0.55))

# balance: a rim, two arms and gold timing screws
brim = ring(qx, qy, 32, 4.2)
arms = union(box(qx, qy, 62, 4.0), circle(qx, qy, 7.5))
screws = np.full(q.shape, 99.0, np.float32)
for k in range(12):
    if k % 6 != 3:
        xr_, yr_ = rot(qx, qy, k * 30 + 90)
        screws = np.minimum(screws, box(xr_, yr_, 3.4, 4.2, 0, -36.0, 0.8))
bal = union(brim, arms, screws)
gold = metal(q, screws, 'gold', 1.4, 0.8, 'round')
# the rim is round, so it can stand still under the lamp: only the arms and the screws swing
rimS_ = art(f, 'balance_rim', q, metal(q, brim, 'gold', 1.8, 0.9, 'round'))
armS_ = art(f, 'balance_arms', q, metal(q, arms, 'gold', 1.6, 0.8, 'round'))
balS = art(f, 'balance_shadow', q, shadow(q, bal, 0, 0, 1.8, 0.6), tone=False)

# hairspring: a fine blued spiral
t = q.blank()
ang = np.arctan2(qx, -qy) / (2 * np.pi)
pitch = 2.5
sp = np.abs((qr / pitch - ang + 0.5) % 1 - 0.5) * pitch - 0.42
sp = np.maximum(sp, np.maximum(7.5 - qr, qr - 24.5))
hs_ = q.blank()
hs_[..., :3] = lin(hexrgb('#5f8dff')) * (0.8 + 0.6 * np.cos(np.arctan2(qx, -qy) * 2 + 1.2))[..., None]
hs_[..., 3] = q.aa(sp)
spring = art(f, 'spring', q, hs_)

# escape wheel, riding in the cage
e = cv.sub(-14 * K, -14 * K, 14 * K, 14 * K).zoom(K)
er = np.hypot(e.x, e.y)
eth = np.arctan2(e.x, -e.y)
saw = ((eth / (2 * np.pi) * 15) % 1)
ew = union(np.maximum(er - (8.0 + 3.6 * saw ** 2), 6.3 - er), box(e.x, e.y, 14, 1.5), box(e.x, e.y, 1.5, 14), circle(e.x, e.y, 2.2))
esc = relit(f, 'escape', e, bevel(ew, 1.0, 0.6), ew, body=0.42, spec=1.1, sharp=5)

# the cage: one thin ring, three curved arms
cr = ring(qx, qy, 55, 3.4)
armsC = np.full(q.shape, 99.0, np.float32)
for k in range(3):
    xr_, yr_ = rot(qx, qy, k * 120)
    bend = 9.0 * np.sin(np.clip(-yr_ / 55, 0, 1) * np.pi)
    armsC = np.minimum(armsC, np.maximum(np.abs(xr_ - bend) - (1.7 + 1.5 * smooth(20, 55, -yr_) + 1.4 * smooth(18, 4, -yr_)), np.maximum(-yr_ - 55, yr_)))
hub = circle(qx, qy, 8.2)
cage = union(cr, armsC, hub)
ex = q.blank()
for k in range(3):  # blued screws where each arm meets the ring
    a_ = math.radians(k * 120)
    sx, sy = 55 * math.sin(a_), -55 * math.cos(a_)
    s_ = circle(qx, qy, 3.1, sx, sy)
    over(ex, metal(q, s_, '#4f7dff', 1.4, 0.8, 'round', gain=1.3))
    over(ex, fill(q, box(*rot(qx - sx, qy - sy, 30 + k * 47), 5.4, 0.9), '#0a1020', 0.9))
over(ex, jewel(q, 4.4, tint=RUBY))
arrow = poly(qx, qy, [(0, -62.5), (3.6, -56), (-3.6, -56)])
over(ex, metal(q, arrow, '#5b86ff', 1.4, 0.8, gain=1.5))
full = union(cage, arrow, *[circle(qx, qy, 4.0, 55 * math.sin(math.radians(k * 120)), -55 * math.cos(math.radians(k * 120))) for k in range(3)])
cageP = relit(f, 'cage', q, bevel(cage, 1.6, 1.0, 'round'), cage, body=0.30, spec=1.6, sharp=6)
cageTop = art(f, 'cage_top', q, ex)
cageS = art(f, 'cage_shadow', q, shadow(q, full, 0, 0, 2.2, 0.72), tone=False)
gb = q.blank()
over(gb, gold)
goldS = art(f, 'balance_screws', q, gb)
# rotationally lucky line art for the resting screen
ln = q.blank()
over(ln, fill(q, np.abs(cage) - 0.5, '#ffffff', 0.9))
over(ln, fill(q, np.abs(brim) - 0.35, '#ffffff', 0.45))
over(ln, fill(q, arrow, '#ffffff'))
cageA = art(f, 'cage_aod', q, ln, tone=False)

# ---------- hands ----------
def leafhand(key, L, W, tail):
    pts = leaf(L, W, tail)
    return hand(f, key, lambda x, y: union(poly(x, y, pts), circle(x, y, 7.5)), L + 4, W + 8, tail + 2, roof=True, blur=3.2, depth=0.66)


hour = leafhand('hour', 116, 17, 26)
minute = leafhand('minute', 184, 13.5, 30)
v = cv.sub(-7, -48, 7, 12)
pw = union(poly(v.x, v.y, [(0, -45), (1.9, -8), (1.2, 9), (-1.2, 9), (-1.9, -8)]), circle(v.x, v.y, 4))
pwr = art(f, 'power', v, metal(v, pw, 'white', 1.4, 0.8, 'round', gain=1.1))
vb = cv.sub(-14, -56, 14, 20)
pwS = art(f, 'power_shadow', vb, shadow(vb, union(poly(vb.x, vb.y, [(0, -45), (1.9, -8), (1.2, 9), (-1.2, 9), (-1.9, -8)]), circle(vb.x, vb.y, 4)), 0, 0, 1.8, 0.5), tone=False)
capS = cap(f, 'cap', 6.6, 2.2)
v = cv.sub(-240, -240, 240, 240)
aodm = cv.blank()
for i in range(12):
    if i != 6:
        w_ = cv.around(i * 30, 209, 24)
        xr_, yr_ = rot(w_.x, w_.y, i * 30)
        over(aodm[w_.sl], fill(w_, box(xr_, yr_, 2, 20 if i % 3 else 26, 0, -209, 1), '#ffffff', 0.9 if i % 3 == 0 else 0.6))
over(aodm, fill(cv, ring(cv.x, cv.y - TY, RA + 1, 1.0), '#ffffff', 0.4))
aodm = f.art('aod_marks', finish(aodm, tonemap=False), cv)

# ---------- settings ----------
f.colors('tone', 'Dial', [(n, argbs(*c)) for n, *c in TONES])
f.toggle('beat', 'Moving balance')

# ---------- scene ----------
CAGE = turn(6)
BEAT = 110  # one calm swing a second. A real balance does five, but a watch face has 15 pictures a second and would show a blur.
at = dict(x=0, y=TY)
beats = lambda target, lo, hi: [sway(target, lo, hi, 1)]


def machine(live):
    go = lambda *w: [m for t_ in w for m in beats(*t_)] if live else []
    return [
        group('fixed', sprite(fixed, tintColor=METAL), **at),
        group('balShadowC', CAGE, group('balShadow', *go(('angle', -BEAT, BEAT)), sprite(balS)), x=2, y=TY + 5),
        group('balRim', sprite(rimS_), **at),
        group('balC', CAGE, group('balanceG', *go(('angle', -BEAT, BEAT)), sprite(armS_), sprite(goldS)),
              group('springG', *go(('angle', -BEAT * 0.35, BEAT * 0.35), ('scaleX', 0.92, 1.08), ('scaleY', 0.92, 1.08)), sprite(spring)), **at),
    ]


scene = [
    group('dialG', fade(1.0), sprite(dial, tintColor=DIAL), sprite(dial, tintColor=LIFT, blendMode='PLUS'), spin('glintTurn', f'{TILT} * 0.7', sprite(glint, tintColor=DIAL, blendMode='SCREEN'))),
    group('ringG', fade(1.0), sprite(ringS, tintColor=RING), group('ringLift', sprite(ringS, tintColor=LIFT, blendMode='PLUS', alpha=90))),
    group('printG', fade(0.8), sprite(prints, tintColor=INK), sprite(applied, tintColor=METAL)),
    group('wellG', fade(0.8), sprite(well)),
    group('machineG', fade(0.7),
          Face.when('beat', group('live', *machine(True)), group('calm', *machine(False))),
          group('cageShadow', CAGE, sprite(cageS), x=3, y=TY + 7),
          group('escapeRide', CAGE, turning('escapeG', '[SECOND] * 24', esc, 0, -43 * K, '#ffffdfa0', move=glide('angle', '[SECOND] * 24 % 360', 0.3, 'EASE_OUT', 'CLOCKWISE')), **at),
          turning('cageG', f'{NEXT} * 6', cageP, 0, TY, '#fff4f6fa', sprite(cageTop), move=CAGE, light=glide)),
    group('rimG', fade(0.8), sprite(rim, tintColor=METAL)),
    group('powerG', fade(0.8), group('powShadow', transform('angle', '-60 + [BATTERY_PERCENT] * 1.2'), sprite(pwS), x=1, y=PY + 3),
          group('powHand', transform('angle', '-60 + [BATTERY_PERCENT] * 1.2'), sprite(pwr, tintColor=METAL), x=0, y=PY)),
]
hs, hh = lit_hand('hour', HOUR_DEG, hour, (2, 4))
ms, mh = lit_hand('minute', MIN_DEG, minute, (3, 6))
scene += [
    group('shadowsG', fade(0.5), hs, ms),
    group('handsG', fade(0.8), hh, mh, sprite(capS), tintColor=METAL),
    group('aodG', awake(0.9), sprite(aodm, alpha=150), group('cageRest', transform('angle', '[SECOND] * 6'), ambient('alpha', 130), sprite(cageA), alpha=130, **at),
          spin('hourAod', HOUR_DEG, sprite(hour['aod'])), spin('minuteAod', MIN_DEG, sprite(minute['aod'])), alpha=0, tintColor='#ffe9dfd0'),
]
f.write('\n'.join(scene), tone=0)
