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
FULL = '(0.5 - 0.5 * cos(rad([MOON_PHASE_POSITION] * 12.1907)))'
# what the watch knows by itself: how full (0 to 1), the words, the sign
OWN = dict(
    power=('clamp([BATTERY_PERCENT] / 100, 0, 1)', ('%d%%', '[BATTERY_PERCENT]')),
    steps=('clamp([STEP_COUNT] / 10000, 0, 1)', ('%.1fK', '[STEP_COUNT] / 1000')),
    heart=('clamp(([HEART_RATE] - 40) / 100, 0, 1)', ('%s', '[HEART_RATE] &gt; 30 ? [HEART_RATE] : &quot;--&quot;')),
    sun=(f'{WX} ? clamp({DEGREE}, 0, 1) : 0', ('%s°', f'{WX} ? [WEATHER.TEMPERATURE] : &quot;--&quot;')),
    rain=(f'{WX} ? clamp([WEATHER.CHANCE_OF_PRECIPITATION] / 100, 0, 1) : 0', ('%s%%', f'{WX} ? [WEATHER.CHANCE_OF_PRECIPITATION] : &quot;--&quot;')),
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


def T(body, x, y, w, fam, size, color, *kids, sp=0, align='CENTER', **kw):
    """Words whose figures have their middle at y. x = the middle (CENTER), the left edge (START) or the right edge (END)."""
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
        self.L, self.parts, self.made = d['L'], {p['name']: p for p in d['parts']}, {}
        self.clock = 'DIGITAL' if digital else 'ANALOG'
        self.choice('look', 'Colors', [p['n'] for p in self.L])

    def p(self, name):
        """A part, where the sketch drew it."""
        if name not in self.made:
            from PIL import Image
            q = self.parts[name]
            im = Image.open(os.path.join(ROOT, 'forge', 'art', self.key, name + '.png')).convert('RGBA')
            self.made[name] = self.art(name.lower(), im, x=q['x'], y=q['y'], webp=q['webp'])
        return self.made[name]

    def looks(self, fn):
        return Face.pick('look', [group('look', fn(p, n)) for n, p in enumerate(self.L)])

    def by_look(self, fn):
        out = fn(self.L[-1], len(self.L) - 1)
        for n in range(len(self.L) - 2, -1, -1):
            out = cond(f'{LOOK} == {n}', fn(self.L[n], n), out, 'look')
        return out

    def gauge(self, sid, own, body, bounds, box=(0, 0, 480, 480), kinds=('RANGED_VALUE', 'SHORT_TEXT', 'EMPTY')):
        """body(look, n, how full, words, sign) draws the slot. The three kinds differ only in where these come from."""
        fr, words = OWN[own]
        mono = '[COMPLICATION.MONOCHROMATIC_IMAGE]'
        ways = dict(EMPTY=(fr, words, self.p('ic_' + own)['res']), RANGED_VALUE=(RANGE, ('%s', '[COMPLICATION.TEXT]'), mono), SHORT_TEXT=('1', ('%s', '[COMPLICATION.TEXT]'), mono))
        return self.slot(sid, TITLES[own], *box, kinds, 'EMPTY', 'EMPTY',
                         [tag('Complication', a(type=k), self.by_look(lambda p, n: body(p, n, ways[k][0], template(*ways[k][1]), ways[k][2]))) for k in kinds],
                         bounds=bounds, isCustomizable='TRUE')


def oval(x, y, w, h=None):
    """Where a finger finds the slot: an oval round x, y."""
    h = h or w
    return f'<BoundingOval x="{round(240 + x - w / 2)}" y="{round(240 + y - h / 2)}" width="{w}" height="{h}"/>'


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
wake = lambda target, low, secs=0.9, start=0.0, ease='EASE_OUT': ambient(target, low, secs, start, ease)
