"""LUCENT · SERPENT: one snake is both hands. The head shows the minute, the tip of the tail shows the hour."""
from glance import *

f = Sketch('serpent', 'Serpent', 'Serpent', 'One snake is both hands. Its head shows the minute. The tip of its tail shows the hour.')
GAP = f'(({MIN_DEG} - {HOUR_DEG} + 300) % 360 + 60)'  # from the hour to the minute, 60 to 420 degrees: how much tail lies free
K = f'floor(({GAP} - 60) / 45)'


def tail(name):
    """Eight tails, each a little longer; the watch turns the right one to the hour and makes it meet the body."""
    ks = range(8)
    big = lambda k: f'152 / (152 - 0.1306 * ({82.5 + 45 * k:g} - {GAP}))'
    one = lambda k: group(f'tail{k}', transform('scaleX', big(k)), transform('scaleY', big(k)), sprite(f.p(f'{name}{k}')), **mid)
    return group('tail', transform('angle', HOUR_DEG), tag('Condition', '', tag('Expressions', '', *[f'<Expression name="k{k}">{K} == {k}</Expression>' for k in ks]), *[tag('Compare', a(expression=f'k{k}'), one(k)) for k in ks]), **mid)


def day(p, n):
    q = f.p('tongue')
    tongue = at(q, 0, -199, glide('scaleX', '[SECOND] % 4 == 1 ? 1 : 0.02', .18, 'EASE_OUT'), tint=p['tongue'], pivotX=round((240 - q['x']) / q['w'], 3), pivotY=.5)
    return group('snake', fade(), bar(0, 0, 480, 480, '#000000'), tail(f'tail{n}_'), group('body', transform('angle', MIN_DEG), tongue, sprite(f.p(f'snake{n}')), **mid),
                 *[image(f.p('glint')['res'], 190, 190, 100, 100, *[glide(t, f'190 + 182 * {fn}(rad({i * 180} - {NEXT} * 6))') for t, fn in (('x', 'sin'), ('y', 'cos'))], blendMode='OVERLAY') for i in (0, 1)])


say = lambda ink: T(TIME, 240, 240, 180, 'jost5', 60, ink, sp=-1)
rest = group('snakeRest', awake(), tail('resttail'), group('bodyRest', transform('angle', MIN_DEG), sprite(f.p('rest')), **mid), say(NIGHT), alpha=0)
scene = [f.looks(day), rest, sprite(f.p('dots'), ambient('alpha', 150, .8)), group('time', fade(), say('#ffffff')), *pair(f, [(0, -46, lambda p: p['c'][1]), (0, 46, lambda p: p['c'][1])], 21)]
f.write('\n'.join(scene), look=0)
