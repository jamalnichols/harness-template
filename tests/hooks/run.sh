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

# hooks.json command bootstrap
pre_tool_cmd="$(python3 - <<'PYHOOKCMD'
import json
from pathlib import Path
data = json.loads(Path('.codex/hooks.json').read_text())
print(data['hooks']['PreToolUse'][0]['hooks'][0]['command'])
PYHOOKCMD
)"
out="$(printf '%s' '{"tool_name":"Bash","tool_input":{"command":"ls"}}' | bash -lc "$pre_tool_cmd" 2>&1)"
assert_no_match "hooks.json PreToolUse command works without git" "$out" "fatal: not a git repository|can't open file|Codex hook not found"

SANDBOX_CMD="$(mktemp -d)"
mkdir -p "$SANDBOX_CMD/subdir"
cp -R .codex "$SANDBOX_CMD/.codex"
out="$(cd "$SANDBOX_CMD/subdir" && printf '%s' '{"tool_name":"Bash","tool_input":{"command":"ls"}}' | bash -lc "$pre_tool_cmd" 2>&1)"
assert_no_match "hooks.json PreToolUse command walks up from subdir" "$out" "fatal: not a git repository|can't open file|Codex hook not found"
rm -rf "$SANDBOX_CMD"

# pre_tool
out="$(run_hook pre_tool.py pre_tool-rmrf.json)"
assert_match "pre_tool denies rm -rf /" "$out" '"permissionDecision":\s*"deny"'

out="$(run_hook pre_tool.py pre_tool-force-push.json)"
assert_match "pre_tool denies force push" "$out" '"permissionDecision":\s*"deny"'

out="$(run_hook pre_tool.py pre_tool-prod-deploy.json)"
assert_match "pre_tool denies prod deploy" "$out" '"permissionDecision":\s*"deny"'

out="$(run_hook pre_tool.py pre_tool-normal.json)"
assert_no_match "pre_tool allows ls" "$out" '"permissionDecision":\s*"deny"'

out="$(run_hook pre_tool.py pre_tool-risky-path.json)"
assert_match "pre_tool warns on .env edit" "$out" '"systemMessage".*[Hh]igh-risk'

# turn_complete
out="$(run_hook turn_complete.py turn_complete-thin.json)"
assert_match "turn_complete blocks thin completion" "$out" '"decision":\s*"block"'

out="$(run_hook turn_complete.py turn_complete-full.json)"
assert_match "turn_complete passes full completion" "$out" '"continue":\s*true'

out="$(run_hook turn_complete.py turn_complete-non-claim.json)"
assert_match "turn_complete passes non-claim message" "$out" '"continue":\s*true'

# post_tool sandbox: failed gate appends FAILURE_LOG + QUALITY_EVIDENCE demotion row
SANDBOX="$(mktemp -d)"
trap 'rm -rf "$SANDBOX"' EXIT
mkdir -p "$SANDBOX/docs/agent"
: > "$SANDBOX/docs/agent/FAILURE_LOG.md"
: > "$SANDBOX/docs/agent/QUALITY_EVIDENCE.md"
python3 -c "
import json, sys
sys.stdout.write(json.dumps({
    'cwd': '$SANDBOX',
    'tool_name': 'Bash',
    'tool_input': {'command': 'scripts/agent/test-gate.sh'},
    'tool_response': 'FAIL: lint exited 1\nexit code 1\n'
}))
" | python3 "$HOOKS/post_tool.py" >/dev/null

if grep -q 'Possible failed' "$SANDBOX/docs/agent/FAILURE_LOG.md"; then
  echo "PASS: post_tool appends FAILURE_LOG on failed gate"
  PASS=$((PASS+1))
else
  echo "FAIL: post_tool did not append FAILURE_LOG" >&2
  FAIL=$((FAIL+1))
fi

if grep -q 'auto-demotion' "$SANDBOX/docs/agent/QUALITY_EVIDENCE.md"; then
  echo "PASS: post_tool appends QUALITY_EVIDENCE demotion on failed gate"
  PASS=$((PASS+1))
else
  echo "FAIL: post_tool did not append QUALITY_EVIDENCE demotion row" >&2
  FAIL=$((FAIL+1))
fi

# post_tool: non-gate command must NOT append anything
SANDBOX2="$(mktemp -d)"
mkdir -p "$SANDBOX2/docs/agent"
: > "$SANDBOX2/docs/agent/FAILURE_LOG.md"
: > "$SANDBOX2/docs/agent/QUALITY_EVIDENCE.md"
python3 -c "
import json, sys
sys.stdout.write(json.dumps({
    'cwd': '$SANDBOX2',
    'tool_name': 'Bash',
    'tool_input': {'command': 'cat README.md'},
    'tool_response': 'some content'
}))
" | python3 "$HOOKS/post_tool.py" >/dev/null
if [[ -s "$SANDBOX2/docs/agent/FAILURE_LOG.md" || -s "$SANDBOX2/docs/agent/QUALITY_EVIDENCE.md" ]]; then
  echo "FAIL: post_tool wrongly appended on non-gate command" >&2
  FAIL=$((FAIL+1))
else
  echo "PASS: post_tool stays quiet on non-gate command"
  PASS=$((PASS+1))
fi
rm -rf "$SANDBOX2"

# post_tool: successful gate followed by telemetry summary text must NOT append failure
SANDBOX3="$(mktemp -d)"
mkdir -p "$SANDBOX3/docs/agent"
: > "$SANDBOX3/docs/agent/FAILURE_LOG.md"
: > "$SANDBOX3/docs/agent/QUALITY_EVIDENCE.md"
python3 -c "
import json, sys
sys.stdout.write(json.dumps({
    'cwd': '$SANDBOX3',
    'tool_name': 'Bash',
    'tool_input': {'command': 'scripts/agent/test-gate.sh; scripts/agent/telemetry-summary.py'},
    'tool_response': 'Test gate complete.\nCodex telemetry summary\nFailed commands\n- old red test — FAILED (\nFinal status\nneeds review: 1 failed command(s) detected\n'
}))
" | python3 "$HOOKS/post_tool.py" >/dev/null
if [[ -s "$SANDBOX3/docs/agent/FAILURE_LOG.md" || -s "$SANDBOX3/docs/agent/QUALITY_EVIDENCE.md" ]]; then
  echo "FAIL: post_tool wrongly appended on telemetry summary failure text" >&2
  FAIL=$((FAIL+1))
else
  echo "PASS: post_tool ignores telemetry summary failure text after successful gate"
  PASS=$((PASS+1))
fi
rm -rf "$SANDBOX3"

echo
echo "Hook tests: $PASS passed, $FAIL failed"
exit "$FAIL"
