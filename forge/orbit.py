"""LUCENT · ORBIT: a bright point circles the time once a minute. Three round fields show what you want. The owner's pick AP-02."""
from svg import *

f = Face('Lucent', 'Orbit', 'Orbit', 'A bright point circles the time once a minute.')
f.clock = 'DIGITAL'
BG, DISC, FG, SUB, ACC = looks(f, [
    ('Graphene', '#0B0C0E', '#1C1F24', '#ECEDEF', '#868A92', '#5CA8F2'), ('Aurora', '#0A1010', '#152821', '#E6F2EC', '#7EA091', '#5CE8A8'),
    ('Solar', '#120E08', '#2B1F10', '#F4EBDC', '#A8946E', '#F2B441'), ('Quartz', '#E8E7EA', '#D3D1DA', '#26242E', '#6A6775', '#6E4CE2'),
    ('Magma', '#120A0C', '#2A151A', '#F2E6E6', '#A08088', '#F25C5C')])
heart, step = icons(f, 'heart', 'steps')
R = 207
bead = svg(f, 'bead', f'<circle cx="225" cy="{225 - R}" r="14" fill="#fff" opacity=".22"/><circle cx="225" cy="{225 - R}" r="8" fill="#fff"/>')
tail, n = '', 60
for i in range(n):  # a tail that gets thin and dark
    a0, a1 = -90 * (i + 1.4) / n, -90 * i / n
    p = [(225 + R * math.sin(math.radians(d)), 225 - R * math.cos(math.radians(d))) for d in (a0, a1)]
    q = (1 - i / n)
    tail += f'<path d="M{p[0][0]:.2f} {p[0][1]:.2f}A{R} {R} 0 0 1 {p[1][0]:.2f} {p[1][1]:.2f}" fill="none" stroke="#fff" stroke-width="{1.4 + 4.6 * q:.2f}" opacity="{q ** 1.5:.3f}"/>'
tail = svg(f, 'tail', tail)
D = 116  # the round fields
spot = ((240, 104), (134, 350), (346, 350))
gauge = lambda i, v: [group(f'track{i}', arc(*spot[i], D / 2 + 3, -140, 140, SUB, 5), alpha=80), arc(*spot[i], D / 2 + 3, -140, -140, ACC, 5, end=f'-140 + 280 * {v}')]
fld = lambda i, body, ic, name: note(f, i + 1, name, spot[i][0] - D / 2, spot[i][1] - D / 2, D, D, 'outfit_600', 28, FG, body, icon=ic, tint=ACC, stack=True, under=pill(D, D, DISC))
SZ = 116
done(f, [
    group('day', fade(), floor_(BG), group('ring', arc(240, 240, R * K, 0, 360, SUB, 1.6, cap='BUTT'), alpha=120),
          group('run', turn(6), sprite(tail, tintColor=ACC), sprite(bead, tintColor=ACC), pivotX=0.5, pivotY=0.5),
          group('gauges', *gauge(1, 'clamp(([HEART_RATE] - 40) / 140, 0, 1)'), *gauge(2, GOAL)),
          text(20, 160, 440, 136, TIME, 'outfit_600', SZ, FG, spacing=-0.01)),
    note(f, 1, 'Top', spot[0][0] - D / 2, spot[0][1] - D / 2, D, D, 'outfit_600', 27, FG, up(template('%s %d', '[DAY_OF_WEEK_S]', '[DAY]')), under=pill(D, D, DISC), pad=8),
    fld(1, PULSE_, heart, 'Left'), fld(2, STEPS, step, 'Right'),
    group('night', awake(1.0), arc(240, 240, R * K, 0, 360, '#ff26282D', 1.6, cap='BUTT'), text(20, 160, 440, 136, TIME, 'outfit_300', SZ, '#ffE2E4E8', spacing=-0.01),
          group('mn', transform('angle', '[MINUTE] * 6'), sprite(bead, tintColor=ACC, alpha=210), pivotX=0.5, pivotY=0.5), alpha=0)])
