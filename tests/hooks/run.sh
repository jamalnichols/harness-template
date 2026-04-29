#!/usr/bin/env bash
set -uo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
HOOKS=".codex/hooks"
FIX="tests/hooks/fixtures"
PASS=0
FAIL=0

assert_match() {
  local label="$1" output="$2" pattern="$3"
  if echo "$output" | grep -Eq "$pattern"; then
    echo "PASS: $label"
    PASS=$((PASS+1))
  else
    echo "FAIL: $label" >&2
    echo "  expected pattern: $pattern" >&2
    echo "  got: $output" >&2
    FAIL=$((FAIL+1))
  fi
}

assert_no_match() {
  local label="$1" output="$2" pattern="$3"
  if echo "$output" | grep -Eq "$pattern"; then
    echo "FAIL: $label" >&2
    echo "  unexpected pattern: $pattern" >&2
    echo "  got: $output" >&2
    FAIL=$((FAIL+1))
  else
    echo "PASS: $label"
    PASS=$((PASS+1))
  fi
}

run_hook() { python3 "$HOOKS/$1" < "$FIX/$2"; }

# hooks.json should stay quiet: no per-tool PreToolUse/PostToolUse hooks.
hook_events="$(python3 - <<'PYHOOKS'
import json
from pathlib import Path
data = json.loads(Path('.codex/hooks.json').read_text())
print('\n'.join(sorted(data.get('hooks', {}).keys())))
PYHOOKS
)"
assert_no_match "hooks.json has no PreToolUse hook" "$hook_events" '^PreToolUse$'
assert_no_match "hooks.json has no PostToolUse hook" "$hook_events" '^PostToolUse$'
assert_match "hooks.json keeps Stop completion hook" "$hook_events" '^Stop$'

# turn_complete
out="$(run_hook turn_complete.py turn_complete-thin.json)"
assert_match "turn_complete blocks thin completion" "$out" '"decision":\s*"block"'

out="$(run_hook turn_complete.py turn_complete-full.json)"
assert_match "turn_complete passes full completion" "$out" '"continue":\s*true'

out="$(run_hook turn_complete.py turn_complete-non-claim.json)"
assert_match "turn_complete passes non-claim message" "$out" '"continue":\s*true'

echo
echo "Hook tests: $PASS passed, $FAIL failed"
exit "$FAIL"
