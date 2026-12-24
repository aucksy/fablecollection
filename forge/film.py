"""film.py <face key> <hh:mm:ss> <seconds> <size> <out dir> [setting=value]: frames of a face at 15 a second, from its real watchface.xml."""
import glob, os, sys
from look import look, ROOT
key, start, secs, size, out, *conf = sys.argv[1:]
face = next(d for d in glob.glob(os.path.join(ROOT, 'Lucent-*')) if d.lower().endswith('-' + key))
h, m, s = map(int, start.split(':'))
os.makedirs(out, exist_ok=True)
for i in range(int(float(secs) * 15)):
    t = h * 3600 + m * 60 + s + i / 15
    look(face, size=int(size), time=f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}', conf=dict(c.split('=') for c in conf)).convert('RGB').save(f'{out}/{i:04d}.png')
