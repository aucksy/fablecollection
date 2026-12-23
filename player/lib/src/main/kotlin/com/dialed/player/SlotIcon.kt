package com.dialed.player

import android.graphics.Bitmap
import android.graphics.Path

/** A one-colour complication icon: a vector path in a 24 x 24 box, or a white bitmap. The face gives it its colour. */
class SlotIcon private constructor(internal val path: Path?, internal val bitmap: Bitmap?) {
    constructor(bitmap: Bitmap) : this(null, bitmap)

    /** SVG path data (M L H V C S Z, upper or lower case) in a 24 x 24 box. */
    constructor(svgPath: String) : this(parsePath(svgPath), null)

    companion object {
        // Material icon outlines (Apache 2.0).
        val BATTERY = SlotIcon("M15.67 4H14V2h-4v2H8.33C7.6 4 7 4.6 7 5.33v15.33C7 21.4 7.6 22 8.33 22h7.33c.74 0 1.34-.6 1.34-1.33V5.33C17 4.6 16.4 4 15.67 4z")
        val CALENDAR = SlotIcon("M19 4h-1V2h-2v2H8V2H6v2H5C3.89 4 3.01 4.9 3.01 6L3 20c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zM19 20H5V8.5h14V20z")
        val STEPS = SlotIcon("M13.5 5.5c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zM9.8 8.9L7 23h2.1l1.8-8 2.1 2v6h2v-7.5l-2.1-2 .6-3C14.8 12 16.8 13 19 13v-2c-1.9 0-3.5-1-4.3-2.4l-1-1.6c-.4-.6-1-1-1.7-1-.3 0-.5.1-.8.1L6 8.3V13h2V9.6l1.8-.7z")
        val SUN = SlotIcon("M6.76 4.84l-1.8-1.79-1.41 1.41 1.79 1.79 1.42-1.41zM4 10.5H1v2h3v-2zm9-9.95h-2V3.5h2V.55zm7.45 3.91l-1.41-1.41-1.79 1.79 1.41 1.41 1.79-1.79zm-3.21 13.7l1.79 1.8 1.41-1.41-1.8-1.79-1.4 1.4zM20 10.5v2h3v-2h-3zm-8-5c-3.31 0-6 2.69-6 6s2.69 6 6 6 6-2.69 6-6-2.69-6-6-6zm-1 16.95h2V19.5h-2v2.95zm-7.45-3.91l1.41 1.41 1.79-1.8-1.41-1.41-1.79 1.8z")
        val BELL = SlotIcon("M12 22c1.1 0 2-.9 2-2h-4c0 1.1.89 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z")
        val HEART = SlotIcon("M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z")
        val CLOCK = SlotIcon("M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67z")
    }
}

internal fun parsePath(d: String): Path {
    val out = Path().apply { fillType = Path.FillType.EVEN_ODD }
    var i = 0
    var cmd = 'M'
    var x = 0f; var y = 0f; var sx = 0f; var sy = 0f; var cx = 0f; var cy = 0f
    fun skip() { while (i < d.length && (d[i] == ' ' || d[i] == ',')) i++ }
    fun num(): Float {
        skip()
        val s = i
        if (i < d.length && (d[i] == '-' || d[i] == '+')) i++
        var dot = false
        while (i < d.length && (d[i].isDigit() || (d[i] == '.' && !dot))) { if (d[i] == '.') dot = true; i++ }
        return d.substring(s, i).toFloat()
    }
    while (true) {
        skip()
        if (i >= d.length) return out
        if (d[i].isLetter()) cmd = d[i++]
        val rel = cmd.isLowerCase()
        val ox = if (rel) x else 0f
        val oy = if (rel) y else 0f
        when (cmd.uppercaseChar()) {
            'M' -> { x = ox + num(); y = oy + num(); out.moveTo(x, y); sx = x; sy = y; cx = x; cy = y; cmd = if (rel) 'l' else 'L' }
            'L' -> { x = ox + num(); y = oy + num(); out.lineTo(x, y); cx = x; cy = y }
            'H' -> { x = ox + num(); out.lineTo(x, y); cx = x; cy = y }
            'V' -> { y = oy + num(); out.lineTo(x, y); cx = x; cy = y }
            'C', 'S' -> {
                val smooth = cmd.uppercaseChar() == 'S'
                val x1 = if (smooth) 2 * x - cx else ox + num()
                val y1 = if (smooth) 2 * y - cy else oy + num()
                cx = ox + num(); cy = oy + num()
                x = ox + num(); y = oy + num()
                out.cubicTo(x1, y1, cx, cy, x, y)
            }
            'Z' -> { out.close(); x = sx; y = sy; cx = x; cy = y }
            else -> return out
        }
    }
}
