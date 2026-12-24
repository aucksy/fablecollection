"""LUCENT · CITY: a window lights up each minute. The sun and the moon cross the sky. The owner's pick KN-06."""
from svg import *

f = Face('Lucent', 'City', 'City', 'A window lights up each minute.')
f.clock = 'DIGITAL'
SKY, SKY2, BLD, BLD2, ACC = looks(f, [  # sky above, sky below, houses, houses, taxi and sun
    ('Morning', '#7FA8CC', '#DCE7EF', '#22303E', '#33434F', '#F2A441'), ('Sunset', '#D9694F', '#F8CF9A', '#38203A', '#53304C', '#FFC24A'),
    ('Midnight', '#0D1530', '#3C4C82', '#0A0F20', '#161F3B', '#FFB13D'), ('Mint', '#7CC4AF', '#E9F4E4', '#1B3933', '#2B4F47', '#FF8A5C'),
    ('Poster', '#D9402B', '#F0E6D2', '#1C1B1D', '#33302F', '#F6C443')])
WIN, INK = '#ffF7DC8C', '#ffF2F5F8'
G = 318  # where the street begins
H = [(28, 206, 60, 0), (96, 152, 56, 1), (160, 226, 48, 0), (216, 112, 68, 1), (292, 176, 54, 0), (354, 218, 66, 1)]  # x, top, width, colour
sky = svg(f, 'sky', '<rect width="450" height="330" fill="url(#s)"/>', vgrad('s', (0, '#fff', 0), (1, '#fff', 1)), trim=False)
dark = svg(f, 'dark', '<rect width="450" height="330" fill="url(#s)"/>', vgrad('s', (0, '#070B1C', .97), (.55, '#0B1230', .86), (1, '#141C40', .60)), trim=False)
stars = svg(f, 'stars', ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for x, y, r in ((92, 92, 1.5), (128, 60, 1.1), (166, 104, 1.6), (196, 48, 1.4), (250, 30, 1.2), (286, 74, 1.7), (330, 58, 1.1), (346, 112, 1.5), (384, 128, 1.2), (66, 142, 1.1), (150, 30, 1.1), (308, 128, 1.1))))
house = [svg(f, f'house{c}', ''.join(f'<rect x="{x}" y="{t}" width="{w}" height="{G - t + 2}" fill="#fff"/>' for x, t, w, k in H if k == c) +
             ('<rect x="248" y="78" width="3.4" height="36" fill="#fff"/><rect x="116" y="138" width="16" height="16" fill="#fff"/>' if c else '<rect x="306" y="166" width="26" height="12" fill="#fff"/>')) for c in (0, 1)]
wins = []
for x, t, w, k in H:
    n = int((w - 10) // 14)
    x0 = x + (w - (n * 14 - 6)) / 2
    for r in range(int((G - 20 - t) // 18)):
        wins += [(x0 + i * 14, t + 12 + r * 18) for i in range(n)]
print(len(wins), 'windows')
import random
random.Random(11).shuffle(wins)
always, wins = wins[60:72], wins[:60] + wins[72:]
holes = svg(f, 'holes', ''.join(f'<rect x="{x:.1f}" y="{y}" width="8" height="10.5" fill="#000" opacity=".30"/>' for x, y in wins))
lit0 = svg(f, 'lit', ''.join(f'<rect x="{x:.1f}" y="{y}" width="8" height="10.5" fill="#fff"/>' for x, y in always))
sun = svg(f, 'sun', '<circle cx="225" cy="225" r="38" fill="#fff" opacity=".16"/><circle cx="225" cy="225" r="19" fill="#fff"/>')
moon = svg(f, 'moon', '<path d="M232 208A18 18 0 1 0 243 234A14.5 14.5 0 1 1 232 208Z" fill="#fff"/>')
cloud = lambda k, s: svg(f, k, f'<g transform="translate(225 225) scale({s})" fill="#fff"><ellipse cx="-14" cy="3" rx="36" ry="12"/><ellipse cx="16" cy="-4" rx="25" ry="12"/><ellipse cx="-20" cy="-4" rx="16" ry="9"/></g>')
c1 = cloud('cloud', 1)
taxi = svg(f, 'taxi', '<g transform="translate(225 225)"><path d="M-27 8V-1Q-27 -5 -22 -5H-15L-9 -13H9L16 -5H22Q27 -5 27 0V8Z" fill="#fff"/><rect x="-5" y="-17" width="10" height="4" rx="1" fill="#fff"/></g>')
glass = svg(f, 'glass', '<g transform="translate(225 225)" fill="#141C24"><path d="M-11 -5L-7 -10.5H-1V-5ZM1 -5V-10.5H7.5L11.5 -5Z"/><circle cx="-15" cy="8" r="5"/><circle cx="15" cy="8" r="5"/></g><g transform="translate(225 225)" fill="#8A97A3"><circle cx="-15" cy="8" r="1.8"/><circle cx="15" cy="8" r="1.8"/></g>')
road = svg(f, 'road', ''.join(f'<rect x="{x}" y="343" width="20" height="2.4" rx="1.2" fill="#fff"/>' for x in range(-6, 450, 40)))
HOUR = '[HOUR_0_23_MINUTE]'
NIGHT = '([HOUR_0_23] &lt; 6 || [HOUR_0_23] &gt;= 19)'
way = lambda u: (transform('x', f'{40 * K:.0f} + {370 * K:.0f} * {u} - 41'), transform('y', f'{150 * K:.0f} - {440 * K:.0f} * {u} * (1 - {u}) - 41'))
DAYU, NIGHTU = f'clamp(({HOUR} - 6) / 13, 0, 1)', f'clamp((({HOUR} + 5) % 24) / 11, 0, 1)'
done(f, [
    group('day', fade(), floor_(SKY), sprite(sky, tintColor=SKY2),
          group('nightSky', glide('alpha', f'{NIGHT} ? 255 : 0', 4), sprite(dark), group('st', sway('alpha', 130, 255, 3), sprite(stars, tintColor='#ffE8EEFF'))),
          image(sun['res'], 0, 0, sun['w'], sun['h'], *way(DAYU), transform('alpha', f'{NIGHT} ? 0 : 255'), tintColor=ACC),
          image(moon['res'], 0, 0, moon['w'], moon['h'], *way(NIGHTU), transform('alpha', f'{NIGHT} ? 255 : 0'), tintColor='#ffFFF4D6'),
          group('air1', sway('x', -26, 30, 30, 'LINEAR'), put(c1, 126, 104, tintColor='#ffffffff', alpha=130)),
          group('air2', sway('x', 24, -22, 30, 'LINEAR'), put(c1, 352, 134, tintColor='#ffffffff', alpha=95)),
          sprite(house[0], tintColor=BLD), sprite(house[1], tintColor=BLD2), sprite(holes), sprite(lit0, tintColor=WIN),
          *[group(f'w{i}', glide('alpha', f'[MINUTE] &gt;= {i} ? 255 : 0', 0.8), rect(x * K, y * K, 8 * K, 10.5 * K, WIN)) for i, (x, y) in enumerate(wins[:60]) if i],
          group('mast', sway('alpha', 40, 255, 1), disc(249.7 * K, 78 * K, 4, '#ffFF5A4A')),
          rect(0, G * K, 480, 480 - G * K, BLD), draw(0, round(G * K), 480, 480 - round(G * K), f'<Rectangle x="0" y="0" width="480" height="{480 - round(G * K)}">{fillc("#66000000")}</Rectangle>'),
          sprite(road, tintColor=SKY2, alpha=120),
          group('drive', glide('x', f'{NEXT} % 60 * 10.4 - 312'), transform('alpha', '[SECOND] == 59 ? 0 : 255'), put(taxi, 225, 326, tintColor=ACC), put(glass, 225, 326)),
          text(90, 366, 300, 88, TIME, 'jost_500', 74, INK)),
    note(f, 1, 'Sign on the roof', 268, 74, 116, 36, 'archivo_600', 19, WIN, DAY, spacing=0.06,
         under=draw(0, 0, 116, 36, f'<RoundRectangle x="1" y="1" width="114" height="34" cornerRadiusX="5" cornerRadiusY="5">{fillc("#ff101820")}{line(WIN, 1.4)}</RoundRectangle>')),
    group('night', awake(1.0), sprite(house[0], tintColor='#ff1A1F28'), sprite(house[1], tintColor='#ff242B36'), sprite(lit0, tintColor=WIN, alpha=150),
          text(90, 366, 300, 88, TIME, 'jost_400', 74, '#ffDFE5EA'), alpha=0)])
