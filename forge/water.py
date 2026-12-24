"""LUCENT · WATER: the hour runs out of the upper tank into the lower one, drop by drop. The owner's pick 04."""
from svg import *

f = Face('Lucent', 'Water', 'Water', 'The hour runs from the upper tank into the lower one.')
f.clock = 'DIGITAL'
BG, WATER, FG, SUB, DEEP = looks(f, [
    ('Paper', '#F4F1E9', '#8FC1DC', '#1D2329', '#6E716F', '#5E9EC3'), ('Pond', '#0F2419', '#2B6446', '#F1EAD7', '#86A28F', '#1E4C34'),
    ('Copper sea', '#0C292E', '#1C616C', '#F2B27C', '#79A3A8', '#134952'), ('Stone', '#D9D5CC', '#A9A190', '#141414', '#6A665C', '#8E8674'),
    ('Night', '#101423', '#2B3C74', '#EFD08A', '#8791B4', '#1E2A54')])
X, W, H = 78, 294, 152
T1, T2 = 52, 226  # tops of the tanks, on the 450 drawing
R = 24
rr = lambda y, d=0: f'M{X + R - d} {y - d}H{X + W - R + d}a{R} {R} 0 0 1 {R} {R}V{y + H - R + d}a{R} {R} 0 0 1 -{R} {R}H{X + R - d}a{R} {R} 0 0 1 -{R} -{R}V{y + R - d}a{R} {R} 0 0 1 {R} -{R}Z'
cover = svg(f, 'cover', f'<path fill-rule="evenodd" d="M-5 -5H455V455H-5Z{rr(T1)}{rr(T2)}" fill="#fff"/>', trim=False)
frame = svg(f, 'frame', f'<path d="{rr(T1)}{rr(T2)}" fill="none" stroke="#fff" stroke-width="4"/>')
pipe = svg(f, 'pipe', f'<path d="M216 {T1 + H}V{T2}M234 {T1 + H}V{T2}" stroke="#fff" stroke-width="4"/>')
shine = svg(f, 'shine', ''.join(f'<path d="M{X + 17} {y + 34}V{y + H - 44}" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".30"/>' for y in (T1, T2)))
wv = lambda ph: 'M-40 14' + ''.join(f'q{26} {-9 if (i + ph) % 2 == 0 else 9} 52 0' for i in range(9)) + 'V196H-40Z'
w1 = area(f, 'wave1', f'<path d="{wv(0)}" fill="#fff"/>', -36, 0, 420, 190)
w2 = area(f, 'wave2', f'<path d="{wv(1)}" fill="#fff"/>', -36, 0, 420, 190)
drop = svg(f, 'drop', '<path d="M225 214Q234 226 234 231A9 9 0 0 1 216 231Q216 226 225 214Z" fill="#fff"/>')
MIN = '[MINUTE_SECOND]'
FULL = H - 12


def tank(n, top, part):
    y = f'{(top + H - 4) * K:.1f} - {FULL * K:.1f} * {part}'
    place = lambda s: dict(s, x=round((X - 36) * K), y=-round(14 * K))
    return group(n, transform('y', y), group(n + 'b', sway('x', -26, 26, 3), sprite(place(w2), tintColor=DEEP), y=0), group(n + 'a', sway('x', 24, -24, 2), sprite(place(w1), tintColor=WATER), y=8))


Y0, Y1 = (T1 + H + 4) * K, (T2 + H - 10) * K
def fall(k):
    on = f'[SECOND] % 2 == {k}'
    end = f'({Y1 - Y0:.0f} - {FULL * K:.1f} * {MIN} / 60)'
    return group(f'fall{k}', glide('y', f'{on} ? {end} : 0', 0.9, 'EASE_IN'), transform('alpha', f'{on} ? 255 : 0'), put(drop, 225, (T1 + H + 4), tintColor=WATER))


SZ = 146
num = lambda y, body, fam, ink: text(round(X * K), round((y + H / 2) * K) - 88, round(W * K), 176, body, fam, SZ, ink)
done(f, [
    group('day', fade(), floor_(BG), tank('upper', T1, f'(1 - {MIN} / 60)'), rect(0, (T1 + H + 1) * K, 480, 480 - (T1 + H + 1) * K, BG), *[fall(k) for k in (0, 1)], tank('lower', T2, f'({MIN} / 60)'),
          num(T1, HH, 'archivo_700', FG), num(T2, MM, 'archivo_700', FG)),
    group('top', fade(), sprite(cover, tintColor=BG), sprite(shine), sprite(frame, tintColor=FG),
          rect(217 * K, (T1 + H - 3) * K, 16 * K, (T2 - T1 - H + 6) * K, BG), sprite(pipe, tintColor=FG)),
    note(f, 1, 'Below the tanks', 160, 416, 160, 32, 'archivo_600', 21, SUB, DAY, spacing=0.10),
    group('night', awake(1.0), num(T1, HH, 'archivo_500', '#ffDAD8D2'), num(T2, MM, 'archivo_500', '#ffDAD8D2'), sprite(frame, tintColor='#ff55585E'), alpha=0)])
