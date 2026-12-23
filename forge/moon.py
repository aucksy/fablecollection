"""forge.moon: a small world with seas and craters, lit by the sun for each day of its month. Slow to make, so it is cached."""
import os

from parts import *

rng = np.random.default_rng(42)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache')


def moon_maps(n):
    """Height and colour of the near side, on a unit disc. Seas sit where the real ones sit."""
    a_ = (np.arange(n, dtype=np.float32) + 0.5) / n * 2 - 1
    x, y = np.meshgrid(a_, a_)
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    mv = Canvas(2.0, n / 2.0)
    warp = [lum_noise(mv, 0.30, s_, 6) for s_ in (5, 6)]
    wx, wy = x + 0.052 * warp[0], y + 0.052 * warp[1]
    sea = np.zeros_like(x)
    for cx, cy, rx, ry, k in [(-.25, -.53, .29, .27, 1), (.27, -.45, .19, .17, 1), (.46, -.14, .23, .19, 1), (.80, -.29, .085, .12, 1), (.72, .10, .12, .18, .9),
                              (.52, .27, .09, .10, .85), (-.25, .36, .20, .15, .85), (-.58, .41, .10, .11, .95), (-.70, -.32, .20, .30, .9), (-.64, .02, .20, .22, .8),
                              (-.38, .14, .16, .13, .8), (0, -.82, .34, .045, .7), (.06, -.23, .09, .07, .75), (-.48, -.20, .20, .16, .75), (.31, -.27, .12, .10, .8)]:
        d = np.hypot((wx - cx) / rx, (wy - cy) / ry)
        sea = 1 - (1 - sea) * (1 - k * smooth(1.30, 0.62, d))
    fine, mid = lum_noise(mv, 0.05, 9, 5), lum_noise(mv, 0.16, 15, 5)
    sea = np.clip(sea * (1 + 0.16 * mid), 0, 1)
    alb = 0.77 + 0.055 * fine + 0.035 * mid - sea * (0.35 + 0.03 * fine)
    h = (1 - 0.75 * sea) * 0.0045 * lum_noise(mv, 0.06, 11, 5)
    cr = [(-.14, .69, .040, 1), (-.33, -.17, .046, 1), (-.60, -.14, .022, 1), (-.67, -.40, .020, 1), (.86, .15, .05, .3), (-.05, -.11, .05, .1), (.02, .22, .055, .1),
          (-.03, .15, .045, .1), (.33, .37, .04, .1), (-.12, .84, .05, .1), (.18, .60, .04, .1), (-.42, .72, .05, .1)]
    for _ in range(900):  # small craters, crowded in the southern highlands
        t_, q_ = rng.uniform(0, 2 * np.pi), math.sqrt(rng.uniform(0, 0.97))
        px, py = q_ * math.cos(t_), q_ * math.sin(t_)
        if sea[int((py + 1) / 2 * (n - 1)), int((px + 1) / 2 * (n - 1))] > 0.4 and rng.random() < 0.85:
            continue
        if py < 0 and rng.random() < 0.35:
            continue
        cr.append((px, py, 0.005 + 0.024 * rng.random() ** 4.0, 0.10))
    rays = np.zeros_like(x)
    for px, py, r_, bright in cr:
        fz = max(0.25, math.sqrt(max(0.0, 1 - px * px - py * py)))  # craters flatten towards the limb
        ang = math.atan2(py, px)
        half = r_ * 3.2
        i0, i1 = [int(np.clip((v + 1) / 2 * n, 0, n)) for v in (px - half, px + half)]
        j0, j1 = [int(np.clip((v + 1) / 2 * n, 0, n)) for v in (py - half, py + half)]
        if i1 <= i0 or j1 <= j0:
            continue
        s_ = (slice(j0, j1), slice(i0, i1))
        u = ((x[s_] - px) * math.cos(ang) + (y[s_] - py) * math.sin(ang)) / fz
        w = -(x[s_] - px) * math.sin(ang) + (y[s_] - py) * math.cos(ang)
        d = np.hypot(u, w) / r_
        h[s_] += r_ * (0.30 if r_ > 0.02 else 0.22) * (np.exp(-((d - 1) / 0.22) ** 2) * 0.55 - np.exp(-(d / 0.72) ** 4) * 0.75)
        alb[s_] += bright * 0.16 * np.exp(-(d / 1.3) ** 2)
        if bright == 1:
            dx, dy = x - px, y - py
            dd, tt = np.hypot(dx, dy), np.arctan2(dy, dx)
            k = np.random.default_rng(int(abs(px) * 1e4)).uniform(0, 6.28, 5)
            streak = np.clip(sum(np.cos(tt * m + k[i]) for i, m in enumerate((5, 9, 13, 17, 23))) / 2.4, 0, 1) ** 1.6
            reach = 0.62 if py > 0.6 else 0.20
            rays = np.maximum(rays, (streak * 0.6 + 0.12) * np.exp(-dd / (reach * 0.55)) * (r_ / 0.044))
    alb = np.clip(alb + 0.26 * rays, 0.15, 1.05)
    tint = np.stack([1.0 + 0.02 * (1 - sea), 0.975 + 0 * sea, 0.93 + 0.055 * sea], -1)
    return x, y, z, h, alb, tint


def moons(size, n=660):
    """30 pictures (PIL), one for each day of the moon's age, size pixels wide."""
    from PIL import Image
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f'moon_{n}.npz')
    if not os.path.exists(p):
        mx, my, mz, mh, malb, mtint = moon_maps(n)
        np.savez_compressed(p, mx=mx, my=my, mz=mz, mh=mh, malb=malb, mtint=mtint)
    q = np.load(p)
    mx, my, mz, mh, malb, mtint = (q[k].astype(np.float32) for k in ('mx', 'my', 'mz', 'mh', 'malb', 'mtint'))
    gy, gx = np.gradient(cv2.GaussianBlur(mh, (0, 0), 0.8), 2 / n)
    mn = np.stack([mx - gx, my - gy, mz], -1)
    mn /= np.linalg.norm(mn, axis=-1, keepdims=True) + 1e-6
    disc = np.clip((1 - np.hypot(mx, my)) * n / 2, 0, 1)
    out = []
    for i in range(30):
        a_ = 2 * math.pi * (i + 0.5) / 29.53
        L = np.array([math.sin(a_), 0, -math.cos(a_)], np.float32)
        nl = np.clip(mn @ L, 0, None)
        smoothnl = np.clip(mx * L[0] + mz * L[2], 0, None)
        lit = nl / (nl + np.clip(mz, 0.05, 1) + 1e-4) * 2 * smooth(0, 0.09, smoothnl)
        earth = 0.020 + 0.022 * max(0.0, math.cos(a_))
        rgb = malb[..., None] * mtint * (0.80 * lit[..., None]) + malb[..., None] * earth * np.array([0.72, 0.88, 1.15], np.float32) * (0.5 + 0.5 * mz[..., None])
        out.append(finish(np.dstack([rgb * 1.02, disc]).astype(np.float32), (size, size)))
    return out


def tonight(sprites, age='[MOON_PHASE_POSITION]', **kw):
    """Tonight's picture: a tree of questions, five deep, so the watch never asks thirty."""
    def pick(lo, hi):
        if hi - lo == 1:
            return sprite(sprites[lo], **kw)
        mid = (lo + hi) // 2
        return cond(f'{age} &lt; {mid}', pick(lo, mid), pick(mid, hi), f'd{lo}_{hi}')
    return pick(0, 30)
