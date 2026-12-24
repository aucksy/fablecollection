# Face player

Draws a real Wear OS watch face live on a phone, from the face's own Watch Face Format XML, pictures and fonts.
Plain Kotlin, `android.graphics.Canvas`, no Compose, no other dependency. minSdk 30.

## Include it

`settings.gradle.kts` (the path is relative to that file):

```kotlin
include(":player")
project(":player").projectDir = file("faces/player/lib")
```

App `build.gradle.kts`: `implementation(project(":player"))`

The library build file names `com.android.library` without a version, so the root `build.gradle.kts` needs
`id("com.android.library") version "9.1.1" apply false` next to the application plugin.

## Use it

```kotlin
val info = packageManager.getPackageArchiveInfo(apk.path, 0)!!
info.applicationInfo!!.sourceDir = apk.path
info.applicationInfo!!.publicSourceDir = apk.path
val res = packageManager.getResourcesForApplication(info.applicationInfo!!)
val player = FacePlayer(ResFaceSource(res, info.packageName))      // slow: off the main thread

player.draw(canvas, sizePx, FaceState(                             // every frame
    epochMillis = now, tiltX = x, tiltY = y, choices = mapOf("tone" to "5"), ambient = 0f))
```

- `settings`: id, title, kind (COLOR, LIST, TOGGLE), options with id, name and colours, `defaultId`. Pass picks back in `choices`.
- `slots`: id, title, bounds in face units (`0..player.width`). Without `FaceState.slots` each shows a sample for its provider.
- `ambient` 0..1 plays the face's own awake to always-on change.
- `movesSmoothly`, `followsTilt`: whether a tile needs every frame, or the sensor. Otherwise one frame a second is enough.
- `blackCorners = false` leaves the outside of the circle untouched. `release()` frees pictures. `warnings` lists what was skipped.

Use one player per place that draws, on one thread at a time. The first draw decodes the pictures near the size asked for;
do it once into a small bitmap off the main thread to avoid a late frame.

## Limits

- Not drawn: InlineImage in text, weather or other pictures from a data source, renderMode ALL (drawn as SOURCE).
- A Transform with an Animation moves (numbers; a colour jumps). The player looks back in time for the last change, so every moment can be drawn alone. AnimatedImage (gif, webp) shows its first frame; SequenceImages play.
- Outline, Shadow and OutGlow only touch text placed inside them, as on the watch. No photo proves their exact look yet.
- WeightedStroke, TextCircular counter-clockwise, HsbFilter, Gyro and Tick follow the documentation only; no face uses them.
- `tiltAngle` is a plain lean in degrees. The watch showed x + y = -18 for a gravity reading of 4:2:8, where it gives +38.

## Proof

`.github/workflows/player.yml` draws every face in the repo and compares it with photos of a Wear OS 6 emulator
(`lib/src/test/photos`). The `player` artifact holds a sheet per photo (photo, player, difference x3), errors and speed.
A new face needs no code. To compare it, add its photo there and, for special settings, a line in `shots.txt`.
