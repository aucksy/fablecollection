"""LUCENT · METER: sixty marks light up with the minutes, one bright mark runs with the seconds. The owner's pick PU-05."""
from svg import *

f = Face('Lucent', 'Meter', 'Meter', 'Sixty marks light up with the minutes.')
f.clock = 'DIGITAL'
BG, DIM, FG, SUB, ACC = looks(f, [
    ('Gold', '#12110D', '#34322A', '#F3EFE3', '#8A8470', '#E8B04B'), ('Cyan steel', '#0B1115', '#23333B', '#E8EFF2', '#7A8C94', '#3FD0E8'),
    ('Crimson', '#130B0E', '#3B2229', '#F6EAED', '#97808A', '#EE4463'), ('Paper', '#EEEAE1', '#CFC9BB', '#1D1C18', '#726F64', '#C2650C'),
    ('Moss', '#0E130D', '#2A3626', '#E9F1E5', '#7E8E76', '#9BD052')])
tick = svg(f, 'tick', '<rect x="221.8" y="8" width="6.4" height="23" rx="2" fill="#fff"/>')
now = svg(f, 'now', '<rect x="220.6" y="5" width="8.8" height="31" rx="3" fill="#fff"/>')
heart, bolt, step = icons(f, 'heart', 'bolt', 'steps')
X = 306
st = lambda i, y, body, ic, name: note(f, i, name, 76, y, 140, 44, 'archivo_700', 27, FG, body, icon=ic, tint=ACC)
big = lambda fam, ink, fam2: [text(X - 100, 82, 200, 164, HH2, fam, 162, ink), text(X - 100, 222, 200, 164, MM, fam2, 162, ink)]
done(f, [
    group('day', fade(), floor_(BG),
          *[group(f't{i}', sprite(tick, tintColor=DIM), sprite(tick, glide('alpha', f'[MINUTE] &gt;= {i} ? 255 : 0', 0.6), tintColor=ACC), angle=i * 6, pivotX=0.5, pivotY=0.5) for i in range(60)],
          group('sec', glide('angle', '[SECOND] * 6', 0.25, 'EASE_OUT', way='CLOCKWISE'), sprite(now, tintColor=FG), pivotX=0.5, pivotY=0.5),
          rect(220, 128, 2, 224, DIM), *big('bigshouldersdisplay_800', FG, 'bigshouldersdisplay_400')),
    st(1, 128, PULSE_, heart, 'Left, above'), st(2, 218, STEPS, step, 'Left, middle'), st(3, 308, BATT, bolt, 'Left, below'),
    note(f, 4, 'Below', 160, 392, 160, 32, 'archivo_600', 20, SUB, DAY, spacing=0.12),
    group('night', awake(1.0), *[group(f'n{i}', sprite(tick, tintColor=ACC, alpha=170), angle=i * 30, pivotX=0.5, pivotY=0.5) for i in range(12)], *big('bigshouldersdisplay_600', '#ffE6E2D8', 'bigshouldersdisplay_400'), alpha=0)])
