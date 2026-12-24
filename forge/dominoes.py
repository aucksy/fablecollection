"""LUCENT · DOMINOES: sixty stones stand in a ring. One falls each minute. At the full hour all stand up again. The owner's pick SP-06."""
from svg import *

f = Face('Lucent', 'Dominoes', 'Dominoes', 'Sixty stones. One falls each minute.')
f.clock = 'DIGITAL'
BG, FG, SUB, FALLEN, ACC = looks(f, [
    ('Bone', '#101113', '#E9E4D8', '#8C8D92', '#6E6A60', '#D05A30'), ('Ice', '#0B111A', '#DDEBF8', '#7F93AC', '#4B6079', '#4FA8F0'),
    ('Table', '#12271D', '#F0EBDC', '#8FA895', '#557463', '#E8B848'), ('Candy', '#1C1020', '#FBE6F2', '#A987A8', '#6E4A70', '#FF6FA0'),
    ('Ivory', '#EFE8D8', '#23252B', '#7D776A', '#B9AD95', '#C8452C')])
R0, HT, WD = 178, 27, 8.4  # the ring they stand on, how high, how thick
RED = [i for i in range(60) if i % 5 == 0]
stone = lambda k, r: svg(f, k, f'<rect x="{225 - WD / 2}" y="{225 - R0 - HT}" width="{WD}" height="{HT}" rx="1.8" fill="#fff"/>' + (f'<path d="M{225 - WD / 2} {225 - R0 - HT / 2}H{225 + WD / 2}" stroke="#000" stroke-width="1.4" opacity=".4"/>' if r else ''))
st = stone('stone', True)
HX, HY = 0.5, round((225 - R0) / 450, 4)  # the foot of a stone at twelve
NOW = '[MINUTE]'


def one(i):
    c = ACC if i % 5 == 0 else FG
    tip = glide('angle', f'{NOW} &gt; {i} ? 66 : 0', 0.7, 'EASE_IN')
    faces = [sprite(st, transform('alpha', f'{NOW} &gt; {i} ? 0 : 255'), tintColor=c), sprite(st, transform('alpha', f'{NOW} &gt; {i} ? 255 : 0'), tintColor=FALLEN if i % 5 else ACC)]
    return group(f's{i}', group(f'f{i}', tip, *faces, pivotX=HX, pivotY=HY), angle=i * 6 + 3, pivotX=0.5, pivotY=0.5)


shake = group('shake', transform('angle', f'{NOW} * 6 + 3'), group('shk', glide('angle', '[SECOND] % 2 == 0 ? -7 : 9', 1, 'EASE_IN_OUT'), sprite(st, tintColor=ACC), pivotX=HX, pivotY=HY), pivotX=0.5, pivotY=0.5)
cover = lambda i: transform('alpha', f'{NOW} == {i} ? 0 : 255')
flag = svg(f, 'flag', '<path d="M187 142V74" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')
cloth = svg(f, 'cloth', '<path d="M188 74L266 91L188 108Z" fill="#fff"/>')
LEFT = f'60 - {NOW}'
go_ = up(template('%d to go', LEFT)) if False else template('%d still stand', LEFT)
fallen = [svg(f, f'lay{k}', ''.join(f'<g transform="rotate({i * 6 + 3} 225 225)"><rect x="{225 - WD / 2}" y="{225 - R0 - HT}" width="{WD}" height="{HT}" rx="1.8" fill="#fff"/></g>' for i in range(60) if (i % 5 == 0) == k), trim=False) for k in (True, False)]
done(f, [
    group('day', fade(), floor_(BG), arc(240, 240, (R0 - 3) * K, 0, 360, SUB, 2, cap='BUTT'),
          *[group(f'c{i}', cover(i), one(i)) for i in range(59, -1, -1)], shake,
          sprite(flag, tintColor=SUB), group('wind', glide('scaleX', '[SECOND] % 2 == 0 ? 1 : 0.86', 1, 'EASE_IN_OUT'), sprite(cloth, tintColor=ACC), pivotX=round(188 / 450, 4), pivotY=0.2),
          text(204, 82, 50, 30, template('%d', '[DAY]'), 'archivo_700', 20, '#ffFFFFFF'),
          text(70, 170, 340, 130, TIME, 'archivo_700', 106, FG)),
    note(f, 1, 'Below the time', 140, 300, 200, 32, 'archivo_600', 20, SUB, go_, spacing=0.03),
    group('night', awake(1.0), sprite(fallen[1], tintColor=SUB, alpha=70), sprite(fallen[0], tintColor=ACC, alpha=150), text(70, 170, 340, 130, TIME, 'archivo_500', 106, '#ffDEDAD0'), alpha=0)])
