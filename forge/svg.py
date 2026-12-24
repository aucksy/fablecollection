"""forge.svg: the drawing code of a pick (SVG, 450 x 450) becomes sprites. Everything here takes numbers of the 450 drawing and gives the 480 dial.

    s = svg(f, 'wing', '<path d="..." fill="#fff"/>')      a trimmed sprite, placed where it was drawn
Draw in white: the watch gives the colour (tintColor). opacity in the drawing stays.
"""
import io

import numpy as np
import resvg_py
from PIL import Image

from parts import *

K = 480 / 450
FONT_OF = {'D': 'bodonimoda_600', 'O': 'outfit_600', 'J': 'jost_500', 'M': 'ibm_plex_mono_semibold', 'B': 'bigshouldersdisplay_800', 'C': 'cormorant_garamond_semibold',
           'L': 'marcellus_400', 'W': 'barlow_condensed_semibold', 'A': 'archivo_700', 'K': 'archivo_black'}


def paint(frag, defs='', ss=2, view=(0, 0, 450, 450)):
    """SVG code -> PIL picture of the whole dial (480 x 480), smooth edges."""
    n = 480 * ss
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, view))}" width="{n}" height="{n}"><defs>{defs}</defs>{frag}</svg>'
    im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s, width=n, height=n, skip_system_fonts=True)))).convert('RGBA')
    a = np.asarray(im, np.float32) / 255
    pm = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3]])
    pm = pm.reshape(480, ss, 480, ss, 4).mean((1, 3))
    rgb = np.where(pm[..., 3:4] > 1e-4, pm[..., :3] / np.maximum(pm[..., 3:4], 1e-4), 0)
    return Image.fromarray(np.round(np.dstack([rgb, pm[..., 3]]) * 255).clip(0, 255).astype(np.uint8), 'RGBA')


def svg(f, key, frag, defs='', webp=0, trim=True):
    return f.art(key, paint(frag, defs), x=0, y=0, trim=trim, webp=webp)


def put(s, x, y, *kids, **kw):
    """A sprite with its middle at x, y of the 450 drawing."""
    return image(s['res'], round(x * K - s['w'] / 2), round(y * K - s['h'] / 2), s['w'], s['h'], *kids, **kw)


def about(name, x, y, *kids, r=None, **kw):
    """A group that turns or grows about the point x, y of the 450 drawing. Its content keeps dial positions."""
    return group(name, *kids, pivotX=round(x * K / 480, 4), pivotY=round(y * K / 480, 4), **kw)


fillc = lambda c: f'<Fill color="{c}"/>'
line = lambda c, t, cap='BUTT': f'<Stroke color="{c}" thickness="{t}" cap="{cap}"/>'
rect = lambda x, y, w, h, c, r=0: draw(round(x), round(y), round(w), round(h), (f'<RoundRectangle x="0" y="0" width="{round(w)}" height="{round(h)}" cornerRadiusX="{r}" cornerRadiusY="{r}">'
                                       if r else f'<Rectangle x="0" y="0" width="{round(w)}" height="{round(h)}">') + fillc(c) + ('</RoundRectangle>' if r else '</Rectangle>'))
floor_ = lambda c: rect(0, 0, 480, 480, c)
disc = lambda x, y, r, c, *k: draw(round(x - r), round(y - r), round(2 * r), round(2 * r), f'<Ellipse x="0" y="0" width="{round(2 * r)}" height="{round(2 * r)}">{fillc(c)}</Ellipse>', *k)


def arc(cx, cy, r, a0, a1, c, th, end=None, start=None, cap='ROUND'):
    """Degrees clockwise from twelve; end / start = an expression that moves that side."""
    return draw(0, 0, 480, 480, tag('Arc', a(centerX=cx, centerY=cy, width=2 * r, height=2 * r, startAngle=a0, endAngle=a1, direction='CLOCKWISE'),
                                    transform('endAngle', end) if end else '', transform('startAngle', start) if start else '', line(c, th, cap)))


HR = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
TIME = template('%d:%s', HR, '[MINUTE_Z]')
HH, MM = template('%d', HR), template('%s', '[MINUTE_Z]')
HH2 = template('%s', '[IS_24_HOUR_MODE] ? [HOUR_0_23_Z] : [HOUR_1_12_Z]')
up = lambda body: tag('Upper', '', body)
DATE = up(template('%s %d %s', '[DAY_OF_WEEK_S]', '[DAY]', '[MONTH_S]'))
DAY = up(template('%s %d', '[DAY_OF_WEEK_S]', '[DAY]'))
STEPS, BATT = template('%d', '[STEP_COUNT]'), template('%d%%', '[BATTERY_PERCENT]')
PULSE_ = template('%s', '[HEART_RATE] &gt; 30 ? [HEART_RATE] : &quot;--&quot;')
GOAL = 'clamp([STEP_COUNT] / 10000, 0, 1)'
EVEN = '[SECOND] % 2 == 0'


def note(f, sid, title, x, y, w, h, fam, size, col, body, *kids, align='CENTER', icon=None, tint=None, spacing=None, under='', pad=0, stack=False):
    """A place on the dial that shows `body` until its owner chooses something else. x, y, w, h on the 480 dial.

    icon stands left of the words (pad = room before it), or over them when stack is set.
    """
    ih = icon['h'] if icon else 0
    gap = pad + ih + 8 if icon else pad
    if stack:
        top = round(h * 0.17)
        words = lambda b: text(4, top + ih, w - 8, h - top - ih - round(h * 0.12), b, fam, size, col, fit=1, spacing=spacing)
        sign = lambda res, iw, i_h: image(res, round((w - iw) / 2), top, iw, i_h, tintColor=tint or col)
        own = tag('Complication', a(type='EMPTY'), under, sign(icon['res'], icon['w'], ih), words(body))
        val = up(template('%s', '[COMPLICATION.TEXT]'))
        other = cond(NULL('MONOCHROMATIC_IMAGE'), group('withIcon', sign('[COMPLICATION.MONOCHROMATIC_IMAGE]', ih + 2, ih + 2), words(val), w=w, h=h), text(6, 0, w - 12, h, val, fam, size, col, fit=1, spacing=spacing), 'icon')
    else:
        t = lambda b, dx: text(dx, 0, w - dx - pad // 2, h, b, fam, size, col, align='START' if icon else align, fit=1, spacing=spacing)
        own = tag('Complication', a(type='EMPTY'), under, image(icon['res'], pad, round((h - ih) / 2), icon['w'], ih, tintColor=tint or col) if icon else '', t(body, gap))
        val = up(template('%s', '[COMPLICATION.TEXT]'))
        if icon:
            other = cond(NULL('MONOCHROMATIC_IMAGE'), group('withIcon', image('[COMPLICATION.MONOCHROMATIC_IMAGE]', pad, round((h - ih) / 2), ih, ih, tintColor=tint or col), t(val, gap), w=w, h=h), t(val, pad), 'icon')
        else:
            other = t(val, pad)
    return f.slot(sid, title, round(x), round(y), round(w), round(h), ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY', [own, tag('Complication', a(type='SHORT_TEXT'), under, other)],
                  ambient('alpha', 0), *kids, bounds=f'<BoundingBox x="0" y="0" width="{round(w)}" height="{round(h)}"/>', isCustomizable='TRUE')


pill = lambda w, h, c, edge='', r=None: draw(0, 0, round(w), round(h), f'<RoundRectangle x="1" y="1" width="{round(w) - 2}" height="{round(h) - 2}" cornerRadiusX="{r or round(h / 2)}" cornerRadiusY="{r or round(h / 2)}">{fillc(c) if c else ""}{edge}</RoundRectangle>')


def icons(f, *names):
    """Small filled signs, 20 px: heart, bolt, steps, sun."""
    w = Canvas().sub(-11, -11, 11, 11)
    sd = {}
    sd['heart'] = lambda: union(circle(np.abs(w.x), w.y, 4.3, 3.7, -2.6), poly(w.x, w.y, [(-7.6, -0.8), (0, -3.2), (7.6, -0.8), (0, 8.0)]))
    sd['bolt'] = lambda: poly(w.x, w.y, [(2.8, -9), (-5.8, 1.6), (-0.6, 1.6), (-2.8, 9), (5.8, -2), (0.6, -2)]) - 0.3

    def foot(X, Y, m):
        a_, b_ = rot(w.x - X, w.y - Y, 10 * m)
        return union(circle(a_ / 0.72, b_, 4.1, 0, -2.6) * 0.8, circle(a_, b_, 2.3, 0.3 * m, 5.2))
    sd['steps'] = lambda: union(foot(-4.4, 2, -1), foot(4.4, -2.4, 1))
    return [art(f, 'ic_' + n, w, fill(w, sd[n](), '#ffffff'), tone=False) for n in names]


def looks(f, rows, title='Colours'):
    f.colors('look', title, [(n, argbs(*c)) for n, *c in rows])
    return [cfg('look', i) for i in range(len(rows[0]) - 1)]


def done(f, scene, **k):
    f.write('\n'.join(scene), look=0, **k)


def digits(f, key, fam, size, frag=None, w=None, h=None, **paint_):
    """Ten sprites 0..9 of one size, for figures that text cannot make (an outline, a texture). frag = SVG attributes of the glyph."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTFont
    t = TTFont(font(fam))
    gs, cmap, u = t.getGlyphSet(), t.getBestCmap(), t['head'].unitsPerEm
    out = []
    w, h = w or size * 0.7, h or size
    cap_ = getattr(t['OS/2'], 'sCapHeight', 0) or u * 0.7
    for d in range(10):
        g = gs[cmap[48 + d]]
        p = SVGPathPen(gs)
        g.draw(p)
        k = size / u
        q = f'<path d="{p.getCommands()}" transform="translate({w / 2 - g.width * k / 2 + 4} {h / 2 + cap_ * k / 2 + 4}) scale({k} {-k})" {frag or "fill=" + chr(34) + "#fff" + chr(34)}/>'
        im = paint(q, view=(0, 0, 480, 480)).crop((0, 0, round(w) + 8, round(h) + 8))
        out.append(f.art(f'{key}{d}', im, x=0, y=0, trim=False))
    return out


def number(spr, x, y, value, col, *kids, **kw):
    """One figure of `value` (0..9) with its middle at x, y of the 480 dial."""
    return [image(s['res'], round(x - s['w'] / 2), round(y - s['h'] / 2), s['w'], s['h'], *kids, transform('alpha', f'{value} == {d} ? 255 : 0'), tintColor=col, **kw) for d, s in enumerate(spr)]


def soft(f, cx, cy, r, key='soft'):
    """The round light of the ground: white, strong at cx, cy (percent), gone at r percent. Tint it with the lighter ground colour."""
    return svg(f, key, '<circle cx="225" cy="225" r="226" fill="url(#g)"/>',
               f'<radialGradient id="g" cx="{cx}%" cy="{cy}%" r="{r}%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>', trim=False)


def area(f, key, frag, x, y, w, h, defs='', webp=0):
    """Like svg(), for art that is larger than the dial or lies partly outside it (a sea, a curtain). x, y, w, h of the 450 drawing."""
    ss, W, H = 2, round(w * K), round(h * K)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" preserveAspectRatio="none" width="{W * ss}" height="{H * ss}"><defs>{defs}</defs>{frag}</svg>'
    im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s, width=W * ss, height=H * ss, skip_system_fonts=True)))).convert('RGBA')
    v = np.asarray(im, np.float32) / 255
    pm = np.dstack([v[..., :3] * v[..., 3:4], v[..., 3]]).reshape(H, ss, W, ss, 4).mean((1, 3))
    rgb = np.where(pm[..., 3:4] > 1e-4, pm[..., :3] / np.maximum(pm[..., 3:4], 1e-4), 0)
    out = f.art(key, Image.fromarray(np.round(np.dstack([rgb, pm[..., 3]]) * 255).clip(0, 255).astype(np.uint8), 'RGBA'), x=0, y=0, trim=False, webp=webp)
    return dict(out, x=round(x * K), y=round(y * K))


stops = lambda *s: ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{q}"/>' for o, c, q in s)
vgrad = lambda i, *s: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">{stops(*s)}</linearGradient>'
