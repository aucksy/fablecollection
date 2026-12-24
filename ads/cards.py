"""ads.cards: words on the still pictures. python ads/cards.py stills/ out/   (no name = all that exist)"""
import os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots, words as T

LEGAL = ('Free to start. In-app purchases.', 'For watches with Wear OS 6 or later.', 'Wear OS is a trademark of Google LLC.')


def mark(img, x, y, size, color, align='c'):
    T.line(img, 'DIALED', x, y, 'mark', size, .30, color, align)


def rule(img, x0, x1, y, h=2):
    img[y:y + h, int(x0):int(x1)] = np.array(T.GOLD, np.float32) * .92


def card(img, lines, size=80, y=150, name=True):
    """The carousel, 1080 x 1350: words above, watch below, the name at the foot (not when the dial already says it there)."""
    W, H = img.shape[1], img.shape[0]
    T.shade(img, 60, 470, .90)
    if name:
        T.shade(img, H, H - 190, .80)
    for i, s in enumerate(lines):
        T.line(img, s, W / 2, y + i * size * 1.14, 'head', size, .004, T.IVORY)
    if name:
        mark(img, W / 2 + 5, H - 58, 34, T.IVORY)


def bright(img, lines, small=(), size=124, y=196, legal=False):
    """The day pictures: words in the free corner, left of the strap."""
    W, H = img.shape[1], img.shape[0]
    x = int(W * .068)
    for i, s in enumerate(lines):
        T.line(img, s, x, y + i * size * 1.04, 'head', size, -.004, T.INK, 'l')
    yy = int(y + (len(lines) - 1) * size * 1.04 + size * .46)
    rule(img, x + 4, x + 84, yy, 3)
    for i, s in enumerate(small):
        T.line(img, s, x + 2, yy + 58 + i * 42, 'text', 32, .01, T.INK, 'l')
    if legal:
        for i, s in enumerate(LEGAL):
            T.line(img, s, x + 2, H - 122 + i * 33, 'text', 23, .01, T.INK, 'l', .92)
    else:
        mark(img, x + 2, H - 56, 32, T.INK, 'l')


def ad(img, lines, dark=True):
    """The Discover pictures: few words, much air. No button: Google puts its own under it."""
    c = T.IVORY if dark else T.INK
    H, W = img.shape[:2]
    if W > H * 1.3:
        x, size = 74, 57 if dark else 62
        y = H / 2 - (len(lines) - 1) * size * .57 + 14
        for i, s in enumerate(lines):
            T.line(img, s, x, y + i * size * 1.16, 'head', size, .002, c, 'l')
        yy = int(y + (len(lines) - 1) * size * 1.16 + 46)
        rule(img, x + 3, x + 70, yy)
        mark(img, x + 2, yy + 56, 27, c, 'l')
    else:
        size, y = (84, 142) if W == H else (76, 150)
        if dark:
            T.shade(img, 60, 430, .90)
        for i, s in enumerate(lines):
            T.line(img, s, W / 2, y + i * size * 1.14, 'head', size, .004, c)
        if dark:
            T.shade(img, H, H - 170, .75)
        if W != H:      # in a square the watch fills the foot, and Google writes the name under the picture
            mark(img, W / 2 + 5, H - 50, 32, c)


SAY = {
    'c1': lambda i: card(i, ['Forty-eight faces.', 'One watch.']),
    'c2': lambda i: card(i, ['Tilt it,', 'and the light moves.'], name=False),
    'c3': lambda i: card(i, ['A sky that follows', 'your hours.']),
    'c4': lambda i: card(i, ['Each hour, one more petal', 'takes its colour.'], size=74),
    'c5': lambda i: bright(i, ['Six are', 'free.'], ('Choose a face.', 'One tap puts it', 'on your watch.'), legal=True),
}
for k in ('land', 'square', 'tall'):
    SAY['d1-' + k] = lambda i: ad(i, ['Forty-eight faces.', 'One watch.'])
    SAY['d2-' + k] = (lambda i: ad(i, ['Dressed', 'for every day.'], False)) if k == 'land' else (lambda i: bright(i, ['Dressed', 'for every', 'day.'], size=96, y=158))
    SAY['d3-' + k] = lambda i: ad(i, ['The sky', 'of your hour.'])

if __name__ == '__main__':
    src, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    for n in sys.argv[3:] or [k for k in SAY if os.path.exists(os.path.join(src, k + '.png'))]:
        im = cv2.cvtColor(cv2.imread(os.path.join(src, n + '.png')), cv2.COLOR_BGR2RGB)
        _, W, H = shots.STILLS[n]
        if im.shape[1] != W:
            im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
        if n == 'c2':       # a lamp of the room looks in at the lower right corner
            x, y = int(W * .980), int(H * .970)
            k = im[y:, x:]
            m = cv2.GaussianBlur(cv2.dilate((k.max(2) > 60).astype(np.float32), np.ones((9, 9))), (0, 0), 2)[..., None]
            im[y:, x:] = (k * (1 - m) + np.array((9, 9, 12)) * m).astype(np.uint8)
        clean = T.bloom(im.astype(np.float32), .10, max(W, H))
        word = clean.copy()
        SAY[n](word)
        for tag, p in (('', word),) + ((('-clean', clean),) if n[0] == 'd' else ()):
            p = np.clip(T.grain(p, 3, 1.4) + .5, 0, 255).astype(np.uint8)
            cv2.imwrite(os.path.join(out, f'{n}{tag}.jpg'), cv2.cvtColor(p, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
        print(n, W, H)
