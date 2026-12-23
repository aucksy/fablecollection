"""forge.light: a tiny physically-minded shading engine for watch parts.

Everything is drawn in dial units: 480 wide, origin at the centre, +x right, +y down.
Shapes are signed distance fields (negative inside). A part becomes real by:
  shape -> height (bevel profile) -> normals -> reflections of one studio light rig -> tint.
Because every part sees the SAME rig, a whole dial looks photographed in one room.
"""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIZE = 480
SS = 3


class Canvas:
    """Coordinate grids for a square tile of `size` dial units centred on (cx, cy)."""

    def __init__(self, size=SIZE, ss=SS, cx=0.0, cy=0.0):
        self.size, self.ss = size, ss
        self.n = n = int(round(size * ss))
        a = (np.arange(n, dtype=np.float32) + 0.5) / ss - size / 2
        self.x, self.y = np.meshgrid(a + cx, a + cy)
        self.sl = (slice(0, n), slice(0, n))

    @property
    def r(self):
        return np.hypot(self.x, self.y)

    @property
    def th(self):  # clockwise from 12 o'clock
        return np.arctan2(self.x, -self.y)

    @property
    def shape(self):
        return self.x.shape

    def sub(self, x0, y0, x1, y1):
        """A window on part of this canvas: same pixels, far less work."""
        v = object.__new__(Canvas)
        ox, oy = self.x[0, 0] - 0.5 / self.ss, self.y[0, 0] - 0.5 / self.ss
        H, W = self.shape
        a, b = max(0, int((x0 - ox) * self.ss)), min(W, int((x1 - ox) * self.ss) + 1)
        c, d = max(0, int((y0 - oy) * self.ss)), min(H, int((y1 - oy) * self.ss) + 1)
        v.size, v.ss, v.n = self.size, self.ss, max(b - a, d - c)
        v.x, v.y = self.x[c:d, a:b], self.y[c:d, a:b]
        v.sl = (slice(c, d), slice(a, b))
        return v

    def zoom(self, k):
        """The same tile with every unit k times bigger, so a part can be drawn once and used at any size."""
        v = object.__new__(Canvas)
        v.size, v.ss, v.n, v.sl = self.size, self.ss * k, self.n, self.sl
        v.x, v.y = self.x / k, self.y / k
        v.origin = (self.x[0, 0] - 0.5 / self.ss, self.y[0, 0] - 0.5 / self.ss)
        return v

    def around(self, deg, r, half):
        """Window centred on polar position (deg clockwise from 12, radius r)."""
        a = math.radians(deg)
        cx, cy = r * math.sin(a), -r * math.cos(a)
        return self.sub(cx - half, cy - half, cx + half, cy + half)

    def blank(self):
        return np.zeros(self.shape + (4,), np.float32)

    def aa(self, sd, soft=0.0):
        """Coverage of a distance field, anti-aliased over one hi-res pixel."""
        w = max(1.0 / self.ss, soft)
        return np.clip(0.5 - sd / w, 0, 1).astype(np.float32)


# ---------- shapes ----------

def rot(x, y, deg):
    """Coordinates in a frame turned clockwise by deg."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return x * c + y * s, -x * s + y * c


def circle(x, y, r, cx=0, cy=0):
    return np.hypot(x - cx, y - cy) - r


def ring(x, y, r, w, cx=0, cy=0):
    return np.abs(np.hypot(x - cx, y - cy) - r) - w / 2


def box(x, y, w, h, cx=0, cy=0, rad=0):
    dx, dy = np.abs(x - cx) - w / 2 + rad, np.abs(y - cy) - h / 2 + rad
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - rad


def capsule(x, y, x1, y1, x2, y2, r):
    bx, by = x2 - x1, y2 - y1
    t = np.clip(((x - x1) * bx + (y - y1) * by) / (bx * bx + by * by + 1e-9), 0, 1)
    return np.hypot(x - x1 - t * bx, y - y1 - t * by) - r


def poly(x, y, pts):
    d = np.full(x.shape, 1e9, np.float32)
    sign = np.ones(x.shape, np.float32)
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i - 1]
        ex, ey = bx - ax, by - ay
        wx, wy = x - ax, y - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
        d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = y >= ay, y < by, ex * wy > ey * wx
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
        sign = np.where(flip, -sign, sign)
    return sign * np.sqrt(d)


def union(*a):
    return np.minimum.reduce(a)


def cut(a, b):
    return np.maximum(a, -b)


def smooth(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ---------- light ----------

def env(rx, ry, rz, polish=1.0):
    """What a mirror sees in our studio: a big soft key top-left, a strip right, a dark floor."""
    key = smooth(0.25, 0.92, rx * -0.50 + ry * -0.68 + rz * 0.54)
    strip = np.exp(-((rx - 0.72) / 0.16) ** 2) * smooth(-0.8, 0.1, -ry + 0.2) * 0.55
    rim = np.exp(-((ry - 0.80) / 0.13) ** 2) * 0.28
    sky = 0.16 + 0.30 * smooth(0.9, -0.9, ry)
    dark = 0.55 * np.exp(-((ry - 0.18) / 0.16) ** 2) * np.exp(-((rx + 0.05) / 0.9) ** 2)
    lum = sky + 1.05 * key + strip + rim - dark * polish * 0.5
    return np.clip(lum, 0.02, 1.7)


def normals(h, ss):
    gy, gx = np.gradient(h)
    nx, ny = -gx * ss, -gy * ss
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + 1)
    return nx * inv, ny * inv, inv


def reflect(nx, ny, nz):
    return 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1


def bevel(sd, width, slope=1.0, kind='flat'):
    """Height above the dial. flat = chamfer with a flat top, round = pillow, ridge = roof."""
    d = np.clip(-sd, 0, None)
    if kind == 'flat':
        return np.minimum(d, width) * slope
    if kind == 'round':
        t = np.clip(d / width, 0, 1)
        return np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * width * slope
    return d * slope


def hexrgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def lin(c):
    return np.power(np.clip(c, 0, None), 2.2)


def srgb(c):
    return np.power(np.clip(c, 0, 1), 1 / 2.2)


def tone(c):
    """Soft shoulder, so highlights roll off like film and never clip hard."""
    return 1.0 - np.exp(-c * 1.28)


METALS = {  # linear-ish specular tints
    'steel': (0.80, 0.82, 0.85), 'gold': (1.00, 0.74, 0.40), 'rose': (0.98, 0.67, 0.54),
    'champagne': (0.98, 0.84, 0.62), 'gunmetal': (0.34, 0.36, 0.40), 'white': (0.95, 0.95, 0.96),
    'bronze': (0.78, 0.52, 0.30), 'blued': (0.10, 0.22, 0.62),
}


def metal(cv, sd, tint='steel', width=3.0, slope=1.0, kind='flat', brush=None, h=None, gain=1.0, seed=1):
    """A lit metal part as premultiplied-free RGBA (linear RGB, 0..1 alpha)."""
    if h is None:
        h = bevel(sd, width, slope, kind)
    h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 0.45 * cv.ss)
    nx, ny, nz = normals(h, cv.ss)
    if brush is not None:  # brushed metal: jitter the normal across the grain
        ang, amount = brush
        g = grain_dir(cv, ang, seed)
        a = math.radians(ang + 90)
        nx = nx + g * amount * math.cos(a)
        ny = ny + g * amount * math.sin(a)
        k = 1 / np.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = nx * k, ny * k, nz * k
    lum = env(*reflect(nx, ny, nz)) * gain
    t = np.array(METALS[tint] if isinstance(tint, str) and tint in METALS else lin(hexrgb(tint)), np.float32)
    out = cv.blank()
    out[..., :3] = lum[..., None] * t * (0.86 + 0.14 * lum[..., None])
    out[..., 3] = cv.aa(sd)
    return out


def grain_dir(cv, deg, seed=1, length=160):
    """Unit-variance streaks along a direction."""
    rng = np.random.default_rng(seed)
    u, _ = rot(cv.x, cv.y, deg + 90)
    line = rng.normal(size=4096).astype(np.float32)
    line = cv2.GaussianBlur(line.reshape(1, -1), (0, 0), 1.0).ravel()
    line /= line.std() + 1e-6
    idx = ((u - u.min()) * cv.ss * 0.9).astype(np.int32) % 4096
    g = line[idx]
    fine = cv2.GaussianBlur(rng.normal(size=cv.shape).astype(np.float32), (0, 0), 1.1)
    return 0.8 * g + 0.2 * fine / (fine.std() + 1e-6)


def sunray(cv, cx=0.0, cy=0.0, lights=((-38, 1.0), (142, 0.85), (64, 0.28)), sharp=9.0, grain=0.16, seed=3):
    """Radially brushed dial: light gathers in opposite wedges, broken by fine streaks."""
    x, y = cv.x - cx, cv.y - cy
    th = np.arctan2(x, -y)
    rng = np.random.default_rng(seed)
    m = 7200
    s = rng.normal(size=m).astype(np.float32)
    s1 = np.convolve(np.r_[s, s[:9]], np.ones(3) / 3, 'same')[:m]
    s2 = np.convolve(np.r_[s, s[:99]], np.ones(31) / 31, 'same')[:m]
    s = s1 / s1.std() * 0.7 + s2 / s2.std() * 0.5
    streak = s[((th / (2 * np.pi) + 0.5) * (m - 1)).astype(np.int32)]
    out = np.zeros_like(x)
    for deg, amp in lights:
        d = np.cos(th - math.radians(deg) + streak * 0.012)
        out += amp * np.power(np.clip(d, 0, 1), sharp)
    r = np.hypot(x, y)
    fade = smooth(2, 60, r) * 0.35 + 0.65
    return out * (1 + grain * streak * smooth(4, 40, r)) * fade, streak


def lum_noise(cv, scale, seed, octaves=4):
    rng = np.random.default_rng(seed)
    H, W = cv.shape
    out = np.zeros((H, W), np.float32)
    amp = 1.0
    for _ in range(octaves):
        kh, kw = max(4, int(H / cv.ss / scale) + 3), max(4, int(W / cv.ss / scale) + 3)
        out += amp * cv2.resize(rng.normal(size=(kh, kw)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        amp *= 0.5
        scale = max(0.6, scale / 2)
    return out / (out.std() + 1e-6)


# ---------- compositing (linear light) ----------

def over(dst, src, alpha=1.0):
    a = src[..., 3:4] * alpha
    da = dst[..., 3:4]
    oa = a + da * (1 - a)
    dst[..., :3] = np.where(oa > 1e-6, (src[..., :3] * a + dst[..., :3] * da * (1 - a)) / np.maximum(oa, 1e-6), 0)
    dst[..., 3:4] = oa
    return dst


def fill(cv, sd, color, alpha=1.0, soft=0.0):
    out = cv.blank()
    out[..., :3] = lin(hexrgb(color)) if isinstance(color, str) else color
    out[..., 3] = cv.aa(sd, soft) * alpha
    return out


def shadow(cv, sd, dx=1.6, dy=3.4, blur=3.2, strength=0.65, grow=0.0):
    """Cast shadow plus a tight contact shadow: this is what makes a part sit ON the dial."""
    m = cv.aa(sd - grow)
    soft = cv2.GaussianBlur(m, (0, 0), blur * cv.ss)
    M = np.float32([[1, 0, dx * cv.ss], [0, 1, dy * cv.ss]])
    soft = cv2.warpAffine(soft, M, (cv.shape[1], cv.shape[0]))
    near = cv2.GaussianBlur(m, (0, 0), 0.9 * cv.ss)
    out = cv.blank()
    out[..., 3] = np.clip(1 - (1 - soft * strength) * (1 - near * strength * 0.55), 0, 1)
    return out


def glow(cv, mask, color, radii=((2, 0.55), (7, 0.35), (18, 0.22)), power=1.0):
    """Light bleeding from a lit shape: additive-looking halo as RGBA."""
    a = np.zeros_like(mask)
    for r, w in radii:
        a = 1 - (1 - a) * (1 - np.clip(cv2.GaussianBlur(mask, (0, 0), r * cv.ss) * w * power, 0, 1))
    out = cv.blank()
    out[..., :3] = lin(hexrgb(color))
    out[..., 3] = a
    return out


def inscribe(cv, s, font, size, cx, cy, tracking=0.0, angle=0.0, anchor='m'):
    """Text as a coverage mask (0..1) with real letter spacing. cy is the middle of the capitals."""
    H, W = cv.shape
    f = ImageFont.truetype(font, int(round(size * cv.ss)))
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    widths = [f.getlength(c) + tracking * cv.ss for c in s]
    total = sum(widths) - tracking * cv.ss
    top, bot = f.getbbox('H', anchor='ls')[1], 0
    ox, oy = (cx - cv.x[0, 0]) * cv.ss + 0.5, (cy - cv.y[0, 0]) * cv.ss + 0.5
    x = {'m': ox - total / 2, 'l': ox, 'r': ox - total}[anchor]
    for c, w in zip(s, widths):
        d.text((x, oy - (top + bot) / 2), c, font=f, fill=255, anchor='ls')
        x += w
    if angle:
        im = im.rotate(-angle, center=(ox, oy), resample=Image.BICUBIC)
    return np.asarray(im, np.float32) / 255


def mask_fill(cv, m, color, alpha=1.0):
    out = cv.blank()
    out[..., :3] = lin(hexrgb(color)) if isinstance(color, str) else color
    out[..., 3] = m * alpha
    return out


def finish(img, size=None, tonemap=True):
    """Linear float RGBA -> 8-bit PIL image at final size (w, h), with gentle dither against banding."""
    rgb = tone(img[..., :3]) if tonemap else img[..., :3]
    a = np.clip(img[..., 3], 0, 1)
    pm = np.dstack([rgb * a[..., None], a]).astype(np.float32)
    H, W = img.shape[:2]
    if size is None:
        size = (int(round(W / SS)), int(round(H / SS)))
    if size != (W, H):
        pm = cv2.resize(pm, size, interpolation=cv2.INTER_AREA)
    a = pm[..., 3:4]
    rgb = np.where(a > 1e-5, pm[..., :3] / np.maximum(a, 1e-5), 0)
    out = np.dstack([srgb(rgb), a]) * 255
    rng = np.random.default_rng(7)
    out[..., :3] += rng.uniform(-0.5, 0.5, out.shape[:2] + (1,))
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), 'RGBA')
