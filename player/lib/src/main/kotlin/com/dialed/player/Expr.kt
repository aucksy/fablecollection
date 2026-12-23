package com.dialed.player

import java.text.DecimalFormat
import java.text.DecimalFormatSymbols
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.abs
import kotlin.math.floor

/** A compiled expression. Numbers never allocate; text is rebuilt only when its input changes. */
internal abstract class Ex {
    enum class Kind { NUM, TEXT, COLOR, ANY, NULL }

    open val kind get() = Kind.NUM
    open val constant get() = false
    abstract fun num(e: Env): Double
    open fun text(e: Env): String? = plain(num(e))
    open fun color(e: Env): Int = parseColor(text(e))
    open fun isNull(e: Env) = false
    fun yes(e: Env) = num(e) != 0.0
}

internal class NumK(private val v: Double) : Ex() {
    private val s = plain(v)
    override val constant get() = true
    override fun num(e: Env) = v
    override fun text(e: Env) = s
}

internal class TextK(private val s: String) : Ex() {
    private val n = toNum(s)
    private val c = parseColor(s)
    override val kind get() = Kind.TEXT
    override val constant get() = true
    override fun num(e: Env) = n
    override fun text(e: Env) = s
    override fun color(e: Env) = c
}

internal class ColorK(private val c: Int) : Ex() {
    private val s = "#%08x".format(c)
    override val kind get() = Kind.COLOR
    override val constant get() = true
    override fun num(e: Env) = c.toDouble()
    override fun text(e: Env) = s
    override fun color(e: Env) = c
}

internal object NullK : Ex() {
    override val kind get() = Kind.NULL
    override val constant get() = true
    override fun num(e: Env) = 0.0
    override fun text(e: Env): String? = null
    override fun color(e: Env) = 0
    override fun isNull(e: Env) = true
}

internal fun interface NumFn { fun get(e: Env): Double }
internal fun interface TextFn { fun get(e: Env): String? }
internal fun interface ColorFn { fun get(e: Env): Int }

internal class NumSrc(private val f: NumFn) : Ex() {
    override fun num(e: Env) = f.get(e)
}

/** Text from the watch; [n] is its number when it has one. */
internal class TextSrc(private val n: NumFn?, private val t: TextFn) : Ex() {
    override val kind get() = if (n != null) Kind.ANY else Kind.TEXT
    override fun num(e: Env) = n?.get(e) ?: toNum(t.get(e))
    override fun text(e: Env) = t.get(e)
    override fun isNull(e: Env) = t.get(e) == null
}

/** Something that is only there or not there, such as a picture. */
internal class HasSrc(private val f: (Env) -> Boolean) : Ex() {
    override val kind get() = Kind.ANY
    override fun num(e: Env) = if (f(e)) 1.0 else 0.0
    override fun text(e: Env) = if (f(e)) "image" else null
    override fun isNull(e: Env) = !f(e)
}

internal class ColorSrc(private val f: ColorFn) : Ex() {
    override val kind get() = Kind.COLOR
    override fun num(e: Env) = f.get(e).toDouble()
    override fun text(e: Env) = "#%08x".format(f.get(e))
    override fun color(e: Env) = f.get(e)
}

/** [CONFIGURATION.id.n]: the chosen option of a setting. */
internal class ConfSrc(private val setting: Int, private val nth: Int, private val colors: Boolean) : Ex() {
    override val kind get() = if (colors) Kind.COLOR else Kind.ANY
    override fun num(e: Env) = if (colors) color(e).toDouble() else e.option(setting).number
    override fun text(e: Env): String = if (colors) "#%08x".format(color(e)) else e.option(setting).id
    override fun color(e: Env): Int {
        val c = e.option(setting).colorInts
        return if (c.isEmpty()) -1 else c[nth.coerceIn(0, c.size - 1)]
    }
    fun all(e: Env): IntArray = e.option(setting).colorInts
}

/** [REFERENCE.name]: another attribute's live value, bound when the whole face is read. */
internal class RefSrc : Ex() {
    var to: Ex? = null
    private var busy = false
    override fun num(e: Env): Double {
        val t = to
        if (t == null || busy) return 0.0
        busy = true
        try { return t.num(e) } finally { busy = false }
    }
    override fun color(e: Env): Int = to?.color(e) ?: -1
}

internal class Neg(private val a: Ex) : Ex() { override fun num(e: Env) = -a.num(e) }
internal class Not(private val a: Ex) : Ex() { override fun num(e: Env) = if (a.num(e) == 0.0) 1.0 else 0.0 }
internal class Inv(private val a: Ex) : Ex() { override fun num(e: Env) = a.num(e).toLong().inv().toDouble() }

internal class Bin(private val op: String, private val a: Ex, private val b: Ex) : Ex() {
    private val o = OPS.indexOf(op)
    override fun num(e: Env): Double = when (o) {
        0 -> a.num(e) + b.num(e)
        1 -> a.num(e) - b.num(e)
        2 -> a.num(e) * b.num(e)
        3 -> { val d = b.num(e); if (d == 0.0) 0.0 else a.num(e) / d }
        4 -> { val d = b.num(e); if (d == 0.0) 0.0 else a.num(e) % d }
        5 -> if (a.num(e) < b.num(e)) 1.0 else 0.0
        6 -> if (a.num(e) <= b.num(e)) 1.0 else 0.0
        7 -> if (a.num(e) > b.num(e)) 1.0 else 0.0
        8 -> if (a.num(e) >= b.num(e)) 1.0 else 0.0
        9 -> if (same(e)) 1.0 else 0.0
        10 -> if (same(e)) 0.0 else 1.0
        11 -> if (a.yes(e) && b.yes(e)) 1.0 else 0.0
        12 -> if (a.yes(e) || b.yes(e)) 1.0 else 0.0
        13 -> (a.num(e).toLong() and b.num(e).toLong()).toDouble()
        else -> (a.num(e).toLong() or b.num(e).toLong()).toDouble()
    }

    private fun same(e: Env): Boolean {
        if (a.kind == Kind.NULL) return b.isNull(e)
        if (b.kind == Kind.NULL) return a.isNull(e)
        if (a.kind == Kind.TEXT || b.kind == Kind.TEXT) {
            val x = a.text(e) ?: ""
            val y = b.text(e) ?: ""
            return x == y || (x.toDoubleOrNull() ?: return false) == (y.toDoubleOrNull() ?: return false)
        }
        if (a.kind == Kind.COLOR && b.kind == Kind.COLOR) return a.color(e) == b.color(e)
        return a.num(e) == b.num(e)
    }

    companion object {
        val OPS = listOf("+", "-", "*", "/", "%", "<", "<=", ">", ">=", "==", "!=", "&&", "||", "&", "|")
    }
}

internal class Pick(private val c: Ex, private val a: Ex, private val b: Ex) : Ex() {
    override val kind get() = if (a.kind == b.kind) a.kind else if (a.kind == Kind.NULL) b.kind else if (b.kind == Kind.NULL) a.kind else Kind.ANY
    override fun num(e: Env) = if (c.yes(e)) a.num(e) else b.num(e)
    override fun text(e: Env) = if (c.yes(e)) a.text(e) else b.text(e)
    override fun color(e: Env) = if (c.yes(e)) a.color(e) else b.color(e)
    override fun isNull(e: Env) = if (c.yes(e)) a.isNull(e) else b.isNull(e)
}

internal class Fn1(private val name: String, private val a: Ex) : Ex() {
    private val o = NAMES.indexOf(name)
    override fun num(e: Env): Double {
        val v = a.num(e)
        return when (o) {
            0 -> floor(v + 0.5)
            1 -> floor(v)
            2 -> Math.ceil(v)
            3 -> v - floor(v)
            4 -> Math.sin(v)
            5 -> Math.cos(v)
            6 -> Math.tan(v)
            7 -> Math.asin(v)
            8 -> Math.acos(v)
            9 -> Math.atan(v)
            10 -> abs(v)
            11 -> Math.log(v)
            12 -> Math.log10(v) / LOG2
            13 -> Math.log10(v)
            14 -> if (v < 0) 0.0 else Math.sqrt(v)
            15 -> Math.cbrt(v)
            16 -> Math.exp(v)
            17 -> Math.expm1(v)
            18 -> Math.toDegrees(v)
            else -> Math.toRadians(v)
        }
    }

    companion object {
        private val LOG2 = Math.log10(2.0)
        val NAMES = listOf("round", "floor", "ceil", "fract", "sin", "cos", "tan", "asin", "acos", "atan", "abs", "log", "log2", "log10",
            "sqrt", "cbrt", "exp", "expm1", "deg", "rad")
    }
}

internal class Clamp(private val v: Ex, private val a: Ex, private val b: Ex) : Ex() {
    override fun num(e: Env): Double {
        val x = v.num(e)
        val lo = a.num(e)
        val hi = b.num(e)
        return if (x < lo) lo else if (x > hi) hi else x
    }
}

internal class Fn2(private val name: String, private val a: Ex, private val b: Ex) : Ex() {
    override fun num(e: Env): Double = when (name) {
        "pow" -> Math.pow(a.num(e), b.num(e))
        "atan2" -> Math.atan2(a.num(e), b.num(e))
        "min" -> minOf(a.num(e), b.num(e))
        "max" -> maxOf(a.num(e), b.num(e))
        else -> { val lo = a.num(e); lo + Math.random() * (b.num(e) - lo) }
    }
}

internal class SubText(private val s: Ex, private val a: Ex, private val b: Ex) : Ex() {
    private var from: String? = null
    private var i = -1
    private var j = -1
    private var out = ""
    override val kind get() = Kind.TEXT
    override fun num(e: Env) = toNum(text(e))
    override fun text(e: Env): String {
        val t = s.text(e) ?: ""
        val x = a.num(e).toInt().coerceIn(0, t.length)
        val y = b.num(e).toInt().coerceIn(x, t.length)
        if (t != from || x != i || y != j) { from = t; i = x; j = y; out = t.substring(x, y) }
        return out
    }
}

internal class TextLength(private val s: Ex) : Ex() {
    override fun num(e: Env) = (s.text(e)?.length ?: 0).toDouble()
}

internal class NumberFormat(private val pattern: Ex, private val v: Ex) : Ex() {
    private var last = Double.NaN
    private var from: String? = null
    private var fmt: DecimalFormat? = null
    private var out = ""
    override val kind get() = Kind.TEXT
    override fun num(e: Env) = v.num(e)
    override fun text(e: Env): String {
        val p = pattern.text(e) ?: "#"
        val n = v.num(e)
        if (p != from) {
            from = p
            fmt = runCatching { DecimalFormat(p, DecimalFormatSymbols(e.clock.locale)) }.getOrNull()
            last = Double.NaN
        }
        if (n != last) { last = n; out = fmt?.format(n) ?: plain(n) }
        return out
    }
}

/** icuText / icuBestText. Rebuilt once a second. */
internal class IcuText(private val pattern: Ex, private val at: Ex?, private val best: Boolean) : Ex() {
    private var second = Long.MIN_VALUE
    private var on: Clock? = null
    private var from: String? = null
    private var out = ""
    override val kind get() = Kind.TEXT
    override fun num(e: Env) = toNum(text(e))
    override fun text(e: Env): String {
        val ms = at?.num(e)?.toLong() ?: e.state.epochMillis
        val p = pattern.text(e) ?: ""
        val s = Math.floorDiv(ms, 1000L)
        if (s != second || on !== e.clock || p != from) {
            second = s; on = e.clock; from = p
            out = runCatching {
                val q = if (best) android.text.format.DateFormat.getBestDateTimePattern(e.clock.locale, p) else p
                SimpleDateFormat(q, e.clock.locale).apply { timeZone = e.clock.zone }.format(Date(ms))
            }.getOrDefault("")
        }
        return out
    }
}

internal class Argb(private val a: Ex?, private val r: Ex, private val g: Ex, private val b: Ex) : Ex() {
    override val kind get() = Kind.COLOR
    private fun c(x: Ex, e: Env) = x.num(e).toInt().coerceIn(0, 255)
    override fun color(e: Env) = ((if (a == null) 255 else c(a, e)) shl 24) or (c(r, e) shl 16) or (c(g, e) shl 8) or c(b, e)
    override fun num(e: Env) = color(e).toDouble()
    override fun text(e: Env) = "#%08x".format(color(e))
}

/** A list of colours written in an expression: literals, one text, or every colour of a setting. */
internal class ColorList(private val items: List<Ex>) {
    private val fixed: IntArray? = if (items.all { it.constant }) items.flatMap { x ->
        if (x is TextK) splitColors(x.text(NO_ENV)) else listOf(x.color(NO_ENV))
    }.toIntArray() else null
    private val buf = IntArray(items.size)

    fun get(e: Env): IntArray {
        if (fixed != null) return fixed
        val one = items.singleOrNull()
        if (one is ConfSrc) return one.all(e)
        for (i in buf.indices) buf[i] = items[i].color(e)
        return buf
    }

    companion object {
        fun splitColors(s: String?): List<Int> = (s ?: "").trim().split(Regex("\\s+")).filter { it.isNotEmpty() }.map { parseColor(it) }
    }
}

internal class ColorAt(private val cols: ColorList, private val weights: FloatArray?, private val smooth: Ex, private val v: Ex) : Ex() {
    override val kind get() = Kind.COLOR
    override fun num(e: Env) = color(e).toDouble()
    override fun text(e: Env) = "#%08x".format(color(e))
    override fun color(e: Env): Int {
        val c = cols.get(e)
        if (c.isEmpty()) return -1
        val t = v.num(e).coerceIn(0.0, 1.0)
        val soft = smooth.yes(e)
        if (weights == null) {
            if (!soft) return c[(t * c.size).toInt().coerceAtMost(c.size - 1)]
            val p = t * (c.size - 1)
            val i = p.toInt().coerceAtMost(c.size - 1)
            return if (i + 1 >= c.size) c[i] else lerpColor(c[i], c[i + 1], (p - i).toFloat())
        }
        var left = t * weights.sum()
        for (i in weights.indices) {
            if (left <= weights[i] || i == weights.size - 1) {
                val from = c[i.coerceAtMost(c.size - 1)]
                return if (!soft || weights[i] <= 0f) from else lerpColor(from, c[(i + 1).coerceAtMost(c.size - 1)], (left / weights[i]).toFloat().coerceIn(0f, 1f))
            }
            left -= weights[i]
        }
        return c[c.size - 1]
    }
}

/** Turns expression text into an [Ex]. [source] resolves what stands inside [ ]. */
internal class ExprParser(private val s: String, private val source: (String) -> Ex) {
    private var i = 0
    private var tok = ""       // current token; "" at the end
    private var type = ' '     // n number, s source, t text, c colour, w word, o operator

    fun parse(): Ex {
        next()
        val x = expr()
        if (tok != "") fail("unexpected '$tok'")
        return x
    }

    private fun fail(m: String): Nothing = throw IllegalArgumentException("$m in \"$s\"")

    private fun next() {
        while (i < s.length && s[i].isWhitespace()) i++
        if (i >= s.length) { tok = ""; type = ' '; return }
        val b = i
        val ch = s[i]
        when {
            ch.isDigit() || (ch == '.' && i + 1 < s.length && s[i + 1].isDigit()) -> {
                while (i < s.length && (s[i].isDigit() || s[i] == '.')) i++
                type = 'n'
            }
            ch == '[' -> {
                val e = s.indexOf(']', i)
                if (e < 0) fail("missing ]")
                i = e + 1; type = 's'
            }
            ch == '"' -> {
                val e = s.indexOf('"', i + 1)
                if (e < 0) fail("missing quote")
                i = e + 1; type = 't'
            }
            ch == '#' -> {
                i++
                while (i < s.length && s[i].isLetterOrDigit()) i++
                type = 'c'
            }
            ch.isLetter() || ch == '_' -> {
                while (i < s.length && (s[i].isLetterOrDigit() || s[i] == '_')) i++
                type = 'w'
            }
            else -> {
                i += if (i + 1 < s.length && s.substring(i, i + 2) in TWO) 2 else 1
                type = 'o'
                if (s.substring(b, i) !in ONE && s.substring(b, i) !in TWO) fail("unknown '$ch'")
            }
        }
        tok = s.substring(b, i)
    }

    private fun op(t: String) = type == 'o' && tok == t
    private fun want(t: String) { if (!op(t)) fail("expected '$t'"); next() }
    private fun fold(x: Ex, vararg parts: Ex): Ex = if (parts.all { it.constant }) NumK(x.num(NO_ENV)) else x

    private fun expr(): Ex {
        val c = level(0)
        if (!op("?")) return c
        next()
        val a = expr()
        want(":")
        return Pick(c, a, expr())
    }

    private fun level(n: Int): Ex {
        if (n == LEVELS.size) return unary()
        var a = level(n + 1)
        while (type == 'o' && tok in LEVELS[n]) {
            val o = tok
            next()
            val b = level(n + 1)
            a = fold(Bin(o, a, b), a, b)
        }
        return a
    }

    private fun unary(): Ex {
        val t = tok
        when (type) {
            'n' -> { next(); return NumK(t.toDoubleOrNull() ?: fail("bad number '$t'")) }
            's' -> { next(); return source(t.substring(1, t.length - 1).trim()) }
            't' -> { next(); return TextK(t.substring(1, t.length - 1)) }
            'c' -> { next(); return ColorK(parseColor(t)) }
            'w' -> {
                next()
                if (op("(")) { next(); return call(t) }
                return when (t.lowercase(Locale.ROOT)) {
                    "null" -> NullK
                    "true" -> NumK(1.0)
                    "false" -> NumK(0.0)
                    else -> TextK(t)
                }
            }
            'o' -> when (t) {
                "-" -> { next(); val a = unary(); return fold(Neg(a), a) }
                "+" -> { next(); return unary() }
                "!" -> { next(); val a = unary(); return fold(Not(a), a) }
                "~" -> { next(); val a = unary(); return fold(Inv(a), a) }
                "(" -> { next(); val a = expr(); want(")"); return a }
            }
        }
        fail(if (t == "") "ends too early" else "unexpected '$t'")
    }

    private fun list(): List<Ex> {
        val out = ArrayList<Ex>()
        while (tok != "" && !op(",") && !op(")")) out.add(unary())
        return out
    }

    private fun call(name: String): Ex {
        if (name == "extractColorFromColors" || name == "extractColorFromWeightedColors") {
            val cols = ColorList(list())
            want(",")
            var w: FloatArray? = null
            if (name == "extractColorFromWeightedColors") {
                w = list().flatMap { x -> (x.text(NO_ENV) ?: "").trim().split(' ') }.mapNotNull { it.toFloatOrNull() }.toFloatArray()
                want(",")
            }
            val soft = expr()
            want(",")
            val v = expr()
            want(")")
            return ColorAt(cols, w, soft, v)
        }
        val a = ArrayList<Ex>()
        if (!op(")")) {
            a.add(expr())
            while (op(",")) { next(); a.add(expr()) }
        }
        want(")")
        val n = a.size
        return when {
            name in Fn1.NAMES && n == 1 -> fold(Fn1(name, a[0]), a[0])
            name == "clamp" && n == 3 -> fold(Clamp(a[0], a[1], a[2]), *a.toTypedArray())
            name in setOf("pow", "atan2", "min", "max") && n == 2 -> fold(Fn2(name, a[0], a[1]), a[0], a[1])
            name == "rand" && n == 2 -> Fn2(name, a[0], a[1])
            name == "subText" && n == 3 -> SubText(a[0], a[1], a[2])
            name == "textLength" && n == 1 -> TextLength(a[0])
            name == "numberFormat" && n == 2 -> NumberFormat(a[0], a[1])
            (name == "icuText" || name == "icuBestText") && n in 1..2 -> IcuText(a[0], a.getOrNull(1), name == "icuBestText")
            name == "colorRgb" && n == 3 -> Argb(null, a[0], a[1], a[2])
            name == "colorArgb" && n == 4 -> Argb(a[0], a[1], a[2], a[3])
            else -> fail("unknown function $name with $n values")
        }
    }

    private companion object {
        val TWO = setOf("<=", ">=", "==", "!=", "&&", "||")
        val ONE = setOf("+", "-", "*", "/", "%", "<", ">", "!", "?", ":", "(", ")", ",", "~", "&", "|")
        val LEVELS = listOf(setOf("||"), setOf("&&"), setOf("|"), setOf("&"), setOf("==", "!="), setOf("<", ">", "<=", ">="), setOf("+", "-"), setOf("*", "/", "%"))
    }
}

/** Zero-padded 00..99. */
internal val Z = Array(100) { if (it < 10) "0$it" else "$it" }

internal fun plain(v: Double): String {
    if (v == Math.rint(v) && abs(v) < 1e15) return v.toLong().toString()
    return java.math.BigDecimal(v).setScale(4, java.math.RoundingMode.HALF_UP).stripTrailingZeros().toPlainString()
}

internal fun toNum(s: String?): Double = when {
    s.isNullOrEmpty() -> 0.0
    s.equals("TRUE", true) -> 1.0
    s.equals("FALSE", true) -> 0.0
    else -> s.trim().toDoubleOrNull() ?: 0.0
}

/** #RRGGBB or #AARRGGBB, the # may be missing. White when it is not a colour. */
internal fun parseColor(s: String?): Int {
    val h = (s ?: return -1).trim().removePrefix("#")
    val v = h.toLongOrNull(16) ?: return -1
    return when (h.length) {
        6 -> (0xFF000000L or v).toInt()
        8 -> v.toInt()
        else -> -1
    }
}

internal fun lerpColor(a: Int, b: Int, t: Float): Int {
    var out = 0
    for (sh in intArrayOf(24, 16, 8, 0)) {
        val x = a ushr sh and 255
        val y = b ushr sh and 255
        out = out or ((x + (y - x) * t + 0.5f).toInt().coerceIn(0, 255) shl sh)
    }
    return out
}
