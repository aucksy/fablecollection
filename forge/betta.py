"""LUCENT · BETTA: two fish are the hands. The large fish shows the minute, the small one the hour."""
from glance import *

f = Sketch('betta', 'Betta', 'Betta', 'Two fish are the hands. The large fish shows the minute, the small one the hour.', digital=False)
ROOT_ = (240 - 69, 240 - 144)  # where the tail joins the body


def fish(who, deg, col, body, size, out, secs):
    fin = lambda n, tint, lo, hi, s, o: (lambda q: at(q, 0, 0, sway('angle', lo, hi, s), tint=tint, o=o, pivotX=round((ROOT_[0] - q['x']) / q['w'], 3), pivotY=round((ROOT_[1] - q['y']) / q['h'], 3)))(f.p(f'tail{n}'))
    return lambda p, n: group(who, transform('angle', deg), group('swim', sway('angle', -1.3, 1.3, secs),
        group('fish', at(f.p('glow'), -63, -147, tint=p[col][1], o=.24), fin(0, p[col][1], -4, 4, secs, 1), fin(1, p[col][2], 4, -3, secs, 1), fin(0, fblend(p[col][1], '#ffffff', .5), -3, 5, secs + 1, .5), fin(2, fblend(p[col][0], '#ffffff', .3), -4, 4, secs, 1), fin(2, p[col][0], -2, 5, secs + 1, .7), sprite(f.p(f'{body}{n}')),
              y=-out, scaleX=size, scaleY=size, **mid), **mid), **mid)


big, small = fish('minute', MIN_DEG, 'c', 'big', 1, 0, 2), fish('hour', HOUR_DEG, 'h', 'small', .5556, 13, 1)
asleep = lambda who, deg, size, out: group(who, transform('angle', deg), group('fish', sprite(f.p('rest')), y=-out, scaleX=size, scaleY=size, **mid), **mid)
scene = [sprite(f.p('dots'), ambient('alpha', 150, .8)), f.looks(lambda p, n: group('fishes', fade(), big(p, n), small(p, n))),
         group('fishesRest', awake(), asleep('minuteRest', MIN_DEG, 1, 0), asleep('hourRest', HOUR_DEG, .5556, 13), alpha=0),
         *pair(f, [(0, -17, lambda p: p['c'][0]), (0, 17, lambda p: p['h'][0])], 25)]
f.write('\n'.join(scene), look=0)
