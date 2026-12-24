"""LUCENT · COCKPIT: a small horizon that rolls, two gauges, and broad hands. The owner's pick SERIES-2-AI-0."""
from svg import *

f = Face('Lucent', 'Cockpit', 'Cockpit', 'The small horizon rolls as if you fly.')
RIM, BG, FG, ACC, SKY = looks(f, [
    ('Amber', '#363B44', '#0B0D0F', '#F2EFE5', '#FFB000', '#3F7FB2'), ('Desert', '#8B7551', '#17130E', '#F8EFDC', '#FF8A3C', '#5C97BA'),
    ('Navy', '#22375B', '#090F1B', '#EEF3FB', '#FFD24A', '#4B90D4'), ('Jungle', '#3E4A32', '#0D110A', '#EEF2E2', '#C9DB55', '#5E9C90'),
    ('White', '#B4B9BF', '#F1EFE9', '#1D2024', '#D8452C', '#5B9BCC')])
GND = '#ff7B5231'
rim = svg(f, 'rim', '<path fill-rule="evenodd" d="M225 0A225 225 0 1 1 224.9 0ZM225 37A188 188 0 1 0 225.1 37Z" fill="#fff"/>')
rimT = svg(f, 'rim_ticks', ''.join(f'<path d="M225 {5 if i % 5 else 4}V{20 if i % 5 else 31}" stroke="#000" stroke-width="{2.4 if i % 5 else 5}" opacity=".55" transform="rotate({i * 6} 225 225)"/>' for i in range(60) if i) +
           '<circle cx="225" cy="225" r="187" fill="none" stroke="#000" stroke-width="4" opacity=".6"/>')
tri = svg(f, 'tri', '<path d="M225 34L239 7H211Z" fill="#fff"/>')
dots = svg(f, 'dots', ''.join(f'<path d="M225 43V{54 if i % 5 == 0 else 49}" stroke="#fff" stroke-width="{3.4 if i % 5 == 0 else 1.6}" opacity="{1 if i % 5 == 0 else .6}" transform="rotate({i * 6} 225 225)"/>' for i in range(60)))
num = lambda m, fam, ink: text(round((225 + 156 * math.sin(math.radians(m * 6))) * K) - 30, round((225 - 157 * math.cos(math.radians(m * 6))) * K) - 20, 60, 40, template('%s', f'&quot;{m:02d}&quot;') if m < 10 else template('%d', str(m)), fam, 29, ink)
NUMS = [m for m in range(5, 60, 5) if m not in (30, 15, 45)]
HX, HY, HR_ = 225, 302, 62  # the horizon
half = lambda k, up_: svg(f, k, f'<path d="M{HX - HR_} {HY}A{HR_} {HR_} 0 0 {1 if up_ else 0} {HX + HR_} {HY}Z" fill="#fff"/>')
sky, gnd = half('sky', True), half('gnd', False)
lad = svg(f, 'ladder', f'<path d="M{HX - HR_} {HY}H{HX + HR_}" stroke="#fff" stroke-width="3"/>' + ''.join(f'<path d="M{HX - w} {HY + d}H{HX + w}" stroke="#fff" stroke-width="2" opacity=".75"/>' for d, w in ((-34, 17), (-23, 10), (-12, 17), (12, 17), (23, 10), (34, 17))))
ringH = svg(f, 'ring_h', f'<circle cx="{HX}" cy="{HY}" r="{HR_ + 2}" fill="none" stroke="#fff" stroke-width="6"/>')
plane = svg(f, 'plane', f'<path d="M{HX - 42} {HY}H{HX - 16}L{HX - 8} {HY + 9}L{HX} {HY}L{HX + 8} {HY + 9}L{HX + 16} {HY}H{HX + 42}" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')


def hand_(k, tipy, w, base):
    p = f'M{225 - w / 2} {base}V{tipy + w * 1.5}L225 {tipy}L{225 + w / 2} {tipy + w * 1.5}V{base}Z'
    return svg(f, k, f'<path d="{p}" fill="#fff" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>'), svg(f, k + '_edge', f'<path d="{p}" fill="none" stroke="#000" stroke-width="6" stroke-linejoin="round" opacity=".55"/>')


hh, hhe = hand_('hour', 112, 17, 246)
mm, mme = hand_('minute', 58, 11, 250)
ss = svg(f, 'second', '<path d="M225 268V60" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M216 78L225 52L234 78Z" fill="#fff"/>')
hub = svg(f, 'hub', '<circle cx="225" cy="225" r="11" fill="#0B0D0F"/><circle cx="225" cy="225" r="9.4" fill="none" stroke="#fff" stroke-width="3.6"/>')
heart, bolt, step = icons(f, 'heart', 'bolt', 'steps')
go = lambda n, deg, *k: group(n, deg if '<' in deg else transform('angle', deg), *k, pivotX=0.5, pivotY=0.5)
D = 92
spot = ((112, 240), (368, 240))
gauge = lambda i, v: [disc(*spot[i], D / 2 + 5, '#ff050607'), group(f'gt{i}', arc(*spot[i], D / 2, 0, 360, RIM, 7, cap='BUTT'), alpha=150), arc(*spot[i], D / 2, 0, 0, ACC, 7, end=f'clamp(360 * {v}, 1, 360)')]
fld = lambda i, body, ic, name: note(f, i + 1, name, spot[i][0] - D / 2 + 4, spot[i][1] - D / 2, D - 8, D, 'archivo_700', 23, '#ffF2EFE5', body, icon=ic, tint=ACC, stack=True)
done(f, [
    group('day', fade(), floor_(BG), sprite(rim, tintColor=RIM), sprite(rimT), sprite(tri, tintColor=ACC), sprite(dots, tintColor=FG), *[num(m, 'archivo_700', FG) for m in NUMS],
          *gauge(0, '[BATTERY_PERCENT] / 100'), *gauge(1, GOAL),
          about('roll', HX, HY, sway('angle', -9, 9, 5), sprite(sky, tintColor=SKY), sprite(gnd, tintColor=GND), sprite(lad, tintColor='#ffF6F3EA')), sprite(ringH, tintColor=RIM), sprite(plane, tintColor=ACC),
          draw(162, 118, 156, 52, f'<RoundRectangle x="1" y="1" width="154" height="50" cornerRadiusX="8" cornerRadiusY="8">{fillc("#ff050607")}{line(RIM, 2.6)}</RoundRectangle>'),
          text(162, 118, 156, 52, TIME, 'ibm_plex_mono_semibold', 44, ACC, spacing=-0.02)),
    fld(0, BATT, bolt, 'Left'), fld(1, STEPS, step, 'Right'),
    note(f, 3, 'Below the horizon', 185, 396, 110, 30, 'archivo_700', 21, FG, DAY, spacing=0.04),
    group('hands', fade(), go('hG', HOUR_DEG, sprite(hhe), sprite(hh, tintColor=FG)), go('mG', MIN_DEG, sprite(mme), sprite(mm, tintColor=FG)), go('sG', turn(6), sprite(ss, tintColor=ACC)), sprite(hub, tintColor=ACC)),
    group('night', awake(1.0), sprite(dots, tintColor='#ff5A5D61'), sprite(tri, tintColor=ACC, alpha=170), text(162, 118, 156, 52, TIME, 'ibm_plex_mono_medium', 44, ACC, spacing=-0.02, alpha=200), sprite(plane, tintColor='#ff77736A'),
          go('hN', HOUR_DEG, sprite(hhe), sprite(hh, tintColor='#ffC9C6BE')), go('mN', '[MINUTE] * 6', sprite(mme), sprite(mm, tintColor='#ffC9C6BE')), alpha=0)])
