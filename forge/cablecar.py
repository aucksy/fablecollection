"""LUCENT · CABLE CAR: the hour in one car, the minute in the other. Each minute a new car comes up the line. The owner's pick 15."""
from svg import *

f = Face('Lucent', 'CableCar', 'Cable car', 'Each minute a new car comes up the line.')
f.clock = 'DIGITAL'
BG, FG, ACC, DIM, INK2 = looks(f, [
    ('Paper', '#EFE6D4', '#33302A', '#C24A2E', '#CDBF9F', '#FBF3E2'), ('Night line', '#141C30', '#E8E4D4', '#F2C948', '#34436C', '#17171A'),
    ('Pine', '#1C3A2C', '#ECE5D0', '#D0A757', '#37604B', '#1A2A20'), ('Mono', '#141414', '#F2F2F0', '#8E8E8C', '#3A3A3A', '#141414'),
    ('Snow', '#E2ECF0', '#4A5A68', '#C64C6C', '#B9CCD6', '#FFFFFF')])
L1, L2 = ((22, 8), (428, 442)), ((22, 442), (428, 8))  # the two lines, on the 450 drawing
trk = lambda l, w, extra='': f'<path d="M{l[0][0] - 40} {l[0][1] - 40 * (l[1][1] - l[0][1]) / (l[1][0] - l[0][0]):.1f}L{l[1][0] + 40} {l[1][1] + 40 * (l[1][1] - l[0][1]) / (l[1][0] - l[0][0]):.1f}" fill="none" stroke="#fff" stroke-width="{w}" {extra}/>'
bed = [svg(f, f'bed{i}', trk(l, 7), trim=False) for i, l in enumerate((L2, L1))]
tie = [svg(f, f'ties{i}', trk(l, 2, 'stroke-dasharray="2.6 8"'), trim=False) for i, l in enumerate((L2, L1))]
W, HT = 152, 116
car = svg(f, 'car', f'<rect x="{225 - W / 2}" y="{225 - HT / 2}" width="{W}" height="{HT}" rx="19" fill="#fff"/>')
shade = svg(f, 'shade', ''.join(f'<rect x="{225 - W / 2 - i}" y="{231 - HT / 2 - i}" width="{W + 2 * i}" height="{HT + 2 * i}" rx="{19 + i}" fill="#000" opacity=".045"/>' for i in range(0, 12, 2)))
trim_ = svg(f, 'trim', f'<rect x="{225 - W / 2 + 7}" y="{225 - HT / 2 + 7}" width="{W - 14}" height="{HT - 14}" rx="13" fill="none" stroke="#fff" stroke-width="1.4" opacity=".34"/>')
edge = svg(f, 'edge', f'<rect x="{226 - W / 2}" y="{226 - HT / 2}" width="{W - 2}" height="{HT - 2}" rx="18" fill="none" stroke="#fff" stroke-width="2"/>')
bead = svg(f, 'bead', '<g transform="translate(225 225)"><rect x="-13" y="-10" width="26" height="20" rx="5" fill="#fff"/></g>')
slope = (L1[1][1] - L1[0][1]) / (L1[1][0] - L1[0][0])
on = lambda x: L1[0][1] + (x - L1[0][0]) * slope
XH, XM = 148, 302
YH, YM = on(XH), on(XM)
print('cars at', XH, round(YH), XM, round(YM))
SZ = 82


def wagon(x, y, body, c, ink, night=False):
    t = lambda fam, col: text(round(x * K) - 80, round(y * K) - 58, 160, 116, body, fam, SZ, col)
    if night:
        return [put(car, x, y, tintColor='#ff000000'), put(edge, x, y, tintColor=c), t('archivo_600', '#ffE6E2D8')]
    return [put(shade, x, y), put(car, x, y, tintColor=c), put(trim_, x, y, tintColor=ink), t('archivo_700', ink)]


ride = lambda n, when, dx, secs, *k: group(n, glide('x', f'{when} ? {dx} : 0', secs, 'EASE_IN_OUT'), glide('y', f'{when} ? {round(dx * slope)} : 0', secs, 'EASE_IN_OUT'), *k)
rock = lambda n, x, y, lo, hi, *k: about(n, x, y - 40, sway('angle', lo, hi, 2), *k)
u = f'({NEXT} % 30)'  # the small red wagon crosses on the other line, twice a minute
done(f, [
    group('day', fade(), floor_(BG), sprite(bed[0], tintColor=DIM), sprite(tie[0], tintColor=FG),
          group('little', glide('x', f'-250 + {u} * 17.3'), glide('y', f'{250 * abs((L2[1][1] - L2[0][1]) / 406):.0f} - {u} * {17.3 * abs((L2[1][1] - L2[0][1]) / 406):.2f}'), transform('alpha', f'{u} == 0 ? 0 : 255'),
                about('lean', 225, 205, put(bead, 225, 205, tintColor=ACC), angle=-47)),
          sprite(bed[1], tintColor=DIM), sprite(tie[1], tintColor=FG),
          ride('hourRide', '[MINUTE] == 59 &amp;&amp; [SECOND] == 59', -260, 1.0, rock('hourCar', XH, YH, -1.3, 1.3, *wagon(XH, YH, HH, FG, BG))),
          ride('minRide', '[SECOND] == 59', 260, 1.0, rock('minCar', XM, YM, 1.3, -1.3, *wagon(XM, YM, MM, ACC, INK2)))),
    note(f, 1, 'Upper right', 298, 112, 122, 38, 'archivo_700', 19, ACC, DAY, spacing=0.06,
         under=draw(0, 0, 122, 38, f'<RoundRectangle x="1" y="1" width="120" height="36" cornerRadiusX="18" cornerRadiusY="18">{fillc(BG)}{line(ACC, 2)}</RoundRectangle>')),
    group('night', awake(1.0), sprite(tie[0], tintColor=DIM, alpha=120), sprite(tie[1], tintColor=DIM, alpha=170), *wagon(XH, YH, HH, DIM, FG, True), *wagon(XM, YM, MM, ACC, FG, True), alpha=0)])
