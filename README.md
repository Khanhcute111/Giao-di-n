# Kính Báo

Kính Báo is an Android notification overlay based on **Smart Island v7.6.0** by Animesh Gupta, with Kính Báo branding and a reproducible GitHub Actions build.

## Features

- Floating notification island with notification previews and inline actions where Android supports them
- Media controls, incoming call cards, timers and system activity indicators
- Notification grouping and local notification history
- Custom position, dimensions, colors, opacity, gestures and themes
- Idle widgets, quick app shortcuts and system diagnostics
- Android 8.0+ (API 26+); some functions depend on Android version, device maker and granted permissions

## Build APK

Open **Actions → Build Kính Báo APK (Smart Island GPL-3.0) → Run workflow**. The APK is published as the artifact `KinhBao-7.6.0-GPL3-debug-apk`.

The workflow fetches the exact upstream source commit listed in `THIRD_PARTY_NOTICES.md`, applies `prepare_kinhbao.py`, runs lint and unit tests, and builds the debug APK. The APK uses package ID `com.duykhanh.kinhbao`.

## First setup

After installing, open Kính Báo and grant only the permissions needed for the features you enable:
- Notification access
- Display over other apps
- Accessibility service / overlay service, when requested by the app
- Optional battery-optimization exemption for background reliability

Android may restrict background services differently by manufacturer. Notification content is sensitive; review the permissions and privacy information before enabling access.

## License

This derivative is distributed under **GNU GPL v3.0**. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The upstream copyright and license notices in source files are retained. Corresponding source and build scripts are available through this repository and the upstream source link.

Kính Báo is provided without warranty. It is not affiliated with Apple or any phone manufacturer.

Build workflow: [GitHub Actions](https://github.com/Khanhcute111/Giao-di-n/actions/workflows/build.yml).


<!-- Rebuild trigger: Vietnamese interface credit update, 2026-12-04 -->
