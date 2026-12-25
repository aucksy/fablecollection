"""forge.glance: shared by the faces of At a Glance and After Dark. Their art comes from forge/sketch through bake.py.

One LIST setting "look" picks the colours. Inside a slot, by_look() asks for it with a condition (settings branches cannot stand there).
A slot shows a RANGED_VALUE or SHORT_TEXT that the wearer picked, or (EMPTY) one of the watch's own live numbers.
"""
import json

from fontTools.ttLib import TTFont

from parts import *

FAM = dict(jost3='jost_300', jost4='jost_400', jost5='jost_500', jost6='jost_600', outfit3='outfit_300', outfit6='outfit_600', space5='spacegrotesk_500', arch7='archivo_700')
_mid = {}
TIME = template('%d:%s', '[IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12]', '[MINUTE_Z]')
HOUR, MINUTE = template('%d', '[IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12]'), template('%s', '[MINUTE_Z]')
DATE = tag('Upper', '', template('%s %d', '[DAY_OF_WEEK_S]', '[DAY]'))
LOOK = '[CONFIGURATION.look]'
C = '[COMPLICATION.RANGED_VALUE_%s]'
RANGE = f'clamp(({C % "VALUE"} - {C % "MIN"}) / ({C % "MAX"} - {C % "MIN"}), 0, 1)'
WX = '[WEATHER.IS_AVAILABLE] == 1'
DEGREE = '[WEATHER.TEMPERATURE_UNIT] == 2 ? ([WEATHER.TEMPERATURE] - 14) / 90 : ([WEATHER.TEMPERATURE] + 10) / 50'
DRY, NONE = '[WEATHER.IS_AVAILABLE] != 1', ('%s', '&quot;--&quot;')  # no weather, no reading
FULL = '(0.5 - 0.5 * cos(rad([MOON_PHASE_POSITION] * 12.1907)))'
# what the watch knows by itself: how full (0 to 1), the words, the sign
OWN = dict(
    power=('clamp([BATTERY_PERCENT] / 100, 0, 1)', ('%d%%', '[BATTERY_PERCENT]')),
    steps=('clamp([STEP_COUNT] / 10000, 0, 1)', ('%.1fK', '[STEP_COUNT] / 1000'), '[STEP_COUNT] &lt; 1000', ('%d', '[STEP_COUNT]')),
    heart=('clamp(([HEART_RATE] - 40) / 100, 0, 1)', ('%d', '[HEART_RATE]'), '[HEART_RATE] &lt; 30', NONE),
    sun=(f'{WX} ? clamp({DEGREE}, 0, 1) : 0', ('%d°', '[WEATHER.TEMPERATURE]'), DRY, NONE),
    rain=(f'{WX} ? clamp([WEATHER.CHANCE_OF_PRECIPITATION] / 100, 0, 1) : 0', ('%d%%', '[WEATHER.CHANCE_OF_PRECIPITATION]'), DRY, NONE),
    moon=(FULL, ('%d%%', f'round({FULL} * 100)')))
TITLES = dict(power='Battery', steps='Steps', heart='Heart rate', sun='Temperature', rain='Chance of rain', moon='Moon')


def hexc(c, o=1.0):
    """#rrggbb or #rrggbbaa (as in the sketch) to the watch's #aarrggbb."""
    c = c.lstrip('#')
    if len(c) == 8:
        o *= int(c[6:], 16) / 255
    return f'#{round(o * 255):02x}{c[:6]}'


def middle(font_name, size):
    """How far the middle of the figures lies below the middle of the text's box."""
    if font_name not in _mid:
        t = TTFont(font(font_name))
        up, down, em = t['hhea'].ascent, -t['hhea'].descent, t['head'].unitsPerEm
        g = t.getGlyphSet()
        from fontTools.pens.boundsPen import BoundsPen
        p = BoundsPen(g)
        g[t.getBestCmap()[ord('0')]].draw(p)
        _mid[font_name] = ((up - down) / 2 - p.bounds[3] / 2) / em
    return _mid[font_name] * size


class Words:
    """Words with another form when expr is true: few steps, no reading yet."""
    def __init__(self, main, expr=None, other=None):
        self.main, self.expr, self.other = template(*main), expr, other and template(*other)


def T(body, x, y, w, fam, size, color, *kids, sp=0, align='CENTER', **kw):
    """Words whose figures have their middle at y. x = the middle (CENTER), the left edge (START) or the right edge (END)."""
    if isinstance(body, Words):
        again = lambda b: T(b, x, y, w, fam, size, color, *kids, sp=sp, align=align, **kw)
        return cond(body.expr, again(body.other), again(body.main), 'form') if body.expr else again(body.main)
    n = FAM[fam]
    h = round(size * 1.6 / 2) * 2
    left = {'CENTER': x - w / 2, 'START': x, 'END': x - w}[align]
    return text(round(left), round(y - middle(n, size) - h / 2), w, h, body, n, size, hexc(color), *kids, align=align, spacing=round(sp / size, 3) or None, **kw)


class Sketch(Face):
    def __init__(self, key, name, label, blurb, digital=True):
        super().__init__('Lucent', name, label, blurb)
        self.key = key
        with open(os.path.join(ROOT, 'forge', 'art', key, 'parts.json'), encoding='utf-8') as f:
            d = json.load(f)
        self.L, self.X, self.parts, self.made = d['L'], d.get('X', {}), {p['name']: p for p in d['parts']}, {}
        self.clock = 'DIGITAL' if digital else 'ANALOG'
        self.effort = 4  # these pictures are large and soft: 6 takes minutes and saves nothing
        self.choice('look', 'Colors', [p['n'] for p in self.L])

    def p(self, name):
        """A part, where the sketch drew it."""
        if name not in self.made:
            from PIL import Image
            q = self.parts[name]
            im = Image.open(os.path.join(ROOT, 'forge', 'art', self.key, name + '.png')).convert('RGBA')
            self.made[name] = self.art(name.lower(), im, x=q['x'], y=q['y'], webp=q['webp'])
        return self.made[name]

    def _w(self, rel, s):
        super()._w(rel, re.sub(r'>\n\s*<', '><', s) if rel.endswith('watchface.xml') else s)  # four colors in each slot make a long text: no indents

    def looks(self, fn):
        return Face.pick('look', [group('look', fn(p, n)) for n, p in enumerate(self.L)])

    def by_look(self, fn):
        out = fn(self.L[-1], len(self.L) - 1)
        for n in range(len(self.L) - 2, -1, -1):
            out = cond(f'{LOOK} == {n}', fn(self.L[n], n), out, 'look')
        return out

    def gauge(self, sid, own, body, bounds, box=(0, 0, 480, 480), kinds=('RANGED_VALUE', 'SHORT_TEXT', 'EMPTY')):
        """body(look, n, how full, words, sign) draws the slot. The three kinds differ only in where these come from."""
        fr, *words = OWN[own]
        mono = '[COMPLICATION.MONOCHROMATIC_IMAGE]'
        ways = dict(EMPTY=(fr, words, self.p('ic_' + own)['res']), RANGED_VALUE=(RANGE, [('%s', '[COMPLICATION.TEXT]')], mono), SHORT_TEXT=('1', [('%s', '[COMPLICATION.TEXT]')], mono))
        return self.slot(sid, TITLES[own], *box, kinds, 'EMPTY', 'EMPTY',
                         [tag('Complication', a(type=k), self.by_look(lambda p, n: body(p, n, ways[k][0], Words(*ways[k][1]), ways[k][2]))) for k in kinds],
                         bounds=bounds, isCustomizable='TRUE')


# The watch cuts all that a slot draws outside these shapes, and a finger finds the slot by them.
def room(x, y, w, h):
    """A box; x, y = its upper left corner on the 480 dial."""
    return f'<BoundingBox x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}"/>'


def wedge(a0, a1):
    """A piece of cake from the middle of the dial to its edge, a0 to a1 degrees clockwise from twelve."""
    a0 %= 360
    return f'<BoundingArc centerX="240" centerY="240" width="480" height="480" thickness="480" startAngle="{a0}" endAngle="{a0 + (a1 - a0) % 360}"/>'


def icon(res, x, y, s, color, *kids, **kw):
    """The signs of the sketch: 24 units in a 28 px picture. A sign from another app fills its picture, so both look alike."""
    k = round(s * 28 / 24 if res[0] != '[' else s)
    return image(res, round(x - k / 2), round(y - k / 2), k, k, *kids, tintColor=hexc(color), **kw)


def stack(res, words, x, y, fam, size, ink, soft=None, w=104):
    """The sign above, the number below (x, y on the 480 dial)."""
    return icon(res, x, y - size * .62, size * .86, soft or ink) + '\n' + T(words, x, y + size * .5, w, fam, size, ink)


def two_ways(day, rest, d=0.7):
    """Awake, and in the always-on view."""
    return group('day', fade(d), *day) + '\n' + group('rest', awake(d), *rest, alpha=0)


mid = dict(pivotX=0.5, pivotY=0.5)
_amb = ambient
ambient = lambda target, value, dur=None, *r, **k: _amb(target, value, min(dur, 1.0) if dur else dur, *r, **k)  # the watch takes one second at most
wake = lambda target, low, secs=0.9, start=0.0, ease='EASE_OUT': ambient(target, low, secs, start, ease)


def at(spr, dx=0, dy=0, *kids, tint=None, o=1.0, **kw):
    """A part, moved by dx, dy from where it was drawn, in one color."""
    return image(spr['res'], round(spr['x'] + dx), round(spr['y'] + dy), spr['w'], spr['h'], *kids, tintColor=hexc(tint, o) if tint else None, **kw)


def bar(x, y, w, h, color, *kids, **kw):
    return draw(x, y, w, h, tag('Rectangle', a(x=0, y=0, width=w, height=h), f'<Fill color="{hexc(color)}"/>'), *kids, **kw)


# ---------- After Dark: two numbers beside their signs, on black ----------
GREY, DIM, NIGHT = '#9b98a3', '#77747f', '#dcd9e2'  # always-on: numbers, signs, time
H = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
ONE = f'{H} &lt; 10'  # an hour of one figure
FIGURES = [f'floor({H} / 10)', f'{H} % 10', 'floor([MINUTE] / 10)', '[MINUTE] % 10']


def figure(i, fn):
    """The drawing fn(0..9) of figure i of the time: 0, 1 = hour, 2, 3 = minute. An hour of one figure has no figure 0."""
    ds = range(0 if i else 1, 10)
    return tag('Condition', '', tag('Expressions', '', *[f'<Expression name="d{d}">{FIGURES[i]} == {d}</Expression>' for d in ds]), *[tag('Compare', a(expression=f'd{d}'), fn(d)) for d in ds])


def beside(res, words, x, y, size, ink, soft, w=78):
    """The sign on the left, the number on the right; x, y = the middle of both on the 480 dial."""
    k = size * .82
    left = x - (size * 2.0 + k + 5) / 2
    return icon(res, left + k / 2, y, k, soft) + '\n' + T(words, left + k + 5, y, w, 'jost6', size, ink, align='START')


def pair(f, spots, size, ink='#ffffff', w=78):
    """The two slots of a dark face. spots = (x, y, colour of the sign in a look) from the middle of the dial."""
    out = []
    for i, (x, y, soft) in enumerate(spots):
        x, y = x + 240, y + 240
        body = lambda p, n, fr, words, sign: two_ways([beside(sign, words, x, y, size, ink, soft(p), w)], [beside(sign, words, x, y, size, GREY, DIM, w)])
        wide = size * 2.0 + size * .82 + 5
        out.append(f.gauge(i + 1, ('power', 'steps')[i], body, room(x - wide / 2 - 6, y - size * .8, wide + 14, size * 1.6)))
    return out


def fblend(c, d, k):
    """The colour between c and d."""
    c, d = c.lstrip('#'), d.lstrip('#')
    return '#' + ''.join(f'{round(int(c[i:i + 2], 16) * (1 - k) + int(d[i:i + 2], 16) * k):02x}' for i in (0, 2, 4))
