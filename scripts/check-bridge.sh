#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
java_root="${JAVA_HOME:-}"
if test -z "$java_root"; then
    command -v javac >/dev/null || { echo "Defina JAVA_HOME para um JDK com jni.h" >&2; exit 1; }
    java_root="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
fi
test -f "$java_root/include/jni.h" || { echo "Cabeçalho JNI ausente no JDK" >&2; exit 1; }
output="$(mktemp -d)"
trap 'rm -rf "$output"' EXIT
cc -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined \
  -I"$java_root/include" -I"$java_root/include/linux" \
  app/src/main/cpp/bridge.c scripts/test-bridge.c -o "$output/test-bridge"
"$output/test-bridge"
