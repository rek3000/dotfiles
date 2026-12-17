#!/usr/bin/env bash
# Build Lawnchair with the Nothing Lucent patch and install it next to stock Lawnchair
# (package app.lawnchair.nightly, signed with the local debug key).
#
#   ./build.sh [--install]
#
# Needs: JDK 21, Android SDK (build-tools 36.1.0, platform android-36.1), gh or curl, adb.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TAG="${LAWNCHAIR_TAG:-v15.0.0-beta3.0}"
SRC="${XDG_CACHE_HOME:-$HOME/.cache}/nothing-lucent/lawnchair-$TAG"
SDK="${ANDROID_HOME:-$HOME/Android/Sdk}"

if [[ ! -d "$SRC" ]]; then
  mkdir -p "$SRC"
  curl -sL "https://codeload.github.com/LawnchairLauncher/lawnchair/tar.gz/refs/tags/$TAG" |
    tar xz --strip-components=1 -C "$SRC"
  # submodule is not part of the tarball: fetch the commit pinned by this tag
  sha=$(gh api "repos/LawnchairLauncher/lawnchair/contents/platform_frameworks_libs_systemui?ref=$TAG" -q .sha)
  curl -sL "https://codeload.github.com/LawnchairLauncher/platform_frameworks_libs_systemui/tar.gz/$sha" |
    tar xz --strip-components=1 -C "$SRC/platform_frameworks_libs_systemui"
  (cd "$SRC" && patch -p1 < "$HERE/lucent.patch")
fi

yes | "$SDK/cmdline-tools/latest/bin/sdkmanager" "build-tools;36.1.0" "platforms;android-36.1" >/dev/null
echo "sdk.dir=$SDK" > "$SRC/local.properties"
# JVM defaults to IPv6 here and fails with "Network is unreachable".
# GraalVM's jlink breaks AGP's JdkImageTransform, so build with plain OpenJDK 17.
export JAVA_TOOL_OPTIONS="-Djava.net.preferIPv4Stack=true"
JDK="${LUCENT_JDK:-/usr/lib/jvm/java-17-openjdk}"
(cd "$SRC" && JAVA_HOME="$JDK" ./gradlew --no-daemon -Dorg.gradle.java.home="$JDK" \
  -Dorg.gradle.jvmargs="-Xmx6g -Djava.net.preferIPv4Stack=true" \
  assembleLawnWithQuickstepNightlyRelease)

apk=$(ls "$SRC"/build/outputs/apk/lawnWithQuickstepNightly/release/*.apk | head -1)
cp "$apk" "$HERE/lawnchair-lucent.apk"
echo "built $HERE/lawnchair-lucent.apk"
[[ "${1:-}" == --install ]] && adb install -r "$HERE/lawnchair-lucent.apk"
