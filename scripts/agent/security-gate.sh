#!/usr/bin/env bash
set -uo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
FAILURES=0
FAIL_LOG="docs/agent/FAILURE_LOG.md"
mkdir -p "$(dirname "$FAIL_LOG")"

fail() { echo "FAIL: $*" >&2; FAILURES=$((FAILURES+1)); }
warn() { echo "WARN: $*"; }
pass() { echo "PASS: $*"; }

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  tracked_env="$(git ls-files | grep -E '(^|/)\.env($|\.)' || true)"
  if [[ -n "$tracked_env" ]]; then
    fail "tracked .env-like file(s) detected: $tracked_env"
  else
    pass "no tracked .env-like files"
  fi
  changed="$(git diff --name-only; git diff --cached --name-only; git ls-files --others --exclude-standard)"
  risky="$(printf '%s\n' "$changed" | grep -Ei '(^|/)(auth|session|payments?|billing|stripe|migrations?|prisma|drizzle|supabase|firebase|vercel|deploy|\.env|secrets?|permissions?|roles?)(/|\.|$)' || true)"
  if [[ -n "$risky" ]]; then
    warn "high-risk changed paths detected; ensure docs/agent/exec-plans/active/current.md explicitly scopes this and run security review:"
    printf '%s\n' "$risky"
  else
    pass "no high-risk changed paths detected"
  fi
else
  warn "not a git repository; skipping git-based path checks"
fi

if command -v gitleaks >/dev/null 2>&1; then
  gitleaks detect --no-banner --redact
  code=$?
  [[ "$code" -eq 0 ]] && pass "gitleaks scan passed" || fail "gitleaks detected possible secrets"
else
  warn "gitleaks not installed; running lightweight fallback secret scan"
  if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    if git grep -nE '(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)' -- . ':!*.md' ':!docs/agent/SLICE_VALIDATION.md' >/tmp/harness-secret-scan.$$ 2>/dev/null; then
      cat /tmp/harness-secret-scan.$$
      rm -f /tmp/harness-secret-scan.$$
      fail "lightweight secret scan found suspicious credentials"
    else
      rm -f /tmp/harness-secret-scan.$$
      pass "lightweight secret scan found no obvious credentials"
    fi
  else
    warn "fallback secret scan skipped outside git"
  fi
fi

if [[ -f package.json ]]; then
  if command -v npm >/dev/null 2>&1; then
    npm audit --audit-level=high || warn "npm audit reported high+ findings; review before shipping dependency changes"
  else
    warn "npm not available; dependency audit skipped"
  fi
else
  warn "no package.json; dependency audit not applicable"
fi

if [[ -f app.json || -f app.config.js || -f app.config.ts || -d ios || -d android ]]; then
  warn "mobile markers found; review permissions, deep links, offline state, and platform privacy labels when touched"
fi

if [[ "$FAILURES" -gt 0 ]]; then
  cat >> "$FAIL_LOG" <<EOF

### $(date '+%Y-%m-%d %H:%M') — Security gate failure

**Failed command/check**:
\`\`\`sh
scripts/agent/security-gate.sh
\`\`\`

**Error summary**:
Security gate found $FAILURES blocking issue(s).

**Suspected cause**:
[Fill in after investigation.]

**Actual fix**:
[Pending]

**Prevention added**:
[Pending]
EOF
  exit 1
fi

echo "Security gate complete."
