#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
FAIL=0
check() { if eval "$2"; then echo "PASS: $1"; else echo "FAIL: $1" >&2; FAIL=1; fi; }
warn() { echo "WARN: $*"; }

PLAN="docs/agent/exec-plans/active/current.md"
check "active execution plan exists" "test -f $PLAN"
check "feature tracker exists" "test -f feature_list.json"
check "slice validation doc exists" "test -f docs/agent/SLICE_VALIDATION.md"
check "decision log exists" "test -f docs/agent/DECISIONS.md"
check "reliability doc exists" "test -f docs/agent/RELIABILITY.md"
check "release checklist exists" "test -f docs/agent/RELEASE_CHECKLIST.md"
check "progress notes exist" "test -f PROGRESS.md"

scripts/agent/state-check.py --release || FAIL=1

if [[ -f "$PLAN" ]]; then
  if grep -Eiq 'Plan status:\s*template|\[[[:alpha:]][^]]{2,80}\]|\bYYYY-MM-DD\b' "$PLAN"; then
    warn "active execution plan still contains starter placeholders."
  fi

  for required_section in 'Slice validation' 'File routing contract' 'Subagent plan' 'Decision log impact' 'Completion Claim Contract' 'Verification evidence required' 'Evidence log'; do
    if grep -Eq "^## ${required_section}$" "$PLAN"; then
      echo "PASS: active plan includes ${required_section}"
    else
      echo "FAIL: active plan missing ${required_section}" >&2
      FAIL=1
    fi
  done

  slice_block="$(awk '/^## Slice validation$/{flag=1; next} /^## /{flag=0} flag {print}' "$PLAN")"
  if echo "$slice_block" | grep -Eiq '^Status:\s*blocked\b'; then
    echo "FAIL: slice validation is still BLOCKED" >&2
    FAIL=1
  elif echo "$slice_block" | grep -Eiq '^Status:\s*needs_refinement\b'; then
    warn "slice validation still needs refinement before meaningful release."
  fi

  if grep -Eiq '^Decision update required:\s*yes\b' "$PLAN"; then
    if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
      if git diff --name-only -- docs/agent/DECISIONS.md | grep -qx 'docs/agent/DECISIONS.md'; then
        echo "PASS: DECISIONS.md changed for required decision update"
      else
        echo "FAIL: active plan requires a DECISIONS.md update, but DECISIONS.md is not changed" >&2
        FAIL=1
      fi
    else
      warn "active plan requires a decision update, but git is unavailable to verify DECISIONS.md changed"
    fi
  fi
fi

scripts/agent/test-gate.sh
scripts/agent/security-gate.sh

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "== git status =="
  git status --short
fi

if [[ "$FAIL" -ne 0 ]]; then
  echo "Release check failed." >&2
  exit 1
fi

QE="docs/agent/QUALITY_EVIDENCE.md"
if [[ -f "$PLAN" && -f "$QE" ]]; then
  qe_required="$(awk '/^## Quality evidence update$/{flag=1; next} /^## /{flag=0} flag && /^Required:/ {sub(/^Required:[[:space:]]*/,""); print tolower($1); exit}' "$PLAN")"
  if [[ "$qe_required" == "yes" ]]; then
    feature_id="$(grep -m1 '^Feature ID:' "$PLAN" | sed -E 's/^Feature ID:[[:space:]]*//')"
    plan_status="$(grep -m1 '^Plan status:' "$PLAN" | sed -E 's/^Plan status:[[:space:]]*//')"
    marker="harness-auto-evidence:$(date '+%Y-%m-%d'):${feature_id:-not tracked}"
    if grep -Fq "<!-- $marker -->" "$QE"; then
      echo "PASS: $QE already has today's auto evidence row for ${feature_id:-not tracked}"
    else
      {
        printf '\n<!-- %s -->\n' "$marker"
        printf '### %s auto-append from release-check\n\n' "$(date '+%Y-%m-%d')"
        printf -- '- Feature: %s\n' "${feature_id:-not tracked}"
        printf -- '- Plan status: %s\n' "${plan_status:-unknown}"
        printf -- '- Evidence: release-check PASS, test-gate PASS, security-gate PASS\n'
        printf -- '- Trigger: active plan flagged Quality evidence update Required: yes\n'
      } >> "$QE"
      echo "PASS: appended evidence row to $QE"
    fi
  fi
fi

echo "Release check complete. Do not ship until claim-boundary evidence, or a downgraded allowed final claim, is documented where relevant."
