"""Zz-Ask: not a product. When does a blend still reach what lies below it? Each pair: pink and blue, MULTIPLY on white."""
from PIL import Image

from face import *

f = Face('Zz', 'Ask', 'Ask', '')
f.art('white', Image.new('RGBA', (400, 300), (255, 255, 255, 255)), trim=False)
f.art('dot', Image.new('RGBA', (60, 60), (255, 255, 255, 255)), trim=False)
W = lambda x, y, s: text(x - 20, y + 62, 130, 20, template('%s', f'&quot;{s}&quot;'), 'archivo_700', 13, '#ff000000')
out, spots = [image('white', 40, 90, 400, 300)], [(70 + 125 * (i % 3), 100 + 95 * (i // 3)) for i in range(9)]


def pair(i, name, make):
    x, y = spots[i]
    out.extend([make(x, y, '#ffff50a0', 'p'), make(x + 28, y + 14, '#ff30a0ff', 'b'), W(x, y, name)])


mul = lambda x, y, c, *k, **kw: image('dot', x, y, 55, 45, *k, tintColor=c, blendMode='MULTIPLY', **kw)
pair(0, 'bare', lambda x, y, c, n: mul(x, y, c))
pair(1, 'group', lambda x, y, c, n: group('g' + n, mul(x, y, c)))
pair(2, 'group moves', lambda x, y, c, n: group('m' + n, transform('x', '[SECOND] * 0.01'), mul(x, y, c)))
pair(3, 'condition', lambda x, y, c, n: cond('[SECOND] &gt;= 0', mul(x, y, c)))
pair(4, 'image moves', lambda x, y, c, n: mul(x, y, c, transform('x', f'{x} + [SECOND] * 0.01')))
pair(5, 'image alpha', lambda x, y, c, n: mul(x, y, c, transform('alpha', '[SECOND] &gt;= 0 ? 255 : 0')))
pair(6, 'half alpha', lambda x, y, c, n: mul(x, y, c, alpha=128))
pair(7, 'group turns', lambda x, y, c, n: group('t' + n, transform('angle', '[SECOND] * 0.01'), mul(x, y, c), pivotX=0.5, pivotY=0.5))
pair(8, 'cond + group', lambda x, y, c, n: cond('[SECOND] &gt;= 0', group('cg' + n, mul(x, y, c))))
f.write('\n'.join(out), Image.new('RGB', (450, 450), (20, 20, 24)))
