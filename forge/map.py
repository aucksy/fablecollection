"""LUCENT · MAP: a map of a mountain. Your steps climb the dotted path to the top. The owner's pick TE-05."""
import cv2
from svg import *

f = Face('Lucent', 'Map', 'Map', 'Your steps climb the path to the top.')
BG, LINE, FG, SUB, ACC = looks(f, [
    ('Basecamp', '#171409', '#4F4728', '#F2EAD5', '#A89A6E', '#EE8A4E'), ('Alpine', '#EDF0EA', '#B4C1B7', '#22302B', '#64756C', '#B8403C'),
    ('Rainforest', '#0B1810', '#2A4D36', '#E2F0E3', '#7E9E86', '#E3C983'), ('Slate', '#16191F', '#3A424E', '#ECEEF2', '#8C94A2', '#62B8E4'),
    ('Ember', '#1B100A', '#57341F', '#F5E6D8', '#A98A72', '#F0652F')])
S = 3
yy, xx = np.mgrid[0:540 * S, 0:540 * S] / S - 45  # a little larger than the dial, so the map can drift
hill = lambda x, y, sx, sy, a_, t=0: a_ * np.exp(-((((xx - x) * math.cos(t) + (yy - y) * math.sin(t)) / sx) ** 2 + ((-(xx - x) * math.sin(t) + (yy - y) * math.cos(t)) / sy) ** 2))
TOPX, TOPY = 300, 132
z = (hill(TOPX, TOPY, 92, 70, 1.0, .5) + hill(TOPX + 6, TOPY + 4, 30, 24, .34) + hill(190, 210, 120, 74, .42, -.6) + hill(110, 330, 86, 70, .46, .3) + hill(360, 330, 100, 74, .40, -.4) + hill(60, 120, 70, 90, .34) +
     .035 * np.sin(xx / 21 + np.sin(yy / 33) * 1.3) * np.cos(yy / 25 + np.sin(xx / 41)))
paths = [], []
for i in range(1, 24):
    lv = i * .062
    cs, _ = cv2.findContours((z > lv).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    for c in cs:
        if len(c) < 60 * S:
            continue
        p = c[:, 0, :].astype(np.float32) / S - 45
        k = 6 * S
        p = np.stack([np.convolve(np.r_[p[-k:, j], p[:, j], p[:k, j]], np.ones(k) / k, 'same')[k:-k] for j in (0, 1)], 1)[::2 * S]
        paths[i % 4 == 0].append('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + 'Z')
B = (-44, -44, 538, 538)
c1 = area(f, 'lines', f'<path d="{"".join(paths[0])}" fill="none" stroke="#fff" stroke-width="1.5"/>', *B)
c2 = area(f, 'lines_strong', f'<path d="{"".join(paths[1])}" fill="none" stroke="#fff" stroke-width="2.8"/>', *B)
# the path: from the lower left to the top
pts = np.array([(96, 372), (132, 352), (150, 316), (186, 300), (190, 264), (154, 244), (148, 206), (180, 182), (216, 176), (252, 160), (274, 172), (TOPX, TOPY + 14)], np.float32)
t = np.linspace(0, len(pts) - 1, 400)
P0 = np.pad(pts, ((1, 1), (0, 0)), 'edge')
i0 = np.minimum(t.astype(int), len(pts) - 2)
u = (t - i0)[:, None]
a_, b_, c_, d_ = (P0[i0 + j] for j in range(4))
cur = .5 * (2 * b_ + (c_ - a_) * u + (2 * a_ - 5 * b_ + 4 * c_ - d_) * u ** 2 + (3 * b_ - a_ - 3 * c_ + d_) * u ** 3)
L = np.r_[0, np.cumsum(np.hypot(*np.diff(cur, axis=0).T))]
N = 24
way = [(float(np.interp(s, L, cur[:, 0])), float(np.interp(s, L, cur[:, 1]))) for s in np.linspace(0, L[-1] - 12, N)]
trail = svg(f, 'trail', ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#fff"/>' for x, y in way))
dot = svg(f, 'dot', '<circle cx="225" cy="225" r="4.4" fill="#fff"/>')
me = svg(f, 'me', '<circle cx="225" cy="225" r="13" fill="#fff" opacity=".28"/><circle cx="225" cy="225" r="7.4" fill="#fff"/>')
peak = svg(f, 'peak', f'<path d="M{TOPX} {TOPY - 14}L{TOPX + 14} {TOPY + 10}H{TOPX - 14}Z" fill="#fff"/>')
hrs = svg(f, 'hours', ''.join(f'<path d="M225 {6 if i % 3 else 5}V{25 if i % 3 else 33}" stroke="#fff" stroke-width="{5 if i % 3 else 8}" transform="rotate({i * 30} 225 225)"/>' for i in range(12)))
rim = svg(f, 'rim', '<circle cx="225" cy="225" r="215" fill="none" stroke="#fff" stroke-width="22"/>')
mins = svg(f, 'minutes', ''.join(f'<path d="M225 7V16" stroke="#fff" stroke-width="2" transform="rotate({i * 6} 225 225)"/>' for i in range(60) if i % 5))


def hand_(k, tipy, w):
    p = f'<rect x="{225 - w / 2}" y="{tipy}" width="{w}" height="{225 - 18 - tipy}" rx="{w / 3:.1f}" fill="#fff"/><path d="M225 225V200" stroke="#fff" stroke-width="5"/>'
    return svg(f, k, p), svg(f, k + '_edge', f'<rect x="{225 - w / 2 - 3}" y="{tipy - 3}" width="{w + 6}" height="{231 - 18 - tipy}" rx="{w / 3 + 3:.1f}" fill="#000" opacity=".42"/>')


hh, hhe = hand_('hour', 112, 15)
mm, mme = hand_('minute', 44, 11)
ss = svg(f, 'second', '<path d="M225 258V34" stroke="#fff" stroke-width="2.8" stroke-linecap="round"/><circle cx="225" cy="225" r="9" fill="#fff"/>')
pin = svg(f, 'pin', '<circle cx="225" cy="225" r="3.4" fill="#000" opacity=".6"/>')
go = lambda n, deg, *k: group(n, deg if '<' in deg else transform('angle', deg), *k, pivotX=0.5, pivotY=0.5)
step, bolt = icons(f, 'steps', 'bolt')
AT = f'floor({GOAL} * {N - 1})'
done(f, [
    group('day', fade(), floor_(BG),
          sprite(c1, tintColor=LINE), sprite(c2, tintColor=LINE), sprite(trail, tintColor=SUB, alpha=150),
          *[group(f'w{i}', transform('alpha', f'{AT} &gt;= {i} ? 255 : 0'), put(dot, x, y, tintColor=ACC)) for i, (x, y) in enumerate(way)],
          group('beat', sway('alpha', 120, 255, 1), *[group(f'm{i}', transform('alpha', f'{AT} == {i} ? 255 : 0'), put(me, x, y, tintColor=FG)) for i, (x, y) in enumerate(way)]),
          sprite(peak, tintColor=ACC), sprite(rim, tintColor=BG), sprite(mins, tintColor=SUB), sprite(hrs, tintColor=FG)),
    note(f, 1, 'Lower right, above', 262, 300, 138, 42, 'archivo_700', 22, FG, STEPS, icon=step, tint=ACC, pad=14, under=pill(138, 42, BG, line(SUB, 1.8))),
    note(f, 2, 'Lower right, below', 262, 350, 118, 42, 'archivo_700', 21, FG, DAY, under=pill(118, 42, BG, line(SUB, 1.8)), pad=6),
    group('hands', fade(), go('hG', HOUR_DEG, sprite(hhe), sprite(hh, tintColor=FG)), go('mG', MIN_DEG, sprite(mme), sprite(mm, tintColor=FG)), go('sG', turn(6), sprite(ss, tintColor=ACC)), sprite(pin)),
    group('night', awake(1.0), sprite(c2, tintColor=LINE, alpha=130), sprite(rim, tintColor='#ff000000'), sprite(hrs, tintColor='#ff6A675E'), sprite(peak, tintColor=ACC, alpha=200),
          go('hN', HOUR_DEG, sprite(hhe), sprite(hh, tintColor='#ffD0CCC0')), go('mN', '[MINUTE] * 6', sprite(mme), sprite(mm, tintColor='#ffD0CCC0')), alpha=0)])
