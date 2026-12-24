package com.dialed.player

/** How a value travels between awake and always-on. */
internal class Travel(val to: Ex, private val start: Float, private val dur: Float, private val ease: Ease, private val dir: Int) {
    /** 0 awake .. 1 ambient, may overshoot. */
    fun at(p: Float): Float {
        if (p <= 0f) return 0f
        if (p >= 1f) return 1f
        val t = if (dur <= 0f) (if (p >= start) 1f else 0f) else ((p - start) / dur).coerceIn(0f, 1f)
        return ease.at(t)
    }

    fun mix(a: Float, b: Float, k: Float, angle: Boolean): Float {
        var to = b
        if (angle && dir > 0) while (to < a) to += 360f
        if (angle && dir < 0) while (to > a) to -= 360f
        return if (k == 1f) b else a + (to - a) * k
    }
}

/**
 * A Transform with an Animation: when its value changes, it walks from the old value to the new one.
 * Nothing is remembered between frames: the player looks back in time for the change, so any moment can be drawn by itself.
 * [fine] = the expression reads milliseconds, so it can change at any time. All others change on a full second.
 */
internal class Walk(private val x: Ex, dur: Float, private val ease: Ease, dir: Int, private val fine: Boolean) {
    private val ms = (dur * 1000).toLong().coerceIn(1, 10_000)
    private val way = Travel(x, 0f, 1f, ease, dir)

    fun get(e: Env, angle: Boolean): Float {
        val now = x.num(e)
        val t = e.state.epochMillis
        var ago = if (fine) STEP else Math.floorMod(t, 1000L)
        while (ago < ms || fine && ago < ms + STEP) {
            val old = e.numAt(x, if (fine) t - ago else t - ago - 1)
            if (old != now) {
                if (fine) {  // the change is somewhere in this step: find it
                    var near = ago - STEP
                    while (ago - near > 2) { val m = (ago + near) / 2; if (e.numAt(x, t - m) == now) near = m else ago = m }
                }
                return way.mix(old.toFloat(), now.toFloat(), ease.at(ago.toFloat() / ms), angle)
            }
            ago += if (fine) STEP else 1000L
        }
        return now.toFloat()
    }

    private companion object { const val STEP = 40L }
}

internal class Ease(private val kind: String, private val x1: Float, private val y1: Float, private val x2: Float, private val y2: Float) {
    fun at(t: Float): Float {
        if (t <= 0f) return 0f
        if (t >= 1f) return 1f
        if (kind == "LINEAR") return t
        if (kind == "OVERSHOOT") { val u = t - 1; return u * u * (3f * u + 2f) + 1f }
        return bezier(t, x1, y1, x2, y2)
    }

    companion object {
        fun of(kind: String?, controls: String?): Ease = when (kind) {
            "EASE_IN" -> Ease(kind, 0.42f, 0f, 1f, 1f)
            "EASE_OUT" -> Ease(kind, 0f, 0f, 0.58f, 1f)
            "EASE_IN_OUT" -> Ease(kind, 0.42f, 0f, 0.58f, 1f)
            "OVERSHOOT" -> Ease(kind, 0f, 0f, 1f, 1f)
            "CUBIC_BEZIER" -> {
                val c = (controls ?: "").trim().split(Regex("[\\s,]+")).mapNotNull { it.toFloatOrNull() }
                if (c.size == 4) Ease(kind, c[0].coerceIn(0f, 1f), c[1], c[2].coerceIn(0f, 1f), c[3]) else Ease("LINEAR", 0f, 0f, 1f, 1f)
            }
            else -> Ease("LINEAR", 0f, 0f, 1f, 1f)
        }
    }
}

/** y of a CSS cubic-bezier at x = [t]. */
internal fun bezier(t: Float, x1: Float, y1: Float, x2: Float, y2: Float): Float {
    var lo = 0f
    var hi = 1f
    var s = t
    for (i in 0 until 18) {
        val x = 3 * (1 - s) * (1 - s) * s * x1 + 3 * (1 - s) * s * s * x2 + s * s * s
        if (x < t) lo = s else hi = s
        s = (lo + hi) / 2
    }
    return 3 * (1 - s) * (1 - s) * s * y1 + 3 * (1 - s) * s * s * y2 + s * s * s
}

/** A number attribute: its written value, then Transform, then Gyro, then the ambient Variant. */
internal class Num(private val base: Ex, private val tx: Ex?, private val by: Boolean, private val gyro: Ex?, private val scales: Boolean,
                   private val amb: Travel?, private val angle: Boolean, private val walk: Walk? = null) {
    val constant = base.constant && tx == null && gyro == null && amb == null
    private val fixed = if (constant) base.num(NO_ENV).toFloat() else 0f

    fun get(e: Env): Float {
        if (constant) return fixed
        var v = if (tx == null) base.num(e).toFloat() else {
            val to = walk?.get(e, angle) ?: tx.num(e).toFloat()
            if (by) base.num(e).toFloat() + to else to
        }
        if (gyro != null) v = if (scales) v * gyro.num(e).toFloat() else v + gyro.num(e).toFloat()
        val p = e.state.ambient
        if (amb != null && p > 0f) v = amb.mix(v, amb.to.num(e).toFloat(), amb.at(p), angle)
        return if (v.isNaN()) 0f else v
    }

    /** So another attribute can refer to this one. */
    val asEx: Ex by lazy { NumSrc { get(it).toDouble() } }

    companion object {
        fun of(v: Float) = Num(NumK(v.toDouble()), null, false, null, false, null, false)
    }
}

internal class Col(private val base: Ex, private val tx: Ex?, private val amb: Travel?) {
    val constant = base.constant && tx == null && amb == null
    private val fixed = if (constant) base.color(NO_ENV) else 0

    fun get(e: Env): Int {
        if (constant) return fixed
        val c = (tx ?: base).color(e)
        val p = e.state.ambient
        return if (amb == null || p <= 0f) c else lerpColor(c, amb.to.color(e), amb.at(p).coerceIn(0f, 1f))
    }

    val asEx: Ex by lazy { ColorSrc { get(it) } }

    companion object { val WHITE = Col(ColorK(-1), null, null) }
}
