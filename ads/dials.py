"""ads.dials: draws the dial of each frame. python ads/dials.py work.json out/   -> out/<n>.png and out/index.json"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(os.path.dirname(H), 'forge')]
import numpy as np
import shots


def state(kind, name, f):
    return shots.REELS[name][0](f) if kind == 'reel' else shots.STILLS[name][0]


def one(a):
    from look import look
    n, (d, size), out = a
    im = look('Lucent-' + d['face'], time=d['time'], tilt=d['tilt'], size=size, conf={k: str(v) for k, v in d['conf'].items()}, ambient=bool(d.get('ambient')))
    p = os.path.join(out, f'{n}.png')
    im.save(p, compress_level=1)
    v = np.asarray(im, np.float32)[: int(size * 0.55), int(size * .2): int(size * .8)] / 255   # the sky: the upper half
    return n, p, [float(c) for c in (v ** 2.2).mean((0, 1))]


if __name__ == '__main__':
    work, out = json.load(open(sys.argv[1])), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    seen, todo, idx = {}, [], {}
    for w in work:
        st = state(*w)
        key = json.dumps([st['dial'], st['size']], sort_keys=True)
        if key not in seen:
            seen[key] = len(todo)
            todo.append((len(todo), (st['dial'], st['size']), out))
        idx['/'.join(map(str, w))] = seen[key]
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        res = {n: (p, c) for n, p, c in ex.map(one, todo)}
    json.dump({k: res[n] for k, n in idx.items()}, open(os.path.join(out, 'index.json'), 'w'))
    print(len(work), 'frames,', len(todo), 'dials')
