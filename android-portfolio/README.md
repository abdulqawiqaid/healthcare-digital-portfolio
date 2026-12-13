# Healthcare Digital Portfolio — Android

An offline-first Android application packaging the bilingual portfolio locally.

## Behavior
- The full portfolio HTML, CSS, and project illustrations ship inside the APK.
- Core portfolio content remains available without an internet connection.
- When connectivity is available, WorkManager checks the public GitHub repository and refreshes the local HTML, stylesheet, and project SVG assets.
- External profile links open outside the app.
- No account sign-in, analytics, advertising SDK, or patient data collection is included.

## Build
The GitHub Actions workflow in `.github/workflows/build-android-apk.yml` builds a debug APK and uploads it as a workflow artifact. The debug APK is installable for testing but is not a Play Store release and is not signed with a private release key.

For a local build with Android SDK installed:
```bash
gradle wrapper --gradle-version 8.9
./gradlew assembleDebug
```
APK output: `app/build/outputs/apk/debug/app-debug.apk`.

## Content updates
The sync worker downloads only a fixed allowlist of public files from the repository's `docs/` directory. Downloads are written to temporary files and replace local files only after a complete response is received.
The bundled version remains available if network access or update download fails.

## Privacy and release
No patient-identifiable or confidential institutional information is packaged. Do not add signing keys or secrets to the repository. Do not publish or distribute a release build without explicit approval.
