#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
if [[ -d ios ]] && command -v xcodebuild >/dev/null 2>&1; then
  echo "iOS project detected. Add project-specific xcodebuild/simulator command to this script."
  xcrun simctl list devices available | head -40 || true
elif [[ -d android ]] && [[ -x ./gradlew ]]; then
  echo "Android project detected. Running assembleDebug as a baseline build smoke."
  ./gradlew assembleDebug
elif [[ -f app.json || -f app.config.js || -f app.config.ts ]]; then
  echo "Expo/React Native markers detected. Add project-specific Expo/native smoke steps."
  if [[ -f package.json ]] && command -v npm >/dev/null 2>&1; then
    npm run android -- --help >/dev/null 2>&1 || true
  fi
else
  echo "WARN: no mobile project markers detected; mobile smoke skipped, not passed."
fi
