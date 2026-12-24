"""LUCENT · DOME: a round stone in the middle, and a light that moves over it. The owner's pick VO-05."""
from svg import *

f = Face('Lucent', 'Dome', 'Dome', 'A light moves over a round stone.')
RIM, DIAL, STONE, FG, ACC = looks(f, [
    ('Obsidian', '#060607', '#16181C', '#2B2E36', '#F1F1F3', '#E8B04B'), ('Claret', '#0B0406', '#24101A', '#5A2035', '#F8EAEA', '#F0AC95'),
    ('Aqua', '#040C0B', '#0F2422', '#1F4F49', '#E8F5F3', '#F2DDA6'), ('Cobalt', '#04060D', '#10182B', '#213C78', '#EAF0FC', '#6FC4F2'),
    ('Linen', '#C6C1B5', '#EBE7DD', '#FBF8F1', '#2C2A24', '#B0413E')])
plate = svg(f, 'plate', '<circle cx="225" cy="225" r="216" fill="#fff"/>')
rays = svg(f, 'rays', ''.join(f'<path d="M225 100V22" stroke="#fff" stroke-width="1.7" opacity="{.30 if i % 3 else .12}" transform="rotate({i * 4} 225 225)"/>' for i in range(90)))
dots = svg(f, 'dots', ''.join(f'<circle cx="225" cy="29" r="{6.4 if i % 3 == 0 else 4.2}" fill="#fff" transform="rotate({i * 30} 225 225)"/>' for i in range(12)))
R = 122
shade = svg(f, 'shade', f'<circle cx="230" cy="240" r="{R + 16}" fill="url(#g)"/>', '<radialGradient id="g"><stop offset=".72" stop-color="#000" stop-opacity=".50"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
stone = svg(f, 'stone', f'<circle cx="225" cy="225" r="{R}" fill="#fff"/>')
dark = svg(f, 'dark', f'<circle cx="225" cy="225" r="{R}" fill="url(#g)"/>', '<radialGradient id="g" cx=".40" cy=".34" r=".80"><stop offset=".25" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".62"/></radialGradient>')
light = svg(f, 'light', '<circle cx="225" cy="225" r="66" fill="url(#g)"/>', '<radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".62"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
lip = svg(f, 'lip', f'<path d="M{225 - R * .866:.1f} {225 - R / 2}A{R} {R} 0 0 1 {225 + R / 2} {225 - R * .866:.1f}" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".55"/>')


def hand_(k, tipy, w):
    b = f'x="{225 - w / 2}" y="{tipy}" width="{w}" height="{212 - tipy}" rx="{w / 2}"'
    return svg(f, k, f'<rect {b} fill="#fff"/>'), svg(f, k + '_shade', f'<rect {b} fill="#000" stroke="#000" stroke-width="3" opacity=".34"/>')


(hh, hs), (mm, ms) = hand_('hour', 104, 15), hand_('minute', 48, 11)
ss = svg(f, 'second', '<path d="M225 262V40" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>')
hub = svg(f, 'hub', '<circle cx="225" cy="225" r="10" fill="#fff"/>')
pin = svg(f, 'pin', '<circle cx="225" cy="225" r="4.4" fill="#fff"/>')
go = lambda n, deg, *k, **kw: group(n, deg if '<' in deg else transform('angle', deg), *k, pivotX=0.5, pivotY=0.5, **kw)
AR = 176 * K
done(f, [
    group('day', fade(), floor_(RIM), sprite(plate, tintColor=DIAL), sprite(rays, tintColor=FG, alpha=150), sprite(dots, tintColor=FG),
          group('trk', arc(240, 240, AR, 148, 212, FG, 8), alpha=50), arc(240, 240, AR, 212, 212, ACC, 8, start=f'212 - 64 * {GOAL}'),
          sprite(shade), sprite(stone, tintColor=STONE), sprite(dark),
          group('lamp', sway('x', -62, 26, 6), sway('y', -52, -36, 3), sprite(light)), sprite(lip)),
    note(f, 1, 'In the stone', 160, 292, 160, 34, 'archivo_600', 23, FG, DAY, spacing=0.10),
    group('hands', fade(), go('hsG', HOUR_DEG, sprite(hs), x=3, y=5), go('hG', HOUR_DEG, sprite(hh, tintColor=FG)), go('msG', MIN_DEG, sprite(ms), x=3, y=6), go('mG', MIN_DEG, sprite(mm, tintColor=FG)), go('sG', turn(6), sprite(ss, tintColor=ACC)),
          sprite(hub, tintColor=FG), sprite(pin, tintColor=ACC)),
    group('night', awake(1.0), sprite(dots, tintColor='#ff6E6F75'), arc(240, 240, R * K, 0, 360, STONE, 2, cap='BUTT'), go('hN', HOUR_DEG, sprite(hh, tintColor='#ffD8D8DC')), go('mN', '[MINUTE] * 6', sprite(mm, tintColor='#ffD8D8DC')), sprite(hub, tintColor='#ffD8D8DC'), alpha=0)])
