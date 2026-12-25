"""LUCENT · WEAVE: silk ribbons cross. The strong color on each ribbon shows how much."""
from glance import *

f = Sketch('weave', 'Weave', 'Weave', 'Silk ribbons cross. The strong color on each ribbon shows how much.')
S, B = 116, 104
far = lambda at_: math.sqrt(230 ** 2 - at_ ** 2)
L1 = round(far(S))
# ribbon: own number, colour, upright?, where it lies, the pieces that can be seen, where its words stand
RIB = [('power', 0, 1, -S, [(-240, -55), (55, 64), (168, 240)], (-S + 6, -S + 6)), ('heart', 1, 1, 0, [(-240, -168), (-64, -55), (55, 240)], (0, S + 4)),
       ('steps', 2, 1, S, [(-240, -55), (55, 64), (168, 240)], (S - 6, -S + 6)), ('sun', 3, 0, -S, [(-240, -168), (-64, 64), (168, 240)], (0, -S - 4)), ('rain', 4, 0, S, [(-240, -52), (52, 240)], None)]


def slot(i):
    own, c, upright, at_, bits, pos = RIB[i]
    L = far(at_)

    def body(p, n, fr, words, sign):
        e = f'({-L:.0f} + {2 * L:.0f} * ({fr}))'
        out = []
        for a0, a1 in bits:
            n_ = a1 - a0
            if upright:
                out.append(bar(at_ - B // 2 + 240, a0 + 240, B, n_, p['c'][c], glide('scaleY', f'clamp(({a1} + {e}) / {n_}, 0, 1)', 1.2, 'EASE_OUT'), pivotX=0.5, pivotY=1))
            else:
                out.append(bar(a0 + 240, at_ - B // 2 + 240, n_, B, p['c'][c], glide('scaleX', f'clamp(({e} - {a0}) / {n_}, 0, 1)', 1.2, 'EASE_OUT'), pivotX=0, pivotY=0.5))
        say = lambda ink: stack(sign, words, 240 + pos[0], 240 + pos[1], 'arch7', 27, ink, w=98) if pos else icon(sign, 240 - S + 8, 240 + S - 2, 30, ink) + '\n' + T(words, 240 + S - 8, 240 + S - 2, 92, 'arch7', 27, ink)
        return two_ways(out + [say(p['ink'])], [say('#a5a3ac')])
    return f.gauge(i + 1, own, body, room(at_ + 188, 0, 104, 480) if upright else room(0, at_ + 188, 480, 104))


scene = [f.looks(lambda p, n: sprite(f.p(f'bg{n}'), fade()) + '\n' + sprite(f.p(f'rest{n}'), awake(), alpha=0)), *[slot(i) for i in range(5)],
         f.looks(lambda p, n: group('band', fade(), sprite(f.p(f'over{n}')), bar(0, 290, 480, 5, p['sec'], glide('scaleX', f'{NEXT} / 60'), pivotX=0, pivotY=0.5), T(TIME, 240, 240, 420, 'arch7', 106, p['num'], sp=-4))),
         group('timeRest', awake(), T(TIME, 240, 240, 420, 'arch7', 106, '#e6e6ea', sp=-4), alpha=0)]
f.write('\n'.join(scene), look=0)
