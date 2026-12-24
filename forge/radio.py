"""LUCENT · RADIO: a red needle looks for a station and crosses the scale once a minute. The green arc is the battery. The owner's pick PROPOSAL-07-2."""
from svg import *

f = Face('Lucent', 'Radio', 'Radio', 'The needle crosses the scale once a minute.')
f.clock = 'DIGITAL'
BG, LINE, SUB, FG, ACC = looks(f, [  # ground, quiet lines, scale and small text, time, needle
    ('Valve', '#100F0D', '#3A3329', '#B5A282', '#F5EDDE', '#FF5A4E'), ('Marine', '#0A1219', '#243848', '#8CAAC2', '#E8F2FA', '#FFB23E'),
    ('Green eye', '#0A120D', '#25392C', '#8FB39A', '#EAF6EA', '#5CE08C'), ('Walnut', '#22140D', '#4E3423', '#D3AB80', '#FCEBD6', '#FFC046'),
    ('Ivory', '#EDE5D3', '#CFC2A6', '#75684E', '#2B261D', '#D43E2C')])
X0, X1, Y = 58, 392, 134  # the scale, on the 450 drawing
at = lambda mhz: X0 + (X1 - X0) * (mhz - 87) / 22
ticks = svg(f, 'ticks', '<g stroke="#fff" stroke-linecap="round">' + ''.join(f'<path d="M{at(m / 2):.1f} {Y - h}V{Y + h}" stroke-width="{w}" opacity="{o}"/>' for m in range(174, 219) for h, w, o in [(11, 2.6, 1) if m % 8 == 0 else ((7, 2, .75) if m % 2 == 0 else (4, 1.4, .5))]) + '</g>')
base = svg(f, 'base', f'<path d="M{X0 - 14} {Y}H{X1 + 14}" stroke="#fff" stroke-width="2" stroke-linecap="round"/>')
win = svg(f, 'window', '<rect x="-5" y="78" width="460" height="96" fill="url(#w)"/>', vgrad('w', (0, '#fff', 0), (.5, '#fff', .13), (1, '#fff', 0)))
glow_ = svg(f, 'glow', '<circle cx="225" cy="225" r="92" fill="url(#g)"/>', '<radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
needle = svg(f, 'needle', f'<path d="M{X0 + 4} {Y - 46}L{X0 - 4} {Y + 46}" stroke="#fff" stroke-width="5" stroke-linecap="round"/>')
RUN = (X1 - X0) * K
pos = f'({NEXT} % 60) / 59 * {RUN:.1f}'
nums = [text(round(at(m) * K) - 30, round((Y - 46) * K), 60, 30, template('%d', str(m)), 'barlow_condensed_semibold', 25, SUB) for m in range(88, 109, 4)]
AMPM = f'[IS_24_HOUR_MODE] ? &quot;FM&quot; : ([HOUR_0_23] &lt; 12 ? &quot;AM&quot; : &quot;PM&quot;)'
R, CX, CY = 112, 240, 490  # the arc at the foot
GREEN = '#ff6FDB9C'
A0, A1 = -44, 44
SZ = 104
time_ = lambda fam, ink: text(40, 184, 400, 132, TIME, fam, SZ, ink, spacing=-0.03)
done(f, [
    group('day', fade(), floor_(BG), sprite(win, tintColor=SUB), sprite(base, tintColor=LINE), sprite(ticks, tintColor=SUB), *nums,
          group('tune', glide('x', pos, 1, 'EASE_IN_OUT'), put(glow_, X0, Y, tintColor=ACC), sprite(needle, tintColor=ACC)),
          time_('ibm_plex_mono_semibold', FG),
          arc(CX, CY, R, A0, A1, LINE, 9), arc(CX, CY, R, A0, A1, ACC, 9, end=f'{A0} + {A1 - A0} * [BATTERY_PERCENT] / 100'),
          *[group(f'lv{i}', glide('scaleY', f'0.25 + 0.75 * abs(sin(([SECOND] * {k} + {i * 37}) * 0.7))', 1, 'EASE_IN_OUT'), rect(CX - 47 + i * 12, 410, 7, 34, SUB, 2), pivotX=0.5, pivotY=round(444 / 480, 4)) for i, k in enumerate((3, 5, 2, 7, 4, 6, 3, 5))]),
    note(f, 1, 'Below the time', 120, 312, 170, 34, 'barlow_condensed_semibold', 27, SUB, DAY, spacing=0.10),
    group('band', fade(), draw(296, 313, 56, 32, f'<RoundRectangle x="1" y="1" width="54" height="30" cornerRadiusX="7" cornerRadiusY="7">{line(LINE, 2)}</RoundRectangle>'), text(296, 313, 56, 32, template('%s', AMPM), 'barlow_condensed_bold', 23, ACC)),
    group('night', awake(1.0), time_('ibm_plex_mono_medium', '#ffE4DCCD'), sprite(base, tintColor=LINE), sprite(ticks, tintColor=LINE), group('tuneN', transform('x', f'[MINUTE] / 59 * {RUN:.1f}'), sprite(needle, tintColor=ACC, alpha=200)), alpha=0)])
