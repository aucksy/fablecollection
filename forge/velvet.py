"""LUCENT · VELVET: large gold figures on dark cloth. Soft bands of light cross it. The owner's pick MV-03."""
from svg import *

f = Face('Lucent', 'Velvet', 'Velvet', 'Gold figures on dark cloth.')
f.clock = 'DIGITAL'
BG, FG, SUB, ACC, DARK = looks(f, [
    ('Bordeaux', '#1D0F14', '#EAD9C8', '#A48879', '#D9A45B', '#30191F'), ('Black', '#111112', '#ECE8E2', '#8E8A84', '#C9AE6E', '#201F22'),
    ('Emerald', '#0C1712', '#DCE8DF', '#82988C', '#D3B36A', '#152B22'), ('Midnight', '#0D1324', '#DCE2F2', '#808AA6', '#C8B078', '#17213F'),
    ('Mauve', '#191221', '#E9DFF0', '#978BAE', '#C9A0DC', '#2A1F3A')])
glow_ = soft(f, 36, 30, 76)
band = lambda n, y, h, o, *m: group(n, group('move', glide('y', f'floor([SECOND] / 6) % 2 == 0 ? {m[0]} : {m[1]}', 6, 'EASE_IN_OUT'),
                                    draw(0, round(y * K) + 120, 720, round(h * K), f'<Rectangle x="0" y="0" width="720" height="{round(h * K)}">{fillc(FG)}</Rectangle>', alpha=o), w=720, h=720),
                                    x=-120, y=-120, w=720, h=720, angle=-28, pivotX=0.5, pivotY=0.5)
SZ = 142
thin = digits(f, 'out', 'bodonimoda_400', SZ, 'fill="none" stroke="#fff" stroke-width="17" stroke-linejoin="round"', w=92, h=124)
moon = svg(f, 'moon', '<circle cx="330" cy="112" r="27" fill="#fff"/>')
rim = svg(f, 'moon_rim', '<circle cx="330" cy="112" r="28" fill="none" stroke="#fff" stroke-width="1.4"/>')
spark = svg(f, 'moon_light', '<circle cx="320" cy="100" r="5.4" fill="#fff" opacity=".7"/>')
M6 = '([MINUTE] * 6 + [SECOND] * 0.1)'
done(f, [
    group('day', fade(), floor_(BG), sprite(glow_, tintColor=DARK),
          band('bandA', 86, 58, 14, -30, 34), band('bandB', 212, 42, 20, 26, -22), band('bandC', 322, 64, 11, -20, 30),
          arc(240, 240, 227, 0, 1, ACC, 2, end=f'1 + {M6}'),
          sprite(moon, tintColor=FG), sprite(spark), sprite(rim, tintColor=ACC),
          text(88, 104, 240, 146, HH, 'bodonimoda_600', SZ, ACC, align='START'),
          group('minutes', *number(thin, 88 + 46, 296, 'floor([MINUTE] / 10)', ACC), *number(thin, 88 + 46 + 84, 296, '[MINUTE] % 10', ACC)),
          rect(92, 376, 150, 1, SUB)),
    note(f, 1, 'Below', 92, 382, 200, 30, 'archivo_600', 18, SUB, up(template('%s, %s %d', '[DAY_OF_WEEK_S]', '[MONTH_S]', '[DAY]')), align='START', spacing=0.12),
    note(f, 2, 'In the pearl', 322, 104, 60, 32, 'archivo_700', 19, BG, BATT),
    group('night', awake(1.0), text(88, 104, 240, 146, HH, 'bodonimoda_400', SZ, ACC, align='START', alpha=200),
          *number(thin, 88 + 46, 296, 'floor([MINUTE] / 10)', '#ffC9C2B8'), *number(thin, 88 + 46 + 84, 296, '[MINUTE] % 10', '#ffC9C2B8'), alpha=0)])
