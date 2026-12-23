package com.dialed.player

import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Typeface
import android.text.TextPaint
import android.text.TextUtils
import java.util.Locale
import kotlin.math.floor
import kotlin.math.max

/** Text that knows its current value. Returns the same String object until something changes. */
internal abstract class Str { abstract fun get(e: Env): String }

internal class Lit(private val s: String) : Str() { override fun get(e: Env) = s }

internal class Case(private val s: Str, private val upper: Boolean) : Str() {
    private var from: String? = null
    private var out = ""
    override fun get(e: Env): String {
        val t = s.get(e)
        if (t !== from) { from = t; out = if (upper) t.uppercase(e.clock.locale) else t.lowercase(e.clock.locale) }
        return out
    }
}

internal class Join(private val parts: Array<Str>) : Str() {
    private val last = arrayOfNulls<String>(parts.size)
    private var out = ""
    override fun get(e: Env): String {
        var same = true
        for (i in parts.indices) { val t = parts[i].get(e); if (t !== last[i]) { last[i] = t; same = false } }
        if (!same) out = last.joinToString("")
        return out
    }
}

/** A printf text with live values. */
internal class Template(format: String, private val args: Array<Ex>) : Str() {
    private class Piece(val lit: String?, val flags: String, val width: Int, val precision: Int, val conv: Char)

    private val pieces: List<Piece>
    private val nums = DoubleArray(args.size) { Double.NaN }
    private val texts = arrayOfNulls<String>(args.size)
    private val wantsText = BooleanArray(args.size)
    private var out: String? = null

    init {
        val list = ArrayList<Piece>()
        val lit = StringBuilder()
        var i = 0
        var used = 0
        while (i < format.length) {
            val ch = format[i++]
            if (ch != '%' || i >= format.length) { lit.append(ch); continue }
            if (format[i] == '%') { lit.append('%'); i++; continue }
            val flags = StringBuilder()
            while (i < format.length && format[i] in "-+ 0,#(") flags.append(format[i++])
            var w = 0
            while (i < format.length && format[i].isDigit()) w = w * 10 + (format[i++] - '0')
            var pr = -1
            if (i < format.length && format[i] == '.') { i++; pr = 0; while (i < format.length && format[i].isDigit()) pr = pr * 10 + (format[i++] - '0') }
            while (i < format.length && format[i] in "lhLq") i++
            val conv = if (i < format.length) format[i++] else 's'
            if (lit.isNotEmpty()) { list.add(Piece(lit.toString(), "", 0, -1, ' ')); lit.clear() }
            list.add(Piece(null, flags.toString(), w, pr, conv))
            if (used < args.size) wantsText[used] = conv in "sSc"
            used++
        }
        if (lit.isNotEmpty()) list.add(Piece(lit.toString(), "", 0, -1, ' '))
        pieces = list
    }

    override fun get(e: Env): String {
        var same = out != null
        for (i in args.indices) {
            if (wantsText[i] && args[i].kind != Ex.Kind.NUM) {
                val t = args[i].text(e) ?: ""
                if (t != texts[i]) { texts[i] = t; same = false }
            } else {
                val v = args[i].num(e)
                if (v != nums[i]) { nums[i] = v; same = false }
            }
        }
        if (!same) out = build(e.clock.locale)
        return out!!
    }

    private fun build(locale: Locale): String {
        val sb = StringBuilder()
        var i = 0
        for (p in pieces) {
            if (p.lit != null) { sb.append(p.lit); continue }
            if (i >= args.size) continue
            val v = nums[i]
            val s = when (p.conv) {
                's', 'S', 'c' -> (texts[i] ?: plain(v)).let { if (p.precision >= 0) it.take(p.precision) else it }
                'd', 'i', 'u' -> {
                    val n = floor(v).toLong()
                    val body = if (',' in p.flags) String.format(locale, "%,d", Math.abs(n)) else Math.abs(n).toString()
                    val sign = if (n < 0) "-" else if ('+' in p.flags) "+" else ""
                    if ('0' in p.flags) sign + body.padStart(p.width - sign.length, '0') else sign + body
                }
                'x', 'X' -> v.toLong().toString(16).let { if (p.conv == 'X') it.uppercase(Locale.ROOT) else it }
                else -> runCatching {
                    String.format(locale, "%${p.flags.filter { it in "+0," }.let { f -> if (p.width == 0) f.replace("0", "") else f }}${if (p.width > 0) p.width else ""}.${if (p.precision < 0) 6 else p.precision}f", v)
                }.getOrDefault(plain(v))
            }
            val padded = if ('0' in p.flags && p.conv in "diu") s else if ('-' in p.flags) s.padEnd(p.width) else s.padStart(p.width)
            sb.append(if (p.conv == 'S') padded.uppercase(locale) else padded)
            i++
        }
        return sb.toString()
    }
}

/** TimeText's format: hh:mm, h:mm:ss, hh_10 and so on. [mode] is 12, 24 or 0 for the device's own setting. */
internal class TimeStr(private val format: String, private val mode: Int) : Str() {
    private var key = -1
    private var out = ""
    private val seconds = 's' in format

    override fun get(e: Env): String {
        val k = e.clock
        val h = if (mode == 24 || mode == 0 && e.state.is24h) k.hour else k.hour12
        val now = (h * 60 + k.minute) * 60 + if (seconds) k.second else 0
        if (now != key) {
            key = now
            val sb = StringBuilder()
            var i = 0
            while (i < format.length) {
                val ch = format[i]
                val v = when (ch) { 'h' -> h; 'm' -> k.minute; 's' -> k.second; else -> { sb.append(ch); i++; continue } }
                val two = i + 1 < format.length && format[i + 1] == ch
                i += if (two) 2 else 1
                if (format.startsWith("_10", i)) { sb.append(v / 10); i += 3 }
                else if (format.startsWith("_1", i)) { sb.append(v % 10); i += 2 }
                else if (two) sb.append(Z[v]) else sb.append(v)
            }
            out = sb.toString()
        }
        return out
    }
}

/** What a decoration element puts around the text inside it. */
internal class Deco(
    val outlineWidth: Num? = null, val outline: Col? = null,
    val shadowRadius: Num? = null, val shadowX: Num? = null, val shadowY: Num? = null, val shadow: Col? = null,
    val underline: Boolean = false, val strike: Boolean = false,
) {
    fun plus(o: Deco) = Deco(o.outlineWidth ?: outlineWidth, o.outline ?: outline, o.shadowRadius ?: shadowRadius, o.shadowX ?: shadowX,
        o.shadowY ?: shadowY, o.shadow ?: shadow, underline || o.underline, strike || o.strike)
}

internal class Seg(val text: Str, val deco: Deco?)

internal class FontSpec(val face: Typeface?, val size: Num, val color: Col, val spacing: Num, val segs: Array<Seg>)

/** Test knobs, to learn from the photos how the watch spaces letters. */
internal object Tune {
    var spacing = 1f
    var flags = Paint.SUBPIXEL_TEXT_FLAG or Paint.LINEAR_TEXT_FLAG
}

/** Text, TextCircular and TimeText drawn with a real font. */
internal class WordsNode(
    f: Frame, private val font: FontSpec, private val align: Int, private val ellipsis: Boolean, private val fit: Boolean, private val maxLines: Int,
    private val arc: Array<Num>? = null, private val clockwise: Boolean = true,
) : Framed(f) {
    private val paint = TextPaint(Paint.ANTI_ALIAS_FLAG or Tune.flags).apply { typeface = font.face }
    private val fm = Paint.FontMetrics()
    private val now = arrayOfNulls<String>(font.segs.size)
    private var w = -1f
    private var h = -1f
    private var size = -1f
    private var space = Float.NaN

    // the finished layout: lines of runs
    private class Run(val s: String, val seg: Int, val x: Float, val line: Int)
    private var runs: Array<Run> = emptyArray()
    private var used = 0f
    private var top = 0f
    private var step = 0f
    private var width = 0f

    private val path = Path()
    private val box = RectF()

    private fun layout(e: Env) {
        val nw = f.w.get(e)
        val nh = f.h.get(e)
        val ns = font.size.get(e)
        val sp = font.spacing.get(e) * Tune.spacing
        var same = nw == w && nh == h && ns == size && sp == space
        for (i in now.indices) { val s = font.segs[i].text.get(e); if (s !== now[i]) { if (s != now[i]) same = false; now[i] = s } }
        if (same) return
        w = nw; h = nh; size = ns; space = sp
        used = ns
        paint.letterSpacing = sp
        var all = measure(used)
        if (fit && arc == null && all > w && all > 0f) {
            // the watch shrinks text to its box, but never under 12
            used = max(12f.coerceAtMost(ns), used * w / all)
            all = measure(used)
            while (all > w && used > 12f) { used -= 0.5f; all = measure(used) }
        }
        paint.getFontMetrics(fm)
        step = fm.descent - fm.ascent
        width = all
        val out = ArrayList<Run>()
        val one = now.singleOrNull()
        var lines = 1
        if (arc == null && one != null && all > w + 0.5f && maxLines != 1 && ' ' in one.trim()) {
            lines = wrap(one, out)
        } else if (arc == null && one != null && all > w + 0.5f && ellipsis) {
            val s = TextUtils.ellipsize(one, paint, w, TextUtils.TruncateAt.END).toString()
            out.add(Run(s, 0, start(paint.measureText(s)), 0))
        } else {
            var x = if (arc == null) start(all) else 0f
            for (i in now.indices) { val s = now[i]!!; if (s.isNotEmpty()) { out.add(Run(s, i, x, 0)); x += paint.measureText(s) } }
        }
        runs = out.toTypedArray()
        top = (h - step * lines) / 2 - fm.ascent
    }

    private fun measure(px: Float): Float {
        paint.textSize = px
        var all = 0f
        for (s in now) all += paint.measureText(s!!)
        return all
    }

    private fun start(tw: Float) = when (align) { 0 -> 0f; 2 -> w - tw; else -> (w - tw) / 2 }

    private fun wrap(s: String, out: ArrayList<Run>): Int {
        val room = if (maxLines > 0) maxLines else 99
        var line = 0
        var cur = ""
        fun flush(t: String) { out.add(Run(t, 0, start(paint.measureText(t)), line)); line++ }
        for (word in s.trim().split(' ')) {
            val next = if (cur.isEmpty()) word else "$cur $word"
            if (cur.isEmpty() || paint.measureText(next) <= w || line == room - 1) cur = next else { flush(cur); cur = word }
        }
        if (ellipsis && paint.measureText(cur) > w) cur = TextUtils.ellipsize(cur, paint, w, TextUtils.TruncateAt.END).toString()
        flush(cur)
        return line
    }

    override fun paint(c: Canvas, p: Pen, a: Float, t: Int) {
        val e = p.env
        layout(e)
        if (runs.isEmpty()) return
        paint.textSize = used
        paint.letterSpacing = space
        paint.blendMode = f.blend
        val col = mul(font.color.get(e), t)
        if (arc == null) {
            // The watch cuts words off at the edge of their box.
            c.clipRect(0f, 0f, w, h)
            for (r in runs) stamp(e, font.segs[r.seg].deco, col, a, t) { q -> c.drawText(r.s, r.x, top + r.line * step, q) }
        } else {
            val ww = arc[2].get(e)
            val hh = arc[3].get(e)
            val from = arc[4].get(e)
            val to = arc[5].get(e)
            val sweep = if (clockwise) to - from else from - to
            if (sweep <= 0f || ww <= 0f) return
            // The arc runs through the middle of the letters.
            val out = (fm.ascent + fm.descent) / 2 * if (clockwise) 1 else -1
            box.set(arc[0].get(e) - ww / 2, arc[1].get(e) - hh / 2, arc[0].get(e) + ww / 2, arc[1].get(e) + hh / 2)
            box.inset(-out, -out)
            path.reset()
            path.addArc(box, from - 90f, sweep.coerceAtMost(359.9f) * if (clockwise) 1 else -1)
            val length = (Math.PI * (box.width() + box.height()) / 4 * sweep / 180).toFloat()
            val x0 = when (align) { 0 -> 0f; 2 -> length - width; else -> (length - width) / 2 }
            for (r in runs) stamp(e, font.segs[r.seg].deco, col, a, t) { q -> c.drawTextOnPath(r.s, path, x0 + r.x, 0f, q) }
        }
    }

    private inline fun stamp(e: Env, d: Deco?, col: Int, a: Float, t: Int, put: (Paint) -> Unit) {
        val q = paint
        q.style = Paint.Style.FILL
        q.color = col
        q.alpha = fade(a, col)
        if (d == null) { if (q.alpha > 0) put(q); return }
        q.isUnderlineText = d.underline
        q.isStrikeThruText = d.strike
        if (d.shadow != null) {
            val s = mul(d.shadow.get(e), t)
            q.setShadowLayer(max(0.01f, d.shadowRadius?.get(e) ?: 1f), d.shadowX?.get(e) ?: 0f, d.shadowY?.get(e) ?: 0f, (s and 0xFFFFFF) or (fade(a, s) shl 24))
        }
        if (q.alpha > 0 || d.shadow != null) put(q)
        q.clearShadowLayer()
        if (d.outline != null) {
            val s = mul(d.outline.get(e), t)
            q.style = Paint.Style.STROKE
            q.strokeWidth = d.outlineWidth?.get(e) ?: 1f
            q.color = s
            q.alpha = fade(a, s)
            put(q)
            q.style = Paint.Style.FILL
        }
        q.isUnderlineText = false
        q.isStrikeThruText = false
    }
}

internal class Glyph(val name: String, val pic: Pic, val w: Float, val h: Float, val left: Float, val top: Float, val right: Float, val bottom: Float)

/** Text made of pictures. */
internal class GlyphNode(f: Frame, private val glyphs: Array<Glyph>, private val size: Num, private val color: Col, private val spacing: Num,
                         private val text: Str, private val align: Int) : Framed(f) {
    private val painter = PicPainter()
    private var from: String? = null
    private var line: Array<Glyph> = emptyArray()

    override fun paint(c: Canvas, p: Pen, a: Float, t: Int) {
        val e = p.env
        val s = text.get(e)
        if (s !== from) { from = s; line = split(s) }
        if (line.isEmpty()) return
        val px = size.get(e)
        val gap = spacing.get(e) * px
        var all = -gap
        for (g in line) all += (g.left + g.w + g.right) * px / g.h + gap
        val w = f.w.get(e)
        val h = f.h.get(e)
        val col = mul(color.get(e), t)
        var x = when (align) { 0 -> 0f; 2 -> w - all; else -> (w - all) / 2 }
        for (g in line) {
            val k = px / g.h
            painter.draw(c, p, g.pic, x + g.left * k, (h - px) / 2 + g.top * k, g.w * k, g.h * k, a, col, f.blend)
            x += (g.left + g.w + g.right) * k + gap
        }
    }

    /** Longest names first, so a Word wins over its letters. */
    private fun split(s: String): Array<Glyph> {
        val out = ArrayList<Glyph>()
        var i = 0
        while (i < s.length) {
            val g = glyphs.filter { s.startsWith(it.name, i) }.maxByOrNull { it.name.length }
            if (g == null) { i++; continue }
            out.add(g)
            i += g.name.length
        }
        return out.toTypedArray()
    }
}
