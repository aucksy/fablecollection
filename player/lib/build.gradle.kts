plugins {
    id("com.android.library")
}

android {
    namespace = "com.dialed.player"
    compileSdk = 36

    defaultConfig {
        minSdk = 30
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    testOptions {
        unitTests.isIncludeAndroidResources = true
        unitTests.all {
            it.maxHeapSize = "3g"
            it.systemProperty("robolectric.graphicsMode", "NATIVE")
            it.systemProperty("faces.root", rootProject.projectDir.parentFile.absolutePath)
            it.systemProperty("shots.out", layout.buildDirectory.dir("shots").get().asFile.absolutePath)
            it.testLogging { showStandardStreams = true }
        }
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.16")
}
