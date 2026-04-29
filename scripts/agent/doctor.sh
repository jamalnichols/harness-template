#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"

warn() { echo "WARN: $*"; }
pass() { echo "PASS: $*"; }
info() { echo "INFO: $*"; }
fail() { echo "FAIL: $*" >&2; missing=1; }
exists() { [[ -e "$1" ]]; }
missing=0

required=(
  "AGENTS.md" "PROGRESS.md" "feature_list.json" "HARNESS_VERSION" "tests/hooks/run.sh"
  "docs/agent/README.md" "docs/agent/PRODUCT_BRIEF.md" "docs/agent/ARCHITECTURE.md" "docs/agent/PLANS.md" "docs/agent/RELIABILITY.md" "docs/agent/SLICE_VALIDATION.md" "docs/agent/DECISIONS.md"
  "docs/agent/exec-plans/active/current.md" "docs/agent/RELEASE_CHECKLIST.md" "docs/agent/FAILURE_LOG.md" "docs/agent/SUBAGENT_COLLECTION.md"
  "scripts/agent/state-check.py" "scripts/agent/validate-slice.sh" "scripts/agent/context-pack.sh" "scripts/agent/sync-global-agents.sh" "scripts/agent/start-session.sh"
  "scripts/agent/preflight.sh" "scripts/agent/test-gate.sh" "scripts/agent/security-gate.sh" "scripts/agent/smoke-browser.sh"
  "scripts/agent/smoke-mobile.sh" "scripts/agent/progress-update.sh" "scripts/agent/release-check.sh" "scripts/agent/telemetry-summary.py" ".codex/hooks.json"
)
optional=(
  "docs/agent/FRONTEND.md" "docs/agent/product-specs/index.md" "docs/agent/product-specs/template.md"
  "docs/agent/references/README.md" "docs/agent/generated/README.md" "docs/agent/QUALITY_EVIDENCE.md"
  "docs/agent/EVALUATION_CHECKLIST.md" "docs/agent/ENGINEERING_GATES.md"
  "docs/agent/TEST_PLAN.md" "docs/agent/SECURITY_CHECKLIST.md" "docs/agent/exec-plans/completed/index.md"
  "docs/agent/exec-plans/tech-debt-tracker.md"
)
for path in "${required[@]}"; do
  if exists "$path"; then pass "found $path"; else fail "missing $path"; fi
done
for path in "${optional[@]}"; do
  if exists "$path"; then info "optional present $path"; fi
done

if [[ -f package.json ]]; then
  if [[ -f pnpm-lock.yaml ]]; then pass "package manager: pnpm";
  elif [[ -f yarn.lock ]]; then pass "package manager: yarn";
  elif [[ -f bun.lockb || -f bun.lock ]]; then pass "package manager: bun";
  else pass "package manager: npm"; fi
else
  warn "no package.json; web JS gates are not applicable here"
fi

app_markers=0
[[ -f next.config.js || -f next.config.mjs || -d app || -d pages ]] && { pass "possible Next.js app markers found"; app_markers=1; }
[[ -f vite.config.js || -f vite.config.ts ]] && { pass "possible Vite app markers found"; app_markers=1; }
[[ -f app.json || -f app.config.js || -f app.config.ts ]] && { pass "possible Expo/React Native markers found"; app_markers=1; }
[[ -d ios ]] && { pass "iOS directory found"; app_markers=1; }
[[ -d android ]] && { pass "Android directory found"; app_markers=1; }
[[ "$app_markers" -eq 0 ]] && warn "no app framework markers detected"

for cmd in git python3; do
  command -v "$cmd" >/dev/null 2>&1 && pass "$cmd available" || fail "$cmd not available"
done
command -v browser-harness >/dev/null 2>&1 && pass "browser-harness available" || warn "browser-harness not found; browser smoke will be skipped"
command -v gitleaks >/dev/null 2>&1 && pass "gitleaks available" || warn "gitleaks not found; security gate will use lightweight fallback checks"
command -v xcrun >/dev/null 2>&1 && pass "xcrun available" || warn "xcrun not found; iOS simulator smoke may be unavailable"
command -v adb >/dev/null 2>&1 && pass "adb available" || warn "adb not found; Android emulator smoke may be unavailable"

python3 - <<'PYDOCTOR'
from pathlib import Path
import ast, json, sys, tomllib
root = Path.cwd()
errors = []
hooks = root / '.codex' / 'hooks.json'
if hooks.exists():
    try: json.loads(hooks.read_text())
    except Exception as exc: errors.append(f'{hooks}: JSON parse failed: {exc}')
for path in sorted((root / '.codex' / 'agents').glob('*.toml')):
    try: data = tomllib.loads(path.read_text())
    except Exception as exc: errors.append(f'{path}: TOML parse failed: {exc}'); continue
    for field in ('name', 'description', 'developer_instructions'):
        if not data.get(field): errors.append(f'{path}: missing required field {field}')
for path in sorted((root / '.codex' / 'hooks').glob('*.py')) + sorted((root / 'scripts' / 'agent').glob('*.py')):
    try: ast.parse(path.read_text())
    except Exception as exc: errors.append(f'{path}: Python syntax failed: {exc}')
if errors:
    for error in errors: print('ERROR:', error, file=sys.stderr)
    raise SystemExit(1)
print('PASS: hook JSON, agent TOML, and hook Python syntax are valid')
PYDOCTOR

scripts/agent/state-check.py

if [[ -x tests/hooks/run.sh ]]; then
  if tests/hooks/run.sh >/dev/null 2>&1; then
    pass "hook fixtures pass"
  else
    fail "hook fixture tests failed; run tests/hooks/run.sh to see details"
  fi
else
  warn "tests/hooks/run.sh not found or not executable; skipping hook smoke tests"
fi

if [[ -f HARNESS_VERSION ]]; then
  pass "HARNESS_VERSION present: $(tr -d '\n' < HARNESS_VERSION)"
else
  warn "HARNESS_VERSION file missing"
fi

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  if [[ -n "$(git status --short)" ]]; then warn "working tree has changes; preserve existing work"; else pass "git working tree clean"; fi
else
  warn "not inside a git repository"
fi

[[ "$missing" -eq 0 ]]
echo "Harness doctor complete."
