#!/usr/bin/env python3
"""Photograph faces on the running emulator.

  shoot.py <tour file> <shard> <shards>

Each tour line:  name | FaceDir | config overrides | options
  overrides:  theme=2 pureBlack=TRUE
  options:    time=22:14:05  date=2026-06-17  tilt=3:2:9  aod=0  batt=34  wait=8  wake=1
Every shot writes shots/<name>.png (awake) and shots/<name>~aod.png (ambient).
wake=1 also films the watch as it wakes: shots/<name>~wake.png is a sheet of frames, 0.1 s apart.
"""
import calendar, os, re, subprocess, sys, time

tour, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.makedirs('shots', exist_ok=True)


def adb(*a, t=25, out=False):
    try:
        r = subprocess.run(['adb', *a], timeout=t, capture_output=True)
        return r.stdout if out else r.stdout.decode(errors='replace').strip()
    except subprocess.TimeoutExpired:
        print('timeout', a)
        return b'' if out else ''


def sh(c, **k):
    return adb('shell', c, **k)


def cap(name):
    for _ in range(3):
        png = adb('exec-out', 'screencap', '-p', out=True)
        if png[:4] == b'\x89PNG':
            open(f'shots/{name}.png', 'wb').write(png)
            return
        time.sleep(1)
    print('::warning::no picture for', name)


def clock(date, hms):
    y, m, d = map(int, date.split('-'))
    h, mi, s = (list(map(int, hms.split(':'))) + [0])[:3]
    sh(f'cmd alarm set-time {calendar.timegm((y, m, d, h, mi, s)) * 1000}')


def setup():
    for c in ('settings put global device_provisioned 1', 'settings put secure user_setup_complete 1',
              'dumpsys battery unplug', 'dumpsys battery set status 3', 'dumpsys battery set level 78',
              'settings put global auto_time 0', 'cmd alarm set-timezone UTC',
              'settings put global ambient_enabled 1', 'settings put secure doze_always_on 1',
              'settings put system screen_off_timeout 1800000', 'settings put global heads_up_notifications_enabled 0'):
        sh(c)
    time.sleep(4)
    home()


def home():
    """Leave the first-run and charging screens. Returns when the watch face is on top."""
    for _ in range(12):
        top = sh('dumpsys activity activities | grep -m1 topResumedActivity')
        if top and not re.search('charging|setup|oobe|hello|welcome|provision|retail', top, re.I):
            return
        print('   not home yet:', top[-90:])
        sh('input keyevent KEYCODE_HOME')
        time.sleep(1.5)


def film(name):
    p = subprocess.Popen(['adb', 'shell', 'screenrecord', '--time-limit', '4', '--bit-rate', '16000000', '/sdcard/w.mp4'])
    time.sleep(1.0)
    sh('input keyevent KEYCODE_WAKEUP')
    p.wait(timeout=20)
    adb('pull', '/sdcard/w.mp4', 'w.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'w.mp4', '-vf', 'fps=10,scale=227:227,tile=10x4', '-frames:v', '1', f'shots/{name}~wake.png'])


rows = []
for ln in open(tour, encoding='utf-8'):
    ln = ln.split('#')[0].strip()
    if ln:
        rows.append([p.strip() for p in (ln + '|||').split('|')[:4]])
rows = rows[shard::shards]
setup()
bad = 0
for i, (name, face, conf, opts) in enumerate(rows):
    o = dict(p.split('=', 1) for p in opts.split())
    pkg = f'lab.s{shard}n{i}'
    r = subprocess.run([sys.executable, 'lab/pack.py', face, 'f.apk', pkg, *conf.split()], capture_output=True, text=True)
    if r.returncode:
        print(f'::error::{name}: pack failed\n{r.stdout}\n{r.stderr[-1500:]}')
        bad += 1
        continue
    print(name, adb('install', '-r', '--no-incremental', 'f.apk', t=60).splitlines()[-1:])
    clock(o.get('date', '2026-06-17'), o.get('time', '10:08:36'))
    sh(f"dumpsys battery set level {o.get('batt', 78)}")
    adb('emu', 'sensor', 'set', 'acceleration', o.get('tilt', '0:0:9.81'))
    adb('logcat', '-c')
    res = sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')
    if 'result=1' not in res:
        print(f'::error::{name}: not accepted: {res}')
        bad += 1
        continue
    time.sleep(float(o.get('wait', 5)))
    sh('input keyevent KEYCODE_WAKEUP')
    home()
    cap(name)
    for ln in sh("logcat -d | grep -iE 'DeclarativeWatchFace|DWF|wff' | grep -E ' [EW] '").splitlines()[:12]:
        print('   ', ln[:220])
    if o.get('aod', '1') == '1':
        sh('input keyevent KEYCODE_SLEEP')
        time.sleep(3.2)
        cap(name + '~aod')
        if o.get('wake'):
            film(name)
        sh('input keyevent KEYCODE_WAKEUP')
        time.sleep(0.8)
sys.exit(1 if bad else 0)
