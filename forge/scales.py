"""LUCENT · SCALES: twenty-four coins. The hours that are gone lie on the left, the hours to come on the right. The owner's pick SP-10."""
from svg import *

f = Face('Lucent', 'Scales', 'Scales', 'The hours that are gone, and the hours to come.')
f.clock = 'DIGITAL'
BG, PAN, FG, SUB, GOLD = looks(f, [
    ('Gold', '#100F0C', '#2A2517', '#F3EDDF', '#A19A86', '#D2A84E'), ('Silver', '#0C0F14', '#232A35', '#EDF1F7', '#8D97A6', '#C2CCDA'),
    ('Copper', '#170E0B', '#3A231A', '#FAE9DF', '#A98677', '#E68150'), ('Jade', '#0A130F', '#1B3327', '#E6F4EA', '#7F9D8B', '#58C795'),
    ('Paper', '#EFE7D6', '#DCCFB2', '#2A261E', '#7B705A', '#B07A1E')])
PX, PY, ARM = 225, 116, 132  # where the beam turns, and the length of one arm (450 drawing)
post = svg(f, 'post', f'<path d="M{PX} {PY}V292" stroke="#fff" stroke-width="6"/><path d="M{PX - 44} 296H{PX + 44}" stroke="#fff" stroke-width="8" stroke-linecap="round"/><path d="M{PX - 24} 288H{PX + 24}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>')
beam = svg(f, 'beam', f'<rect x="{PX - ARM - 10}" y="{PY - 5}" width="{2 * ARM + 20}" height="10" rx="5" fill="#fff"/>')
notch = svg(f, 'notch', '<g stroke="#fff" stroke-width="2">' + ''.join(f'<path d="M{PX - 120 + i * 20} {PY - 6}v-7"/>' for i in range(13)) + '</g>')
top = svg(f, 'top', f'<path d="M{PX - 15} {PY - 14}H{PX + 15}L{PX} {PY - 40}Z" fill="#fff"/><circle cx="{PX}" cy="{PY}" r="11" fill="#fff"/>')
pin = svg(f, 'pin', f'<circle cx="{PX}" cy="{PY}" r="4.5" fill="#000" opacity=".6"/>')
rider = svg(f, 'rider', '<g transform="translate(225 225)"><rect x="-10" y="-9" width="20" height="17" rx="3" fill="#fff"/></g>')
strings = svg(f, 'strings', '<g transform="translate(225 225)" fill="none" stroke="#fff" stroke-width="1.6"><path d="M0 -60L-52 62M0 -60L52 62"/></g>')
bowl = svg(f, 'bowl', '<g transform="translate(225 225)"><path d="M-62 62Q0 118 62 62Z" fill="#fff"/></g>')
bowlL = svg(f, 'bowl_line', '<g transform="translate(225 225)"><path d="M-62 62Q0 118 62 62Z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/></g>')
coin = svg(f, 'coin', '<g transform="translate(225 225)"><rect x="-8" y="-5.4" width="16" height="10.8" rx="2.4" fill="#fff"/></g>')
ghost = svg(f, 'ghost', '<g transform="translate(225 225)"><rect x="-7.2" y="-4.6" width="14.4" height="9.2" rx="2.2" fill="none" stroke="#fff" stroke-width="1.7"/></g>')
H = '[HOUR_0_23]'
ROWS = (6, 6, 5, 4, 3)
spot = []
for r, n in enumerate(ROWS):
    spot += [((i - (n - 1) / 2) * 18.4, 55.6 - r * 13) for i in range(n)]
print(len(spot), 'coins')
AY = PY + 60 + 2  # the middle of the strings
BASE = f'(12 - {H}) / 12 * 5.5'  # more hours gone: the left side is the heavy one
st = lambda q: f'({BASE} + (floor([SECOND] / 3) % 2 == 0 ? {0.8 * q} : {-0.8 * q}))'
tilt = glide('angle', st(1), 3, 'EASE_IN_OUT')


def pan(name, k):
    """k -1: gone, on the left. k 1: to come, on the right."""
    x = PX + k * ARM
    dy = f'sin(rad({st(1)})) * {k * ARM * K:.1f}'
    on = (lambda i: f'{H} &gt; {i}') if k < 0 else (lambda i: f'(24 - {H}) &gt; {i}')
    p = coin if k < 0 else ghost
    return group(name, glide('y', dy, 3, 'EASE_IN_OUT'), put(strings, x, AY, tintColor=SUB), put(bowl, x, AY + 76, tintColor=PAN), *[group(f'{name}{i}', glide('alpha', f'{on(i)} ? 255 : 0', 0.8), put(p, x + a_, AY + b_, tintColor=GOLD)) for i, (a_, b_) in enumerate(spot)], put(bowlL, x, AY + 76, tintColor=GOLD))


SZ = 96
cap_ = lambda x, body: text(round(x * K) - 70, 304, 140, 28, body, 'archivo_600', 18, SUB)
done(f, [
    group('day', fade(), floor_(BG), sprite(post, tintColor=PAN), pan('gone', -1), pan('come', 1),
          about('beamG', PX, PY, tilt, sprite(notch, tintColor=SUB), group('ride', transform('x', f'-{120 * K:.1f} + {240 * K:.1f} * [MINUTE_SECOND] / 60'), put(rider, PX, PY - 14, tintColor=FG)), sprite(beam, tintColor=GOLD)),
          sprite(top, tintColor=GOLD), sprite(pin),
          cap_(PX - ARM + 4, template('%d gone', H)), cap_(PX + ARM - 4, template('%d to come', f'24 - {H}')),
          text(60, 340, 360, 104, TIME, 'jost_500', SZ, FG)),
    note(f, 1, 'Over the scales', 160, 36, 160, 32, 'archivo_600', 20, SUB, DAY, spacing=0.12),
    group('night', awake(1.0), about('beamN', PX, PY, transform('angle', BASE), sprite(beam, tintColor=GOLD, alpha=190)), sprite(post, tintColor='#ff2A2824'),
          *[group(f'n{k}', transform('y', f'sin(rad({BASE})) * {k * ARM * K:.1f}'), put(strings, PX + k * ARM, AY, tintColor='#ff3A3832'), put(bowlL, PX + k * ARM, AY + 76, tintColor=GOLD, alpha=170)) for k in (-1, 1)], text(60, 340, 360, 104, TIME, 'jost_400', SZ, '#ffE6E1D6'), alpha=0)])
