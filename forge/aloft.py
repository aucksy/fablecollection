"""LUCENT · ALOFT: five balloons over the morning mist. A high balloon is a big number."""
from glance import *

f = Sketch('aloft', 'Aloft', 'Aloft', 'Five balloons over the morning mist. A high balloon is a big number.')
OWNS, X, S, LIM = ['heart', 'steps', 'power', 'rain', 'sun'], [-162, -84, 0, 84, 162], [.98, 1.12, 1.22, 1.12, .98], [-6, -26, -34, -26, -6]


def slot(sid, i):
    s, g = S[i], (0, 1, 2, 1, 0)[i]
    w, h = 140, 180  # a small room for one balloon; its middle is 70, 70

    def body(p, n, fr, words, sign):
        put = lambda name, **kw: image(f.p(name)['res'], f.p(name)['x'] - 170, f.p(name)['y'] - 170, f.p(name)['w'], f.p(name)['h'], **kw)
        up = lambda *k: group('height', glide('y', f'{240 + 132 - 70} - {132 - LIM[i]} * ({fr})', 1.6, 'EASE_IN_OUT'), *k, x=X[i] + 170, w=w, h=h)
        sign_ = lambda ink, dy: icon(sign, 70, 70 + dy * s, 15 * s, ink)
        num = lambda ink: T(words, 70, 70 - 6 * s, round(66 * s), 'jost6', round(23 * s, 1), ink)
        day = group('come', ambient('y', 90, 1.3, .1 * i, 'EASE_OUT'), up(
            group('float', sway('y', -4, 4, [3, 5, 2, 5, 3][i]), group('swing', sway('angle', -1.6, 1.6, [5, 3, 5, 2, 3][i]), put(f'balloon{n}_{i}'), sign_(p['on'], -31), num(p['on']), w=w, h=h, **mid), w=w, h=h)))
        return two_ways([day], [up(put(f'hole{g}', tintColor='#ff000000'), put(f'edge{g}', tintColor=hexc(p['c'][i], .7)), sign_('#8d8a96', -26), num('#c9c6d0'))])
    return f.gauge(sid, OWNS[i], body, room(X[i] + 182, 130, 116, 350))


time_ = lambda ink, soft: '\n'.join([T(TIME, 240, 88, 320, 'jost4', 88, ink, sp=-2), T(DATE, 240, 142, 220, 'jost6', 17, soft, sp=3)])
hills = lambda n: '\n'.join(at(f.p(f'hill{n}_{k}'), 0, 0, *([sway('x', f.p(f'hill{n}_{k}')['x'] - 8, f.p(f'hill{n}_{k}')['x'] + 8, 10)] if k == 1 else [])) for k in range(3))
scene = [f.looks(lambda p, n: group('sky', fade(), sprite(f.p(f'bg{n}')), hills(n), time_(p['ink'], p['ink']))), group('timeRest', awake(), time_('#e9e6ee', '#8d8894'), alpha=0),
         *[slot(k + 1, i) for k, i in enumerate((0, 4, 1, 3, 2))]]
f.write('\n'.join(scene), look=0)
