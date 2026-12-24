"""LUCENT · HOURGLASS: the sand runs for one minute, then the glass turns over. The owner's pick SERIES-3-ST-1."""
from svg import *

f = Face('Lucent', 'Hourglass', 'Hourglass', 'The sand runs one minute, then the glass turns.')
f.clock = 'DIGITAL'
BG, FG, SUB, GLASS, ACC = looks(f, [
    ('Dune', '#14121A', '#F0ECE4', '#8C8696', '#5A5466', '#DDB46A'), ('Ember', '#180D0C', '#FBE9E0', '#A5807A', '#6B4640', '#FF6F4B'),
    ('Tide', '#09131C', '#E6F1FA', '#7D94A8', '#40596E', '#58C2E8'), ('Fern', '#0D1610', '#EAF4E6', '#83997F', '#4A6350', '#9BD070'),
    ('Paper', '#EFE8DA', '#2A2830', '#857E72', '#9C9382', '#D0542E')])
# the glass, on the 450 drawing: rims at 92 and 358, the neck at 225
TOPIN = 'M157 96C157 172 209 196 221.5 225H228.5C241 196 293 172 293 96Z'
BOTIN = 'M157 354C157 278 209 254 221.5 225H228.5C241 254 293 278 293 354Z'
sandA, sandB = svg(f, 'sandA', f'<path d="{TOPIN}" fill="#fff"/>'), svg(f, 'sandB', f'<path d="{BOTIN}" fill="#fff"/>')
glass = svg(f, 'glass', '<g fill="none" stroke="#fff" stroke-linecap="round"><path d="M140 84H310M140 366H310" stroke-width="9"/><path d="M152 90C152 172 206 196 218 225C206 254 152 278 152 360M298 90C298 172 244 196 232 225C244 254 298 278 298 360" stroke-width="5"/></g>')
shine = svg(f, 'shine', '<g fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".34"><path d="M170 108C172 140 184 160 197 176"/><path d="M280 342C278 312 268 294 256 280"/></g>')
stream = svg(f, 'stream', '<path d="M225 222V352" stroke="#fff" stroke-width="3.6" stroke-dasharray="8 5"/>')
hill = svg(f, 'hill', '<path d="M196 10Q225 -14 254 10Z" transform="translate(0 40)" fill="#fff"/>')
NEXTS = f'clamp({NEXT}, 0, 60)'
ODD = '[MINUTE] % 2'
AIR = 129.5 * K  # height of one half inside the glass
u = f'({NEXTS} / 60)'


def half(sand, n, top):
    """One half of the glass. While it is above, the sand goes to the neck (the empty part grows from the rim). Below, it fills from the rim."""
    above = f'{ODD} == {0 if top else 1}'
    y0 = 95.5 * K if top else 225 * K
    rim, neck = (0.0, 1.0) if top else (1.0, 0.0)
    cover = lambda k, pv, v: group(f'{n}{k}', glide('scaleY', v), rect(150 * K, y0, 150 * K, AIR, BG), pivotX=0.5, pivotY=round((y0 + AIR * pv) / 480, 4))
    return [sprite(sand, tintColor=ACC), cover('rim', rim, f'{above} ? {u} : 0'), cover('neck', neck, f'{above} ? 0 : 1 - {u}')]


SZ = 92
nums = lambda fam, ink: [text(12, 183, 184, 114, HH, fam, SZ, ink, align='END'), text(284, 183, 184, 114, MM, fam, SZ, ink, align='START')]
flow = f'([SECOND] % 2) * 13'
done(f, [
    group('day', fade(), floor_(BG),
          group('turnG', glide('angle', f'{ODD} * 180', 1, 'EASE_IN_OUT', way='CLOCKWISE'), *half(sandA, 'a', True), *half(sandB, 'b', False), sprite(glass, tintColor=GLASS), sprite(shine), pivotX=0.5, pivotY=0.5),
          group('streamG', transform('alpha', '[SECOND] == 0 ? 0 : 255'), group('st0', transform('alpha', '[SECOND] % 2 == 0 ? 255 : 0'), sprite(stream, tintColor=ACC)), group('st1', transform('alpha', '[SECOND] % 2 == 1 ? 255 : 0'), sprite(stream, tintColor=ACC), y=6)),
          *nums('outfit_600', FG)),
    note(f, 1, 'Below the glass', 160, 412, 160, 32, 'archivo_600', 20, SUB, DAY, spacing=0.12),
    group('night', awake(1.0), sprite(glass, tintColor=GLASS, alpha=170), rect(168 * K, 340 * K, 114 * K, 5, ACC), *nums('outfit_300', '#ffE3DFD8'), alpha=0)])
