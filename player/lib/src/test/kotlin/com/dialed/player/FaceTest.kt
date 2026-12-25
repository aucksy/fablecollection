package com.dialed.player

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Picture
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.time.Instant
import java.util.Locale
import java.util.TimeZone
import kotlin.math.abs

/** Draws every face in the repo and holds it against photographs of a real Wear OS 6 watch. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class FaceTest {
    private val root = File(System.getProperty("faces.root")!!)
    private val out = File(System.getProperty("shots.out")!!).apply { mkdirs() }
    private val photos = File("src/test/photos")
    private val size = 454

    private class Shot(val name: String, val face: String, val choices: Map<String, String>, val time: String, val tilt: List<Float>, val lean: List<Float>? = null, val date: String = "2026-06-17")

    private fun faces() = root.listFiles()!!.filter { File(it, "app/src/main/res/raw/watchface.xml").exists() }.map { it.name }.sorted()
    private fun player(face: String) = FacePlayer(FolderFaceSource(File(root, "$face/app/src/main/res")))

    private fun shots(): List<Shot> {
        val extra = File(photos, "shots.txt").readLines().map { it.substringBefore('#') }.filter { '|' in it }.map { ln ->
            val p = ln.split('|').map { it.trim() }
            fun map(s: String) = s.split(' ').filter { '=' in it }.associate { it.substringBefore('=') to it.substringAfter('=') }
            val o = map(p.getOrElse(3) { "" })
            Shot(p[0], p[1], map(p.getOrElse(2) { "" }), o["time"] ?: "10:08:36", (o["tilt"] ?: "0:0:9.81").split(':').map { it.toFloat() }, o["lean"]?.split(':')?.map { it.toFloat() }, o["date"] ?: "2026-06-17")
        }
        return faces().filter { File(photos, "$it.png").exists() }.map { Shot(it, it, emptyMap(), "10:08:36", listOf(0f, 0f, 9.81f)) } + extra
    }

    /** What the lab's emulator had to show: no account, no location, no heart. */
    private fun labSlots(p: FacePlayer, steps: Int): Map<String, SlotData> = p.slots.associate { s ->
        s.id to when (s.defaultProvider) {
            "DATE" -> SlotData(text = "17", icon = SlotIcon.CALENDAR)
            "DAY_AND_DATE" -> SlotData(text = "Jun 17", icon = SlotIcon.CALENDAR)
            "WATCH_BATTERY" -> SlotData(text = "78", icon = SlotIcon.BATTERY, value = 78f, max = 100f)
            "STEP_COUNT" -> SlotData(text = "$steps", value = steps.toFloat(), max = 10000f, target = 10000f)
            "SUNRISE_SUNSET" -> SlotData(text = "--", icon = SlotIcon.SUN)
            "NEXT_EVENT" -> SlotData(type = "EMPTY")
            "UNREAD_NOTIFICATION_COUNT" -> SlotData(text = "0", icon = SlotIcon.BELL)
            "HEART_RATE" -> SlotData(type = "EMPTY")
            "WORLD_CLOCK" -> SlotData(text = "6:08AM")
            else -> SlotData(type = "EMPTY")
        }
    }

    private fun state(p: FacePlayer, s: Shot, late: Float, steps: Int, ambient: Float): FaceState {
        val (x, y, z) = s.tilt
        return FaceState(Instant.parse("${s.date}T${s.time}Z").toEpochMilli() + (late * 1000).toLong(), TimeZone.getTimeZone("UTC"), s.lean?.get(0) ?: tiltAngle(x, x, y, z), s.lean?.get(1) ?: tiltAngle(y, x, y, z),
            s.choices, ambient, battery = 78, steps = steps, notifications = 0, heartRate = 0, weather = null, slots = labSlots(p, steps), locale = Locale.US)
    }

    private val shot = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
    private val px = IntArray(size * size)

    private var dim = false

    private fun render(p: FacePlayer, st: FaceState): Bitmap {
        shot.eraseColor(0)
        val c = Canvas(shot)
        p.draw(c, size.toFloat(), st)
        // The watch's system dims every always-on picture evenly; the face does not ask for it.
        if (dim) c.drawColor(Color.argb((255 * 0.148f).toInt(), 0, 0, 0))
        return shot
    }

    /** Mean absolute difference per channel (0..255) inside the dial. [skip] leaves out rectangles in face units. */
    private fun error(photo: IntArray, p: FacePlayer, skip: Boolean): Float {
        shot.getPixels(px, 0, size, 0, 0, size, size)
        val k = p.width / size
        var sum = 0L
        var n = 0
        for (y in 0 until size) for (x in 0 until size) {
            val dx = x - size / 2f; val dy = y - size / 2f
            if (dx * dx + dy * dy > (size / 2f - 1) * (size / 2f - 1)) continue
            if (skip && p.slots.any { it.bounds.contains(x * k, y * k) }) continue
            val a = photo[y * size + x]; val b = px[y * size + x]
            sum += abs((a shr 16 and 255) - (b shr 16 and 255)) + abs((a shr 8 and 255) - (b shr 8 and 255)) + abs((a and 255) - (b and 255))
            n += 3
        }
        return sum.toFloat() / n
    }

    private fun save(b: Bitmap, name: String) = File(out, "$name.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) }

    private fun sheet(photo: Bitmap, mine: Bitmap, name: String) {
        val b = Bitmap.createBitmap(size * 3, size, Bitmap.Config.ARGB_8888)
        val c = Canvas(b)
        c.drawBitmap(photo, 0f, 0f, null)
        c.drawBitmap(mine, size.toFloat(), 0f, null)
        val u = IntArray(size * size); val v = IntArray(size * size)
        photo.getPixels(u, 0, size, 0, 0, size, size); mine.getPixels(v, 0, size, 0, 0, size, size)
        for (i in u.indices) {
            fun d(s: Int) = (abs((u[i] shr s and 255) - (v[i] shr s and 255)) * 3).coerceAtMost(255)
            u[i] = Color.rgb(d(16), d(8), d(0))
        }
        c.drawBitmap(Bitmap.createBitmap(u, size, size, Bitmap.Config.ARGB_8888), size * 2f, 0f, Paint())
        save(b, "sheet-$name")
    }

    @Test fun matchesThePhotos() {
        val report = StringBuilder("shot                         error  limit   second  steps\n")
        val bad = ArrayList<String>()
        for (s in shots()) {
            val p = player(s.face)
            var late = 7f
            var steps = 0
            for (mode in listOf("", "~aod")) {
                val f = File(photos, "${s.name}$mode.png")
                if (!f.exists()) continue
                val photo = BitmapFactory.decodeFile(f.path)
                val want = IntArray(size * size).also { photo.getPixels(it, 0, size, 0, 0, size, size) }
                // The first Lucent photos had a fault in their slots, mended since: leave those slots out.
                val skip = s.name in FIRST
                val amb = if (mode == "") 0f else 1f
                dim = amb == 1f
                fun err(l: Float, n: Int): Float { render(p, state(p, s, l, n, amb)); return error(want, p, skip) }
                if (mode == "") {
                    // The emulator's step counter and the delay of the photo are unknown, so find them.
                    steps = listOf(0, 20, 40, 60).minBy { err(late, it) }
                    late = (0..40).map { it / 2f }.minBy { err(it, steps) }
                }
                val e = err(late, steps)
                save(shot, "${s.name}$mode")
                sheet(photo, shot, "${s.name}$mode")
                val limit = LIMITS["${s.name}$mode"] ?: if (mode == "") LIMIT_AWAKE else LIMIT_AMBIENT
                report.append("%-28s %5.2f  %5.2f   +%4.1fs  %d\n".format(Locale.US, s.name + mode, e, limit, late, steps))
                if (e.isNaN() || e > limit) bad.add("${s.name}$mode %.2f > %.2f".format(Locale.US, e, limit))
            }
        }
        dim = false
        File(out, "errors.txt").writeText(report.toString())
        println(report)
        assertTrue("too far from the photo: $bad", bad.isEmpty())
    }

    /** Which tilt gives the light of the tilted photos. Printed, so tiltAngle() rests on evidence. */
    @Test fun tiltOfThePhotos() {
        for (s in shots().filter { it.tilt[0] != 0f }) {
            val p = player(s.face)
            val photo = BitmapFactory.decodeFile(File(photos, "${s.name}.png").path)
            val want = IntArray(size * size).also { photo.getPixels(it, 0, size, 0, 0, size, size) }
            val st = state(p, s, 7f, 0, 0f)
            val best = (-90..90).map { a ->
                render(p, st.copy(tiltX = a / 2f, tiltY = a / 2f))
                a to error(want, p, true)
            }.sortedBy { it.second }.take(3)
            println("TILT ${s.name}: x+y best at $best, ours is ${st.tiltX + st.tiltY}")
        }
    }

    /** The way the app reads a face: through Android resources, by name. The build puts Lucent-Soleil's in for this. */
    @Test fun readsFromAnApk() {
        val app = org.robolectric.RuntimeEnvironment.getApplication()
        val a = FacePlayer(ResFaceSource(app.resources, app.packageName))
        val b = player("Lucent-Soleil")
        val st = FaceState(1781690916500L, TimeZone.getTimeZone("UTC"), choices = mapOf("tone" to "2"), locale = Locale.US)
        val u = IntArray(size * size).also { render(a, st).getPixels(it, 0, size, 0, 0, size, size) }
        val v = IntArray(size * size).also { render(b, st).getPixels(it, 0, size, 0, 0, size, size) }
        assertTrue("same picture from an APK and a folder", u.contentEquals(v))
        assertTrue(a.warnings.toString(), a.warnings.isEmpty())
        assertTrue(a.settings.map { it.title }.toString(), a.settings.map { it.title } == b.settings.map { it.title } && a.settings[0].title != "cfg_tone")
    }

    @Test fun everyFaceDraws() {
        for (name in faces()) {
            val p = player(name)
            val st = FaceState(Instant.parse("2026-06-17T19:22:48Z").toEpochMilli(), TimeZone.getTimeZone("UTC"), tiltX = 8f, locale = Locale.US)
            render(p, st)
            save(shot, "all-$name")
            val some = IntArray(size * size).also { shot.getPixels(it, 0, size, 0, 0, size, size) }
            assertTrue("$name is blank", some.toSet().size > 8)
            for (set in p.settings) for (o in set.options) render(p, st.copy(choices = mapOf(set.id to o.id)))
            println("FACE %-24s settings %s slots %d smooth %s tilt %s %.1f MB %s".format(name, p.settings.joinToString { "${it.id}:${it.options.size}" }, p.slots.size, p.movesSmoothly, p.followsTilt, p.bitmapBytes / 1e6, p.warnings))
        }
    }

    @Test fun travelsToAmbient() {
        for (name in faces().filter { it.startsWith("Lucent") }) {
            val p = player(name)
            val b = Bitmap.createBitmap(300 * 6, 300, Bitmap.Config.ARGB_8888)
            val c = Canvas(b)
            val st = FaceState(Instant.parse("2026-06-17T10:08:36Z").toEpochMilli(), TimeZone.getTimeZone("UTC"), locale = Locale.US)
            for (i in 0..5) {
                p.draw(c, 300f, st.copy(ambient = i / 5f))
                c.translate(300f, 0f)
            }
            save(b, "travel-$name")
        }
    }

    @Test fun speed() {
        val lines = StringBuilder()
        for (name in faces()) {
            val p = player(name)
            val st = FaceState(1781690916500L, TimeZone.getTimeZone("UTC"), locale = Locale.US)
            val c = Canvas(shot)
            fun run(n: Int, f: (FaceState) -> Unit): Double {
                val t = System.nanoTime()
                for (i in 0 until n) f(st.copy(epochMillis = st.epochMillis + i * 16, tiltX = (i % 40) - 20f))
                return (System.nanoTime() - t) / 1e6 / n
            }
            run(30) { p.draw(c, size.toFloat(), it) }
            val full = run(60) { p.draw(c, size.toFloat(), it) }
            val record = Picture().let { pic -> run(100) { val k = pic.beginRecording(size, size); p.draw(k, size.toFloat(), it); pic.endRecording() } }
            lines.append("MS %-24s software %6.2f   record only %6.3f\n".format(Locale.US, name, full, record))
        }
        println(lines)
        File(out, "speed.txt").writeText(lines.toString())
    }

    private companion object {
        // Mean difference per channel, 0..255. Edges of text and lines alone give 0.5 to 1.8 between two font renderers.
        val FIRST = setOf("soleil-0", "soleil-5", "soleil-9", "abyss-1")
        const val LIMIT_AWAKE = 2.1f
        const val LIMIT_AMBIENT = 1f
        val LIMITS = mapOf(
            // The lab watch had no heart or step data, so two gauge needles are missing in these photos.
            "Vakt-GT" to 3f, "Vakt-NightWatch" to 3f, "Vakt-One" to 3f, "Vakt-Meridian" to 3f,
            // These two never stand still: the light in the glass turns, the dots go round. The delay is found to half a second.
            "pulse-1" to 5f, "overprint-1" to 5f,
            // Looked at, 25 Dec 2026: the same pictures. Loop: the big letters stand two dots apart. Betta: hundreds of hair lines.
            "Lucent-Loop" to 2.5f, "Lucent-Loop~aod" to 2.2f, "Lucent-Betta" to 2.8f, "Lucent-Elixir~aod" to 1.4f,
            // The new faces, held tighter. What is left is the second hand.
            "soleil-0" to 1.3f, "soleil-5" to 1.3f, "soleil-9" to 1.3f, "abyss-1" to 1.3f,
            "soleil-0~aod" to 0.4f, "soleil-5~aod" to 0.4f, "abyss-1~aod" to 0.4f,
        )
    }
}
