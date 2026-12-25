"""LUCENT · PEBBLES: smooth stones fit together. Water rises in each stone."""
from glance import *

f = Sketch('pebbles', 'Pebbles', 'Pebbles', 'Smooth stones fit together. Water rises in each stone.')
OWNS = [None, None, 'steps', 'rain', 'heart', 'power', 'sun', 'moon']
ST = f.X['stones']


def slot(i):
    b = ST[i]
    x, y, (bx, by, w, h) = 240 + b['x'], 240 + b['y'], b['box']

    def body(p, n, fr, words, sign):
        col = p['c'][i - 2]
        level = f'{b["low"] - by:.0f} - {b["low"] - b["top"]:.0f} * ({fr})'
        wv = f.p('water')
        water = group('stone', image(f.p(f'stone{i}')['res'], f.p(f'stone{i}')['x'] - 240 - bx, f.p(f'stone{i}')['y'] - 240 - by, f.p(f'stone{i}')['w'], f.p(f'stone{i}')['h'], renderMode='MASK'),
                      group('rise', ambient('y', h, 1.2, .08 * i, 'EASE_OUT'),
                            group('level', glide('y', level, 1.2, 'EASE_OUT'),
                                  image(wv['res'], round(w / 2 - 150), -5, wv['w'], wv['h'], sway('x', w / 2 - 150 - 14, w / 2 - 150 + 14, [3, 2, 5][i % 3]), sway('angle', -1.6, 1.6, [2, 3][i % 2]), tintColor=hexc(col), pivotX=0.5, pivotY=0), w=w, h=h + 40), w=w, h=h),
                      x=bx + 240, y=by + 240, w=w, h=h)
        return two_ways([water, stack(sign, words, x, y, 'outfit6', 25, p['on'])], [stack(sign, words, x, y, 'outfit6', 25, '#a09da6')])
    return f.gauge(i - 1, OWNS[i], body, room(bx + 240, by + 240, w, h))


big = lambda c0, c1: '\n'.join([T(HOUR, 240 + ST[0]['x'], 240 + ST[0]['y'], 170, 'outfit6', 104, c0, sp=-3), T(MINUTE, 240 + ST[1]['x'], 240 + ST[1]['y'], 170, 'outfit6', 104, c1, sp=-3)])
edges = lambda p, n: '\n'.join(at(f.p(f'edge{i}'), tint='#5a5862' if i < 2 else p['c'][i - 2], o=1 if i < 2 else .5) for i in range(8))
scene = [f.looks(lambda p, n: sprite(f.p(f'bg{n}'), fade())), f.looks(lambda p, n: group('edges', awake(), edges(p, n), alpha=0)), *[slot(i) for i in range(2, 8)],
         f.looks(lambda p, n: group('time', fade(), big(*p['num']))), group('timeRest', awake(), big('#dddddd', '#dddddd'), alpha=0)]
f.write('\n'.join(scene), look=0)
