"""ads.words: the type of the ads. Every letter has its own place and its own light, so a line can breathe in."""
import math, os
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = {'head': 'forge/fonts/bodonimoda_400.ttf', 'bold': 'forge/fonts/bodonimoda_600.ttf', 'text': 'forge/fonts/outfit_300.ttf', 'strong': 'forge/fonts/outfit_600.ttf',
         'mark': 'tools/fonts/marcellus_regular.ttf'}
IVORY, GOLD, INK = (245, 237, 224), (212, 176, 124), (38, 31, 25)
S = 4      # letters are placed on a grid four times finer than the picture


def path(k):
    p = os.path.join(H, FONTS[k])
    return p if os.path.exists(p) else os.path.join(os.environ.get('FACES', ''), FONTS[k])


@lru_cache(None)
def font(k, size):
    return ImageFont.truetype(path(k), int(round(size * S)))


@lru_cache(None)
def glyph(k, size, ch):
    f = font(k, size)
    a, d = f.getmetrics()
    w = int(f.getlength(ch)) + 2 * int(size * S * .4)
    im = Image.new('L', (w, a + d))
    ImageDraw.Draw(im).text((int(size * S * .4), 0), ch, 255, font=f)
    return np.asarray(im, np.float32) / 255


def places(text, k, size, track):
    f = font(k, size)
    x = [f.getlength(text[:i + 1]) - f.getlength(text[i]) + i * track * size * S for i in range(len(text))]
    return x, x[-1] + f.getlength(text[-1])


def width(text, k, size, track=0.0):
    return places(text, k, size, track)[1] / S


def line(img, text, x, y, k='head', size=100, track=0.0, color=IVORY, align='c', alpha=1.0, light=None, rise=None):
    """Writes on a float picture (0..255). x, y = the point on the base line. light(i, n) and rise(i, n): strength and drop of letter i."""
    if alpha <= 0:
        return
    P, W = places(text, k, size, track)
    a, d = font(k, size).getmetrics()
    x0 = x * S - (W / 2 if align == 'c' else W if align == 'r' else 0)
    pad = int(size * S * .4)
    ix, iy = int(math.floor((x0 - pad) / S)), int(math.floor((y * S - a) / S)) - 24
    w, h = int(W + 2 * pad) // S + 4, (a + d) // S + 50
    m = np.zeros((h * S, w * S), np.float32)
    n = len(text)
    for i, ch in enumerate(text):
        g, q = glyph(k, size, ch), 1.0 if light is None else light(i, n)
        if ch == ' ' or q <= 0:
            continue
        gx = int(round(x0 + P[i] - pad - ix * S))
        gy = int(round(y * S - a - iy * S + (rise(i, n) * S if rise else 0)))
        gx = max(0, gx)
        t = m[gy:gy + g.shape[0], gx:gx + g.shape[1]]
        np.maximum(t, g[:t.shape[0], :t.shape[1]] * q, out=t)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
    y0, y1, a0, a1 = max(0, iy), min(img.shape[0], iy + h), max(0, ix), min(img.shape[1], ix + w)
    m = (m[y0 - iy:y1 - iy, a0 - ix:a1 - ix] * alpha)[..., None]
    img[y0:y1, a0:a1] = img[y0:y1, a0:a1] * (1 - m) + np.array(color, np.float32) * m


def shade(img, y0, y1, k):
    """A soft dark veil from the edge y0 to nothing at y1."""
    h = img.shape[0]
    v = np.clip((np.arange(h, dtype=np.float32) - y1) / (y0 - y1), 0, 1)
    v = v * v * (3 - 2 * v)
    img *= (1 - k * v)[:, None, None]


def bloom(img, k=0.16, size=1080):
    """Bright metal and lamps glow a little into the lens."""
    s = cv2.resize(img, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    s = np.clip(s - 150, 0, None)
    g = cv2.GaussianBlur(s, (0, 0), size / 4 * .012) * .6 + cv2.GaussianBlur(s, (0, 0), size / 4 * .045) * .4
    g = cv2.resize(g, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR) * k
    return 255 - (255 - np.clip(img, 0, 255)) * (1 - g / 255)


_R = np.random.default_rng(7).normal(0, 1, (2200, 2200)).astype(np.float32)
_R = cv2.GaussianBlur(_R, (0, 0), .6); _R /= _R.std()


def grain(img, seed, k=2.1):
    r = np.random.default_rng(seed)
    a, b = r.integers(0, 2200 - img.shape[0] + 1), r.integers(0, 2200 - img.shape[1] + 1)
    lum = img.mean(2)
    return img + (_R[a:a + img.shape[0], b:b + img.shape[1]] * k * (0.55 + 0.45 * np.clip(lum / 90, 0, 1)))[..., None]
