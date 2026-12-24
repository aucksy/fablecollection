"""LUCENT · THEATRE: the time stands on the stage. Each minute the last figure walks off and the next one walks on. The owner's pick SP-02."""
from svg import *

f = Face('Lucent', 'Theatre', 'Theatre', 'The next minute waits behind the curtain.')
f.clock = 'DIGITAL'
BG, STAGE, FG, ACC, RED = looks(f, [
    ('Evening', '#100C0E', '#2C211B', '#F2E9D3', '#E8B04B', '#7A2630'), ('Royal', '#0A0D18', '#1D2438', '#EEF0F8', '#F0C35A', '#2B418F'),
    ('Emerald', '#08100D', '#1B2A24', '#EDF2E4', '#E9BE62', '#1E6B4F'), ('Cabaret', '#120A12', '#2B1B2B', '#FBE9F0', '#FF7FA8', '#5E2A72'),
    ('Matinee', '#EFE4CF', '#C9AE86', '#2B2024', '#C8842B', '#B23A3A')])
FLOOR = 312  # where the figures stand
boards = svg(f, 'boards', f'<path d="M34 {FLOOR}H416L450 412V450H0V412Z" fill="#fff"/>')
gaps = svg(f, 'gaps', ''.join(f'<path d="M{80 + i * 48.4:.0f} {FLOOR}L{40 + i * 61.6:.0f} 450" stroke="#000" stroke-width="1.6" opacity=".34"/>' for i in range(7)) + f'<rect x="20" y="{FLOOR}" width="410" height="3" fill="#000" opacity=".28"/>')
beam = area(f, 'beam', '<polygon points="205,60 245,60 320,316 130,316" fill="url(#b)"/>', 120, 50, 210, 270, defs=vgrad('b', (0, '#fff', .30), (1, '#fff', .07)))
pool = svg(f, 'pool', '<ellipse cx="225" cy="318" rx="96" ry="17" fill="#fff" opacity=".20"/><ellipse cx="225" cy="318" rx="66" ry="11" fill="#fff" opacity=".20"/>')
foot = svg(f, 'foot', '<ellipse cx="225" cy="225" rx="25" ry="5" fill="#000" opacity=".42"/>')
DRAPE = 'M-190 90H92Q70 210 34 300Q26 330 30 352H-190Z'
FOLD = ''.join(f'<path d="M{x} 90Q{x * .78:.0f} 220 {x * .36:.0f} 352" fill="none" stroke="#000" stroke-width="{w}" opacity=".20"/>' for x, w in ((80, 7), (60, 9), (38, 8), (16, 9), (-8, 9)))
flip = lambda s, k: f'<g transform="translate(450 0) scale(-1 1)">{s}</g>' if k else s
drape = [area(f, f'drape{k}', flip(f'<path d="{DRAPE}" fill="#fff"/>', k), -12 if not k else 340, 88, 122, 266) for k in (0, 1)]
fold = [area(f, f'fold{k}', flip(FOLD + '<path d="M36 292L4 300" stroke="#000" stroke-width="0"/>', k), -12 if not k else 340, 88, 122, 266) for k in (0, 1)]
rope = [svg(f, f'rope{k}', flip('<path d="M8 282Q30 300 47 276" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M45 279L49 300" stroke="#fff" stroke-width="7" stroke-linecap="round"/>', k)) for k in (0, 1)]
SCAL = 'M0 0H450V112' + ''.join(f'Q{450 - i * 64.3 - 32:.0f} {150} {450 - (i + 1) * 64.3:.0f} 112' for i in range(7)) + 'Z'
val = svg(f, 'valance', f'<path d="{SCAL}" fill="#fff"/>')
valF = svg(f, 'valance_fold', ''.join(f'<path d="M{i * 64.3 + 32 + d:.0f} 84V{128 - abs(d) * .5:.0f}" stroke="#000" stroke-width="5" opacity=".18"/>' for i in range(7) for d in (-14, 2, 17)) +
           f'<path d="M0 113{"".join(f"Q{i * 64.3 + 32:.0f} 150 {(i + 1) * 64.3:.0f} 113" for i in range(7))}" fill="none" stroke="#000" stroke-width="2" opacity=".35"/>')
fringe = svg(f, 'fringe', f'<path d="M0 108{"".join(f"Q{i * 64.3 + 32:.0f} 146 {(i + 1) * 64.3:.0f} 108" for i in range(7))}" fill="none" stroke="#fff" stroke-width="3.4"/>')
bulb = svg(f, 'bulb', '<circle cx="225" cy="225" r="4" fill="#fff"/>')
SZ, Y = 122, 206
FIG = (112, 183, 297, 368)  # the four places, middle of each figure, on the 480 dial
GONE = '([SECOND] == 59)'
one = lambda x, body, *k, **kw: text(x - 50, Y, 100, 132, body, 'archivo_700', SZ, FG, *k, **kw)
shade = lambda x: put(foot, x / K, FLOOR + 6)
HV = '([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])'
H1, H2 = template('%d', f'floor({HV} / 10)'), template('%d', f'{HV} % 10')
M1, M2 = template('%d', 'floor([MINUTE] / 10)'), template('%d', '[MINUTE] % 10')
TWO = f'({HV} &gt; 9 || [IS_24_HOUR_MODE])'
SHOW1 = transform('alpha', f'{TWO} ? 255 : 0')
walk = lambda n, when, *k: group(n, glide('x', f'{when} ? 190 : 0', 0.9, 'EASE_IN_OUT'),
                                 group(n + 'step', glide('angle', f'{when} ? 7 : 0', 0.5, 'EASE_IN_OUT'), *k, pivotX=0.76, pivotY=round((FLOOR + 6) / 450, 3)))
BX = [150 + i * 16.4 for i in range(12)]
done(f, [
    group('day', fade(), floor_(BG), sprite(boards, tintColor=STAGE), sprite(gaps),
          group('spot', sway('x', -92, 92, 6), sprite(beam, tintColor=ACC), sprite(pool, tintColor=ACC)),
          group('cast', transform('x', f'{TWO} ? 0 : -36'), group('h1', SHOW1, shade(FIG[0]), one(FIG[0], H1)), shade(FIG[1]), one(FIG[1], H2),
          disc(240, 246, 7, ACC), disc(240, 298, 7, ACC),
          group('tens', shade(FIG[2]), one(FIG[2], M1)),
          walk('ones', GONE, shade(FIG[3]), one(FIG[3], M2))),
          *[group(f'dr{k}', sway('x', -2, 2, 3), sprite(drape[k], tintColor=RED), sprite(fold[k]), sprite(rope[k], tintColor=ACC)) for k in (0, 1)],
          sprite(val, tintColor=RED), sprite(valF), sprite(fringe, tintColor=ACC),
          *[put(bulb, x, y, transform('alpha', f'([SECOND] + {i % 3}) % 3 == 0 ? 255 : 70'), tintColor=ACC) for i, (x, y) in enumerate([(152 + j * 24.4, 30) for j in range(7)] + [(152 + j * 24.4, 80) for j in range(7)])]),
    note(f, 1, 'Sign over the stage', 146, 40, 188, 38, 'archivo_700', 21, ACC, DAY, spacing=0.12,
         under=draw(0, 0, 188, 38, f'<RoundRectangle x="1" y="1" width="186" height="36" cornerRadiusX="6" cornerRadiusY="6">{fillc("#ff0B0809")}{line(ACC, 1.6)}</RoundRectangle>')),
    note(f, 2, 'Below the stage', 202, 392, 110, 32, 'archivo_600', 19, FG, STEPS, icon=icons(f, 'steps')[0], tint=ACC),
    group('night', awake(1.0), group('castN', transform('x', f'{TWO} ? 0 : -36'), group('h1n', SHOW1, one(FIG[0], H1)), one(FIG[1], H2), disc(240, 246, 7, ACC), disc(240, 298, 7, ACC), one(FIG[2], M1), one(FIG[3], M2)),
          rect(66, FLOOR * K + 4, 348, 2, ACC), sprite(fringe, tintColor=RED), alpha=0)])
