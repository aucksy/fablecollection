"""LUCENT · FILAMENT: four nixie tubes. Bent wire glows in neon behind real glass; the unlit numbers wait in the dark.

When a number changes, one wire cools while the next one lights. Sixty neon beads round the edge count the seconds.
"""
from parts import *

f = Face('Lucent', 'Filament', 'Filament', 'Four glass tubes. Wire numbers that glow in neon.')
f.clock = 'DIGITAL'
cv = Canvas()
ENG = 'sairasemicondensed_600'
GASES = [  # name, wire, halo, metal, plate
    ('Neon', '#ffd3a1', '#ff5a14', '#ffcf8f', '#8a6a4a'),
    ('Mercury', '#e2f6ff', '#2f9bff', '#e8eef5', '#4d5a68'),
    ('Argon', '#f4dcff', '#a94bff', '#f0e4f4', '#5a4a66'),
    ('Phosphor', '#e6ffe0', '#27e07a', '#e4e6d6', '#4c5a4c'),
    ('Ember', '#ffd9cf', '#ff2a2a', '#ffc4a4', '#5c4440'),
]
WIRE, HALO, METAL, PLATE = (cfg('gas', i) for i in range(4))
TX = (-152, -56, 56, 152)  # tube centres
TW, TH = 86, 176


# ---------- digits as bent wire ----------
def arc(cx, cy, rx, ry, a0, a1, n=40):
    t = np.radians(np.linspace(a0, a1, n))
    return list(zip(cx + rx * np.sin(t), cy - ry * np.cos(t)))


def bez(p0, p1, p2, n=30):
    t = np.linspace(0, 1, n)[:, None]
    return [tuple(q) for q in (1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t ** 2 * np.array(p2)]


SIX = [arc(0, 22, 24, 29, -90, 270), bez((16, -51), (-24, -32), (-24, 22))]
DIGIT = {
    0: [arc(0, 0, 24.5, 51, 0, 360, 80)], 1: [[(-10, -37), (4, -51), (4, 51)]],
    2: [arc(0, -26, 24, 25, -78, 112) + [(-25, 51), (25, 51)]], 3: [arc(0, -26.5, 22, 24.5, -72, 180), arc(0, 24.5, 25, 26.5, 0, 252)],
    4: [[(11, -51), (-26, 20), (27, 20)], [(12, -10), (12, 51)]], 5: [[(21, -51), (-17, -51), (-20, -4)] + arc(0, 19, 25, 32, -42, 236)],
    6: SIX, 7: [[(-25, -51), (25, -51), (-7, 51)]], 8: [arc(0, -27.5, 20, 23.5, 0, 360, 60), arc(0, 23.5, 24.5, 27.5, 0, 360, 60)],
    9: [[(-x, -y) for x, y in p] for p in SIX],
}


def wire(v, d, w=1.55, scale=1.12):
    sd = np.full(v.shape, 99.0, np.float32)
    for p in DIGIT[d]:
        p = [(x * scale, y * scale) for x, y in p]
        for (x1, y1), (x2, y2) in zip(p, p[1:]):
            sd = np.minimum(sd, capsule(v.x, v.y, x1, y1, x2, y2, w))
    return sd


v = cv.sub(-TW / 2, -TH / 2, TW / 2, TH / 2)
lit, halo, ghost = [], [], np.zeros(v.shape, np.float32)
for d in range(10):
    sd = wire(v, d)
    m = v.aa(sd)
    core = v.blank()
    core[..., :3] = (0.72 + 0.28 * smooth(0, 1.3, -sd))[..., None]
    core[..., 3] = m
    lit.append(f.art(f'wire_{d}', finish(core, tonemap=False), v))
    g = np.zeros_like(m)
    for r_, k in ((1.6, 0.95), (4.5, 0.75), (11, 0.62), (24, 0.50)):
        g = 1 - (1 - g) * (1 - np.clip(cv2.GaussianBlur(m, (0, 0), r_ * v.ss) * k, 0, 1))
    g *= smooth(TW / 2, TW / 2 - 12, np.abs(v.x)) * smooth(TH / 2, TH / 2 - 14, np.abs(v.y))
    h = v.blank()
    h[..., :3] = 1
    h[..., 3] = g
    halo.append(f.art(f'halo_{d}', finish(h, tonemap=False), v))
    if d in (0, 2, 3, 5, 8):
        ghost = np.maximum(ghost, v.aa(np.abs(sd) - 0.2) * 0.13)

# ---------- the glass ----------
body = lambda x, y, g=0: box(x, y, TW - 10 - g, TH - 8 - g, 0, 0, 36 - g / 2)
sd = body(v.x, v.y)
b = v.blank()
over(b, fill(v, sd, '#060607', 0.90))
a_ = 5.6  # honeycomb anode in front of the numbers
qx, qy = v.x / a_, v.y / a_
r3 = math.sqrt(3)
hx = np.minimum.reduce([np.maximum(np.abs(((qx + o) % r3) - r3 / 2) * 1, np.abs(((qx + o) % r3) - r3 / 2) * 0.5 + np.abs(((qy + p) % 3) - 1.5) * r3 / 2) for o, p in ((0, 0), (r3 / 2, 1.5))])
mesh = v.aa((r3 / 2 * 1.0 - hx) * a_ - 0.42)
lay = v.blank()
lay[..., :3] = 0.42
lay[..., 3] = mesh * 0.17 * v.aa(body(v.x, v.y, 18))
over(b, lay)
lay = v.blank()
lay[..., :3] = 0.55
lay[..., 3] = ghost * v.aa(sd + 6)
over(b, lay)
back = f.art('tube_back', finish(b, tonemap=False), v)
g = v.blank()
edge = np.exp(-((sd + 1.4) / 1.3) ** 2)
lum = edge * (0.16 + 0.60 * smooth(20, -60, v.x + v.y * 0.6))
lum += 0.44 * np.exp(-((v.x + 27) / 3.0) ** 2) * smooth(66, 40, np.abs(v.y + 4))  # long soft window on the left
lum += 0.22 * np.exp(-((v.x - 30) / 1.5) ** 2) * smooth(60, 30, np.abs(v.y))
lum += 0.32 * np.exp(-((v.x + 6) / 16) ** 2 - ((v.y + 74) / 5) ** 2)
g[..., :3] = 1
g[..., 3] = np.clip(lum, 0, 0.9) * v.aa(sd)
glass = f.art('tube_glass', finish(g, tonemap=False), v)
big = cv.sub(-90, -130, 90, 130)
sp = np.exp(-(np.clip(body(big.x, big.y), 0, None) / 17)) * 0.62 * (body(big.x, big.y) > -4)
s_ = big.blank()
s_[..., :3] = 1
s_[..., 3] = sp * smooth(90, 60, np.abs(big.x)) * smooth(130, 96, np.abs(big.y))
spill = f.art('spill', finish(s_, tonemap=False), big)

# ---------- plate ----------
r, th = cv.r, cv.th
rng = np.random.default_rng(6)
ln = np.convolve(rng.normal(size=1200), np.ones(2) / 2, 'same')
turned = 0.16 + 0.12 * np.cos(2 * th + 1.2) ** 2 + 0.06 * np.cos(3 * th - 0.5)
lum = turned * (1 + 0.10 * ln[(r * 4).astype(int) % 1200]) * (1 - 0.55 * smooth(110, 236, r))
pl = lumi(cv, lum, r - 240)
slotbox = box(cv.x, cv.y, 408, 192, 0, 0, 46)  # the tray the tubes stand in
over(pl, metal(cv, np.abs(slotbox - 2.2) - 2.2, 'white', h=-np.abs(slotbox - 2.2) * 0.9 + 2, gain=0.75))
tray = cv.blank()
tray[..., :3] = (0.018 + 0.02 * smooth(-90, 90, cv.y))[..., None]
tray[..., 3] = cv.aa(slotbox)
over(pl, tray)
plate = f.art('plate', finish(pl, tonemap=False), cv, webp=94)
mt = cv.blank()
for sx, sy in ((-86, -150), (86, -150), (-86, 150), (86, 150)):
    v2 = cv.sub(sx - 12, sy - 12, sx + 12, sy + 12)
    c = circle(v2.x, v2.y, 6.4, sx, sy)
    over(mt[v2.sl], shadow(v2, c, 0.6, 1.4, 1.4, 0.7))
    over(mt[v2.sl], metal(v2, c, 'white', 2.6, 0.7, 'round', gain=0.95))
    over(mt[v2.sl], fill(v2, box(*rot(v2.x - sx, v2.y - sy, 25 + sx + sy), 10, 1.6), '#101010', 0.9))
for i in range(60):
    v2 = cv.around(i * 6, 226, 9)
    xr, yr = rot(v2.x, v2.y, i * 6)
    c = circle(xr, yr, 3.3, 0, -226)
    over(mt[v2.sl], metal(v2, c - 1.6, 'white', 1.6, 0.9, 'round', gain=0.8))
    over(mt[v2.sl], fill(v2, c, '#141210'))
    over(mt[v2.sl], fill(v2, circle(v2.x - 226 * math.sin(math.radians(i * 6)) + 1, v2.y + 226 * math.cos(math.radians(i * 6)) + 1.2, 0.9), '#ffffff', 0.35))
hard = f.art('hardware', finish(mt), cv)
# the seconds: one bright bead and the tail it leaves
wt, ht = np.zeros(cv.shape, np.float32), np.zeros(cv.shape, np.float32)
for k in range(16):
    v2 = cv.around(-6 * k, 226, 12)
    c = circle(v2.x + 226 * math.sin(math.radians(6 * k)), v2.y + 226 * math.cos(math.radians(6 * k)), 2.5)
    e_ = (1 - k / 16) ** 1.7
    wt[v2.sl] = np.maximum(wt[v2.sl], v2.aa(c) * e_)
    ht[v2.sl] = np.maximum(ht[v2.sl], np.exp(-np.clip(c + 2, 0, None) / 3.2) * 0.9 * e_ * smooth(11, 7, c))
tail = []
for key, m in (('bead_wire', wt), ('bead_halo', ht)):
    t = cv.blank()
    t[..., :3] = 1
    t[..., 3] = m
    tail.append(f.art(key, finish(t, tonemap=False), cv))
v2 = cv.sub(-14, -40, 14, 40)
t = v2.blank()
for sy in (-22, 22):
    c = circle(v2.x, v2.y, 5.2, 0, sy)
    over(t, metal(v2, c - 1.8, 'white', 1.8, 0.9, 'round', gain=0.8))
    over(t, fill(v2, c, '#0c0a09'))
colon = f.art('colon', finish(t), v2)
c = union(circle(v2.x, v2.y, 3.2, 0, -22), circle(v2.x, v2.y, 3.2, 0, 22))
t = v2.blank()
t[..., :3] = 1
t[..., 3] = np.clip(np.exp(-np.clip(c, 0, None) / 4.0), 0, 1) * smooth(13, 9, np.abs(v2.x))
colonH = f.art('colon_halo', finish(t, tonemap=False), v2)
colonW = f.art('colon_wire', finish(fill(v2, c, '#ffffff'), tonemap=False), v2)

# ---------- settings ----------
f.colors('gas', 'Gas', [(n, argbs(*c)) for n, *c in GASES])
f.toggle('flicker', 'Soft flicker')

# ---------- scene ----------
H = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
DIG = [f'({H} &lt; 10 ? ([IS_24_HOUR_MODE] ? 0 : 10) : floor({H} / 10))', f'({H} % 10)', 'floor([MINUTE] / 10)', '([MINUTE] % 10)']
swap = '<Animation duration="0.55" interpolation="EASE_IN_OUT"/>'


def tube(i):
    show = lambda d: f'<Transform target="alpha" value="{DIG[i]} == {d} ? 255 : 0">\n  {swap}\n</Transform>'
    return group(f'tube{i}', *[group(f't{i}d{d}', show(d), sprite(halo[d], ambient('alpha', 105, 1.0), tintColor=HALO), sprite(lit[d], tintColor=WIRE)) for d in range(10)], x=TX[i], y=0)


S = '[SECOND_MILLISECOND]'
flick = lambda i: transform('alpha', f'160 + 24 * sin(rad({S} * {(1590, 2010, 1230, 1770)[i]})) * sin(rad({S} * {(330, 270, 390, 450)[i]}))')
place = lambda spr, i, *kids, **kw: image(spr['res'], spr['x'] + TX[i], spr['y'], spr['w'], spr['h'], *kids, **kw)
scene = [
    group('plateG', fade(1.0), sprite(plate, tintColor=PLATE), sprite(hard, tintColor=METAL),
          Face.when('flicker', group('spillLive', *[place(spill, i, flick(i), tintColor=HALO, blendMode='PLUS') for i in range(4)]),
                    group('spillCalm', *[place(spill, i, tintColor=HALO, blendMode='PLUS', alpha=165) for i in range(4)])),
          *[place(back, i) for i in range(4)], sprite(colon, tintColor=METAL)),
    *[tube(i) for i in range(4)],
    group('colonG', ambient('alpha', 200), transform('alpha', '[SECOND] % 2 == 0 ? 255 : 60'), sprite(colonH, tintColor=HALO), sprite(colonW, tintColor=WIRE)),
    group('glassG', fade(0.8), *[place(glass, i) for i in range(4)]),
    group('beads', fade(0.4), group('beadTurn', transform('angle', '[SECOND] * 6'), sprite(tail[1], tintColor=HALO), sprite(tail[0], tintColor=WIRE), pivotX=0.5, pivotY=0.5)),
    f.slot(1, 'Top plate', 176, 58, 128, 50, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [day_text(128, 50, ENG, 25, METAL), short_text(128, 50, ENG, 24, METAL)],
           ambient('alpha', 0), bounds='<BoundingBox x="0" y="0" width="128" height="50"/>', isCustomizable='TRUE'),
    f.slot(2, 'Bottom plate', 176, 370, 128, 54, ['SHORT_TEXT', 'EMPTY'], 'WATCH_BATTERY', 'SHORT_TEXT', [short_text(128, 54, ENG, 24, METAL)],
           ambient('alpha', 0), bounds='<BoundingBox x="0" y="0" width="128" height="54"/>', isCustomizable='TRUE'),
]
f.write('\n'.join(scene), gas=0)
