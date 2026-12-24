#!/usr/bin/env python3
"""How many pictures a second does the watch really draw, and what does each one cost?

  speed.py <shard> <shards>

Small test scenes and every Lucent face. For each: frames per second (SurfaceFlinger) and the processor time per frame.
The numbers of the emulator are not those of a watch, but its limits are the runtime's own, and the costs compare.
"""
import glob, os, re, shutil, subprocess, sys, time
shard, shards = int(sys.argv[1]), int(sys.argv[2])
src = open('lab/shoot.py', encoding='utf-8').read().split('\nrows = []')[0].replace('tour, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])', '')
exec(src)

MS = '[SECOND_MILLISECOND]'
rect = lambda inner, w=30, h=30: f'<Group name="g" x="0" y="0" width="480" height="480" pivotX="0.5" pivotY="0.5">{inner}<PartDraw x="225" y="40" width="{w}" height="{h}"><Rectangle x="0" y="0" width="{w}" height="{h}"><Fill color="#ffffffff"/></Rectangle></PartDraw></Group>'
hand = lambda f: f'<AnalogClock x="0" y="0" width="480" height="480"><SecondHand resource="preview" x="230" y="40" width="20" height="200" pivotX="0.5" pivotY="1"><Sweep frequency="{f}"/></SecondHand></AnalogClock>'
tick = lambda f: rect(f'<Transform target="angle" value="[SECOND] * 6"><Animation duration="1" interpolation="LINEAR" angleDirection="CLOCKWISE" fps="{f}"/></Transform>')
ms = rect(f'<Transform target="angle" value="{MS} * 6"/>')
TESTS = {
    't-still': rect(''), 't-tick': rect('<Transform target="angle" value="[SECOND] * 6"/>'), 't-ms': ms,
    't-hand15': hand(15), 't-handSync': hand('SYNC_TO_DEVICE'),
    't-anim15': tick(15), 't-anim30': tick(30), 't-anim60': tick(60),
    't-ms+anim30': ms + tick(30), 't-handSync+anim30': hand('SYNC_TO_DEVICE') + tick(30),
    't-msX60': ''.join(rect(f'<Transform target="angle" value="{MS} * 6 + {i}"/>', 4, 4) for i in range(60)),
    't-tilt': rect('<Transform target="x" value="[ACCELEROMETER_ANGLE_X]"/>'),
}
jobs = [(k, 'Zz-Probe', v) for k, v in TESTS.items()] + [(os.path.basename(f)[7:], f, None) for f in sorted(glob.glob('Lucent-*'))]
bloc = open('Lucent-Bloc/app/src/main/res/raw/watchface.xml', encoding='utf-8').read()
jobs += [('Bloc-nocanvas', 'Lucent-Bloc', ('raw', re.sub(r'<PartImage[^>]*MULTIPLY.*?</PartImage>', '', bloc, flags=re.S))),
         ('Bloc-notraffic', 'Lucent-Bloc', ('raw', bloc.replace('defaultValue="TRUE"', 'defaultValue="FALSE"')))]


def cpu():
    """Processor time so far of everything that draws the face, in ms."""
    t = {}
    for ln in sh("for p in $(ps -A -o PID,NAME | grep -iE 'watchface|dwf|surfaceflinger|wearable.app' | awk '{print $1}'); do cat /proc/$p/stat; done").splitlines():
        m = re.match(r'\d+ \((.*)\) \S (.*)', ln)
        if m:
            f = m[2].split(); t[m[1]] = t.get(m[1], 0) + (int(f[10]) + int(f[11])) * 10
    return t


setup()
first = True
for i, (name, face, body) in list(enumerate(jobs))[shard::shards]:
    shutil.rmtree('tmpface', ignore_errors=True); shutil.copytree(face, 'tmpface')
    wf = 'tmpface/app/src/main/res/raw/watchface.xml'
    if body:
        x = open(wf, encoding='utf-8').read()
        x = body[1] if isinstance(body, tuple) else re.sub(r'(<Scene[^>]*>).*(</Scene>)', lambda m: m[1] + body + m[2], x, flags=re.S)
        open(wf, 'w', encoding='utf-8').write(x)
    pkg = f'lab.v{i}'
    r = subprocess.run([sys.executable, 'lab/pack.py', 'tmpface', 'f.apk', pkg], capture_output=True, text=True)
    if r.returncode: print(f'{name}: pack failed {r.stderr[-600:]}'); continue
    adb('install', '-r', '--no-incremental', 'f.apk', t=60)
    clock('2026-06-17', '10:08:06')
    res = sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')
    if first:
        for k in ('SLEEP', 'WAKEUP'): sh(f'input keyevent KEYCODE_{k}'); time.sleep(2)
    time.sleep(6); sh('input keyevent KEYCODE_WAKEUP'); home(); time.sleep(3)
    adb('logcat', '-c')
    sh('dumpsys SurfaceFlinger --timestats -clear -enable'); a = cpu(); t0 = time.time()
    time.sleep(10)
    b = cpu(); dt = time.time() - t0; st = sh('dumpsys SurfaceFlinger --timestats -dump'); cap(name)
    layers = [(int(m[2]), m[1]) for m in re.finditer(r'layerName = (.*?)\n.*?totalFrames = (\d+)', st, re.S)]
    n = max(layers, default=(0, '?'))
    used = {k: b[k] - a.get(k, 0) for k in b}
    print(f'SPEED {name:18} {"ok" if "result=1" in res else "NOT SET"} fps {n[0] / dt:5.1f}  layer {n[1][-60:]} | cpu ms/s ' + ' '.join(f'{k}={v / dt:.0f}' for k, v in sorted(used.items(), key=lambda q: -q[1]) if v), flush=True)
    if first:
        first = False
        print(st[:1500]); print(sh("ps -A -o PID,NAME | grep -iE 'watchface|dwf|wear' ")); print(sh("dumpsys package com.google.wear.watchface.runtime | grep -E 'versionName|path' "))
    for ln in sh("logcat -d | grep -iE 'FrameTimer|frame.?rate|DWF' | grep -v WeatherProvider | tail -4").splitlines(): print('    ', ln[:230])
