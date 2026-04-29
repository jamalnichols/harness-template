#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"

run_cmd() {
  local label="$1"
  local command="$2"
  if [[ -z "${command// }" ]]; then
    echo "==> Skipping $label: no command configured"
    return 0
  fi
  echo "==> $label"
  bash -lc "$command"
}

INSTALL_CMD="${INSTALL_CMD:-${HARNESS_INSTALL_CMD:-}}"
VERIFY_CMD="${VERIFY_CMD:-${HARNESS_VERIFY_CMD:-scripts/agent/preflight.sh && scripts/agent/test-gate.sh && scripts/agent/security-gate.sh}}"
START_CMD="${START_CMD:-${HARNESS_START_CMD:-}}"

cat <<EOFINFO
==> Harness session start
Working directory: $PWD

Configure per repo with environment variables when needed:
  INSTALL_CMD or HARNESS_INSTALL_CMD  e.g. 'npm install'
  VERIFY_CMD  or HARNESS_VERIFY_CMD   e.g. 'npm run lint && npm test && npm run build'
  START_CMD   or HARNESS_START_CMD    e.g. 'npm run dev'
  RUN_START_COMMAND=1                 run the start command after verification
EOFINFO

if [[ -f package.json && -z "${INSTALL_CMD// }" ]]; then
  echo "WARN: package.json found but no install command configured. Set INSTALL_CMD if dependencies need syncing."
fi

run_cmd "Dependency sync" "$INSTALL_CMD"
run_cmd "Baseline verification" "$VERIFY_CMD"

if [[ -n "${START_CMD// }" ]]; then
  echo "==> Startup command"
  echo "$START_CMD"
  if [[ "${RUN_START_COMMAND:-0}" == "1" ]]; then
    run_cmd "Starting app" "$START_CMD"
  else
    echo "Set RUN_START_COMMAND=1 to launch it from start-session.sh."
  fi
else
  echo "==> Startup command not configured. Set START_CMD or HARNESS_START_CMD for this repo."
fi
