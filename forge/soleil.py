"""LUCENT · SOLEIL: a dress watch whose dial, markers and hands all answer to one lamp.

Raise the wrist and the light comes up: the sun ray sweeps in, then twelve markers catch it one by one.
Tilt the wrist and the ray moves, exactly as it does on real radially brushed lacquer.
Every part is drawn once, in grey. The watch multiplies in the colour, so ten dials cost the memory of one.
"""
import math

import numpy as np

from face import *
from light import *

f = Face('Lucent', 'Soleil', 'Soleil', 'A sunburst dial that really catches the light.')
cv = Canvas()
MAR = font('marcellus_regular')

TONES = [  # name, lacquer, sheen, markers, hands, ink
    ('Midnight', '#2f6fd0', '#9cc8ff', '#ffffff', '#ffffff', '#e8edf3'),
    ('Emerald', '#14946c', '#a4f0cd', '#fff0d6', '#fff0d6', '#f0e6cf'),
    ('Bordeaux', '#c1263f', '#ffb0a8', '#ffd9c8', '#ffd9c8', '#f6ddd2'),
    ('Anthracite', '#7a808a', '#dfe6ee', '#ffffff', '#ffffff', '#e8e8ea'),
    ('Salmon', '#f6ab8c', '#fff0e6', '#ffffff', '#ffffff', '#2b1712'),
    ('Champagne', '#efcd93', '#fff4da', '#ffd894', '#6b4a2b', '#2a1d0c'),
    ('Glacier', '#a9dbe2', '#ffffff', '#ffffff', '#ffffff', '#f2fbfc'),
    ('Havana', '#a5673a', '#ffd9a8', '#ffe3b8', '#ffe3b8', '#f7e6cf'),
    ('Aubergine', '#7c4497', '#e6c0ff', '#ffe6da', '#ffe6da', '#f0e2f4'),
    ('Silver', '#dfe3e8', '#ffffff', '#ffffff', '#3560cf', '#1c2026'),
    ('Black gold', '#37322b', '#e9c27a', '#ecc67f', '#ecc67f', '#ecdcb6'),  # the colours of Dialed itself: the look of a new watch
]
LACQ, SHEEN, METAL, HANDS, INK = (cfg('tone', i) for i in range(5))
argbs = lambda *c: ['#ff' + k[1:] for k in c]


# ---------- dial, in grey ----------
def lacquer(fume_k, sharp=5, wedge=1.0):
    r = cv.r
    ray, streak = sunray(cv, lights=((-38, 0.55 * wedge), (142, 0.45 * wedge), (64, 0.18 * wedge)), sharp=sharp, grain=0.14)
    fume = 1 - fume_k * smooth(64, 238, r)
    lum = (0.125 + 0.017 * streak * smooth(4, 50, r)) * fume + 0.42 * ray * (0.12 + 0.88 * fume)
    # the raised outer rim: a hair of light at the edge makes the dial look dished
    edge = np.exp(-((r - 236.5) / 1.6) ** 2) * (0.35 + 0.65 * smooth(0.2, 1, np.cos(cv.th - math.radians(-38))))
    img = cv.blank()
    img[..., :3] = (lum + edge * 0.24)[..., None]
    img[..., 3] = 1
    return img


def linen():
    """Vertical satin brushing: a quiet dial for daylight colours."""
    g = grain_dir(cv, 0, 21)
    sweep = 0.5 + 0.5 * np.cos((cv.x + 0.25 * cv.y) / 240 * math.pi * 0.9 + 0.6)
    lum = (0.34 + 0.30 * sweep) * (1 + 0.055 * g) * (1 - 0.42 * smooth(120, 240, cv.r))
    edge = np.exp(-((cv.r - 236.5) / 1.6) ** 2) * (0.35 + 0.65 * smooth(0.2, 1, np.cos(cv.th - math.radians(-38))))
    img = cv.blank()
    img[..., :3] = (lum + edge * 0.24)[..., None]
    img[..., 3] = 1
    return img


def sheen():
    ray, _ = sunray(cv, lights=((-38, 1.0), (142, 0.80)), sharp=16, grain=0.22, seed=9)
    fume = 1 - 0.80 * smooth(90, 240, cv.r)
    out = cv.blank()
    out[..., :3] = 1
    out[..., 3] = np.clip(ray * fume * 0.58, 0, 1) * cv.aa(cv.r - 239)
    return out


dials = [f.art('dial_fume', finish(lacquer(0.92), tonemap=False).convert('RGB'), trim=False),
         f.art('dial_clear', finish(lacquer(0.50, 3.4, 1.15) * np.array([1.45] * 3 + [1], np.float32), tonemap=False).convert('RGB'), trim=False),
         f.art('dial_satin', finish(linen(), tonemap=False).convert('RGB'), trim=False)]
sh = f.art('sheen', finish(sheen(), tonemap=False), cv)

pr = cv.blank()
for i in range(60):
    if i % 5:
        v = cv.around(i * 6, 221, 9)
        xr, yr = rot(v.x, v.y, i * 6)
        over(pr[v.sl], fill(v, box(xr, yr, 1.15, 8.5, 0, -221), '#ffffff', 0.72))
v = cv.sub(-80, -122, 80, -88)
over(pr[v.sl], mask_fill(v, inscribe(v, 'DIALED', MAR, 17, 0, -105, 4.4), '#ffffff', 0.92))
prints = f.art('print', finish(pr, tonemap=False), cv)

# ---------- applied markers: a chamfered bar, lit where it sits ----------
marks = []
for i in range(12):
    v = cv.around(i * 30, 194, 34)
    xr, yr = rot(v.x, v.y, i * 30)
    w, L = 7.4, 38
    sd = union(box(xr, yr, w, L, -5.6, -194, 0.5), box(xr, yr, w, L, 5.6, -194, 0.5)) if i == 0 else box(xr, yr, w, L, 0, -194, 0.5)
    t = v.blank()
    over(t, shadow(v, sd, 1.5, 2.9, 2.3, 0.62))
    over(t, metal(v, sd, 'white', width=2.3, slope=0.75, gain=1.08))
    marks.append(f.art(f'mark_{i}', finish(t), v))
v = cv.around(0, 194, 24)
aodm = f.art('mark_aod', finish(fill(v, box(v.x, v.y, 2.2, 22, 0, -196, 1), '#ffffff'), tonemap=False), v)


# ---------- hands ----------
def hand(key, L, w, tail, waist):
    v = cv.sub(-w, -L - 4, w, tail + 4)
    pts = [(0, -L), (w / 2, -waist), (0, tail), (-w / 2, -waist)]
    sd = poly(v.x, v.y, pts)
    spr = {}
    # a polished facet is a long soft gradient, never a flat grey: brightest near the waist, cooler at the tip
    along = smooth(-L, -waist, v.y) * 0.55 + 0.45 * smooth(tail, -waist, v.y)
    g = grain_dir(v, 0, 5)

    def facet(lo, hi):
        t = v.blank()
        t[..., :3] = ((lo + (hi - lo) * along) * (1 + 0.02 * g))[..., None] * np.array(METALS['white'], np.float32)
        return t
    t = facet(0.10, 0.26)
    t[..., :3] += (np.exp(-(v.x / 0.55) ** 2) * 0.8)[..., None]
    t[..., 3] = v.aa(sd)
    spr['base'] = f.art(f'{key}_base', finish(t), v)
    for side, s in (('left', -1), ('right', 1)):
        t = facet(1.05, 1.75)
        t[..., 3] = np.minimum(v.aa(sd), np.clip(0.5 + s * v.x * v.ss, 0, 1))
        spr[side] = f.art(f'{key}_{side}', finish(t), v)
    vb = cv.sub(-w - 14, -L - 16, w + 14, tail + 16)
    spr['shadow'] = f.art(f'{key}_shadow', finish(shadow(vb, poly(vb.x, vb.y, pts), 0, 0, 3.4, 0.62), tonemap=False), vb)
    # each facet faces 90 degrees off the hand's own direction; the lamp sits at -36 degrees
    spr['phase_l'], spr['phase_r'] = -90 + 36, 90 + 36
    t = fill(v, sd - 0.6, '#000000')  # black body, so the upper hand covers the lower one cleanly
    over(t, fill(v, np.abs(sd + 0.7) - 0.95, '#ffffff'))
    spr['aod'] = f.art(f'{key}_aod', finish(t, tonemap=False), v)
    return spr


hour = hand('hour', 126, 21, 30, 16)
minute = hand('minute', 197, 16, 36, 16)

v = cv.sub(-9, -214, 9, 60)
needle = lambda q: union(capsule(q.x, q.y, 0, 54, 0, -208, 0.85), circle(q.x, q.y, 5.4))
sec = f.art('second', finish(metal(v, needle(v), 'white', 1.0, 0.8, 'round', gain=1.1)), v)
vb = cv.sub(-20, -222, 20, 68)
secs = f.art('second_shadow', finish(shadow(vb, needle(vb), 0, 0, 2.6, 0.45), tonemap=False), vb)
v = cv.sub(-14, -14, 14, 14)
t = v.blank()
over(t, shadow(v, circle(v.x, v.y, 7), 0.8, 1.6, 1.6, 0.5))
over(t, metal(v, circle(v.x, v.y, 7), 'white', 3.2, 0.62, 'round'))
over(t, metal(v, circle(v.x, v.y, 2.6), 'white', 1.2, -0.5, 'round', gain=0.8))
cap = f.art('cap', finish(t), v)
t = fill(v, circle(v.x, v.y, 5.2), '#000000')
over(t, fill(v, ring(v.x, v.y, 4.2, 1.7), '#ffffff'))
capa = f.art('cap_aod', finish(t, tonemap=False), v)

# ---------- settings ----------
f.colors('tone', 'Colour', [(n, argbs(*c)) for n, *c in TONES], default=len(TONES) - 1)
f.choice('finish', 'Finish', ['Fumé sunray', 'Clear sunray', 'Satin'])
f.toggle('seconds', 'Seconds hand')
f.toggle('light', 'Light follows the wrist')

# ---------- scene ----------
fade = lambda d=0.8, s=0.0: ambient('alpha', 0, d, s, 'EASE_IN_OUT')
scene = [group('lacquer', fade(1.0), Face.pick('finish', [sprite(d, tintColor=LACQ) for d in dials]))]
ray = sprite(sh, tintColor=SHEEN, blendMode='SCREEN')
rays = lambda k: group(f'ray{k}', fade(0.9), ambient('angle', -70, 1.0, 0, 'EASE_OUT'),
                       Face.when('light', spin(f'rayTilt{k}', f'{TILT} * 0.9', ray), group(f'rayStill{k}', ray)), pivotX=0.5, pivotY=0.5)
scene.append(Face.pick('finish', [rays(0), rays(1), '']))
scene.append(group('printing', fade(0.8), sprite(prints, tintColor=INK)))
scene.append(f.slot(1, 'Six o’clock', 190, 304, 100, 56, ['SHORT_TEXT', 'EMPTY'], 'EMPTY', 'EMPTY',
                    [day_text(100, 56, 'marcellus_regular', 21, INK), short_text(100, 56, 'marcellus_regular', 25, INK, title=False)], ambient('alpha', 0), isCustomizable='TRUE'))
for i, m in enumerate(marks):  # the markers light clockwise as the wrist comes up
    scene.append(group(f'mark{i}', ambient('alpha', 0, 0.40, round(min(0.05 * i, 0.58), 2), 'EASE_OUT'), sprite(m, tintColor=METAL)))
scene.append(group('marksAod', ambient('alpha', 120, 0.6, 0.3), *[
    group(f'aodMark{i}', sprite(aodm), angle=i * 30, pivotX=0.5, pivotY=0.5) for i in range(12)], alpha=0))
hs, h = lit_hand('hour', HOUR_DEG, hour, (2, 4))
ms, m = lit_hand('minute', MIN_DEG, minute, (3, 6))
scene.append(group('handShadows', fade(0.5), hs, ms))
scene.append(group('hands', fade(0.8), h, m, tintColor=HANDS))
scene.append(group('handsAod', ambient('alpha', 235, 0.8), spin('hourAod', HOUR_DEG, sprite(hour['aod'])),
                   spin('minuteAod', MIN_DEG, sprite(minute['aod'])), sprite(capa), alpha=0))
sweep = lambda s, dx=0, dy=0, **k: tag('AnalogClock', a(x=dx, y=dy, width=480, height=480), tag(
    'SecondHand', a(resource=s['res'], x=s['x'], y=s['y'], width=s['w'], height=s['h'],
                    pivotX=round((240 - s['x']) / s['w'], 4), pivotY=round((240 - s['y']) / s['h'], 4), **k),
    '<Sweep frequency="SYNC_TO_DEVICE"/>'))
scene.append(group('seconds', fade(0.4), Face.when('seconds', group('sec', sweep(secs, 4, 8), sweep(sec, tintColor=HANDS)))))
scene.append(group('capG', fade(0.8), sprite(cap, tintColor=HANDS)))
f.write('\n'.join(scene), tone=len(TONES) - 1)
