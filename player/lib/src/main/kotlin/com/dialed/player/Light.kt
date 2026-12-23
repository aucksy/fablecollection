package com.dialed.player

import android.graphics.Bitmap
import android.graphics.Color
import kotlin.math.max
import kotlin.math.min

/**
 * The colour (ARGB) of the light that a picture of a face throws into a room. Strong colours count most; a face without
 * any gives a soft warm white. The light is never dark: it is a lamp.
 */
fun lightOf(b: Bitmap): Int {
    val px = IntArray(b.width * b.height).also { b.getPixels(it, 0, b.width, 0, 0, b.width, b.height) }
    var r = 0f; var g = 0f; var bl = 0f; var n = 0f
    for (p in px) {
        if (p ushr 24 < 128) continue
        val x = (p shr 16 and 255) / 255f; val y = (p shr 8 and 255) / 255f; val z = (p and 255) / 255f
        val hi = max(x, max(y, z)); val lo = min(x, min(y, z))
        val w = 0.02f + hi * (hi - lo) * 3f + hi * 0.12f
        r += x * w; g += y * w; bl += z * w; n += w
    }
    if (n == 0f) return 0xFFCFC8BC.toInt()
    val k = 0.86f / (max(r, max(g, bl)) / n).coerceAtLeast(0.001f)
    fun c(v: Float) = (v / n * k * 255f).toInt().coerceIn(0, 255)
    return Color.rgb(c(r), c(g), c(bl))
}
