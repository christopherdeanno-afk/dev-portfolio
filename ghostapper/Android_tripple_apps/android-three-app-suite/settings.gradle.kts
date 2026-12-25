pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "android-three-app-suite"

include(":apps:free-time-calendar-widget")
include(":apps:local-first-habit-tracker")
include(":apps:silent-communicator-text-board")
