#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for variable in ANDROID_HOME KEYSTORE_B64 KEYSTORE_PASSWORD KEY_ALIAS KEY_PASSWORD VERSION; do
    test -n "${!variable:-}" || { echo "Missing release input: $variable" >&2; exit 1; }
done
python3 scripts/check-config.py --release "$VERSION"
umask 077
temporary="$(mktemp -d)"
trap 'rm -rf "$temporary"' EXIT
printf '%s' "$KEYSTORE_B64" | base64 --decode > "$temporary/release.keystore"
tools="$ANDROID_HOME/build-tools/35.0.0"
unsigned=app/build/outputs/apk/release/app-release-unsigned.apk
test -f "$unsigned"
mkdir -p dist
apk="dist/unkernel-native-$VERSION-arm64-v8a.apk"
"$tools/zipalign" -P 16 -f 4 "$unsigned" "$temporary/aligned.apk"
"$tools/apksigner" sign --ks "$temporary/release.keystore" \
    --ks-key-alias "$KEY_ALIAS" --ks-pass env:KEYSTORE_PASSWORD \
    --key-pass env:KEY_PASSWORD --out "$apk" "$temporary/aligned.apk"
"$tools/apksigner" verify --verbose --print-certs "$apk"
"$tools/zipalign" -c -P 16 4 "$apk"
python3 - <<'PY'
import json, os
from pathlib import Path
Path('dist/build.json').write_text(json.dumps({
    'version': os.environ['VERSION'],
    'commit': os.environ.get('GITHUB_SHA'),
    'ref': os.environ.get('GITHUB_REF'),
    'run': os.environ.get('GITHUB_RUN_ID'),
    'architecture': 'arm64-v8a',
    'stage': 'prototype; Linux boot not integrated',
}, indent=2) + '\n')
PY
(cd dist && sha256sum ./*.apk build.json > SHA256SUMS)
