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

HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
os.makedirs(tmp := os.path.join(tempfile.gettempdir(), 'forge-bake'), exist_ok=True)
fonts = os.path.join(HERE, 'sketch', 'fonts.css')
for k in sys.argv[1:]:
    url = 'file:///' + os.path.join(HERE, 'sketch', 'bake.html').replace('\\', '/').replace(' ', '%20') + '?k=' + k
    r = subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--allow-file-access-from-files', f'--user-data-dir={tmp}\\{k}', '--virtual-time-budget=20000', '--dump-dom', url],
                       capture_output=True, timeout=110)
    m = re.search(rb'<pre>(.*?)</pre>', r.stdout, re.S)
    if not m:
        sys.exit(f'{k}: the page gave nothing\n{r.stderr[-800:]}')
    d = json.loads(html.unescape(m[1].decode()))
    if 'error' in d:
        sys.exit(f'{k}: {d["error"]}')
    out = os.path.join(HERE, 'art', k)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for p in d['parts']:
        with open(os.path.join(out, p['name'] + '.png'), 'wb') as f:
            f.write(base64.b64decode(p.pop('png')))
    with open(os.path.join(out, 'parts.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, indent=0)
    print(k, len(d['parts']), 'parts', sum(os.path.getsize(os.path.join(out, n)) for n in os.listdir(out)) // 1024, 'KB')
