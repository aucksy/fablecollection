"""LUCENT · PAPER: figures folded from paper. The last one folds up and opens again as the next. The owner's pick KN-08."""
from svg import *

f = Face('Lucent', 'Paper', 'Paper', 'Figures folded from paper.')
f.clock = 'DIGITAL'
BG, PAPER, SHADE, INK, ACC = looks(f, [
    ('Kraft', '#EFE9DC', '#A5814F', '#CBBFA6', '#3A3428', '#CF4F27'), ('Indigo', '#E9ECF1', '#38579A', '#BFC8D8', '#1F2A42', '#E0632F'),
    ('Night', '#14171E', '#EBDDBE', '#05070B', '#E9E3D3', '#EE7A48'), ('Sakura', '#F8E6E4', '#CB5673', '#E2BFC2', '#4A2430', '#3F8C80'),
    ('Forest', '#14231A', '#D8B45C', '#08110B', '#F0E8D2', '#EE7F55')])
SZ, W, H = 168, 108, 132
base = digits(f, 'd', 'archivo_700', SZ, w=W, h=H)
STR = 15  # width of one fold


def folds(key, odd):
    """The same figures, but only the strips that face the light (or lie in the shade)."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTFont
    t = TTFont(font('archivo_700'))
    gs, cmap, u = t.getGlyphSet(), t.getBestCmap(), t['head'].unitsPerEm
    cap_ = getattr(t['OS/2'], 'sCapHeight', 0) or u * 0.7
    out = []
    for d in range(10):
        g = gs[cmap[48 + d]]
        p = SVGPathPen(gs)
        g.draw(p)
        k = SZ / u
        clip = f'<clipPath id="c"><path d="{p.getCommands()}" transform="translate({W / 2 - g.width * k / 2 + 4} {H / 2 + cap_ * k / 2 + 4}) scale({k} {-k})"/></clipPath>'
        s = ''.join(f'<path d="M{x} -10h{STR}L{x + STR - 36} 170h-{STR}Z" fill="{"#fff" if odd else "#000"}"/>' for x in range(-40 + (STR if odd else 0), 200, STR * 2))
        s += ''.join(f'<path d="M{x} -10L{x - 36} 170" stroke="#000" stroke-width=".9" opacity=".5"/>' for x in range(-40, 200, STR)) if not odd else ''
        out.append(f.art(f'{key}{d}', paint(f'<g clip-path="url(#c)">{s}</g>', defs=clip, view=(0, 0, 480, 480)).crop((0, 0, W + 8, H + 8)), x=0, y=0, trim=False))
    return out


lite, dark = folds('l', True), folds('k', False)
HV = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
VAL = (f'floor({HV} / 10)', f'({HV} % 10)', 'floor([MINUTE] / 10)', '([MINUTE] % 10)')
XC = (84, 176, 304, 396)
CY = 226
S59 = '[SECOND] == 59'
WHEN = (f'{HV} % 10 == 9 &amp;&amp; [MINUTE] == 59 &amp;&amp; {S59}', f'[MINUTE] == 59 &amp;&amp; {S59}', f'[MINUTE] % 10 == 9 &amp;&amp; {S59}', S59)
TWO = f'({HV} &gt; 9 || [IS_24_HOUR_MODE])'


def figure(i):
    x, v = XC[i], VAL[i]
    kids = [*number(base, x + 6, CY + 8, v, SHADE), *number(base, x, CY, v, PAPER),
            group(f'li{i}', sway('alpha', 26, 84, 3), *number(lite, x, CY, v, None)), group(f'da{i}', sway('alpha', 62, 24, 3), *number(dark, x, CY, v, None))]
    g = group(f'fig{i}', glide('scaleX', f'{WHEN[i]} ? 0.03 : 1', 0.8, 'EASE_IN_OUT'), *kids, pivotX=round(x / 480, 4), pivotY=0.5)
    return group('tensH', transform('alpha', f'{TWO} ? 255 : 0'), g) if i == 0 else g


plane = svg(f, 'plane', '<g transform="translate(225 225)"><path d="M30 0L-24 -15L-13 0L-24 15Z" fill="#fff"/><path d="M30 0L-13 0L-24 15Z" fill="#000" opacity=".22"/><path d="M-13 0L-20 -5L-19 -1Z" fill="#000" opacity=".3"/></g>')
trail = svg(f, 'trail', '<path d="M112 338Q225 372 338 338" fill="none" stroke="#fff" stroke-width="2.4" stroke-dasharray="1 9" stroke-linecap="round"/>')
tagL = svg(f, 'tag', '<path d="M150 74H300V108H168Z" fill="#fff"/>')
tagF = svg(f, 'tag_fold', '<path d="M150 74L168 108V74Z" fill="#000" opacity=".22"/>')
u = f'(({NEXT} % 60) / 59)'
shift = lambda *k: group('allFig', transform('x', f'{TWO} ? 0 : -46'), *k)
dots = lambda c: [disc(240, CY - 28, 9, c), disc(240, CY + 30, 9, c)]
done(f, [
    group('day', fade(), floor_(BG), sprite(tagL, tintColor=PAPER), sprite(tagF), shift(*[k for k in dots(ACC)], *[figure(i) for i in range(4)]),
          sprite(trail, tintColor=SHADE),
          group('fly', glide('x', f'{112 * K - 240:.0f} + {226 * K:.0f} * {u}'), glide('y', f'{338 * K - 240:.0f} + {68 * K:.0f} * {u} * (1 - {u})'), group('nose', glide('angle', f'17 - 34 * {u}'), put(plane, 225, 225, tintColor=ACC), pivotX=0.5, pivotY=0.5))),
    note(f, 1, 'Paper label', 184, 79, 132, 36, 'archivo_700', 22, BG, DAY, spacing=0.06),
    note(f, 2, 'Below', 200, 402, 110, 34, 'archivo_700', 22, INK, STEPS, icon=icons(f, 'steps')[0], tint=ACC),
    group('night', awake(1.0), group('allN', transform('x', f'{TWO} ? 0 : -46'), *dots(ACC), group('t0', transform('alpha', f'{TWO} ? 255 : 0'), *number(base, XC[0], CY, VAL[0], '#ffD9D2C2')), *[k for i in (1, 2, 3) for k in number(base, XC[i], CY, VAL[i], '#ffD9D2C2')]), alpha=0)])
