"""LUCENT · NECKLACE: two chains of pearls and a cut stone that carries the time. Twelve drops are the hours. The owner's pick MV-02."""
from svg import *

f = Face('Lucent', 'Necklace', 'Necklace', 'The time hangs on a chain of pearls.')
f.clock = 'DIGITAL'
BG, FG, SUB, ACC, DARK = looks(f, [
    ('Rose gold', '#191113', '#EFC3B2', '#AD8A80', '#E8A188', '#2A1E20'), ('Silver', '#101216', '#E3E7EE', '#8F95A0', '#C3CBD8', '#1E222A'),
    ('Emerald', '#0D1512', '#D9E6DD', '#82998B', '#CBA95C', '#182720'), ('Diamond', '#0D0D10', '#EEEEF2', '#8A8A93', '#D8D8E4', '#1C1C23'),
    ('Sapphire', '#0C1220', '#D6DFF2', '#8090B2', '#6F92EE', '#16203A')])
glow_ = soft(f, 46, 36, 70)
P1, P2 = 'M62 22Q225 118 388 22', 'M36 54Q225 186 414 54'
ch1 = svg(f, 'chain1', f'<path d="{P1}" fill="none" stroke="#fff" stroke-width="3.8" stroke-linecap="round" stroke-dasharray=".1 9" opacity=".8"/>')
ch2 = svg(f, 'chain2', f'<path d="{P2}" fill="none" stroke="#fff" stroke-width="4.4" stroke-linecap="round" stroke-dasharray=".1 9.4" opacity=".95"/>')
star = svg(f, 'star', '<g transform="translate(225 225)" fill="#fff"><circle r="13" opacity=".22"/><circle r="5"/><path d="M0-15L1.3 0L0 15L-1.3 0ZM-15 0L0-1.3L15 0L0 1.3Z"/></g>')
drop = svg(f, 'drop', '<ellipse cx="225" cy="19" rx="5.4" ry="12.5" fill="#fff"/>')
big = svg(f, 'drop_big', '<ellipse cx="225" cy="24" rx="8.5" ry="19" fill="#fff"/>')
S = '225,122 320,240 225,372 130,240'
stone = svg(f, 'stone', f'<polygon points="{S}" fill="#fff"/>')
cutL = svg(f, 'stone_line', f'<path d="M225 104V122" stroke="#fff" stroke-width="2"/><polygon points="{S}" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>'
           '<path d="M225 122V372M130 240H320M178 181L272 306M272 181L178 306" stroke="#fff" stroke-width=".9" opacity=".42" fill="none"/>')
fac = [svg(f, f'facet{i}', f'<polygon points="{p}" fill="#fff"/>') for i, p in enumerate(('225,122 225,240 178,181', '225,122 272,181 225,240', '320,240 225,240 272,181', '225,372 225,240 272,306', '130,240 178,306 225,240'))]
H = '[HOUR_0_11]'
T10 = f'({NEXT} % 12)'
u = f'({T10} / 11)'
shine = [glide('alpha', f'([SECOND] + {i * 2}) % 10 &lt; 2 ? 44 : 6', 1.6, 'EASE_IN_OUT') for i in range(5)]
swing = lambda *k: about('swing', 225, 96, sway('angle', -1.6, 1.6, 3), *k)
done(f, [
    group('day', fade(), floor_(BG), sprite(glow_, tintColor=DARK),
          *[group(f'h{i}', sprite(drop, transform('alpha', f'{H} == {i} ? 0 : 95'), tintColor=FG), sprite(big, transform('alpha', f'{H} == {i} ? 255 : 0'), tintColor=ACC), angle=i * 30, pivotX=0.5, pivotY=0.5) for i in range(12)],
          sprite(ch1, tintColor=FG), sprite(ch2, tintColor=FG),
          image(star['res'], 0, 0, star['w'], star['h'], glide('x', f'{36 * K - star["w"] / 2:.1f} + {378 * K:.1f} * {u}'), glide('y', f'{54 * K - star["h"] / 2:.1f} + {264 * K:.1f} * {u} * (1 - {u})'),
                transform('alpha', f'{T10} == 0 ? 0 : 255'), tintColor=ACC),
          swing(sprite(stone, tintColor=DARK), *[sprite(s, m, tintColor=ACC) for s, m in zip(fac, shine)], sprite(cutL, tintColor=ACC), text(130, 214, 220, 84, TIME, 'bodonimoda_600', 60, FG))),
    note(f, 1, 'Below the stone', 170, 402, 140, 28, 'archivo_600', 18, SUB, DAY, spacing=0.1),
    group('night', awake(1.0), sprite(cutL, tintColor=ACC, alpha=170), sprite(ch2, tintColor=FG, alpha=110), text(130, 214, 220, 84, TIME, 'bodonimoda_400', 60, '#ffEDE6E2'), alpha=0)])
