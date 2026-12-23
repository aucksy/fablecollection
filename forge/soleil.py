"""LUCENT · SOLEIL: a dress watch whose dial, markers and hands all answer to one lamp.

Raise the wrist and the light comes up: the sun ray sweeps in, then twelve markers catch it one by one.
Tilt the wrist and the ray moves, exactly as it does on real radially brushed lacquer.
"""
import math
import sys

import numpy as np
from PIL import Image

from face import *
from light import *

f = Face('Lucent', 'Soleil', 'Soleil', 'A sunburst dial that really catches the light.')
cv = Canvas()
MAR = font('marcellus_regular')

DIALS = [  # name, lacquer, sheen, edge darkness, metal, ink
    ('Midnight', '#0b3a78', '#9cc8ff', 0.93, 'steel', '#e8edf3'),
    ('Emerald', '#06513b', '#a4f0cd', 0.93, 'champagne', '#f0e6cf'),
    ('Bordeaux', '#6a0f22', '#ffb0a8', 0.94, 'rose', '#f6ddd2'),
    ('Anthracite', '#33363b', '#dfe6ee', 0.90, 'steel', '#e8e8ea'),
    ('Champagne', '#cfae78', '#fff4da', 0.45, 'gold', '#2a1d0c'),
]
METAL = {'steel': '#ffffffff', 'champagne': '#fffff0d6', 'rose': '#ffffd9c8', 'gold': '#ffffe0ac'}


# ---------- dial ----------
def dial(base, fume_k, ink):
    r = cv.r
    c = lin(hexrgb(base))
    ray, streak = sunray(cv, lights=((-38, 0.55), (142, 0.45), (64, 0.18)), sharp=5, grain=0.14)
    fume = 1 - fume_k * smooth(64, 238, r)
    img = cv.blank()
    img[..., 3] = 1
    g = (0.40 + 0.055 * streak * smooth(4, 50, r))[..., None]
    img[..., :3] = c * g * fume[..., None] + (c * 1.3) * (ray * (0.12 + 0.88 * fume))[..., None]
    # minute track, printed: long enough to read, light enough to stay behind the markers
    for i in range(60):
        if i % 5:
            v = cv.around(i * 6, 221, 9)
            xr, yr = rot(v.x, v.y, i * 6)
            over(img[v.sl], fill(v, box(xr, yr, 1.15, 8.5, 0, -221), ink, 0.72))
    v = cv.sub(-80, -122, 80, -88)
    over(img[v.sl], mask_fill(v, inscribe(v, 'DIALED', MAR, 17, 0, -105, 4.4), ink, 0.92))
    # the raised outer rim: a hair of light at the edge makes the dial look dished
    edge = np.exp(-((r - 236.5) / 1.6) ** 2) * (0.35 + 0.65 * smooth(0.2, 1, np.cos(cv.th - math.radians(-38))))
    img[..., :3] += (c * 1.5 + 0.06) * edge[..., None] * 0.5
    return img


def sheen():
    ray, _ = sunray(cv, lights=((-38, 1.0), (142, 0.80)), sharp=16, grain=0.22, seed=9)
    fume = 1 - 0.80 * smooth(90, 240, cv.r)
    out = cv.blank()
    out[..., :3] = 1
    out[..., 3] = np.clip(ray * fume * 0.62, 0, 1) * cv.aa(cv.r - 239)
    return out


if __name__ == '__main__':
    for i, (n, base, _, k, m, ink) in enumerate(DIALS):
        f.art(f'dial_{i}', finish(dial(base, k, ink)).convert('RGB'), trim=False)
    sh = f.art('sheen', finish(sheen(), tonemap=False), cv)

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
    lume = []
    v = cv.around(0, 194, 24)
    aodm = v.blank()
    over(aodm, fill(v, box(v.x, v.y, 2.2, 22, 0, -196, 1), '#ffffff'))
    aodm = f.art('mark_aod', finish(aodm, tonemap=False), v)

    # ---------- hands ----------
    def hand(key, L, w, tail, waist):
        v = cv.sub(-w, -L - 4, w, tail + 4)
        pts = [(0, -L), (w / 2, -waist), (0, tail), (-w / 2, -waist)]
        sd = poly(v.x, v.y, pts)
        spr = {}
        half = {'left': v.x < 0, 'right': v.x >= 0}
        k = 0.30  # facet slope: how steep the roof is
        dark, lite = 0.20, 1.42

        def facet(lum):
            t = v.blank()
            g = grain_dir(v, 0, 5)
            t[..., :3] = (lum * (1 + 0.025 * g))[..., None] * np.array(METALS['white'], np.float32)
            return t
        t = facet(np.full(v.shape, dark, np.float32))
        ridge = np.exp(-(v.x / 0.55) ** 2) * 0.9
        t[..., :3] += ridge[..., None]
        t[..., 3] = v.aa(sd)
        spr['base'] = f.art(f'{key}_base', finish(t), v)
        for side, m in half.items():
            t = facet(np.full(v.shape, lite, np.float32))
            t[..., 3] = np.minimum(v.aa(sd), np.clip(0.5 + (-v.x if side == 'left' else v.x) * v.ss, 0, 1))
            spr[side] = f.art(f'{key}_{side}', finish(t), v)
        s = shadow(v, sd, 0, 0, 3.4, 0.62)
        vb = cv.sub(-w - 14, -L - 16, w + 14, tail + 16)
        spr['shadow'] = f.art(f'{key}_shadow', finish(shadow(vb, poly(vb.x, vb.y, pts), 0, 0, 3.4, 0.62), tonemap=False), vb)
        # the facet faces 90 degrees off the hand's own direction; the lamp sits at -36 degrees
        spr['phase_l'], spr['phase_r'] = -90 + 36, 90 + 36
        t = v.blank()
        line = np.abs(sd + 1.0) - 1.0
        over(t, fill(v, line, '#ffffff'))
        spr['aod'] = f.art(f'{key}_aod', finish(t, tonemap=False), v)
        return spr

    hour = hand('hour', 126, 21, 30, 16)
    minute = hand('minute', 197, 16, 36, 16)

    v = cv.sub(-9, -214, 9, 60)
    sd = union(capsule(v.x, v.y, 0, 54, 0, -208, 0.85), circle(v.x, v.y, 5.4))
    t = v.blank()
    over(t, metal(v, sd, 'white', 1.0, 0.8, 'round', gain=1.1))
    sec = f.art('second', finish(t), v)
    vb = cv.sub(-20, -222, 20, 68)
    secs = f.art('second_shadow', finish(shadow(vb, union(capsule(vb.x, vb.y, 0, 54, 0, -208, 0.85), circle(vb.x, vb.y, 5.4)), 0, 0, 2.6, 0.45), tonemap=False), vb)
    v = cv.sub(-14, -14, 14, 14)
    t = v.blank()
    over(t, shadow(v, circle(v.x, v.y, 7), 0.8, 1.6, 1.6, 0.5))
    over(t, metal(v, circle(v.x, v.y, 7), 'white', 3.2, 0.62, 'round'))
    over(t, metal(v, circle(v.x, v.y, 2.6), 'white', 1.2, -0.5, 'round', gain=0.8))
    cap = f.art('cap', finish(t), v)

    # ---------- settings ----------
    f.choice('dial', 'Dial', [d[0] for d in DIALS])
    f.toggle('seconds', 'Seconds hand')
    f.toggle('light', 'Light follows the wrist')

    fade = lambda d=0.8, s=0.0: ambient('alpha', 0, d, s, 'EASE_IN_OUT')
    scene = []
    scene.append(group('lacquer', fade(1.0), Face.pick('dial', [image(f'dial_{i}', 0, 0, 480, 480) for i in range(5)])))
    ray = lambda tint: sprite(sh, tintColor=tint, blendMode='SCREEN')
    rays = Face.pick('dial', [ray('#ff' + d[2][1:]) for d in DIALS])
    scene.append(group('ray', fade(0.9), ambient('angle', -70, 1.0, 0, 'EASE_OUT'),
                       Face.when('light', spin('rayTilt', f'{TILT} * 0.9', rays), group('rayStill', rays)), pivotX=0.5, pivotY=0.5))

    # window at six
    def six(tint):
        icon = ''
        return [tag('Complication', a(type='SHORT_TEXT'),
                    text(0, 6, 92, 30, template('%s', '[COMPLICATION.TEXT]'), 'marcellus_regular', 23, tint))]
    inks = ['#ff' + d[5][1:] for d in DIALS]
    comp = tag('Complication', a(type='SHORT_TEXT'),
               Face.pick('dial', [text(0, 6, 92, 32, template('%s', '[COMPLICATION.TEXT]'), 'marcellus_regular', 24, k) for k in inks]))
    scene.append(f.slot(1, 'Six o’clock', 194, 312, 92, 44, ['SHORT_TEXT', 'EMPTY'], 'DAY_AND_DATE', 'SHORT_TEXT', [comp],
                        ambient('alpha', 0), isCustomizable='TRUE'))

    tinted = lambda *k: Face.pick('dial', [group(f'tint{i}', *k, tintColor=METAL[d[4]]) for i, d in enumerate(DIALS)])
    for i, m in enumerate(marks):  # the markers light clockwise as the wrist comes up
        s = 0.05 * i
        scene.append(group(f'mark{i}', ambient('alpha', 0, 0.40, round(min(s, 0.58), 2), 'EASE_OUT'), tinted(sprite(m))))
    scene.append(group('marksAod', ambient('alpha', 120, 0.6, 0.3), *[
        group(f'aodMark{i}', sprite(aodm), angle=i * 30, pivotX=0.5, pivotY=0.5) for i in range(12)], alpha=0))

    hs, h = lit_hand('hour', HOUR_DEG, hour, (2, 4))
    ms, m = lit_hand('minute', MIN_DEG, minute, (3, 6))
    scene.append(group('handShadows', fade(0.5), hs, ms))
    scene.append(group('hands', fade(0.8), tinted(h, m)))
    scene.append(group('handsAod', ambient('alpha', 235, 0.8), spin('hourAod', HOUR_DEG, sprite(hour['aod'])),
                       spin('minuteAod', MIN_DEG, sprite(minute['aod'])), alpha=0))
    sweep = lambda s, dx=0, dy=0: tag('AnalogClock', a(x=dx, y=dy, width=480, height=480), tag(
        'SecondHand', a(resource=s['res'], x=s['x'], y=s['y'], width=s['w'], height=s['h'],
                        pivotX=round((240 - s['x']) / s['w'], 4), pivotY=round((240 - s['y']) / s['h'], 4)),
        '<Sweep frequency="SYNC_TO_DEVICE"/>'))
    scene.append(group('seconds', fade(0.4), Face.when('seconds', group('sec', sweep(secs, 4, 8), tinted(sweep(sec))))))
    scene.append(group('capG', fade(0.8), tinted(sprite(cap))))
    pv = Image.open(sys.argv[1]).convert('RGB') if len(sys.argv) > 1 else f.images['dial_0'].resize((450, 450))
    f.write('\n'.join(scene), pv)
