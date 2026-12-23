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
    if (rootProject.name == "face-player") {
        // Only in this library's own CI: one real face as Android resources, to test ResFaceSource.
        sourceSets.getByName("debug").res.srcDir(rootProject.projectDir.parentFile.resolve("Lucent-Soleil/app/src/main/res"))
    }
    testOptions {
        unitTests.isIncludeAndroidResources = true
        unitTests.all {
            it.maxHeapSize = "3g"
            it.systemProperty("robolectric.graphicsMode", "NATIVE")
            // Google's copy of Maven Central: the original sometimes says no to GitHub.
            it.systemProperty("robolectric.dependency.repo.url", "https://maven-central.storage-download.googleapis.com/maven2")
            it.systemProperty("robolectric.dependency.repo.id", "google-mirror")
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
