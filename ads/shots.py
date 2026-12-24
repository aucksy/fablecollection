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


GRAPHITE = dict(color=(0.23, 0.225, 0.22), rough=0.10, side=0.24)
STEEL = dict(color=(0.62, 0.605, 0.59), rough=0.07, side=0.22)
GOLD = dict(color=(0.86, 0.62, 0.40), rough=0.08, side=0.22)
NIGHT, TAN, CREAM = (0.012, 0.012, 0.014), (0.20, 0.085, 0.04), (0.55, 0.48, 0.40)


def clock(h, m, s):
    s = max(0.0, s)
    t = (h * 3600 + m * 60 + s) % 86400
    return '%02d:%02d:%07.4f' % (t // 3600, t % 3600 // 60, min(t % 60, 59.9999))


def base(**kw):
    st = dict(dial=dict(face='Soleil', time='10:08:30', tilt=0, conf={}), size=1080,
              cam=dict(az=0, el=6, dist=8.0, lens=85, at=(0, 0, -0.05), focus=(0, 0, 0), blur=0.05, shift=(0, 0), roll=0),
              case=STEEL, strap=NIGHT, set='dark', halo=(hexc('#1c2a44'), 1.0), glow=1.0,
              # soft boxes: place, turned to, size, colour, strength
              key=((-4.5, 2.2, 3.4), (0, 0, 0), (0.9, 6.0), (1.0, 0.95, 0.88), 6.0),
              rim=((4.6, 1.0, 1.2), (0, 0, -0.1), (0.7, 5.0), (0.86, 0.93, 1.0), 7.0),
              top=((0.0, 5.0, 2.2), (0, 0, 0), (5.0, 0.8), (1, 1, 1), 3.5))
    for k, v in kw.items():
        st[k] = {**st[k], **v} if isinstance(v, dict) and isinstance(st.get(k), dict) else v
    return st


# ---------- A: one watch, forty-eight faces. The face changes on the beat (120 a minute). ----------
A = [(0.0, 'Soleil', {}, '#1d3f78'), (1.0, 'Overprint', {}, '#5a2350'), (2.0, 'Tourbillon', {}, '#27356e'), (3.0, 'Butterfly', {}, '#174a78'),
     (4.0, 'Kintsugi', {}, '#5d7468'), (5.0, 'Filament', {}, '#7a3a14'), (6.0, 'Abyss', {}, '#0f5560'), (6.5, 'Bloc', {}, '#5a4a3c'),
     (7.0, 'Ribbon', {}, '#5c4326'), (7.5, 'Horizon', {}, '#2a4d80'), (8.0, 'Sextant', {}, '#6b5222'), (8.5, 'Garden', {}, '#2c4a1e'), (9.0, 'Selene', {}, '#1b2c66')]


def atelier(f):
    t = f / FPS
    i = max(k for k, a in enumerate(A) if a[0] <= t + 1e-6)
    at, face, conf, col = A[i]
    col = hexc(col)
    if i:
        col = mix(hexc(A[i - 1][3]), col, (t - at) / 0.35)
    az = lerp(-30, 26, t / 11.6) if t < 11.6 else 26 - 0.0
    az = ease(-30, 22, (t + 1.6) / 14.5)
    end = ease(0, 1, (t - 10.6) / 1.4)
    sweep = lerp(-1, 1, t / 11)
    return base(dial=dict(face=face, conf=conf, time=clock(10, 8, 24 + math.floor(t * 15) / 15), tilt=-az * 1.2, ambient=False),
                cam=dict(az=az, el=ease(13, 5, t / 11), dist=ease(9.1, 8.2, t / 11), shift=(0, 0.11), blur=0.05),
                case=GRAPHITE, halo=(col, lerp(1.0, 0.25, end)), glow=lerp(1.0, 0.0, end),
                key=((-4.4 + sweep * 1.6, 2.4 - sweep, 3.6), (0, 0, 0), (0.9, 6.0), (1.0, 0.95, 0.88), lerp(6.5, 1.2, end)),
                rim=((4.4, 0.8 + sweep * 1.4, 1.0), (0, 0, -0.1), (0.7, 5.0), (0.86, 0.93, 1.0), lerp(7.5, 5.5, end)),
                top=((0.0, 5.0, 2.2), (0, 0, 0), (5.0, 0.8), (1, 1, 1), lerp(3.5, 0.6, end)))


# ---------- B: Horizon. A whole day in eleven seconds. ----------
def day(f):
    t = f / FPS
    h = 5.1 + (22.9 - 5.1) * ease(0, 1, (t + 0.8) / 12.6)
    end = ease(0, 1, (t - 11.0) / 1.4)
    az = ease(16, -14, (t + 1) / 15)
    return base(dial=dict(face='Horizon', conf={}, time=clock(0, 0, h * 3600), tilt=az * 1.4),
                cam=dict(az=az, el=ease(3, 9, t / 14), dist=ease(8.6, 7.9, t / 13), shift=(0, 0.11), blur=0.05), case=STEEL,
                halo=('sky', lerp(1.5, 0.25, end)), glow=lerp(1.0, 0.0, end),
                key=((lerp(4.8, -4.8, t / 11.5), 2.0 + 2.6 * math.sin(math.pi * min(1, t / 11.5)), 3.4), (0, 0, 0), (0.9, 6.0), (1.0, 0.93, 0.84), lerp(5.5, 0.8, end)),
                rim=((-4.4, 0.6, 1.0), (0, 0, -0.1), (0.7, 5.0), (0.86, 0.93, 1.0), 5.0),
                top=((0.0, 5.0, 2.2), (0, 0, 0), (5.0, 0.8), (1, 1, 1), lerp(3.0, 0.6, end)))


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
                    cam=dict(az=k(-34, -20), el=k(30, 24), dist=k(3.5, 3.2), lens=90, at=(0.0, -0.40, 0), focus=(0, -0.44, 0), blur=0.055),
                    halo=(hexc('#2a3a7a'), 0.8), key=((-3.6 + u * 2.2, 2.6, 3.0), (0, 0, 0), (0.8, 5), (1, 0.92, 0.82), 7))
    if n == 1:   # the lamps of Filament
        return base(dial=dict(face='Filament', conf={}, time=clock(10, 8, 40 + sec), tilt=k(12, -12)), size=1440, case=GRAPHITE,
                    cam=dict(az=k(30, 18), el=k(14, 10), dist=k(3.6, 3.3), lens=90, at=(0.12, 0.05, 0), focus=(0.1, 0.05, 0), blur=0.06, roll=0),
                    halo=(hexc('#7a3a14'), 0.8), glow=1.15, key=((3.8, 2.4, 2.4), (0, 0, 0), (0.7, 5), (1, 0.82, 0.62), 4),
                    rim=((-4.2, 0.4, 1.0), (0, 0, 0), (0.6, 4), (0.9, 0.95, 1), 4))
    if n == 2:   # light on the metal of Soleil
        return base(dial=dict(face='Soleil', conf={}, time=clock(10, 8, 52 + sec), tilt=k(-42, 42)), size=1440, case=STEEL,
                    cam=dict(az=k(-22, 6), el=k(28, 22), dist=k(3.3, 3.6), lens=90, at=(0.18, 0.28, 0), focus=(0.15, 0.25, 0), blur=0.055),
                    halo=(hexc('#1d3f78'), 0.8), key=((-4.2 + 4 * u, 2.8, 3.2), (0, 0, 0), (0.8, 5), (1, 0.96, 0.9), 6))
    if n == 3:   # the water and the ring of Abyss
        return base(dial=dict(face='Abyss', conf={}, time=clock(10, 9, 5 + sec), tilt=k(20, -20)), size=1440, case=STEEL,
                    cam=dict(az=k(36, 24), el=k(18, 24), dist=k(3.7, 3.4), lens=90, at=(0.46, 0.30, 0), focus=(0.5, 0.3, 0), blur=0.06),
                    halo=(hexc('#0f5560'), 0.9), key=((4.0, 2.0 + u * 1.5, 2.6), (0, 0, 0), (0.7, 5), (0.9, 0.97, 1), 6))
    t2 = t - 4 * cut
    end = ease(0, 1, (t2 - 1.7) / 1.4)
    az = ease(-24, 4, (t2 + 1.2) / 5.4)
    return base(dial=dict(face='Tourbillon', conf={}, time=clock(10, 9, 29 + sec), tilt=-az), size=1080, case=GOLD,
                cam=dict(az=az, el=ease(12, 5, t2 / 5), dist=ease(8.8, 8.2, t2 / 5), shift=(0, 0.11), blur=0.05),
                halo=(hexc('#2a3a7a'), lerp(1.0, 0.25, end)), glow=lerp(1.0, 0.0, end),
                key=((-4.4 + t2 * 0.5, 2.4, 3.6), (0, 0, 0), (0.9, 6), (1, 0.94, 0.86), lerp(6.5, 1.0, end)),
                top=((0.0, 5.0, 2.2), (0, 0, 0), (5.0, 0.8), (1, 1, 1), lerp(3.5, 0.6, end)))


REELS = {'atelier': (atelier, 450), 'day': (day, 450), 'close': (close, 450)}


# ---------- still pictures: name -> (state, width, height) ----------
def hero(face, halo, at='10:08:36', az=-16, el=9, dist=8.0, shift=(0, 0), tilt=20, **kw):
    return base(dial=dict(face=face, conf=kw.pop('conf', {}), time=at, tilt=tilt), size=1440, halo=(hexc(halo), kw.pop('halo_k', 1.1)),
                cam=dict(az=az, el=el, dist=dist, shift=shift, blur=0.05, **kw.pop('cam', {})), **kw)


STILLS = {}
