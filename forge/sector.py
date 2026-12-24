"""LUCENT · SECTOR: fine rings, slim hands and two small fields, like a dial from the thirties. The owner's pick AT-02."""
from svg import *

f = Face('Lucent', 'Sector', 'Sector', 'Fine rings and slim hands.')
RIM, DIAL, FG, SUB, ACC = looks(f, [
    ('Porcelain', '#E4E1D8', '#F6F4EF', '#17171A', '#77736A', '#B0413E'), ('Anthracite', '#0E0E10', '#1C1C20', '#EDEBE6', '#8F8C85', '#DDA845'),
    ('Sage', '#CDD4C3', '#EBEFE4', '#222D26', '#6B7469', '#2F6A4C'), ('Ivory noir', '#0D0D0F', '#EFE9DA', '#1A1A1C', '#777266', '#9A2F2B'),
    ('Copper', '#140D0A', '#241814', '#F1E5DB', '#A08D84', '#D5835F')])
ray = lambda d, r0, r1, w: f'<path d="M225 {225 - r0}V{225 - r1}" stroke-width="{w}" transform="rotate({d} 225 225)"/>'
plate = svg(f, 'plate', '<circle cx="225" cy="225" r="216" fill="#fff"/>')
track = svg(f, 'track', '<g fill="none" stroke="#fff"><circle cx="225" cy="225" r="206" stroke-width="1.8"/><circle cx="225" cy="225" r="190" stroke-width="1.8"/><circle cx="225" cy="225" r="150" stroke-width="1.6"/>' +
            ''.join(ray(i * 6, 190, 206, 1.5) for i in range(60) if i % 5) + ''.join(ray(i * 30, 172 if i % 6 else 184, 206, 4.4) for i in range(12)) + '</g>')
cross = svg(f, 'cross', '<g stroke="#fff" stroke-width="1.4" fill="none" opacity=".6"><path d="M225 98V352M168 225H282"/></g>')
num = lambda s, y, fam, ink: text(170, round(y * K) - 40, 140, 80, template('%d', s), 'marcellus_400', 60, ink)
nums = lambda ink: [num('12', 81, '', ink), num('6', 372, '', ink)]
hands_ = {}
for k, tip, mid, w, t_ in (('hour', 96, 152, 11, 4.4), ('minute', 30, 116, 9, 3.6)):
    hands_[k] = (svg(f, k, f'<path d="M225 236V{tip}" stroke="#fff" stroke-width="{t_}" stroke-linecap="round"/><rect x="{225 - w / 2}" y="{mid}" width="{w}" height="{206 - mid}" rx="2.5" fill="#fff"/>'),
                 svg(f, k + '_shade', f'<g opacity=".20"><path d="M225 236V{tip}" stroke="#000" stroke-width="{t_ + 1.6}" stroke-linecap="round"/><rect x="{224 - w / 2}" y="{mid}" width="{w + 2}" height="{206 - mid}" rx="2.5" fill="#000"/></g>'))
ss = svg(f, 'second', '<path d="M225 268V34" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/><circle cx="225" cy="225" r="7.4" fill="#fff"/>')
pin = svg(f, 'pin', '<circle cx="225" cy="225" r="3" fill="#fff"/>')
step, bolt = icons(f, 'steps', 'bolt')
go = lambda n, deg, *k, **kw: group(n, deg if '<' in deg else transform('angle', deg), *k, pivotX=0.5, pivotY=0.5, **kw)
D = 94
spot = ((122, 240), (358, 240))
ring = lambda i, v: [arc(*spot[i], D / 2 + 4, 0, 360, SUB, 1.6, cap='BUTT'), arc(*spot[i], D / 2 - 3, -140, -140, ACC, 4.4, end=f'-140 + 280 * {v}')]
fld = lambda i, body, ic, name: note(f, i + 1, name, spot[i][0] - 42, spot[i][1] - 44, 84, 88, 'archivo_600', 23, FG, body, icon=ic, tint=SUB, stack=True)
done(f, [
    group('day', fade(), floor_(RIM), sprite(plate, tintColor=DIAL), sprite(cross, tintColor=SUB), sprite(track, tintColor=FG), *[disc(240, 81 * K, 44, DIAL), disc(240, 372 * K, 34, DIAL)], *nums(FG),
          *[disc(*s, D / 2 + 4, DIAL) for s in spot], *ring(0, GOAL), *ring(1, '[BATTERY_PERCENT] / 100')),
    fld(0, STEPS, step, 'Left'), fld(1, BATT, bolt, 'Right'),
    note(f, 3, 'Over the six', 185, 312, 110, 28, 'archivo_600', 19, SUB, DAY, spacing=0.06),
    group('hands', fade(), go('hs', HOUR_DEG, sprite(hands_['hour'][1]), x=2, y=4), go('hG', HOUR_DEG, sprite(hands_['hour'][0], tintColor=FG)), go('ms', MIN_DEG, sprite(hands_['minute'][1]), x=3, y=5), go('mG', MIN_DEG, sprite(hands_['minute'][0], tintColor=FG)),
          go('sG', turn(6), sprite(ss, tintColor=ACC)), sprite(pin, tintColor=DIAL)),
    group('night', awake(1.0), sprite(track, tintColor='#ff55534E'), *[disc(240, 81 * K, 44, '#ff000000'), disc(240, 372 * K, 34, '#ff000000')], *nums('#ff9A968C'),
          go('hN', HOUR_DEG, sprite(hands_['hour'][0], tintColor='#ffDEDBD3')), go('mN', '[MINUTE] * 6', sprite(hands_['minute'][0], tintColor='#ffDEDBD3')), alpha=0)])
