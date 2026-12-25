"""LUCENT · INSOMNIA: a dark house at night. The people who are awake write the time with their windows."""
from glance import *

f = Sketch('insomnia', 'Insomnia', 'Insomnia', 'A dark house at night. The people who are awake write the time with their windows.')
Y0, CH = f.X['y0'], f.X['ch']
PLACE = [(-62, Y0 + 2.5 * CH), (62, Y0 + 2.5 * CH), (-62, Y0 + 8.5 * CH), (62, Y0 + 8.5 * CH)]


def figures(fn):
    return [group('ones', transform('x', f'{ONE} ? 0 : {x}'), figure(i, lambda d: fn(d, 0, y))) if i == 1 else figure(i, lambda d: fn(d, x, y)) for i, (x, y) in enumerate(PLACE)]


def day(p, n):
    glow = figures(lambda d, x, y: at(f.p(f'halo{d}'), x, y, tint=p['c'][1]))
    return group('night', fade(), sprite(f.p(f'house{n}')), sprite(f.p('stars0'), sway('alpha', 255, 60, 3)), sprite(f.p('stars1'), sway('alpha', 80, 255, 2)),
                 at(f.p('beacon'), 58, round(Y0 - 51), sway('alpha', 255, 70, 1)), group('glow', sway('alpha', 255, 200, 2), *glow), *figures(lambda d, x, y: at(f.p(f'win{n}_{d}'), x, y)))


def slots():
    out = []
    for i, x in enumerate((50, 430)):
        body = lambda p, n, fr, words, sign: two_ways([stack(sign, words, x, 248, 'jost6', 24, '#ffffff', p['c'][1], w=80)], [stack(sign, words, x, 248, 'jost6', 24, GREY, DIM, w=80)])
        out.append(f.gauge(i + 1, ('power', 'steps')[i], body, room(x - 40, 215, 80, 66)))
    return out


scene = [f.looks(day), group('timeRest', awake(), *figures(lambda d, x, y: at(f.p(f'rest{d}'), x, y)), alpha=0), *slots()]
f.write('\n'.join(scene), look=0)
