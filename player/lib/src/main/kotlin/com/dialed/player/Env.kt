package com.dialed.player

import java.text.DateFormatSymbols
import java.time.LocalDate
import java.time.format.TextStyle
import java.util.Calendar
import java.util.Locale
import java.util.TimeZone

/** One wall clock: the zone and language that a Localization can change for part of a face. */
internal class Clock(val zone: TimeZone, val locale: Locale) {
    var dayNo = Long.MIN_VALUE; private set
    var ms = 0; private set
    var second = 0; private set
    var minute = 0; private set
    var hour = 0; private set
    var date: LocalDate = LocalDate.EPOCH; private set
    var dowS = ""; private set
    var dowF = ""; private set
    var monthS = ""; private set
    var monthF = ""; private set
    val ampm: Array<String> = DateFormatSymbols(locale).amPmStrings
    val hour12 get() = if (hour % 12 == 0) 12 else hour % 12
    val day get() = date.dayOfMonth
    val month get() = date.monthValue
    val dow get() = date.dayOfWeek.value % 7 + 1
    val firstDow: Int = Calendar.getInstance(zone, locale).firstDayOfWeek

    fun update(epoch: Long) {
        val local = epoch + zone.getOffset(epoch)
        val inDay = Math.floorMod(local, DAY).toInt()
        ms = inDay % 1000
        second = inDay / 1000 % 60
        minute = inDay / 60000 % 60
        hour = inDay / 3600000
        val d = Math.floorDiv(local, DAY)
        if (d == dayNo) return
        dayNo = d
        date = LocalDate.ofEpochDay(d)
        dowS = date.dayOfWeek.getDisplayName(TextStyle.SHORT, locale)
        dowF = date.dayOfWeek.getDisplayName(TextStyle.FULL, locale)
        monthS = date.month.getDisplayName(TextStyle.SHORT, locale)
        monthF = date.month.getDisplayName(TextStyle.FULL, locale)
    }

    private companion object { const val DAY = 86400000L }
}

/** The values one frame is drawn with. One per player, reused. */
internal class Env(private val settings: List<FaceSetting>) {
    var state = FaceState()
    var clock = Clock(state.zone, state.locale)
    var comp: SlotData? = null
    val samples = Samples()
    private var main = clock
    private val others = HashMap<String, Clock>()
    private val pasts = java.util.IdentityHashMap<Clock, Clock>()
    private val chosen = IntArray(settings.size) { settings[it].defaultIndex }
    private var seen: Map<String, String>? = null

    fun option(i: Int): FaceOption = settings[i].options[chosen[i]]
    fun chosen(i: Int) = chosen[i]

    fun update(s: FaceState) {
        state = s
        if (main.zone !== s.zone && main.zone != s.zone || main.locale != s.locale) {
            main = Clock(s.zone, s.locale)
            others.clear()
            pasts.clear()
        }
        clock = main
        clock.update(s.epochMillis)
        if (seen !== s.choices) {
            seen = s.choices
            for (i in chosen.indices) {
                val want = s.choices[settings[i].id]
                val at = if (want == null) -1 else settings[i].options.indexOfFirst { it.id.equals(want, true) }
                chosen[i] = if (at >= 0) at else settings[i].defaultIndex
            }
        }
    }

    /** What [x] was, or will be, at another time. Only the clock moves; the wrist and the body stay as they are now. */
    fun numAt(x: Ex, epoch: Long): Double {
        val here = clock
        val past = pasts.getOrPut(here) { Clock(here.zone, here.locale) }
        past.update(epoch)
        clock = past
        try { return x.num(this) } finally { clock = here }
    }

    /** The clock for a Localization, kept from frame to frame. */
    fun clockFor(key: String, zone: String?, locales: String?): Clock {
        val c = others[key] ?: Clock(
            if (zone.isNullOrEmpty()) main.zone else TimeZone.getTimeZone(zone),
            locale(locales),
        ).also { others[key] = it }
        c.update(state.epochMillis)
        return c
    }

    private fun locale(list: String?): Locale {
        val all = (list ?: "").split(' ').filter { it.isNotBlank() }.map { Locale.forLanguageTag(it.replace('_', '-')) }
        return all.firstOrNull { it.language == main.locale.language } ?: all.firstOrNull() ?: main.locale
    }
}

/** For constants, which never look at it. */
internal val NO_ENV: Env by lazy { Env(emptyList()) }

/** Days since new moon, and the eight named phases, as the format defines them on a 28 day scale. */
private fun moonAge(ms: Long): Double {
    val days = (ms - 947182440000L) / 86400000.0
    val m = 29.530588853
    return (((days % m) + m) % m) / m * 28
}

private val MOON = arrayOf("New Moon", "Evening Crescent", "First Quarter", "Waxing Gibbous", "Full Moon", "Waning Gibbous", "Last Quarter", "Morning Crescent")
private fun moonType(ms: Long): Int {
    val a = moonAge(ms)
    return if (a < 0.5 || a >= 27.5) 0 else if (a < 6.5) 1 else if (a < 7.5) 2 else if (a < 13.5) 3 else if (a < 14.5) 4 else if (a < 20.5) 5 else if (a < 21.5) 6 else 7
}

private fun offsetText(ms: Int): String {
    val m = ms / 60000
    val h = Math.abs(m) / 60
    return (if (m < 0) "-" else "+") + h + (if (m % 60 == 0) "" else ":" + Z[Math.abs(m) % 60])
}

private fun n(f: NumFn) = NumSrc(f)
private fun t(f: TextFn) = TextSrc(null, f)
private fun z(f: NumFn) = TextSrc(f) { Z[f.get(it).toInt().coerceIn(0, 99)] }

/** Sources that need a frame every few milliseconds, and those that follow the wrist. */
internal val SMOOTH = setOf("MILLISECOND", "SECOND_MILLISECOND", "UTC_TIMESTAMP")

internal val SOURCES: Map<String, Ex> = HashMap<String, Ex>().apply {
    put("UTC_TIMESTAMP", n { it.state.epochMillis.toDouble() })
    put("MILLISECOND", n { it.clock.ms.toDouble() })
    put("SECOND", n { it.clock.second.toDouble() })
    put("SECOND_Z", z { it.clock.second.toDouble() })
    put("SECOND_TENS_DIGIT", n { (it.clock.second / 10).toDouble() })
    put("SECOND_UNITS_DIGIT", n { (it.clock.second % 10).toDouble() })
    put("SECOND_MILLISECOND", n { it.clock.second + it.clock.ms / 1000.0 })
    put("SECONDS_IN_DAY", n { it.clock.hour * 3600.0 + it.clock.minute * 60 + it.clock.second })
    put("SECONDS_SINCE_EPOCH", n { Math.floorDiv(it.state.epochMillis, 1000L).toDouble() })
    put("MINUTE", n { it.clock.minute.toDouble() })
    put("MINUTE_Z", z { it.clock.minute.toDouble() })
    put("MINUTE_TENS_DIGIT", n { (it.clock.minute / 10).toDouble() })
    put("MINUTE_UNITS_DIGIT", n { (it.clock.minute % 10).toDouble() })
    put("MINUTE_SECOND", n { it.clock.minute + (it.clock.second + it.clock.ms / 1000.0) / 60 })
    put("MINUTES_SINCE_EPOCH", n { Math.floorDiv(it.state.epochMillis, 60000L).toDouble() })
    put("HOUR_0_11", n { (it.clock.hour % 12).toDouble() })
    put("HOUR_0_11_Z", z { (it.clock.hour % 12).toDouble() })
    put("HOUR_0_11_MINUTE", n { it.clock.hour % 12 + it.clock.minute / 60.0 })
    put("HOUR_1_12", n { it.clock.hour12.toDouble() })
    put("HOUR_1_12_Z", z { it.clock.hour12.toDouble() })
    put("HOUR_1_12_MINUTE", n { it.clock.hour12 + it.clock.minute / 60.0 })
    put("HOUR_0_23", n { it.clock.hour.toDouble() })
    put("HOUR_0_23_Z", z { it.clock.hour.toDouble() })
    put("HOUR_0_23_MINUTE", n { it.clock.hour + it.clock.minute / 60.0 })
    put("HOUR_1_24", n { (if (it.clock.hour == 0) 24 else it.clock.hour).toDouble() })
    put("HOUR_1_24_Z", z { (if (it.clock.hour == 0) 24 else it.clock.hour).toDouble() })
    put("HOUR_1_24_MINUTE", n { (if (it.clock.hour == 0) 24 else it.clock.hour) + it.clock.minute / 60.0 })
    put("HOUR_TENS_DIGIT", n { ((if (it.state.is24h) it.clock.hour else it.clock.hour12) / 10).toDouble() })
    put("HOUR_UNITS_DIGIT", n { ((if (it.state.is24h) it.clock.hour else it.clock.hour12) % 10).toDouble() })
    put("HOURS_SINCE_EPOCH", n { Math.floorDiv(it.state.epochMillis, 3600000L).toDouble() })
    put("DAY", n { it.clock.day.toDouble() })
    put("DAY_Z", z { it.clock.day.toDouble() })
    put("DAY_HOUR", n { it.clock.day + it.clock.hour / 24.0 })
    put("DAY_0_30", n { it.clock.day - 1.0 })
    put("DAY_0_30_HOUR", n { it.clock.day - 1 + it.clock.hour / 24.0 })
    put("DAY_OF_YEAR", n { it.clock.date.dayOfYear.toDouble() })
    put("DAY_OF_WEEK", n { it.clock.dow.toDouble() })
    put("DAY_OF_WEEK_F", t { it.clock.dowF })
    put("DAY_OF_WEEK_S", t { it.clock.dowS })
    put("FIRST_DAY_OF_WEEK", n { it.clock.firstDow.toDouble() })
    put("MONTH", n { it.clock.month.toDouble() })
    put("MONTH_Z", z { it.clock.month.toDouble() })
    put("MONTH_F", t { it.clock.monthF })
    put("MONTH_S", t { it.clock.monthS })
    put("DAYS_IN_MONTH", n { it.clock.date.lengthOfMonth().toDouble() })
    put("MONTH_DAY", n { it.clock.month + (it.clock.day - 1.0) / it.clock.date.lengthOfMonth() })
    put("MONTH_0_11", n { it.clock.month - 1.0 })
    put("MONTH_0_11_DAY", n { it.clock.month - 1 + (it.clock.day - 1.0) / it.clock.date.lengthOfMonth() })
    put("YEAR", n { it.clock.date.year.toDouble() })
    put("YEAR_S", n { it.clock.date.year % 100.0 })
    put("YEAR_MONTH", n { it.clock.date.year + (it.clock.month - 1) / 12.0 })
    put("YEAR_MONTH_DAY", n { it.clock.date.year + (it.clock.month - 1 + (it.clock.day - 1.0) / it.clock.date.lengthOfMonth()) / 12.0 })
    put("WEEK_IN_MONTH", n { (it.clock.day - 1) / 7 + 1.0 })
    put("WEEK_IN_YEAR", n { (it.clock.date.dayOfYear - 1) / 7 + 1.0 })
    put("IS_24_HOUR_MODE", n { if (it.state.is24h) 1.0 else 0.0 })
    put("IS_DAYLIGHT_SAVING_TIME", n { if (it.clock.zone.getOffset(it.state.epochMillis) != it.clock.zone.rawOffset) 1.0 else 0.0 })
    put("TIMEZONE", t { it.clock.zone.getDisplayName(it.clock.locale) })
    put("TIMEZONE_ABB", t { val c = it.clock; c.zone.getDisplayName(c.zone.getOffset(it.state.epochMillis) != c.zone.rawOffset, TimeZone.SHORT, c.locale) })
    put("TIMEZONE_ID", t { it.clock.zone.id })
    put("TIMEZONE_OFFSET", t { offsetText(it.clock.zone.rawOffset) })
    put("TIMEZONE_OFFSET_DST", t { offsetText(it.clock.zone.getOffset(it.state.epochMillis)) })
    put("TIMEZONE_OFFSET_MINUTES", n { it.clock.zone.rawOffset / 60000.0 })
    put("TIMEZONE_OFFSET_MINUTES_DST", n { it.clock.zone.getOffset(it.state.epochMillis) / 60000.0 })
    put("AMPM_STATE", n { if (it.clock.hour >= 12) 1.0 else 0.0 })
    put("AMPM_POSITION", n { 1.0 })
    put("AMPM_STRING", t { it.clock.ampm[if (it.clock.hour >= 12) 1 else 0] })
    put("AMPM_STRING_SHORT", t { "" }) // the watch leaves this one empty
    put("AMPM_STRING_ENG", t { if (it.clock.hour >= 12) "PM" else "AM" })
    put("LANGUAGE_CODE", t { it.clock.locale.language })
    put("LANGUAGE_COUNTRY_CODE", t { it.clock.locale.country })
    put("LANGUAGE_LOCALE_NAME", t { it.clock.locale.toString() })
    put("LANGUAGE_TEXT_DIRECTION", n { android.text.TextUtils.getLayoutDirectionFromLocale(it.clock.locale).toDouble() })
    put("BATTERY_PERCENT", n { it.state.battery.toDouble() })
    put("BATTERY_CHARGING_STATUS", n { if (it.state.charging) 1.0 else 0.0 })
    put("BATTERY_IS_LOW", n { if (it.state.battery <= 15 && !it.state.charging) 1.0 else 0.0 })
    put("BATTERY_TEMPERATURE_CELSIUS", n { 28.0 })
    put("BATTERY_TEMPERATURE_FAHRENHEIT", n { 82.4 })
    put("MOON_PHASE_POSITION", n { Math.floor(moonAge(it.state.epochMillis)) })
    put("MOON_PHASE_TYPE", n { moonType(it.state.epochMillis).toDouble() })
    put("MOON_PHASE_TYPE_STRING", t { MOON[moonType(it.state.epochMillis)] })
    put("ACCELEROMETER_IS_SUPPORTED", n { 1.0 })
    put("ACCELEROMETER_X", n { 9.81 * Math.sin(Math.toRadians(it.state.tiltX.toDouble())) })
    put("ACCELEROMETER_Y", n { 9.81 * Math.sin(Math.toRadians(it.state.tiltY.toDouble())) })
    put("ACCELEROMETER_Z", n { 9.81 })
    put("ACCELEROMETER_ANGLE_X", n { it.state.tiltX.toDouble() })
    put("ACCELEROMETER_ANGLE_Y", n { it.state.tiltY.toDouble() })
    put("ACCELEROMETER_ANGLE_Z", n { 90.0 - Math.hypot(it.state.tiltX.toDouble(), it.state.tiltY.toDouble()) })
    put("ACCELEROMETER_ANGLE_XY", n { it.state.tiltX.toDouble() + it.state.tiltY })
    put("STEP_COUNT", n { it.state.steps.toDouble() })
    put("STEP_GOAL", n { it.state.stepGoal.toDouble() })
    put("STEP_PERCENT", n { if (it.state.stepGoal <= 0) 0.0 else Math.rint(it.state.steps * 100.0 / it.state.stepGoal).coerceIn(0.0, 100.0) })
    put("HEART_RATE", n { it.state.heartRate.toDouble() })
    put("HEART_RATE_Z", TextSrc(NumFn { it.state.heartRate.toDouble() }) { e -> e.state.heartRate.let { h -> if (h in 0..99) Z[h] else "$h" } })
    put("UNREAD_NOTIFICATION_COUNT", n { it.state.notifications.toDouble() })

    put("COMPLICATION.TEXT", t { it.comp?.text })
    put("COMPLICATION.TITLE", t { it.comp?.title })
    for (k in listOf("MONOCHROMATIC_IMAGE", "MONOCHROMATIC_IMAGE_AMBIENT")) put("COMPLICATION.$k", HasSrc { it.comp?.icon != null })
    for (k in listOf("SMALL_IMAGE", "SMALL_IMAGE_AMBIENT", "PHOTO_IMAGE")) put("COMPLICATION.$k", HasSrc { it.comp?.image != null })
    put("COMPLICATION.RANGED_VALUE_VALUE", n { it.comp?.value?.toDouble() ?: 0.0 })
    put("COMPLICATION.RANGED_VALUE_MIN", n { it.comp?.min?.toDouble() ?: 0.0 })
    put("COMPLICATION.RANGED_VALUE_MAX", n { it.comp?.max?.toDouble() ?: 0.0 })
    put("COMPLICATION.GOAL_PROGRESS_VALUE", n { it.comp?.value?.toDouble() ?: 0.0 })
    put("COMPLICATION.GOAL_PROGRESS_TARGET_VALUE", n { e -> e.comp?.let { if (it.target > 0f) it.target else it.max }?.toDouble() ?: 0.0 })
}

/** WEATHER.*, also WEATHER.HOURS.3.* and WEATHER.DAYS.1.*, all answered from the one sample. */
internal fun weatherSource(name: String): Ex? {
    val p = name.split('.')
    val ahead = if (p.getOrNull(1) == "HOURS") p.getOrNull(2)?.toIntOrNull() ?: return null else 0
    fun num(f: (Weather) -> Int) = NumSrc { e -> val w = e.state.weather; if (w == null) 0.0 else f(w).toDouble() }
    return when (p.last()) {
        "IS_AVAILABLE" -> num { 1 }
        "IS_ERROR" -> num { 0 }
        "CONDITION", "CONDITION_DAY", "CONDITION_NIGHT" -> num { it.condition }
        "CONDITION_NAME", "CONDITION_DAY_NAME", "CONDITION_NIGHT_NAME" -> TextSrc(null) { it.state.weather?.conditionName ?: "" }
        "IS_DAY" -> NumSrc { e -> if ((e.clock.hour + ahead) % 24 in 6..18) 1.0 else 0.0 }
        "TEMPERATURE" -> num { it.temperature }
        "TEMPERATURE_UNIT" -> num { if (it.fahrenheit) 2 else 1 }
        "TEMPERATURE_LOW", "DAY_TEMPERATURE_LOW" -> num { it.low }
        "TEMPERATURE_HIGH", "DAY_TEMPERATURE_HIGH" -> num { it.high }
        "CHANCE_OF_PRECIPITATION", "CHANCE_OF_PRECIPITATION_NIGHT" -> num { it.chanceOfRain }
        "UV_INDEX" -> num { it.uvIndex }
        "LAST_UPDATED" -> NumSrc { it.state.epochMillis.toDouble() }
        else -> null
    }
}
