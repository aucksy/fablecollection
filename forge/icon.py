"""The launcher icon of the app: a piece of the Soleil dial, close up. Two layers, so it moves a little on the home screen.

  python icon.py <res folder> [tone]     writes drawable-nodpi/ic_back.webp and ic_front.webp (108 dp at 4x)
"""
import os
import sys

import numpy as np
from PIL import Image

from light import *

cv = Canvas()
TONE = {'midnight': '#2f6fd0', 'emerald': '#14946c', 'bordeaux': '#c1263f', 'black': '#5c6068', 'amber': '#e08a1e'}
PX = 432


CY = 30     # the hands turn below the middle, so that their V sits in it


def back(tone):
    ray, streak = sunray(cv, cy=CY, lights=((-38, 0.70), (142, 0.55), (58, 0.16)), sharp=4.2, grain=0.17)
    r = np.hypot(cv.x, cv.y - CY)
    lum = (0.055 + 0.012 * streak * smooth(4, 50, r)) + 0.78 * ray
    lum = lum * (1 - 0.55 * smooth(60, 230, r))
    img = cv.blank()
    c = np.array(lin(hexrgb(tone)), np.float32)
    white = np.clip(ray - 0.30, 0, 1)[..., None] * 0.42 * (1 - 0.6 * smooth(60, 230, r))[..., None]
    img[..., :3] = lum[..., None] * c * 2.0 + white * (0.6 * c + 0.4)
    img[..., 3] = 1
    return finish(img, (PX, PX), tonemap=False).convert('RGB')


def hand(deg, L, w, tail, waist, bright):
    x, y = rot(cv.x, cv.y - CY, deg)
    sd = poly(x, y, [(0, -L), (w / 2, -waist), (0, tail), (-w / 2, -waist)])
    along = smooth(-L, -waist, y) * 0.40 + 0.60
    t = cv.blank()
    lum = np.where(x < 0, bright[0], bright[1]) * along + np.exp(-(x / 1.4) ** 2) * 0.12
    t[..., :3] = lum[..., None] * np.array([1.0, 0.975, 0.93], np.float32)
    t[..., 3] = cv.aa(sd)
    return sd, t


def front():
    img = cv.blank()
    bar = box(cv.x, cv.y, 19, 42, 0, -112, 1.5)
    over(img, shadow(cv, bar, 3, 6, 6, 0.6))
    over(img, metal(cv, bar, 'white', width=5.0, slope=0.75, gain=1.2))
    for deg, L, w, tail, waist, b in ((-57, 116, 50, 30, 20, (0.98, 0.40)), (57, 152, 42, 30, 20, (1.0, 0.33))):
        sd, t = hand(deg, L, w, tail, waist, b)
        over(img, shadow(cv, sd, 4, 9, 8, 0.65))
        over(img, t)
    c = circle(cv.x, cv.y - CY, 17)
    over(img, shadow(cv, c, 2, 4, 4, 0.55))
    over(img, metal(cv, c, 'white', 7, 0.62, 'round', gain=1.05))
    return finish(img, (PX, PX), tonemap=False)


if __name__ == '__main__':
    out = f'{sys.argv[1]}/drawable-nodpi'
    os.makedirs(out, exist_ok=True)
    back(TONE[sys.argv[2] if len(sys.argv) > 2 else 'midnight']).save(f'{out}/ic_back.webp', quality=92, method=6)
    front().save(f'{out}/ic_front.webp', quality=95, method=6)
