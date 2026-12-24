package com.dialed.player

import android.graphics.BlendMode
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Typeface

internal class Face(val width: Float, val height: Float, val round: Boolean, val background: Col, val settings: List<FaceSetting>, val slots: List<FaceSlot>,
                    val nodes: Array<Node>, val smooth: Boolean, val tilts: Boolean)

/** Reads the XML once and turns it into nodes. */
internal class Loader(private val source: FaceSource, private val pics: Pics, private val warn: (String) -> Unit) {
    private var settings: List<FaceSetting> = emptyList()
    private val slots = ArrayList<FaceSlot>()
    private val glyphs = HashMap<String, Array<Glyph>>()
    private val fonts = HashMap<String, Typeface?>()
    private val refs = HashMap<String, RefSrc>()
    private var smooth = false
    private var tilts = false

    fun load(): Face {
        val root = source.xml().use { readXml(it) }
        require(root.tag == "WatchFace") { "not a watch face: ${root.tag}" }
        root.kid("UserConfigurations")?.let { readSettings(it) }
        root.kid("BitmapFonts")?.kids()?.forEach { b ->
            glyphs[b["name"] ?: ""] = b.kids().map { g ->
                fun v(k: String) = g[k]?.toFloatOrNull() ?: 0f
                Glyph(g["name"] ?: "", pics.ref(g["resource"] ?: ""), v("width"), v("height").coerceAtLeast(1f), v("marginLeft"), v("marginTop"), v("marginRight"), v("marginBottom"))
            }.toTypedArray()
        }
        val scene = root.kid("Scene") ?: El("Scene", emptyMap())
        val nodes = kids(scene)
        return Face(root["width"]?.toFloatOrNull() ?: 450f, root["height"]?.toFloatOrNull() ?: 450f, root["clipShape"] != "NONE" && root["clipShape"] != "RECTANGLE",
            Col(color(scene["backgroundColor"] ?: "#ff000000"), null, null), settings, slots, nodes, smooth, tilts)
    }

    // ---------- settings ----------

    private fun title(s: String?) = if (s == null) "" else source.string(s.removePrefix("@string/"))

    private fun readSettings(root: El) {
        // a face may name a default flavour, which sets the starting options
        val flavors = root.kid("Flavors")
        val preset = HashMap<String, String>()
        flavors?.kids()?.firstOrNull { it["id"] == flavors["defaultValue"] }?.kids()?.filter { it.tag == "Configuration" }?.forEach { preset[it["id"] ?: ""] = it["optionId"] ?: "" }
        settings = root.kids().mapNotNull { k ->
            val id = k["id"] ?: ""
            val def = preset[id] ?: k["defaultValue"] ?: ""
            when (k.tag) {
                "ColorConfiguration" -> FaceSetting(id, title(k["displayName"]), FaceSetting.Kind.COLOR, k.kids().filter { it.tag == "ColorOption" }.map { o ->
                    FaceOption(o["id"] ?: "", title(o["displayName"]), ColorList.splitColors(o["colors"]))
                }, def)
                "ListConfiguration" -> FaceSetting(id, title(k["displayName"]), FaceSetting.Kind.LIST, k.kids().filter { it.tag == "ListOption" }.map { o ->
                    FaceOption(o["id"] ?: "", title(o["displayName"]), emptyList())
                }, def)
                "BooleanConfiguration" -> FaceSetting(id, title(k["displayName"]), FaceSetting.Kind.TOGGLE,
                    listOf(FaceOption("TRUE", "On", emptyList()), FaceOption("FALSE", "Off", emptyList())), def.uppercase())
                "Flavors" -> null
                else -> { warn("setting ${k.tag} skipped"); null }
            }?.takeIf { it.options.isNotEmpty() }
        }
    }

    // ---------- expressions ----------

    private fun source(name: String): Ex {
        if (name in SMOOTH) smooth = true
        if (name.startsWith("ACCELEROMETER")) tilts = true
        if (name.startsWith("CONFIGURATION.")) {
            val p = name.split('.')
            val i = settings.indexOfFirst { it.id == p[1] }
            if (i < 0) { warn("unknown setting ${p[1]}"); return NullK }
            return ConfSrc(i, p.getOrNull(2)?.toIntOrNull() ?: 0, settings[i].kind == FaceSetting.Kind.COLOR)
        }
        if (name.startsWith("REFERENCE.")) return refs.getOrPut(name.substring(10)) { RefSrc() }
        return SOURCES[name] ?: (if (name.startsWith("WEATHER.")) weatherSource(name) else null) ?: run { warn("unknown source $name"); NullK }
    }

    private fun expr(s: String): Ex? = try {
        ExprParser(s, ::source).parse()
    } catch (e: IllegalArgumentException) {
        warn("bad expression: ${e.message}"); null
    }

    private fun number(s: String?, def: Double): Ex {
        if (s == null) return NumK(def)
        val v = s.trim().toDoubleOrNull()
        return if (v != null) NumK(v) else expr(s) ?: NumK(def)
    }

    private fun color(s: String): Ex = if (s.trim().startsWith("#") && ' ' !in s.trim()) ColorK(parseColor(s)) else expr(s) ?: ColorK(-1)

    private fun floats(s: String?): FloatArray? = s?.trim()?.split(Regex("[\\s,]+"))?.mapNotNull { it.toFloatOrNull() }?.toFloatArray()?.takeIf { it.isNotEmpty() }

    /** The attributes of one element, with its Transform, Variant, Gyro and Reference children folded in. */
    private inner class At(val el: El) {
        private val tx = el.kids().filter { it.tag == "Transform" }.associateBy { it["target"] ?: "" }
        private val amb = el.kids().filter { it.tag == "Variant" && it["mode"] == "AMBIENT" }.associateBy { it["target"] ?: "" }
        private val gyro = el.kid("Gyro")
        private val made = HashMap<String, Ex>()

        private fun travel(k: String, isColor: Boolean): Travel? {
            val v = amb[k] ?: return null
            val raw = v["value"] ?: return null
            val to = if (isColor) color(raw) else number(raw, 0.0)
            val dur = v["duration"]?.toFloatOrNull() ?: 1f
            var start = v["startOffset"]?.toFloatOrNull() ?: 0f
            if (start + dur > 1.0001f) start = 0f
            return Travel(to, start, dur, Ease.of(v["interpolation"], v["controls"]), when (v["angleDirection"]) { "CLOCKWISE" -> 1; "COUNTER_CLOCKWISE" -> -1; else -> 0 })
        }

        private fun live(k: String): Ex? {
            val t = tx[k] ?: return null
            return t["value"]?.let { expr(it) }
        }

        private fun walk(k: String): Pair<Ex, Walk>? {
            val an = tx[k]?.kid("Animation") ?: return null
            val was = smooth
            smooth = false
            val x = live(k)
            val fine = smooth
            smooth = was || x != null
            if (x == null) return null
            return x to Walk(x, an["duration"]?.toFloatOrNull() ?: 0f, Ease.of(an["interpolation"], an["controls"]), when (an["angleDirection"]) { "CLOCKWISE" -> 1; "COUNTER_CLOCKWISE" -> -1; else -> 0 }, fine)
        }

        fun num(k: String, def: Double = 0.0): Num {
            val w = walk(k)
            val n = Num(number(el[k], def), w?.first ?: live(k), tx[k]?.get("mode") == "BY", gyro?.get(k)?.let { expr(it) }, k.startsWith("scale"), travel(k, false), k == "angle", w?.second)
            made[k] = n.asEx
            return n
        }

        fun col(k: String): Col? {
            if (el[k] == null && tx[k] == null && amb[k] == null) return null
            if (tx[k]?.kid("Animation") != null) warn("a colour with an Animation jumps instead of moving")
            val c = Col(el[k]?.let { color(it) } ?: ColorK(-1), live(k), travel(k, true))
            made[k] = c.asEx
            return c
        }

        /** Call when every attribute has been asked for. */
        fun done() {
            for (r in el.kids()) if (r.tag == "Reference") {
                val to = made[r["source"] ?: ""] ?: number(r["defaultValue"], 0.0)
                refs.getOrPut(r["name"] ?: "") { RefSrc() }.to = to
            }
            for (k in tx.keys + amb.keys) if (k !in made) warn("${el.tag}: moving $k is not supported")
        }
    }

    private fun frame(el: El): Frame {
        val a = At(el)
        val zone = el.kid("Localization")?.let { arrayOf(it["timeZone"], it["locales"]) }
        val blend = el["blendMode"]?.let { b -> runCatching { BlendMode.valueOf(b) }.getOrElse { warn("blend mode $b skipped"); null } }?.takeIf { it != BlendMode.SRC_OVER }
        if (el["renderMode"] == "ALL") warn("renderMode ALL is drawn as SOURCE")
        return Frame(a.num("x"), a.num("y"), a.num("width"), a.num("height"), a.num("pivotX", 0.5), a.num("pivotY", 0.5), a.num("angle"),
            a.num("scaleX", 1.0), a.num("scaleY", 1.0), a.num("alpha", 255.0), a.col("tintColor"), blend, el["renderMode"] == "MASK", zone).also { a.done() }
    }

    // ---------- the scene ----------

    private fun kids(el: El): Array<Node> = el.kids().mapNotNull { node(it) }.toTypedArray()

    private fun node(el: El): Node? = when (el.tag) {
        "Group" -> Group(frame(el), kids(el).toList())
        "PartImage", "PartAnimatedImage" -> image(el)
        "PartText" -> text(el)
        "PartDraw" -> DrawNode(frame(el), el.kids().mapNotNull { shape(it) }.toTypedArray())
        "AnalogClock" -> Group(frame(el), el.kids().mapNotNull { hand(it) })
        "DigitalClock" -> Group(frame(el), el.kids().filter { it.tag == "TimeText" }.mapNotNull { timeText(it) })
        "Condition" -> condition(el)
        "ComplicationSlot" -> slot(el)
        "ListConfiguration", "BooleanConfiguration", "ColorConfiguration" -> choice(el)
        in QUIET -> null
        else -> { warn("${el.tag} skipped"); null }
    }

    private fun choice(el: El): Node? {
        val i = settings.indexOfFirst { it.id == el["id"] }
        if (i < 0) { warn("unknown setting ${el["id"]}"); return null }
        val by = el.kids().associateBy { (it["id"] ?: "").uppercase() }
        return Choice(i, settings[i].options.map { o -> by[o.id.uppercase()]?.let { kids(it) } }.toTypedArray())
    }

    private fun condition(el: El): Node {
        val named = el.kid("Expressions")?.kids()?.associate { (it["name"] ?: "") to it.text().trim() } ?: emptyMap()
        val cmp = el.kids().filter { it.tag == "Compare" }
        return Condition(cmp.map { named[it["expression"] ?: ""]?.let { s -> expr(s) } ?: NullK }.toTypedArray(), cmp.map { kids(it) }.toTypedArray(),
            el.kid("Default")?.let { kids(it) } ?: emptyArray())
    }

    private fun slot(el: El): Node {
        val f = frame(el)
        val pol = el.kid("DefaultProviderPolicy")
        val id = el["slotId"] ?: ""
        val provider = pol?.get("defaultSystemProvider") ?: "EMPTY"
        val type = pol?.get("defaultSystemProviderType") ?: "SHORT_TEXT"
        val x = f.x.get(NO_ENV)
        val y = f.y.get(NO_ENV)
        slots.add(FaceSlot(id, title(el["displayName"] ?: el["name"]), RectF(x, y, x + f.w.get(NO_ENV), y + f.h.get(NO_ENV)),
            (el["supportedTypes"] ?: "").split(' ').filter { it.isNotBlank() }, provider, type, !el["isCustomizable"].equals("FALSE", true)))
        val edge = el.kids().firstOrNull { it.tag.startsWith("Bounding") }?.let { b ->
            fun v(k: String) = b[k]?.toFloatOrNull() ?: 0f
            val left = if (b.tag == "BoundingArc") v("centerX") - v("width") / 2 else v("x")
            val top = if (b.tag == "BoundingArc") v("centerY") - v("height") / 2 else v("y")
            RectF(left, top, left + v("width"), top + v("height"))
        }
        return Slot(f, id, provider, type, el.kids().filter { it.tag == "Complication" }.associate { (it["type"] ?: "") to kids(it) }, edge)
    }

    private fun image(el: El): Node? {
        val f = frame(el)
        val hsb = el.kid("ImageFilters")?.kid("HsbFilter")?.let { h ->
            floatArrayOf(h["hueRotate"]?.toFloatOrNull() ?: 0f, h["saturate"]?.toFloatOrNull() ?: 1f, h["brightness"]?.toFloatOrNull() ?: 1f)
        }
        for (k in el.kids()) when (k.tag) {
            "Image", "AnimatedImage" -> {
                val r = k["resource"] ?: return null
                if (r.startsWith("[")) {
                    if (r.startsWith("[COMPLICATION.")) return SlotImage(f, "MONOCHROMATIC" in r)
                    warn("picture $r skipped"); return null
                }
                if (k.tag == "AnimatedImage") warn("AnimatedImage shows its first frame")
                return ImageNode(f, arrayOf(pics.ref(r)), 0f, hsb)
            }
            "Photos" -> return ImageNode(f, arrayOf(pics.ref(k["defaultImageResource"] ?: return null)), 0f, hsb)
            "Images", "AnimatedImages", "SequenceImages" -> {
                val seq = if (k.tag == "AnimatedImages") k.kid("SequenceImages") ?: k else k
                val names = seq.kids().mapNotNull { it["resource"] }.filter { !it.startsWith("[") }
                if (names.isEmpty()) return null
                if (seq.tag != "SequenceImages") return ImageNode(f, arrayOf(pics.ref(names[0])), 0f, hsb)
                if (names.size > 1) smooth = true
                return ImageNode(f, names.map { pics.ref(it) }.toTypedArray(), seq["frameRate"]?.toFloatOrNull() ?: 15f, hsb)
            }
        }
        return null
    }

    private fun hand(el: El): Node? {
        val kind = when (el.tag) { "HourHand" -> 0; "MinuteHand" -> 1; "SecondHand" -> 2; else -> return null }
        val sweep = el.kid("Sweep")
        val tick = el.kid("Tick")
        if (kind == 2 && sweep != null) smooth = true
        val rate = if (sweep == null) 0f else sweep["frequency"]?.toFloatOrNull() ?: -1f
        return Hand(frame(el), pics.ref(el["resource"] ?: return null), kind, rate, tick?.get("strength")?.toFloatOrNull() ?: 0f, tick?.get("duration")?.toFloatOrNull() ?: 0f)
    }

    // ---------- shapes ----------

    private fun shape(el: El): Shape? {
        val a = At(el)
        val (kind, names) = when (el.tag) {
            "Line" -> Shape.LINE to arrayOf("startX", "startY", "endX", "endY")
            "Arc" -> Shape.ARC to arrayOf("centerX", "centerY", "width", "height", "startAngle", "endAngle")
            "Ellipse" -> Shape.ELLIPSE to arrayOf("x", "y", "width", "height")
            "Rectangle" -> Shape.RECT to arrayOf("x", "y", "width", "height")
            "RoundRectangle" -> Shape.ROUND to arrayOf("x", "y", "width", "height", "cornerRadiusX", "cornerRadiusY")
            in QUIET -> return null
            else -> { warn("${el.tag} skipped"); return null }
        }
        val nums = Array(names.size) { a.num(names[it]) }
        a.done()
        return Shape(kind, nums, el["direction"] != "COUNTER_CLOCKWISE", el.kid("Fill")?.let { style(it, false) }, el.kid("Stroke")?.let { style(it, true) },
            el.kid("WeightedStroke")?.let { weighted(it) })
    }

    private fun cap(s: String?) = when (s) { "ROUND" -> Paint.Cap.ROUND; "SQUARE" -> Paint.Cap.SQUARE; else -> Paint.Cap.BUTT }

    private fun style(el: El, stroke: Boolean): Style {
        val a = At(el)
        val c = a.col("color") ?: Col.WHITE
        val t = if (stroke) a.num("thickness", 1.0) else null
        a.done()
        val g = el.kids().firstOrNull { it.tag.endsWith("Gradient") }?.let { gradient(it) }
        return Style(c, g, t, cap(el["cap"]), floats(el["dashIntervals"]), el["dashPhase"]?.toFloatOrNull() ?: 0f)
    }

    private fun gradient(el: El): Gradient {
        val a = At(el)
        val (kind, names) = when (el.tag) {
            "LinearGradient" -> 0 to arrayOf("startX", "startY", "endX", "endY")
            "RadialGradient" -> 1 to arrayOf("centerX", "centerY", "radius")
            else -> 2 to arrayOf("centerX", "centerY", "startAngle", "endAngle")
        }
        val nums = Array(names.size) { a.num(names[it]) }
        a.done()
        return Gradient(kind, colors(el["colors"]), floats(el["positions"]), nums, el["direction"] != "COUNTER_CLOCKWISE")
    }

    private fun colors(s: String?): Array<Col> = Regex("\\[[^\\]]*]|\\S+").findAll(s ?: "").map { Col(color(it.value), null, null) }.toList().toTypedArray()

    private fun weighted(el: El): Weighted? {
        val a = At(el)
        val cols = colors(el["colors"])
        if (cols.isEmpty()) return null
        val w = floats(el["weights"])?.takeIf { v -> v.any { it > 0f } } ?: FloatArray(0)
        return Weighted(cols, w, a.num("discreteGap"), el["interpolate"].equals("TRUE", true), a.num("thickness", 1.0), cap(el["cap"])).also { a.done() }
    }

    // ---------- words ----------

    private fun align(s: String?) = when (s) { "START", "LEFT" -> 0; "END", "RIGHT" -> 2; else -> 1 }

    private fun text(el: El): Node? {
        val t = el.kids().firstOrNull { it.tag == "Text" || it.tag == "TextCircular" } ?: return null
        val f = frame(el)
        t.kid("BitmapFont")?.let { return bitmapText(f, it, join(it.parts), align(t["align"])) }
        val font = t.kid("Font") ?: return null
        val spec = fontSpec(font, segments(font, null))
        if (t.tag == "TextCircular") {
            val a = At(t)
            val arc = Array(6) { a.num(arrayOf("centerX", "centerY", "width", "height", "startAngle", "endAngle")[it]) }
            a.done()
            return WordsNode(f, spec, align(t["align"]), false, false, 1, arc, t["direction"] != "COUNTER_CLOCKWISE")
        }
        return WordsNode(f, spec, align(t["align"]), t["ellipsis"].equals("TRUE", true), t["isAutoSize"].equals("TRUE", true), t["maxLines"]?.toIntOrNull() ?: 0)
    }

    private fun timeText(el: El): Node? {
        val f = frame(el)
        val s = TimeStr(el["format"] ?: "hh:mm", el["hourFormat"]?.toIntOrNull() ?: 0)
        el.kid("BitmapFont")?.let { return bitmapText(f, it, s, align(el["align"])) }
        val font = el.kid("Font") ?: return null
        val seg = segments(font, s)
        return WordsNode(f, fontSpec(font, seg.ifEmpty { listOf(Seg(s, null)) }), align(el["align"]), false, false, 1)
    }

    private fun bitmapText(f: Frame, font: El, s: Str, align: Int): Node? {
        val g = glyphs[font["family"] ?: ""] ?: run { warn("unknown bitmap font ${font["family"]}"); return null }
        val a = At(font)
        return GlyphNode(f, g, a.num("size", 20.0), a.col("color") ?: Col.WHITE, a.num("letterSpacing"), s, align).also { a.done() }
    }

    private fun fontSpec(el: El, segs: List<Seg>): FontSpec {
        val a = At(el)
        return FontSpec(typeface(el), a.num("size", 20.0), a.col("color") ?: Col.WHITE, a.num("letterSpacing"), segs.toTypedArray()).also { a.done() }
    }

    private fun typeface(el: El): Typeface? {
        val family = el["family"] ?: "SYNC_TO_DEVICE"
        val weight = WEIGHTS[el["weight"]] ?: 400
        val italic = el["slant"] == "ITALIC"
        return fonts.getOrPut("$family|$weight|$italic") {
            val base = if (family == "SYNC_TO_DEVICE") null else source.typeface(family) ?: run { warn("missing font $family"); null }
            // Typeface.create remembers its answers by the font's memory address, so a font that was freed can come back as
            // another one. A face's font file is one weight already: use it as it is.
            if (base != null && weight == 400 && !italic) base else Typeface.create((base ?: Typeface.DEFAULT).also { KEPT.add(it) }, weight, italic)
        }
    }

    /** Font holds words, formatters and decorations. A decoration only touches the words inside it. */
    private fun segments(el: El, time: Str?, deco: Deco? = null): List<Seg> {
        val out = ArrayList<Seg>()
        val plain = ArrayList<Any>()
        fun flush() {
            val s = join(plain)
            if (plain.isNotEmpty() && !(s is Lit && s.get(NO_ENV).isEmpty())) out.add(Seg(s, deco))
            plain.clear()
        }
        for (x in el.parts) {
            if (x is El && x.tag in DECOS) {
                flush()
                val a = At(x)
                val d = when (x.tag) {
                    "Outline" -> Deco(outlineWidth = a.num("width", 1.0), outline = a.col("color") ?: Col.WHITE)
                    "Shadow" -> Deco(shadowRadius = a.num("radius", 1.0), shadowX = a.num("offsetX"), shadowY = a.num("offsetY"), shadow = a.col("color") ?: Col.WHITE)
                    "OutGlow" -> Deco(shadowRadius = a.num("radius", 1.0), shadow = a.col("color") ?: Col.WHITE)
                    "Underline" -> Deco(underline = true)
                    else -> Deco(strike = true)
                }
                a.done()
                val all = deco?.plus(d) ?: d
                val inner = segments(x, null, all)
                out.addAll(if (inner.isEmpty() && time != null) listOf(Seg(time, all)) else inner)
            } else plain.add(x)
        }
        flush()
        return out
    }

    private fun join(parts: List<Any>): Str {
        val out = ArrayList<Str>()
        for (x in parts) when {
            x is String -> tidy(x).let { if (it.isNotEmpty()) out.add(Lit(it)) }
            x is El && x.tag == "Template" -> out.add(Template(tidy(x.text()), x.kids().filter { it.tag == "Parameter" }.map { p -> expr(p["expression"] ?: "") ?: TextK("") }.toTypedArray()))
            x is El && x.tag == "Upper" -> out.add(Case(join(x.parts), true))
            x is El && x.tag == "Lower" -> out.add(Case(join(x.parts), false))
            x is El && x.tag !in QUIET -> warn("${x.tag} in text skipped")
        }
        return if (out.isEmpty()) Lit("") else if (out.size == 1) out[0] else Join(out.toTypedArray())
    }

    /** Drops the line breaks and indents that only lay out the XML. Spaces the author typed on a line stay. */
    private fun tidy(s: String): String = s.replace(Regex("\\s*[\\r\\n]+\\s*"), "")

    private companion object {
        val DECOS = setOf("Outline", "Shadow", "OutGlow", "Underline", "StrikeThrough")
        val QUIET = setOf("Variant", "Transform", "Gyro", "Localization", "Reference", "Metadata", "ScreenReader", "Launch", "AnimationController", "Thumbnail",
            "ImageFilters", "DefaultProviderPolicy", "BoundingBox", "BoundingOval", "BoundingArc", "BoundingRoundBox", "Complication", "Expressions")
        val KEPT: MutableSet<Typeface> = java.util.Collections.synchronizedSet(HashSet())
        val WEIGHTS = mapOf("THIN" to 100, "ULTRA_LIGHT" to 200, "EXTRA_LIGHT" to 200, "LIGHT" to 300, "NORMAL" to 400, "MEDIUM" to 500, "SEMI_BOLD" to 600,
            "BOLD" to 700, "ULTRA_BOLD" to 800, "EXTRA_BOLD" to 800, "BLACK" to 900, "EXTRA_BLACK" to 950)
    }
}
