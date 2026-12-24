#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for tool in cargo rustc gradle java; do
    command -v "$tool" >/dev/null || { echo "Ferramenta ausente: $tool" >&2; exit 1; }
done
: "${ANDROID_HOME:?Defina ANDROID_HOME para um SDK Android já instalado}"
ndk="$ANDROID_HOME/ndk/28.0.13004108"
compiler="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android26-clang"
test -x "$compiler" || { echo "NDK 28.0.13004108 para Linux x86-64 ausente" >&2; exit 1; }
test -f "$ANDROID_HOME/platforms/android-35/android.jar" || { echo "SDK Platform 35 ausente" >&2; exit 1; }
test -d "$ANDROID_HOME/cmake/3.22.1" || { echo "CMake 3.22.1 do SDK ausente" >&2; exit 1; }
gradle --version | grep -qx 'Gradle 8.11.1' || { echo "Use Gradle 8.11.1" >&2; exit 1; }
# Does not install toolchains or Android components.
cargo test --manifest-path native/Cargo.toml --locked
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$compiler"
export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=-Wl,-z,max-page-size=16384"
cargo build --manifest-path native/Cargo.toml --target aarch64-linux-android --release --locked
gradle --no-daemon :app:assembleDebug
echo "APK: app/build/outputs/apk/debug/app-debug.apk"
