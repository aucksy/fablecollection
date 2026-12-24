"""LUCENT · PLANETS: a small sun between the hour and the minute, and two planets that go round it. The owner's pick KN-09."""
from svg import *

f = Face('Lucent', 'Planets', 'Planets', 'Two planets go round the time.')
f.clock = 'DIGITAL'
BG, RING, FG, SUB, ACC = looks(f, [
    ('Gold sun', '#050508', '#34374C', '#F1EEE6', '#8488A0', '#E8B04B'), ('Blue star', '#03060F', '#233356', '#E8F0FF', '#7E92BC', '#6FB0FF'),
    ('Red giant', '#0B0504', '#43281F', '#FBEAE0', '#A67C6C', '#FF7347'), ('Aurora', '#030A08', '#1E4035', '#E6F6EC', '#6F9C8A', '#4FE3A8'),
    ('Star map', '#F0EADC', '#CDC2AB', '#29282C', '#857B69', '#D4532B')])
import random
rnd = random.Random(5)
st = []
while len(st) < 90:
    x, y = rnd.uniform(8, 442), rnd.uniform(8, 442)
    if 60 < math.hypot(x - 225, y - 225) < 220 and not (abs(y - 225) < 40 and abs(x - 225) < 130):
        st.append((x, y, rnd.uniform(.7, 1.7), rnd.uniform(.35, .95)))
stars = [svg(f, f'stars{k}', ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="#fff" opacity="{o:.2f}"/>' for x, y, r, o in st[k::3]), trim=False) for k in range(3)]
rings = svg(f, 'rings', ''.join(f'<circle cx="225" cy="225" r="{r}" fill="none" stroke="#fff" stroke-width="1" opacity=".62"/>' for r in (52, 68, 84, 100, 116, 132, 164, 180)))
RH, RM = 152, 200  # the two orbits, on the 450 drawing
glow_ = svg(f, 'glow', '<circle cx="225" cy="225" r="66" fill="url(#g)"/>', '<radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset=".35" stop-color="#fff" stop-opacity=".26"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
ball = lambda k, r: svg(f, k, f'<circle cx="225" cy="225" r="{r}" fill="#fff"/><path d="M225 {225 - r}A{r} {r} 0 0 1 225 {225 + r}A{r * 1.5} {r * 1.5} 0 0 0 225 {225 - r}Z" fill="#000" opacity=".22"/>')
pm, ph, moon = ball('minute', 13), ball('hour', 10), svg(f, 'moon', '<circle cx="225" cy="225" r="3.6" fill="#fff"/>')
band = svg(f, 'band', '<ellipse cx="225" cy="225" rx="19" ry="5" fill="none" stroke="#fff" stroke-width="2.2" transform="rotate(-24 225 225)"/>')
AH, AM = '[HOUR_0_11_MINUTE] * 30', '[MINUTE_SECOND] * 6'
go = lambda n, deg, *k: group(n, transform('angle', deg), *k, pivotX=0.5, pivotY=0.5)
orbit = lambda r, q, deg, c, w: [draw(0, 0, 480, 480, tag('Arc', a(centerX=240, centerY=240, width=2 * r * K, height=2 * r * K, startAngle=0, endAngle=0, direction='CLOCKWISE'), transform('endAngle', f'clamp({deg}, 0.1, 360)'), line(c, w, 'ROUND')), alpha=q)]
NUM = 92


def pair(ink, fam):
    return [text(20, 180, 184, 120, HH, fam, NUM, ink, align='END'), text(276, 180, 184, 120, MM, fam, NUM, ink, align='START')]


done(f, [
    group('day', fade(), floor_(BG), group('s0', sway('alpha', 110, 255, 3), sprite(stars[0], tintColor=FG)), group('s1', sway('alpha', 255, 120, 2), sprite(stars[1], tintColor=FG)), group('s2', sway('alpha', 90, 240, 5), sprite(stars[2], tintColor=SUB)),
          sprite(rings, tintColor=RING), arc(240, 240, RH * K, 0, 360, RING, 1.6, cap='BUTT'), arc(240, 240, RM * K, 0, 360, RING, 1.6, cap='BUTT'),
          *orbit(RH, 150, AH, SUB, 2.4), *orbit(RM, 235, AM, ACC, 3),
          group('sunG', sway('alpha', 170, 255, 3), sprite(glow_, tintColor=ACC)), put(moon, 225, 225, tintColor=ACC, scaleX=2.3, scaleY=2.3, pivotX=0.5, pivotY=0.5),
          *pair(FG, 'outfit_600'),
          go('hourP', AH, put(ph, 225, 225 - RH, tintColor=SUB), put(band, 225, 225 - RH, tintColor=FG)),
          go('minP', AM, put(pm, 225, 225 - RM, tintColor=FG), about('minMoon', 225, 225 - RM, turn(36), put(moon, 225, 225 - RM - 21, tintColor=ACC)))),
    note(f, 1, 'Below the time', 170, 306, 140, 30, 'archivo_600', 19, SUB, DAY, spacing=0.12),
    group('night', awake(1.0), arc(240, 240, RM * K, 0, 360, '#ff2A2C36', 1.6, cap='BUTT'), arc(240, 240, RH * K, 0, 360, '#ff2A2C36', 1.6, cap='BUTT'),
          put(moon, 225, 225, tintColor=ACC, scaleX=2.0, scaleY=2.0, pivotX=0.5, pivotY=0.5), *pair('#ffDCDDE2', 'outfit_300'),
          go('hourN', AH, put(ph, 225, 225 - RH, tintColor='#ff8A8D98')), go('minN', '[MINUTE] * 6', put(pm, 225, 225 - RM, tintColor='#ffC9CBD2')), alpha=0)])
