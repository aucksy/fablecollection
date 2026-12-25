"""go.py <face> [look settings ...]: draws one face and one sheet to judge it by. Two at a time on this laptop, the others wait.

  python forge/go.py koi                    runs forge/koi.py, checks the rules, writes _look/koi.png
  python forge/go.py koi "water=2" "time=06:20:10 water=3"      the same, with your own looks in the lower row
  python forge/go.py koi only "time=22:00:00 ambient=1"         draws again without a new build

The sheet: top row 10:08:36 awake (big), at rest (big). Middle: eight moments, half a second apart, over a new minute.
QUICK=1 leaves out the middle row. Lower row: looks. All pictures are of the real watchface.xml.
"""
import glob
import msvcrt
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def take():
    """One of two places to work. Windows gives a place back by itself when a run is stopped."""
    os.makedirs(os.path.join(ROOT, '_look'), exist_ok=True)
    slots = [open(os.path.join(ROOT, '_look', f'.slot{i}'), 'a+') for i in (0, 1)]
    while True:
        for h in slots:
            try:
                h.seek(0)
                msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1)
                return h
            except OSError:
                pass
        time.sleep(1)


def sheet(face, out, specs):
    from PIL import Image
    from look import look
    B, S, L = 480, 118, 236
    if os.environ.get('QUICK'):  # no row of eight moments
        S = 0
    im = Image.new('RGB', (2 * B, B + S + L * -(-max(1, len(specs)) // 4)), (45, 45, 48))

    def one(size, spec):
        kw = dict(p.split('=', 1) for p in spec.split())
        known = {k: kw.pop(k) for k in ('time', 'date', 'tilt') if k in kw}
        return look(face, size=size - 4, ambient=kw.pop('ambient', '0') == '1', conf=kw, **known).convert('RGB')
    im.paste(one(B, ''), (0, 0))
    im.paste(one(B, 'ambient=1'), (B, 0))
    for i in range(8 if S else 0):
        t = 58.25 + i * 0.5
        im.paste(one(S, f'time=10:{8 + int(t // 60):02d}:{t % 60:05.2f}'), (i * 120, B))
    for i, s in enumerate(specs):
        im.paste(one(L, s), (i % 4 * 240, B + S + i // 4 * L))
    im.save(out)


if __name__ == '__main__':
    key, *specs = sys.argv[1:]
    only = specs[:1] == ['only']
    lock = take()
    try:
        if not only:
            r = subprocess.run([sys.executable, os.path.join(HERE, key + '.py')], capture_output=True, text=True, cwd=HERE)
            print(r.stdout[-3000:], r.stderr[-3000:])
            if r.returncode:
                sys.exit(1)
        face = next(d for d in glob.glob(os.path.join(ROOT, 'Lucent-*')) if d.lower().endswith('-' + key))
        sheet(face, os.path.join(ROOT, '_look', key + '.png'), specs[only:] or ['time=22:47:03', 'time=06:20:20', 'time=16:55:50', 'time=12:00:00.5'])
        print('sheet: _look/' + key + '.png')
    finally:
        lock.close()
