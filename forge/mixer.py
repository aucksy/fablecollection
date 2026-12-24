"""LUCENT · MIXER: five sliders show the hour, the minute, the seconds, your steps and the battery. The needle dances. The owner's pick PROPOSAL-07-4."""
from svg import *

f = Face('Lucent', 'Mixer', 'Mixer', 'Five sliders: hour, minute, second, steps, battery.')
f.clock = 'DIGITAL'
BG, TRACK, FG, ACC, ACC2 = looks(f, [
    ('Studio', '#111013', '#38322A', '#F1E7D6', '#FFB454', '#7FDFA4'), ('Night drive', '#0A0C1A', '#282C4C', '#ECEBFF', '#FF5FA2', '#58D0FF'),
    ('Lime', '#0E120C', '#2F3A28', '#EDF6E2', '#C6F04E', '#FF9A4A'), ('Red booth', '#170B0C', '#46262A', '#FBE7E2', '#FF5648', '#FFC46B'),
    ('White desk', '#ECE8E0', '#CBC4B6', '#25242A', '#E2622B', '#1F8F78')])
CX, CY = 225, 150  # the needle's foot
tick = svg(f, 'ticks', f'<g stroke="#fff" fill="none" stroke-linecap="round"><path d="M{CX + 96 * math.sin(math.radians(-52)):.1f} {CY - 96 * math.cos(math.radians(-52)):.1f}A96 96 0 0 1 {CX + 96 * math.sin(math.radians(30)):.1f} {CY - 96 * math.cos(math.radians(30)):.1f}" stroke-width="3"/>' +
           ''.join(f'<path d="M{CX} {CY - 96}V{CY - 96 - (13 if i % 2 == 0 else 8)}" stroke-width="2.6" transform="rotate({-52 + i * 10.25} {CX} {CY})"/>' for i in range(9)) + '</g>')
hot = svg(f, 'hot', f'<g stroke="#fff" fill="none" stroke-linecap="round"><path d="M{CX + 96 * math.sin(math.radians(34)):.1f} {CY - 96 * math.cos(math.radians(34)):.1f}A96 96 0 0 1 {CX + 96 * math.sin(math.radians(52)):.1f} {CY - 96 * math.cos(math.radians(52)):.1f}" stroke-width="7"/></g>')
needle = svg(f, 'needle', f'<path d="M{CX} {CY}V{CY - 88}" stroke="#fff" stroke-width="5" stroke-linecap="round"/>')
hub = svg(f, 'hub', f'<circle cx="{CX}" cy="{CY}" r="9" fill="#fff"/>')
XS, Y0, Y1 = (81, 153, 225, 297, 369), 186, 300  # sliders, on the 450 drawing
LEN = (Y1 - Y0) * K
marks = svg(f, 'marks', '<g stroke="#fff" stroke-width="1.6" opacity=".9">' + ''.join(f'<path d="M{x - 21} {Y0 + i * (Y1 - Y0) / 6:.1f}h8M{x + 13} {Y0 + i * (Y1 - Y0) / 6:.1f}h8"/>' for x in XS for i in range(7)) + '</g>')
knob = svg(f, 'knob', '<rect x="205" y="216" width="40" height="18" rx="5" fill="#fff"/><rect x="205" y="223.6" width="40" height="2.8" fill="#000" opacity=".45"/>')
knobS = svg(f, 'knob_shade', '<rect x="203" y="219" width="44" height="21" rx="7" fill="#000" opacity=".30"/>')
VAL = (f'[HOUR_0_23_MINUTE] / 24', '[MINUTE_SECOND] / 60', f'({NEXT} % 60) / 59', GOAL, '[BATTERY_PERCENT] / 100')
COL = (FG, FG, ACC, ACC2, ACC2)


def slider(i):
    x, v, c = XS[i], VAL[i], COL[i]
    mv = (lambda t, e: glide(t, e, 1, 'EASE_IN_OUT')) if i == 2 else (lambda t, e: transform(t, e))
    full = rect(x * K - 3.5, Y0 * K, 7, LEN, c, 3)
    return [rect(x * K - 3.5, Y0 * K, 7, LEN, TRACK, 3), group(f'fill{i}', mv('scaleY', f'clamp({v}, 0.01, 1)'), full, pivotX=0.5, pivotY=round(Y1 / 450, 4)),
            group(f'knob{i}', mv('y', f'0 - {LEN:.1f} * {v}'), put(knobS, x, Y1), put(knob, x, Y1, tintColor=c if i > 1 else FG))]


step, bolt = icons(f, 'steps', 'bolt')
lab = lambda i, s: text(round(XS[i] * K) - 30, 334, 60, 28, s, 'barlow_condensed_semibold', 23, FG, alpha=185)
WORD = lambda s: template('%s', f'&quot;{s}&quot;')
DANCE = '-46 + 92 * abs(sin([SECOND] * 1.31 + [MINUTE])) * (0.55 + 0.45 * abs(sin([SECOND] * 0.47)))'
SZ = 84
done(f, [
    group('day', fade(), floor_(BG), sprite(tick, tintColor=FG, alpha=130), sprite(hot, tintColor=ACC), about('needleG', CX, CY, glide('angle', DANCE, 0.9, 'EASE_OUT'), sprite(needle, tintColor=ACC)), sprite(hub, tintColor=FG),
          sprite(marks, tintColor=TRACK), *[k for i in range(5) for k in slider(i)],
          lab(0, WORD('H')), lab(1, WORD('M')), lab(2, WORD('S')), put(step, XS[3], 326.5, tintColor=FG, alpha=200), put(bolt, XS[4], 326.5, tintColor=FG, alpha=200),
          text(80, 360, 320, 96, TIME, 'ibm_plex_mono_semibold', SZ, FG, spacing=-0.03)),
    note(f, 1, 'Left of the needle', 88, 140, 96, 32, 'barlow_condensed_semibold', 26, FG, up(template('%s', '[DAY_OF_WEEK_S]')), spacing=0.08),
    note(f, 2, 'Right of the needle', 296, 140, 96, 32, 'barlow_condensed_semibold', 26, FG, template('%d', '[DAY]'), spacing=0.08),
    group('night', awake(1.0), text(80, 360, 320, 96, TIME, 'ibm_plex_mono_medium', SZ, '#ffE6E0D4', spacing=-0.03),
          *[rect(x * K - 2.5, Y0 * K, 5, LEN, TRACK, 2) for x in XS], *[group(f'nk{i}', transform('y', f'0 - {LEN:.1f} * {VAL[i]}'), put(knob, XS[i], Y1, tintColor=ACC, alpha=190)) for i in (0, 1, 3, 4)], alpha=0)])
