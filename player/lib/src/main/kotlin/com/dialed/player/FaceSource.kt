package com.dialed.player

import android.content.Context
import android.content.pm.ApplicationInfo
import android.content.res.Resources
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Typeface
import java.io.File
import java.io.InputStream
import kotlin.math.max
import kotlin.math.roundToInt

/** Where a face's files come from. Names are plain resource names, without "@drawable/". */
interface FaceSource {
    fun xml(): InputStream

    /** The picture, with its longer side at least [maxPx] pixels unless the file itself is smaller. */
    fun bitmap(name: String, maxPx: Int): Bitmap?
    fun typeface(name: String): Typeface?

    /** The text of a string resource, or [name] itself when there is none. */
    fun string(name: String): String
}

/**
 * A face inside an APK: pass the Resources from PackageManager.getResourcesForApplication and its package name.
 * Files are found by resource name, so shortened paths inside the APK do not matter.
 */
class ResFaceSource(private val resources: Resources, private val packageName: String) : FaceSource {
    private fun id(name: String, vararg types: String): Int {
        for (t in types) {
            val i = resources.getIdentifier(name, t, packageName)
            if (i != 0) return i
        }
        return 0
    }

    override fun xml(): InputStream {
        val i = id("watchface", "raw")
        require(i != 0) { "$packageName has no raw/watchface" }
        return resources.openRawResource(i)
    }

    override fun bitmap(name: String, maxPx: Int): Bitmap? {
        val i = id(name, "drawable", "mipmap")
        if (i == 0) return null
        return decode(maxPx) { BitmapFactory.decodeResource(resources, i, it) } ?: vector(i, maxPx)
    }

    /** A drawable that is not a picture file. */
    private fun vector(i: Int, maxPx: Int): Bitmap? = runCatching {
        val d = resources.getDrawable(i, null)
        val w = d.intrinsicWidth.coerceAtLeast(1)
        val h = d.intrinsicHeight.coerceAtLeast(1)
        val k = maxPx.toFloat() / max(w, h)
        val b = Bitmap.createBitmap((w * k).roundToInt().coerceAtLeast(1), (h * k).roundToInt().coerceAtLeast(1), Bitmap.Config.ARGB_8888)
        d.setBounds(0, 0, b.width, b.height)
        d.draw(Canvas(b))
        b
    }.getOrNull()

    override fun typeface(name: String): Typeface? {
        val i = id(name, "font")
        return if (i == 0) null else runCatching { resources.getFont(i) }.getOrNull()
    }

    override fun string(name: String): String {
        val i = id(name, "string")
        return if (i == 0) name else runCatching { resources.getString(i) }.getOrDefault(name)
    }
}

/**
 * The face in an APK file that is not installed. Keep the file for as long as the player lives.
 * Not getPackageArchiveInfo: it refuses a face for Wear OS 6 on a phone with an older Android.
 */
fun apkFaceSource(context: Context, apk: File): FaceSource {
    val app = context.applicationContext
    val info = ApplicationInfo(app.applicationInfo).apply {
        sourceDir = apk.path
        publicSourceDir = apk.path
        splitSourceDirs = null
        splitPublicSourceDirs = null
        sharedLibraryFiles = null
    }
    val res = app.packageManager.getResourcesForApplication(info)
    return ResFaceSource(res, res.getResourcePackageName(0x7f010000)) // the first resource of any app
}

/** A face's res/ folder on disk, for tests and tools. */
class FolderFaceSource(private val res: File) : FaceSource {
    private val strings: Map<String, String> by lazy {
        val f = File(res, "values/strings.xml")
        if (!f.exists()) emptyMap() else f.inputStream().use { s ->
            readXml(s).kids().filter { it.tag == "string" }.associate { (it["name"] ?: "") to it.text().trim().replace("\\'", "'") }
        }
    }

    override fun xml(): InputStream = File(res, "raw/watchface.xml").inputStream()

    override fun bitmap(name: String, maxPx: Int): Bitmap? {
        for (d in DIRS) for (e in EXT) {
            val f = File(res, "$d/$name.$e")
            if (f.exists()) return decode(maxPx) { BitmapFactory.decodeFile(f.path, it) }
        }
        return null
    }

    override fun typeface(name: String): Typeface? {
        for (e in arrayOf("ttf", "otf")) {
            val f = File(res, "font/$name.$e")
            if (f.exists()) return Typeface.Builder(f).build()
        }
        return null
    }

    override fun string(name: String) = strings[name] ?: name

    private companion object {
        val DIRS = arrayOf("drawable-nodpi", "drawable", "drawable-xhdpi")
        val EXT = arrayOf("png", "webp", "jpg", "gif")
    }
}

/** Decodes no bigger than needed. Small savings are not worth a second resampling, so those keep every pixel. */
private inline fun decode(maxPx: Int, read: (BitmapFactory.Options) -> Bitmap?): Bitmap? {
    val o = BitmapFactory.Options().apply { inScaled = false; inJustDecodeBounds = true }
    read(o)
    val big = max(o.outWidth, o.outHeight)
    if (big <= 0) return null
    val want = maxPx.coerceAtLeast(1)
    o.inJustDecodeBounds = false
    o.inSampleSize = 1
    while (big / (o.inSampleSize * 2) >= want) o.inSampleSize *= 2
    val b = read(o) ?: return null
    val k = want.toFloat() / max(b.width, b.height)
    if (k >= 0.7f) return b
    return Bitmap.createScaledBitmap(b, (b.width * k).roundToInt().coerceAtLeast(1), (b.height * k).roundToInt().coerceAtLeast(1), true)
}
