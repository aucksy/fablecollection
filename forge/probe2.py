"""Zz-Ask*: not products. Each asks the real watch one question that the format's text does not answer."""
from PIL import Image

from face import *

SMALL = 'archivo_700'


def ask(name, rows):
    f = Face('Zz', name, name, '')
    f.art('white', Image.new('RGBA', (240, 120), (255, 255, 255, 255)), trim=False)
    f.art('dot', Image.new('RGBA', (60, 60), (255, 255, 255, 255)), trim=False)
    f.choice('sheet', 'Sheet', ['Auto', 'Light', 'Dark'])
    f.toggle('dots', 'Dots')
    L = lambda y, s: text(20, y, 200, 24, template('%s', f'&quot;{s}&quot;'), SMALL, 15, '#ff9aa4b0', align='END')
    V = lambda y, *p: text(230, y, 240, 24, template(*p), SMALL, 17, '#ffffffff', align='START')
    out = [n for i, (label, *p) in enumerate(rows) for n in (L(100 + 24 * i, label), V(100 + 24 * i, *p))]
    ring = lambda D, col: draw(0, 0, 480, 480, f'<Ellipse x="{240 - D / 2}" y="{240 - D / 2}" width="{D}" height="{D}"><Stroke color="{col}" thickness="1"/></Ellipse>')
    font_ = tag('Font', a(family=SMALL, size=20, color='#ffffffff'), template('%s', '&quot;RING Hg 417&quot;'))
    arc = lambda D, s, e, way: tag('PartText', a(x=0, y=0, width=480, height=480), tag('TextCircular', a(centerX=240, centerY=240, width=D, height=D, align='CENTER', startAngle=s, endAngle=e, direction=way), font_))
    out += [ring(420, '#ffff3030'), arc(420, -60, 60, 'CLOCKWISE'), arc(420, 240, 120, 'COUNTER_CLOCKWISE')]
    out += [image('white', 0, 250, 240, 120),
            text(120, 256, 240, 26, template('%s', '&quot;DIFFERENCE OUT&quot;'), SMALL, 20, '#fff4ead8', blendMode='DIFFERENCE'),
            f.slot(1, 'One', 120, 286, 240, 26, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [tag('Complication', a(type='EMPTY'), text(0, 0, 240, 26, template('%s', '&quot;DIFFERENCE SLOT&quot;'), SMALL, 20, '#fff4ead8', blendMode='DIFFERENCE'))], isCustomizable='TRUE')]
    out += [group('plain', image('dot', 60, 316, 60, 50, tintColor='#ffff50a0', blendMode='MULTIPLY'), image('dot', 90, 330, 60, 50, tintColor='#ff30a0ff', blendMode='MULTIPLY')),
            group('faded', image('dot', 160, 316, 60, 50, tintColor='#ffff50a0', blendMode='MULTIPLY'), image('dot', 190, 330, 60, 50, tintColor='#ff30a0ff', blendMode='MULTIPLY'), ambient('alpha', 0))]
    f.write('\n'.join(out), Image.new('RGB', (450, 450), (20, 20, 24)))


ask('AskA', [('list', '%s', '[CONFIGURATION.sheet]'), ('bool', '%s', '[CONFIGURATION.dots]')])
ask('AskB', [('list == 1', '%d', '[CONFIGURATION.sheet] == 1 ? 1 : 0'), ('bool', '%d', '[CONFIGURATION.dots] ? 1 : 0')])
ask('AskC', [('list == q1', '%d', '[CONFIGURATION.sheet] == &quot;1&quot; ? 1 : 0'), ('bool == qTRUE', '%d', '[CONFIGURATION.dots] == &quot;TRUE&quot; ? 1 : 0')])
