"""LUCENT · LOOP: one line that never ends. It draws four rings, and a light runs along it once a minute."""
from glance import *

f = Sketch('loop', 'Loop', 'Loop', 'One line that never ends. It draws four rings, and a light runs along it.')
OWNS = ['power', 'steps', 'heart', 'sun']


def slot(i):
    a_ = math.radians(-135 + 90 * i)
    x, y = 240 + math.cos(a_) * 161, 240 + math.sin(a_) * 161
    X, Y = round(math.cos(a_) * 161) + 240, round(math.sin(a_) * 161) + 240
    end = (-135 + 90 * i + 270) % 360 + 360  # where the ring begins; it runs against the clock

    def body(p, n, fr, words, sign):
        r = f.p(f'ring{n}_{i}')
        arc_ = tag('Arc', a(centerX=68, centerY=68, width=114, height=114, startAngle=end - 180, endAngle=end, direction='CLOCKWISE'),
                   glide('startAngle', f'{end} - 359 * clamp({fr}, 0.004, 1)', 1.2, 'EASE_OUT'), '<Stroke color="#ffffffff" thickness="15" cap="ROUND"/>')
        ring_ = group('ring', draw(0, 0, 136, 136, arc_, renderMode='MASK'), image(r['res'], r['x'] - X + 68, r['y'] - Y + 68, r['w'], r['h']), x=X - 68, y=Y - 68, w=136, h=136)
        return two_ways([ring_, stack(sign, words, x, y, 'space5', 25, p['ink'], f.X[f'soft{n}'][i], w=88)], [stack(sign, words, x, y, 'space5', 25, '#a5a5ad', '#777777', w=88)])
    return f.gauge(i + 1, OWNS[i], body, room(X - 68, Y - 68, 136, 136))


# the light: ten seconds round a ring, five along the bow to the next ring
Q, S15 = 'floor([SECOND] / 15) * 90', '([SECOND] % 15)'
show = lambda expr: glide('alpha', expr, 0.5)
ang = lambda expr, way: glide('angle', expr, way=way)
C0 = 161 / math.sqrt(2)
rings = [group(f'run{q}', ang(f'{S15} &lt; 10 ? ({(-135 + 90 * q + 270) % 360} + 360 - 36 * ({S15} + 1)) % 360 : {(-135 + 90 * q + 270) % 360}', 'COUNTER_CLOCKWISE'),
               image(f.p('runner')['res'], f.p('runner')['x'] - 172, f.p('runner')['y'] - 172, f.p('runner')['w'], f.p('runner')['h'], show(f'{S15} &lt; 10 &amp;&amp; floor([SECOND] / 15) == {q} ? 255 : 0')),
               x=round(240 + C0 * (-1, 1, 1, -1)[q] - 68), y=round(240 + C0 * (-1, -1, 1, 1)[q] - 68), w=136, h=136, **mid) for q in range(4)]
bow = group('bow', ang(f'({Q} + 315 + 18 * clamp({S15} - 9, 0, 5)) % 360', 'CLOCKWISE'), at(f.p('bow'), 0, 0, show(f'{S15} &gt;= 10 ? 255 : 0')), **mid)
time_ = lambda ink, soft: '\n'.join([T(TIME, 240, 236, 200, 'space5', 62, ink, sp=-3), T(DATE, 240, 284, 140, 'space5', 17, soft, sp=1.5)])
scene = [f.looks(lambda p, n: sprite(f.p(f'bg{n}'), fade()) + '\n' + sprite(f.p(f'rest{n}'), awake(), alpha=0)), *[slot(i) for i in range(4)],
         group('light', ambient('alpha', 0, .5), *rings, bow),
         f.looks(lambda p, n: group('time', fade(), time_(p['ink'], p['soft']))), group('timeRest', awake(), time_('#e8e8ee', '#888888'), alpha=0)]
f.write('\n'.join(scene), look=0)
