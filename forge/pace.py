"""LUCENT · PACE: a large hour, the minute in a pill, and your steps on the long arc. The owner's pick AP-01."""
from svg import *

f = Face('Lucent', 'Pace', 'Pace', 'Your steps fill the long arc.')
f.clock = 'DIGITAL'
BG, PILL, FG, SUB, ACC = looks(f, [
    ('Lagoon', '#0E1414', '#1E3A38', '#E8F2F0', '#84A29E', '#7FD8CC'), ('Peony', '#171014', '#3A2030', '#F4E8EE', '#A8879A', '#EFA8C8'),
    ('Citron', '#131408', '#2E3210', '#F0F2E0', '#A0A67E', '#D8E86A'), ('Cloud', '#E6E8EC', '#CBD4E4', '#242A36', '#6E7888', '#3F62DC'),
    ('Ember', '#160E0A', '#3A2114', '#F4EAE2', '#A88C78', '#F2A05C')])
heart, bolt, step = icons(f, 'heart', 'bolt', 'steps')
bead = svg(f, 'bead', '<circle cx="225" cy="27" r="10" fill="#fff" opacity=".25"/><circle cx="225" cy="27" r="5.4" fill="#fff"/>')
A0, A1, R = 34, 146, 198 * K
PX, PY, PW, PH = 78, 250, 180, 112
sec = f'({NEXT} % 60) / 59'
done(f, [
    group('day', fade(), floor_(BG),
          group('track', arc(240, 240, R, A0, A1, SUB, 11), alpha=75),
          arc(240, 240, R, A1, A1, ACC, 11, start=f'{A1} - {A1 - A0} * {GOAL}'),
          group('run', glide('angle', f'{A1} - {A1 - A0} * {sec}', 1, 'EASE_IN_OUT'), sprite(bead, tintColor=FG), pivotX=0.5, pivotY=0.5),
          text(PX + 2, 92, 260, 160, HH, 'outfit_600', 158, FG, align='START', spacing=-0.02),
          draw(PX, PY, PW, PH, f'<RoundRectangle x="0" y="0" width="{PW}" height="{PH}" cornerRadiusX="{PH // 2}" cornerRadiusY="{PH // 2}">{fillc(PILL)}</RoundRectangle>'),
          text(PX, PY - 4, PW, PH + 4, MM, 'outfit_600', 94, ACC)),
    note(f, 1, 'Over the hour', PX + 8, 66, 170, 32, 'outfit_600', 23, SUB, DAY, align='START', spacing=0.08),
    note(f, 2, 'Upper pill', 270, PY + 4, 134, 48, 'outfit_600', 25, FG, PULSE_, icon=heart, tint=ACC, pad=16, under=pill(134, 48, PILL)),
    note(f, 3, 'Lower pill', 270, PY + 60, 134, 48, 'outfit_600', 25, FG, BATT, icon=bolt, tint=ACC, pad=16, under=pill(134, 48, PILL)),
    note(f, 4, 'Below the minute', PX + 32, 372, 150, 36, 'outfit_600', 24, FG, STEPS, icon=step, tint=ACC),
    group('night', awake(1.0), text(PX + 2, 92, 260, 160, HH, 'outfit_300', 158, '#ffE4E8E8', align='START', spacing=-0.02), text(PX, PY - 4, PW, PH + 4, MM, 'outfit_300', 94, ACC),
          draw(PX, PY, PW, PH, f'<RoundRectangle x="1" y="1" width="{PW - 2}" height="{PH - 2}" cornerRadiusX="{PH // 2 - 1}" cornerRadiusY="{PH // 2 - 1}">{line(PILL, 2)}</RoundRectangle>'), alpha=0)])
