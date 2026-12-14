#!/usr/bin/env bash
# Fetch the community MiCam A17 baseline LOCALLY (never commit the result).
# Upstream: PixelOS seventeen vendor tree on GitLab.
set -euo pipefail
DEST="${1:-$HOME/micam-ref/proprietary_vendor_xiaomi_miuicamera-lisa}"
URL="https://gitlab.com/NoPrincessHere/proprietary_vendor_xiaomi_miuicamera-lisa.git"
if [ -d "$DEST/.git" ]; then
  git -C "$DEST" fetch -q origin
  git -C "$DEST" checkout -q seventeen
  git -C "$DEST" pull -q --ff-only
else
  mkdir -p "$(dirname "$DEST")"
  git clone --depth 1 -b seventeen "$URL" "$DEST"
fi
APK="$DEST/vendor/proprietary/system/priv-app/MiuiCamera/MiuiCamera.apk"
echo "baseline: $DEST"
git -C "$DEST" log --oneline -1
sha256sum "$APK"
echo "Run: python3 scripts/analyze-apk.py \"$APK\" --out inventory"
