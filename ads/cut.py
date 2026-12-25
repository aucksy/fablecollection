"""ads.cut: frames + words + music = a film. python ads/cut.py frames/ music/ out/ [reel ...]"""
import math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots, words as T
from shots import FPS, ease, lerp

W, H = 1080, 1920


def middle(st):
    """Where the middle of the dial is on the picture, and how big the dial is."""
    q = st['cam']
    az, el = math.radians(q['az']), math.radians(q['el'])
    d = np.array([math.sin(az) * math.cos(el), -math.sin(el), math.cos(az) * math.cos(el)])
    pos = np.array(q['at']) + d * q['dist']
    x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x)
    y = np.cross(d, x)
    v = -pos
    k = q['lens'] / 36 * W / -(v @ d)
    return W / 2 + (v @ x) * k + q['shift'][0] * W, H / 2 - (v @ y) * k - q['shift'][1] * W, k


def say(img, t, a, b, text, y, size=104, k='head', color=T.IVORY, track=-0.005, slow=0.07, alpha=1.0, x=W / 2, align='c'):
    """Letters come one after the other, stay, and go together."""
    if not a <= t <= b:
        return
    n = len(text)
    out = 1 - ease(0, 1, (t - (b - .45)) / .45)
    dr = 0.016 * (t - a) / (b - a)      # the line opens a little while it stands
    T.line(img, text, x, y, k, size, track + dr, color, align, alpha=alpha * out,
           light=lambda i, n: ease(0, 1, (t - a - i * slow * 14 / max(14, n)) / .75), rise=lambda i, n: ease(16, 0, (t - a - i * slow * 14 / max(14, n)) / .95))


def end(img, t, a, st, free=True, move=(0, 0)):
    """The last card stands on the dark screen of the watch itself."""
    if t < a:
        return
    cx, cy, r = middle(st)
    cx, cy = cx + move[0], cy + move[1]
    T.line(img, 'DIALED', cx + 14, cy - 34, 'mark', 92, 0.26 + 0.035 * ease(0, 1, (t - a) / 3.2), T.IVORY,
           light=lambda i, n: ease(0, 1, (t - a - i * .10) / .9))
    w = 74 * ease(0, 1, (t - a - .55) / .9)
    if w > 1:
        y = int(cy + 6)
        img[y:y + 2, int(cx - w):int(cx + w)] = img[y:y + 2, int(cx - w):int(cx + w)] * .1 + np.array(T.GOLD) * .9
    q = ease(0, 1, (t - a - .7) / .9)
    T.line(img, 'LIVING WATCH FACES', cx + 5, cy + 66, 'text', 28, 0.30, T.GOLD, alpha=q)
    q = ease(0, 1, (t - a - 1.0) / .9)
    T.line(img, 'For watches with Wear OS 6 or later', cx, cy + 168, 'text', 27, 0.03, T.IVORY, alpha=.86 * q)
    if free:
        T.line(img, 'Free to start. In-app purchases.', cx, cy + 206, 'text', 27, 0.03, T.IVORY, alpha=.86 * q)


def atelier(img, t, st):
    say(img, t, 0.30, 3.75, 'One watch.', 392)
    say(img, t, 4.00, 9.30, 'Sixty-four faces.', 392)
    end(img, t, 11.6, st)


def day(img, t, st):
    say(img, t, 0.35, 5.2, 'The sky of your hour,', 338, 88)
    say(img, t, 0.95, 5.2, 'on your wrist.', 446, 88)
    say(img, t, 5.7, 10.7, 'Dawn to night, in eleven seconds', 400, 40, 'text', T.IVORY, .10, .04)
    end(img, t, 12.0, st)


def close(img, t, st):
    for n, s in enumerate(('It turns.', 'It glows.', 'It catches the light.', 'It moves like water.')):
        a = n * 2.4
        if round(a * FPS) <= round(t * FPS) < round((a + 2.4) * FPS):
            T.shade(img, *((430, 730, .985), (400, 720, .97), (230, 830, .93), (230, 830, .93))[n])
            say(img, t, a + .15, a + 2.38, s, 392, 100, slow=.045)
    say(img, t, 9.85, 11.9, 'Yours in one tap.', 392, 100, slow=.045)
    end(img, t, 12.2, st)


SAY = {'atelier': atelier, 'day': day, 'close': close}
REST = {'atelier': 90, 'store': 90, 'wide': 90}      # the last card stands three seconds longer (the watch is still by then), so the music can end by itself


# ---------- the film of the store page: the watch, the phone app, the watch ----------
CUT, BACK = 4.0, 14.0       # the phone stands between these seconds. Its pictures: ads/phone/*.jpg, real screens of the app
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'phone')
PW, PX, PY = 760, 160, 452


@lru_cache(None)
def screen(n):
    im = cv2.cvtColor(cv2.imread(os.path.join(PH, n + '.jpg')), cv2.COLOR_BGR2RGB)
    return cv2.resize(im, (PW, round(im.shape[0] * PW / im.shape[1])), interpolation=cv2.INTER_AREA).astype(np.float32)


@lru_cache(None)
def body():
    """The empty phone on black: picture, and the mask of its screen."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)

    def rr(x0, y0, x1, y1, r):
        qx, qy = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
        return np.clip(r - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0) + .5, 0, 1)[..., None]
    g = np.exp(-((x - W / 2) ** 2 + (y - 1120) ** 2) / (2 * 430 ** 2))[..., None] * np.array((74, 58, 34), np.float32) * .62 + np.array((8, 8, 10), np.float32)
    b, h = 14, 1690
    k = (.34 + .52 * np.abs(np.cos((x - PX) / PW * math.pi)) ** 3)[..., None] * np.array((206, 178, 128), np.float32)
    m = rr(PX - b, PY - b, PX + PW + b, PY + h + b, 80); g = g * (1 - m) + k * m
    m = rr(PX - b + 4, PY - b + 4, PX + PW + b - 4, PY + h + b - 4, 76); g = g * (1 - m) + np.array((8, 8, 9), np.float32) * m
    return g, rr(PX, PY, PX + PW, PY + h, 66)


def view(n, y=0.0):
    """What the phone shows of screen n when it is moved up by y."""
    s, h = screen(n), H - PY
    return cv2.warpAffine(s, np.float32([[1, 0, 0], [0, 1, -y]]), (PW, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(8, 8, 8))


def shown(u, view=None, seen=H - PY):
    """The screen of the phone, u seconds after the phone came."""
    view = view or globals()['view']

    def blend(a, b, at, d=.30):
        k = ease(0, 1, (u - at) / d)
        return a * (1 - k) + b * k
    if u < 3.8:
        far = screen('home').shape[0] - seen
        p = view('home', min(far, 2150) * ease(0, 1, (u - .45) / 3.0))
        if u > 3.5:
            p = blend(p, view('look0'), 3.5)
    elif u < 7.8:
        p = view('look0')
        for i, at in enumerate((4.5, 5.5, 6.5)):
            if u > at:
                p = blend(p, view(f'look{i + 1}'), at, .25)
        if u > 7.5:
            p = blend(p, view('send'), 7.5)
    else:
        p = blend(view('send'), view('done'), 8.5, .35)
    return p


def phone(t):
    """t: seconds of the film."""
    u = t - CUT
    p = shown(u)
    g, m = body()
    img = g.copy()
    a = m[PY:, PX:PX + PW]
    img[PY:, PX:PX + PW] = img[PY:, PX:PX + PW] * (1 - a) + p * a
    k = 1 + .035 * u / (BACK - CUT)
    img = cv2.warpAffine(img, np.float32([[k, 0, (1 - k) * W / 2], [0, k, (1 - k) * 1000]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    T.shade(img, H, H - 260, .85)
    say(img, u, .15, 3.65, 'Try them on your phone.', 300, 82, slow=.045)
    say(img, u, 3.75, 7.65, 'Choose your colours.', 300, 88, slow=.045)
    say(img, u, 7.75, 9.98, 'One tap.', 300, 96, slow=.05)
    return img


def store(f, src):
    t = f / FPS
    if CUT <= t < BACK:
        k = ease(0, 1, (t - CUT) / .25) * (1 - ease(0, 1, (t - BACK + .2) / .2))
        return phone(t) * (.15 + .85 * k)
    g = f if t < CUT else f - round((BACK - CUT) * FPS)
    q = min(g, 449)
    im = cv2.cvtColor(cv2.imread(os.path.join(src, f'atelier-{q:04d}.png')), cv2.COLOR_BGR2RGB)
    if im.shape[1] != W:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    img, t = T.bloom(im.astype(np.float32)), g / FPS
    say(img, t, 0.30, 3.75, 'One watch.', 392)
    say(img, t, 4.00, 9.30, 'Sixty-four faces.', 392)
    end(img, t, 11.6, shots.REELS['atelier'][0](q), free=False)
    return img


# ---------- the same film, wide: 1920 x 1080. The words stand left, the watch and the phone right ----------
WW, WH, WX = 1920, 1080, 1330
QW, QY = 620, 92            # the phone: how wide, and where its screen starts


@lru_cache(None)
def wide_body():
    y, x = np.mgrid[0:WH, 0:WW].astype(np.float32)
    x0, x1, h, b = WX - QW / 2, WX + QW / 2, 1400, 12

    def rr(x0, y0, x1, y1, r):
        qx, qy = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
        return np.clip(r - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0) + .5, 0, 1)[..., None]
    g = np.exp(-(((x - WX) / 620) ** 2 + ((y - 560) / 430) ** 2) / 2)[..., None] * np.array((74, 58, 34), np.float32) * .62 + np.array((7, 7, 8), np.float32)
    k = (.34 + .52 * np.abs(np.cos((x - x0) / QW * math.pi)) ** 3)[..., None] * np.array((206, 178, 128), np.float32)
    m = rr(x0 - b, QY - b, x1 + b, QY + h + b, 68); g = g * (1 - m) + k * m
    m = rr(x0 - b + 4, QY - b + 4, x1 + b - 4, QY + h + b - 4, 64); g = g * (1 - m) + np.array((8, 8, 9), np.float32) * m
    return g, rr(x0, QY, x1, QY + h, 55)


@lru_cache(None)
def small(n):
    im = cv2.cvtColor(cv2.imread(os.path.join(PH, n + '.jpg')), cv2.COLOR_BGR2RGB)
    return cv2.resize(im, (QW, round(im.shape[0] * QW / im.shape[1])), interpolation=cv2.INTER_AREA).astype(np.float32)


def wide_view(n, y=0.0):
    return cv2.warpAffine(small(n), np.float32([[1, 0, 0], [0, 1, -y * QW / PW]]), (QW, WH - QY), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(8, 8, 8))


def words(img, t, a, b, *lines, size=128, slow=.045):
    """One or two lines, left."""
    y = 578 if len(lines) == 1 else 506
    for i, s in enumerate(lines):
        say(img, t, a + i * .35, b, s, y + i * size * 1.12, size, slow=slow, x=132, align='l')


def wide_phone(t):
    u = t - CUT
    p, (g, m) = shown(u, wide_view), wide_body()
    img, x0 = g.copy(), WX - QW // 2
    a = m[QY:, x0:x0 + QW]
    img[QY:, x0:x0 + QW] = img[QY:, x0:x0 + QW] * (1 - a) + p * a
    k = 1 + .03 * u / (BACK - CUT)
    img = cv2.warpAffine(img, np.float32([[k, 0, (1 - k) * WX], [0, k, (1 - k) * 420]]), (WW, WH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    T.shade(img, WH, WH - 130, .8)
    words(img, u, .15, 3.65, 'Try them on', 'your phone.')
    words(img, u, 3.75, 7.65, 'Choose', 'your colours.')
    words(img, u, 7.75, 9.98, 'One tap.')
    return img


def spread(im, x, y):
    """The tall picture on the wide one: its point (x, y) comes to the place of the watch. The light of its edges runs out to the sides."""
    ox, oy = x, WH / 2 - y
    x0 = int(math.floor(ox))
    s = cv2.warpAffine(im, np.float32([[1, 0, ox - x0], [0, 1, oy]]), (W, WH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    out = np.zeros((WH, WW, 3), np.float32)
    xs = np.arange(WW, dtype=np.float32)
    for edge, side in ((s[:, 2:26].mean(1), xs < x0 + 13), (s[:, -26:-2].mean(1), xs >= x0 + W - 13)):
        if side.any():
            col = cv2.GaussianBlur(edge[:, None], (1, 0), 0, sigmaY=26)
            far = np.abs(xs[side] - (x0 + W / 2)) - W / 2
            out[:, side] = col * np.exp(-np.maximum(far, 0) / 330)[None, :, None]
    a, b = max(0, -x0), min(W, WW - x0)
    k = np.clip(np.minimum(np.arange(W), W - 1 - np.arange(W)) / 90, 0, 1).astype(np.float32)
    k = (k * k * (3 - 2 * k))[None, a:b, None]
    base = out[:, x0 + a:x0 + b]
    L = cv2.GaussianBlur(s[:, 2:26].mean(1)[:, None], (1, 0), 0, sigmaY=26)
    R = cv2.GaussianBlur(s[:, -26:-2].mean(1)[:, None], (1, 0), 0, sigmaY=26)
    base = np.where(np.arange(a, b)[None, :, None] < W / 2, L, R)
    out[:, x0 + a:x0 + b] = base * (1 - k) + s[:, a:b] * k
    return out


def wide(f, src):
    t = f / FPS
    if CUT <= t < BACK:
        k = ease(0, 1, (t - CUT) / .25) * (1 - ease(0, 1, (t - BACK + .2) / .2))
        return wide_phone(t) * (.15 + .85 * k)
    g = f if t < CUT else f - round((BACK - CUT) * FPS)
    q = min(g, 449)
    im = cv2.cvtColor(cv2.imread(os.path.join(src, f'atelier-{q:04d}.png')), cv2.COLOR_BGR2RGB)
    if im.shape[1] != W:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    t, st = g / FPS, shots.REELS['atelier'][0](q)
    cx, cy, _ = middle(st)
    x0 = lerp(WX, WW / 2, ease(0, 1, (t - 9.3) / 2.3)) - W / 2     # for the last card the watch goes to the middle
    img = T.bloom(spread(im.astype(np.float32), x0, cy))
    words(img, t, 0.30, 3.75, 'One watch.', slow=.07)
    words(img, t, 4.00, 9.30, 'Sixty-four', 'faces.', slow=.07)
    if t >= 11.6:
        at = {**st, 'cam': {**st['cam']}}
        end(img, t, 11.6, at, free=False, move=(x0, WH / 2 - cy))
    return img


def frame(a):
    name, f, src = a
    if name == 'wide':
        img = T.grain(wide(f, src), f)
        k = min(1, (f + 1) / 6) * (1 - ease(0, 1, (f / FPS - 26.7) / 1.2))
        return np.clip(img * k + .5, 0, 255).astype(np.uint8)
    if name == 'store':
        img = T.grain(store(f, src), f)
        k = min(1, (f + 1) / 6) * (1 - ease(0, 1, (f / FPS - 26.7) / 1.2))
        return np.clip(img * k + .5, 0, 255).astype(np.uint8)
    q, last = min(f, shots.REELS[name][1] - 1), (shots.REELS[name][1] + REST.get(name, 0)) / FPS
    p = os.path.join(src, f'{name}-{q:04d}.png')
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    if im.shape[1] != W:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    t, st = f / FPS, shots.REELS[name][0](q)
    img = T.bloom(im.astype(np.float32))
    SAY[name](img, t, st)
    img = T.grain(img, f)
    k = min(1, (f + 1) / 6) * (1 - ease(0, 1, (t - last + (1.3 if name in REST else .45)) / (1.2 if name in REST else .4)))     # from black, to black
    return np.clip(img * k + .5, 0, 255).astype(np.uint8)


def film(name, src, mus, out):
    n = shots.REELS[name][1] + REST.get(name, 0)
    w, h = (WW, WH) if name == 'wide' else (W, H)
    c = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-i', os.path.join(mus, ('store' if name == 'wide' else name) + '.wav'),
         '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709',
         '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(n / FPS), '-movflags', '+faststart', os.path.join(out, f'dialed-{name}.mp4')]
    p = subprocess.Popen(c, stdin=subprocess.PIPE)
    tiles = []
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for f, im in enumerate(ex.map(frame, [(name, f, src) for f in range(n)], chunksize=4)):
            p.stdin.write(im.tobytes())
            if f % (n // 30) == 7:
                tiles.append(cv2.resize(im, (w // 6, h // 6), interpolation=cv2.INTER_AREA))
            if f in (70, 210, 439):
                cv2.imwrite(os.path.join(out, f'{name}-{f:04d}.png'), cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
    p.stdin.close()
    assert p.wait() == 0
    sheet = np.vstack([np.hstack(tiles[k:k + 10]) for k in range(0, 30, 10)])
    cv2.imwrite(os.path.join(out, f'{name}-sheet.jpg'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    if name == 'wide':      # YouTube: the upload tool takes at most 10 MB
        a, b = os.path.join(out, 'dialed-wide.mp4'), os.path.join(out, 'dialed-youtube.mp4')
        for k in (1, 2):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-c:v', 'libx265', '-preset', 'slow', '-b:v', '2450k', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p', '-x265-params', f'pass={k}:log-level=error']
                           + (['-an', '-f', 'null', os.devnull] if k == 1 else ['-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', b]), check=True)
        print('youtube', os.path.getsize(b) / 1e6, 'MB')
        assert os.path.getsize(b) < 10e6
    print(name, n, 'frames')


if __name__ == '__main__':
    src, mus, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    for r in sys.argv[4:] or shots.REELS:
        film(r, src, mus, out)
