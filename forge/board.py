"""One picture with many looks:  python board.py Lucent-GT out.png [cell=480] "tone=1 time=16:25:50" "ambient=1" ..."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image


def one(job):
    from look import look
    face, cell, spec = job
    kw = dict(p.split('=', 1) for p in spec.split())
    known = {k: kw.pop(k) for k in ('time', 'date', 'tilt') if k in kw}
    return look(face, size=cell, ambient=kw.pop('ambient', '0') == '1', conf=kw, **known).convert('RGB')


if __name__ == '__main__':
    face, out, *specs = sys.argv[1:]
    cell = 480
    if specs and specs[0].startswith('cell='):
        cell = int(specs.pop(0)[5:])
    specs = specs or ['']
    with ProcessPoolExecutor(min(3, len(specs))) as ex:
        ims = list(ex.map(one, [(face, cell, s) for s in specs]))
    cols = len(ims) if len(ims) < 5 else (len(ims) + 1) // 2
    sheet = Image.new('RGB', (cols * (cell + 6), -(-len(ims) // cols) * (cell + 6)), (45, 45, 48))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * (cell + 6), (i // cols) * (cell + 6)))
    sheet.save(out)
