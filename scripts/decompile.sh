#!/usr/bin/env bash
# Decompile the community MiCam A17 baseline LOCALLY with jadx.
# Output is gitignored and NEVER committed (proprietary decompiled source).
# Published artefacts from decompilation are limited to factual inventories:
# class names (inventory/class-map.txt), feature-class lists, JNI exports.
set -euo pipefail
APK="${1:-$HOME/micam-ref/proprietary_vendor_xiaomi_miuicamera-lisa/vendor/proprietary/system/priv-app/MiuiCamera/MiuiCamera.apk}"
OUT="${2:-$HOME/micam-decompiled}"
JADX_BIN="${JADX_BIN:-jadx}"
if ! command -v "$JADX_BIN" >/dev/null 2>&1; then
  echo "jadx not found; download from https://github.com/skylot/jadx/releases and set JADX_BIN" >&2
  exit 1
fi
[ -f "$APK" ] || { echo "APK not found: $APK (run scripts/fetch-baseline.sh first)" >&2; exit 1; }
rm -rf "$OUT"
"$JADX_BIN" -d "$OUT" --threads-count 4 "$APK"
echo "Decompiled to $OUT (local only — do not commit)"
find "$OUT/sources" -name "*.java" | wc -l
