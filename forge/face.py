"""forge.face: turns art + a scene into a complete, buildable watch face project (WFF v4).

A face script makes sprites with forge.light, then describes the scene with the small helpers here.
Everything it writes under <Series>-<Name>/ is generated: change the script, never the output.
"""
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = [os.path.join(ROOT, 'forge', 'fonts'), os.path.join(ROOT, 'tools', 'fonts'), os.path.join(ROOT, 'collection3-tools', 'fonts')]


def font(name):
    for d in FONTS:
        p = os.path.join(d, name + '.ttf')
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


# ---------- time, light and tilt expressions ----------
HOUR_DEG = '[HOUR_0_11_MINUTE] * 30'
MIN_DEG = '[MINUTE_SECOND] * 6'
SEC_DEG = '[SECOND_MILLISECOND] * 6'
# The wrist moves the lamp. Limits keep it calm: a dial should glint, never spin.
TILT = '(clamp([ACCELEROMETER_ANGLE_X], -50, 50) + clamp([ACCELEROMETER_ANGLE_Y], -50, 50))'


def a(**kw):
    for k in ('x', 'y', 'width', 'height'):  # the format wants whole numbers here
        if isinstance(kw.get(k), float):
            kw[k] = int(round(kw[k]))
    return ''.join(f' {k}="{v}"' for k, v in kw.items() if v is not None)


INLINE = ('Font', 'Template', 'Upper', 'Lower', 'BitmapFont', 'Parameter')  # a line break in here is a visible space on the watch


def tag(name, attrs='', *kids):
    if name in INLINE:
        body = ''.join(k for k in kids if k)
        return f'<{name}{attrs}>{body}</{name}>' if body else f'<{name}{attrs}/>'
    body = '\n'.join(k for k in kids if k)
    return f'<{name}{attrs}>\n{indent(body)}\n</{name}>' if body else f'<{name}{attrs}/>'


def indent(s):
    return '\n'.join('  ' + ln for ln in s.split('\n'))


# The words of the format's own arithmetic. There is no min and no max: use clamp. A watch drops the whole expression, with only a line in its log.
KNOWN = set('round floor ceil fract sin cos tan asin acos atan abs clamp rand log log2 log10 sqrt cbrt exp expm1 deg rad pow numberFormat icuText '
            'icuBestText subText textLength colorRgb colorArgb extractColorFromColors extractColorFromWeightedColors'.split())


def transform(target, value):
    return f'<Transform target="{target}" value="{value}"/>'


# ---------- motion ----------
# The watch reads a clock with milliseconds only 10 times a second. Its own animations and sweeping hands get 15, the most
# a face can have. So a face says where a part must be ONE SECOND FROM NOW and lets the watch carry it there.
# Never put [SECOND_MILLISECOND] in a moving part, and never the tilt of the wrist: that would start the walk again each time.
NEXT = '([SECOND] + 1)'


def glide(target, value, secs=1, ease='LINEAR', way=None):
    """When the value changes, the watch walks there in secs seconds."""
    return f'<Transform target="{target}" value="{value}">\n  <Animation' + a(duration=f'{secs:g}', interpolation=ease, angleDirection=way) + '/>\n</Transform>'


def turn(k=6, off=0):
    """Turns for ever, k degrees a second (k must divide 360)."""
    if k > 0:
        return glide('angle', f'({NEXT} * {k:g} + {off % 360:g}) % 360', way='CLOCKWISE')
    return glide('angle', f'360 - ({NEXT} * {-k:g} + {-off % 360:g}) % 360', way='COUNTER_CLOCKWISE')


def sway(target, lo, hi, secs=2, ease='EASE_IN_OUT'):
    """There and back, secs seconds each way, like a pendulum. 60 / secs must be even."""
    return glide(target, f'floor([SECOND] / {secs}) % 2 == 0 ? {hi:g} : {lo:g}', secs, ease)


def ambient(target, value, dur=None, start=None, ease=None, direction=None):
    """What this node becomes in always-on mode, and how it travels there and back."""
    return f'<Variant mode="AMBIENT" target="{target}" value="{value}"' + \
        a(duration=dur, startOffset=start, interpolation=ease, angleDirection=direction) + '/>'


def group(name, *kids, x=0, y=0, w=480, h=480, **kw):
    return tag('Group', a(name=name, x=x, y=y, width=w, height=h, **kw), *kids)


def image(res, x, y, w, h, *kids, **kw):
    return tag('PartImage', a(x=x, y=y, width=w, height=h, **kw), *kids, f'<Image resource="{res}"/>')


def sprite(spr, *kids, **kw):
    """Place a sprite made by Face.art at the position it was drawn."""
    return image(spr['res'], spr['x'], spr['y'], spr['w'], spr['h'], *kids, **kw)


def spin(name, deg, *kids, **kw):
    """A full-dial group that turns about the dial centre."""
    return group(name, transform('angle', deg), *kids, pivotX=0.5, pivotY=0.5, **kw)


def text(x, y, w, h, body, font_name, size, color, *kids, align='CENTER', weight=None, spacing=None, fit=None, **kw):
    return tag('PartText', a(x=x, y=y, width=w, height=h, **kw), *kids,
               tag('Text', a(align=align, ellipsis='FALSE', isAutoSize='TRUE' if fit else None, maxLines=1 if fit else None),
                   tag('Font', a(family=font_name, size=size, color=color, weight=weight, letterSpacing=spacing), body)))


def template(fmt, *params):
    return tag('Template', '', fmt + ''.join(f'<Parameter expression="{p}"/>' for p in params))


def draw(x, y, w, h, *kids, **kw):
    return tag('PartDraw', a(x=x, y=y, width=w, height=h, **kw), *kids)


def cfg(id, n=0):
    return f'[CONFIGURATION.{id}.{n}]'


def cond(expr, yes, no=None, name='c'):
    """if / else. Works inside a complication, where settings branches are not allowed."""
    return tag('Condition', '', tag('Expressions', '', f'<Expression name="{name}">{expr}</Expression>'),
               tag('Compare', a(expression=name), yes), tag('Default', '', no) if no else '')


NULL = lambda f: f'[COMPLICATION.{f}] != null'


def short_text(w, h, fam, size, ink, soft=None, title=True, icon=0.42):
    """SHORT_TEXT that looks right for every provider: value, with its icon (or title) above when it has one."""
    soft = soft or ink
    ih, small = round(h * icon), round(size * 0.62, 1)
    val = lambda y, hh: text(0, y, w, hh, template('%s', '[COMPLICATION.TEXT]'), fam, size, ink, fit=1)
    ic = image('[COMPLICATION.MONOCHROMATIC_IMAGE]', round((w - ih) / 2), 0, ih, ih, tintColor=soft)
    top = text(0, 0, w, ih, template('%s', '[COMPLICATION.TITLE]'), fam, small, soft, fit=1)
    low = val(ih, h - ih)
    mid = val(0, h)
    return tag('Complication', a(type='SHORT_TEXT'),
               cond(NULL('MONOCHROMATIC_IMAGE'), group('withIcon', ic, low, w=w, h=h),
                    cond(NULL('TITLE'), group('withTitle', top, low, w=w, h=h), mid, 'title') if title else mid, 'icon'))


def day_text(w, h, fam, size, ink, weekday=True, y=0):
    """What a slot shows until its owner picks something: today, set in the face's own type."""
    body = tag('Upper', '', template('%s %d', '[DAY_OF_WEEK_S]', '[DAY]')) if weekday else template('%d', '[DAY]')
    return tag('Complication', a(type='EMPTY'), text(0, y, w, h, body, fam, size, ink, fit=1, spacing=0.04 if weekday else None))


def lit_hand(name, deg, spr, off=(3, 5), **amb):
    """A hand whose two facets answer to a fixed lamp as it turns, with a shadow that always falls the same way."""
    lamp = lambda phase: f'clamp(127 + 150 * cos(rad({deg} + {phase} + {TILT} * 1.2)), 0, 255)'
    parts = [sprite(spr['base'])]
    if 'left' in spr:
        parts += [sprite(spr['left'], transform('alpha', lamp(spr.get('phase_l', 0)))),
                  sprite(spr['right'], transform('alpha', lamp(spr.get('phase_r', 180))))]
    if 'top' in spr:
        parts.append(sprite(spr['top']))
    shadow = spin(f'{name}Shadow', deg, sprite(spr['shadow']), x=off[0], y=off[1]) if 'shadow' in spr else ''
    return shadow, spin(name, deg, *parts)


def sideways(path):
    """Google's checker of pushed faces cannot read a WebP whose transparency is written sideways, except when the picture is a square."""
    with open(path, 'rb') as f:
        b = f.read()
    at = b.find(b'ALPH')
    return b[12:16] == b'VP8X' and at > 0 and b[at + 8] >> 2 & 3 in (1, 2) and b[24:27] != b[27:30]


class Face:
    def __init__(self, series, name, label, blurb, themes=None):
        self.series, self.name, self.label, self.blurb = series, name, label, blurb
        self.dir = os.path.join(ROOT, f'{series}-{name}')
        self.pkg = f'com.{series.lower()}.{name.lower()}'
        self.strings = {'app_name': f'{series} · {label}'}
        self.images, self.config, self.slots = {}, [], []
        self.webp, self.effort = {}, 6
        self.clock = 'ANALOG'

    # ----- art -----
    def art(self, res, img, cv=None, x=None, y=None, trim=True, webp=0):
        """Register a finished PIL image. With a canvas it lands where it was drawn."""
        from PIL import Image
        if cv is not None:
            ox, oy = getattr(cv, 'origin', (cv.x[0, 0] - 0.5 / cv.ss, cv.y[0, 0] - 0.5 / cv.ss))
            x, y = int(round(ox + 240)), int(round(oy + 240))
        x, y = x or 0, y or 0
        if trim and img.mode == 'RGBA':
            box = img.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox()
            if box:
                img = img.crop(box)
                x, y = x + box[0], y + box[1]
        if webp and img.mode == 'RGBA' and img.size == (480, 480) and img.getpixel((240, 3))[3] == img.getpixel((3, 240))[3] == 255:
            # A whole dial: the face is cut round anyway, and Google's push validator fails on a round alpha in a WebP.
            flat = Image.new('RGB', img.size, img.getpixel((240, 3))[:3])
            flat.paste(img, mask=img.getchannel('A'))
            img = flat
        self.images[res] = img
        if webp:  # photo-like art: a tenth of the size
            self.webp[res] = webp
        return dict(res=res, x=x, y=y, w=img.width, h=img.height)

    # ----- settings -----
    def choice(self, id, title, options, default=0):
        self.strings[f'cfg_{id}'] = title
        opts = []
        for i, o in enumerate(options):
            self.strings[f'{id}_{i}'] = o
            opts.append(f'<ListOption id="{i}" displayName="@string/{id}_{i}"/>')
        self.config.append(tag('ListConfiguration', a(id=id, displayName=f'@string/cfg_{id}', defaultValue=default), *opts))

    def colors(self, id, title, options, default=0):
        self.strings[f'cfg_{id}'] = title
        opts = []
        for i, (n, cols) in enumerate(options):
            self.strings[f'{id}_{i}'] = n
            opts.append(f'<ColorOption id="{i}" displayName="@string/{id}_{i}" colors="{" ".join(cols)}"/>')
        self.config.append(tag('ColorConfiguration', a(id=id, displayName=f'@string/cfg_{id}', defaultValue=default), *opts))

    def toggle(self, id, title, default=True):
        self.strings[f'cfg_{id}'] = title
        self.config.append(f'<BooleanConfiguration id="{id}" displayName="@string/cfg_{id}" defaultValue="{str(default).upper()}"/>')

    @staticmethod
    def pick(id, branches):
        return tag('ListConfiguration', a(id=id), *[tag('ListOption', a(id=i), b) for i, b in enumerate(branches) if b])

    @staticmethod
    def when(id, on, off=None):
        return tag('BooleanConfiguration', a(id=id), tag('BooleanOption', a(id='TRUE'), on),
                   tag('BooleanOption', a(id='FALSE'), off) if off else '')

    def slot(self, sid, title, x, y, w, h, types, default, default_type, blocks, *kids, bounds=None, **kw):
        self.strings[f'slot_{sid}'] = title
        return tag('ComplicationSlot',
                   a(slotId=sid, x=x, y=y, width=w, height=h, supportedTypes=' '.join(types), displayName=f'@string/slot_{sid}', **kw),
                   f'<DefaultProviderPolicy defaultSystemProvider="{default}" defaultSystemProviderType="{default_type}"/>',
                   bounds or f'<BoundingOval x="0" y="0" width="{w}" height="{h}"/>',
                   *kids, *blocks)

    # ----- output -----
    def write(self, scene, preview=None, version=4, preview_time='10:08:36', **shot):
        main = os.path.join(self.dir, 'app', 'src', 'main')
        if os.path.isdir(self.dir):
            shutil.rmtree(self.dir)
        for d in ('res/raw', 'res/xml', 'res/values', 'res/drawable', 'res/drawable-nodpi', 'res/font'):
            os.makedirs(os.path.join(main, d))
        xml = tag('WatchFace', a(width=480, height=480, clipShape='CIRCLE'),
                  f'<Metadata key="CLOCK_TYPE" value="{self.clock}"/>',
                  f'<Metadata key="PREVIEW_TIME" value="{preview_time}"/>',
                  tag('UserConfigurations', '', *self.config) if self.config else '',
                  tag('Scene', a(backgroundColor='#ff000000'), scene))
        strange = {fn for v in re.findall(r'(?:value|expression)="([^"]*)"', xml) for fn in re.findall(r'\b([a-zA-Z]\w*)\(', v)} - KNOWN
        if strange:
            raise SystemExit(f'{self.name}: a real watch does not know {sorted(strange)}')
        self._w('app/src/main/res/raw/watchface.xml', '<?xml version="1.0" encoding="utf-8"?>\n' + HEAD + xml + '\n')
        used = {r for r in re.findall(r'resource="([^"]+)"', xml) if r[0] != '['}
        for n in sorted(used - set(self.images)):
            raise SystemExit(f'{self.name}: scene uses "{n}" but no art has that name')
        for n, im in self.images.items():
            if n in used:
                p = os.path.join(main, 'res', 'drawable-nodpi', n)
                if n in self.webp:
                    im.save(p + '.webp', quality=self.webp[n], method=self.effort)
                    if not sideways(p + '.webp'):
                        continue
                    os.remove(p + '.webp')
                im.save(p + '.png', optimize=True)
        for f in sorted(set(re.findall(r'family="([^"]+)"', xml)) - {'SYNC_TO_DEVICE'}):
            shutil.copy(font(f), os.path.join(main, 'res', 'font', f + '.ttf'))
        if preview is None:  # the preview is always a drawing of the real scene, never separate art
            from look import look
            preview = look(self.dir, size=450, time=preview_time, **shot)
        preview.save(os.path.join(main, 'res', 'drawable-nodpi', 'preview.png'), optimize=True)
        preview.resize((192, 192)).save(os.path.join(main, 'res', 'drawable', 'ic_launcher.png'), optimize=True)
        esc = lambda s: s.replace('&', '&amp;').replace("'", '’')
        self._w('app/src/main/res/values/strings.xml', '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' +
                ''.join(f'    <string name="{k}">{esc(v)}</string>\n' for k, v in self.strings.items()) + '</resources>\n')
        self._w('app/src/main/res/xml/watch_face_info.xml', INFO)
        self._w('app/src/main/AndroidManifest.xml', MANIFEST.replace('$V', str(version)))
        self._w('app/build.gradle', APP_GRADLE.replace('$P', self.pkg))
        self._w('build.gradle', "plugins {\n    id 'com.android.application' version '8.9.1' apply false\n}\n")
        self._w('settings.gradle', SETTINGS.replace('$N', f'{self.series}-{self.name}'.lower()))
        self._w('gradle.properties', 'org.gradle.jvmargs=-Xmx2g -Dfile.encoding=UTF-8\nandroid.useAndroidX=true\n')
        shutil.copy(os.path.join(ROOT, 'collection3-debug.keystore'), os.path.join(self.dir, 'collection3-debug.keystore'))
        size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(main) for f in fs)
        px = sum(im.width * im.height * 4 for n, im in self.images.items() if n in used)
        from check import check
        for e in check(os.path.join(main, 'res', 'raw', 'watchface.xml'))[:8]:
            print('  NOT VALID:', e)
        print(f'{self.series}-{self.name}: {len(used)} sprites, {size // 1024} KB on disk, {px / 1e6:.1f} MB decoded')

    def _w(self, rel, s):
        p = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(s)


HEAD = '<!-- GENERATED by forge/. Change the face script there, never this file. -->\n'
INFO = '''<?xml version="1.0" encoding="utf-8"?>
<WatchFaceInfo>
    <Preview value="@drawable/preview" />
    <MultipleInstancesAllowed value="false" />
    <Editable value="true" />
</WatchFaceInfo>
'''
MANIFEST = '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-feature android:name="android.hardware.type.watch" android:required="true" />

    <application
        android:label="@string/app_name"
        android:icon="@drawable/ic_launcher"
        android:hasCode="false">

        <property
            android:name="com.google.wear.watchface.format.version"
            android:value="$V" />

        <meta-data
            android:name="com.google.android.wearable.standalone"
            android:value="true" />
    </application>
</manifest>
'''
APP_GRADLE = '''plugins {
    id 'com.android.application'
}

android {
    namespace '$P'
    compileSdk 36

    defaultConfig {
        applicationId '$P'
        minSdk 36          // Watch Face Format v4 needs Wear OS 6
        targetSdk 36
        versionCode 1
        versionName '1.0.0'
    }

    signingConfigs {
        debug {            // throwaway test key, never a store key
            storeFile file("$rootDir/collection3-debug.keystore")
            storePassword 'android'
            keyAlias 'androiddebugkey'
            keyPassword 'android'
        }
    }

    buildTypes {
        release {
            minifyEnabled false
            signingConfig signingConfigs.debug
        }
    }
}
'''
SETTINGS = '''pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode = RepositoriesMode.FAIL_ON_PROJECT_REPOS
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = '$N'
include ':app'
'''
