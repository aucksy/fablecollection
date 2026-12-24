"""forge.parts: the watchmaker's drawer. Hands, markers, windows and movements that every face can share.

All parts are drawn in grey, so the watch can tint them (tintColor multiplies). A part returns its sprite(s).
"""
import math

import cv2
import numpy as np

from face import *
from light import *

WHITE = np.array(METALS['white'], np.float32)


def argbs(*c):
    return ['#ff' + k.lstrip('#') for k in c]


def art(f, key, cv, *layers, tone=True):
    """Stack RGBA layers on a tile and register the result."""
    t = cv.blank()
    for q in layers:
        over(t, q)
    return f.art(key, finish(t, tonemap=tone), cv)


def lumi(cv, lum, sd=None, a=None):
    """A grey layer from a brightness field."""
    t = cv.blank()
    t[..., :3] = np.asarray(lum, np.float32)[..., None] * WHITE
    t[..., 3] = cv.aa(sd) if a is None else a
    return t


def grad(sd, ss):
    gy, gx = np.gradient(cv2.GaussianBlur(sd.astype(np.float32), (0, 0), 0.5 * ss))
    k = 1 / np.maximum(np.hypot(gx, gy), 1e-6)
    return gx * k, gy * k


def hand(f, key, shape, L, W, tail, roof=None, bevel_w=1.7, lume=None, paint=None, blur=3.4, dark=(0.05, 0.16), flat=0.50, depth=0.62):
    """A hand pointing to 12, pivot at the origin.

    shape(x, y) -> distance field. roof=True gives two long polished facets (dauphine);
    otherwise a brushed flat top with bright bevels. lume(x, y) is an inlay that glows in the dark.
    The left and right sprites hold only the light that belongs to that side; lit_hand() fades them as the hand turns.
    """
    v = cv_sub(W / 2 + 4, L + 4, tail + 4)
    sd = shape(v.x, v.y)
    g = grain_dir(v, 0, 5)
    spr = {'phase_l': -90 + 36, 'phase_r': 90 + 36}
    if roof:
        along = smooth(-L, -16, v.y) * 0.55 + 0.45 * smooth(tail, -16, v.y)
        lum = lambda lo, hi: (lo + (hi - lo) * along) * (1 + 0.02 * g)
        spr['base'] = art(f, key + '_base', v, lumi(v, lum(*dark) + np.exp(-(v.x / 0.55) ** 2) * 0.8, sd))
        for side, s in (('left', -1), ('right', 1)):
            spr[side] = art(f, f'{key}_{side}', v, lumi(v, lum(1.05, 1.75), a=np.minimum(v.aa(sd), np.clip(0.5 + s * v.x * v.ss, 0, 1))))
    else:
        gx, _ = grad(sd, v.ss)
        inner = v.aa(sd + bevel_w)
        body = lumi(v, 0.16 + 0 * g, sd)
        over(body, lumi(v, flat * (1 + 0.10 * g) * (1 + 0.35 * np.cos((v.y + L * 0.4) / L * 2.6)), a=inner))
        spr['base'] = art(f, key + '_base', v, body)
        rim = np.clip(v.aa(sd) - inner, 0, 1)
        for side, s in (('left', -1), ('right', 1)):
            spr[side] = art(f, f'{key}_{side}', v, lumi(v, np.full(v.shape, 1.7, np.float32), a=rim * smooth(0.05, 0.6, gx * s)))
    if lume:
        ls = lume(v.x, v.y)
        well = lumi(v, np.full(v.shape, 0.10, np.float32), ls - 0.7)
        dome = 0.94 - 0.30 * np.exp(-np.clip(-ls, 0, None) / 1.1) + 0.02 * lum_noise(v, 2.2, 8)
        spr['lume'] = art(f, key + '_lume', v, well, lumi(v, dome, ls), tone=False)
        vb = cv_sub(W / 2 + 34, L + 34, tail + 34)
        spr['glow'] = glow_art(f, key + '_glow', vb, lume(vb.x, vb.y))
    vb = cv_sub(W / 2 + 14, L + 14, tail + 14)
    spr['shadow'] = art(f, key + '_shadow', vb, shadow(vb, shape(vb.x, vb.y), 0, 0, blur, depth), tone=False)
    t = fill(v, sd - 0.6, '#000000')
    over(t, fill(v, np.abs(sd + 0.7) - 0.95, '#ffffff'))
    spr['aod'] = f.art(f'{key}_aod', finish(t, tonemap=False), v)
    return spr


BIG = Canvas()


def cv_sub(half, up, down):
    return BIG.sub(-half, -up, half, down)


def glow_art(f, key, v, sd, halo=1.0):
    """Lume in the dark: a hot core and light that leaks onto black around it."""
    m = v.aa(sd + 0.4)
    core = m * (0.80 + 0.20 * smooth(0, 4, -sd))
    a = np.zeros_like(m)
    for r, k in ((1.6, 0.42), (6, 0.22), (15, 0.13)):
        a = 1 - (1 - a) * (1 - np.clip(cv2.GaussianBlur(m, (0, 0), r * v.ss) * k * halo, 0, 1))
    t = v.blank()
    t[..., :3] = 1
    t[..., 3] = 1 - (1 - a) * (1 - core)
    return f.art(key, finish(t, tonemap=False), v)


def cap(f, key, r=7.0, hole=2.6):
    v = BIG.sub(-r * 2, -r * 2, r * 2, r * 2)
    return art(f, key, v, shadow(v, circle(v.x, v.y, r), 0.8, 1.6, 1.6, 0.5),
               metal(v, circle(v.x, v.y, r), 'white', r * 0.45, 0.62, 'round'),
               metal(v, circle(v.x, v.y, hole), 'white', hole * 0.45, -0.5, 'round', gain=0.8))


def sweep(spr, dx=0, dy=0, **k):
    """A seconds hand the watch moves by itself, as smooth as its screen allows."""
    return tag('AnalogClock', a(x=dx, y=dy, width=480, height=480), tag(
        'SecondHand', a(resource=spr['res'], x=spr['x'], y=spr['y'], width=spr['w'], height=spr['h'],
                        pivotX=round((240 - spr['x']) / spr['w'], 4), pivotY=round((240 - spr['y']) / spr['h'], 4), **k),
        '<Sweep frequency="SYNC_TO_DEVICE"/>'))


def window(v, sd, floor='#0c0d10', w=3.0, tint='white', deep=0.75):
    """A framed opening cut into the dial: bright bevel outside, dark well inside, shadow under its top edge."""
    t = v.blank()
    over(t, shadow(v, sd - w, 0.6, 1.4, 1.8, 0.45))
    over(t, metal(v, cut(sd - w, sd), tint, h=-np.abs(sd - w * 0.5) * 0.85 + w, gain=1.0))
    over(t, fill(v, sd, floor))
    m = v.aa(sd)
    lip = cv2.GaussianBlur(1 - m, (0, 0), 2.2 * v.ss)
    lip = cv2.warpAffine(lip, np.float32([[1, 0, 1.2 * v.ss], [0, 1, 2.6 * v.ss]]), (v.shape[1], v.shape[0]))
    s = v.blank()
    s[..., 3] = np.clip(lip * deep, 0, 1) * m
    return over(t, s)


fade = lambda d=0.8, s=0.0: ambient('alpha', 0, d, s, 'EASE_IN_OUT')
awake = lambda d=0.8, s=0.0, v=255: ambient('alpha', v, d, s, 'EASE_IN_OUT')  # for groups with alpha=0 that appear in ambient


# ---------- light for parts that turn ----------
def relit(f, key, cv, h, sd, body=0.20, spec=1.5, sharp=7.0, tilt=0.66, blur=0.5, extra=None):
    """A part the lamp keeps finding while it turns.

    The body is drawn in plain shade. Four more sprites hold only the highlights a lamp makes from four sides.
    turning() adds them in the right mix for the angle of the moment, so the shine stays put while the metal moves.
    """
    h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), blur * cv.ss)
    nx, ny, nz = normals(h, cv.ss)
    rx, ry, rz = reflect(nx, ny, nz)
    m = cv.aa(sd)
    base = lumi(cv, body * (0.55 + 0.45 * nz) + 0.05, a=m)
    if extra is not None:
        over(base, extra)
    out = {'base': art(f, key, cv, base), 'lights': []}
    for i in range(4):
        p = math.radians(i * 90)
        hit = np.clip(rx * math.sin(p) * tilt - ry * math.cos(p) * tilt + rz * math.sqrt(1 - tilt * tilt), 0, 1) ** sharp
        out['lights'].append(art(f, f'{key}_l{i}', cv, lumi(cv, np.ones(cv.shape, np.float32), a=np.clip(hit * spec, 0, 1) * m), tone=False))
    return out


LAMP = -36  # where the lamp stands, clockwise from twelve


def turning(name, deg, part, cx=0, cy=0, tint=None, *top, move=None, light=transform):
    """Place a relit part (drawn round the origin) at cx, cy and turn it by the expression deg (or by move)."""
    kids = [sprite(part['base'], tintColor=tint)]
    for i, s in enumerate(part['lights']):
        kids.append(sprite(s, light('alpha', f'clamp(255 * cos(rad({deg} + {i * 90 - LAMP} - {TILT} * 1.2)), 0, 255)'), tintColor=tint, blendMode='PLUS'))
    return group(name, move or transform('angle', deg), *kids, *top, x=cx, y=cy, pivotX=0.5, pivotY=0.5)


def sd_mask(m, ss):
    """Turn a drawn mask (letters, icons) into a distance field, so it can be bevelled like metal."""
    b = (m > 0.5).astype(np.uint8)
    d = cv2.distanceTransform(1 - b, cv2.DIST_L2, 5) - cv2.distanceTransform(b, cv2.DIST_L2, 5)
    return (d / ss).astype(np.float32)


def perlage(cv, pitch=9.0, seed=2):
    """Overlapping polished spots, the classic floor of a fine movement. Returns brightness."""
    out = np.full(cv.shape, 0.10, np.float32)
    x0, x1, y0, y1 = cv.x.min(), cv.x.max(), cv.y.min(), cv.y.max()
    j = 0
    yy = y0
    while yy < y1 + pitch:
        xx = x0 + (pitch / 2 if j % 2 else 0)
        while xx < x1 + pitch:
            dx, dy = cv.x - xx, cv.y - yy
            d = np.hypot(dx, dy)
            inside = d < pitch * 0.66
            th = np.arctan2(dx, -dy)
            g = 0.16 + 0.26 * np.cos(2 * (th + 0.65)) ** 2 * (0.6 + 0.4 * np.cos(d * 5.2)) + 0.05 * (d / pitch)
            out = np.where(inside, g, out)
            xx += pitch
        yy += pitch * 0.72
        j += 1
    return out


def gear(x, y, r, teeth, depth):
    """Outline of a wheel with rounded teeth."""
    th = np.arctan2(x, -y)
    return np.hypot(x, y) - (r + depth * 0.5 * np.clip(np.cos(th * teeth) * 1.8, -1, 1))


def jewel(cv, r, cx=0, cy=0, tint='#ff1f4b', setting='gold'):
    """A ruby in a polished gold cup."""
    t = cv.blank()
    c = circle(cv.x, cv.y, r, cx, cy)
    over(t, metal(cv, c - r * 0.42, setting, r * 0.42, 0.9, 'round', gain=1.05))
    g = cv.blank()
    dx, dy = (cv.x - cx) / r, (cv.y - cy) / r
    lum = 0.30 + 0.55 * smooth(0.9, -0.9, -(dx + dy) * 0.6) + 1.3 * np.exp(-((dx + 0.35) ** 2 + (dy + 0.42) ** 2) / 0.05)
    g[..., :3] = lin(hexrgb(tint)) * lum[..., None] + (np.exp(-((dx + 0.35) ** 2 + (dy + 0.42) ** 2) / 0.02) * 0.8)[..., None]
    g[..., 3] = cv.aa(c)
    over(t, g)
    over(t, fill(cv, circle(cv.x, cv.y, r * 0.26, cx, cy), '#14060a'))
    return t


def leaf(L, W, tail, waist=0.42):
    """Half-width profile of a leaf-shaped hand as a polygon."""
    ys = np.linspace(0, 1, 40)
    w = W / 2 * np.sin(np.pi * ys ** 0.72) ** 0.9 * 0.86 + 0.9
    right = [(float(k), float(-L * (1 - t) - 0)) for k, t in zip(w, ys)]
    pts = [(0.0, -L - 3)] + right + [(1.8, 2.0), (2.4, tail)]
    return pts + [(-x, y) for x, y in reversed(pts[1:])]
