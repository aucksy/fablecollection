// Standalone root, used by CI. An app includes the library with the two lines in README.md instead.
pluginManagement {
    repositories {
        google()
        maven("https://maven-central.storage-download.googleapis.com/maven2/") // a mirror: Central itself sometimes answers 429
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        maven("https://maven-central.storage-download.googleapis.com/maven2/") // a mirror: Central itself sometimes answers 429
        mavenCentral()
    }
}
rootProject.name = "face-player"
include(":lib")
