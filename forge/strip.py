"""strip.py film.mp4 out.png [frames=24] [step=2]: a sheet of frames from the moment the picture starts to change."""
import sys

import cv2
import numpy as np

src, out = sys.argv[1:3]
n, step = (int(sys.argv[3]) if len(sys.argv) > 3 else 24), (int(sys.argv[4]) if len(sys.argv) > 4 else 2)
c = cv2.VideoCapture(src)
fr = []
while True:
    ok, im = c.read()
    if not ok:
        break
    fr.append(cv2.resize(im, (227, 227), interpolation=cv2.INTER_AREA))
print(len(fr), 'frames at', c.get(cv2.CAP_PROP_FPS))
d = [float(np.abs(fr[i].astype(int) - fr[i - 1]).mean()) for i in range(1, len(fr))]
s = next((i for i, v in enumerate(d) if v > 0.4), 0)
sel = (fr[max(0, s - 1)::step] + [np.zeros_like(fr[0])] * n)[:n]
cv2.imwrite(out, np.vstack([np.hstack(sel[i:i + 8]) for i in range(0, n, 8)]))
