"""ads.cut: frames + words + music = a film. python ads/cut.py frames/ music/ out/ [reel ...]"""
import math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots, words as T
from shots import FPS, ease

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


def say(img, t, a, b, text, y, size=104, k='head', color=T.IVORY, track=-0.005, slow=0.07, alpha=1.0, x=W / 2):
    """Letters come one after the other, stay, and go together."""
    if not a <= t <= b:
        return
    n = len(text)
    out = 1 - ease(0, 1, (t - (b - .45)) / .45)
    dr = 0.016 * (t - a) / (b - a)      # the line opens a little while it stands
    T.line(img, text, x, y, k, size, track + dr, color, alpha=alpha * out,
           light=lambda i, n: ease(0, 1, (t - a - i * slow * 14 / max(14, n)) / .75), rise=lambda i, n: ease(16, 0, (t - a - i * slow * 14 / max(14, n)) / .95))


def end(img, t, a, st):
    """The last card stands on the dark screen of the watch itself."""
    if t < a:
        return
    cx, cy, r = middle(st)
    T.line(img, 'DIALED', cx + 14, cy - 34, 'mark', 92, 0.26 + 0.035 * ease(0, 1, (t - a) / 3.2), T.IVORY,
           light=lambda i, n: ease(0, 1, (t - a - i * .10) / .9))
    w = 74 * ease(0, 1, (t - a - .55) / .9)
    if w > 1:
        y = int(cy + 6)
        img[y:y + 2, int(cx - w):int(cx + w)] = img[y:y + 2, int(cx - w):int(cx + w)] * .1 + np.array(T.GOLD) * .9
    q = ease(0, 1, (t - a - .7) / .9)
    T.line(img, 'LIVING WATCH FACES', cx + 5, cy + 66, 'text', 28, 0.30, T.GOLD, alpha=q)
    q = ease(0, 1, (t - a - 1.0) / .9)
    T.line(img, 'For watches with Wear OS 6', cx, cy + 168, 'text', 27, 0.03, T.IVORY, alpha=.86 * q)
    T.line(img, 'Free to start. In-app purchases.', cx, cy + 206, 'text', 27, 0.03, T.IVORY, alpha=.86 * q)


def atelier(img, t, st):
    say(img, t, 0.30, 3.75, 'One watch.', 392)
    say(img, t, 4.00, 9.30, 'Forty-eight faces.', 392)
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


def frame(a):
    name, f, src = a
    p = os.path.join(src, f'{name}-{f:04d}.png')
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    if im.shape[1] != W:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    t, st = f / FPS, shots.REELS[name][0](f)
    img = T.bloom(im.astype(np.float32))
    SAY[name](img, t, st)
    img = T.grain(img, f)
    k = min(1, (f + 1) / 6) * (1 - ease(0, 1, (t - 14.55) / .4))     # from black, to black
    return np.clip(img * k + .5, 0, 255).astype(np.uint8)


def film(name, src, mus, out):
    n = shots.REELS[name][1]
    c = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', os.path.join(mus, name + '.wav'),
         '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709',
         '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(n / FPS), '-movflags', '+faststart', os.path.join(out, f'dialed-{name}.mp4')]
    p = subprocess.Popen(c, stdin=subprocess.PIPE)
    tiles = []
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for f, im in enumerate(ex.map(frame, [(name, f, src) for f in range(n)], chunksize=4)):
            p.stdin.write(im.tobytes())
            if f % 15 == 7:
                tiles.append(cv2.resize(im, (180, 320), interpolation=cv2.INTER_AREA))
            if f in (70, 210, 439):
                cv2.imwrite(os.path.join(out, f'{name}-{f:04d}.png'), cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
    p.stdin.close()
    assert p.wait() == 0
    sheet = np.vstack([np.hstack(tiles[k:k + 10]) for k in range(0, 30, 10)])
    cv2.imwrite(os.path.join(out, f'{name}-sheet.jpg'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(name, n, 'frames')


if __name__ == '__main__':
    src, mus, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    for r in sys.argv[4:] or shots.REELS:
        film(r, src, mus, out)
