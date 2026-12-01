# AI Study Assistant Android wrapper

This Android project opens the deployed AI Study Assistant Streamlit app in a
mobile WebView. It supports PDF selection and asks Android for microphone
permission so users can dictate a question.

## Before building

1. Deploy the Streamlit app and confirm it opens in a mobile browser.
2. In `app/build.gradle.kts`, set `STREAMLIT_APP_URL` to the deployed HTTPS URL.
3. Install Android Studio and the Android SDK requested during Gradle sync.

## Create an installable APK

1. Open this `android/` folder in Android Studio.
2. Wait for the Gradle sync to complete.
3. Select **Build → Generate App Bundles or APKs → Generate APKs**.
4. Choose the debug variant.
5. Install `app/build/outputs/apk/debug/app-debug.apk` on an Android device.

For a Play Store release, create a signed release build and an Android App
Bundle (AAB) instead of using the debug APK.

## Important

- The app needs an internet connection because the Streamlit app, PDF AI, and
  Groq transcription are online services.
- The first voice recording requires microphone permission.
- The Android wrapper contains no Groq API key; configure it as a Streamlit
  Cloud secret or a server environment variable.
