"""bake.py <key> ...: cuts a sketch (forge/sketch) into parts: forge/art/<key>/*.png and parts.json. Needs Edge, not a server."""
import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
os.makedirs(tmp := os.path.join(tempfile.gettempdir(), 'forge-bake'), exist_ok=True)
fonts = os.path.join(HERE, 'sketch', 'fonts.css')
SHARES = 4


def page(k, n):
    url = 'file:///' + os.path.join(HERE, 'sketch', 'bake.html').replace('\\', '/').replace(' ', '%20') + f'?k={k}&part={n}/{SHARES}'
    for again in range(4):  # Edge now and then hangs, or gives the page too early
        dom = os.path.join(tmp, f'{k}{n}.html')  # a file, not a pipe: Edge's helpers keep a pipe open for minutes
        with open(dom, 'wb') as f:
            p = subprocess.Popen([EDGE, '--headless=new', '--disable-gpu', '--disable-extensions', '--allow-file-access-from-files', f'--user-data-dir={tmp}\\{k}{n}{again}', '--virtual-time-budget=20000', '--dump-dom', url],
                                 stdout=f, stderr=subprocess.DEVNULL)
            try:
                p.wait(25)
            except subprocess.TimeoutExpired:
                p.kill()
        with open(dom, 'rb') as f:
            m = re.search(rb'<pre>(.*?)</pre>', f.read(), re.S)
        if m:
            break
    else:
        raise SystemExit(f'{k} {n}: the page gave nothing')
    d = json.loads(html.unescape(m[1].decode()))
    if 'error' in d:
        raise SystemExit(f'{k} {n}: {d["error"]}')
    return d


for k in sys.argv[1:]:
    with ThreadPoolExecutor(SHARES) as pool:
        ds = list(pool.map(lambda n: page(k, n), range(SHARES)))
    d = ds[0]
    d['parts'] = [p for q in ds for p in q['parts']]
    out = os.path.join(HERE, 'art', k)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for p in d['parts']:
        with open(os.path.join(out, p['name'] + '.png'), 'wb') as f:
            f.write(base64.b64decode(p.pop('png')))
    with open(os.path.join(out, 'parts.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, indent=0)
    print(k, len(d['parts']), 'parts', sum(os.path.getsize(os.path.join(out, n)) for n in os.listdir(out)) // 1024, 'KB')
