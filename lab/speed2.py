#!/usr/bin/env python3
"""Can anything on a watch face move more than 15 times a second? Films small scenes. speed2.py <shard> <shards>"""
import os, re, shutil, subprocess, sys, time
import numpy as np
from PIL import Image
shard, shards = int(sys.argv[1]), int(sys.argv[2])
src = open('lab/shoot.py', encoding='utf-8').read().split('\nrows = []')[0].replace('tour, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])', '')
exec(src)
MS = '[SECOND_MILLISECOND]'


def box(row, inner):
    return f'<Group name="r{row}" x="0" y="0" width="480" height="480">{inner}<PartDraw x="0" y="{[90, 220, 350][row]}" width="30" height="40"><Rectangle x="0" y="0" width="30" height="40"><Fill color="#ffffffff"/></Rectangle></PartDraw></Group>'


by = lambda row, v: box(row, f'<Transform target="x" value="{v}"/>')
ms = lambda row: by(row, f'70 + 300 * fract({MS} / 3)')
anim = lambda row, f=30: box(row, f'<Transform target="x" value="60 + 100 * ([SECOND] % 4)"><Animation duration="1" interpolation="LINEAR" fps="{f}"/></Transform>')
hand = '<AnalogClock x="0" y="0" width="480" height="480"><SecondHand resource="wand" x="235" y="270" width="10" height="200" pivotX="0.5" pivotY="-0.15"><Sweep frequency="SYNC_TO_DEVICE"/></SecondHand></AnalogClock>'
part = lambda w, inner: f'<PartAnimatedImage x="60" y="90" width="{w}" height="40"><AnimationController play="ON_VISIBLE" repeat="TRUE" loopCount="0"/>{inner}</PartAnimatedImage>'
seq = lambda n: part(360, f'<SequenceImages loopCount="1" frameRate="{n}">' + ''.join(f'<Image resource="sq{i}"/>' for i in range(0, 60, 60 // n)) + '</SequenceImages>')
webp = lambda n: part(360, f'<AnimatedImage resource="mv{n}" format="WEBP"/>')
T = {
    'ms': ms(0), 'milli': by(0, '70 + 300 * [MILLISECOND] / 1000'), 'utc': by(0, '70 + 300 * fract([UTC_TIMESTAMP] / 3000)'),
    'inday': by(0, '70 + 300 * fract([SECONDS_IN_DAY] / 3)'), 'epoch': by(0, '70 + 300 * fract([SECONDS_SINCE_EPOCH] / 3)'),
    'seq30': seq(30), 'seq60': seq(60), 'webp30': webp(30), 'webp60': webp(60),
    'webp30-ms-hand': webp(30) + ms(1) + hand, 'webp60-anim-hand': webp(60) + anim(1) + hand, 'seq30-ms-hand': seq(30) + ms(1) + hand,
    'ms-anim': ms(0) + anim(1), 'ms-hand': ms(0) + hand, 'anim-hand': anim(0) + hand, 'milli-ms-anim': by(0, '70 + 300 * [MILLISECOND] / 1000') + ms(1) + anim(2),
}
fr = [Image.fromarray(np.pad(np.full((40, 30), 255, np.uint8), ((0, 0), (int(330 * i / 60), 330 - int(330 * i / 60))))).convert('RGB') for i in range(60)]
setup(); first = True
for i, (name, body) in list(enumerate(T.items()))[shard::shards]:
    shutil.rmtree('tmpface', ignore_errors=True); shutil.copytree('Zz-Probe', 'tmpface'); res = 'tmpface/app/src/main/res'
    for k, im in enumerate(fr): im.save(f'{res}/drawable-nodpi/sq{k}.png')
    for n in (30, 60): fr[0].save(f'{res}/drawable-nodpi/mv{n}.webp', save_all=True, append_images=fr[60 // n::60 // n], duration=round(1000 / n), loop=0, lossless=True)
    Image.new('RGB', (10, 200), 'white').save(f'{res}/drawable-nodpi/wand.png')
    wf = f'{res}/raw/watchface.xml'; x = open(wf, encoding='utf-8').read()
    open(wf, 'w', encoding='utf-8').write(re.sub(r'(<Scene[^>]*>).*(</Scene>)', lambda m: m[1] + body + m[2], x, flags=re.S))
    pkg = f'lab.w{i}'
    r = subprocess.run([sys.executable, 'lab/pack.py', 'tmpface', 'f.apk', pkg], capture_output=True, text=True)
    if r.returncode: print(f'{name}: pack failed {r.stderr[-600:]}'); continue
    adb('install', '-r', '--no-incremental', 'f.apk', t=60); clock('2026-06-17', '10:08:06')
    ok = sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')
    if first:
        first = False
        for k in ('SLEEP', 'WAKEUP'): sh(f'input keyevent KEYCODE_{k}'); time.sleep(2)
    time.sleep(6); sh('input keyevent KEYCODE_WAKEUP'); home(); time.sleep(2)
    sh('dumpsys SurfaceFlinger --timestats -clear -enable'); t0 = time.time(); time.sleep(5); dt = time.time() - t0
    n = max([int(v) for v in re.findall(r'totalFrames = (\d+)', sh('dumpsys SurfaceFlinger --timestats -dump'))], default=0)
    adb('shell', 'screenrecord', '--time-limit', '5', '--bit-rate', '12000000', '/sdcard/w.mp4', t=20); adb('pull', '/sdcard/w.mp4', f'shots/{name}.mp4')
    print(f'SPEED {name:18} {"ok" if "result=1" in ok else "NOT SET"} fps {n / dt:5.1f}', flush=True)
