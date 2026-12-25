"""LUCENT · RAVEN: twelve black feathers. The feather of this hour wakes up, and colour climbs it."""
from glance import *

f = Sketch('raven', 'Raven', 'Raven', 'Twelve black feathers. The feather of this hour wakes up, and color climbs it as the hour goes by.')
WING = glide('angle', 'floor([HOUR_0_11_MINUTE]) * 30', 1, 'EASE_IN_OUT', 'CLOCKWISE')
order = [k for j in range(6, 0, -1) for k in ((j, -j) if j < 6 else (j,))]  # a feather near the hour lies on the one behind it
climb = lambda what: group('lit', at(f.p('soft'), 0, 0, glide('y', '156 - 150 * [MINUTE] / 60', 1, 'EASE_OUT'), renderMode='MASK'), what)


def wing(p, n):
    feather = lambda k: group(f'feather{k % 12}', sway('angle', k * 30 + 7 - .7, k * 30 + 7 + .7, (3, 2, 5)[k % 3]), sprite(f.p(f'plume{n}')),
                              sprite(f.p(f'lit{n}'), glide('alpha', f'([SECOND] + {(12 - k) % 12}) % 12 == 0 ? 105 : 0', 1, 'EASE_IN_OUT'), alpha=0), **mid)  # a light walks round the wing
    return group('wing', fade(), WING, *[feather(k) for k in order], group('now', sprite(f.p(f'plume{n}')), sprite(f.p(f'lit{n}'), alpha=95), climb(sprite(f.p(f'lit{n}'))), at(f.p('quill'), tint='#ffffff'), angle=7, **mid), **mid)


say = lambda ink: T(TIME, 240, 240, 180, 'jost5', 58, ink, sp=-1)
scene = [f.looks(wing), group('wingRest', awake(), WING, *[group(f'line{k % 12}', sprite(f.p('restline')), angle=k * 30 + 7, **mid) for k in order], group('nowRest', sprite(f.p('restdim')), climb(sprite(f.p('restlit'))), angle=7, **mid), alpha=0, **mid),
         sprite(f.p('core')), group('time', fade(), say('#ffffff')), group('timeRest', awake(), say(NIGHT), alpha=0), *pair(f, [(0, -44, lambda p: p['c'][1]), (0, 44, lambda p: p['c'][2])], 21, '#ffffffe0')]
f.write('\n'.join(scene), look=0)
