"""LUCENT · SWIRL: six blades of coloured glass. Each blade grows with its number."""
from glance import *

f = Sketch('swirl', 'Swirl', 'Swirl', 'Six blades of colored glass. Each blade grows with its number.')
# the box of each open blade outside the hub; no box holds a number of another blade
BLADE = [room(152, 8, 202, 164), room(282, 77, 181, 181), room(270, 228, 189, 204), room(126, 308, 202, 164), room(17, 221, 181, 182), room(21, 48, 191, 204)]
OWNS = ['power', 'steps', 'heart', 'sun', 'rain', 'moon']


def slot(i):
    a_ = math.radians(i * 60 - 87)
    x, y = 240 + math.cos(a_) * 164, 240 + math.sin(a_) * 164

    def body(p, n, fr, words, sign):
        k = f'(0.44 + 0.56 * ({fr}))'
        blade = group('open', wake('scaleX', .4, 1.0), wake('scaleY', .4, 1.0), wake('angle', -40, 1.0),
                      group('blade', glide('scaleX', k, 1, 'EASE_OUT'), glide('scaleY', k, 1, 'EASE_OUT'), glide('angle', f'{i * 60} - 26 * (1 - {k})', 1, 'EASE_OUT'),
                            sprite(f.p('blade'), tintColor=hexc(p['c'][i])), **mid), **mid)
        return two_ways([blade, stack(sign, words, x, y, 'jost6', 27, p['ink'])],
                        [group('edge', sprite(f.p('line'), tintColor=hexc(p['c'][i], .55)), angle=i * 60, **mid), stack(sign, words, x, y, 'jost6', 27, '#a8a4ad')])
    return f.gauge(i + 1, OWNS[i], body, BLADE[i])


hub = lambda p, n: '\n'.join([
    group('hub', fade(), sprite(f.p(f'hub{n}')), group('seconds', turn(6), image(f.p('dot')['res'], 234, 150, 12, 12, tintColor=hexc(p['sec'])), **mid),
          T(TIME, 240, 232, 180, 'jost4', 68, p['ink'], sp=-1), T(DATE, 240, 282, 140, 'jost5', 19, p['ink'], sp=1.5)),
    group('hubRest', awake(), draw(0, 0, 480, 480, tag('Ellipse', a(x=146, y=146, width=188, height=188), '<Fill color="#ff000000"/>')),
          T(TIME, 240, 232, 180, 'jost4', 68, '#e9e6ee', sp=-1), T(DATE, 240, 282, 140, 'jost5', 19, '#8d8894', sp=1.5), alpha=0)])
scene = [f.looks(lambda p, n: sprite(f.p(f'bg{n}'), fade())), *[slot(i) for i in range(6)], f.looks(hub)]
f.write('\n'.join(scene), look=0)
