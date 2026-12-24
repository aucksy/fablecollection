"""LUCENT · RIBBON: two silk ribbons, one for the hour and one for the minute, move like dancers. The owner's pick MV-09."""
from svg import *

f = Face('Lucent', 'Ribbon', 'Ribbon', 'Two ribbons dance round the time.')
f.clock = 'DIGITAL'
BG, FG, SUB, ACC, DARK = looks(f, [
    ('Gold', '#141110', '#EFE8DA', '#9A917F', '#D2AE62', '#231E19'), ('Rose', '#1B1214', '#F2E2DC', '#AC8A91', '#E8A0AE', '#2E1F23'),
    ('Blush', '#111011', '#ECE6E2', '#918A87', '#D9899C', '#201D1F'), ('Emerald', '#0D1511', '#EDE6D2', '#8C988A', '#67BE96', '#172720'),
    ('Lilac', '#141020', '#EAE2F2', '#9288AC', '#BCA0E8', '#221C39')])
glow_ = soft(f, 50, 44, 64)
R1, R2 = 'M44 96C150 60 240 110 250 180C258 240 210 260 170 246', 'M406 344C300 388 210 336 200 268C194 214 240 194 280 206'


def ribbon(k, d):
    silk = svg(f, f'silk{k}', f'<path d="{d}" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round"/>')
    edge = svg(f, f'edge{k}', f'<path d="{d}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".42" transform="translate(-1 -2.6)"/>')
    dark = svg(f, f'under{k}', f'<path d="{d}" fill="none" stroke="#000" stroke-width="2.4" stroke-linecap="round" opacity=".28" transform="translate(1 3.8)"/>')
    thin = svg(f, f'thin{k}', f'<path d="{d}" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>')
    return silk, edge, dark, thin


s1, s2 = ribbon(1, R1), ribbon(2, R2)
show = lambda s, c: [sprite(s[0], tintColor=c), sprite(s[2]), sprite(s[1])]
dance = lambda n, lo, hi, *k: about(n, 225, 225, sway('angle', lo, hi, 3), sway('x', -4 if lo < 0 else 4, 4 if lo < 0 else -4, 5), *k)
end = svg(f, 'end', '<circle cx="404" cy="345" r="6" fill="#fff"/><circle cx="404" cy="345" r="10" fill="none" stroke="#fff" stroke-width="1" opacity=".7"/>')
done(f, [
    group('day', fade(), floor_(BG), sprite(glow_, tintColor=DARK),
          dance('first', -2.6, 2.6, *show(s1, ACC)), dance('second', 2.6, -2.6, *show(s2, FG), sprite(end, sway('alpha', 90, 255, 1))),
          text(86, 126, 220, 128, HH, 'bodonimoda_600', 100, ACC, align='CENTER'), text(196, 212, 220, 128, MM, 'bodonimoda_400', 100, FG, align='CENTER')),
    note(f, 1, 'Below', 160, 416, 160, 28, 'archivo_600', 18, SUB, DAY, spacing=0.16),
    group('night', awake(1.0), sprite(s1[3], tintColor=ACC, alpha=190), sprite(s2[3], tintColor=FG, alpha=150),
          text(86, 126, 220, 128, HH, 'bodonimoda_400', 100, ACC), text(196, 212, 220, 128, MM, 'bodonimoda_400', 100, '#ffDCD8D0'), alpha=0)])
