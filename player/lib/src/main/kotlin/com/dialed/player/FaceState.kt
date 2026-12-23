package com.dialed.player

import android.graphics.Bitmap
import java.util.Locale
import java.util.TimeZone

/** Everything a face can react to in one frame. Change what moves, keep the rest: `state.copy(epochMillis = now)`. */
data class FaceState(
    val epochMillis: Long = System.currentTimeMillis(),
    val zone: TimeZone = TimeZone.getDefault(),
    /** Degrees, what the watch calls ACCELEROMETER_ANGLE_X and _Y. See [tiltAngle]. */
    val tiltX: Float = 0f,
    val tiltY: Float = 0f,
    /** Setting id to option id, for example "tone" to "3" or "seconds" to "FALSE". Missing ones use the default. */
    val choices: Map<String, String> = emptyMap(),
    /** 0 = awake, 1 = always-on. Values between play the face's own transition. */
    val ambient: Float = 0f,
    val is24h: Boolean = false,
    val battery: Int = 78,
    val charging: Boolean = false,
    val steps: Int = 6400,
    val stepGoal: Int = 10000,
    val heartRate: Int = 68,
    val notifications: Int = 2,
    val weather: Weather? = Weather(),
    /** Slot id to its data. Missing ones show a sample that fits the slot's default provider. */
    val slots: Map<String, SlotData> = emptyMap(),
    val locale: Locale = Locale.getDefault(),
)

/** [condition] uses the Watch Face Format numbers: 1 clear, 2 cloudy, 6 rain, 7 snow, 8 sunny, 14 partly cloudy. */
data class Weather(
    val temperature: Int = 21,
    val low: Int = 15,
    val high: Int = 24,
    val condition: Int = 1,
    val conditionName: String = "Clear",
    val fahrenheit: Boolean = false,
    val chanceOfRain: Int = 20,
    val uvIndex: Int = 4,
)

/** What one complication shows. [type] is a Watch Face Format type such as "SHORT_TEXT"; null uses the slot's own default. */
data class SlotData(
    val type: String? = null,
    val text: String? = null,
    val title: String? = null,
    val icon: SlotIcon? = null,
    val image: Bitmap? = null,
    val value: Float = 0f,
    val min: Float = 0f,
    val max: Float = 100f,
    /** For GOAL_PROGRESS; 0 means "use [max]". */
    val target: Float = 0f,
)

/** The watch's angle for an accelerometer reading in m/s2: how far one axis leans from level. */
fun tiltAngle(axis: Float, x: Float, y: Float, z: Float): Float {
    val g = kotlin.math.sqrt(x * x + y * y + z * z)
    return if (g < 0.01f) 0f else Math.toDegrees(kotlin.math.asin((axis / g).coerceIn(-1f, 1f)).toDouble()).toFloat()
}

/** Sample data per system provider, in the shape a real watch sends it. */
internal class Samples {
    private val cache = HashMap<String, SlotData>()
    private var day = Long.MIN_VALUE
    private var battery = -1
    private var steps = -1
    private var minute = Long.MIN_VALUE

    fun get(provider: String, e: Env): SlotData {
        val s = e.state
        val c = e.clock
        val m = Math.floorDiv(s.epochMillis, 60000L)
        if (day != c.dayNo || battery != s.battery || steps != s.steps || minute != m) {
            cache.clear()
            day = c.dayNo; battery = s.battery; steps = s.steps; minute = m
        }
        return cache.getOrPut(provider) { make(provider, s, c) }
    }

    private fun make(p: String, s: FaceState, c: Clock): SlotData = when (p) {
        "DATE" -> SlotData(text = "${c.day}", title = c.dowS, icon = SlotIcon.CALENDAR)
        "DAY_AND_DATE" -> SlotData(text = "${c.monthS} ${c.day}", title = c.dowS, icon = SlotIcon.CALENDAR)
        "DAY_OF_WEEK" -> SlotData(text = c.dowS, title = "${c.day}", icon = SlotIcon.CALENDAR)
        "WATCH_BATTERY" -> SlotData(text = "${s.battery}", icon = SlotIcon.BATTERY, value = s.battery.toFloat(), max = 100f)
        "STEP_COUNT" -> SlotData(
            text = if (s.steps < 1000) "${s.steps}" else "%.1fK".format(Locale.US, s.steps / 1000f),
            icon = SlotIcon.STEPS, value = s.steps.toFloat(), max = s.stepGoal.toFloat(), target = s.stepGoal.toFloat(),
        )
        "SUNRISE_SUNSET" -> if (c.hour in 6..18) SlotData(text = if (s.is24h) "18:42" else "6:42PM", title = "Sunset", icon = SlotIcon.SUN)
        else SlotData(text = if (s.is24h) "06:08" else "6:08AM", title = "Sunrise", icon = SlotIcon.SUN)
        "NEXT_EVENT" -> SlotData(text = "11:30", title = "Review", icon = SlotIcon.CALENDAR)
        "UNREAD_NOTIFICATION_COUNT" -> SlotData(text = "${s.notifications}", icon = SlotIcon.BELL)
        "WORLD_CLOCK" -> {
            val t = Clock(TimeZone.getTimeZone("Asia/Tokyo"), s.locale)
            t.update(s.epochMillis)
            SlotData(text = "${if (s.is24h) t.hour else t.hour12}:${Z[t.minute]}${if (s.is24h) "" else t.ampm[if (t.hour >= 12) 1 else 0]}", title = "TYO", icon = SlotIcon.CLOCK)
        }
        "TIME_AND_DATE" -> SlotData(text = "${if (s.is24h) c.hour else c.hour12}:${Z[c.minute]}", title = "${c.dowS} ${c.day}", icon = SlotIcon.CLOCK)
        "HEART_RATE" -> SlotData(text = "${s.heartRate}", icon = SlotIcon.HEART, value = s.heartRate.toFloat(), max = 200f)
        else -> SlotData(type = "EMPTY")
    }
}
