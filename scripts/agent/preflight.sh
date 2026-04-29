#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"

echo "== Harness preflight =="
scripts/agent/doctor.sh

if [[ $# -gt 0 ]]; then
  echo "== Product slice validation =="
  set +e
  scripts/agent/validate-slice.sh "$*"
  status=$?
  set -e
  if [[ "$status" -eq 2 ]]; then
    echo "Preflight blocked: request is not safe to implement yet." >&2
    exit 2
  fi
fi

echo "== State check =="
scripts/agent/state-check.py

if grep -Eiq 'Plan status:\s*template|\[[[:alpha:]][^]]{2,80}\]|\bYYYY-MM-DD\b' docs/agent/exec-plans/active/current.md 2>/dev/null; then
  echo "WARN: active execution plan still looks like a starter template. Customize it before non-trivial implementation."
else
  echo "PASS: active execution plan appears customized."
fi

if [[ -f package.json ]]; then
  if [[ -d node_modules ]]; then echo "PASS: node_modules present"; else echo "WARN: dependencies may not be installed"; fi
fi

echo "Preflight complete."
