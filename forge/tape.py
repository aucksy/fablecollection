"""LUCENT · TAPE: two reels turn, the tape runs from one to the other, and a counter rolls the time.

The owner's pick PROPOSAL-07-3. The tape goes from the right reel to the left one in the course of each hour.
"""
from parts import *

f = Face('Lucent', 'Tape', 'Tape', 'Two reels turn. The counter rolls the time.')
f.clock = 'DIGITAL'
cv = Canvas()
LOOKS = [  # name, ground, reel, spokes, tape, seconds
    ('Studio', '#131110', '#3A332A', '#94866D', '#8A5A2E', '#FFB454'),
    ('Deck blue', '#0D1218', '#26343F', '#66808F', '#3E6F8C', '#6FD0F5'),
    ('Red light', '#150D0D', '#3D2422', '#86605A', '#94382E', '#FF6B55'),
    ('Mint', '#0C1412', '#22382F', '#5F8576', '#39785F', '#74EBB4'),
    ('Cream', '#EAE3D4', '#C9BDA5', '#7A6C55', '#A8622F', '#FF9A3D'),
]
f.colors('look', 'Colours', [(n, argbs(*c)) for n, *c in LOOKS])
BG, REEL, SPOKE, TAPE, ACC = (cfg('look', i) for i in range(5))
INK, WELL = '#ffF4EDE0', '#ff0B0A09'
NUM, SMALL = font('ibm_plex_mono_semibold'), 'barlow_condensed_semibold'
RX, RY = (134, 346), 160
M = '([MINUTE] + [SECOND] / 60)'

# ---------- reels ----------
q = cv.sub(-90, -90, 90, 90)
disc = art(f, 'disc', q, fill(q, q.r - 85, '#ffffff'), tone=False)
sp = np.minimum.reduce([capsule(*rot(q.x, q.y, k), 0, -28, 0, -66, 2.7) for k in (0, 120, 240)])
spokes = art(f, 'spokes', q, fill(q, union(sp, np.abs(q.r - 28) - 1.7), '#ffffff'), tone=False)


def reel(name, cx, thick, k):
    """The tape on a reel: the hole in the middle gets smaller or larger, the outer edge stays."""
    s = f'(85 - {thick}) / 85'
    here = lambda *k_, **kw: image(disc['res'], cx - 85, RY - 85, disc['w'], disc['h'], *k_, pivotX=0.5, pivotY=0.5, **kw)
    hub = draw(cx - 28, RY - 28, 56, 56, f'<Ellipse x="0" y="0" width="56" height="56"><Fill color="{REEL}"/></Ellipse>')
    return [here(tintColor=REEL), here(transform('scaleX', s), transform('scaleY', s), tintColor=BG), hub,
            group(name, turn(k), sprite(dict(spokes, x=spokes['x'] - 150, y=spokes['y'] - 150), tintColor=SPOKE), x=cx - 90, y=RY - 90, w=180, h=180, pivotX=0.5, pivotY=0.5)]


# ---------- the tape between the reels ----------
q = cv.sub(-120, -10, 120, 52)
U = np.maximum(np.abs(box(q.x, q.y, 212, 120, 0, -13, 17)) - 2.7, 2 - q.y)
path = art(f, 'path', q, fill(q, U, '#ffffff'), tone=False)
q = cv.sub(-24, -4, 24, 4)
t = q.blank()
t[..., :3] = 1
t[..., 3] = q.aa(np.abs(q.y) - 2.7) * smooth(22, 4, np.abs(q.x))
spark = f.art('spark', finish(t, tonemap=False), q)


def run(off):
    p = f'(({NEXT} + {off}) % 3)'
    return image(spark['res'], 200, 287 - spark['h'] // 2, spark['w'], spark['h'], glide('x', f'290 - {p} * 78'), transform('alpha', f'{p} == 0 ? 0 : 235'), tintColor=ACC)


# ---------- the counter ----------
H, CW, SZ = 76, 38, 62
digit = []
for d in range(10):
    q = cv.sub(-CW / 2, -30, CW / 2, 30)
    digit.append(f.art(f'n{d}', finish(mask_fill(q, inscribe(q, str(d), NUM, SZ, 0, 0), '#ffffff'), tonemap=False), x=0, y=0, trim=False))
Y = 303
WINS = (74, 188, 302)
W = 104


def drum(name, x, val, n, col):
    """One wheel. The number of now stands in the window, the next one waits below, the one before has gone up."""
    out = []
    for d in range(n):
        rel = f'({d} - {val} + {n}) % {n}'
        out.append(image(digit[d]['res'], x, Y + 8, digit[d]['w'], digit[d]['h'],
                         glide('y', f'{rel} == 0 ? {Y + 8} : ({rel} == {n - 1} ? {Y + 8 - H} : {Y + 8 + H})', 0.35, 'EASE_OUT'),
                         transform('alpha', f'({rel} &lt; 2 || {rel} == {n - 1}) ? 255 : 0'), tintColor=col))
    return group(name, *out)


HR = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
pair = lambda n, w, v, tens, col: [drum(n + 'T', WINS[w] + W // 2 - CW, f'floor({v} / 10)', tens, col), drum(n + 'U', WINS[w] + W // 2, f'({v} % 10)', 10, col)]
q = cv.sub(-176, 63 - 82, 176, 63 + H + 82)
hole = np.minimum.reduce([box(q.x, q.y, W, H, x + W / 2 - 240, Y + H / 2 - 240, 9) for x in WINS])
plate = art(f, 'plate', q, fill(q, -hole, '#ffffff'), tone=False)
edge = art(f, 'edge', q, fill(q, np.abs(hole) - 0.7, '#ffffff'), tone=False)
rect = lambda x, y, w, h, col: draw(x, y, w, h, f'<Rectangle x="0" y="0" width="{w}" height="{h}"><Fill color="{col}"/></Rectangle>')

note = f.slot(1, 'Note', 150, 394, 180, 30, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [
    tag('Complication', a(type='EMPTY'), text(0, 0, 180, 30, tag('Upper', '', template('%s %d %s', '[DAY_OF_WEEK_S]', '[DAY]', '[MONTH_S]')), SMALL, 22, SPOKE, spacing=0.06)),
    tag('Complication', a(type='SHORT_TEXT'), text(0, 0, 180, 30, tag('Upper', '', template('%s', '[COMPLICATION.TEXT]')), SMALL, 22, SPOKE, spacing=0.06, fit=1)),
], ambient('alpha', 0), bounds='<BoundingBox x="0" y="0" width="180" height="30"/>', isCustomizable='TRUE')

still = lambda cx: draw(cx - 85, RY - 85, 170, 170, '<Ellipse x="1" y="1" width="168" height="168"><Stroke color="#ff5E564A" thickness="1.6"/></Ellipse>',
                        '<Ellipse x="57" y="57" width="56" height="56"><Stroke color="#ff5E564A" thickness="1.6"/></Ellipse>')
scene = [
    group('day', fade(0.8),
          rect(70, Y - 4, 340, H + 8, WELL),
          *pair('h', 0, HR, 3, INK), *pair('m', 1, '[MINUTE]', 6, INK), *pair('s', 2, '[SECOND]', 6, ACC),
          sprite(plate, tintColor=BG), rect(0, 0, 480, 230, BG), rect(0, 440, 480, 40, BG), rect(0, 220, 66, 230, BG), rect(414, 220, 66, 230, BG),
          sprite(edge, tintColor=REEL),
          sprite(path, tintColor=TAPE), run(0), run(1),
          *reel('left', RX[0], f'(8 + {M} * 0.27)', 72), *reel('right', RX[1], f'(24 - {M} * 0.27)', 48)),
    note,
    group('night', awake(1.0), still(RX[0]), still(RX[1]), text(90, 296, 300, 90, template('%d:%s', HR, '[MINUTE_Z]'), 'ibm_plex_mono_regular', 74, '#ffE6DFD2'), alpha=0),
]
f.write('\n'.join(scene), look=0)
