"""LUCENT · BEACH: the time is written in the sand. Each minute a wave takes it away and leaves the new one. The owner's pick KN-03."""
from svg import *

f = Face('Lucent', 'Beach', 'Beach', 'Each minute a wave writes the time again.')
f.clock = 'DIGITAL'
SAND, SEA, WET, FG, FOAM = looks(f, [
    ('Shore', '#E4D2AE', '#2A6F8E', '#C2A077', '#7F6340', '#F6F1E4'), ('Lagoon', '#F4EBDA', '#22A79C', '#DDCBAA', '#6E6650', '#FFFFFF'),
    ('Dusk', '#F0C9B0', '#8A4A78', '#D49C8C', '#6E3550', '#FFE9DC'), ('Black sand', '#232427', '#2F6C86', '#141517', '#D9D2C2', '#E8F1F4'),
    ('Moonlight', '#39435A', '#101B34', '#2A3348', '#C9D6EC', '#DCE8FF')])
E = 150  # where the water ends, on the 450 drawing
WAVE = f'M-60 {E}Q15 {E - 12} 90 {E}T240 {E}T390 {E}T540 {E}'
WAVE2 = f'M-60 {E}Q0 {E + 11} 60 {E}T180 {E}T300 {E}T420 {E}T540 {E}'
B = (-60, 40, 570, 134)
body = area(f, 'sea', f'<path d="{WAVE}V-40H-60Z" fill="#fff"/>', *B)
deep = area(f, 'deep', f'<path d="{WAVE}V40H-60Z" fill="url(#s)"/>', *B, defs=vgrad('s', (0, '#04121C', .55), (1, '#04121C', 0)))
foam = area(f, 'foam', f'<path d="{WAVE}" fill="none" stroke="#fff" stroke-width="5"/><path d="{WAVE2}" transform="translate(0 -17)" fill="none" stroke="#fff" stroke-width="2.2" opacity=".45"/>'
            f'<path d="{WAVE2}" transform="translate(24 -40)" fill="none" stroke="#fff" stroke-width="1.8" opacity=".22" stroke-dasharray="60 34"/>', *B)
wet = area(f, 'wet', f'<path d="{WAVE2}V-40H-60Z" fill="#fff"/>', *B)
grain = svg(f, 'grain', ''.join(f'<circle cx="{(i * 97.3) % 450:.1f}" cy="{190 + (i * 61.7) % 255:.1f}" r="{.7 + (i % 3) * .35:.2f}" fill="{"#000" if i % 2 else "#fff"}" opacity="{.16 if i % 2 else .3}"/>' for i in range(210)))
patch = svg(f, 'patch', '<rect x="160" y="362" width="130" height="32" rx="15" fill="#fff" transform="rotate(-3 225 378)"/>')
star = svg(f, 'star', '<g transform="translate(225 225) rotate(14)"><path d="' + 'M0 -20' + ''.join(f'L{math.sin(math.radians(i * 36)) * (20 if i % 2 == 0 else 8.4):.1f} {-math.cos(math.radians(i * 36)) * (20 if i % 2 == 0 else 8.4):.1f}' for i in range(1, 10)) + 'Z" fill="#fff" stroke="#fff" stroke-width="5" stroke-linejoin="round"/></g>')
disc_ = svg(f, 'disc', '<circle cx="225" cy="225" r="20" fill="#fff" opacity=".18"/><circle cx="225" cy="225" r="11" fill="#fff"/>')
OVER = '([SECOND] &gt;= 58)'
HOUR = '[HOUR_0_23_MINUTE]'
u = f'((({HOUR} + 18) % 12) / 12)'  # the sun from six to six, then the moon
tide = lambda name, lag, *k: group(name, glide('y', f'{OVER} ? {round((232 + lag) * K)} : (floor([SECOND] / 3) % 2 == 0 ? {round(lag * K + 9)} : {round(lag * K)})', 1.9, 'EASE_IN_OUT'), *k)
drift = lambda name, lo, hi, secs, *k: group(name, sway('x', lo, hi, secs), *k)
top = lambda c, *k: rect(-60, -260, 600, 260 + 43, c)
SZ, TY = 132, 226
done(f, [
    group('day', fade(), floor_(SAND), sprite(grain),
          put(star, 372, 352, tintColor=WET, alpha=190),
          sprite(patch, tintColor=WET, alpha=170),
          text(42, TY + 3, 400, 150, TIME, 'archivo_700', SZ, FOAM, alpha=120), text(40, TY, 400, 150, TIME, 'archivo_700', SZ, FG),
          tide('wetG', 26, group('wetA', top(WET), drift('w1', -20, 20, 5, sprite(wet, tintColor=WET)), alpha=150)),
          tide('seaG', 0, top(SEA), draw(-60, -260, 600, 303, f'<Rectangle x="0" y="0" width="600" height="303">{fillc("#8C04121C")}</Rectangle>'),
               drift('w2', -28, 28, 6, sprite(body, tintColor=SEA), sprite(deep), sprite(foam, tintColor=FOAM))),
          group('shine', transform('x', f'{118 * K:.0f} + {214 * K:.0f} * {u} - 240'), transform('y', f'{66 * K:.0f} - {160 * K:.0f} * {u} * (1 - {u}) - 240'), sway('alpha', 200, 255, 3), put(disc_, 225, 225, tintColor=FOAM))),
    note(f, 1, 'In the sand', 176, 387, 128, 32, 'archivo_700', 19, FG, DAY, spacing=0.08),
    group('night', awake(1.0), sprite(foam, tintColor=SEA, alpha=235), text(40, TY, 400, 150, TIME, 'archivo_500', SZ, '#ffD8D0BE'), alpha=0)])
