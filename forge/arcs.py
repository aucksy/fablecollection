"""Zz · ARCS: which shapes does a real watch cut a slot with? Every slot fills the whole dial; the shape decides what is left."""
import sys

from face import *

COL = ['#ffff3355', '#ffffaa22', '#ffffff44', '#ff33dd66', '#ff33aaff', '#ffaa55ff']


def arc(a0, a1, r0, r1):
    return f'<BoundingArc centerX="240" centerY="240" width="{r0 + r1}" height="{r0 + r1}" thickness="{r1 - r0}" startAngle="{a0}" endAngle="{a1}"/>'


WAYS = dict(A=lambda i: arc((i * 60 - 28) % 360, (i * 60 - 28) % 360 + 56, 90, 240),  # a true ring, 332 to 388
            B=lambda i: arc(i * 60 - 28, i * 60 + 28, 90, 240),  # the first one starts below zero
            C=lambda i: arc((i * 60 - 54) % 360, (i * 60 - 54) % 360 + 102, 90, 240) if i % 2 == 0 else arc((i * 60 - 9) % 360, (i * 60 - 9) % 360 + 18, 20, 80))
for k, way in WAYS.items():
    f = Face('Zz', 'Arcs' + k, 'Arcs ' + k, 'Which shapes cut a slot.')
    fill = lambda i: draw(0, 0, 480, 480, tag('Rectangle', a(x=0, y=0, width=480, height=480), f'<Fill color="{COL[i]}"/>'))
    f.write('\n'.join(f.slot(i + 1, f'Slot {i}', 0, 0, 480, 480, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [tag('Complication', a(type='EMPTY'), fill(i))], bounds=way(i)) for i in range(6)))
