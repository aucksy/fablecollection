"""LUCENT · RECORD: the time is on the label. The arm crosses the record once an hour. The owner's pick PROPOSAL-07-1."""
from svg import *

f = Face('Lucent', 'Record', 'Record', 'The arm crosses the record once an hour.')
f.clock = 'DIGITAL'
BG, VINYL, LABEL, INK, ACC = looks(f, [
    ('Red label', '#0E0C0A', '#211C18', '#B8412D', '#FBEFE0', '#FFB454'), ('Cobalt', '#0A0D15', '#181E2B', '#2A5BC4', '#EEF3FF', '#FFC857'),
    ('Mustard', '#12100A', '#221E14', '#DDA531', '#231A08', '#F2623F'), ('Mint', '#0A110E', '#17231D', '#3FA886', '#08201A', '#FF9478'),
    ('Cream', '#E9DFCB', '#1D1B1E', '#E0673F', '#FFF4E4', '#C24A24')])
R, RL = 188, 115  # the record and its label, on the 450 drawing
vinyl = svg(f, 'vinyl', f'<circle cx="225" cy="225" r="{R}" fill="#fff"/>')
groove = svg(f, 'groove', ''.join(f'<circle cx="225" cy="225" r="{r}" fill="none" stroke="#fff" stroke-width="{w}" opacity="{o}"/>' for r, w, o in
                                  [(124 + i * 4.4, 1.1, .10 + .05 * (i % 3 == 0)) for i in range(14)] + [(R - 1, 1.6, .22), (150, 2.6, .05), (172, 2.6, .05)]))


def fan(a0, half, q):
    n = 14
    s = ''
    for i in range(n):
        h = half * (1 - i / n)
        p = [(225 + R * math.sin(math.radians(a0 + d)), 225 - R * math.cos(math.radians(a0 + d))) for d in (-h, h)]
        s += f'<path d="M225 225L{p[0][0]:.1f} {p[0][1]:.1f}A{R} {R} 0 0 1 {p[1][0]:.1f} {p[1][1]:.1f}Z" fill="#fff" opacity="{q / n:.4f}"/>'
    return s


sheen = svg(f, 'sheen', fan(-46, 30, .20) + fan(134, 30, .20) + fan(-8, 12, .08) + fan(172, 12, .08))
label = svg(f, 'label', f'<circle cx="225" cy="225" r="{RL}" fill="#fff"/>')
rim = svg(f, 'label_rim', f'<circle cx="225" cy="225" r="{RL - 1}" fill="none" stroke="#000" stroke-width="2.4" opacity=".28"/>')
marks = svg(f, 'marks', f'<g fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round">' + ''.join(f'<path d="M225 {225 - RL + 11}A{RL - 11} {RL - 11} 0 0 1 {225 + (RL - 11) * math.sin(math.radians(d)):.1f} {225 - (RL - 11) * math.cos(math.radians(d)):.1f}" transform="rotate({r} 225 225)"/>' for r, d in ((0, 46), (120, 24), (180, 62), (282, 18))) + '</g>')
hole = svg(f, 'hole', '<circle cx="225" cy="225" r="6.5" fill="#fff"/>')
dot = svg(f, 'dot', f'<circle cx="225" cy="{225 - R - 11}" r="6.5" fill="#fff"/>')
PX, PY, LEN = 368, 82, 146  # the foot of the arm and its length
d_ = math.hypot(PX - 225, PY - 225)
turn_ = lambda r: 45 - math.degrees(math.acos((d_ * d_ + LEN * LEN - r * r) / (2 * d_ * LEN)))  # so that the needle is r away from the middle
A0, A1 = turn_(R - 12), turn_(RL + 15)
print('arm', round(A0, 1), round(A1, 1))
arm = svg(f, 'arm', f'<path d="M{PX} {PY}V{PY + LEN - 22}" stroke="#fff" stroke-width="7" stroke-linecap="round"/><rect x="{PX - 10}" y="{PY + LEN - 28}" width="20" height="32" rx="5" fill="#fff"/>')
armS = svg(f, 'arm_shade', f'<g opacity=".34"><path d="M{PX + 5} {PY + 6}V{PY + LEN - 16}" stroke="#000" stroke-width="8" stroke-linecap="round"/><rect x="{PX - 5}" y="{PY + LEN - 22}" width="20" height="32" rx="5" fill="#000"/></g>')
foot = svg(f, 'foot', f'<circle cx="{PX}" cy="{PY}" r="22" fill="#fff"/>')
footR = svg(f, 'foot_ring', f'<circle cx="{PX}" cy="{PY}" r="21" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="{PX}" cy="{PY}" r="9" fill="#fff"/>')
METAL = '#ffD6C6AC'
where = f'{A0:.2f} + ({A1 - A0:.2f}) * [MINUTE_SECOND] / 60'
SZ = 62
done(f, [
    group('day', fade(), floor_(BG), sprite(vinyl, tintColor=VINYL), sprite(groove), group('sheenG', sway('angle', -4, 4, 3), sprite(sheen), pivotX=0.5, pivotY=0.5),
          sprite(label, tintColor=LABEL), sprite(rim), group('labelG', turn(72), sprite(marks, tintColor=INK, alpha=85), pivotX=0.5, pivotY=0.5), sprite(hole, tintColor=BG),
          text(110, 238, 260, 92, TIME, 'ibm_plex_mono_semibold', SZ, INK, spacing=-0.02),
          group('second', turn(6), sprite(dot, tintColor=ACC), pivotX=0.5, pivotY=0.5),
          sprite(foot, tintColor=VINYL), sprite(footR, tintColor=METAL),
          about('armG', PX, PY, transform('angle', where), sprite(armS), sprite(arm, tintColor=METAL))),
    note(f, 1, 'On the label', 165, 172, 150, 36, 'barlow_condensed_bold', 27, INK, DAY, spacing=0.08),
    group('night', awake(1.0), arc(240, 240, RL * K, 0, 360, LABEL, 2.4, cap='BUTT'), arc(240, 240, R * K, 0, 360, '#ff2C2824', 2, cap='BUTT'), arc(240, 240, 158 * K, 0, 360, '#ff1C1916', 2, cap='BUTT'),
          text(110, 238, 260, 92, TIME, 'ibm_plex_mono_medium', SZ, '#ffEDE3D6', spacing=-0.02), about('armN', PX, PY, transform('angle', where), sprite(arm, tintColor='#ff6E6557')), alpha=0)])
