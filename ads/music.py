"""ads.music: three small pieces, played with recorded instruments (VSCO 2 Community Edition, CC0: free for everyone).
   python ads/music.py out/    -> atelier.wav day.wav close.wav, a picture of the sound and a report"""
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy import signal
from scipy.ndimage import map_coordinates

SR, H = 48000, os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
INST = {'piano': 'Keys/Upright Nr1/', 'harp': 'Strings/Harp/', 'cello': 'Strings/Cello Section/', 'violins': 'Strings/Violin Section/', 'violas': 'Strings/Viola Section/',
        'solo': 'Strings/Solo Violin/', 'bass': 'Strings/Solo Contrabass/', 'glock': 'Percussion/Glock/'}
RANGE = {'piano': (20, 108), 'harp': (24, 100), 'cello': (36, 76), 'violins': (55, 96), 'violas': (48, 88), 'solo': (55, 100), 'bass': (24, 60), 'glock': (70, 110)}
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def midi(s):
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', s)
    return STEP[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def fetch(paths, d='/tmp/vsco'):
    """All sounds in one go from the public store of the library (git, not hundreds of web calls)."""
    g = lambda *a, **k: subprocess.run(['git', '-C', d, *a], check=True, **k)
    if not os.path.isdir(d + '/.git'):
        subprocess.run(['git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--no-checkout', 'https://github.com/sgossner/VSCO-2-CE.git', d], check=True)
    g('checkout', 'HEAD', '--pathspec-from-file=-', input='\n'.join(paths).encode(), env={**os.environ, 'GIT_LITERAL_PATHSPECS': '1'})


def load(path):
    f = os.path.join('/tmp/vsco', path)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    e = np.abs(x).max(1)
    a = int(np.argmax(e > 0.06 * e.max()))
    return x[max(0, a - 96):] / (e.max() + 1e-9)


def pitch(x, guess):
    """Cents away from the note `guess`, and how sure (0..1), by the sum of overtones."""
    y = x[int(.06 * SR):int(1.2 * SR)].mean(1)
    n = 1 << 18
    S = np.abs(np.fft.rfft(y * np.hanning(len(y)), n))
    f = np.arange(len(S)) * SR / n
    c = np.arange(-90, 91, 3)
    base = hz(guess) * 2 ** (c / 1200)
    sc = sum(np.interp(base * k, f, S) / k ** 0.5 for k in range(1, 7))
    odd = sum(np.interp(base * k / 2, f, S) / k ** 0.5 for k in (1, 3, 5))
    return int(c[np.argmax(sc)]), float(sc.max()), float(odd.max())


class Player:
    def __init__(self, name, paths):
        self.s = []
        lo, hi = RANGE[name]
        with ThreadPoolExecutor(8) as ex:
            for p, x in zip(paths, ex.map(load, paths)):
                b = os.path.basename(p)
                n = midi(re.search(r'_([A-G]#?-?\d)', b)[1])
                loud = 2 if re.search(r'_(f|v3)[_.]', b) else 1 if re.search(r'_(mf|v2|medium)[_.]', b) else 0
                self.s.append([n, loud, x, p])
        # which octave do the names mean? the loudest answer of three wins, one vote a sample
        vote = {o: 0 for o in (-12, 0, 12)}
        for n, _, x, _ in self.s:
            r = {o: pitch(x, n + o) for o in vote}
            best = max(vote, key=lambda o: r[o][1] - 0.7 * r[o][2])
            vote[best] += 1
        off = max(vote, key=vote.get)
        rep = []
        for q in self.s:
            q[0] += off
            c, sure, _ = pitch(q[2], q[0])
            q.append(c if abs(c) < 85 else 0)
            rep.append(c)
        print(name, len(self.s), 'samples, votes', vote, 'cents', sorted(rep)[len(rep) // 2], 'worst', max(rep, key=abs))

    def note(self, m, dur, vel=0.6, attack=0.0, release=0.35):
        want = 2 if vel > .8 else 1 if vel > .45 else 0
        n, l, x, p, c = min(self.s, key=lambda q: (abs(q[0] - m) * 2 + abs(q[1] - want)))
        rate = 2 ** ((m - n - c / 100) / 12)
        L = min(int((dur + release * 3) * SR), int(len(x) / rate) - 2)
        pos = np.arange(L) * rate
        y = np.stack([map_coordinates(x[:, k], [pos], order=1, mode='nearest') for k in (0, 1)], 1)
        t = np.arange(L) / SR
        env = np.where(t < dur, 1, np.exp(-(t - dur) / release))
        if attack:
            env = env * np.clip(t / attack, 0, 1) ** 1.2
        env[-400:] *= np.linspace(1, 0, 400)
        return y * (env * vel)[:, None]


class Mix:
    def __init__(self, secs):
        self.n = int(secs * SR)
        self.dry, self.wet = np.zeros((self.n, 2)), np.zeros((self.n, 2))

    def add(self, t, y, gain=1.0, pan=0.0, room=0.3):
        a = int(t * SR)
        y = y[: self.n - a] * gain
        if y.ndim == 1:
            y = np.stack([y, y], 1)
        g = np.array([math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)]) * 1.414
        self.dry[a:a + len(y)] += y * g
        self.wet[a:a + len(y)] += y * g * room

    def out(self, decay=2.6, drive=1.0, deep=1.0, air=0.0, fade=1.6, walk=None):
        r = np.random.default_rng(3)
        n = int(decay * 1.4 * SR)
        t = np.arange(n) / SR
        ir = np.zeros((n, 2))
        for lo, hi, d in ((120, 700, 1.0), (700, 3000, 0.75), (3000, 9000, 0.38)):   # highs die first, as in a hall
            b = signal.butter(2, [lo, hi], 'band', fs=SR, output='sos')
            ir += signal.sosfilt(b, r.normal(size=(n, 2)), axis=0) * np.exp(-6.9 * t / (decay * d))[:, None]
        ir *= np.clip(t / 0.03, 0, 1)[:, None]
        ir = np.vstack([np.zeros((int(.022 * SR), 2)), ir])
        ir /= np.sqrt((ir ** 2).sum(0).mean())
        w = np.stack([signal.fftconvolve(self.wet[:, k], ir[:, k])[:self.n] for k in (0, 1)], 1)
        y = self.dry + w
        y = signal.sosfilt(signal.butter(2, 28, 'high', fs=SR, output='sos'), y, axis=0)
        lo = signal.sosfiltfilt(signal.butter(2, 130, 'low', fs=SR, output='sos'), y, axis=0)     # a phone cannot play the deep notes: they must not eat the loudness
        hi = signal.sosfiltfilt(signal.butter(1, 1800, 'high', fs=SR, output='sos'), y, axis=0)
        y = y - (1 - deep) * lo + air * hi
        y /= np.abs(y).max()
        y = np.tanh(y * drive) / np.tanh(drive)
        if walk:        # the music walks away: a line of (second, dB, highest tone), with no step in it
            t = np.arange(len(y)) / SR
            T, D, C = (np.array(v, float) for v in zip(*walk))
            out = np.zeros_like(y)
            for i, c in enumerate(C):
                w = np.interp(t, T, np.eye(len(T))[i])[:, None]
                out += w * (y if c >= 16000 else signal.sosfiltfilt(signal.butter(1, c, 'low', fs=SR, output='sos'), y, axis=0))
            y = out * (10 ** (np.interp(t, T, D) / 20))[:, None]
            fade = .3
        k = int(fade * SR)
        y[-k:] *= (np.cos(np.linspace(0, math.pi, k)) * .5 + .5)[:, None]
        return y


def lowpass(y, f):
    return signal.sosfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), y, axis=0)


def boom(f0=46, d=0.9, bend=1.6):
    t = np.arange(int(d * 3 * SR)) / SR
    f = f0 * (1 + bend * np.exp(-t / 0.028))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (d * .42)) * np.clip(t / .003, 0, 1)


def tick(f=5200, d=0.012, seed=0):
    t = np.arange(int(.09 * SR)) / SR
    n = np.random.default_rng(seed).normal(size=len(t))
    b = signal.butter(2, [f * .75, f * 1.3], 'band', fs=SR, output='sos')
    return signal.sosfilt(b, n) * np.exp(-t / d)


N = lambda s: [midi(x) for x in s.split()]


MORE = [('G1', 'Bb3 D4 F4 A4'), ('A1', 'G3 C4 E4 B4'), ('F1', 'A3 C4 E4 G4'), ('D2', 'A3 C4 E4 F4'), ('Bb1', 'A3 D4 F4 C5')]


def atelier(P, more=0, end='A'):
    """120 a minute. A deep slow house pulse, plucked bass, veiled piano, strings that open. more = bars of two seconds put in after the second bar.
    The name comes at 11.6 + z. end A: the same beat goes on and walks away into the dark. end B: it comes home, and the parts leave one by one. Neither has a new hit or a stop."""
    z = 2.0 * more
    m = Mix(18 + int(z))
    home = 12 + z
    stay = lambda t: 1.0 if end == 'A' or t < home - 1 else .80 ** ((t - home + 1) / .5)     # how much of the beat is still there
    for k in range(36 + 4 * more):
        t0 = k * .5
        m.add(t0, boom(47, .42), .62 * stay(t0), 0, .03)
        for j, v in enumerate((.35, .16, .8, .2)):
            if k > 1 or j == 2:
                m.add(t0 + j * .125 + (.012 if j % 2 else 0), tick(8200, .010 if j != 2 else .024, k * 4 + j), v * .22 * stay(t0), .25, .08)
    for k in range(4, 36 + 4 * more, 2):
        m.add(k * .5 + .5, tick(2300, .030, 90 + k), .28 * stay(k * .5) ** 1.5, -.1, .35)
    ch = [('D2', 'A3 C4 E4 F4'), ('Bb1', 'A3 D4 F4 C5'), ('G1', 'Bb3 D4 F4 A4'), ('A1', 'G3 C4 E4 B4'), ('D2', 'A3 C4 E4 F4 A4'), ('Bb1', 'A3 D4 F4 C5')]
    ch[2:2] = MORE[:more]
    n = len(ch)
    ch += [('G1', 'Bb3 D4 F4 A4'), ('A1', 'G3 C4 E4 A4'), ('D2', 'A3 C4 E4 F4 A4')] if end == 'A' else [('D2', 'A3 C4 E4 A4 C5')] * 3
    for i, (root, top) in enumerate(ch):
        t0, r = i * 2.0, midi(root)
        for b, up, v in ((0, 0, .9), (.75, 0, .6), (1.0, 12, .55), (1.625, 7, .6)):
            m.add(t0 + b, P['bass'].note(r + up, .32, v), .72 * stay(t0 + b), 0, .06)
        for b, v in ((.25, .55), (1.0, .42), (1.375, .50)):
            for j, q in enumerate(N(top)):
                m.add(t0 + b + j * .006, lowpass(P['piano'].note(q, .22, v, release=.18), 3400), .42 * stay(t0 + b), (j - 1.5) * .22, .42)
        lift = .22 + .05 * min(i, n - 1) * 6 / (6 + more)
        if end == 'B' and i >= n:        # one long chord under it, in the same place as the strings before it, coming in while they go
            if i == n:
                for q in N(top)[-2:]:
                    m.add(t0 - .35, P['violins'].note(q + 12, 6.0, .5, attack=.9, release=1.2), lift * .85, .35, .7)
                m.add(t0 - .35, P['cello'].note(r + 12, 6.0, .5, attack=.9, release=1.2), lift * 1.1, -.35, .5)
            continue
        slow = 1.0 if i == n - 1 and end == 'B' else .5
        for q in N(top)[-2:]:
            m.add(t0, P['violins'].note(q + 12, 2.0, .5, attack=.5, release=slow), lift * .85, .35, .7)
        m.add(t0, P['cello'].note(r + 12, 2.0, .5, attack=.35, release=slow), lift * 1.1, -.35, .5)
    walk = [(0, 0, 16000), (10, 0, 16000), (12, -3.5, 7000), (14, -9.5, 3000), (16, -19, 1300), (17.3, -34, 700), (17.95, -62, 500)] if end == 'A' else \
           [(0, 0, 16000), (11.5, 0, 16000), (13.5, -3, 9000), (15, -8, 5000), (16.2, -15, 2800), (17.2, -27, 1600), (17.95, -60, 900)]
    return m.out(2.8, 1.2, .42, .5, walk=[(t + (z if t else 0), d, c) for t, d, c in walk])


def day(P):
    """80 a minute. Soft piano, a cello line, and small bells when the stars come."""
    m = Mix(15)
    e = .375
    bars = [N('D3 A3 E4 F#4 A4 F#4 E4 A3'), N('B2 F#3 D4 E4 F#4 E4 D4 F#3'), N('G2 D3 B3 D4 F#4 D4 B3 D3'), N('A2 E3 B3 D4 E4 D4 B3 E3')]
    for i, b in enumerate(bars):
        for j, q in enumerate(b):
            m.add(i * 3 + j * e + .004 * (j % 3), lowpass(P['piano'].note(q, 1.5, .50 if j else .62, release=.6), 2400 + 500 * i), .52, (j % 4 - 1.5) * .16, .55)
        m.add(i * 3, lowpass(P['piano'].note(b[0] - 12, 2.8, .5, release=.6), 1500), .50, 0, .4)
    for t, n, d, v in ((3.0, 'F#3', 1.5, .5), (4.5, 'E3', .75, .45), (5.25, 'D3', .75, .45), (6.0, 'B3', 2.2, .6), (8.25, 'A3', .75, .5), (9.0, 'G3', 1.5, .55), (10.5, 'E3', 1.4, .5), (12.0, 'F#3', 2.6, .5)):
        m.add(max(0, t - .07), P['cello'].note(midi(n), d + .10, v, attack=.16, release=.30), .74, -.25, .55)
    for t, ns, d in ((6, 'D5 F#5', 3), (9, 'D5 E5', 3), (12, 'D5 A5', 2.4)):
        for q in N(ns):
            m.add(t, P['violins'].note(q, d, .45, attack=.9, release=.7), .20, .4, .85)
    for t, n in ((9.75, 'A5'), (10.5, 'E6'), (11.25, 'B5'), (12.0, 'F#6'), (12.75, 'A6'), (13.5, 'E6')):
        m.add(t, P['glock'].note(midi(n), 1.2, .5, release=.6), .13, .45, 1.0)
    for j, q in enumerate(N('D2 A2 D3 A3 E4 F#4 A4')):
        m.add(12 + j * .05, lowpass(P['piano'].note(q, 2.6, .5, release=.8), 3000), .46, (j - 3) * .12, .75)
    for j, q in enumerate(N('D4 E4 F#4 A4 D5 E5')):
        m.add(.02 + j * .07, P['harp'].note(q, 1.5, .5, release=.8), .20, .3, .8)
    return m.out(3.4, .5, 1.0, .9)


def close(P):
    """Cuts every 2.4 s, a low note under each. Harp, one violin, and the fine tick of a watch."""
    m = Mix(15)
    ch = [('D2', 'D3 A3 D4 F4 A4 F4 D4 A3'), ('Bb1', 'D3 Bb3 D4 F4 Bb4 F4 D4 Bb3'), ('G1', 'D3 Bb3 D4 G4 A4 G4 D4 Bb3'), ('A1', 'E3 A3 D4 E4 A4 E4 C#4 A3')]
    for i, (r, arp) in enumerate(ch):
        t0 = i * 2.4
        m.add(t0, boom(41, 1.1, .8), .50, 0, .2)
        m.add(t0, P['bass'].note(midi(r), 1.6, .9, release=.7), .62, 0, .25)
        m.add(t0, P['cello'].note(midi(r) + 12, 2.3, .5, attack=.10, release=.35), .55, -.3, .55)
        m.add(t0, P['violas'].note(N(arp)[2], 2.3, .4, attack=.4, release=.35), .26, .15, .7)
        for j, q in enumerate(N(arp)):
            m.add(t0 + j * .3, P['harp'].note(q, 1.4, .75 if j % 4 == 0 else .5, release=.7), .50, .25 - .06 * j, .6)
    for t, n, d, v in ((2.4, 'A4', 2.3, .45), (4.8, 'Bb4', 1.2, .5), (6.0, 'D5', 1.15, .55), (7.2, 'E5', 1.2, .6), (8.4, 'C#5', 1.15, .55), (9.6, 'D5', 3.2, .55)):
        m.add(max(0, t - .06), P['solo'].note(midi(n), d + .08, v, attack=.14, release=.25), .36, .1, .75)
    for k in range(25):
        m.add(k * .6, tick(6100 if k % 2 else 5200, .008, k), .20 if k < 20 else .20 * (1 - (k - 19) / 7), -.3, .25)
    m.add(9.6, boom(36.7, 2.0, .8), .72, 0, .25)
    m.add(9.6, P['bass'].note(midi('D2'), 2.6, .9, release=.9), .55, 0, .3)
    m.add(9.6, P['cello'].note(midi('D3'), 3.0, .5, attack=.10, release=.8), .50, -.3, .7)
    for j, q in enumerate(N('D3 A3 D4 F4 A4 D5 E5')):
        m.add(9.6 + j * .075, P['harp'].note(q, 3.0, .6, release=1.0), .44, .3 - .1 * j, .8)
    return m.out(3.0, .75, .55, .5)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    allp = [p for p in open(os.path.join(H, 'samples.txt')).read().split('\n') if p]
    fetch(allp)
    P = {k: Player(k, [p for p in allp if p.startswith(d)]) for k, d in INST.items()}
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(5, 2, figsize=(16, 16))
    for i, (n, f) in enumerate((('atelier', atelier), ('atelier-B', lambda P: atelier(P, 0, 'B')), ('day', day), ('close', close), ('store', lambda P: atelier(P, 5)))):
        y = f(P)
        raw = os.path.join(OUT, n + '.raw')
        y.astype('<f4').tofile(raw)
        src = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw]
        o = subprocess.run(['ffmpeg', '-hide_banner', *src, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
        j = json.loads(o[o.rindex('{'):o.rindex('}') + 1])
        af = f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, '-af', af, '-ar', str(SR), '-c:a', 'pcm_s24le', os.path.join(OUT, n + '.wav')], check=True)
        os.remove(raw)
        print(n, 'was', j['input_i'], 'LUFS, range', j['input_lra'], 'seconds', len(y) / SR, 'clipped', int((np.abs(y) > .999).sum()))
        t = np.arange(0, len(y), 200) / SR
        ax[i][0].plot(t, y[::200, 0], lw=.4); ax[i][0].set_title(n)
        ax[i][1].specgram(y.mean(1), NFFT=8192, noverlap=6144, Fs=SR, vmin=-130); ax[i][1].set_ylim(20, 4000); ax[i][1].set_yscale('log')
    plt.tight_layout(); plt.savefig(os.path.join(OUT, 'sound.png'), dpi=70)
