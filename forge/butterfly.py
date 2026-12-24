"""LUCENT · BUTTERFLY: the hour on one wing, the minute on the other. The wings open and close. The owner's pick MV-05."""
from svg import *

f = Face('Lucent', 'Butterfly', 'Butterfly', 'The hour on one wing, the minute on the other.')
f.clock = 'DIGITAL'
BG, FG, SUB, ACC, DARK = looks(f, [
    ('Morpho', '#0B1220', '#CFE0F2', '#7F92B2', '#4FA6E8', '#12203A'), ('Monarch', '#170F09', '#F2D9B8', '#B0946F', '#E8862F', '#241709'),
    ('Blush', '#1E1216', '#F2D4DC', '#AD8390', '#E886A0', '#2B1A20'), ('Jade', '#0D1814', '#D5EADF', '#82A08F', '#58C29A', '#14241C'),
    ('Gold', '#100E0B', '#EDE6D8', '#9A9080', '#C9AE6E', '#1A1712')])
glow_ = soft(f, 50, 46, 60)
MIR = 'transform="translate(450 0) scale(-1 1)"'
T = 'translate(-22 -26) scale(1.1 1.1)'  # a little larger than on the page
UPPER, LOWER = 'M228 210C296 132 368 126 386 166C398 212 322 244 246 238Z', 'M232 246C300 250 346 290 332 330C316 360 254 324 234 270Z'
VEINS = 'M234 216C280 176 330 158 376 158M236 224C290 200 340 192 382 186M238 250C280 262 310 288 326 316'


def wing(side):
    g = lambda k, s: svg(f, f'{k}_{side}', f'<g {MIR if side == "l" else ""}><g transform="{T}">{s}</g></g>')
    return [(g('up', f'<path d="{UPPER}" fill="#fff" opacity=".30"/><path d="{UPPER}" fill="none" stroke="#fff" stroke-width="2"/><path d="{VEINS}" fill="none" stroke="#fff" stroke-width="1" opacity=".55"/>'), ACC),
            (g('low', f'<path d="{LOWER}" fill="#fff" opacity=".17"/>'), FG), (g('edge', f'<path d="{LOWER}" fill="none" stroke="#fff" stroke-width="1.5"/>'), SUB)]


body = svg(f, 'body', f'<g transform="{T}" fill="#fff"><ellipse cx="225" cy="238" rx="7" ry="34"/><circle cx="225" cy="196" r="6.5"/><path d="M220 192Q206 168 194 160M230 192Q244 168 256 160" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/></g>')
tips = svg(f, 'tips', f'<g transform="{T}" fill="#fff"><circle cx="194" cy="159" r="2.6"/><circle cx="256" cy="159" r="2.6"/></g>')
night = svg(f, 'night_wing', ''.join(f'<g {m}><g transform="{T}" fill="none" stroke="#fff" stroke-width="1.5"><path d="{UPPER}"/><path d="{LOWER}" opacity=".6"/></g></g>' for m in ('', MIR)))
dim = svg(f, 'dots', ''.join(f'<circle cx="225" cy="16" r="1.3" fill="#fff" transform="rotate({i * 6} 225 225)"/>' for i in range(60)))
one = svg(f, 'dot', '<circle cx="225" cy="16" r="2.3" fill="#fff"/>')
CXW, CYW, RW = 105, 176, 42  # the round fields on the wings, from the middle line, in dial units


def side(s, body_):
    k = -1 if s == 'l' else 1
    beat_ = [glide('scaleX', f'floor([SECOND] / 2) % 2 == 0 ? 1 : 0.84', 2, 'EASE_IN_OUT')]
    cx = 240 + k * CXW
    return [group(f'wing_{s}', *beat_, *[sprite(p, tintColor=c) for p, c in wing(s)], pivotX=0.5, pivotY=0.5),
            group(f'num_{s}', glide('x', f'floor([SECOND] / 2) % 2 == 0 ? 0 : {-k * 14}', 2, 'EASE_IN_OUT'),
                  disc(cx, CYW, RW, DARK), arc(cx, CYW, RW, 0, 360, ACC, 2.4, cap='BUTT'), text(cx - 50, CYW - 34, 100, 68, body_, 'bodonimoda_600', 47, FG))]


done(f, [
    group('day', fade(), floor_(BG), sprite(glow_, tintColor=DARK), sprite(dim, tintColor=SUB, alpha=110),
          *[group(f'd{i}', transform('alpha', f'[MINUTE] &gt;= {i} ? 255 : 0'), sprite(one, tintColor=ACC), angle=i * 6, pivotX=0.5, pivotY=0.5) for i in range(60)],
          *side('l', HH), *side('r', MM), sprite(body, tintColor=FG), sprite(tips, tintColor=ACC)),
    note(f, 1, 'Below', 160, 398, 160, 30, 'archivo_600', 19, SUB, DAY, spacing=0.16),
    group('night', awake(1.0), sprite(night, tintColor=ACC, alpha=200), text(85, 142, 100, 68, HH, 'bodonimoda_400', 47, '#ffE4E8EE'), text(295, 142, 100, 68, MM, 'bodonimoda_400', 47, '#ffE4E8EE'), alpha=0)])
