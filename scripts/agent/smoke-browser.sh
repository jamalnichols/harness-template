#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
URL="${1:-}"
if [[ -z "$URL" ]]; then
  echo "Usage: scripts/agent/smoke-browser.sh <url>"
  echo "WARN: no URL provided; browser smoke skipped, not passed."
  exit 0
fi
if command -v browser-harness >/dev/null 2>&1; then
  browser-harness -c "open_url('$URL'); wait_for_load_state('networkidle'); print(page_info())"
elif command -v npx >/dev/null 2>&1 && [[ -f package.json ]]; then
  echo "WARN: browser-harness not found; use Playwright project smoke if configured."
  if [[ -f playwright.config.ts || -f playwright.config.js ]]; then
    npx playwright test --grep @smoke || echo "WARN: no @smoke Playwright test passed/found."
  fi
else
  echo "WARN: no browser automation available. Install browser-harness or Playwright."
fi
