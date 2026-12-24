"""LUCENT · PEARLS: a string of sixty pearls. Each minute adds one, and a shine goes round with the second. The owner's pick MV-06."""
from svg import *

f = Face('Lucent', 'Pearls', 'Pearls', 'Each minute adds one more pearl.')
f.clock = 'DIGITAL'
BG, FG, SUB, ACC, DARK = looks(f, [
    ('Rose', '#1C1216', '#F2DCE2', '#AC8898', '#D9A45B', '#2C1C23'), ('Ivory', '#F0EAE0', '#3A342B', '#857D6C', '#B0763B', '#DFD5C4'),
    ('Tahiti', '#101416', '#D8E2E4', '#82949A', '#8FB6A8', '#1A2427'), ('Gold', '#171207', '#F0E5CE', '#A69A7A', '#D8B054', '#261E10'),
    ('Midnight', '#0D1120', '#DDE3F2', '#8590AE', '#A8B8E8', '#171E38')])
glow_ = soft(f, 50, 42, 64)
LIT = '<radialGradient id="p" cx="36%" cy="32%" r="74%"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#F1E3E4"/><stop offset="1" stop-color="#8F7F86"/></radialGradient>'
small = svg(f, 'pearl', '<circle cx="225" cy="30" r="7.6" fill="url(#p)"/>', LIT)
large = svg(f, 'pearl_big', '<circle cx="225" cy="30" r="10" fill="url(#p)"/>', LIT)
empty = svg(f, 'empty', ''.join(f'<circle cx="225" cy="30" r="{8 if i % 5 == 0 else 6}" fill="none" stroke="#fff" stroke-width="1" transform="rotate({i * 6} 225 225)"/>' for i in range(60)))
shine = svg(f, 'shine', '<circle cx="225" cy="30" r="17" fill="url(#s)"/><circle cx="225" cy="30" r="3.4" fill="#fff"/>', '<radialGradient id="s"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
ring_ = svg(f, 'ring', '<circle cx="225" cy="30" r="13" fill="none" stroke="#fff" stroke-width="1.6"/>')
aodr = svg(f, 'aod_pearl', '<circle cx="225" cy="30" r="4.6" fill="#fff"/>')
steps, = icons(f, 'steps')


def pearl(i):
    on = f'[MINUTE] &gt;= {i}'
    return group(f'p{i}', glide('alpha', f'{on} ? 255 : 0', 0.8), glide('y', f'{on} ? 0 : 30', 0.8, 'EASE_OUT') if i else '', sprite(large if i % 5 == 0 else small), w=480, h=480)


wear = lambda i, *k: group(f'at{i}', *k, angle=i * 6, pivotX=0.5, pivotY=0.5)
done(f, [
    group('day', fade(), floor_(BG), sprite(glow_, tintColor=DARK), sprite(empty, tintColor=SUB, alpha=95),
          *[wear(i, pearl(i)) for i in range(60)],
          spin('newest', '[MINUTE] * 6', sprite(ring_, sway('alpha', 60, 255, 2), tintColor=ACC)),
          group('goes', turn(6), sprite(shine), pivotX=0.5, pivotY=0.5),
          arc(240, 240, 138, 0, 360, SUB, 1, cap='BUTT'),
          text(110, 176, 260, 100, TIME, 'bodonimoda_600', 74, FG)),
    note(f, 1, 'Under the time', 160, 280, 160, 30, 'archivo_600', 19, SUB, DAY, spacing=0.12),
    note(f, 2, 'Above the time', 196, 143, 110, 26, 'archivo_600', 18, ACC, STEPS, icon=steps),
    group('night', awake(1.0), *[wear(i, sprite(aodr, transform('alpha', f'[MINUTE] &gt;= {i} ? 170 : 0'), tintColor=FG)) for i in range(0, 60, 5)],
          text(110, 176, 260, 100, TIME, 'bodonimoda_400', 74, '#ffEDE6E6'), alpha=0)])
