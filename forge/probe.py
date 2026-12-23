"""Zz-Probe: not a product. One dial that answers "does WFF v4 really do this on Wear OS 6?" in one photo."""
import numpy as np
from PIL import Image

from face import *

f = Face('Zz', 'Probe', 'Probe', '')
g = np.linspace(0, 255, 80).astype(np.uint8)
grey = Image.fromarray(np.dstack([np.tile(g, (30, 1))] * 3 + [np.full((30, 80), 255, np.uint8)]), 'RGBA')
f.art('grey', grey, trim=False)
f.art('white', Image.new('RGBA', (40, 30), (255, 255, 255, 255)), trim=False)
f.choice('metal', 'Metal', ['Steel', 'Gold'])
f.colors('ink', 'Ink', [('Gold', ['#ffffbd66', '#ff335577']), ('Mint', ['#ff66ffbb', '#ff226655'])])

L = lambda y, s: text(20, y, 200, 24, template('%s', f"&quot;{s}&quot;"), 'barlowsemicondensed_500', 15, '#ff9aa4b0', align='END')
V = lambda y, *p: text(230, y, 240, 24, template(*p), 'barlowsemicondensed_600', 17, '#ffffffff', align='START')
rows, y = [], 70
for name, fmt, exp in [
    ('sin(rad 90)*100', '%.1f', 'sin(rad(90)) * 100'),
    ('cos(rad hour)', '%.3f', f'cos(rad({HOUR_DEG}))'),
    ('ACC_ANGLE_X', '%.1f', '[ACCELEROMETER_ANGLE_X]'),
    ('ACC_ANGLE_Y', '%.1f', '[ACCELEROMETER_ANGLE_Y]'),
    ('tilt', '%.1f', TILT),
    ('MOON_POS', '%.3f', '[MOON_PHASE_POSITION]'),
    ('WEATHER ok', '%d', '[WEATHER.IS_AVAILABLE]'),
    ('temp', '%d', '[WEATHER.TEMPERATURE]'),
    ('steps', '%d', '[STEP_COUNT]'),
    ('hour_min', '%.3f', '[HOUR_0_11_MINUTE]'),
    ('day%%2', '%d', '[DAY] % 2'),
    ('digit', '%d', 'floor([MINUTE] / 10)'),
]:
    rows += [L(y, name), V(y, fmt, exp)]
    y += 21
tests = group('tests', *rows)
img = group('imgs',
            image('grey', 90, 330, 80, 30), image('grey', 180, 330, 80, 30, tintColor='#ffd4a24a'),
            image('grey', 270, 330, 80, 30, tintColor='[CONFIGURATION.ink.0]'),
            image('white', 360, 330, 40, 30, transform('tintColor', 'extractColorFromColors(#ffff0000 #ff00ff00 #ff0000ff, true, 0.5)')),
            image('white', 90, 366, 40, 30, transform('alpha', f'clamp(127 + 128 * cos(rad({HOUR_DEG} - 304)), 0, 255)')),
            image('white', 140, 366, 40, 30, transform('alpha', f'clamp(127 + 128 * cos(rad({HOUR_DEG} - 124)), 0, 255)')),
            image('grey', 190, 366, 80, 30, tintColor='#ff2266ff'), image('grey', 190, 366, 80, 30, blendMode='PLUS', tintColor='#ffff2200'),
            image('grey', 290, 366, 80, 30, tintColor='#ff2266ff'), image('grey', 290, 366, 80, 30, blendMode='MULTIPLY'),
            )
amb = group('amb', image('white', 150, 410, 40, 20, ambient('x', 290, 1.0, 0.0, 'OVERSHOOT')),
            image('white', 220, 436, 40, 20, ambient('alpha', 0, 0.4, 0.6, 'EASE_OUT')))
f.write('\n'.join([tests, img, amb]), Image.new('RGB', (450, 450), (20, 20, 24)))
