plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.dineshnamburi.aipdfchatbot"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.dineshnamburi.aipdfchatbot"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"

        // Change this after you deploy your own Streamlit Community Cloud app.
        buildConfigField(
            "String",
            "STREAMLIT_APP_URL",
            "\"https://ai-study-assistant-dinesh.streamlit.app\""
        )
    }

    buildFeatures {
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
    implementation("androidx.activity:activity-ktx:1.10.0")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
}
