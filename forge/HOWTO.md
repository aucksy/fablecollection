# How to make a face that people pay for

One Python file = one face. `forge/<key>.py` writes `Lucent-<Name>/` (generated: never edit it). `python forge/go.py <key>` builds it, checks
Google's rules and writes `_look/<key>.png`: LOOK AT THE PICTURE every time. A build takes about 10 to 20 seconds. Always use go.py, never run a
face script on its own: go.py keeps the laptop from choking.

## The bar (new, 24 Dec 2026: the owner threw out the first 7 "real thing" pictures: "awful", "crap")
What he likes, in his words: "quite modern, different, and unique": the faces in the shop and his picks on the picker page.
- **His pick IS the design.** Build it as it looks on the page: same layout, same lines, same calm. Make it sharper, never "richer". Do not repaint it as a photo.
- One idea in one sentence, and the TIME makes the picture: Bloc (the time is a tile of the painting), Overprint (the figures are the art),
  Poise (the hands are the mobile). If you can take the clock away and a picture is left, it is a picture with a clock stuck on it: start again.
- 2 to 4 colours. A lot of empty space. Modern plain letters, large. One small smart movement.
- Never: a real-looking flower, animal, jewel or carved thing in the middle; silk, velvet, gold trim, beads, dew drops; a fancy old serif; the time under a picture.
- Real light and metal only on a face that IS a watch dial (Abyss, GT, Soleil), and quiet.
- The time is read in one second at 118 px. Texts at least 17 px on the 480 dial, good contrast. No fake data, no made-up brands, nothing like a known maker, film, game or logo.
- 4 to 6 looks, each a different mood. No part cut by the edge by accident (safe radius 225).
- **Order of work: moving sketch, the owner says yes, then the real face.** At most 3 at a time. No helper draws a face. Nothing goes in the app without his yes on that face.

## Bones
```python
from parts import *            # parts pulls in face.py (scene helpers) and light.py (drawing)
f = Face('Lucent', 'Koi', 'Koi', 'One line about it.')     # f.clock = 'DIGITAL' when there are no hands
cv = Canvas()                  # 480 wide, origin in the middle, +y down, 3x fine. cv.sub(x0,y0,x1,y1) = a window: use it for every small part
TONES = [('Name', '#..', '#..'), ...]
f.colors('tone', 'Colour', [(n, argbs(*c)) for n, *c in TONES]);  A, B = cfg('tone', 0), cfg('tone', 1)      # max 5 colours a tone
spr = art(f, 'key', v, layer, layer)          # grey art, coloured on the watch by tintColor=A (multiplies). webp=92 through f.art(key, finish(t), cv, webp=92)
scene = [sprite(spr, tintColor=A), spin('hour', HOUR_DEG, sprite(h)), ...]
f.write('\n'.join(scene), tone=0)             # preview at 10:08:36
```
Colours of the looks come ONLY from `tintColor` on grey art, from drawn shapes (`draw(...)` with `<Fill color="..."/>`), or from `Face.pick('id', [branch, branch])` of a
`f.choice` setting (whole other pictures per look: costs size, so only for small or webp art). The looks sold are the options of ONE setting (4 to 6), so name it first.
Read `poise.py`, `selene.py`, `horizon.py`, `filament.py`, `gt.py`, `pulse.py`, `overprint.py`, `parts.py` for finished examples of each kind before you start; take the nearest one as your base.

## Motion (this cost us an angry customer: jerky faces)
- NEVER put [SECOND_MILLISECOND] or the accelerometer in a moving part's own Transform: that gives 10 jerky steps a second. Use the helpers in face.py:
  `turn(k)` turns for ever k degrees a second, `sway(target, lo, hi, secs)` there and back, `glide(target, value, secs, ease)` walks to a new value.
  They give 15 smooth moves a second. A value that changes each second must say where the part is ONE SECOND FROM NOW: use `NEXT` (= [SECOND] + 1).
- A long walk that starts again (rain, waves, a train): glide with a value that jumps back while the part is out of sight or alpha 0 (see `fall` in horizon.py).
- A smooth seconds hand: `sweep(sprite)`. Hour and minute hands: `HOUR_DEG`, `MIN_DEG` (they move by themselves with the clock).
- An event at a new minute: `glide('y', '[MINUTE] % 2 == 0 ? a : b', 1.2, 'EASE_IN_OUT')`, or a value built from [MINUTE] / [HOUR_0_23]; before the change use `[SECOND] &gt;= 58 ? .. : ..`.
- The tilt of the wrist (`TILT`, or `clamp([ACCELEROMETER_ANGLE_X], -45, 45)`) may move light, shadows and depth layers, in a group of its own around the moving part.
- Only x, y, angle, scaleX, scaleY, alpha, tintColor move. Interpolations: LINEAR, EASE_IN, EASE_OUT, EASE_IN_OUT, OVERSHOOT, CUBIC_BEZIER.
- At most about 25 parts that move at the same time.

## What the watch does wrong or refuses
- `&` and `<` and `>` in expressions are `&amp;` `&lt;` `&gt;`. x, y, width, height are whole numbers.
- An on/off setting read as [CONFIGURATION.x] is always "yes": use `Face.when('id', on, off)`. A list setting may be compared (`[CONFIGURATION.id] == 2`); a colour setting may not.
- Settings branches cannot stand inside a complication: use `cond(expr, yes, no, name)` there. ComplicationSlots stand directly in the scene, max 8; we want 1 or 2, sensible defaults, EMPTY default shows the date (`day_text`).
- A blendMode inside a Group never reaches what lies below the Group. Only bare parts in the scene blend with the picture below.
- One wild expression per part. If it fails, the whole part is gone. Give everything a simple form.
- 12 and 24 hour clocks: `[IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12]`. Texts of days and months come from the watch ([DAY_OF_WEEK_S], [MONTH_F]), so never draw them into art.
- Names of settings and options are shown to people: short, plain words. Group and part names: letters and digits only.

## Always-on view
Every part that is not for the night fades out (`fade()`, `ambient('alpha', 0, ...)`), a quiet version fades in (`awake()` on a group with alpha=0). Black ground, thin lines
or outlined digits, under about 12 % of the pixels lit, no moving parts, and still recognisable as the same face. The time must be right and easy to read, hands or digits.

## Limits
Under 700 KB on disk and under 14 MB decoded (the script prints both). Full-dial opaque art as webp 90 to 95. Crop parts with cv.sub. Reuse one sprite many times.
Fonts: `ls forge/fonts tools/fonts collection3-tools/fonts`. Another font: only from Google Fonts with an open licence (OFL), static ttf into forge/fonts, and tell it in your report.

## Before you say "done"
Put the picture next to his pick on the picker page and next to the eleven faces. Does it look like the same family? Is it as calm? What can go? Take it out, look again.
Check: time right at 10:08, 22:47, 12:00, 6:20; always-on; every look; 1-digit and 2-digit hours; the film row really moves and the new minute works.
