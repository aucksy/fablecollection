"""LUCENT · PENDULUMS: twelve pendulums swing one after the other, so a wave runs through them. The gold one is the hour. The owner's pick KN-07."""
from svg import *

f = Face('Lucent', 'Pendulums', 'Pendulums', 'A wave runs through twelve pendulums.')
f.clock = 'DIGITAL'
BG, BEAM, FG, SUB, ACC = looks(f, [
    ('Brass', '#0C0D12', '#343748', '#EFECE4', '#8B8E9E', '#E8B04B'), ('Copper', '#140D0B', '#43302A', '#F6E6DC', '#A58678', '#F0804A'),
    ('Sea glass', '#08130F', '#21433A', '#E4F5EC', '#749C8C', '#5CE0B2'), ('Iris', '#0E0C18', '#352F55', '#ECE8FA', '#8E86B4', '#A58BFF'),
    ('Chalk', '#EDE8DC', '#A9A08D', '#25272E', '#7D7768', '#D2502C')])
TOP = 66  # the beam, on the 450 drawing
N = 12
X = [71 + i * 28 for i in range(N)]
LEN = [96 + i * 8.6 for i in range(N)]
bar = svg(f, 'bar', f'<rect x="54" y="{TOP - 7}" width="342" height="13" rx="6.5" fill="#fff"/>')
rail = svg(f, 'rail', ''.join(f'<circle cx="{x}" cy="{TOP}" r="2.2" fill="#000" opacity=".55"/>' for x in X))
weight = svg(f, 'weight', '<g transform="translate(225 225)"><rect x="-13" y="-9" width="26" height="15" rx="3" fill="#fff"/></g>')
rod = [svg(f, f'rod{i}', f'<path d="M{x} {TOP}V{TOP + LEN[i]:.1f}" stroke="#fff" stroke-width="1.5"/>') for i, x in enumerate(X)]
ball = svg(f, 'ball', '<circle cx="225" cy="225" r="9.4" fill="#fff"/><path d="M225 215.6A9.4 9.4 0 0 1 225 234.4A14 14 0 0 0 225 215.6Z" fill="#000" opacity=".2"/>')
big = svg(f, 'ball_big', '<circle cx="225" cy="225" r="12.5" fill="#fff"/><circle cx="225" cy="225" r="18" fill="none" stroke="#fff" stroke-width="1.6" opacity=".55"/>')
H = '[HOUR_0_11]'  # the first pendulum is one o'clock, the last one twelve


def pend(i, still=False):
    x, y = X[i], TOP + LEN[i]
    me = f'{H} == {(i + 1) % 12}'
    s = f'floor(([SECOND] + {(6 - i % 6) % 6}) / 3) % 2 == 0 ? 15 : -15'
    kids = [sprite(rod[i], tintColor=SUB, alpha=190), put(ball, x, y, transform('alpha', f'{me} ? 0 : 255'), tintColor=FG), put(big, x, y, transform('alpha', f'{me} ? 255 : 0'), tintColor=ACC)]
    return about(f'p{i}', x, TOP, *([] if still else [glide('angle', s, 3, 'EASE_IN_OUT')]), *kids)


SZ = 128
done(f, [
    group('day', fade(), floor_(BG), text(30, 268, 420, 150, TIME, 'archivo_700', SZ, FG),
          *[pend(i) for i in range(N)], sprite(bar, tintColor=BEAM), sprite(rail),
          image(weight['res'], 0, round((TOP - 13) * K - weight['h'] / 2), weight['w'], weight['h'], transform('x', f'{66 * K:.0f} + {318 * K:.0f} * [BATTERY_PERCENT] / 100 - {weight["w"] / 2:.0f}'), tintColor=ACC)),
    note(f, 1, 'Below the time', 160, 408, 160, 32, 'archivo_600', 20, SUB, DAY, spacing=0.12),
    note(f, 2, 'Over the beam', 190, 20, 100, 28, 'archivo_600', 18, SUB, BATT, spacing=0.04),
    group('night', awake(1.0), text(30, 268, 420, 150, TIME, 'archivo_500', SZ, '#ffDEDCD4'), sprite(bar, tintColor=BEAM, alpha=160), *[group(f'n{i}', sprite(rod[i], tintColor=SUB, alpha=90), put(big, X[i], TOP + LEN[i], transform('alpha', f'{H} == {(i + 1) % 12} ? 220 : 0'), tintColor=ACC)) for i in range(N)], alpha=0)])
