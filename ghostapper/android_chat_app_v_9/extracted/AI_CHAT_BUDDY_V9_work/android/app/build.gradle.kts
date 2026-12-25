plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("com.google.devtools.ksp")
}

android {
    namespace = "com.aichatbuddy.app"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.aichatbuddy.app"
        minSdk = 26
        targetSdk = 35
        versionCode = 9
        versionName = "9.0.0"
        val configuredBackendUrl = (project.findProperty("AI_CHAT_BUDDY_BACKEND_BASE_URL") as String?)
            ?: System.getenv("AI_CHAT_BUDDY_BACKEND_BASE_URL")
            ?: "https://replace-with-your-runpod-http-service-url/"
        val configuredAdMobAppId = (project.findProperty("AI_CHAT_BUDDY_ADMOB_APP_ID") as String?)
            ?: System.getenv("AI_CHAT_BUDDY_ADMOB_APP_ID")
            ?: "ca-app-pub-3940256099942544~3347511713" // Google official sample app ID to prevent SDK crash before owner config.
        val configuredBannerAdUnitId = (project.findProperty("AI_CHAT_BUDDY_ADMOB_BANNER_AD_UNIT_ID") as String?)
            ?: System.getenv("AI_CHAT_BUDDY_ADMOB_BANNER_AD_UNIT_ID")
            ?: "NOT_CONFIGURED"

        manifestPlaceholders["ADMOB_APP_ID"] = configuredAdMobAppId
        buildConfigField("String", "BACKEND_BASE_URL", "\"$configuredBackendUrl\"")
        buildConfigField("String", "ADMOB_BANNER_AD_UNIT_ID", "\"$configuredBannerAdUnitId\"")
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    implementation("androidx.activity:activity-compose:1.10.0")
    implementation(platform("androidx.compose:compose-bom:2025.01.00"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.navigation:navigation-compose:2.8.5")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.7")
    implementation("androidx.room:room-runtime:2.6.1")
    implementation("androidx.room:room-ktx:2.6.1")
    ksp("androidx.room:room-compiler:2.6.1")
    implementation("androidx.datastore:datastore-preferences:1.1.1")
    implementation("androidx.security:security-crypto:1.1.0-alpha06")
    implementation("com.squareup.retrofit2:retrofit:2.11.0")
    implementation("com.squareup.retrofit2:converter-moshi:2.11.0")
    implementation("com.squareup.okhttp3:logging-interceptor:4.12.0")
    implementation("com.squareup.moshi:moshi-kotlin:1.15.1")
    implementation("com.android.billingclient:billing-ktx:8.3.0")
    implementation("com.google.android.gms:play-services-ads:23.6.0")
}
