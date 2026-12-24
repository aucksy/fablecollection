"""compact.py key key key key: one small sheet of the _look pictures (awake, at rest, 4 looks, film) to judge a group."""
import os, sys
from PIL import Image
L = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_look')
keys = sys.argv[1:]
im = Image.new('RGB', (1440, 360 * len(keys)), (45, 45, 48))
for r, k in enumerate(keys):
    s = Image.open(f'{L}/{k}.png')
    cut = lambda x, y, w, h, W, H, X, Y: im.paste(s.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS), (X, r * 360 + Y))
    cut(0, 0, 476, 476, 358, 358, 0, 0); cut(480, 0, 476, 476, 358, 358, 360, 0)
    for i in range(4):
        cut(i * 240, 598, 232, 232, 178, 178, 720 + i % 2 * 180, i // 2 * 180)
    cut(0, 480, 476, 114, 358, 86, 1080, 0); cut(480, 480, 476, 114, 358, 86, 1080, 90)
im.save(f'{L}/compact.png')
