"""LUCENT · SEXTANT: a ship's instrument with a brass ring, blue hands and a small gauge for the battery. The owner's pick FACE-03-SEX-0."""
from svg import *

f = Face('Lucent', 'Sextant', 'Sextant', 'A brass ring, blue hands and a gauge for the battery.')
RING, DIAL, INK, HAND, ACC = looks(f, [
    ('Brass', '#A9853F', '#F5EDD9', '#33290F', '#2B55A0', '#B0382A'), ('Night watch', '#6E7F96', '#101A2C', '#E9EEF6', '#DCE6F6', '#F2A33C'),
    ('Copper', '#B5653F', '#241511', '#F8E8DC', '#F4D9C4', '#5CC3C9'), ('Steel', '#9AA3AC', '#F0F2F3', '#22282E', '#24303B', '#D2482E'),
    ('Verdigris', '#4E8C7C', '#F0F0E2', '#1D332D', '#1F5B4E', '#C2572B')])
ray = lambda d, r0, r1, w, o=1: f'<path d="M225 {225 - r0}V{225 - r1}" stroke-width="{w}" opacity="{o}" transform="rotate({d} 225 225)"/>'
ringL = svg(f, 'ring_light', '<circle cx="225" cy="225" r="225" fill="url(#g)"/>', '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset=".38" stop-color="#fff" stop-opacity="0"/><stop offset=".62" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity=".30"/></linearGradient>')
deg = svg(f, 'degrees', '<g stroke="#000" opacity=".62">' + ''.join(ray(i * 5, 188 if i % 2 else 188, 196 if i % 2 else 203, 2) for i in range(72) if i % 18) + '</g>')
screws = svg(f, 'screws', ''.join(f'<g transform="rotate({a_} 225 225) translate(225 24)"><circle r="8.4" fill="#000" opacity=".42"/><path d="M-5 -3.4L5 3.4" stroke="#fff" stroke-width="2.2" opacity=".62"/></g>' for a_ in (45, 135, 225, 315)))
plate = svg(f, 'plate', '<circle cx="225" cy="225" r="183" fill="#fff"/>')
edge = svg(f, 'edge', '<circle cx="225" cy="225" r="184" fill="none" stroke="#000" stroke-width="6" opacity=".52"/>')
track = svg(f, 'track', '<g fill="none" stroke="#fff"><circle cx="225" cy="225" r="172" stroke-width="1.6"/><circle cx="225" cy="225" r="160" stroke-width="1.6"/>' + ''.join(ray(i * 6, 160, 172, 1.5) for i in range(60) if i % 5) + ''.join(ray(i * 30, 143, 172, 6) for i in range(12) if i not in (0, 3, 6)) + '</g>')
FX, FY = 225, 178  # the foot of the small gauge
pt = lambda d, r: f'{FX + r * math.sin(math.radians(d)):.1f} {FY - r * math.cos(math.radians(d)):.1f}'
fanB = svg(f, 'fan', f'<path d="M{pt(-52, 64)}A64 64 0 0 1 {pt(52, 64)}" fill="none" stroke="#fff" stroke-width="9" opacity=".24"/>' + ''.join(f'<path d="M{pt(d, 72)}L{pt(d, 78)}" stroke="#fff" stroke-width="2"/>' for d in (-52, -26, 0, 26, 52)))
needle = svg(f, 'needle', f'<path d="M{FX} {FY}V{FY - 60}" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/><circle cx="{FX}" cy="{FY}" r="5.4" fill="#fff"/>')
HP = 'M218.6 246L215 152Q225 108 235 152L231.4 246Z'
MP = 'M220.4 250L217.6 98Q225 66 232.4 98L229.6 250Z'
hh = svg(f, 'hour', f'<path d="{HP}" fill="#fff"/><circle cx="225" cy="146" r="11" fill="#fff"/>')
hin = svg(f, 'hour_in', '<circle cx="225" cy="146" r="5" fill="#fff"/>')
mm = svg(f, 'minute', f'<path d="{MP}" fill="#fff"/>')
hs = svg(f, 'hour_shade', f'<g opacity=".28"><path d="{HP}" fill="#000" stroke="#000" stroke-width="3"/><circle cx="225" cy="146" r="12.4" fill="#000"/></g>')
ms = svg(f, 'minute_shade', f'<path d="{MP}" fill="#000" stroke="#000" stroke-width="3" opacity=".28"/>')
ss = svg(f, 'second', '<path d="M225 262V68" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><circle cx="225" cy="90" r="6.4" fill="#fff"/>')
hub = svg(f, 'hub', '<circle cx="225" cy="225" r="10" fill="#fff"/>')
pin = svg(f, 'pin', '<circle cx="225" cy="225" r="4" fill="#000" opacity=".5"/>')
go = lambda n, d, *k, **kw: group(n, d if '<' in d else transform('angle', d), *k, pivotX=0.5, pivotY=0.5, **kw)
box_ = lambda x, y, w, h, c, e: draw(x, y, w, h, f'<RoundRectangle x="2" y="2" width="{w - 4}" height="{h - 4}" cornerRadiusX="7" cornerRadiusY="7">{fillc(c)}{line(e, 4)}</RoundRectangle>')
done(f, [
    group('day', fade(), floor_(RING), sprite(ringL), sprite(deg), sprite(screws),
          *[group(f'deg{d}', text(200, round((19 if d != 180 else 431) * K) - 16, 80, 32, template('%d°', str(d)), 'marcellus_400', 21, '#ff2A2009'), pivotX=0.5, pivotY=0.5, angle=0 if d == 180 else d) for d in (0, 90, 180, 270)],
          sprite(plate, tintColor=DIAL), sprite(edge), sprite(track, tintColor=INK), sprite(fanB, tintColor=INK),
          arc(FX * K, FY * K, 64 * K, -52, -52, RING, 9.6, end='-52 + 104 * [BATTERY_PERCENT] / 100', cap='BUTT'),
          about('gauge', FX, FY, transform('angle', '-52 + 104 * [BATTERY_PERCENT] / 100'), sprite(needle, tintColor=ACC)),
          box_(160, 312, 160, 62, DIAL, RING), text(160, 312, 160, 62, TIME, 'ibm_plex_mono_semibold', 40, INK, spacing=-0.02)),
    note(f, 1, 'At three', 312, 220, 78, 40, 'ibm_plex_mono_semibold', 26, INK, template('%d', '[DAY]'), under=box_(0, 0, 78, 40, DIAL, RING), pad=8),
    group('hands', fade(), go('hsG', HOUR_DEG, sprite(hs), x=3, y=5), go('hG', HOUR_DEG, sprite(hh, tintColor=HAND), sprite(hin, tintColor=DIAL)), go('msG', MIN_DEG, sprite(ms), x=3, y=6), go('mG', MIN_DEG, sprite(mm, tintColor=HAND)),
          go('sG', turn(6), sprite(ss, tintColor=ACC)), sprite(hub, tintColor=HAND), sprite(pin)),
    group('night', awake(1.0), sprite(track, tintColor='#ff66625A'), arc(240, 240, 184 * K, 0, 360, RING, 2, cap='BUTT'), text(160, 312, 160, 62, TIME, 'ibm_plex_mono_medium', 40, RING, spacing=-0.02),
          go('hN', HOUR_DEG, sprite(hh, tintColor='#ffD5D2CA'), sprite(hin, tintColor='#ff000000')), go('mN', '[MINUTE] * 6', sprite(mm, tintColor='#ffD5D2CA')), alpha=0)])
