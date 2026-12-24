"""LUCENT · WORDS: the time in words, as you would say it. The owner's pick FO-03."""
from svg import *

f = Face('Lucent', 'Words', 'Words', 'The time, as you would say it.')
f.clock = 'DIGITAL'
BG, RULE, FG, SUB, ACC = looks(f, [
    ('Parchment', '#EDE6D6', '#D6CBB3', '#2A2318', '#7C7058', '#A33B2E'), ('Charcoal', '#141416', '#34332F', '#ECE8DE', '#96928A', '#D1AA57'),
    ('Rose', '#F2E4E0', '#DEC4BF', '#3A2226', '#93686D', '#B04A5A'), ('Forest', '#0E1A12', '#263D2C', '#E8F1E3', '#8CA586', '#DDC48C'),
    ('Navy', '#101C30', '#2A3C5C', '#F3EDDC', '#91A0BB', '#ECB54F')])
ONE = 'one two three four five six seven eight nine ten eleven twelve thirteen fourteen quarter sixteen seventeen eighteen nineteen twenty'.split()
word = lambda n: ONE[n - 1] if n <= 20 else ('half' if n == 30 else 'twenty-' + ONE[n - 21])
M, FAR = '[MINUTE]', '([MINUTE] &lt; 31 ? [MINUTE] : 60 - [MINUTE])'
NEXTH = '(([HOUR_0_11] + ([MINUTE] &gt; 30 ? 1 : 0)) % 12)'
Q = lambda s: f'&quot;{s}&quot;'
IT, BIG = 'cormorant_garamond_medium_italic', 'cormorant_garamond_semibold_italic'
swap = lambda on: glide('alpha', f'{on} ? 255 : 0', 0.7, 'EASE_IN_OUT')


def said(tagn, c1, c2):
    out = []
    for n in range(1, 31):
        body = template('%s %s', Q(word(n)), f'{M} &gt; 30 ? {Q("to")} : {Q("past")}')
        out.append(group(f'{tagn}m{n}', swap(f'{FAR} == {n}'), text(36, 118, 408, 108, body, IT, 84, c1, fit=1)))
    for h in range(12):
        out.append(group(f'{tagn}h{h}', swap(f'{NEXTH} == {h} &amp;&amp; {M} != 0'), text(30, 204, 420, 140, template('%s', Q(ONE[(h - 1) % 12])), BIG, 126, c2, fit=1)))
        out.append(group(f'{tagn}o{h}', swap(f'{NEXTH} == {h} &amp;&amp; {M} == 0'), text(36, 104, 408, 140, template('%s', Q(ONE[(h - 1) % 12])), BIG, 126, c2, fit=1), text(36, 226, 408, 108, template('%s', Q('o’clock')), IT, 84, c1, fit=1)))
    return out


H = '[HOUR_0_23]'
PART = f'{H} &lt; 5 ? {Q("at night")} : ({H} &lt; 12 ? {Q("in the morning")} : ({H} &lt; 18 ? {Q("in the afternoon")} : ({H} &lt; 22 ? {Q("in the evening")} : {Q("at night")})))'
pen = svg(f, 'pen', '<circle cx="225" cy="225" r="5" fill="#fff"/>')
X0, X1, Y = 130, 350, 392
u = f'({NEXT} % 60) / 59'
done(f, [
    group('day', fade(), floor_(BG), text(140, 78, 200, 40, template('%s', Q('it is')), IT, 32, SUB), *said('d', FG, FG),
          text(90, 342, 300, 40, template('%s', PART), IT, 31, SUB),
          rect(X0, Y - 1, X1 - X0, 2, RULE), group('ink', glide('scaleX', f'clamp({u}, 0.004, 1)'), rect(X0, Y - 1.4, X1 - X0, 3, ACC), pivotX=round(X0 / 480, 4), pivotY=0.5),
          group('nib', glide('x', f'{X1 - X0} * {u}'), put(pen, X0 / K, Y / K, tintColor=ACC))),
    note(f, 1, 'Below the line', 165, 402, 150, 34, 'archivo_600', 23, ACC, TIME, spacing=0.10),
    group('night', awake(1.0), *said('n', '#ffA9A398', '#ffE6E0D2'), alpha=0)])
