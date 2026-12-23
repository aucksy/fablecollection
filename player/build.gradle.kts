buildscript {
    // AGP 9 compiles Kotlin itself; this only pins the same Kotlin the app uses.
    dependencies { classpath("org.jetbrains.kotlin:kotlin-gradle-plugin:2.3.21") }
}
plugins {
    id("com.android.library") version "9.1.1" apply false
}
