"""LUCENT · LANTERN: a small man and his dog walk past the time all night. The numbers shine where his lantern is."""
from glance import *

f = Sketch('lantern', 'Lantern', 'Lantern', 'A small man and his dog walk past the time all night. The numbers shine where his lantern is.')
RIGHT = '[SECOND] &lt; 30'  # half a minute there, half a minute back
WALK = '(172 - 344 * abs([SECOND] - 29) / 30)'  # where he is one second from now
LAMP = f'({WALK} + ({RIGHT} ? 35 : -35))'
PLACE = [-156, -64, 64, 156]
SIZE, CY = 156, -16


def digits(color, dy=0, fam='outfit6', name='n'):
    out = []
    for i, x in enumerate(PLACE):
        t = lambda px: T(template('%d', FIGURES[i]), px + 240, CY + dy + 240, 132, fam, SIZE, color)
        out.append(cond(f'{H} &gt; 9', t(x)) if i == 0 else group(f'{name}1', transform('x', f'{ONE} ? -110 : {x}'), t(0)) if i == 1 else t(x))
    return out


def wet():
    q = lambda i, x: figure(i, lambda d: at(f.p(f'wet{d}'), x, 41))
    return [q(0, PLACE[0]), group('wet1', transform('x', f'{ONE} ? -110 : {PLACE[1]}'), q(1, 0)), q(2, PLACE[2]), q(3, PLACE[3])]


def man(p, n, k):
    s, y = (1, -1)[k == 'l'], 80
    leg = lambda x, dy, name, deg, secs, off=0: (lambda q: at(q, x, dy + y, sway('angle', off - deg, off + deg, secs), pivotX=.5, pivotY=round((240 - q['y']) / q['h'], 3)))(f.p(name))
    lean = 0 if s > 0 else 44  # the tail is drawn for a dog that walks to the right
    q = f.p('tail')
    tail = at(q, s * -46 * 1.4, y - 17, sway('angle', lean - 9, lean + 9, 1), pivotX=round((240 - q['x']) / q['w'], 3), pivotY=round((240 - q['y']) / q['h'], 3))
    paws = [leg(s * (x - 36) * 1.4, -11, 'paw', d, 1) for x, d in ((-8, 13), (-6, -13), (6, -13), (8, 13))]
    return '\n'.join([leg(0, -26, 'leg', 17, 1), leg(0, -26, 'leg', -17, 1), *paws, tail, at(f.p(f'body{k}'), 0, y), at(f.p(f'rim{k}'), 0, y, tint=p['c'][0]), at(f.p(f'lamp{k}'), 0, y), at(f.p(f'frame{k}'), 0, y, tint=p['c'][1])])


def day(p, n):
    beam = lambda name, dy=34: group(name, glide('x', LAMP), at(f.p(f'light{n}'), 0, dy))
    side = fblend('#000000', p['c'][2], .52)
    back = [group(f'side{i}', glide('x', f'{-i * .75:g} * clamp({LAMP} / 90, -1, 1)'), *digits(fblend(side, '#000000', i / 14), -i * .7, name=f'b{i}'), y=0) for i in (10, 7, 4)]
    return group('night', fade(), group('lamp', glide('x', LAMP), at(f.p('glow'), 0, 34, sway('alpha', 70, 84, 1), tint=p['c'][1])), *back,
                 group('numbers', group('mask', *digits('#ffffff'), renderMode='MASK'), beam('beam')),
                 group('floor', group('wet', *wet(), renderMode='MASK'), beam('below', 60), alpha=190),
                 group('pool', glide('x', LAMP), at(f.p('pool'), 0, 81, tint=p['c'][1], o=.85), *[group(f'flies{j}', turn((6, -4, 3)[j]), at(f.p(f'flies{j}'), 0, 0, sway('alpha', 255, 70, (1, 2, 3)[j]), tint=p['c'][0]), y=8, **mid) for j in range(3)]),
                 group('walk', glide('x', WALK), cond(RIGHT, man(p, n, 'r'), man(p, n, 'l'))))


rest = group('nightRest', awake(), *digits('#a5a3ac', fam='outfit3', name='rest'), at(f.p('restman'), 0, 80), alpha=0)
scene = [f.looks(day), rest, *pair(f, [(-58, 146, lambda p: p['c'][1]), (58, 146, lambda p: p['c'][1])], 26)]
f.write('\n'.join(scene), look=0)
