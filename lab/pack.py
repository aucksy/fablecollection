#!/usr/bin/env python3
"""Pack one watch face folder into an installable APK in about a second (aapt2 + apksigner).

  pack.py <FaceDir> <out.apk> <package> [key=value ...]

key=value overrides the defaultValue of a user configuration, so any theme can be photographed.
Runs in the cloud lab only.
"""
import glob, os, re, shutil, subprocess, sys, tempfile

face, out, pkg, sets = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
sdk = os.environ['ANDROID_HOME']
vkey = lambda p: [int(n) for n in re.findall(r'\d+', os.path.basename(p))]
bt = sorted(glob.glob(f'{sdk}/build-tools/*'), key=vkey)[-1]
jars = sorted(glob.glob(f'{sdk}/platforms/android-3*/android.jar'), key=lambda p: vkey(os.path.dirname(p)))
jar = jars[-1]
main = f'{face}/app/src/main'

with tempfile.TemporaryDirectory() as t:
    shutil.copytree(f'{main}/res', f'{t}/res')
    wf = f'{t}/res/raw/watchface.xml'
    x = open(wf, encoding='utf-8').read()
    for s in sets:
        k, v = s.split('=', 1)
        tag = r'<(?:Color|List|Boolean)Configuration\b'
        done = 0
        for pat in (rf'({tag}[^>]*?\bid="{re.escape(k)}"[^>]*?\bdefaultValue=")[^"]*(")',
                    rf'({tag}[^>]*?\bdefaultValue=")[^"]*("[^>]*?\bid="{re.escape(k)}")'):
            x, n = re.subn(pat, rf'\g<1>{v}\g<2>', x)
            done += n
        if not done:
            sys.exit(f'{face}: no configuration "{k}"')
    open(wf, 'w', encoding='utf-8').write(x)

    m = open(f'{main}/AndroidManifest.xml', encoding='utf-8').read()
    m = re.sub(r'\spackage="[^"]*"', '', m)
    m = re.sub(r'<manifest\b', f'<manifest package="{pkg}"', m, count=1)
    m = m.replace('${applicationId}', pkg)
    open(f'{t}/M.xml', 'w', encoding='utf-8').write(m)

    def run(*a):
        subprocess.run(a, check=True)

    run(f'{bt}/aapt2', 'compile', '--dir', f'{t}/res', '-o', f'{t}/r.zip')
    run(f'{bt}/aapt2', 'link', '-I', jar, '--manifest', f'{t}/M.xml',
        '--min-sdk-version', '33', '--target-sdk-version', '35',
        '--version-code', '1', '--version-name', '1', '-o', f'{t}/u.apk', f'{t}/r.zip')
    run(f'{bt}/zipalign', '-f', '4', f'{t}/u.apk', f'{t}/a.apk')
    run(f'{bt}/apksigner', 'sign', '--ks', 'collection3-debug.keystore',
        '--ks-pass', 'pass:android', '--key-pass', 'pass:android', '--out', out, f'{t}/a.apk')
