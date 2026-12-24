"""LUCENT · SHUTTER: the blades of a camera. They breathe, and once a minute they blink. The owner's pick SERIES-4-CO-3."""
from svg import *

f = Face('Lucent', 'Shutter', 'Shutter', 'The blades of a camera. They blink once a minute.')
f.clock = 'DIGITAL'
BG, B1, B2, FG, ACC = looks(f, [
    ('Steel', '#0C0D10', '#414751', '#31363F', '#F2EFE7', '#D0A850'), ('Rust', '#120A08', '#8A3F28', '#6B2E1D', '#FBEBDF', '#FFB56B'),
    ('Deep sea', '#050E14', '#1F5670', '#174256', '#E8F4FA', '#6FD3EE'), ('Moss', '#0A0F09', '#46603C', '#34492D', '#EFF5E8', '#C6DF7A'),
    ('Plum', '#0F0812', '#66407A', '#4C2E5D', '#F6EAFB', '#F0A3D2')])
N, R0 = 6, 127  # six blades; how far the edge of each is from the middle (dial units)
SHUT, WIDE = 30, 137
RS = '([SECOND] == 59)'
where = f'{RS} ? {SHUT - R0} : (floor([SECOND] / 3) % 2 == 0 ? {WIDE - R0} : 0)'


def blade(i, part=False):
    c = B1 if i % 2 == 0 else B2
    x, w = (-260, 260 + 240) if part else (-260, 1000)
    y1 = 240 - R0  # the edge, for a blade at the top
    return group(f'b{i}{"x" if part else ""}', group('move', glide('y', f'0 - ({where})', 0.9, 'EASE_IN_OUT'), rect(x, y1 - 340, w, 340, c), rect(x, y1 - 3, w, 3, ACC), draw(x, y1 - 7, w, 4, f'<Rectangle x="0" y="0" width="{w}" height="4">{fillc("#66000000")}</Rectangle>')),
                 angle=i * 360 // N, pivotX=0.5, pivotY=0.5)


rim = svg(f, 'rim', '<circle cx="225" cy="225" r="211" fill="none" stroke="#fff" stroke-width="30"/>')
marks = svg(f, 'marks', ''.join(f'<path d="M225 {7 if i % 5 else 6}V{13 if i % 5 else 19}" stroke="#fff" stroke-width="{1.8 if i % 5 else 3.6}" opacity="{.5 if i % 5 else 1}" transform="rotate({i * 6} 225 225)"/>' for i in range(60)))
shade = svg(f, 'shade', '<circle cx="225" cy="225" r="194" fill="none" stroke="#000" stroke-width="10" opacity=".30"/>')
bead = svg(f, 'bead', '<circle cx="225" cy="12.5" r="6.4" fill="#fff"/>')
SZ = 86
done(f, [
    group('day', fade(), floor_(BG), text(100, 176, 280, 112, TIME, 'archivo_700', SZ, FG)),
    note(f, 1, 'Below the time', 180, 286, 120, 30, 'archivo_600', 20, ACC, DAY, spacing=0.06),
    group('iris', fade(), group('turnI', glide('angle', f'{RS} ? 34 : (floor([SECOND] / 3) % 2 == 0 ? 0 : 7)', 0.9, 'EASE_IN_OUT'), *[blade(i) for i in range(N)], blade(0, True), pivotX=0.5, pivotY=0.5),
          sprite(shade), sprite(rim, tintColor=BG), sprite(marks, tintColor=FG), group('run', turn(6), sprite(bead, tintColor=ACC), pivotX=0.5, pivotY=0.5)),
    group('night', awake(1.0), text(100, 176, 280, 112, TIME, 'archivo_500', SZ, '#ffE2DFD6'),
          *[group(f'e{i}', rect(240 - 78, 240 - 135, 156, 2.4, ACC), angle=i * 60, pivotX=0.5, pivotY=0.5) for i in range(6)], alpha=0)])
