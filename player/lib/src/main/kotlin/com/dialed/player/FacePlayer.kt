package com.dialed.player

import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF

class FaceOption internal constructor(val id: String, val name: String, /** ARGB; empty unless the setting is a colour. */ val colors: List<Int>) {
    internal val colorInts = colors.toIntArray()
    internal val number = toNum(id)
}

class FaceSetting internal constructor(val id: String, val title: String, val kind: Kind, val options: List<FaceOption>, val defaultId: String) {
    enum class Kind { COLOR, LIST, TOGGLE }

    internal val defaultIndex = options.indexOfFirst { it.id.equals(defaultId, true) }.coerceAtLeast(0)
}

/** [bounds] is in face units: 0..[FacePlayer.width]. */
class FaceSlot internal constructor(val id: String, val title: String, val bounds: RectF, val types: List<String>, val defaultProvider: String, val defaultType: String, val editable: Boolean)

/**
 * Draws one watch face from its own XML. Reading it is slow (do it off the main thread); drawing is fast.
 * Not thread safe: use one player per place that draws, always from one thread at a time.
 */
class FacePlayer(source: FaceSource) {
    private val warned = LinkedHashSet<String>()
    private val pics = Pics(source) { warned.add(it) }
    private val face = Loader(source, pics) { warned.add(it) }.load()
    private val env = Env(face.settings)
    private val pen = Pen(env, pics)
    private val ring = Path()
    private val black = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.BLACK }
    private var ringSize = 0f

    val width: Float get() = face.width
    val height: Float get() = face.height
    val settings: List<FaceSetting> get() = face.settings
    val slots: List<FaceSlot> get() = face.slots

    /** What this face uses that the player skips. */
    val warnings: List<String> get() = warned.toList()

    /** True when the picture changes between two ticks of the seconds, so it wants every frame. */
    val movesSmoothly: Boolean get() = face.smooth

    /** True when tilting the phone changes the picture. */
    val followsTilt: Boolean get() = face.tilts

    /** Memory held by decoded pictures. */
    val bitmapBytes: Long get() = pics.bytes

    /** False leaves the corners outside the round dial untouched instead of black. */
    var blackCorners = true

    /** Draws the face into the square 0,0..[sizePx],[sizePx]. */
    fun draw(canvas: Canvas, sizePx: Float, state: FaceState) {
        if (sizePx < 1f) return
        env.update(state)
        val k = sizePx / face.width
        val n = canvas.save()
        if (sizePx != ringSize) {
            ringSize = sizePx
            ring.reset()
            ring.fillType = Path.FillType.EVEN_ODD
            if (blackCorners) ring.addRect(-1f, -1f, sizePx + 1, sizePx + 1, Path.Direction.CW)
            ring.addCircle(sizePx / 2, sizePx / 2, sizePx / 2, Path.Direction.CW)
        }
        if (blackCorners) canvas.clipRect(0f, 0f, sizePx, sizePx) else canvas.clipPath(ring)
        canvas.drawColor(lerpColor(face.background.get(env), Color.BLACK, state.ambient.coerceIn(0f, 1f)))
        val m = canvas.save()
        canvas.scale(k, k)
        pen.scale = k
        for (x in face.nodes) x.draw(canvas, pen, 1f, -1)
        canvas.restoreToCount(m)
        if (blackCorners && face.round) canvas.drawPath(ring, black)
        canvas.restoreToCount(n)
    }

    /** Frees the decoded pictures. The next draw loads them again. */
    fun release() = pics.clear()
}
