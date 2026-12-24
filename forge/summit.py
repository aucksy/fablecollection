"""LUCENT · SUMMIT: a clear dial for outdoors, with large figures and broad hands. The owner's pick TE-01."""
from svg import *

f = Face('Lucent', 'Summit', 'Summit', 'Large figures and broad hands for outdoors.')
BG, DIM, FG, SUB, ACC = looks(f, [
    ('Gunmetal', '#15181B', '#2B3036', '#F0F1F2', '#8E959C', '#F0672F'), ('Sandstorm', '#E3D8C1', '#C6B796', '#2A241A', '#75694F', '#B0492F'),
    ('Olive', '#191C12', '#333824', '#EBECDC', '#9A9E84', '#E0AA45'), ('Glacier', '#EBF0F1', '#C8D3D7', '#1D2A30', '#607178', '#2A66CF'),
    ('Night ops', '#0A0C0A', '#1E2A1D', '#DFEBDA', '#6F806C', '#8FD88F')])
ray = lambda i, r0, r1, w: f'<path d="M225 {225 - r0}V{225 - r1}" stroke="#fff" stroke-width="{w}" transform="rotate({i} 225 225)"/>'
mins = svg(f, 'minutes', ''.join(ray(i * 6, 208, 221, 2) for i in range(60) if i % 5))
hrs = svg(f, 'hours', ''.join(ray(i * 30, 198, 221, 6.4) for i in range(1, 12)))
tri = svg(f, 'triangle', '<path d="M225 40L242 6H208Z" fill="#fff"/>')
num = lambda s, x, y, fam, ink: text(round(x * K) - 60, round(y * K) - 60, 120, 120, template('%d', s), fam, 94, ink)
nums = lambda fam, ink: [num('12', 225, 84, fam, ink), num('3', 374, 225, fam, ink), num('6', 225, 366, fam, ink), num('9', 76, 225, fam, ink)]


def hand_(k, tipy, w, base, inner):
    """A broad hand on a thin foot, with a lighter field inside."""
    p = f'M{225 - 2.6} 225V{base}H{225 - w / 2}V{tipy + w * .7}L225 {tipy}L{225 + w / 2} {tipy + w * .7}V{base}H{225 + 2.6}V225Z'
    return (svg(f, k, f'<path d="{p}" fill="#fff" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/>'), svg(f, k + '_in', f'<path d="M225 {base - 7}V{tipy + w * .7 + inner}" stroke="#fff" stroke-width="{w - 9}"/>'),
            svg(f, k + '_shade', f'<path d="{p}" fill="#000" stroke="#000" stroke-width="5" opacity=".30" stroke-linejoin="round"/>'))


hh, hhi, hhs = hand_('hour', 108, 19, 196, 5)
mm, mmi, mms = hand_('minute', 38, 14, 190, 6)
ss = svg(f, 'second', '<path d="M225 262V30" stroke="#fff" stroke-width="2.8" stroke-linecap="round"/><circle cx="225" cy="225" r="8.6" fill="#fff"/><rect x="221" y="244" width="8" height="26" rx="3" fill="#fff"/>')
pin = svg(f, 'pin', '<circle cx="225" cy="225" r="3" fill="#000" opacity=".6"/>')
heart, bolt = icons(f, 'heart', 'bolt')
go = lambda n, deg, *k, **kw: group(n, deg if '<' in deg else transform('angle', deg), *k, pivotX=0.5, pivotY=0.5, **kw)
D = 92
spot = ((148, 318), (332, 318))
ring = lambda i, v: [arc(*spot[i], D / 2, -140, 140, DIM, 5), arc(*spot[i], D / 2, -140, -140, ACC, 5, end=f'-140 + 280 * {v}')]
fld = lambda i, body, ic, name: note(f, i + 1, name, spot[i][0] - D / 2, spot[i][1] - D / 2, D, D, 'archivo_600', 24, FG, body, icon=ic, tint=ACC, stack=True)
done(f, [
    group('day', fade(), floor_(BG), sprite(mins, tintColor=SUB), sprite(hrs, tintColor=FG), sprite(tri, tintColor=ACC), *nums('bigshouldersdisplay_800', FG),
          *ring(0, 'clamp(([HEART_RATE] - 40) / 140, 0, 1)'), *ring(1, '[BATTERY_PERCENT] / 100')),
    fld(0, PULSE_, heart, 'Left'), fld(1, BATT, bolt, 'Right'),
    note(f, 3, 'Below the twelve', 175, 134, 130, 30, 'archivo_600', 21, SUB, DAY, spacing=0.06),
    group('hands', fade(), go('hsG', HOUR_DEG, sprite(hhs), y=4), go('hG', HOUR_DEG, sprite(hh, tintColor=FG), sprite(hhi, tintColor=DIM)), go('msG', MIN_DEG, sprite(mms), y=5), go('mG', MIN_DEG, sprite(mm, tintColor=FG), sprite(mmi, tintColor=DIM)),
          go('sG', turn(6), sprite(ss, tintColor=ACC)), sprite(pin)),
    group('night', awake(1.0), sprite(hrs, tintColor='#ff4A4F55'), sprite(tri, tintColor=ACC, alpha=170), *nums('bigshouldersdisplay_400', '#ff8E9196'),
          go('hN', HOUR_DEG, sprite(hh, tintColor='#ffD9DBDD'), sprite(hhi, tintColor='#ff000000')), go('mN', '[MINUTE] * 6', sprite(mm, tintColor='#ffD9DBDD'), sprite(mmi, tintColor='#ff000000')), alpha=0)])
