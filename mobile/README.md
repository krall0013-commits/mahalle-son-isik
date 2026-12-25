# Mahalle mobile client

Kotlin Multiplatform + Compose Multiplatform client targeting Android and iOS.

## Modules

- `composeApp`: shared Compose UI and Kotlin/Native framework.
- `androidApp`: Android launcher application.
- `iosApp`: SwiftUI host source for the shared Compose framework.

## Build

Requires JDK 21 and Gradle 9.8.1.

Android debug APK:

```sh
gradle :androidApp:assembleDebug
```

iOS simulator framework (macOS with Xcode):

```sh
gradle :composeApp:linkDebugFrameworkIosSimulatorArm64
```

The shared UI is a non-interactive shell. Gameplay, persistence, offline
checkpoint storage, authentication, API integration, recovery flows, and
product-decision-dependent behavior are explicitly out of scope.

An Xcode project and signing setup are not generated in this scaffold.
