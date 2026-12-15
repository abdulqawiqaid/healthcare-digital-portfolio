# Android Release Preparation

**Project:** Healthcare Digital Portfolio  
**Preparation date:** 2026-12-15  
**Current app version:** 1.0.0 (versionCode 1)  
**Application ID:** org.abdulqawiqaid.portfolio  
**Minimum SDK:** 24  
**Target / Compile SDK:** 35  
**Java / Kotlin target:** 17

## Verified baseline

- Android debug build workflow #19 completed successfully.
- Owner reported all six physical-device acceptance tests passed:
  - Launch in airplane mode.
  - Final portrait displays fully without cropping.
  - Arabic text and RTL direction render correctly.
  - Main sections, projects, and internal links open.
  - App relaunches while offline.
  - Synchronization works after connectivity returns.
- These device results are owner-reported; GitHub Actions does not independently observe the device.

## Release candidate preparation

The repository currently has no release signing configuration in `android-portfolio/app/build.gradle.kts`. The app module declares application ID `org.abdulqawiqaid.portfolio`, versionCode `1`, and versionName `1.0.0`.

The new workflow `.github/workflows/android-release-candidate.yml` builds:
- An unsigned release APK.
- An unsigned Android App Bundle (AAB).
- SHA-256 checksums for both artifacts.

The workflow uses read-only repository permissions and does not read or require signing secrets. Artifacts are retained for 14 days.

## Signing and publication boundary

Unsigned artifacts are for release-build validation only and are not ready for public distribution. Before signing:
1. Owner must approve the signing-key custody, backup, and recovery plan.
2. Generate or select the production upload/signing key outside the repository.
3. Configure the minimum required GitHub Actions secrets only after separate explicit approval.
4. Build and verify a signed release candidate.
5. Test clean installation and upgrade from the installed debug/test build where Android signing rules permit.
6. Obtain separate approval before publishing or distributing the app.

Never commit keystores, private keys, passwords, service-account files, or signing credentials. No release has been signed, published, or distributed by this preparation change.
