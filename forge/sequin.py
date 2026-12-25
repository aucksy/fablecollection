"""LUCENT · SEQUIN: black sequins, turned over into the time."""
from glance import *

f = Sketch('sequin', 'Sequin', 'Sequin', 'Black sequins cover the watch. Somebody stroked them, and they turned over into the time.')
PLACE = [(-66, -82.8), (66, -82.8), (-66, 82.8), (66, 82.8)]
STROKE = glide('x', 'floor([SECOND] / 6) % 2 == 0 ? 480 : -200', 3, 'EASE_IN_OUT')  # a hand strokes them, and later back


def time_(name):
    out = []
    for i, (x, y) in enumerate(PLACE):
        q = lambda d: at(f.p(f'{name}{d}'), 0 if i == 1 else x, y)
        out.append(group('ones', transform('x', f'{ONE} ? 0 : {x}'), figure(i, q)) if i == 1 else figure(i, q))
    return out


day = lambda p, n: group('sequins', fade(), sprite(f.p(f'black{n}')), at(f.p('sweep'), 0, 0, STROKE, tint=p['r'], o=.13),
                         group('figures', group('mask', *time_('n'), renderMode='MASK'), group('shine', sprite(f.p(f'color{n}')), sprite(f.p('shim0'), sway('alpha', 255, 90, 3)), sprite(f.p('shim1'), sway('alpha', 60, 255, 2)), at(f.p('sweep'), 0, 0, STROKE, blendMode='OVERLAY'))))
scene = [f.looks(day), group('timeRest', awake(), *time_('o'), alpha=0), *pair(f, [(-176, 0, lambda p: p['c'][0]), (176, 0, lambda p: p['c'][-1])], 22, w=66)]
f.write('\n'.join(scene), look=0)
