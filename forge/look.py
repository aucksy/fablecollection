"""forge.look: draws a face's real watchface.xml on this laptop in seconds, so art can be judged and fixed fast.

  python look.py Lucent-Soleil out.png [time=10:08:36] [date=2026-06-17] [tilt=0] [size=454] [ambient=1] [dial=2 ...]

It covers the parts of Watch Face Format that our faces use. The lab photos stay the judge.
"""
import copy
import datetime
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOK = re.compile(r'\s*(?:(\d+\.?\d*|\.\d+)|(\[[^\]]+\])|("[^"]*")|(#[0-9a-fA-F]{6,8})|([A-Za-z_]\w*)|(<=|>=|==|!=|&&|\|\||[-+*/%<>!?:(),~&|]))')


# ---------- expressions ----------
class Expr:
    PREC = [('||',), ('&&',), ('|',), ('&',), ('==', '!='), ('<', '>', '<=', '>='), ('+', '-'), ('*', '/', '%')]

    def __init__(self, s, env):
        self.env, self.t, i = env, [], 0
        s = s.strip()
        while i < len(s):
            m = TOK.match(s, i)
            if not m:
                raise ValueError(f'bad expression at {s[i:i + 20]!r} in {s!r}')
            self.t.append(m.group(m.lastindex))
            i = m.end()
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        self.i += 1
        return self.t[self.i - 1]

    def ev(self):
        c = self.level(0)
        if self.peek() == '?':
            self.next()
            x = self.ev()
            assert self.next() == ':'
            y = self.ev()
            return x if c else y
        return c

    def level(self, n):
        if n == len(self.PREC):
            return self.unary()
        a = self.level(n + 1)
        while self.peek() in self.PREC[n]:
            op = self.next()
            b = self.level(n + 1)
            a = {'||': lambda: bool(a) or bool(b), '&&': lambda: bool(a) and bool(b), '|': lambda: int(a) | int(b), '&': lambda: int(a) & int(b),
                 '==': lambda: a == b, '!=': lambda: a != b, '<': lambda: a < b, '>': lambda: a > b, '<=': lambda: a <= b, '>=': lambda: a >= b,
                 '+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b, '/': lambda: a / b if b else 0.0, '%': lambda: math.fmod(a, b) if b else 0.0}[op]()
        return a

    def unary(self):
        p = self.next()
        if p == '-':
            return -self.unary()
        if p == '+':
            return self.unary()
        if p == '!':
            return not self.unary()
        if p == '(':
            v = self.ev()
            assert self.next() == ')'
            return v
        if p[0] == '[':
            return self.env.get(p[1:-1])
        if p[0] == '"':
            return p[1:-1]
        if p[0] == '#':
            return p
        if p[0].isdigit() or p[0] == '.':
            return float(p) if '.' in p else int(p)
        if self.peek() == '(':
            self.next()
            if p == 'extractColorFromColors':
                cols = []
                while self.peek() != ',':
                    cols.append(self.next())
                args = [cols]
            else:
                args = [self.ev()] if self.peek() != ')' else []
            while self.peek() == ',':
                self.next()
                args.append(self.ev())
            assert self.next() == ')'
            return FN[p](*args)
        return {'null': '', 'true': 1, 'false': 0, 'TRUE': 'TRUE', 'FALSE': 'FALSE'}.get(p, p)


def mix(cols, interpolate, v):
    c = np.array([argb(k) for k in cols])
    v = min(max(v, 0), 1) * (len(c) - 1 if interpolate else len(c) - 0.001)
    i = int(v)
    out = c[i] if not interpolate or i + 1 >= len(c) else c[i] + (c[i + 1] - c[i]) * (v - i)
    a, r, g, b = [int(round(k * 255)) for k in (out[3], out[0], out[1], out[2])]
    return f'#{a:02x}{r:02x}{g:02x}{b:02x}'


FN = dict(sin=math.sin, cos=math.cos, tan=math.tan, asin=math.asin, acos=math.acos, atan=math.atan, atan2=math.atan2,
          rad=math.radians, deg=math.degrees, abs=abs, floor=math.floor, ceil=math.ceil, round=lambda v: math.floor(v + 0.5),
          sqrt=lambda v: math.sqrt(max(v, 0)), pow=pow, log=math.log, exp=math.exp, fract=lambda v: v - math.floor(v),
          clamp=lambda v, a, b: min(max(v, a), b), min=min, max=max, subText=lambda s, a, b: str(s)[int(a):int(b)],
          textLength=lambda s: len(str(s)), numberFormat=lambda f, v: str(v), extractColorFromColors=mix)


def argb(c):
    c = c.lstrip('#')
    if len(c) == 6:
        c = 'ff' + c
    a, r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4, 6))
    return np.array([r, g, b, a], np.float32)


class Env:
    """Everything a face may read: the clock, the body, the weather, the settings."""

    def __init__(self, when, tilt=0.0, conf=None, comp=None, **over):
        d = when
        s = d.second + d.microsecond / 1e6
        mi = d.minute + s / 60
        self.v = {
            'HOUR_0_23': d.hour, 'HOUR_1_12': d.hour % 12 or 12, 'HOUR_0_11': d.hour % 12, 'HOUR_1_24': d.hour or 24,
            'HOUR_0_11_MINUTE': d.hour % 12 + mi / 60, 'HOUR_0_23_MINUTE': d.hour + mi / 60, 'HOUR_1_12_Z': f'{d.hour % 12 or 12:02d}', 'HOUR_0_23_Z': f'{d.hour:02d}',
            'HOUR_TENS_DIGIT': (d.hour) // 10, 'HOUR_UNITS_DIGIT': d.hour % 10,
            'MINUTE': d.minute, 'MINUTE_Z': f'{d.minute:02d}', 'MINUTE_SECOND': mi, 'SECOND': d.second, 'SECOND_Z': f'{d.second:02d}',
            'MINUTE_TENS_DIGIT': d.minute // 10, 'MINUTE_UNITS_DIGIT': d.minute % 10,
            'SECOND_MILLISECOND': s, 'MILLISECOND': d.microsecond // 1000, 'IS_24_HOUR_MODE': 0, 'AMPM_STATE': int(d.hour >= 12),
            'AMPM_STRING': 'AM' if d.hour < 12 else 'PM', 'AMPM_STRING_SHORT': 'AM' if d.hour < 12 else 'PM', 'HOURS_IN_DAY': 12,
            'DAY': d.day, 'DAY_Z': f'{d.day:02d}', 'MONTH': d.month, 'MONTH_Z': f'{d.month:02d}', 'MONTH_S': d.strftime('%b'), 'MONTH_F': d.strftime('%B'),
            'YEAR': d.year, 'YEAR_S': d.year % 100, 'DAY_OF_WEEK': d.isoweekday() % 7 + 1, 'DAY_OF_WEEK_S': d.strftime('%a'), 'DAY_OF_WEEK_F': d.strftime('%A'),
            'DAY_OF_YEAR': d.timetuple().tm_yday, 'UTC_TIMESTAMP': d.timestamp() * 1000, 'SECONDS_IN_DAY': d.hour * 3600 + d.minute * 60 + d.second,
            'BATTERY_PERCENT': 78, 'STEP_COUNT': 6400, 'STEP_GOAL': 10000, 'STEP_PERCENT': 64, 'HEART_RATE': 68, 'UNREAD_NOTIFICATION_COUNT': 2,
            'ACCELEROMETER_ANGLE_X': tilt, 'ACCELEROMETER_ANGLE_Y': 0, 'ACCELEROMETER_ANGLE_XY': tilt,
            'WEATHER.IS_AVAILABLE': 1, 'WEATHER.TEMPERATURE': 21, 'WEATHER.CONDITION': 1, 'WEATHER.IS_DAY': int(6 <= d.hour < 18), 'WEATHER.TEMPERATURE_UNIT': 1,
            'WEATHER.CONDITION_NAME': 'Clear', 'WEATHER.CHANCE_OF_PRECIPITATION': 20, 'WEATHER.UV_INDEX': 4,
        }
        age = ((d - datetime.datetime(2000, 1, 6, 18, 14)).total_seconds() / 86400) % 29.530588853
        self.v['MOON_PHASE_POSITION'] = age
        self.v['MOON_PHASE_TYPE'] = int(age / 29.530588853 * 8 + 0.5) % 8
        self.v['MOON_PHASE_TYPE_STRING'] = ('New moon', 'Waxing crescent', 'First quarter', 'Waxing gibbous', 'Full moon', 'Waning gibbous', 'Third quarter', 'Waning crescent')[self.v['MOON_PHASE_TYPE']]
        self.v.update(over)
        self.conf, self.comp = conf or {}, comp

    def get(self, k):
        if k.startswith('CONFIGURATION.'):
            p = k.split('.')
            v = self.conf.get(p[1])
            if isinstance(v, list):
                return v[min(int(p[2]) if len(p) > 2 else 0, len(v) - 1)]
            return {'TRUE': 1, 'FALSE': 0}.get(v, int(v) if str(v).isdigit() else v)  # the watch reads settings as numbers too
        if k.startswith('COMPLICATION.'):
            return (self.comp or {}).get(k[13:], '')
        if k not in self.v:
            raise KeyError(k)
        return self.v[k]

    def ev(self, s):
        return Expr(s, self).ev()


COMPS = {  # what a normal afternoon puts in each slot
    'DAY_AND_DATE': dict(TEXT='17', TITLE='Wed'), 'DATE': dict(TEXT='17', TITLE='Wed'), 'DAY_OF_WEEK': dict(TEXT='Wed', TITLE='17'),
    'WATCH_BATTERY': dict(TEXT='78', TITLE='', RANGED_VALUE_VALUE=78, RANGED_VALUE_MIN=0, RANGED_VALUE_MAX=100),
    'STEP_COUNT': dict(TEXT='6.4K', TITLE='', RANGED_VALUE_VALUE=6400, RANGED_VALUE_MIN=0, RANGED_VALUE_MAX=10000,
                       GOAL_PROGRESS_VALUE=6400, GOAL_PROGRESS_TARGET_VALUE=10000),
    'SUNRISE_SUNSET': dict(TEXT='6:42', TITLE='Sunset'), 'NEXT_EVENT': dict(TEXT='Design review', TITLE='11:30'),
    'UNREAD_NOTIFICATION_COUNT': dict(TEXT='2', TITLE='New'), 'WORLD_CLOCK': dict(TEXT='16:08', TITLE='TYO'), 'TIME_AND_DATE': dict(TEXT='10:08', TITLE='Wed 17'),
}


# ---------- drawing ----------
def M(a=1, b=0, c=0, d=0, e=1, f=0):
    return np.array([[a, b, c], [d, e, f], [0, 0, 1]], np.float64)


def turn(deg, px, py):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return M(1, 0, px, 0, 1, py) @ M(c, -s, 0, s, c, 0) @ M(1, 0, -px, 0, 1, -py)


class Look:
    def __init__(self, face, size=454, ambient=False, conf=None, env=None, comps=None, **kw):
        self.dir = face if os.path.isdir(face) else os.path.join(ROOT, face)
        self.res = os.path.join(self.dir, 'app', 'src', 'main', 'res')
        self.root = ET.parse(os.path.join(self.res, 'raw', 'watchface.xml')).getroot()
        self.W = float(self.root.get('width'))
        self.size, self.ambient, self.comps = size, ambient, comps or {}
        self.defs = {}
        c = {}
        for k in self.root.find('UserConfigurations') if self.root.find('UserConfigurations') is not None else []:
            i, v = k.get('id'), str((conf or {}).get(k.get('id'), k.get('defaultValue')))
            if k.tag == 'ColorConfiguration':
                c[i] = next(o for o in k if o.get('id') == v).get('colors').split()
            else:
                c[i] = v
        self.conf = c
        self.env = env or Env(datetime.datetime(2026, 6, 17, 10, 8, 36), conf=c, **kw)
        self.env.conf = c
        self.img = np.zeros((size, size, 4), np.float32)

    def draw(self):
        sc = self.root.find('Scene')
        self.img[..., :3] = 0
        self.img[..., 3] = 1
        if not self.ambient and sc.get('backgroundColor'):
            self.img[..., :3] = argb(sc.get('backgroundColor'))[:3]
        k = self.size / self.W
        self.kids(sc, M(k, 0, 0, 0, k, 0), self.img)
        m = np.hypot(*(np.mgrid[:self.size, :self.size] + 0.5 - self.size / 2)) - self.size / 2
        self.img[..., :3] *= np.clip(0.5 - m, 0, 1)[..., None]
        return Image.fromarray(np.clip(self.img[..., :3] * 255 + 0.5, 0, 255).astype(np.uint8), 'RGB')

    def kids(self, node, m, dst):
        for ch in node:
            fn = getattr(self, 'do_' + ch.tag, None)
            if fn:
                fn(ch, m, dst)

    def walk(self, t):
        """A Transform with an Animation is on its way from the second before."""
        now, an = self.env.ev(t.get('value')), t.find('Animation')
        if an is None or isinstance(now, str):
            return now
        s = self.env.v['SECOND_MILLISECOND']
        old = copy.copy(self.env)
        old.v = {**self.env.v, 'SECOND': (int(s) - 1) % 60, 'SECOND_MILLISECOND': (int(s) - 0.001) % 60}
        a, k = old.ev(t.get('value')), min(1, s % 1 / float(an.get('duration')))
        way = an.get('angleDirection')
        now += 360 if way == 'CLOCKWISE' and now < a else -360 if way == 'COUNTER_CLOCKWISE' and now > a else 0
        return a + (now - a) * k

    # attributes after transforms and the ambient variant
    def attrs(self, n):
        at = dict(n.attrib)
        for t in n.findall('Transform'):
            at[t.get('target')] = self.walk(t)
        if self.ambient:
            for v in n.findall('Variant'):
                s = v.get('value')
                try:
                    at[v.get('target')] = self.env.ev(s)
                except ValueError:
                    at[v.get('target')] = s
        for k, v in at.items():
            if isinstance(v, str) and v.startswith('[CONFIGURATION'):
                at[k] = self.env.ev(v)
        return at

    def frame(self, at, m):
        g = lambda k, d=0: float(at.get(k, d))
        x, y, w, h = g('x'), g('y'), g('width'), g('height')
        px, py = g('pivotX', 0.5) * w, g('pivotY', 0.5) * h
        m = m @ M(1, 0, x, 0, 1, y)
        if g('angle'):
            m = m @ turn(g('angle'), px, py)
        sx, sy = g('scaleX', 1), g('scaleY', 1)
        if sx != 1 or sy != 1:
            m = m @ M(1, 0, px, 0, 1, py) @ M(sx, 0, 0, 0, sy, 0) @ M(1, 0, -px, 0, 1, -py)
        return m, w, h, max(0.0, min(1.0, g('alpha', 255) / 255))

    def layer(self, n, m, dst, body):
        at = self.attrs(n)
        m2, w, h, alpha = self.frame(at, m)
        if alpha <= 0.002:
            return
        tint, mode = at.get('tintColor'), at.get('blendMode')
        lone = n.tag != 'Group' or (alpha == 1 and not tint)
        if lone and n.tag == 'Group' and not blends(n) and not any(k.get('renderMode') in ('MASK', 'SOURCE') for k in n):
            return body(m2, dst, w, h, at)
        lay = np.zeros_like(dst)
        masks = [k for k in n if k.get('renderMode') == 'MASK'] if n.tag == 'Group' else []
        if masks:
            mk = np.zeros_like(dst)
            for k in masks:
                getattr(self, 'do_' + k.tag)(k, m2, mk)
                n.remove(k)
            body(m2, lay, w, h, at)
            for k in masks:
                n.append(k)
            lay *= mk[..., 3:4]
        else:
            body(m2, lay, w, h, at)
        if tint:
            t = argb(str(tint))
            lay[..., :3] *= t[:3] * t[3]
            lay[..., 3] *= t[3]
        if alpha < 1:
            lay *= alpha
        blend(dst, lay, mode)

    def do_Group(self, n, m, dst):
        self.layer(n, m, dst, lambda m2, d, w, h, at: self.kids(n, m2, d))

    do_PartDraw = lambda self, n, m, dst: self.layer(n, m, dst, lambda m2, d, w, h, at: self.kids(n, m2, d))

    # ----- choices -----
    def do_ListConfiguration(self, n, m, dst):
        for o in n:
            if o.get('id') == self.conf.get(n.get('id')):
                self.kids(o, m, dst)

    do_BooleanConfiguration = do_ListConfiguration

    def do_Condition(self, n, m, dst):
        ex = {e.get('name'): e.text for e in n.find('Expressions')} if n.find('Expressions') is not None else {}
        for c in n.findall('Compare'):
            if self.env.ev(ex[c.get('expression')].strip()):
                return self.kids(c, m, dst)
        d = n.find('Default')
        if d is not None:
            self.kids(d, m, dst)

    # ----- pictures -----
    @lru_cache(maxsize=256)
    def bitmap(self, name):
        name = name.split('/')[-1]
        for d in ('drawable-nodpi', 'drawable', 'drawable-xhdpi'):
            for e in ('.png', '.webp', '.jpg'):
                p = os.path.join(self.res, d, name + e)
                if os.path.exists(p):
                    a = np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
                    return np.dstack([a[..., :3] * a[..., 3:4], a[..., 3]])
        raise FileNotFoundError(name)

    def put(self, bmp, m, dst, w, h, alpha=1.0):
        H, W = bmp.shape[:2]
        k = m @ M(w / W, 0, 0, 0, h / H, 0) @ M(1, 0, 0.5, 0, 1, 0.5)
        k = M(1, 0, -0.5, 0, 1, -0.5) @ k
        scale = math.hypot(k[0, 0], k[1, 0])
        if scale < 0.7 and (round(W * max(scale, 0.05)) >= 1 and round(H * max(scale, 0.05)) >= 1) and min(W, H) > 3:
            q = max(scale, 0.05)
            nw, nh = max(1, round(W * q)), max(1, round(H * q))
            bmp = cv2.resize(bmp, (nw, nh), interpolation=cv2.INTER_AREA)
            return self.put(bmp, m, dst, w, h, alpha)
        # only touch the pixels the picture can reach
        pts = k @ np.array([[-1, W, W, -1], [-1, -1, H, H], [1, 1, 1, 1]])
        x0, y0 = max(0, int(pts[0].min()) - 1), max(0, int(pts[1].min()) - 1)
        x1, y1 = min(dst.shape[1], int(pts[0].max()) + 3), min(dst.shape[0], int(pts[1].max()) + 3)
        if x1 <= x0 or y1 <= y0:
            return
        k = M(1, 0, -x0, 0, 1, -y0) @ k
        t = cv2.warpAffine(bmp, k[:2], (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        blend(dst[y0:y1, x0:x1], t * alpha, None)

    def do_PartImage(self, n, m, dst):
        im = n.find('Image')
        if im is None:
            return
        src = im.get('resource')
        if src.startswith('['):
            return
        self.layer(n, m, dst, lambda m2, d, w, h, at: self.put(self.bitmap(src), m2, d, w, h))

    def do_AnalogClock(self, n, m, dst):
        def body(m2, d, w, h, at):
            for hd in n:
                deg = {'HourHand': '[HOUR_0_11_MINUTE] * 30', 'MinuteHand': '[MINUTE_SECOND] * 6',
                       'SecondHand': '[SECOND_MILLISECOND] * 6' if hd.find('Sweep') is not None else '[SECOND] * 6'}.get(hd.tag)
                if deg:
                    a2 = self.attrs(hd)
                    a2['angle'] = self.env.ev(deg)
                    m3, w3, h3, al = self.frame(a2, m2)
                    b = self.bitmap(a2['resource'])
                    if a2.get('tintColor'):
                        b = b * np.append(argb(a2['tintColor'])[:3], 1)
                    if al > 0:
                        self.put(b, m3, d, w3, h3, al)
        self.layer(n, m, dst, body)

    # ----- words -----
    @lru_cache(maxsize=512)
    def pilfont(self, family, px, weight=None):
        p = os.path.join(self.res, 'font', family + '.ttf')
        if not os.path.exists(p):
            p = 'C:/Windows/Fonts/segoeui.ttf'
        return ImageFont.truetype(p, px)

    def words(self, n):
        out = n.text.strip() if n.text and n.text.strip() else ''
        for c in n:
            if c.tag == 'Template':
                ps = [self.env.ev(p.get('expression')) for p in c.findall('Parameter')]
                f = ''.join((c.text or '').split('\n')).strip()
                conv = iter(ps)

                def one(mm):
                    if mm.group(0) == '%%':
                        return '%'
                    v = next(conv)
                    if mm.group(0)[-1] in 'dDfF':
                        v = float(v or 0)
                        return ('%' + mm.group(1) + ('.0f' if mm.group(0)[-1] == 'd' else 'f')) % (math.floor(v) if mm.group(0)[-1] == 'd' else v)
                    return str(v)
                out += re.sub(r'%([-0-9.]*)[a-zA-Z%]', one, f)
            elif c.tag == 'Upper':
                out += self.words(c).upper()
            elif c.tag == 'Lower':
                out += self.words(c).lower()
            out += (c.tail or '').strip()
        return out

    def do_PartText(self, n, m, dst):
        self.layer(n, m, dst, lambda m2, d, w, h, at: [self.type(t, m2, d, w, h) for t in n if t.tag in ('Text', 'TextCircular')])

    def type(self, t, m, dst, w, h):
        fn = t.find('Font')
        if fn is None:
            return
        if t.tag == 'TextCircular':
            return self.arc_type(t, fn, m, dst, w, h)
        s = self.words(fn)
        size, col = float(fn.get('size')), argb(str(self.env.ev(fn.get('color')) if fn.get('color', '').startswith('[') else fn.get('color', '#ffffffff')))
        q = 2
        f = self.pilfont(fn.get('family'), int(round(size * q)))
        track = float(fn.get('letterSpacing', 0)) * size * q
        ws = [f.getlength(c) + track for c in s]
        tw = sum(ws)
        asc, desc = f.getmetrics()
        if t.get('isAutoSize') == 'TRUE' and tw > w * q:
            f = self.pilfont(fn.get('family'), int(size * q * w * q / tw))
            ws = [f.getlength(c) for c in s]
            tw = sum(ws)
        W, H = int(w * q), int(h * q)
        im = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(im)
        x = {'START': 0, 'LEFT': 0, 'END': W - tw, 'RIGHT': W - tw}.get(t.get('align', 'CENTER'), (W - tw) / 2)
        y = (H - asc - desc) / 2
        for c, cw in zip(s, ws):
            d.text((x, y), c, font=f, fill=255)
            x += cw
        a = np.asarray(im, np.float32)[..., None] / 255 * col[3]
        self.put(np.dstack([a * col[:3], a]), m, dst, w, h)

    def arc_type(self, t, fn, m, dst, w, h):
        """Letters on a ring, in the middle of their arc. The ring runs through the middle of the line, as on the watch."""
        q, s = 3, self.words(fn)
        size, col = float(fn.get('size')), argb(str(self.env.ev(fn.get('color')) if fn.get('color', '').startswith('[') else fn.get('color', '#ffffffff')))
        f = self.pilfont(fn.get('family'), int(round(size * q)))
        track = float(fn.get('letterSpacing', 0)) * size * q
        ws = [f.getlength(c) + track for c in s]
        a0, a1, back = float(t.get('startAngle')), float(t.get('endAngle')), t.get('direction') == 'COUNTER_CLOCKWISE'
        R, cx, cy = float(t.get('width')) / 2 * q, float(t.get('centerX')) * q, float(t.get('centerY')) * q
        im = Image.new('L', (int(w * q), int(h * q)), 0)
        asc, desc = f.getmetrics()
        sgn, at = (-1 if back else 1), -sum(ws) / 2
        for c, cw in zip(s, ws):
            deg = (a0 + a1) / 2 + sgn * math.degrees((at + cw / 2) / R)
            at += cw
            g = Image.new('L', (int(size * q * 2), int(size * q * 3)), 0)
            ImageDraw.Draw(g).text((g.width / 2 - (cw - track) / 2, g.height / 2 - (asc + desc) / 2), c, font=f, fill=255)
            g = g.rotate(-deg + (180 if back else 0), Image.BICUBIC)
            x, y = cx + R * math.sin(math.radians(deg)), cy - R * math.cos(math.radians(deg))
            im.paste(255, (int(x - g.width / 2), int(y - g.height / 2)), g)
        a = np.asarray(im, np.float32)[..., None] / 255 * col[3]
        self.put(np.dstack([a * col[:3], a]), m, dst, w, h)

    def do_DigitalClock(self, n, m, dst):
        def body(m2, d, w, h, at):
            for t in n.findall('TimeText'):
                f, two = t.get('format', 'hh:mm'), self.env
                s = f.replace('hh', two.get('HOUR_1_12_Z')).replace('mm', two.get('MINUTE_Z')).replace('ss', two.get('SECOND_Z')).replace('h', str(two.get('HOUR_1_12')))
                fn = t.find('Font')
                if fn is None:
                    continue
                at2 = self.attrs(t)
                m3, w3, h3, al = self.frame(at2, m2)
                if al <= 0:
                    continue
                fake = ET.Element('Text', {'align': t.get('align', 'CENTER')})
                ff = ET.SubElement(fake, 'Font', fn.attrib)
                ff.text = s
                lay = np.zeros_like(d)
                self.type(fake, m3, lay, w3, h3)
                blend(d, lay * al, None)
        self.layer(n, m, dst, body)

    # ----- lines and shapes -----
    def shape(self, n, m, dst, path, closed=True):
        q = 4
        P = (m @ np.vstack([np.asarray(path, np.float64).T, np.ones(len(path))]))[:2].T
        k = math.hypot(m[0, 0], m[1, 0])
        fill, st = n.find('Fill'), n.find('Stroke')
        mask = np.zeros(dst.shape[:2], np.uint8)
        pts = [np.round(P * 256).astype(np.int32)]
        for e, is_fill in ((fill, 1), (st, 0)):
            if e is None:
                continue
            mask[:] = 0
            if is_fill:
                cv2.fillPoly(mask, pts, 255, cv2.LINE_AA, 8)
            else:
                th = float(self.attrs(e).get('thickness', 1)) * k
                S = dst.shape[0]
                im = Image.new('L', (S * q, S * q), 0)
                d = ImageDraw.Draw(im)
                Q = [tuple(p * q) for p in P] + ([tuple(P[0] * q)] if closed else [])
                d.line(Q, fill=255, width=max(1, round(th * q)), joint='curve')
                if e.get('cap') == 'ROUND' and not closed:
                    for p in (Q[0], Q[-1]):
                        d.ellipse([p[0] - th * q / 2, p[1] - th * q / 2, p[0] + th * q / 2, p[1] + th * q / 2], fill=255)
                mask = np.asarray(im.resize((S, S), Image.BOX))
            col = self.attrs(e).get('color', '#ffffffff')
            c = argb(str(self.env.ev(col)) if str(col).startswith('[') else str(col))
            a = mask[..., None].astype(np.float32) / 255
            lay = np.dstack([np.broadcast_to(c[:3], a.shape[:2] + (3,)), a[..., 0] * c[3]]).astype(np.float32)
            g = next((x for x in e if x.tag.endswith('Gradient')), None)
            if g is not None:
                lay = self.gradient(g, m, a)
            lay[..., :3] *= lay[..., 3:4]
            blend(dst, lay, None)

    def gradient(self, g, m, a):
        inv = np.linalg.inv(m)
        yy, xx = np.mgrid[:a.shape[0], :a.shape[1]] + 0.5
        x, y = inv[0, 0] * xx + inv[0, 1] * yy + inv[0, 2], inv[1, 0] * xx + inv[1, 1] * yy + inv[1, 2]
        f = lambda k: float(g.get(k, 0))
        if g.tag == 'LinearGradient':
            dx, dy = f('endX') - f('startX'), f('endY') - f('startY')
            t = ((x - f('startX')) * dx + (y - f('startY')) * dy) / (dx * dx + dy * dy + 1e-9)
        elif g.tag == 'RadialGradient':
            t = np.hypot(x - f('centerX'), y - f('centerY')) / max(f('radius'), 1e-3)
        else:
            t = ((np.degrees(np.arctan2(x - f('centerX'), -(y - f('centerY')))) - f('startAngle')) % 360) / max(1e-3, (f('endAngle') - f('startAngle')) or 360)
        cols = np.array([argb(c if not c.startswith('[') else self.env.ev(c)) for c in g.get('colors').split()])
        pos = [float(p) for p in g.get('positions').split()] if g.get('positions') else np.linspace(0, 1, len(cols))
        out = np.dstack([np.interp(t, pos, cols[:, i]) for i in range(4)]).astype(np.float32)
        out[..., 3] *= a[..., 0]
        return out

    def do_Line(self, n, m, dst):
        a = {k: float(v) for k, v in self.attrs(n).items() if k in ('startX', 'startY', 'endX', 'endY')}
        self.shape(n, m, dst, [(a['startX'], a['startY']), (a['endX'], a['endY'])], False)

    def do_Rectangle(self, n, m, dst):
        a = self.attrs(n)
        x, y, w, h = (float(a.get(k, 0)) for k in ('x', 'y', 'width', 'height'))
        self.shape(n, m, dst, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])

    def do_RoundRectangle(self, n, m, dst):
        a = self.attrs(n)
        x, y, w, h = (float(a.get(k, 0)) for k in ('x', 'y', 'width', 'height'))
        r = min(float(a.get('cornerRadiusX', 0)), w / 2, h / 2)
        p = []
        for cx, cy, s in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            p += [(cx + r * math.cos(math.radians(s + k)), cy + r * math.sin(math.radians(s + k))) for k in range(0, 91, 10)]
        self.shape(n, m, dst, p)

    def do_Ellipse(self, n, m, dst):
        a = self.attrs(n)
        x, y, w, h = (float(a.get(k, 0)) for k in ('x', 'y', 'width', 'height'))
        self.shape(n, m, dst, [(x + w / 2 * (1 + math.cos(t)), y + h / 2 * (1 + math.sin(t))) for t in np.linspace(0, 2 * math.pi, 120, False)])

    def do_Arc(self, n, m, dst):
        a = self.attrs(n)
        cx, cy, w, h, s, e = (float(a.get(k, 0)) for k in ('centerX', 'centerY', 'width', 'height', 'startAngle', 'endAngle'))
        if a.get('direction') == 'COUNTER_CLOCKWISE':
            s, e = e, s
        if e - s < 0.05:
            return
        t = np.radians(np.linspace(s, e, max(4, int((e - s) / 2))))
        self.shape(n, m, dst, np.stack([cx + w / 2 * np.sin(t), cy - h / 2 * np.cos(t)], 1), False)

    # ----- complications -----
    def do_ComplicationSlot(self, n, m, dst):
        pol = n.find('DefaultProviderPolicy')
        kind, typ = pol.get('defaultSystemProvider', 'EMPTY'), pol.get('defaultSystemProviderType')
        data = self.comps.get(n.get('slotId'), COMPS.get(kind))

        def body(m2, d, w, h, at):
            for c in n.findall('Complication'):
                if c.get('type') == typ and (data or typ == 'EMPTY'):
                    keep, self.env.comp = self.env.comp, data or {}
                    lay = np.zeros_like(d)
                    self.kids(c, m2, lay)
                    self.env.comp = keep
                    blend(d, lay * self.bounds(n, m2, d.shape), None)
        self.layer(n, m, dst, body)


    def bounds(self, n, m, shape):
        """The watch cuts all that a slot draws outside its Bounding shape (seen in the lab, 25 Dec 2026)."""
        b = next((k for k in n if k.tag.startswith('Bounding')), None)
        if b is None:
            return 1.0
        g = lambda k, d=0.0: float(b.get(k, d))
        inv = np.linalg.inv(m if m.shape == (3, 3) else np.vstack([m, [0, 0, 1]]))
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]] + 0.5
        x, y = inv[0, 0] * xx + inv[0, 1] * yy + inv[0, 2], inv[1, 0] * xx + inv[1, 1] * yy + inv[1, 2]
        w, h = g('width'), g('height')
        if b.tag == 'BoundingArc':
            r, t = np.hypot(x - g('centerX'), y - g('centerY')), np.degrees(np.arctan2(x - g('centerX'), g('centerY') - y))
            ok = (np.abs(r - w / 2) <= g('thickness') / 2) & ((t - g('startAngle')) % 360 <= g('endAngle') - g('startAngle'))
        elif b.tag == 'BoundingOval':
            ok = ((x - g('x') - w / 2) / (w / 2)) ** 2 + ((y - g('y') - h / 2) / (h / 2)) ** 2 <= 1
        else:
            ok = (x >= g('x')) & (x <= g('x') + w) & (y >= g('y')) & (y <= g('y') + h)
        return ok[..., None].astype(np.float32)


def blends(n):
    """On the watch a Group is a sheet of its own: a blend inside it never reaches what lies below the group."""
    return any(k.get('blendMode') or (k.tag != 'Group' and blends(k)) for k in n)


def blend(dst, src, mode):
    """src and dst are premultiplied."""
    sa = src[..., 3:4]
    if mode == 'SCREEN':
        dst[..., :3] += src[..., :3] * (1 - dst[..., :3])
    elif mode in ('PLUS', 'ADD'):
        dst[..., :3] = np.minimum(1, dst[..., :3] + src[..., :3])
    elif mode == 'MULTIPLY':
        dst[..., :3] = src[..., :3] * dst[..., :3] + dst[..., :3] * (1 - sa)
    elif mode == 'OVERLAY':
        d = dst[..., :3]
        s = src[..., :3] / np.maximum(sa, 1e-5)
        dst[..., :3] = d * (1 - sa) + sa * np.where(d < 0.5, 2 * d * s, 1 - 2 * (1 - d) * (1 - s))
    else:
        dst[..., :3] = src[..., :3] + dst[..., :3] * (1 - sa)
    dst[..., 3:4] = sa + dst[..., 3:4] * (1 - sa)


def look(face, time='10:08:36', date='2026-06-17', tilt=0, size=454, ambient=False, conf=None, comps=None, **over):
    h, mi, s = time.split(':')
    y, mo, d = map(int, date.split('-'))
    sec = float(s)
    when = datetime.datetime(y, mo, d, int(h), int(mi), int(sec), int(round((sec % 1) * 1e6)))
    L = Look(face, size, ambient, conf, env=Env(when, float(tilt), **over), comps=comps)
    return L.draw()


if __name__ == '__main__':
    face, out, *rest = sys.argv[1:]
    kw = dict(a.split('=', 1) for a in rest)
    known = {k: kw.pop(k) for k in ('time', 'date', 'tilt') if k in kw}
    look(face, size=int(kw.pop('size', 454)), ambient=kw.pop('ambient', '0') == '1', conf=kw, **known).save(out)
