package com.dialed.player

import android.util.Xml
import org.xmlpull.v1.XmlPullParser
import java.io.InputStream

/** A small XML tree. Only used while a face loads. [parts] holds children (El) and text (String) in order. */
internal class El(val tag: String, val attrs: Map<String, String>) {
    val parts = ArrayList<Any>()
    operator fun get(k: String) = attrs[k]
    fun kids(): List<El> = parts.filterIsInstance<El>()
    fun kid(t: String): El? = kids().firstOrNull { it.tag == t }
    fun text(): String = parts.filterIsInstance<String>().joinToString("")
}

internal fun readXml(s: InputStream): El {
    val p = Xml.newPullParser()
    p.setFeature(XmlPullParser.FEATURE_PROCESS_NAMESPACES, false)
    p.setInput(s, null)
    val stack = ArrayList<El>()
    while (true) {
        when (p.next()) {
            XmlPullParser.START_TAG -> {
                val a = LinkedHashMap<String, String>()
                for (i in 0 until p.attributeCount) a[p.getAttributeName(i)] = p.getAttributeValue(i)
                val e = El(p.name, a)
                stack.lastOrNull()?.parts?.add(e)
                stack.add(e)
            }
            XmlPullParser.TEXT -> stack.lastOrNull()?.parts?.add(p.text)
            XmlPullParser.END_TAG -> {
                val e = stack.removeAt(stack.size - 1)
                if (stack.isEmpty()) return e
            }
            XmlPullParser.END_DOCUMENT -> error("empty XML")
        }
    }
}
