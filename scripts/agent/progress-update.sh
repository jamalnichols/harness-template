#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
GOAL=""
PLAN=""
FEATURE=""
VALIDATION=""
TESTS=""
CAVEATS=""
NEXT=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --goal) GOAL="${2:-}"; shift 2 ;;
    --plan) PLAN="${2:-}"; shift 2 ;;
    --feature) FEATURE="${2:-}"; shift 2 ;;
    --validation) VALIDATION="${2:-}"; shift 2 ;;
    --tests) TESTS="${2:-}"; shift 2 ;;
    --caveats) CAVEATS="${2:-}"; shift 2 ;;
    --next) NEXT="${2:-}"; shift 2 ;;
    *) GOAL+="${GOAL:+ }$1"; shift ;;
  esac
done
branch="$(git branch --show-current 2>/dev/null || echo unknown)"
status="$(git status --short 2>/dev/null || true)"
commit="$(git rev-parse --short HEAD 2>/dev/null || echo none)"
cat >> PROGRESS.md <<EOF

## $(date '+%Y-%m-%d') — ${GOAL:-Progress update}

### Goal
${GOAL:-[Fill in goal]}

### Starting/current state
- Branch: $branch
- HEAD: $commit
- Working tree: ${status:-clean}

### Active plan
${PLAN:-docs/agent/exec-plans/active/current.md}

### Completed
- [Fill in completed work]

### Feature tracker
${FEATURE:-[Feature ID/status/evidence update, or not applicable]}

### Validation status
${VALIDATION:-[Fill in validation status]}

### Tests/commands run
${TESTS:-[Fill in commands run]}

### Known caveats
${CAVEATS:-None recorded.}

### Next steps
${NEXT:-[Fill in next steps]}
EOF
echo "Updated PROGRESS.md"
