"""LUCENT · MAGNOLIA: a flower from above. Its petals are the hours, a thin line on the edge is the minutes. The owner's pick MV-01."""
from svg import *

f = Face('Lucent', 'Magnolia', 'Magnolia', 'A petal opens with each hour.')
f.clock = 'DIGITAL'
BG, FG, SUB, ACC, DARK = looks(f, [
    ('Blush', '#201216', '#EFC9CE', '#A8818C', '#E77A8B', '#2B181D'), ('Ivory', '#F1EBDF', '#4A452F', '#8A836B', '#B4562F', '#E4DCC8'),
    ('Midnight', '#0E1120', '#C7CCF0', '#8086A8', '#9D8CE8', '#171B31'), ('Sage', '#16201A', '#D9E4D2', '#8A9E8E', '#A8C686', '#1F2C23'),
    ('Noir rose', '#120E0F', '#E8E2DC', '#948C84', '#C4374F', '#1C1618')])
H = '[HOUR_1_12]'
glow_ = soft(f, 50, 50, 62)
pet = svg(f, 'petal', '<ellipse cx="225" cy="88" rx="17.5" ry="47" fill="#fff" opacity=".94"/>')
rib = svg(f, 'rib', '<path d="M225 134V52" stroke="#fff" stroke-width="1.6"/>')
gone = svg(f, 'gone', '<ellipse cx="225" cy="88" rx="17" ry="46" fill="none" stroke="#fff" stroke-width="1.3" stroke-dasharray="3 4" opacity=".6"/>')
tip = svg(f, 'tip', '<ellipse cx="225" cy="17" rx="5" ry="9.5" transform="rotate(94 225 17)" fill="#fff"/>')
fall = svg(f, 'fall', '<ellipse cx="318" cy="94" rx="6.5" ry="16" transform="rotate(120 318 94)" fill="#fff"/>')
wind = lambda i: glide('angle', f'floor(([SECOND] + {i % 6}) / 3) % 2 == 0 ? {i * 30 + 2:g} : {i * 30 - 2:g}', 3, 'EASE_IN_OUT')


def petal(i):
    on = f'{H} &gt;= {i}'
    grow = [glide(t, f'{on} ? 1 : 0.4', 1.6, 'EASE_OUT') for t in ('scaleX', 'scaleY')]
    return group(f'petal{i}', wind(i), sprite(gone, transform('alpha', f'{on} ? 0 : 255'), tintColor=SUB),
                 group('open', *grow, glide('alpha', f'{on} ? 255 : 0', 0.8), sprite(pet, tintColor=FG), sprite(rib, tintColor=DARK),
                       sprite(rib, transform('alpha', f'{H} == {i} ? 255 : 0'), tintColor=ACC), pivotX=0.5, pivotY=0.5), pivotX=0.5, pivotY=0.5)


M6 = '([MINUTE] * 6 + [SECOND] * 0.1)'
date = note(f, 1, 'Under the time', 170, 268, 140, 28, 'archivo_600', 18, SUB, DAY, spacing=0.1)
line_ = svg(f, 'petal_line', '<ellipse cx="225" cy="88" rx="16" ry="46" fill="none" stroke="#fff" stroke-width="1.5"/>')
done(f, [
    group('day', fade(), floor_(BG), sprite(glow_, tintColor=DARK), arc(240, 240, 222, 0, 1, ACC, 2.8, end=f'1 + {M6}'),
          spin('tipTurn', M6, sprite(tip, tintColor=ACC)),
          group('drift', sway('x', 0, 26, 6), sway('y', 0, 16, 5), sprite(fall, tintColor=FG, alpha=120)),
          *[petal(i) for i in range(1, 13)],
          disc(240, 240, 82, DARK), arc(240, 240, 82, 0, 360, SUB, 1.2, cap='BUTT'), arc(240, 240, 75, 0, 360, ACC, 0.9, cap='BUTT'),
          text(150, 194, 180, 76, TIME, 'bodonimoda_600', 53, FG)),
    date,
    group('night', awake(1.0), *[group(f'line{i}', transform('alpha', f'{H} &gt;= {i} ? 210 : 0'), sprite(line_, tintColor=FG), angle=i * 30, pivotX=0.5, pivotY=0.5) for i in range(1, 13)],
          text(150, 200, 180, 80, TIME, 'bodonimoda_400', 53, '#ffE8E2DC'), alpha=0)])
