package com.dialed.player

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.util.Locale
import java.util.TimeZone

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class ExprTest {
    // 2026-06-17 10:08:36.500 UTC, a Wednesday
    private val at = 1781690916500L
    private val settings = listOf(
        FaceSetting("tone", "Tone", FaceSetting.Kind.COLOR, listOf(FaceOption("0", "A", listOf(-1, 0xFF112233.toInt())), FaceOption("1", "B", listOf(0xFF445566.toInt()))), "0"),
        FaceSetting("on", "On", FaceSetting.Kind.TOGGLE, listOf(FaceOption("TRUE", "", emptyList()), FaceOption("FALSE", "", emptyList())), "TRUE"),
        FaceSetting("list", "L", FaceSetting.Kind.LIST, listOf(FaceOption("t0", "", emptyList()), FaceOption("t1", "", emptyList())), "t0"),
    )
    private val env = Env(settings).apply { update(FaceState(at, TimeZone.getTimeZone("UTC"), tiltX = 60f, tiltY = -10f, locale = Locale.US, steps = 6400)) }

    private fun parse(s: String) = ExprParser(s) { n ->
        if (n.startsWith("CONFIGURATION.")) n.split('.').let { p -> val i = settings.indexOfFirst { it.id == p[1] }; ConfSrc(i, p.getOrNull(2)?.toInt() ?: 0, i == 0) }
        else SOURCES[n] ?: weatherSource(n) ?: throw IllegalArgumentException("unknown $n")
    }.parse()

    private fun num(want: Double, s: String) = assertEquals(s, want, parse(s).num(env), 1e-6)
    private fun text(want: String?, s: String) = assertEquals(s, want, parse(s).text(env))
    private fun color(want: Long, s: String) = assertEquals(s, want.toInt(), parse(s).color(env))

    @Test fun walks() {
        fun at(s: String, sec: Double, dur: Float, dir: Int, ease: String = "LINEAR"): Float {
            val e = Env(settings).apply { update(FaceState(at / 60000 * 60000 + Math.round(sec * 1000), TimeZone.getTimeZone("UTC"), locale = Locale.US)) }
            return Walk(parse(s), dur, Ease.of(ease, null), dir, "MILLI" in s).get(e, true)
        }
        // a hand that must be one second ahead is exactly where the time is, also when the circle starts again
        for (s in listOf(0.0, 0.25, 36.5, 58.9, 59.0, 59.5, 59.99)) {
            assertEquals("cw $s", s * 6, at("([SECOND] + 1) * 6 % 360", s, 1f, 1).toDouble() , 0.02)
            assertEquals("ccw $s", (360 - s * 12 % 360) % 360, (at("360 - ([SECOND] + 1) * 12 % 360", s, 1f, -1).toDouble() + 720) % 360, 0.04)
        }
        // a pendulum: at each end on the full two seconds, in the middle between them
        val sway = "floor([SECOND] / 2) % 2 == 0 ? 10 : -10"
        for ((s, v) in listOf(0.0 to -10.0, 1.0 to 0.0, 1.999 to 10.0, 2.0 to 10.0, 3.0 to 0.0, 4.0 to -10.0)) assertEquals("sway $s", v, at(sway, s, 2f, 0, "EASE_IN_OUT").toDouble(), 0.05)
        // a change between two seconds
        val beat = "[MILLISECOND] >= 300 ? 100 : 0"
        for ((s, v) in listOf(5.29 to 0.0, 5.4 to 50.0, 5.45 to 75.0, 5.7 to 100.0, 6.1 to 50.0, 6.25 to 0.0)) assertEquals("beat $s", v, at(beat, s, 0.2f, 0).toDouble(), 2.0)
    }

    @Test fun arithmetic() {
        num(7.0, "1 + 2 * 3"); num(9.0, "(1+2)*3"); num(0.5, "1/2"); num(0.0, "5/0"); num(0.0, "5 % 0"); num(5.0, "19 % 7"); num(-3.0, "-1 - 2")
        num(-2.0, "~1"); num(7.0, "1|2|4"); num(2.0, "6 & 3"); num(0.0, "!2"); num(1.0, "!0"); num(1.0, "30 + -29"); num(2.5, ".5 + 2")
    }

    @Test fun logic() {
        num(1.0, "1 < 2 && 2 >= 2"); num(1.0, "0 || 3 > 2"); num(0.0, "1 == 2"); num(1.0, "1 != 2"); num(20.0, "0 ? 10 : 20"); num(3.0, "0 ? 1 : (1 ? 3 : 4)")
        num(1.0, "((![IS_24_HOUR_MODE]) && ([HOUR_1_12] >= 2)) ? 1 : 0")
    }

    @Test fun functions() {
        num(3.0, "round(2.5)"); num(2.0, "floor(2.9)"); num(3.0, "ceil(2.1)"); num(0.25, "fract(2.25)"); num(5.0, "clamp(9, 0, 5)"); num(8.0, "pow(2, 3)")
        num(1.0, "sin(rad(90))"); num(3.0, "log2(8)"); num(2.0, "log10(100)"); num(3.0, "cbrt(27)"); num(180.0, "deg(3.141592653589793)"); num(3.0, "abs(-3)")
        num(6.0, "textLength(\"abcdef\")"); text("c d", "subText(\"abc def\", 2, 5)"); text("12,345", "numberFormat(\"#,###\", 12345)")
        text("Jun 17", "icuText(\"MMM d\")")
        num(1.0, "rand(1, 1)")
    }

    @Test fun sources() {
        num(36.5, "[SECOND_MILLISECOND]"); num(10.0, "[HOUR_0_23]"); num((10 + 8 / 60.0) * 30, "[HOUR_0_11_MINUTE] * 30"); text("08", "[MINUTE_Z]"); num(8.0, "[MINUTE_Z]")
        text("Wed", "[DAY_OF_WEEK_S]"); num(4.0, "[DAY_OF_WEEK]"); num(17.0, "[DAY]"); text("June", "[MONTH_F]"); text("AM", "[AMPM_STRING]"); num(64.0, "[STEP_PERCENT]")
        num(40.0, "clamp([ACCELEROMETER_ANGLE_X], -50, 50) + clamp([ACCELEROMETER_ANGLE_Y], -50, 50)"); num(1.0, "[MOON_PHASE_TYPE]"); num(21.0, "[WEATHER.DAYS.1.TEMPERATURE]")
    }

    @Test fun nullsAndText() {
        num(1.0, "[COMPLICATION.TITLE] == null")
        env.comp = SlotData(text = "17", title = "Wed", icon = SlotIcon.BATTERY)
        num(1.0, "[COMPLICATION.TITLE] != null"); num(1.0, "[COMPLICATION.MONOCHROMATIC_IMAGE] != null"); num(0.0, "[COMPLICATION.SMALL_IMAGE] != null")
        num(1.0, "[COMPLICATION.TITLE] == \"Wed\"")
    }

    @Test fun settingsAndColors() {
        color(0xFF112233, "[CONFIGURATION.tone.1]"); num(255.0, "[CONFIGURATION.on] ? 255 : 0"); num(1.0, "[CONFIGURATION.on] == TRUE"); num(1.0, "[CONFIGURATION.list] == \"t0\"")
        color(0xFF00FF00, "extractColorFromColors(#ffff0000 #ff00ff00 #ff0000ff, true, 0.5)"); color(0xFFFF0000, "extractColorFromColors(\"FF0000 00FF00 0000FF\", false, 0.2)")
        color(0xFF97D700, "extractColorFromWeightedColors(#97d700 #FCE300 #ff8200 #f65058 #9461c9, 3 3 2 3 1, false, 0.1)")
        color(0x80FF0000, "colorArgb(128, 255, 0, 0)"); color(0xFFFF0000, "colorRgb(255,0,0)")
    }

    @Test fun badInput() {
        for (s in listOf("1 +", "(1", "foo(1)", "max(1, 2)", // a real watch knows no max
             "[MINUTE", "1 2", "")) assertThrows(s, IllegalArgumentException::class.java) { parse(s) }
    }

    private fun fmt(f: String, vararg a: Ex) = Template(f, arrayOf(*a)).get(env)

    @Test fun printf() {
        assertEquals("08:05", fmt("%02d:%02d", NumK(8.0), NumK(5.0)))
        assertEquals("7", fmt("%d", NumK(7.9)))
        assertEquals("78%", fmt("%d%%", NumK(78.0)))
        assertEquals("3.1", fmt("%.1f", NumK(3.14159)))
        assertEquals("  42", fmt("%4d", NumK(42.0)))
        assertEquals("Wed 17", fmt("%s %s", TextK("Wed"), NumK(17.0)))
        assertEquals("", fmt("%s", NullK))
        assertEquals("a%b", fmt("a%%b"))
    }

    @Test fun timeFormats() {
        assertEquals("10:08", TimeStr("hh:mm", 0).get(env)); assertEquals("10", TimeStr("h", 24).get(env)); assertEquals("08", TimeStr("mm", 0).get(env))
        assertEquals("0", TimeStr("mm_10", 0).get(env)); assertEquals("8", TimeStr("mm_1", 0).get(env)); assertEquals("10:08:36", TimeStr("hh:mm:ss", 0).get(env))
    }

    @Test fun easing() {
        assertEquals(0.5f, Ease.of("EASE_IN_OUT", null).at(0.5f), 0.01f)
        assertEquals(1f, Ease.of("OVERSHOOT", null).at(1f), 0f)
        val t = Travel(NumK(0.0), 0.5f, 0.5f, Ease.of("LINEAR", null), 1)
        assertEquals(0f, t.at(0.5f), 0.001f); assertEquals(0.5f, t.at(0.75f), 0.001f)
        assertEquals(360f, t.mix(350f, 10f, 0.5f, true), 0.001f)
    }
}
