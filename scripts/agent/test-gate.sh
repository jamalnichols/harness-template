#!/usr/bin/env bash
set -uo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
FAILURES=0
FAIL_LOG="docs/agent/FAILURE_LOG.md"
mkdir -p "$(dirname "$FAIL_LOG")"

append_failure() {
  local title="$1" command="$2" code="$3"
  cat >> "$FAIL_LOG" <<EOF

### $(date '+%Y-%m-%d %H:%M') — $title

**Failed command/check**:
\`\`\`sh
$command
\`\`\`

**Error summary**:
Exited with status $code.

**Suspected cause**:
[Fill in after investigation.]

**Actual fix**:
[Pending]

**Prevention added**:
[Pending]
EOF
}

run_cmd() {
  local label="$1"; shift
  echo "== $label =="
  "$@"
  local code=$?
  if [[ "$code" -ne 0 ]]; then
    echo "FAIL: $label exited $code" >&2
    append_failure "$label" "$*" "$code"
    FAILURES=$((FAILURES+1))
  else
    echo "PASS: $label"
  fi
}

pkg_manager() {
  if [[ -f pnpm-lock.yaml ]] && command -v pnpm >/dev/null 2>&1; then echo pnpm
  elif [[ -f yarn.lock ]] && command -v yarn >/dev/null 2>&1; then echo yarn
  elif [[ -f bun.lockb || -f bun.lock ]] && command -v bun >/dev/null 2>&1; then echo bun
  elif command -v npm >/dev/null 2>&1; then echo npm
  else echo ""; fi
}

has_script() {
  local script="$1"
  python3 - "$script" <<'PYSCRIPT' >/dev/null 2>&1
import json, sys
from pathlib import Path
p = Path('package.json')
if not p.exists(): raise SystemExit(1)
data = json.loads(p.read_text())
raise SystemExit(0 if sys.argv[1] in data.get('scripts', {}) else 1)
PYSCRIPT
}

run_pkg_script() {
  local script="$1" pm="$2"
  if has_script "$script"; then
    case "$pm" in
      pnpm) run_cmd "$script" pnpm run "$script" ;;
      yarn) run_cmd "$script" yarn "$script" ;;
      bun) run_cmd "$script" bun run "$script" ;;
      npm) run_cmd "$script" npm run "$script" ;;
    esac
  else
    echo "WARN: package script '$script' not found; not counted as pass."
  fi
}

if [[ -f package.json ]]; then
  pm="$(pkg_manager)"
  if [[ -z "$pm" ]]; then
    echo "WARN: no supported JS package manager available."
  else
    echo "Detected package manager: $pm"
    run_pkg_script lint "$pm"
    run_pkg_script typecheck "$pm"
    run_pkg_script test "$pm"
    run_pkg_script build "$pm"
    if [[ -f playwright.config.ts || -f playwright.config.js ]]; then
      if command -v npx >/dev/null 2>&1; then run_cmd "playwright" npx playwright test; else echo "WARN: npx unavailable; cannot run Playwright."; fi
    else
      echo "WARN: no Playwright config detected; browser E2E not run."
    fi
  fi
else
  echo "WARN: no package.json; JS/web gates are not applicable here."
fi

have_pytest_tests=0
if [[ -f pyproject.toml ]]; then have_pytest_tests=1; fi
if python3 - <<'PYPYTEST' >/dev/null 2>&1
from pathlib import Path
excluded = {
    Path('tests/agent/test_telemetry_summary.py'),
    Path('tests/agent/test_state_check.py'),
}
patterns = ('tests/test_*.py', 'tests/**/test_*.py', 'test_*.py')
for pattern in patterns:
    for path in Path('.').glob(pattern):
        if path not in excluded:
            raise SystemExit(0)
raise SystemExit(1)
PYPYTEST
then have_pytest_tests=1; fi
if [[ "$have_pytest_tests" -eq 1 ]]; then
  if command -v pytest >/dev/null 2>&1; then run_cmd pytest pytest; else echo "WARN: pytest markers found but pytest is not installed."; fi
else
  echo "INFO: no pyproject.toml or pytest test files detected; skipping pytest."
fi

if [[ -f tests/agent/test_telemetry_summary.py ]]; then
  run_cmd "telemetry summary tests" python3 tests/agent/test_telemetry_summary.py
fi

if [[ -f tests/agent/test_state_check.py ]]; then
  run_cmd "state check tests" python3 tests/agent/test_state_check.py
fi

[[ -f go.mod ]] && run_cmd "go test" go test ./...
[[ -f Cargo.toml ]] && run_cmd "cargo test" cargo test

if [[ "$FAILURES" -gt 0 ]]; then
  echo "Test gate failed with $FAILURES failure(s). See $FAIL_LOG." >&2
  exit 1
fi

echo "Test gate complete. Missing commands were warnings, not passes."
