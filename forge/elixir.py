"""LUCENT · ELIXIR: five glass bottles. Your day fills them."""
from glance import *

f = Sketch('elixir', 'Elixir', 'Elixir', 'Five glass bottles. Your day fills them.')
OWNS, Y0, Y1 = ['heart', 'power', 'steps', 'sun', 'rain'], [-26, -40, -40, -40, -26], [122, 190, 220, 190, 122]


def slot(i):
    x, y0, y1, g = 240 + (i - 2) * 83, Y0[i] + 240, Y1[i] + 240, (0, 1, 2, 1, 0)[i]
    h = y1 - y0
    loc = lambda name, dx=0, dy=0, *k, **kw: image(f.p(name)['res'], f.p(name)['x'] - 240 + 38 + dx, f.p(name)['y'] - 240 + dy, f.p(name)['w'], f.p(name)['h'], *k, **kw)

    def body(p, n, fr, words, sign):
        level = f'{h - 12} - {h - 20} * ({fr})'
        wave = lambda dx, dy, secs, sgn, **kw: loc('wave', dx, dy, sway('x', f.p('wave')['x'] - 202 + dx - 13 * sgn, f.p('wave')['x'] - 202 + dx + 13 * sgn, secs), **kw)
        up = f'(([SECOND] + {i * 7}) % 10)'
        liquid = group('bottle', loc(f'glass{g}', renderMode='MASK'),
                       group('rise', ambient('y', h, 1.2, .08 * i, 'EASE_OUT'), group('level', glide('y', level, 1.2, 'EASE_OUT'),
                             wave(6, -5, 3, -1, tintColor=hexc(p['c'][i], .42)), wave(0, 0, 2, 1, tintColor=hexc(p['c'][i])), loc('deep', tintColor=hexc(p['e'][i])),
                             group('air', glide('y', f'{up} == 9 ? {h} : ({h} - {h - 14} * ({up} + 1) / 10)'), loc('bubbles', 0, 0, glide('alpha', f'{up} &gt;= 8 ? 0 : 230'), alpha=0), w=76, h=60), w=76, h=300), w=76, h=h),
                       x=x - 38, y=y0, w=76, h=h)
        words_ = stack(sign, words, x, y1 - 46, 'jost6', 25, p['ink'], w=72)
        glint = group('glint', loc(f'glint{g}', tintColor='#66ffffff'), loc(f'rim{g}', tintColor=hexc(p['rim'])), x=x - 38, y=y0, w=80, h=h + 4)
        rest = group('bottle', loc(f'rim{g}', tintColor=hexc(p['c'][i], .6)), group('level', glide('y', level, 1.2), bar(6, 0, 9, 2, p['c'][i], alpha=190), bar(61, 0, 9, 2, p['c'][i], alpha=190), w=76, h=300), x=x - 38, y=y0, w=80, h=h + 4)
        return two_ways([liquid, glint, words_], [rest, stack(sign, words, x, y1 - 46, 'jost6', 25, '#a5a3ac', w=72)])
    return f.gauge(i + 1, OWNS[i], body, room(x - 40, y0 - 2, 80, h + 4))


time_ = lambda ink, soft: '\n'.join([T(DATE, 240, 54, 220, 'jost5', 19, soft, sp=3), T(TIME, 240, 128, 380, 'jost3', 118, ink, sp=-2)])
scene = [f.looks(lambda p, n: sprite(f.p(f'bg{n}'), fade())), *[slot(i) for i in range(5)],
         f.looks(lambda p, n: group('time', fade(), time_(p['ink'], p['ink']))), group('timeRest', awake(), time_('#eeeeee', '#888888'), alpha=0)]
f.write('\n'.join(scene), look=0)
