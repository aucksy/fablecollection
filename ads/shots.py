"""ads.shots: what stands where, frame by frame. Read by dials.py (draws the dials) and by watch.py (Blender).
Units: the dial has radius 1. The camera looks down -Z, 12 o'clock is +Y."""
import math

FPS = 30


def ease(a, b, k):
    k = min(1, max(0, k))
    k = k * k * k * (k * (6 * k - 15) + 10)
    return a + (b - a) * k


def lerp(a, b, k):
    k = min(1, max(0, k))
    return a + (b - a) * k


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def hexc(h):  # sRGB hex to linear
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v)


GRAPHITE = dict(color=(0.36, 0.35, 0.335), rough=0.10, side=0.24)
STEEL = dict(color=(0.62, 0.605, 0.59), rough=0.07, side=0.22)
GOLD = dict(color=(0.86, 0.62, 0.40), rough=0.08, side=0.22)
NIGHT, TAN, CREAM, NAVY = (0.030, 0.028, 0.027), (0.23, 0.092, 0.038), (0.55, 0.48, 0.40), (0.016, 0.026, 0.055)


def clock(h, m, s):
    s = max(0.0, s)
    t = (h * 3600 + m * 60 + s) % 86400
    return '%02d:%02d:%07.4f' % (t // 3600, t % 3600 // 60, min(t % 60, 59.9999))


def base(**kw):
    st = dict(dial=dict(face='Soleil', time='10:08:30', tilt=0, conf={}), size=1080,
              cam=dict(az=0, el=6, dist=8.0, lens=85, at=(0, 0, -0.05), focus=(0, 0, 0), blur=0.05, shift=(0, 0), roll=0),
              case=STEEL, strap=NIGHT, set='dark', halo=(hexc('#1c2a44'), 1.0), glow=1.0,
              # soft boxes: place, turned to, size, colour, strength
              key=((-4.5, 2.2, 3.4), (0, 0, 0), (2.0, 7.0), (1.0, 0.95, 0.88), 4.6),
              rim=((4.6, 0.6, 1.9), (0, 0, -0.1), (1.6, 6.0), (0.86, 0.93, 1.0), 4.6),
              top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), 3.6),
              low=((0.6, -5.0, 2.5), (0, -0.5, -0.1), (6.5, 1.8), (1.0, 0.96, 0.92), 2.2))
    for k, v in kw.items():
        st[k] = {**st[k], **v} if isinstance(v, dict) and isinstance(st.get(k), dict) else v
    return st


def low(end):
    return ((0.6, -5.0, 2.5), (0, -0.5, -0.1), (6.5, 1.8), (1.0, 0.96, 0.92), lerp(2.2, 0.3, end))


# ---------- A: one watch, sixty-four faces. The face changes on the beat (120 a minute). ----------
A = [(0.0, 'Soleil', {}, '#1d3f78'), (1.0, 'Swirl', {}, '#5a3350'), (2.0, 'Tourbillon', {}, '#27356e'), (3.0, 'Serpent', {}, '#0f5a48'),
     (4.0, 'Kintsugi', {}, '#5d7468'), (5.0, 'Zip', {}, '#6b1a4e'), (6.0, 'Abyss', {}, '#0f5560'), (6.5, 'Weave', {}, '#5a3a5c'),
     (7.0, 'Ribbon', {}, '#5c4326'), (7.5, 'Loop', {}, '#2a3a78'), (8.0, 'Raven', {}, '#2a2468'), (8.5, 'Garden', {}, '#2c4a1e'), (9.0, 'Selene', {}, '#1b2c66')]


def atelier(f):
    t = f / FPS
    i = max(k for k, a in enumerate(A) if a[0] <= t + 1e-6)
    at, face, conf, col = A[i]
    col = hexc(col)
    iris = {}
    if i:
        col = mix(hexc(A[i - 1][3]), col, (t - at) / 0.35)
        n = round((t - at) * FPS)
        if n < 6:
            iris = {'from': [A[i - 1][1], A[i - 1][2]], 'open': (n + 1) / 7}
    az = lerp(-30, 26, t / 11.6) if t < 11.6 else 26 - 0.0
    az = ease(-30, 22, (t + 1.6) / 14.5)
    end = ease(0, 1, (t - 10.6) / 1.4)
    sweep = lerp(-1, 1, t / 11)
    return base(dial=dict(face=face, conf=conf, time=clock(10, 8, 24 + math.floor(t * 15) / 15), tilt=-az * 1.2, ambient=False, **iris),
                cam=dict(az=az, el=ease(13, 5, t / 11), dist=ease(7.9, 7.0, t / 11), shift=(0, 0.06), blur=0.05),
                case=GRAPHITE, halo=(col, lerp(1.0, 0.25, end)), glow=lerp(1.0, 0.0, end),
                key=((-4.4 + sweep * 1.6, 2.4 - sweep, 3.6), (0, 0, 0), (1.9, 7.0), (1.0, 0.95, 0.88), lerp(4.8, 1.6, end)),
                rim=((4.5, 0.8 + sweep * 1.4, 1.8), (0, 0, -0.1), (1.5, 6.0), (0.86, 0.93, 1.0), lerp(4.8, 4.0, end)),
                top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.5, 0.6, end)), low=low(end))


def curve(t, pts):
    """A smooth line through points that never goes back."""
    X, Y = zip(*pts)
    if t <= X[0]:
        return Y[0]
    if t >= X[-1]:
        return Y[-1]
    d = [(b - a) / (q - p) for p, q, a, b in zip(X, X[1:], Y, Y[1:])]
    m = [d[0] * 0.5] + [2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1] * 0.4]
    i = max(k for k in range(len(X) - 1) if X[k] <= t)
    h, u = X[i + 1] - X[i], (t - X[i]) / (X[i + 1] - X[i])
    return ((1 + 2 * u) * (1 - u) ** 2 * Y[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * Y[i + 1] + u * u * (u - 1) * h * m[i + 1])


DAY = [(0, 4.9), (2.4, 6.6), (4.2, 9.5), (5.6, 14.5), (6.8, 17.6), (9.0, 20.2), (11.4, 23.2)]


# ---------- B: Horizon. A whole day in eleven seconds. ----------
def day(f):
    t = f / FPS
    h = curve(t, DAY)
    end = ease(0, 1, (t - 11.0) / 1.4)
    az = ease(16, -14, (t + 1) / 15)
    return base(dial=dict(face='Horizon', conf={}, time=clock(0, 0, h * 3600), tilt=az * 1.4),
                cam=dict(az=az, el=ease(3, 9, t / 14), dist=ease(7.8, 7.0, t / 13), shift=(0, 0.06), blur=0.05), case=STEEL,
                halo=('sky', lerp(1.1, 0.3, end)), glow=lerp(1.0, 0.0, end),
                key=((lerp(4.8, -4.8, t / 11.5), 2.0 + 2.6 * math.sin(math.pi * min(1, t / 11.5)), 3.4), (0, 0, 0), (1.9, 7.0), (1.0, 0.93, 0.84), lerp(4.4, 1.4, end)),
                rim=((-4.5, 0.6, 1.8), (0, 0, -0.1), (1.4, 6.0), (0.86, 0.93, 1.0), 3.4),
                top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.0, 0.6, end)), low=low(end))


# ---------- C: close-ups. A cut every 2.4 seconds, then the whole watch. ----------
def close(f):
    t = f / FPS
    cut = 2.4
    n = min(4, int(t / cut + 1e-6))
    u = (t - n * cut) / cut
    sec = math.floor(t * 15) / 15
    k = lambda a, b: lerp(a, b, u)
    if n == 0:   # the wheel of the tourbillon, from low, sliding
        return base(dial=dict(face='Tourbillon', conf={}, time=clock(10, 9, 20 + sec), tilt=k(-20, 10)), size=1440, case=GOLD,
                    cam=dict(az=k(-24, -8), el=k(26, 20), dist=k(3.5, 3.1), lens=90, at=(0.0, -0.30, 0), focus=(0, -0.44, 0), blur=0.05, shift=(0, k(-0.10, -0.19))),
                    halo=(hexc('#2a3a7a'), 0.8), key=((-3.6 + u * 2.2, 2.6, 3.0), (0, 0, 0), (0.8, 5), (1, 0.92, 0.82), 7))
    if n == 1:   # the lamps of Filament
        return base(dial=dict(face='Filament', conf={}, time=clock(10, 8, 40 + sec), tilt=k(12, -12)), size=1440, case=GRAPHITE,
                    cam=dict(az=k(30, 18), el=k(14, 10), dist=k(3.6, 3.3), lens=90, at=(0.12, 0.05, 0), focus=(0.1, 0.05, 0), blur=0.06, shift=(0, -0.13)),
                    halo=(hexc('#7a3a14'), 0.8), glow=1.15, key=((3.8, 2.4, 2.4), (0, 0, 0), (0.7, 5), (1, 0.82, 0.62), 4),
                    rim=((-4.2, 0.4, 1.0), (0, 0, 0), (0.6, 4), (0.9, 0.95, 1), 4))
    if n == 2:   # light on the metal of Soleil
        return base(dial=dict(face='Soleil', conf={}, time=clock(10, 8, 52 + sec), tilt=k(-42, 42)), size=1440, case=GRAPHITE,
                    cam=dict(az=k(-22, 6), el=k(28, 22), dist=k(3.3, 3.6), lens=90, at=(0.18, 0.28, 0), focus=(0.15, 0.25, 0), blur=0.055, shift=(0, -0.10)),
                    halo=(hexc('#1d3f78'), 0.8), key=((-4.2 + 4 * u, 2.8, 3.2), (0, 0, 0), (0.8, 5), (1, 0.96, 0.9), 6))
    if n == 3:   # the water and the ring of Abyss
        return base(dial=dict(face='Abyss', conf={}, time=clock(10, 9, 5 + sec), tilt=k(20, -20)), size=1440, case=STEEL,
                    cam=dict(az=k(36, 24), el=k(18, 24), dist=k(3.7, 3.4), lens=90, at=(0.46, 0.30, 0), focus=(0.5, 0.3, 0), blur=0.06, shift=(0, -0.10)),
                    halo=(hexc('#0f5560'), 0.9), key=((4.0, 2.0 + u * 1.5, 2.6), (0, 0, 0), (0.7, 5), (0.9, 0.97, 1), 6))
    t2 = t - 4 * cut
    end = ease(0, 1, (t2 - 1.7) / 1.4)
    az = ease(-24, 4, (t2 + 1.2) / 5.4)
    return base(dial=dict(face='Tourbillon', conf={}, time=clock(10, 9, 29 + sec), tilt=-az), size=1080, case=GOLD,
                cam=dict(az=az, el=ease(12, 5, t2 / 5), dist=ease(7.8, 7.1, t2 / 5), shift=(0, 0.06), blur=0.05),
                halo=(hexc('#2a3a7a'), lerp(1.0, 0.25, end)), glow=lerp(1.0, 0.0, end),
                key=((-4.4 + t2 * 0.5, 2.4, 3.6), (0, 0, 0), (1.9, 7), (1, 0.94, 0.86), lerp(4.8, 1.6, end)),
                top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.5, 0.6, end)), low=low(end))


REELS = {'atelier': (atelier, 450), 'day': (day, 450), 'close': (close, 450),
         'store': (atelier, 750), 'wide': (atelier, 750)}      # the film of the store page: atelier with the phone app in the middle. cut.py puts it together from an earlier run (job.json: again)


# ---------- still pictures: name -> (state, width, height) ----------
def hero(face, halo, at='10:08:36', az=-16, el=9, dist=8.0, shift=(0, 0), tilt=20, **kw):
    return base(dial=dict(face=face, conf=kw.pop('conf', {}), time=at, tilt=tilt), size=1440, halo=(hexc(halo), kw.pop('halo_k', 1.1)),
                cam=dict(az=az, el=el, dist=dist, shift=shift, blur=0.05, **kw.pop('cam', {})), **kw)


LIGHT = dict(set='#e2d6c6', halo=(hexc('#000000'), 0), key=((-5.0, 3.6, 4.2), (0, 0, -0.6), (3.2, 3.2), (1.0, 0.95, 0.89), 37.0),
             rim=((4.6, 0.6, 2.4), (0, 0, -0.1), (2.6, 6.0), (0.90, 0.95, 1.0), 2.4), top=((0.0, 5.2, 3.0), (0, 0, 0), (6.0, 2.4), (1, 1, 1), 9.0),
             low=((1.5, -5.2, 3.0), (0, 0, -0.6), (6.5, 2.4), (1.0, 0.97, 0.94), 5.0))
LAND, SQUARE, TALL = (1200, 628), (1200, 1200), (960, 1200)
STILLS = {
    # the carousel, 1080 x 1350
    'c1': (hero('Tourbillon', '#27356e', at='10:09:22', az=-20, el=10, dist=6.6, shift=(0, -0.10), case=GOLD, strap=NAVY), 1080, 1350),
    'c2': (hero('Soleil', '#1d3f78', at='10:08:52', az=-14, el=24, dist=4.3, tilt=6, shift=(0, -0.20), cam=dict(lens=90, at=(0.10, 0.12, 0), focus=(0.15, 0.2, 0))), 1080, 1350),
    'c3': (hero('Horizon', '#5d3a70', at='19:05:10', az=18, el=8, dist=6.8, shift=(0, -0.10)), 1080, 1350),
    'c4': (hero('Magnolia', '#7a3f4a', at='10:08:36', az=-18, el=10, dist=6.8, shift=(0, -0.10), case=GOLD, strap=(0.12, 0.030, 0.038)), 1080, 1350),
    'c5': (hero('GT', '#e2d6c6', at='10:08:34', az=16, el=12, dist=7.0, shift=(0.235, -0.10), strap=TAN, **{k: v for k, v in LIGHT.items() if k != 'halo'}, halo_k=0), 1080, 1350),
}
for n, (W, H), d, sh in (('land', LAND, 11.6, (0.232, 0.0)), ('square', SQUARE, 7.9, (0.0, -0.10)), ('tall', TALL, 7.0, (0.0, -0.12))):
    STILLS['d1-' + n] = (hero('Tourbillon', '#27356e', at='10:09:22', az=-20, el=10, dist=d, shift=sh, case=GOLD, strap=NAVY), W, H)
    STILLS['d2-' + n] = (hero('GT', '#e2d6c6', at='10:08:34', az=16, el=12, dist=d, shift=sh if n == 'land' else (0.225, -0.10), strap=TAN, **{k: v for k, v in LIGHT.items() if k != 'halo'}, halo_k=0), W, H)
    STILLS['d3-' + n] = (hero('Horizon', '#5d3a70', at='19:05:10', az=18, el=8, dist=d, shift=sh), W, H)

# ---------- the store page: 1080 x 1920 with room for words above, and the parts of the banner ----------
PAGE = dict(dist=6.7, shift=(0, -0.13))
for n, a, kw in (('s-swirl', ('Swirl', '#5a3350'), dict(az=-15, el=9, case=STEEL)),
                 ('s-insomnia', ('Insomnia', '#3b2c5a'), dict(at='21:48:20', az=17, el=9, case=GRAPHITE)),
                 ('s-zip', ('Zip', '#6b1a4e'), dict(at='10:24:20', az=-16, el=9, case=GRAPHITE)),
                 ('s-serpent', ('Serpent', '#0f5a48'), dict(az=16, el=10, case=GRAPHITE)),
                 ('s-tourbillon', ('Tourbillon', '#27356e'), dict(at='10:09:22', az=-20, el=10, case=GOLD, strap=NAVY)),
                 ('s-beach', ('Beach', '#1d4a66'), dict(az=16, el=9, case=STEEL)),
                 ('s-raven', ('Raven', '#2a2468'), dict(az=-16, el=9, case=GRAPHITE)),
                 ('s-weave', ('Weave', '#5a3a5c'), dict(az=16, el=9, case=GOLD))):
    STILLS[n] = (hero(*a, **PAGE, **kw), 1080, 1920)
for n, face, halo, x, d, kw in (('b-mid', 'Tourbillon', '#27356e', .235, 15.6, dict(at='10:09:22', az=-14, case=GOLD, strap=NAVY)),
                                ('b-left', 'Swirl', '#000000', .035, 21.0, dict(az=20, halo_k=0)), ('b-right', 'Serpent', '#000000', .435, 21.0, dict(az=-20, case=GRAPHITE, halo_k=0))):
    STILLS[n] = (hero(face, halo, el=8, dist=d, shift=(x, 0), **kw), 2048, 1000)
