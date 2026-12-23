package com.dialed.player

import android.graphics.Bitmap
import android.graphics.BlendMode
import android.graphics.Canvas
import android.graphics.ColorFilter
import android.graphics.ColorMatrix
import android.graphics.ColorMatrixColorFilter
import android.graphics.DashPathEffect
import android.graphics.LinearGradient
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.PorterDuff
import android.graphics.PorterDuffColorFilter
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.SweepGradient
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.max
import kotlin.math.min

/** What the drawing code carries through one frame. */
internal class Pen(val env: Env, val pics: Pics) {
    /** Screen pixels per face unit. */
    var scale = 1f
    val layer = Paint()
    val maskPaint = Paint().apply { blendMode = BlendMode.DST_IN }
}

/** One picture, decoded once, near the size it is drawn at. */
internal class Pic(val name: String) {
    var bitmap: Bitmap? = null
    var asked = 0
    var whole = false
}

internal class Pics(private val source: FaceSource, private val warn: (String) -> Unit) {
    private val all = LinkedHashMap<String, Pic>()
    fun ref(resource: String): Pic {
        val n = resource.substringAfterLast('/')
        return all.getOrPut(n) { Pic(n) }
    }

    fun get(p: Pic, px: Float): Bitmap? {
        val want = ceil(px).toInt().coerceIn(1, 2048)
        if (p.asked > 0 && (p.whole || want <= p.asked * 5 / 4)) return p.bitmap
        val b = runCatching { source.bitmap(p.name, want) }.getOrNull()
        if (b == null) { warn("missing picture ${p.name}"); p.whole = true } else {
            p.whole = max(b.width, b.height) < want
            b.prepareToDraw()
        }
        p.bitmap = b
        p.asked = want
        return b
    }

    fun clear() { for (p in all.values) { p.bitmap = null; p.asked = 0; p.whole = false } }
    val bytes: Long get() = all.values.sumOf { (it.bitmap?.allocationByteCount ?: 0).toLong() }
}

/** Multiplies two colours. White leaves the other one as it is. */
internal fun mul(a: Int, b: Int): Int {
    if (a == -1) return b
    if (b == -1) return a
    var out = 0
    var sh = 0
    while (sh < 32) {
        val v = (a ushr sh and 255) * (b ushr sh and 255)
        out = out or ((v + 127) / 255 shl sh)
        sh += 8
    }
    return out
}

internal fun fade(alpha: Float, tint: Int): Int = (alpha * (tint ushr 24) + 0.5f).toInt().coerceIn(0, 255)

/** Remembers the filter for the last colour. */
internal class Tinter {
    private var last = -1
    private var f: ColorFilter? = null
    fun get(tint: Int): ColorFilter? {
        val c = tint or 0xFF000000.toInt()
        if (c == -1) return null
        if (c != last || f == null) { last = c; f = PorterDuffColorFilter(c, PorterDuff.Mode.MULTIPLY) }
        return f
    }
}

/** Anything that can be drawn. [alpha] 0..1 and [tint] come down from the groups above. */
internal abstract class Node {
    /** How many things this puts on top of each other, at most. Two or more need a layer to fade as one. */
    open val leaves: Int get() = 1
    /** True when something inside blends with what is already on the dial. */
    open val blends: Boolean get() = false
    abstract fun draw(c: Canvas, p: Pen, alpha: Float, tint: Int)
}

/** The shared attributes of groups, parts, clocks and slots. */
internal class Frame(
    val x: Num, val y: Num, val w: Num, val h: Num, val pivotX: Num, val pivotY: Num, val angle: Num, val scaleX: Num, val scaleY: Num,
    val alpha: Num, val tint: Col?, val blend: BlendMode?, val mask: Boolean, val zone: Array<String?>?,
) {
    val straight = angle.constant && angle.get(NO_ENV) == 0f && scaleX.constant && scaleX.get(NO_ENV) == 1f && scaleY.constant && scaleY.get(NO_ENV) == 1f
    val key = zone?.joinToString("|")

    fun place(c: Canvas, e: Env) {
        c.translate(x.get(e), y.get(e))
        if (straight) return
        val px = pivotX.get(e) * w.get(e)
        val py = pivotY.get(e) * h.get(e)
        val a = angle.get(e)
        if (a != 0f) c.rotate(a, px, py)
        val sx = scaleX.get(e)
        val sy = scaleY.get(e)
        if (sx != 1f || sy != 1f) c.scale(sx, sy, px, py)
    }
}

internal abstract class Framed(val f: Frame) : Node() {
    override val blends get() = f.blend != null

    override fun draw(c: Canvas, p: Pen, alpha: Float, tint: Int) {
        val e = p.env
        var a = alpha * (f.alpha.get(e) / 255f).coerceIn(0f, 1f)
        var t = tint
        if (f.tint != null) {
            t = mul(t, f.tint.get(e))
            a *= (t ushr 24) / 255f
            t = t or 0xFF000000.toInt()
        }
        if (a < 0.002f) return
        val before = e.clock
        if (f.zone != null) e.clock = e.clockFor(f.key!!, f.zone[0], f.zone[1])
        val n = c.save()
        f.place(c, e)
        paint(c, p, a, t)
        c.restoreToCount(n)
        e.clock = before
    }

    abstract fun paint(c: Canvas, p: Pen, a: Float, t: Int)

    protected inline fun layered(c: Canvas, p: Pen, a: Float, blend: BlendMode?, body: () -> Unit) {
        p.layer.alpha = (a * 255 + 0.5f).toInt()
        p.layer.blendMode = blend
        val n = c.saveLayer(null, p.layer)
        body()
        c.restoreToCount(n)
    }
}

internal class Group(f: Frame, all: List<Node>) : Framed(f) {
    private val masks = all.filter { it is Framed && it.f.mask }.toTypedArray()
    private val kids = all.filter { !(it is Framed && it.f.mask) }.toTypedArray()
    override val leaves = if (masks.isEmpty()) kids.sumOf { it.leaves } else 1

    /** On the watch a group is a sheet of its own: a blend inside it never reaches what lies below the group. */
    private val sheet = kids.any { it.blends }

    /** One plain picture as mask: it can cut the layer itself, so a second layer is not needed. */
    private val stencil = (masks.singleOrNull() as? ImageNode)?.takeIf { it.f.straight }

    override fun paint(c: Canvas, p: Pen, a: Float, t: Int) {
        if (stencil != null) {
            val e = p.env
            val x = stencil.f.x.get(e)
            val y = stencil.f.y.get(e)
            c.clipRect(x, y, x + stencil.f.w.get(e), y + stencil.f.h.get(e))
            layered(c, p, a, null) {
                for (k in kids) k.draw(c, p, 1f, t)
                stencil.cut(c, p)
            }
        } else if (masks.isNotEmpty()) {
            layered(c, p, a, null) {
                for (k in kids) k.draw(c, p, 1f, t)
                val n = c.saveLayer(null, p.maskPaint)
                for (k in masks) k.draw(c, p, 1f, -1)
                c.restoreToCount(n)
            }
        } else if (sheet || a < 0.997f && leaves > 1) {
            layered(c, p, a, null) { for (k in kids) k.draw(c, p, 1f, t) }
        } else {
            for (k in kids) k.draw(c, p, a, t)
        }
    }
}

/** The branch of a setting the user chose. */
internal class Choice(private val setting: Int, private val branches: Array<Array<Node>?>) : Node() {
    override val leaves = branches.maxOfOrNull { b -> b?.sumOf { it.leaves } ?: 0 } ?: 0
    override val blends = branches.any { b -> b != null && b.any { it.blends } }
    override fun draw(c: Canvas, p: Pen, alpha: Float, tint: Int) {
        val b = branches[p.env.chosen(setting)] ?: return
        for (k in b) k.draw(c, p, alpha, tint)
    }
}

internal class Condition(private val tests: Array<Ex>, private val branches: Array<Array<Node>>, private val other: Array<Node>) : Node() {
    override val leaves = max(other.sumOf { it.leaves }, branches.maxOfOrNull { b -> b.sumOf { it.leaves } } ?: 0)
    override val blends = other.any { it.blends } || branches.any { b -> b.any { it.blends } }
    override fun draw(c: Canvas, p: Pen, alpha: Float, tint: Int) {
        for (i in tests.indices) if (tests[i].yes(p.env)) {
            for (k in branches[i]) k.draw(c, p, alpha, tint)
            return
        }
        for (k in other) k.draw(c, p, alpha, tint)
    }
}

internal class Slot(f: Frame, private val id: String, private val provider: String, private val type: String, private val blocks: Map<String, Array<Node>>, private val edge: RectF?) : Framed(f) {
    override val leaves = blocks.values.maxOfOrNull { b -> b.sumOf { it.leaves } } ?: 0
    private val sheet = blocks.values.any { b -> b.any { it.blends } }
    override fun paint(c: Canvas, p: Pen, a: Float, t: Int) {
        val e = p.env
        val d = e.state.slots[id] ?: e.samples.get(provider, e)
        val b = blocks[d.type ?: type] ?: (if (d.type == "EMPTY") null else FALLBACK.firstNotNullOfOrNull { blocks[it] }) ?: return
        e.comp = d
        if (edge != null) c.clipRect(edge) // the watch cuts a slot off at the box round its bounding shape
        if (sheet || a < 0.997f && leaves > 1) layered(c, p, a, null) { for (k in b) k.draw(c, p, 1f, t) }
        else for (k in b) k.draw(c, p, a, t)
        e.comp = null
    }

    private companion object { val FALLBACK = arrayOf("SHORT_TEXT", "RANGED_VALUE", "LONG_TEXT", "MONOCHROMATIC_IMAGE") }
}

/** Draws a picture into a w x h box at the origin. */
internal class PicPainter {
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val tinter = Tinter()
    private val box = RectF()

    fun draw(c: Canvas, p: Pen, pic: Pic, x: Float, y: Float, w: Float, h: Float, a: Float, t: Int, blend: BlendMode?, filter: ColorFilter? = null) {
        if (w <= 0f || h <= 0f) return
        val b = p.pics.get(pic, max(w, h) * p.scale) ?: return
        draw(c, b, x, y, w, h, a, t, blend, filter)
    }

    fun draw(c: Canvas, b: Bitmap, x: Float, y: Float, w: Float, h: Float, a: Float, t: Int, blend: BlendMode?, filter: ColorFilter? = null) {
        paint.alpha = fade(a, t)
        paint.colorFilter = filter ?: tinter.get(t)
        paint.blendMode = blend
        box.set(x, y, x + w, y + h)
        c.drawBitmap(b, null, box, paint)
    }
}

/** A PartImage. [frames] has more than one picture when it is a sequence. */
internal class ImageNode(f: Frame, private val frames: Array<Pic>, private val fps: Float, private val hsb: FloatArray?) : Framed(f) {
    private val painter = PicPainter()
    private var hsbTint = 0
    private var hsbFilter: ColorFilter? = null

    override fun paint(c: Canvas, p: Pen, a: Float, t: Int) {
        val e = p.env
        val i = if (frames.size < 2 || e.state.ambient >= 1f) 0
        else Math.floorMod((e.state.epochMillis * fps / 1000.0).toLong(), frames.size.toLong()).toInt()
        painter.draw(c, p, frames[i], 0f, 0f, f.w.get(e), f.h.get(e), a, t, f.blend, if (hsb == null) null else filter(t))
    }

    /** Keeps only what lies under this picture, inside its own box. */
    fun cut(c: Canvas, p: Pen) {
        val e = p.env
        painter.draw(c, p, frames[0], f.x.get(e), f.y.get(e), f.w.get(e), f.h.get(e), (f.alpha.get(e) / 255f).coerceIn(0f, 1f), -1, BlendMode.DST_IN)
    }

    private fun filter(t: Int): ColorFilter {
        if (hsbFilter == null || t != hsbTint) {
            hsbTint = t
            val m = ColorMatrix().apply { setSaturation(hsb!![1]) }
            if (hsb!![0] != 0f) m.postConcat(hue(hsb[0]))
            m.postConcat(ColorMatrix().apply {
                setScale(hsb[2] * (t shr 16 and 255) / 255f, hsb[2] * (t shr 8 and 255) / 255f, hsb[2] * (t and 255) / 255f, 1f)
            })
            hsbFilter = ColorMatrixColorFilter(m)
        }
        return hsbFilter!!
    }

    private fun hue(deg: Float): ColorMatrix {
        val r = Math.toRadians(deg.toDouble())
        val k = Math.cos(r).toFloat()
        val s = Math.sin(r).toFloat()
        return ColorMatrix(floatArrayOf(
            .213f + k * .787f - s * .213f, .715f - k * .715f - s * .715f, .072f - k * .072f + s * .928f, 0f, 0f,
            .213f - k * .213f + s * .143f, .715f + k * .285f + s * .140f, .072f - k * .072f - s * .283f, 0f, 0f,
            .213f - k * .213f - s * .787f, .715f - k * .715f + s * .715f, .072f + k * .928f + s * .072f, 0f, 0f,
            0f, 0f, 0f, 1f, 0f,
        ))
    }
}

/** The picture a complication brings: its one-colour icon or its small image. */
internal class SlotImage(f: Frame, private val mono: Boolean) : Framed(f) {
    private val painter = PicPainter()
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    override fun paint(c: Canvas, p: Pen, a: Float, t: Int) {
        val d = p.env.comp ?: return
        val w = f.w.get(p.env)
        val h = f.h.get(p.env)
        val b = if (mono) d.icon?.bitmap else d.image
        if (b != null) return painter.draw(c, b, 0f, 0f, w, h, a, t, f.blend)
        val path = d.icon?.path ?: return
        if (!mono) return
        val k = min(w, h) / 24f
        c.translate((w - 24 * k) / 2, (h - 24 * k) / 2)
        c.scale(k, k)
        paint.color = t
        paint.alpha = fade(a, t)
        paint.blendMode = f.blend
        c.drawPath(path, paint)
    }
}

/** One hand. [kind] is 0 hour, 1 minute, 2 second. */
internal class Hand(private val f: Frame, private val pic: Pic, private val kind: Int, private val perSecond: Float, private val strength: Float, private val duration: Float) : Node() {
    private val painter = PicPainter()

    private fun turn(e: Env): Float {
        val k = e.clock
        return when (kind) {
            0 -> (k.hour % 12 + (k.minute + k.second / 60f) / 60f) * 30
            1 -> (k.minute + (k.second + k.ms / 1000f) / 60f) * 6
            else -> when {
                perSecond < 0f -> (k.second + k.ms / 1000f) * 6
                perSecond > 0f -> (k.second + (k.ms * perSecond / 1000f).toInt() / perSecond) * 6
                duration > 0f && k.ms < duration * 1000 ->
                    (k.second - 1 + bezier(k.ms / 1000f / duration, max(0f, (duration - 0.033f) / duration), 1 + strength * 2, 1f, 1f)) * 6
                else -> k.second * 6f
            }
        }
    }

    override fun draw(c: Canvas, p: Pen, alpha: Float, tint: Int) {
        val e = p.env
        val a = alpha * (f.alpha.get(e) / 255f).coerceIn(0f, 1f)
        if (a < 0.002f) return
        val w = f.w.get(e)
        val h = f.h.get(e)
        val n = c.save()
        c.translate(f.x.get(e), f.y.get(e))
        c.rotate(turn(e), f.pivotX.get(e) * w, f.pivotY.get(e) * h)
        painter.draw(c, p, pic, 0f, 0f, w, h, a, if (f.tint == null) tint else mul(tint, f.tint.get(e)), null)
        c.restoreToCount(n)
    }
}

// ---------- shapes ----------

/** A gradient whose shader is rebuilt only when a colour or a number in it changes. */
internal class Gradient(private val kind: Int, private val cols: Array<Col>, positions: FloatArray?, private val nums: Array<Num>, private val clockwise: Boolean) {
    private val pos = positions?.takeIf { it.size == cols.size }
    private val c = IntArray(cols.size)
    private val v = FloatArray(nums.size)
    private var shader: Shader? = null

    fun get(e: Env): Shader? {
        if (cols.size < 2) return null
        var same = shader != null
        for (i in cols.indices) { val x = cols[i].get(e); if (x != c[i]) { c[i] = x; same = false } }
        for (i in nums.indices) { val x = nums[i].get(e); if (x != v[i]) { v[i] = x; same = false } }
        if (!same) shader = when (kind) {
            0 -> LinearGradient(v[0], v[1], v[2], v[3], c, pos, Shader.TileMode.CLAMP)
            1 -> RadialGradient(v[0], v[1], max(v[2], 0.001f), c, pos, Shader.TileMode.CLAMP)
            else -> {
                // Android sweeps clockwise from 3 o'clock over a full turn; the format from 12 between two angles.
                val arc = if (clockwise) v[3] - v[2] else v[2] - v[3]
                val k = (if (arc == 0f) 360f else abs(arc)) / 360f
                val q = FloatArray(c.size) { ((pos?.get(it) ?: (it / (c.size - 1f))) * k).coerceIn(0f, 1f) }
                SweepGradient(v[0], v[1], c, q).apply {
                    setLocalMatrix(Matrix().apply {
                        if (!clockwise) postScale(1f, -1f, v[0], v[1])
                        postRotate(v[2] - 90f, v[0], v[1])
                    })
                }
            }
        }
        return shader
    }
}

internal class Style(private val color: Col, private val gradient: Gradient?, private val thickness: Num?, cap: Paint.Cap, dash: FloatArray?, phase: Float) {
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = if (thickness == null) Paint.Style.FILL else Paint.Style.STROKE
        strokeCap = cap
        if (dash != null && dash.size >= 2) pathEffect = DashPathEffect(if (dash.size % 2 == 0) dash else dash + dash, phase)
    }
    private val tinter = Tinter()

    fun ready(e: Env, a: Float, t: Int, blend: BlendMode?): Paint {
        val s = gradient?.get(e)
        if (s != null) {
            // Like the watch: a see-through colour also fades the gradient over it.
            paint.shader = s
            paint.color = -1
            paint.alpha = fade(a, mul(color.get(e), t))
            paint.colorFilter = tinter.get(t)
        } else {
            val c = mul(color.get(e), t)
            paint.color = c
            paint.alpha = fade(a, c)
        }
        if (thickness != null) paint.strokeWidth = thickness.get(e)
        paint.blendMode = blend
        return paint
    }
}

/** A stroke cut into coloured pieces by weight. */
internal class Weighted(private val cols: Array<Col>, weights: FloatArray, private val gap: Num, private val soft: Boolean, private val thickness: Num, cap: Paint.Cap) {
    val parts = if (weights.isEmpty()) FloatArray(max(1, cols.size - (if (soft) 1 else 0))) { 1f } else weights
    val total = parts.sum().coerceAtLeast(0.0001f)
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = cap }
    private val pair = IntArray(2)

    fun gap(e: Env) = gap.get(e)

    /** Paint for piece [i]; [shade] makes its gradient when colours flow into each other. */
    fun ready(e: Env, i: Int, a: Float, t: Int, blend: BlendMode?, shade: (IntArray) -> Shader): Paint {
        val c0 = mul(cols[i.coerceAtMost(cols.size - 1)].get(e), t)
        paint.shader = null
        paint.color = c0
        paint.alpha = fade(a, c0)
        if (soft) {
            pair[0] = c0
            pair[1] = mul(cols[(i + 1).coerceAtMost(cols.size - 1)].get(e), t)
            paint.color = -1
            paint.alpha = (a * 255 + 0.5f).toInt()
            paint.shader = shade(pair)
        }
        paint.strokeWidth = thickness.get(e)
        paint.blendMode = blend
        return paint
    }
}

/** One Line, Arc, Ellipse, Rectangle or RoundRectangle. */
internal class Shape(private val kind: Int, private val n: Array<Num>, private val clockwise: Boolean, private val fill: Style?, private val stroke: Style?, private val weighted: Weighted?) {
    val ops = (if (fill != null) 1 else 0) + (if (stroke != null) 1 else 0) + (weighted?.parts?.size ?: 0)
    private val r = RectF()

    fun draw(c: Canvas, e: Env, a: Float, t: Int, blend: BlendMode?) {
        val n0 = n[0].get(e)
        val n1 = n[1].get(e)
        val n2 = n[2].get(e)
        val n3 = n[3].get(e)
        when (kind) {
            LINE -> {
                if (stroke != null) c.drawLine(n0, n1, n2, n3, stroke.ready(e, a, t, blend))
                if (weighted != null) pieces(e, kotlin.math.hypot(n2 - n0, n3 - n1)) { i, s, z ->
                    val x0 = n0 + (n2 - n0) * s; val y0 = n1 + (n3 - n1) * s
                    val x1 = n0 + (n2 - n0) * z; val y1 = n1 + (n3 - n1) * z
                    c.drawLine(x0, y0, x1, y1, weighted.ready(e, i, a, t, blend) { LinearGradient(x0, y0, x1, y1, it, null, Shader.TileMode.CLAMP) })
                }
            }
            ARC -> {
                if (n2 <= 0f || n3 <= 0f) return
                r.set(n0 - n2 / 2, n1 - n3 / 2, n0 + n2 / 2, n1 + n3 / 2)
                val from = n[4].get(e)
                val to = n[5].get(e)
                val sweep = (if (clockwise) to - from else from - to).coerceAtMost(360f)
                if (sweep < 0.05f) return
                val dir = if (clockwise) 1f else -1f
                if (stroke != null) {
                    val q = stroke.ready(e, a, t, blend)
                    if (sweep >= 360f && q.pathEffect == null) c.drawOval(r, q) else c.drawArc(r, from - 90f, sweep * dir, false, q)
                }
                if (weighted != null) pieces(e, (Math.PI * (n2 + n3) / 4 * sweep / 180).toFloat()) { i, s, z ->
                    val at = from - 90f + dir * sweep * s
                    c.drawArc(r, at, dir * sweep * (z - s), false, weighted.ready(e, i, a, t, blend) { k ->
                        SweepGradient(n0, n1, k, floatArrayOf(0f, (sweep * (z - s) / 360f).coerceIn(0.0001f, 1f))).apply {
                            setLocalMatrix(Matrix().apply { if (!clockwise) postScale(1f, -1f, n0, n1); postRotate(at, n0, n1) })
                        }
                    })
                }
            }
            else -> {
                if (n2 <= 0f || n3 <= 0f) return
                r.set(n0, n1, n0 + n2, n1 + n3)
                if (fill != null) one(c, e, fill.ready(e, a, t, blend))
                if (stroke != null) one(c, e, stroke.ready(e, a, t, blend))
            }
        }
    }

    private fun one(c: Canvas, e: Env, q: Paint) = when (kind) {
        ELLIPSE -> c.drawOval(r, q)
        RECT -> c.drawRect(r, q)
        else -> c.drawRoundRect(r, n[4].get(e), n[5].get(e), q)
    }

    private inline fun pieces(e: Env, length: Float, body: (Int, Float, Float) -> Unit) {
        val w = weighted!!
        val gap = if (length <= 0f) 0f else (w.gap(e) / length).coerceIn(0f, 1f)
        val room = (1f - gap * (w.parts.size - 1)).coerceAtLeast(0f)
        var s = 0f
        for (i in w.parts.indices) {
            val z = s + room * w.parts[i] / w.total
            if (z > s) body(i, s, z)
            s = z + gap
        }
    }

    companion object { const val LINE = 0; const val ARC = 1; const val ELLIPSE = 2; const val RECT = 3; const val ROUND = 4 }
}

internal class DrawNode(f: Frame, private val shapes: Array<Shape>) : Framed(f) {
    private val ops = shapes.sumOf { it.ops }
    override val leaves get() = ops
    override fun paint(c: Canvas, p: Pen, a: Float, t: Int) {
        val e = p.env
        if (ops > 1 && (a < 0.997f || f.blend != null)) layered(c, p, a, f.blend) { for (s in shapes) s.draw(c, e, 1f, t, null) }
        else for (s in shapes) s.draw(c, e, a, t, f.blend)
    }
}
