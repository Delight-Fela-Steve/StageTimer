#!/usr/bin/env bash
# Package a .app into a compressed DMG with an Applications shortcut for drag-to-install.
# Usage: packaging/macos/make_dmg.sh "dist/Stage Countdown.app" dist/StageCountdown-1.2.3-macos-arm64.dmg
set -euo pipefail

APP="$1"
OUT="$2"
VOLUME="${3:-Stage Countdown}"

STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

ditto "$APP" "$STAGE/$(basename "$APP")"
ln -s /Applications "$STAGE/Applications"
rm -f "$OUT"

# hdiutil sometimes fails with "Resource busy" on CI machines; retry a few times.
for attempt in 1 2 3 4 5; do
  if hdiutil create -volname "$VOLUME" -srcfolder "$STAGE" -fs HFS+ -format UDZO -ov "$OUT"; then
    exit 0
  fi
  echo "hdiutil failed (attempt $attempt), retrying..."
  sleep 5
done
exit 1
