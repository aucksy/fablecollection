"""LUCENT · MIDNIGHT: a black cat in the dark. The time is in its eyes, and it blinks."""
from glance import *

f = Sketch('midnight', 'Midnight', 'Midnight', 'A black cat sits in the dark. The time is in its eyes, and it blinks.')
BLINK = 'fract([SECOND_MILLISECOND] / 15) &lt; 0.02'  # a cat closes its eyes for a moment, four times a minute


def eye(s, p, n):
    say = T(HOUR if s < 0 else MINUTE, 240, 241, 170, 'outfit6', 90, '#07040c', sp=-3)
    return group('eye', at(f.p('glow'), 0, 0, sway('alpha', 55, 88, 3), tint=p['c'][1]),
                 group('lid', glide('scaleY', f'{BLINK} ? 0.04 : 1', 0.13, 'EASE_IN_OUT'), sprite(f.p(f'eye{n}{"l" if s < 0 else "r"}')),
                       group('look', sway('x', -3, 3, 5), say), sprite(f.p('spark')), **mid), x=s * 104, y=-14)


day = lambda p, n: group('cat', fade(), sprite(f.p(f'cat{n}')), eye(-1, p, n), eye(1, p, n),
                         *[at(f.p(f'whisk{k}'), 0, 0, sway('angle', -1.2 * s, 1.6 * s, 2), pivotX=(.9, .1)[k == 'r'], pivotY=.5, tint=fblend('#ffffff', p['c'][0], .25)) for k, s in (('l', 1), ('r', -1))])
rest = group('catRest', awake(), sprite(f.p('rest')), T(HOUR, 136, 226, 170, 'outfit6', 78, NIGHT, sp=-3), T(MINUTE, 344, 226, 170, 'outfit6', 78, NIGHT, sp=-3), alpha=0)
f.write('\n'.join([f.looks(day), rest, *pair(f, [(-52, 162, lambda p: p['c'][0]), (52, 162, lambda p: p['c'][0])], 25)]), look=0)
