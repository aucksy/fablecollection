"""LUCENT · FACET: a cut gem. Light fills each side as its number grows."""
from glance import *

f = Sketch('facet', 'Facet', 'Facet', 'A cut gem. Light fills each side as its number grows.')
OWNS = ['power', 'steps', 'heart', 'sun', 'rain', 'moon']

# each box holds one side of the gem, and no sign of another side
SIDE = [room(100, 0, 280, 140), room(284, 0, 196, 240), room(284, 240, 196, 240), room(100, 340, 280, 140), room(0, 240, 196, 240), room(0, 0, 196, 240)]


def part(name, *kids, tint=None, o=1.0, **kw):
    q = f.p(name)
    return image(q['res'], q['x'] - 104, q['y'], q['w'], q['h'], *kids, tintColor=hexc(tint, o) if tint else None, **kw)


def slot(i):
    a_ = math.radians(i * 60 - 90)
    x, y = 240 + math.cos(a_) * 166, 240 + math.sin(a_) * 166
    foot = dict(x=104, y=0, w=272, h=240, pivotX=0.5, pivotY=1)

    def body(p, n, fr, words, sign):
        k = f'(0.44 + 0.555 * ({fr}))'
        big = lambda *kids: group('size', glide('scaleX', k, 1.2, 'EASE_OUT'), glide('scaleY', k, 1.2, 'EASE_OUT'), *kids, x=0, y=0, w=272, h=240, pivotX=0.5, pivotY=1)
        lit = group('lit', group('mask', *[big(part('grow'))], w=272, h=240, renderMode='MASK'), part('cut', tint=p['c'][i]), part('shade', tint=p['deep']),
                    part('shine', sway('alpha', 150, 255, [2, 3, 5][i % 3])), part('shine2', sway('alpha', 0, 120, [3, 5, 2][i % 3])), x=0, y=0, w=272, h=240)
        side = group('side', lit, group('line', transform('alpha', f'({fr}) &gt; 0.97 ? 0 : 150'), big(part('rim')), w=272, h=240), angle=i * 60, **foot)
        return two_ways([side, stack(sign, words, x, y, 'jost6', 27, p['on'])], [stack(sign, words, x, y, 'jost6', 27, '#a5a3ac')])
    return f.gauge(i + 1, OWNS[i], body, SIDE[i])  # boxes: a real watch cuts wrong with a wedge


edges = lambda p, n: '\n'.join(group('edge', part('edge', tint=c, o=.5), angle=i * 60, x=104, y=0, w=272, h=240, pivotX=0.5, pivotY=1) for i, c in enumerate(p['c']))
time_ = lambda ink, soft: '\n'.join([T(TIME, 240, 232, 220, 'jost4', 74, ink, sp=-1), T(DATE, 240, 286, 160, 'jost5', 19, soft, sp=2)])
scene = [f.looks(lambda p, n: sprite(f.p(f'bg{n}'), fade())), f.looks(lambda p, n: group('edges', awake(), edges(p, n), alpha=0)), *[slot(i) for i in range(6)],
         f.looks(lambda p, n: group('time', fade(), sprite(f.p(f'table{n}')), time_(p['num'], p['num']))), group('timeRest', awake(), time_('#eeeeee', '#888888'), alpha=0)]
f.write('\n'.join(scene), look=0)
