"""LUCENT · ZIP: a black dress with a zip. It opens a little each minute, and silk comes out."""
from glance import *

f = Sketch('zip', 'Zip', 'Zip', 'A black dress with a zip. It opens a little each minute, and silk comes out.')
OPEN = '[MINUTE] / 60'
V = dict(x=0, y=-6, w=480, h=400, pivotX=0.5, pivotY=0)  # the opening is drawn for a full hour (400 high); the watch pulls it up
tall, down = glide('scaleY', f'0.78 + 0.22 * {OPEN}', 1, 'EASE_IN_OUT'), glide('y', f'66 + 88 * {OPEN}', 1, 'EASE_IN_OUT')
inside = lambda name, *k, **kw: at(f.p(name), 0, 6, *k, **kw)


def day(p, n):
    x = f.p(f'fold{n}_0')['x']
    silk = image(f.p(f'silk{n}')['res'], 0, 6, 480, 388)
    opening = group('opening', tall, silk, inside(f'fold{n}_0', sway('x', x - 7, x + 7, 5)), inside(f'fold{n}_1', sway('x', x + 9, x - 9, 6)), inside(f'cloth{n}'), **V)
    pull = f.p(f'pull{n}')
    return group('dress', fade(), opening, group('slider', down, sprite(f.p(f'seam{n}')), sprite(f.p(f'slider{n}')), at(pull, 0, 2, sway('angle', -7, 7, 2), pivotX=round((240 - pull['x']) / pull['w'], 3), pivotY=round((240 - pull['y']) / pull['h'], 3))))


say = lambda ink: T(TIME, 240, 142, 320, 'jost6', 92, ink, sp=-2)
rest = group('dressRest', awake(), group('openingRest', tall, inside('restv'), **V), group('sliderRest', down, sprite(f.p('restseam')), sprite(f.p('restslider'))), say(NIGHT), alpha=0)
scene = [f.looks(day), group('time', fade(), say('#ffffff')), rest, *pair(f, [(-142, 116, lambda p: p['m'][1]), (142, 116, lambda p: p['m'][1])], 25)]
f.write('\n'.join(scene), look=0)
