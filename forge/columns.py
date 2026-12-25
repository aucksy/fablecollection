"""LUCENT · COLUMNS: five towers. A tall tower means a big number."""
from glance import *

f = Sketch('columns', 'Columns', 'Columns', 'Five towers. A tall tower means a big number.')
OWNS, Y0, S, H = ['heart', 'power', 'steps', 'sun', 'rain'], [118, 158, 176, 158, 118], [.86, 1, 1, 1, .86], 204


def slot(i):
    x, y0 = (i - 2) * 80, Y0[i]

    def body(p, n, fr, words, sign):
        h = f'(26 + (18 + 158 * ({fr})) * {S[i]})'
        col = p['c'][i]
        up = lambda *k: group('up', glide('y', f'{y0} - {h}', 1, 'EASE_OUT'), *k)
        tall = lambda *k, dy=0: group('tall', glide('scaleY', f'{h} / {H}', 1, 'EASE_OUT'), *k, x=x + 200, y=y0 + 240 - H + dy, w=80, h=H, pivotX=0.5, pivotY=1)
        low = lambda name: f.p(name)
        one = lambda name, dx=0, **k: image(f.p(name)['res'], dx, 0, f.p(name)['w'], f.p(name)['h'], **k)
        day = [group('rise', ambient('y', 34, 0.7 + .1 * i, .06 * i, 'EASE_OUT'),
                     at(low('foot'), x, y0, tint=col), at(low('footshade'), x, y0, tint=p['dim']),
                     tall(one('body', 2, tintColor=hexc(col)), one('flank', 2, tintColor=hexc(p['dim']))),
                     up(at(f.p('top'), x, 0, tint=col), at(f.p('gloss'), x, 0), T(words, 240 + x, 240 - 37, 78, 'outfit6', 24, p['ink']), icon(sign, 240 + x, 241, 21, p['on'])))]
        rest = [at(low('footo'), x, y0, tint=col, o=.6), tall(one('flanko', f.p('flanko')['x'] - 200, tintColor=hexc(col, .6))), tall(one('mido', 38, tintColor=hexc(col, .6)), dy=20),
                up(at(f.p('topo'), x, 0, tint=col, o=.6), T(words, 240 + x, 240 - 37, 78, 'outfit6', 24, '#a5a3ac'), icon(sign, 240 + x, 241, 21, '#8a8890'))]
        return two_ways(day, rest)
    return f.gauge(i + 1, OWNS[i], body, room(200 + x, y0 - 10, 80, 274))


time_ = lambda ink, soft: '\n'.join([T(DATE, 240, 46, 200, 'outfit6', 18, soft, sp=3), T(TIME, 240, 110, 360, 'outfit3', 100, ink, sp=-3)])
scene = [f.looks(lambda p, n: sprite(f.p(f'bg{n}'), fade())), *[slot(i) for i in range(5)],
         f.looks(lambda p, n: group('time', fade(), time_(p['ink'], p['ink']))), group('timeRest', awake(), time_('#eeeeee', '#888888'), alpha=0)]
f.write('\n'.join(scene), look=0)
